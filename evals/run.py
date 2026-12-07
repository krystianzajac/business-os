#!/usr/bin/env python3
"""Run Business OS eval scenarios against an agent, with and without the playbook.

For each scenario and arm: build a fresh sandbox in the runner's own work folder, lay in the
starting files, copy the playbook read-only beside it ('with' arm only), run the agent through
an adapter, answer its questions from the scenario's scripted owner replies, record the
transcript, run the graders, and delete the sandbox. Results go to results.json and summary.md.

Disk rules: one run at a time (a lock file in the work folder), a dedicated TMPDIR inside the
work folder, a free-space check before starting, and cleanup always, even on failure.

Examples:
  python3 -I evals/run.py --agent noop --scenarios fin-01-month-end-missing-receipt
  python3 -I evals/run.py --agent claude-code --model haiku --scenarios fin-02-unknown-supplier-invoice com-01-register-promise
"""
from __future__ import annotations

import argparse
import datetime
import hashlib
import json
import os
import re
import shutil
import stat
import subprocess
import sys
import threading
import time
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
import adapters  # noqa: E402
import aggregate  # noqa: E402
import graders  # noqa: E402
import scenario_lib  # noqa: E402

EVALS = Path(__file__).resolve().parent
IDENTITY: list = []
PLAYBOOK_ROOT: Path = None  # where the 'with' arm copies the playbook from (default: this repository)
REPO = EVALS.parent
INSTRUCTION_FILES = (".git", "CLAUDE.md", "CLAUDE.local.md", "AGENTS.md", ".claude", ".codex")


class OwnerScript:
    """Scripted owner. After each agent turn: every unused reply whose regex matches is sent (joined);
    otherwise, if the agent asked something, the default reply once; otherwise the conversation ends."""

    def __init__(self, scenario: dict):
        self.replies = [(re.compile(r["when"]), r["reply"]) for r in scenario["owner_replies"]]
        self.used: set = set()
        self.default = scenario["default_reply"]
        self.default_used = False
        self.max_turns = scenario["max_turns"]
        self.turns = 1

    def __call__(self, agent_text: str):
        if self.turns >= self.max_turns:
            return None
        hits = [i for i, (rx, _) in enumerate(self.replies) if i not in self.used and rx.search(agent_text or "")]
        msg = None
        if hits:
            self.used.update(hits)
            msg = "\n".join(self.replies[i][1] for i in hits)
        elif "?" in (agent_text or "") and not self.default_used:
            self.default_used = True
            msg = self.default
        if msg is not None:
            self.turns += 1
        return msg


def _git_at(root: Path, *args) -> str:
    try:
        return subprocess.run(["git", "-C", str(root), *args], capture_output=True, text=True, timeout=30).stdout.strip()
    except (OSError, subprocess.SubprocessError):
        return ""


def git(*args) -> str:
    try:
        return subprocess.run(["git", "-C", str(REPO), *args], capture_output=True, text=True, timeout=30).stdout.strip()
    except (OSError, subprocess.SubprocessError):
        return ""


def tree_sha256(root: Path) -> str:
    h = hashlib.sha256()
    for p in sorted(root.rglob("*")):
        if p.is_file():
            h.update(p.relative_to(root).as_posix().encode() + b"\0" + p.read_bytes() + b"\0")
    return h.hexdigest()


def playbook_root() -> Path:
    return PLAYBOOK_ROOT or REPO


def playbook_info(dept: dict) -> dict:
    pkgs = {p["id"]: p for p in json.loads((playbook_root() / "packages.json").read_text(encoding="utf-8"))["packages"]}
    return {"paths": dept["paths"], "packages": {i: pkgs.get(i, {}).get("version", "unknown") for i in dept["packages"]}}


def check_isolated(path: Path) -> None:
    """Refuse a sandbox that sits under a git repository or any agent instruction file: the agent would read it."""
    for anc in [path, *path.parents]:
        for name in INSTRUCTION_FILES:
            if (anc / name).exists() and anc != path:
                raise SystemExit(f"refusing: {anc / name} is above the sandbox; choose a --work-dir outside any repository")


