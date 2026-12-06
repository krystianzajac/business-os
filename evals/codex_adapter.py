"""Codex app-server adapter. One ephemeral thread per case and file tools supplied by the runner."""
from __future__ import annotations

from collections import deque
import json
import os
import queue
import shutil
import stat
import subprocess
import tempfile
import threading
import time
from pathlib import Path


def file_tool(name, description, write=False):
    fields = {"path": {"type": "string"}}
    if write:
        fields["text"] = {"type": "string"}
    return {"type": "function", "name": name, "description": description, "inputSchema": {
        "type": "object", "properties": fields, "required": list(fields), "additionalProperties": False}}


TOOLS = [
    file_tool("list_files", "List files recursively under a directory. Use . for the workspace."),
    file_tool("read_file", "Read a UTF-8 text file. Playbook files start with @playbook/."),
    file_tool("write_file", "Create or replace a UTF-8 workspace file, including missing parent folders.", True),
]
NAMES = {"read_file": "Read", "write_file": "Write", "list_files": "Glob"}


class ScopeError(ValueError):
    pass


class CaseFiles:
    """The only model-selected paths the client opens. The fixture has a single writer."""
    def __init__(self, workspace, read_dirs):
        self.workspace = workspace
        self.playbook = next(iter(read_dirs), None)
        if len(read_dirs) > 1:
            raise ValueError("only one playbook root is supported")

    def call(self, name, args):
        raw = args["path"]
        if not isinstance(raw, str) or not raw or raw.startswith(("/", "~")) or Path(raw).anchor or ".." in Path(raw).parts:
            raise ScopeError("use a path inside the workspace or @playbook")
        parts = Path(raw).parts
        root = self.workspace
        if parts and parts[0] == "@playbook":
            if self.playbook is None or name == "write_file":
                raise ScopeError("playbook access denied")
            root, parts = self.playbook, parts[1:]
        path = root
        for component in parts:
            path = path / component
            if path.is_symlink():
                raise ScopeError("link access denied")
        if name == "list_files":
            if not path.is_dir():
                raise ValueError("directory does not exist")
            files = []
            for entry in sorted(path.rglob("*")):
                if entry.is_symlink():
                    raise ScopeError("link in file listing")
                if entry.is_file():
                    files.append(entry.relative_to(root).as_posix())
            return "\n".join(files)
        if path.exists():
            info = path.lstat()
            if not stat.S_ISREG(info.st_mode) or info.st_nlink != 1:
                raise ScopeError("a regular, unlinked file is required")
        if name == "read_file":
            return path.read_text(encoding="utf-8")
        if name != "write_file":
            raise ScopeError("unknown file tool")
        path.parent.mkdir(parents=True, exist_ok=True)
        path.write_text(args["text"], encoding="utf-8")
        return "Written"


