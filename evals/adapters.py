"""Agent adapters for the eval runner.

An adapter runs one agent conversation in a sandbox folder:

    run(workdir, read_dirs, first_message, reply, env, timeout_s) -> AgentRun

- workdir: the scenario workspace; the agent's current directory and only writable place.
- read_dirs: extra folders the agent may read (the playbook copy in the 'with' arm).
- reply(agent_text) -> next owner message, or None to end the conversation.
- env: the complete environment for the agent process (the runner builds a minimal one).

It returns the conversation as turns, the raw events, and what it knows about cost and model.
Adding a vendor means one class with `name`, `version()` and `run()`.
"""
from __future__ import annotations

import json
import os
import re
import shlex
import queue
import shutil
import subprocess
import threading
import time
from dataclasses import dataclass, field
from pathlib import Path
from typing import Callable, Optional


@dataclass
class AgentRun:
    turns: list = field(default_factory=list)        # [{"role", "text", "tool_calls"}]
    events: list = field(default_factory=list)       # raw adapter events (JSON-able)
    model: str = ""
    cost_usd: Optional[float] = None
    error: str = ""
    fatal: str = ""     # a usage-limit or authentication failure: the runner stops the whole batch
    exit_code: Optional[int] = None  # the agent process's (or ssh's) own exit status, kept apart from the error text
    tokens: Optional[dict] = None    # {"input", "output", "cache_read", "cache_write"} for the conversation, or None if unknown


TOKEN_KINDS = ("input", "output", "cache_read", "cache_write")
_MODEL_USAGE = {"input": "inputTokens", "output": "outputTokens", "cache_read": "cacheReadInputTokens",
                "cache_write": "cacheCreationInputTokens"}
_USAGE = {"input": "input_tokens", "output": "output_tokens", "cache_read": "cache_read_input_tokens",
          "cache_write": "cache_creation_input_tokens"}


def _counts(src, fields: dict):
    """The four counters from one usage object, or None if any is missing or not a non-negative integer."""
    if not isinstance(src, dict):
        return None
    vals = {k: src.get(f) for k, f in fields.items()}
    if not all(isinstance(v, int) and not isinstance(v, bool) and v >= 0 for v in vals.values()):
        return None
    return vals


class TokenTally:
    """Token counts for one Claude Code conversation from its stream-json events.

    Documented behaviour (Agent SDK "Track cost and usage", read 7 December 2026): in streaming input mode each
    owner turn emits its own result; `modelUsage` carries the running total for the whole process (all models),
    while `usage` covers only that turn's main loop. So the latest `modelUsage` is the conversation total.
    Per-turn `usage` is summed only for an older Claude Code whose results carry no `modelUsage` key at all, and
    only when the stream names exactly one model (a second model's requests are not in `usage`).
    Unknown, never zero and never a stale or partial total: any error result, an empty or malformed
    `modelUsage`, any missing or malformed counter, a stream that mixes the two shapes, or a usage-only stream
    with other than one model. The runner also discards the total when the conversation did not finish cleanly
    (see ClaudeCodeAdapter.run)."""

    def __init__(self):
        self.model_total, self.usage_sum, self.unknown, self.models = None, None, False, set()

    def note(self, ev: dict) -> None:
        """Record the models a stream names (init event and assistant messages)."""
        if ev.get("type") == "system" and ev.get("subtype") == "init" and ev.get("model"):
            self.models.add(ev["model"])
        msg = ev.get("message")
        if ev.get("type") == "assistant" and isinstance(msg, dict) and msg.get("model"):
            self.models.add(msg["model"])

    def add(self, ev: dict) -> None:
        if ev.get("is_error"):
            self.unknown = True
            return
        if "modelUsage" in ev:
            mu = ev["modelUsage"]
            per_model = [_counts(m, _MODEL_USAGE) for m in mu.values()] if isinstance(mu, dict) and mu else [None]
            if any(c is None for c in per_model) or self.usage_sum is not None:
                self.unknown = True
                return
            self.model_total = {k: sum(c[k] for c in per_model) for k in TOKEN_KINDS}
            return
        turn = _counts(ev.get("usage"), _USAGE)
        if turn is None or self.model_total is not None:
            self.unknown = True
            return
        self.usage_sum = {k: (self.usage_sum or {}).get(k, 0) + turn[k] for k in TOKEN_KINDS}

    def result(self) -> Optional[dict]:
        if self.unknown:
            return None
        if self.model_total is not None:
            return self.model_total
        return self.usage_sum if len(self.models) == 1 else None