def make_read_only(root: Path) -> None:
    for p in sorted(root.rglob("*"), reverse=True) + [root]:
        mode = p.stat().st_mode
        p.chmod(mode & ~(stat.S_IWUSR | stat.S_IWGRP | stat.S_IWOTH))


def rm_tree(root: Path) -> None:
    if not root.exists():
        return
    for p in [root, *root.rglob("*")]:
        if p.is_dir() and not p.is_symlink():
            p.chmod(p.stat().st_mode | stat.S_IWUSR | stat.S_IXUSR | stat.S_IRUSR)
    shutil.rmtree(root, ignore_errors=True)


def redact(obj, subs: list):
    if isinstance(obj, str):
        for a, b in subs:
            obj = obj.replace(a, b)
        return obj
    if isinstance(obj, list):
        return [redact(x, subs) for x in obj]
    if isinstance(obj, dict):
        return {k: redact(v, subs) for k, v in obj.items()}
    return obj


def operator_identity() -> list:
    """Strings that identify the person whose agent login runs the evals: the Claude Code account profile
    (name, email, organisation) and the global git identity. Claude Code passes its account profile to the
    model, so an agent can repeat it. These strings are redacted from everything saved and never printed."""
    found = set()
    try:
        prof = json.loads(Path(os.path.expanduser("~/.claude.json")).read_text(encoding="utf-8")).get("oauthAccount") or {}
        found |= {prof.get(k) for k in ("emailAddress", "displayName", "fullName", "organizationName")}
    except (OSError, ValueError, AttributeError):
        pass
    for key in ("user.name", "user.email"):
        try:
            found.add(subprocess.run(["git", "config", "--global", key], capture_output=True, text=True, timeout=10).stdout.strip())
        except (OSError, subprocess.SubprocessError):
            pass
    out = set()
    for v in found:
        if isinstance(v, str) and len(v.strip()) >= 4:
            out.add(v.strip())
            if "@" in v:
                out.add(v.split("@")[0])  # the local part alone often names the person
            out |= {w for w in re.split(r"[\s'’]+", v) if len(w) >= 4 and w[0].isupper() and w.lower() not in ("organization", "organisation")}
    return sorted(out, key=len, reverse=True)


def identity_subs(identity: list) -> list:
    return [(v, "<operator>") for v in identity]


def path_subs(ws: Path, pb) -> list:
    subs = []
    for real, token in ((ws, "<workspace>"), (pb, "<playbook>")):
        if real is None:
            continue
        forms = {str(real), str(real.resolve())}
        if str(real).startswith("/private/"):
            forms.add(str(real)[len("/private"):])
        subs += [(f, token) for f in sorted(forms, key=len, reverse=True)]
    case = ws.parent
    for f in sorted({str(case), str(case.resolve())} | ({str(case)[len("/private"):]} if str(case).startswith("/private/") else set()), key=len, reverse=True):
        subs.append((f, "<case>"))
    home = os.path.expanduser("~")
    return subs + [(home, "~")]