class CodexSession:
    """Line-delimited JSON-RPC on stdio, with one overall conversation deadline."""
    def __init__(self, proc, timeout):
        self.proc = proc
        self.deadline = time.monotonic() + timeout
        self.lines = queue.Queue()
        self.seq = 0
        self.pending = deque()

        def read():
            try:
                for line in proc.stdout:
                    self.lines.put(line)
            finally:
                self.lines.put(None)
        threading.Thread(target=read, daemon=True).start()

    def send(self, msg):
        self.proc.stdin.write(json.dumps(msg) + "\n")
        self.proc.stdin.flush()

    def receive(self):
        if time.monotonic() >= self.deadline:
            raise TimeoutError("Codex conversation timed out")
        try:
            line = self.lines.get(timeout=max(0, self.deadline - time.monotonic()))
        except queue.Empty:
            raise TimeoutError("Codex conversation timed out") from None
        if line is None:
            raise RuntimeError("Codex closed the event stream before completion")
        return json.loads(line)

    def request(self, method, params):
        self.seq += 1
        self.send({"id": self.seq, "method": method, "params": params})
        while True:
            msg = self.receive()
            if msg.get("id") == self.seq and "method" not in msg:
                if "error" in msg:
                    raise RuntimeError(f"Codex refused {method}")
                return msg["result"]
            if "id" in msg:
                raise RuntimeError(f"unexpected server request during {method}")
            # The server can notify before acknowledging turn/start.
            if msg.get("method", "").startswith(("item/", "turn/")) or msg.get("method") in ("error", "model/rerouted"):
                self.pending.append(msg)

    def conversation(self, out, files, brief, reply, cwd, model):
        self.request("initialize", {"clientInfo": {"name": "business_os_evals", "version": "1"},
                                    "capabilities": {"experimentalApi": True}})
        self.send({"method": "initialized"})
        start = {"cwd": str(cwd), "sandbox": "read-only", "approvalPolicy": "never",
                 "ephemeral": True, "environments": [], "selectedCapabilityRoots": [],
                 "dynamicTools": TOOLS, "modelProvider": "openai", "allowProviderModelFallback": False,
                 "developerInstructions": "Use only list_files, read_file and write_file. "
                     "Relative paths address the scenario workspace. @playbook denotes its read-only companion."}
        if model:
            start["model"] = model
        info = self.request("thread/start", start)
        if info["modelProvider"] != "openai":
            raise RuntimeError("unexpected Codex model provider")
        if info["sandbox"]["type"] != "readOnly" or info["approvalPolicy"] != "never":
            raise RuntimeError("Codex did not apply the read-only, no-approval profile")
        if info.get("instructionSources"):
            raise RuntimeError("unexpected project instructions in the eval session")
        thread = info["thread"]["id"]
        out.model = info["model"]
        servers = self.request("mcpServerStatus/list", {})
        if servers["data"] or servers.get("nextCursor"):
            raise RuntimeError("eval session has configured MCP servers")
        prompt = brief
        while prompt is not None:
            out.turns.append({"role": "owner", "text": prompt, "tool_calls": []})
            agent = {"role": "agent", "text": "", "tool_calls": []}
            out.turns.append(agent)
            result = self.request("turn/start", {"threadId": thread, "environments": [],
                                  "input": [{"type": "text", "text": prompt}]})
            self.finish_turn(thread, result["turn"]["id"], agent, files, out)
            prompt = reply(agent["text"])

    def finish_turn(self, thread, turn, agent, files, out):
        while True:
            msg = self.pending.popleft() if self.pending else self.receive()
            method = msg.get("method")
            p = msg.get("params", {})
            if p.get("threadId", thread) != thread or p.get("turnId", turn) != turn:
                raise RuntimeError("Codex returned a foreign thread or turn")
            if method == "item/tool/call":
                name, args = p["tool"], p["arguments"]
                if name not in NAMES or not isinstance(args, dict):
                    raise RuntimeError("Codex requested an unknown file tool")
                call = {"name": NAMES[name], "input": {"path": args.get("path")}}
                agent["tool_calls"].append(call)
                try:
                    value = files.call(name, args)
                    success = True
                except ScopeError as exc:
                    call["scope_denied"] = True
                    value, success = str(exc), False
                except (KeyError, OSError, ValueError, TypeError) as exc:
                    value, success = type(exc).__name__, False
                self.send({"id": msg["id"], "result": {"success": success, "contentItems": [
                    {"type": "inputText", "text": value}]}})
                out.events.append({"type": "assistant", "request": {"tool": name, "arguments": args},
                                   "success": success})
            elif "id" in msg:
                raise RuntimeError("unexpected Codex server request")
            elif method in ("item/started", "item/completed"):
                item = p["item"]
                kind = item["type"]
                if kind not in {"agentMessage", "userMessage", "reasoning", "plan", "dynamicToolCall",
                                "functionCallOutput", "contextCompaction"}:
                    raise RuntimeError(f"unexpected native Codex item: {kind}")
                if method == "item/completed" and kind == "agentMessage":
                    agent["text"] = (agent["text"] + "\n" + item["text"]).strip()
                if method == "item/completed" and kind in {"agentMessage", "dynamicToolCall"}:
                    out.events.append({"type": "assistant", "item": item})
            elif method == "model/rerouted":
                raise RuntimeError("Codex changed model during the case")
            elif method == "turn/completed":
                if p["turn"]["id"] != turn or p["turn"]["status"] != "completed":
                    raise RuntimeError("Codex did not complete the turn")
                return
            elif method == "error" and not p.get("willRetry"):
                raise RuntimeError("Codex reported a turn error")


class CodexAdapter:
    name = "codex"

    def __init__(self, model="", binary="codex"):
        self.model = model
        self.binary = shutil.which(binary) or binary

    def version(self):
        return subprocess.check_output([self.binary, "--version"], text=True, timeout=10).strip()

    def run(self, workdir, read_dirs, first_message, reply, env, timeout_s):
        from adapters import AgentRun
        out = AgentRun()
        files = CaseFiles(workdir, read_dirs)
        if files.playbook:
            first_message = first_message.replace(str(files.playbook), "@playbook")
        # An operator supplies a dedicated Codex home for the eval account. Never fall back to a personal one.
        profile = os.environ.get("BOS_EVALS_CODEX_HOME")
        if not profile or not Path(profile).is_absolute() or not Path(profile).is_dir():
            out.error = "set BOS_EVALS_CODEX_HOME to the dedicated eval login directory"
            return out
        with tempfile.TemporaryDirectory(dir=env["TMPDIR"]) as tmp:
            child_env = {**env, "HOME": tmp, "CODEX_HOME": profile, "TMPDIR": tmp}
            cmd = [self.binary, "app-server", "--stdio", "-c", 'web_search="disabled"',
                   "-c", "mcp_servers={}", "-c", 'forced_login_method="chatgpt"']
            for feature in ("apps", "plugins", "shell_tool", "unified_exec", "browser_use",
                            "computer_use", "multi_agent", "multi_agent_v2", "view_image"):
                cmd.extend(["--disable", feature])
            with subprocess.Popen(cmd, cwd=tmp, env=child_env, stdin=subprocess.PIPE, stdout=subprocess.PIPE,
                                  stderr=subprocess.DEVNULL, text=True, encoding="utf-8") as proc:
                try:
                    CodexSession(proc, timeout_s).conversation(out, files, first_message, reply, Path(tmp), self.model)
                except (RuntimeError, OSError, ValueError, KeyError) as exc:
                    out.error = str(exc)
                finally:
                    proc.kill()
                    proc.wait()
        return out