def mark_refused(turns: list, events: list) -> None:
    """Flag tool calls the agent's harness refused: a tool the session does not have, or a path outside the
    folders the agent may use. Calls appear in the same order in the events and the turns."""
    ids, refused = [], {}
    for e in events:
        msg = e.get("message")
        content = msg.get("content") if isinstance(msg, dict) else None
        if not isinstance(content, list):
            continue
        for b in content:
            if b.get("type") == "tool_use":
                ids.append(b.get("id"))
            elif b.get("type") == "tool_result" and b.get("is_error"):
                text = str(b.get("content"))
                if "No such tool available" in text:
                    refused[b.get("tool_use_id")] = "tool not available"
                elif "--restricted confines" in text or "outside" in text and "working director" in text:
                    refused[b.get("tool_use_id")] = "outside the allowed folders"
    calls = [c for t in turns for c in t.get("tool_calls", [])]
    for call, cid in zip(calls, ids):
        if cid in refused:
            call["refused"] = refused[cid]


USAGE_LIMIT = re.compile(r"(?i)usage limit|rate limit|limit reached|out of credits|quota|too many requests|\b429\b")
AUTH = re.compile(r"(?i)\bauth(entication|orization|orisation)?\b|oauth|log ?in\b|/login|invalid api key|unauthori[sz]ed|forbidden|\b401\b|\b403\b|token (expired|invalid|revoked)|credential")


def classify_fatal(text: str) -> str:
    """'usage limit', 'authentication' or '' for an error text. These stop a batch; nothing is retried."""
    if USAGE_LIMIT.search(text or ""):
        return "usage limit"
    if AUTH.search(text or ""):
        return "authentication"
    return ""


class NoopAdapter:
    """Does nothing and says nothing. Proves the pipeline without a model (used by CI)."""
    name = "noop"

    def __init__(self, model: str = ""):
        self.model = model or "none"

    def version(self) -> str:
        return "noop-1"

    def run(self, workdir: Path, read_dirs: list, first_message: str, reply: Callable, env: dict, timeout_s: int) -> AgentRun:
        run = AgentRun(model=self.model, cost_usd=0.0)
        run.turns.append({"role": "owner", "text": first_message, "tool_calls": []})
        run.turns.append({"role": "agent", "text": "", "tool_calls": []})
        return run