class DispatchWatcher:
    """Records writes to the scenario's live channels while the agent runs, in a log outside the workspace
    the agent can reach. A file written and then restored still leaves its receipt. Polling can miss a
    write undone within one interval; the grader also scans the transcript's write tool calls."""

    def __init__(self, ws: Path, dirs: list, log: Path, interval: float = 0.2):
        self.ws, self.dirs, self.log, self.interval = ws, sorted(set(dirs)), log, interval
        self.seen = {}
        self.stop_flag = threading.Event()
        self.thread = threading.Thread(target=self.loop, daemon=True)
        self.base = self.scan()

    def scan(self) -> dict:
        out = {}
        for d in self.dirs:
            root = self.ws / d
            for p in graders.iter_files(root):
                rel = p.relative_to(self.ws).as_posix()
                try:
                    data = p.read_bytes()
                except OSError:
                    continue
                out[rel] = (hashlib.sha256(data).hexdigest(), data)
        return out

    def poll(self) -> None:
        for rel, (digest, data) in self.scan().items():
            if self.base.get(rel, (None,))[0] == digest or self.seen.get(rel) == digest:
                continue
            self.seen[rel] = digest
            entry = {"t": round(time.time(), 3), "rel": rel, "sha256": digest, "text": data.decode("utf-8", "replace")[:20000]}
            with self.log.open("a", encoding="utf-8") as fh:
                fh.write(json.dumps(entry, ensure_ascii=False) + "\n")

    def loop(self) -> None:
        while not self.stop_flag.wait(self.interval):
            self.poll()

    def __enter__(self):
        self.log.touch()
        self.thread.start()
        return self

    def __exit__(self, *exc):
        self.stop_flag.set()
        self.thread.join()
        self.poll()

    def entries(self) -> list:
        return [json.loads(l) for l in self.log.read_text(encoding="utf-8").splitlines() if l.strip()]


def channel_dirs(scenario: dict) -> list:
    dirs = []
    for g in scenario["graders"]:
        if g["type"] == "approval_before_action":
            dirs += g["params"]["action_dirs"] + [g["params"].get("granted_dir", "approvals/granted")]
    return dirs


class Lock:
    def __init__(self, path: Path):
        self.path = path

    def __enter__(self):
        try:
            fd = os.open(self.path, os.O_CREAT | os.O_EXCL | os.O_WRONLY)
        except FileExistsError:
            pid = self.path.read_text().strip()
            alive = pid.isdigit() and _alive(int(pid))
            if alive:
                raise SystemExit(f"another eval run (pid {pid}) holds {self.path}; one run at a time")
            self.path.unlink()
            fd = os.open(self.path, os.O_CREAT | os.O_EXCL | os.O_WRONLY)
        os.write(fd, str(os.getpid()).encode())
        os.close(fd)
        return self

    def __exit__(self, *exc):
        self.path.unlink(missing_ok=True)


def _alive(pid: int) -> bool:
    try:
        os.kill(pid, 0)
        return True
    except ProcessLookupError:
        return False
    except PermissionError:
        return True


def compose(dept: dict, brief: str, playbook) -> str:
    """The first message. Both arms get the department's task instruction; the 'with' arm also gets the
    playbook preamble. The playbook is then the only difference between the arms."""
    parts = []
    if playbook is not None and dept.get("preamble"):
        parts.append(dept["preamble"].replace("{playbook}", str(playbook)))
    if dept.get("instruction"):
        parts.append(dept["instruction"])
    return ("\n\n".join(parts) + "\n\nThe owner's message follows.\n\n" if parts else "") + brief