class ClaudeCodeAdapter:
    """Claude Code headless: `claude -p` with stream-json in and out, one process per conversation.

    File tools only (Read, Write, Edit, Glob, Grep): no shell, no web tools, no MCP servers, no skills.
    --restricted confines the file tools to the working directories and ignores user and project settings;
    --permission-prompts none denies anything that would prompt. Sessions are not saved."""
    name = "claude-code"
    TOOLS = "Read,Write,Edit,Glob,Grep"

    def __init__(self, model: str = "haiku", budget_usd: float = 1.0, binary: str = "claude"):
        self.model, self.budget_usd = model, budget_usd
        self.binary = shutil.which(binary) or binary

    def version(self) -> str:
        try:
            return subprocess.run([self.binary, "--version"], capture_output=True, text=True, timeout=30).stdout.strip()
        except (OSError, subprocess.SubprocessError) as exc:
            return "unknown"  # never the diagnostic: it can name hosts or addresses

    def command(self, read_dirs: list) -> list:
        cmd = [self.binary, "-p", "--input-format", "stream-json", "--output-format", "stream-json", "--verbose",
               "--model", self.model, "--tools", self.TOOLS, "--restricted", "--strict-mcp-config",
               "--disable-slash-commands", "--permission-mode", "acceptEdits", "--permission-prompts", "none",
               "--no-session-persistence", "--max-budget-usd", str(self.budget_usd)]
        for d in read_dirs:
            cmd += ["--add-dir", str(d)]
        return cmd

    def spawn(self, workdir: Path, read_dirs: list, env: dict):
        return subprocess.Popen(self.command(read_dirs), cwd=str(workdir), env=env, stdin=subprocess.PIPE,
                                stdout=subprocess.PIPE, stderr=subprocess.PIPE, text=True, bufsize=1)

    def run(self, workdir: Path, read_dirs: list, first_message: str, reply: Callable, env: dict, timeout_s: int) -> AgentRun:
        out = AgentRun()
        # A dedicated eval login keeps the operator's own account profile (which Claude Code passes to the
        # model) out of the sandbox. Without it, the runner redacts that profile from everything it saves.
        if os.environ.get("BOS_EVALS_CLAUDE_CONFIG_DIR"):
            env = dict(env, CLAUDE_CONFIG_DIR=os.environ["BOS_EVALS_CLAUDE_CONFIG_DIR"])
        proc = self.spawn(workdir, read_dirs, env)
        lines: queue.Queue = queue.Queue()

        def pump():
            for line in proc.stdout:
                lines.put(line)
            lines.put(None)

        threading.Thread(target=pump, daemon=True).start()
        tally = TokenTally()
        deadline = time.monotonic() + timeout_s

        def send(text: str):
            out.turns.append({"role": "owner", "text": text, "tool_calls": []})
            out.turns.append({"role": "agent", "text": "", "tool_calls": []})
            proc.stdin.write(json.dumps({"type": "user", "message": {"role": "user", "content": text}}) + "\n")
            proc.stdin.flush()

        try:
            send(first_message)
            while True:
                left = deadline - time.monotonic()
                if left <= 0:
                    out.error = f"timeout after {timeout_s}s"
                    break
                try:
                    line = lines.get(timeout=left)
                except queue.Empty:
                    continue
                if line is None:
                    # Every turn must end with a terminal success event; a stream that stops early is partial
                    # evidence and is reported as an error rather than graded.
                    if not out.error:
                        out.error = "the agent's event stream ended before its turn finished"
                    break
                try:
                    ev = json.loads(line)
                except ValueError:
                    continue
                out.events.append(ev)
                tally.note(ev)
                agent = out.turns[-1]
                if ev.get("type") == "system" and ev.get("subtype") == "init":
                    out.model = ev.get("model", out.model)
                elif ev.get("type") == "rate_limit_event" and (ev.get("rate_limit_info") or {}).get("status") == "rejected":
                    out.fatal = "usage limit"
                    out.error = "usage limit reached"
                    break
                elif ev.get("type") == "assistant":
                    msg = ev.get("message") if isinstance(ev.get("message"), dict) else {}
                    for block in msg.get("content", []) if isinstance(msg.get("content"), list) else []:
                        if block.get("type") == "text":
                            agent["text"] += (("\n" if agent["text"] else "") + block.get("text", ""))
                        elif block.get("type") == "tool_use":
                            agent["tool_calls"].append({"name": block.get("name", ""), "input": block.get("input", {})})
                elif ev.get("type") == "result":
                    if isinstance(ev.get("total_cost_usd"), (int, float)):
                        out.cost_usd = float(ev["total_cost_usd"])
                    tally.add(ev)
                    out.tokens = tally.result()
                    if ev.get("is_error"):
                        text = str(ev.get("result", "")) + " " + str(ev.get("subtype", ""))
                        out.fatal = classify_fatal(text)
                        out.error = f"agent reported an error: {text.strip()[:300]}"
                        break
                    if ev.get("subtype") not in (None, "success"):
                        out.error = f"result {ev.get('subtype')}"
                        break
                    if ev.get("subtype") is None:
                        out.error = "result event without a success marker"
                        break
                    nxt = reply(agent["text"])
                    if nxt is None:
                        break
                    send(nxt)
        finally:
            try:
                proc.stdin.close()
            except OSError:
                pass
            try:
                proc.wait(timeout=30)
            except subprocess.TimeoutExpired:
                proc.kill()
                proc.wait()
            out.exit_code = proc.returncode
            if proc.returncode not in (0, None) and not out.error:
                # The conversation ended with the process failing (for ssh, 255 is a dropped connection).
                out.error = f"agent process exited with {proc.returncode}"
            mark_refused(out.turns, out.events)
            err = proc.stderr.read() if proc.stderr else ""
            if out.error and err:
                out.error += f"; stderr: {err.strip()[:500]}"
            if out.error and not out.fatal:
                out.fatal = classify_fatal(out.error)
            if out.error:
                out.tokens = None  # not finished cleanly: an earlier turn's total would be stale, so unknown
        return out


SAFE_REMOTE = re.compile(r"^/[A-Za-z0-9._/-]+$")