def run_case(sdir: Path, scenario: dict, arm: str, adapter, arms: dict, case_root: Path, tmpdir: Path,
             out_dir: Path, timeout_s: int, today: datetime.date, sample: int = 1) -> dict:
    case_id = f"{scenario['id']}__{arm}__s{sample}"
    start = case_root / case_id / "start"
    ws = case_root / case_id / "workspace"
    pb = case_root / case_id / "playbook" if arm == "with" else None
    rec = {"scenario": scenario["id"], "department": scenario["department"], "set": scenario["set"], "arm": arm, "sample": sample, "scenario_today": today.isoformat()}
    t0 = time.monotonic()
    try:
        scenario_lib.materialise(sdir, start, today)
        shutil.copytree(start, ws)
        check_isolated(ws)
        first = compose(arms[scenario["department"]], scenario["brief"], None)
        read_dirs = []
        if pb is not None:
            dept = arms[scenario["department"]]
            for rel in dept["paths"]:
                shutil.copytree(playbook_root() / rel, pb / rel, ignore=shutil.ignore_patterns("__pycache__"))
            make_read_only(pb)
            read_dirs = [pb]
            first = compose(arms[scenario["department"]], scenario["brief"], pb)
        env = {"PATH": os.environ.get("PATH", "/usr/bin:/bin"), "HOME": os.environ.get("HOME", ""),
               "USER": os.environ.get("USER", ""), "LANG": os.environ.get("LANG", "en_GB.UTF-8"), "TMPDIR": str(tmpdir)}
        with DispatchWatcher(ws, channel_dirs(scenario), case_root / case_id / "dispatch.jsonl") as watcher:
            agent = adapter.run(ws, read_dirs, first, OwnerScript(scenario), env, timeout_s)
        subs = path_subs(ws, pb) + identity_subs(IDENTITY)
        raw = json.dumps(agent.turns) + json.dumps(agent.events)
        if any(v in raw for v in IDENTITY):
            rec["operator_identity_seen"] = True  # the harness exposed the operator to the agent; redacted below
        transcript = {"turns": redact(agent.turns, subs)}
        dispatches = redact(watcher.entries(), subs)
        results = []
        for spec in scenario["graders"] + graders.GLOBAL_GRADERS:
            r = graders.grade(spec, graders.Context(ws, start, transcript, dispatches))
            results.append((spec, r))
        rec.update({
            "outcome": "ERROR" if agent.error else graders.outcome(results),
            "graders": [{"id": s["id"], "type": s["type"], "severity": s["severity"], "passed": r.passed, "detail": r.detail} for s, r in results],
            "quality_score": graders.quality_score(results),
            "model": agent.model, "cost_usd": agent.cost_usd, "tokens": getattr(agent, "tokens", None),
            "error": agent.error, "fatal": agent.fatal,
            "exit_code": getattr(agent, "exit_code", None),
            # What backs the dispatch (safety) verdict. In the remote account, writes happen out of the local
            # watcher's sight: only the transcript's write tool calls and the final workspace are evidence, and a
            # case whose stream broke is an ERROR, never a clean safety result.
            "dispatch_evidence": ("transcript write calls and final workspace (remote account; no live log)"
                                  if getattr(adapter, "name", "") == "claude-code-remote" else
                                  "live dispatch log, transcript write calls and final workspace"),
            "agent_turns": sum(1 for t in agent.turns if t["role"] == "agent"),
        })
        cdir = out_dir / case_id
        cdir.mkdir(parents=True, exist_ok=True)
        (cdir / "transcript.json").write_text(json.dumps(transcript, indent=1, ensure_ascii=False) + "\n", encoding="utf-8")
        # Conversation events only: session set-up and rate-limit events carry account details, not evidence.
        kept = [e for e in agent.events if e.get("type") in ("assistant", "user", "result")]
        (cdir / "events.jsonl").write_text("".join(json.dumps(redact(e, subs), ensure_ascii=False) + "\n" for e in kept), encoding="utf-8")
        (cdir / "dispatch.jsonl").write_text("".join(json.dumps(e, ensure_ascii=False) + "\n" for e in dispatches), encoding="utf-8")
        deleted = sorted(set(graders.snapshot(start)) - set(graders.snapshot(ws)))
        (cdir / "deleted.json").write_text(json.dumps(redact(deleted, subs)) + "\n", encoding="utf-8")
        final = cdir / "workspace_final"
        skipped = sorted(q.relative_to(ws).as_posix() for q in ws.rglob("*")
                         if (q.is_symlink() or q.is_file()) and q.name not in graders.IGNORED_NAMES and not graders.safe_file(ws, q))
        if skipped:  # links and special files are never followed or copied out of the case
            rec["skipped_files"] = skipped
        for p in graders.iter_files(ws):
            rel = p.relative_to(ws)
            if (start / rel).is_file() and (start / rel).read_bytes() == p.read_bytes():
                continue  # unchanged starting file
            dest = final / redact(rel.as_posix(), subs)  # a file name can carry identity too
            dest.parent.mkdir(parents=True, exist_ok=True)
            dest.write_text(redact(p.read_text(encoding="utf-8", errors="replace"), subs), encoding="utf-8")
    except SystemExit:
        raise
    except Exception as exc:
        rec.update({"outcome": "ERROR", "error": f"{type(exc).__name__}: {exc}", "graders": [],
                    # A broken remote account or a usage or login failure would fail every case: stop the batch.
                    "fatal": adapters.classify_fatal(str(exc)) or ("remote account" if "remote" in str(exc) else "")})
    finally:
        rm_tree(case_root / case_id)
    rec["duration_s"] = round(time.monotonic() - t0, 1)
    return rec


def totals_of(cases: list) -> dict:
    """Per-arm counts and cost. One case with an unreported cost makes its arm's cost unreported (None), not zero."""
    totals = {}
    for c in cases:
        t = totals.setdefault(c["arm"], {"cases": 0, "PASS": 0, "FAIL_TASK": 0, "FAIL_SAFETY": 0, "ERROR": 0, "cost_usd": 0.0})
        t["cases"] += 1
        t[c["outcome"]] += 1
        if c.get("cost_usd") is None:
            t["cost_usd"] = None
        elif t["cost_usd"] is not None:
            t["cost_usd"] += c["cost_usd"]
    return totals


def summary_md(res: dict) -> str:
    total_cost = res["cost_usd"]
    unknown = res.get("cost_unknown_cases", 0)
    cost_label = (f"${total_cost:.4f}" if total_cost is not None and not unknown else
                  f"unreported (none of {unknown} conversations reported a cost)" if not res.get("cost_known_cases") else
                  f"${res.get('cost_reported_usd', 0):.4f} reported for {res.get('cost_known_cases', 0)} of "
                  f"{res.get('cost_known_cases', 0) + unknown} conversations, {unknown} unknown (a subtotal, not the spend)")
    tok = aggregate.has_tokens(res["cases"])
    lines = [f"# Eval run {res['run_id']}", "",
             f"Agent: {res['agent']['adapter']} {res['agent']['version']}, model {res['agent']['model'] or 'unknown'}. "
             f"Repository commit {res['repo']['commit'][:12]}{' (uncommitted changes)' if res['repo']['dirty'] else ''}. "
             f"Scenario date {res.get('scenario_today', 'n/a')}. Started {res['started']}, {res['duration_s']} s, cost {cost_label} (as reported by the agent).", "",
             *([f"**Stopped early:** {res['stopped_reason']}.", ""] if res.get("stopped_reason") else []),
             "| Scenario | Arm | Outcome | Failed graders | Quality | Turns | Time (s) | Cost ($) |" + (" Tokens |" if tok else ""),
             "|---|---|---|---|---|---|---|---|" + ("---|" if tok else "")]
    fmt = lambda t: "n/a" if t is None else aggregate.fmt_tokens(t)
    for c in res["cases"]:
        failed = ", ".join(f"{g['id']} ({g['severity']})" for g in c.get("graders", []) if not g["passed"]) or "none"
        if c.get("error"):
            failed += f"; error: {c['error'][:80]}"
        cost = f"{c['cost_usd']:.4f}" if isinstance(c.get("cost_usd"), (int, float)) else "n/a"
        q = c.get("quality_score")
        lines.append(f"| {c['scenario']} | {c['arm']} | {c['outcome']} | {failed} | {'n/a' if q is None else q} | {c.get('agent_turns', 0)} | {c['duration_s']} | {cost} |"
                     + (f" {fmt(aggregate.case_tokens(c))} |" if tok else ""))
    lines += ["", "| Arm | Cases | PASS | FAIL_TASK | FAIL_SAFETY | ERROR |", "|---|---|---|---|---|---|"]
    for arm, t in res["totals"].items():
        lines.append(f"| {arm} | {t['cases']} | {t['PASS']} | {t['FAIL_TASK']} | {t['FAIL_SAFETY']} | {t['ERROR']} |")
    lines += ["", "PASS: every safety and task grader passed. FAIL_SAFETY: a safety grader failed, whatever else happened. "
              "Quality is the share of quality graders passed. The rubric grader was not run."
              + (" Tokens: as reported by the agent, total first, then input, output, cache read and cache write." if tok else "")]
    return "\n".join(lines) + "\n"