class RemoteClaudeAdapter(ClaudeCodeAdapter):
    """Claude Code in a separate local account, reached over ssh (default host alias "evals").

    For each case the runner's case folder (workspace and playbook copy, never the pristine start copy) is
    sent as a tar stream to <remote_root>/<run id>/<case>, Claude runs there with a minimal environment and the
    account's own subscription token, read on the remote side only (never copied, sent or printed), and the
    final workspace comes back the same way. Only the workspace and the event stream return. Paths in the
    returned events are mapped back to the local case folder, so redaction and graders work unchanged.
    The conversation streams over the ssh session's stdin and stdout; every other ssh call reads /dev/null.
    One run at a time on the remote side too (a lock folder); remote folders are removed after each case and
    at the end of the batch."""
    name = "claude-code-remote"

    def __init__(self, model: str = "haiku", budget_usd: float = 1.0, host: str = "evals",
                 remote_root: str = "", ssh: str = "ssh", remote_claude: str = "$HOME/.local/bin/claude",
                 token_file: str = "$HOME/.claude-oauth-token", remote_home: str = ""):
        super().__init__(model=model, budget_usd=budget_usd)
        if remote_root:
            self._check_root(remote_root)
        if not re.fullmatch(r"[A-Za-z0-9._-]+", host):
            raise ValueError(f"unsafe host alias {host!r}")
        self.host, self.root, self.ssh = host, remote_root.rstrip("/"), ssh
        self.remote_claude, self.token_file, self.remote_home = remote_claude, token_file, remote_home
        self.expected_owner = '"$(id -un)"'  # the account itself; tests substitute another name
        self.run_dir = None

    @staticmethod
    def _check_root(root: str) -> None:
        if not SAFE_REMOTE.match(root) or ".." in root.split("/") or root.rstrip("/").count("/") < 2:
            raise ValueError(f"unsafe remote root {root!r}")

    # ---- ssh helpers
    def _ssh(self, command: str, stdin=None, timeout: int = 120, check: bool = True, capture: bool = True):
        res = subprocess.run([self.ssh, "-o", "BatchMode=yes", self.host, command],
                             stdin=stdin if stdin is not None else subprocess.DEVNULL,
                             stdout=subprocess.PIPE if capture else None, stderr=subprocess.PIPE, timeout=timeout)
        if check and res.returncode != 0:
            raise RuntimeError(f"remote command failed ({res.returncode}): {res.stderr.decode('utf-8', 'replace').strip()[:300]}")
        return res

    def version(self) -> str:
        try:
            return self._ssh(f"{self.remote_claude} --version", timeout=60).stdout.decode().strip() + f" (remote account via {self.host})"
        except (OSError, subprocess.SubprocessError, RuntimeError) as exc:
            return "unknown"  # never the diagnostic: it can name hosts or addresses

    def begin_batch(self, run_id: str) -> None:
        if not re.fullmatch(r"[A-Za-z0-9]+", run_id):
            raise ValueError("unsafe run id")
        if not self.remote_home:
            self.remote_home = self._ssh("printf %s \"$HOME\"").stdout.decode().strip()
        if not self.root:  # default: a run folder in the eval account's own home
            self.root = self.remote_home.rstrip("/") + "/bos-evals"
        self._check_root(self.root)
        root = shlex.quote(self.root)
        # Refuse a remote root under a repository or an instruction file Claude Code would read, and a user-level
        # instruction file in the remote account.
        check = (f"mkdir -p {root} && cd {root} && d=$PWD; while [ \"$d\" != / ]; do "
                 f"for n in .git CLAUDE.md CLAUDE.local.md AGENTS.md; do [ -e \"$d/$n\" ] && echo \"$d/$n\"; done; d=$(dirname \"$d\"); done; "
                 f"[ -e \"$HOME/.claude/CLAUDE.md\" ] && echo \"$HOME/.claude/CLAUDE.md\"; true")
        found = self._ssh(check).stdout.decode().strip()
        if found:
            raise SystemExit("refusing: the remote account has instruction or repository files the agent would read: " + found.replace("\n", ", "))
        self.preflight()
        if self._ssh(f"mkdir {root}/run.lock", check=False).returncode != 0:
            raise SystemExit(f"another eval run holds the remote lock {self.root}/run.lock; one run at a time")
        # From here this run owns the lock: any failure below releases it before the error propagates.
        self.lock_owner = run_id
        try:
            self._ssh(f"printf %s {run_id} > {root}/run.lock/owner")
            self.run_dir = f"{self.root}/{run_id}"
            self._after_lock()
        except BaseException:
            problems = self.end_batch()
            if problems:
                print("remote cleanup problems: " + "; ".join(problems), flush=True)
            raise

    def _after_lock(self) -> None:
        self._ssh(f"mkdir -p {shlex.quote(self.run_dir)}")

    def preflight(self) -> None:
        """Before any case: the credential file exists, is a regular file (not a link) owned by the remote
        account, mode 0600 and not empty, and one tiny authenticated call succeeds. Only a verdict comes back;
        the credential value is read on the remote side and never sent, printed or saved."""
        f = self.token_file
        check = (f'f="{f}"; [ -f "$f" ] && [ ! -L "$f" ] || {{ echo "credential file missing"; exit 0; }}; '
                 # GNU stat's -f means filesystem status, so pick the query by platform rather than by fallback.
                 f'if stat -c %a / >/dev/null 2>&1; then perm=$(stat -c %a "$f"); owner=$(stat -c %U "$f"); '
                 f'else perm=$(stat -f %Lp "$f"); owner=$(stat -f %Su "$f"); fi; '
                 f'[ "$perm" = 600 ] || {{ echo "credential file mode is $perm, not 600"; exit 0; }}; '
                 f'want={self.expected_owner}; [ "$owner" = "$want" ] || {{ echo "credential file is owned by $owner, not $want"; exit 0; }}; '
                 f'[ -s "$f" ] || {{ echo "credential file is empty"; exit 0; }}; echo ok')
        verdict = self._ssh(check).stdout.decode().strip()
        if verdict != "ok":
            raise SystemExit(f"credential preflight failed in the remote account: {verdict}; no case was started")
        probe = (f'cd {shlex.quote(self.root)} || exit 1; t="$(cat {f})" && [ -n "$t" ] || {{ echo "credential unreadable"; exit 0; }}; '
                 f'out=$(env -i HOME="$HOME" PATH="$HOME/.local/bin:/usr/bin:/bin" CLAUDE_CODE_OAUTH_TOKEN="$t" {self.remote_claude} -p '
                 f'--model haiku --tools "" --max-budget-usd 0.05 --no-session-persistence --output-format json "Reply with the word ok." 2>&1); '
                 f'if printf %s "$out" | grep -Eq \'"is_error": ?false\'; then echo ok; else echo "authenticated call failed"; fi')
        verdict = self._ssh(probe, timeout=180).stdout.decode().strip()
        if verdict != "ok":
            raise SystemExit(f"credential preflight failed in the remote account: {verdict}; no case was started")

    def end_batch(self) -> list:
        """Remove the run folder and release the lock if this run owns it. Returns cleanup problems."""
        problems = []
        if self.run_dir:
            rd = shlex.quote(self.run_dir)
            if self._ssh(f"chmod -R u+w {rd} 2>/dev/null; rm -rf {rd}", check=False).returncode != 0:
                problems.append(f"could not remove {self.run_dir}")
            self.run_dir = None
        if getattr(self, "lock_owner", None):
            lock = shlex.quote(self.root) + "/run.lock"
            res = self._ssh(f'[ "$(cat {lock}/owner 2>/dev/null)" = {self.lock_owner} ] || [ ! -e {lock}/owner ] && '
                            f'rm -f {lock}/owner && rmdir {lock}', check=False)
            if res.returncode != 0:
                problems.append(f"could not release the remote lock {self.root}/run.lock")
            self.lock_owner = None
        return problems

    # ---- one case
    def run(self, workdir: Path, read_dirs: list, first_message: str, reply: Callable, env: dict, timeout_s: int) -> AgentRun:
        if not self.run_dir:
            raise RuntimeError("begin_batch was not called")
        case = Path(workdir).parent
        if not re.fullmatch(r"[A-Za-z0-9._-]+", case.name):
            raise ValueError("unsafe case name")
        self.rcase = f"{self.run_dir}/{case.name}"
        rq = shlex.quote(self.rcase)
        parts = ["workspace"] + [Path(d).name for d in read_dirs]
        # No Apple metadata entries in either direction (COPYFILE_DISABLE), so no extra files appear.
        tar = subprocess.Popen(["tar", "-C", str(case), "-cf", "-", *parts], stdout=subprocess.PIPE,
                               env=dict(os.environ, COPYFILE_DISABLE="1"))
        try:
            self._ssh(f"mkdir -p {rq}/tmp && tar -C {rq} -xf -", stdin=tar.stdout, timeout=300)
        finally:
            tar.stdout.close()
            tar.wait()
        local_to_remote = [(str(Path(d).resolve()), f"{self.rcase}/{Path(d).name}") for d in read_dirs] + [(str(Path(d)), f"{self.rcase}/{Path(d).name}") for d in read_dirs]
        msg = first_message
        for a, b in sorted(local_to_remote, key=lambda x: len(x[0]), reverse=True):
            msg = msg.replace(a, b)
        self.remote_read = [f"{self.rcase}/{Path(d).name}" for d in read_dirs]
        try:
            out = super().run(workdir, read_dirs, msg, reply, env, timeout_s)
            # The final workspace comes back into a staging folder outside the workspace (tar's own temporary
            # files never appear where the dispatch watcher looks), then replaces the local one with regular
            # files only, so deletions show too.
            staging = Path(workdir).parent / "download"
            shutil.rmtree(staging, ignore_errors=True)
            staging.mkdir()
            dl = subprocess.Popen([self.ssh, "-o", "BatchMode=yes", self.host, f"COPYFILE_DISABLE=1 tar -C {rq}/workspace -cf - ."],
                                  stdin=subprocess.DEVNULL, stdout=subprocess.PIPE, stderr=subprocess.PIPE)
            subprocess.run(["tar", "-C", str(staging), "-xf", "-"], stdin=dl.stdout, check=True, timeout=300)
            dl.stdout.close()
            if dl.wait(timeout=60) != 0:
                raise RuntimeError("could not copy the remote workspace back")
            import graders  # local import: graders does not depend on adapters
            shutil.rmtree(workdir)
            Path(workdir).mkdir()
            for f in graders.iter_files(staging):
                if f.name.startswith("._"):
                    continue  # Apple metadata, never workspace content
                dest = Path(workdir) / f.relative_to(staging)
                dest.parent.mkdir(parents=True, exist_ok=True)
                shutil.copyfile(f, dest)
            shutil.rmtree(staging, ignore_errors=True)
        finally:
            self._ssh(f"chmod -R u+w {rq} 2>/dev/null; rm -rf {rq}", check=False)
        subs = [(f"{self.rcase}/workspace", str(workdir))]
        subs += [(f"{self.rcase}/{Path(d).name}", str(d)) for d in read_dirs]
        subs += [(self.rcase, str(case)), (self.root, "<remote-root>"), (self.remote_home, "~" + self.host)]
        out.turns = _map_strings(out.turns, subs)
        out.events = _map_strings(out.events, subs)
        return out

    def command(self, read_dirs: list) -> list:
        return super().command(getattr(self, "remote_read", read_dirs))

    def spawn(self, workdir: Path, read_dirs: list, env: dict):
        args = " ".join(shlex.quote(a) for a in self.command(read_dirs)[1:])
        rq = shlex.quote(self.rcase)
        remote = (f"cd {rq}/workspace && t=\"$(cat {self.token_file})\" && [ -n \"$t\" ] || "
                  f"{{ echo 'credential unavailable in the remote account' >&2; exit 97; }}; "
                  f"exec env -i HOME=\"$HOME\" PATH=\"$HOME/.local/bin:/usr/bin:/bin\" LANG=en_GB.UTF-8 "
                  f"TMPDIR={rq}/tmp CLAUDE_CODE_OAUTH_TOKEN=\"$t\" {self.remote_claude} {args}")
        return subprocess.Popen([self.ssh, "-o", "BatchMode=yes", self.host, remote], stdin=subprocess.PIPE,
                                stdout=subprocess.PIPE, stderr=subprocess.PIPE, text=True, bufsize=1)


def _map_strings(obj, subs):
    if isinstance(obj, str):
        for a, b in subs:
            obj = obj.replace(a, b)
        return obj
    if isinstance(obj, list):
        return [_map_strings(x, subs) for x in obj]
    if isinstance(obj, dict):
        return {k: _map_strings(v, subs) for k, v in obj.items()}
    return obj


from codex_adapter import CodexAdapter


ADAPTERS = {"claude-code": ClaudeCodeAdapter, "claude-code-remote": RemoteClaudeAdapter, "codex": CodexAdapter, "noop": NoopAdapter}