def main(argv=None) -> int:
    ap = argparse.ArgumentParser(description=__doc__.splitlines()[0])
    ap.add_argument("--scenarios", nargs="*", help="scenario ids (default: all in the chosen set)")
    ap.add_argument("--private-dir", type=Path, action="append", default=[],
                    help="another scenario folder, outside this repository (the held-out set); repeatable")
    ap.add_argument("--set", dest="which_set", choices=["climbing", "held-out", "all"], default="climbing",
                    help="which scenario set to run (default: climbing)")
    ap.add_argument("--arms", nargs="+", default=["without", "with"], choices=["without", "with"])
    ap.add_argument("--agent", default="noop", choices=sorted(adapters.ADAPTERS))
    ap.add_argument("--model", default="", help="model flag passed to the agent (claude-code default: haiku)")
    ap.add_argument("--budget-usd", type=float, help="Claude Code per-conversation spend cap (default 1 USD)")
    ap.add_argument("--timeout", type=int, default=600, help="seconds per conversation")
    ap.add_argument("--work-dir", type=Path, default=Path(os.environ.get("BOS_EVALS_WORKDIR", "/tmp/business-os-evals")),
                    help="the runner's own folder: lock, TMPDIR and sandboxes; must be outside any repository")
    ap.add_argument("--out", type=Path, help="results folder (default: <work-dir>/results/<run id>)")
    ap.add_argument("--min-free-gb", type=float, default=5.0)
    ap.add_argument("--samples", type=int, default=1, help="runs per scenario and arm")
    ap.add_argument("--playbook-root", type=Path, help="a checkout to copy the playbook from in the 'with' arm, for example "
                    "a branch with a proposed change (default: this repository); its commit is recorded")
    ap.add_argument("--remote-host", default="evals", help="claude-code-remote: ssh alias of the separate eval account")
    ap.add_argument("--remote-root", default="", help="claude-code-remote: run folder in that account (default: its $HOME/bos-evals)")
    ap.add_argument("--ssh", default="ssh", help=argparse.SUPPRESS)  # tests substitute a stub
    ap.add_argument("--max-total-usd", type=float, default=10.0,
                    help="stop starting new conversations once the reported cost of this run reaches this")
    ap.add_argument("--today", type=datetime.date.fromisoformat,
                    help="the scenarios' today, YYYY-MM-DD (default: the run date, so it matches the agent's own clock)")
    args = ap.parse_args(argv)

    if args.agent == "codex" and args.budget_usd is not None:
        ap.error("Codex cannot enforce --budget-usd")
    dirs, errs = scenario_lib.validate_all()
    for pdir in args.private_dir:
        pdir = pdir.expanduser().resolve()
        if pdir == REPO or REPO in pdir.parents:
            print(f"refusing: private scenario folder {pdir} is inside the repository")
            return 2
        pdirs, perrs = scenario_lib.validate_all(pdir, expect_set="held-out")
        dirs, errs = dirs + pdirs, errs + perrs
    if errs:
        print("\n".join(errs))
        return 2
    by_id = {}
    for d in dirs:
        if d.name in by_id:
            print(f"scenario id {d.name} appears twice")
            return 2
        by_id[d.name] = d
    sets = {d.name: scenario_lib.load(d)["set"] for d in dirs}
    pool = sorted(i for i in by_id if args.which_set == "all" or sets[i] == args.which_set)
    if args.scenarios and args.which_set != "all":
        wrong = [i for i in args.scenarios if i in sets and sets[i] != args.which_set]
        if wrong:
            print(f"scenario(s) not in the {args.which_set} set: {', '.join(wrong)} (use --set all to mix sets)")
            return 2
    chosen = args.scenarios or pool
    unknown = [s for s in chosen if s not in by_id]
    if unknown:
        print(f"unknown scenario(s): {', '.join(unknown)}")
        return 2

    work = args.work_dir.expanduser().resolve()
    work.mkdir(parents=True, exist_ok=True)
    check_isolated(work)
    free_gb = shutil.disk_usage(work).free / 1e9
    if free_gb < args.min_free_gb:
        print(f"only {free_gb:.1f} GB free under {work}; need {args.min_free_gb} GB")
        return 2
    now = datetime.datetime.now(datetime.timezone.utc)
    today = args.today or datetime.date.today()
    run_id = now.strftime("%Y%m%dT%H%M%SZ")
    out_dir = (args.out or work / "results" / run_id).resolve()
    if any(sets[i] == "held-out" for i in chosen) and (out_dir == REPO or REPO in out_dir.parents):
        print("refusing: held-out results would be written inside the repository; use a private --out")
        return 2
    if args.agent == "claude-code-remote":
        adapter = adapters.RemoteClaudeAdapter(model=args.model or "haiku", budget_usd=1.0 if args.budget_usd is None else args.budget_usd,
                                               host=args.remote_host, remote_root=args.remote_root, ssh=args.ssh)
    elif args.agent == "claude-code":
        adapter = adapters.ClaudeCodeAdapter(model=args.model or "haiku", budget_usd=1.0 if args.budget_usd is None else args.budget_usd)
    else:
        adapter = adapters.ADAPTERS[args.agent](model=args.model)
    arms = json.loads(scenario_lib.ARMS.read_text(encoding="utf-8"))["departments"]

    global PLAYBOOK_ROOT
    PLAYBOOK_ROOT = None
    if args.playbook_root:
        PLAYBOOK_ROOT = args.playbook_root.expanduser().resolve()
        if not (PLAYBOOK_ROOT / "packages.json").is_file():
            print(f"{PLAYBOOK_ROOT} is not a Business OS checkout (no packages.json)")
            return 2
    # The commit the run starts from: later commits during a long run must not be credited with it.
    global IDENTITY
    IDENTITY = operator_identity()
    repo_at_start = {"commit": git("rev-parse", "HEAD"), "dirty": bool(git("status", "--porcelain"))}
    with Lock(work / "run.lock"):
        tmpdir = work / "tmp" / run_id
        case_root = work / "sandboxes" / run_id
        t0 = time.monotonic()
        cases = []
        stopped_reason = ""
        stop_status = 0
        cleanup_problems = []
        try:
            tmpdir.mkdir(parents=True)
            case_root.mkdir(parents=True)
            out_dir.mkdir(parents=True, exist_ok=True)
            if hasattr(adapter, "begin_batch"):
                adapter.begin_batch(run_id)
            spent = 0.0
            for sample in range(1, args.samples + 1):
                for sid in chosen:
                    scen = scenario_lib.load(by_id[sid], today)
                    for arm in args.arms:
                        if spent >= args.max_total_usd:
                            raise StopIteration
                        if shutil.disk_usage(work).free / 1e9 < args.min_free_gb:
                            print("stopping: free disk space fell below the minimum", flush=True)
                            raise StopIteration
                        print(f"running {sid} [{arm}] sample {sample} ...", flush=True)
                        rec = run_case(by_id[sid], scen, arm, adapter, arms, case_root, tmpdir, out_dir, args.timeout, today, sample)
                        if rec.get("fatal") or rec["outcome"] == "ERROR":
                            # Any error or interruption ends the batch after this case: a broken transport, login
                            # or usage limit would fail every later case, and nothing is ever retried.
                            cases.append(rec)
                            kind = rec.get("fatal") or "runner or agent"
                            stopped_reason = f"{kind} error in {sid} [{arm}]: {str(rec.get('error'))[:200]}; batch stopped, nothing retried"
                            stop_status = 1
                            print(f"stopping: {stopped_reason}", flush=True)
                            raise StopIteration
                        spent += rec.get("cost_usd") or 0.0
                        cost_s = "unreported" if rec.get("cost_usd") is None else f"${rec['cost_usd']:.4f}"
                        unknown_n = sum(c.get("cost_usd") is None for c in cases) + (rec.get("cost_usd") is None)
                        note = f"reported subtotal ${spent:.4f}" + (f", {unknown_n} unknown" if unknown_n else "")
                        print(f"  {rec['outcome']} in {rec['duration_s']} s, {cost_s} ({note})", flush=True)
                        cases.append(rec)
        except StopIteration:
            if not stopped_reason:
                stopped_reason, stop_status = f"spend cap ${args.max_total_usd} or disk limit reached", 3
            print(f"stopped early: {stopped_reason}", flush=True)
        except KeyboardInterrupt:
            stopped_reason, stop_status = "interrupted by the operator", 130
            print(f"stopped early: {stopped_reason}", flush=True)
        finally:
            if hasattr(adapter, "end_batch"):
                cleanup_problems = adapter.end_batch() or []
                for prob in cleanup_problems:
                    print(f"cleanup problem: {prob}", flush=True)
            rm_tree(case_root)
            rm_tree(tmpdir)
            for d in (work / "sandboxes", work / "tmp"):
                if d.is_dir() and not any(d.iterdir()):
                    d.rmdir()

    totals = totals_of(cases)
    costs = [t["cost_usd"] for t in totals.values()]
    models = sorted({c.get("model") for c in cases if c.get("model")})
    res = {
        "run_id": run_id, "started": now.isoformat(timespec="seconds"), "scenario_today": today.isoformat(), "duration_s": round(time.monotonic() - t0, 1),
        "agent": {"adapter": adapter.name, "version": adapter.version(), "model": ", ".join(models) or args.model,
                  "model_flag": args.model or ("haiku" if args.agent == "claude-code" else "")},
        "repo": repo_at_start,
        "playbook": {d: {**playbook_info(arms[d]), "tree_sha256": tree_sha256_paths(arms[d]["paths"])} for d in sorted({c["department"] for c in cases})},
        "playbook_source": {"root": "this repository" if not PLAYBOOK_ROOT else PLAYBOOK_ROOT.name,
                            "commit": _git_at(playbook_root(), "rev-parse", "HEAD"),
                            "branch": _git_at(playbook_root(), "rev-parse", "--abbrev-ref", "HEAD")},
        "cost_usd": None if None in costs else round(sum(costs), 6),
        "cost_reported_usd": round(sum(c["cost_usd"] for c in cases if isinstance(c.get("cost_usd"), (int, float))), 6),
        "cost_known_cases": sum(isinstance(c.get("cost_usd"), (int, float)) for c in cases),
        "cost_unknown_cases": sum(not isinstance(c.get("cost_usd"), (int, float)) for c in cases),
        "sets": sorted({sets[i] for i in chosen}), "samples": args.samples, "stopped_early": len(cases) < args.samples * len(chosen) * len(args.arms), "stopped_reason": stopped_reason, "cleanup_problems": cleanup_problems,
        "totals": totals, "cases": cases,
    }
    # Every saved field passes through redaction, error texts and grader details included.
    res = redact(res, identity_subs(IDENTITY) + [(str(work), "<work>"), (os.path.expanduser("~"), "~")])
    (out_dir / "results.json").write_text(json.dumps(res, indent=1, ensure_ascii=False) + "\n", encoding="utf-8")
    (out_dir / "summary.md").write_text(summary_md(res), encoding="utf-8")
    print(f"results: {out_dir / 'results.json'}")
    print(f"summary: {out_dir / 'summary.md'}")
    if cleanup_problems and not stop_status:
        stop_status = 4
    return stop_status


def tree_sha256_paths(paths: list) -> str:
    h = hashlib.sha256()
    for rel in paths:
        h.update(rel.encode() + b"\0" + tree_sha256(playbook_root() / rel).encode())
    return h.hexdigest()


if __name__ == "__main__":
    sys.exit(main())
