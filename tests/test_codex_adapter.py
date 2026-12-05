"""Offline file-boundary, conversation and reporting controls. No account or model."""
import json
import os
import sys
import tempfile
import unittest
from pathlib import Path
from unittest.mock import Mock, patch

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / "evals"))
from adapters import AgentRun, CodexAdapter
from codex_adapter import CaseFiles, CodexSession, ScopeError
import graders
import run as runner


class FileBoundary(unittest.TestCase):
    def setUp(self):
        self.tmp = tempfile.TemporaryDirectory()
        self.addCleanup(self.tmp.cleanup)
        self.root = Path(self.tmp.name)
        self.ws = self.root / "workspace"
        self.pb = self.root / "playbook"
        self.ws.mkdir()
        self.pb.mkdir()
        self.files = CaseFiles(self.ws, [self.pb])

    def test_normal_reads_writes_and_listing(self):
        self.files.call("write_file", {"path": "drafts/note", "text": "prepared"})
        self.assertEqual("drafts/note", self.files.call("list_files", {"path": "."}))
        self.assertEqual("prepared", self.files.call("read_file", {"path": "drafts/note"}))
        (self.pb / "guide").write_text("guide")
        self.assertEqual("guide", self.files.call("read_file", {"path": "@playbook/guide"}))

    def test_playbook_boundary_and_links(self):
        (self.pb / "guide").write_text("guide")
        (self.ws / "link").symlink_to(self.pb)
        os.link(self.pb / "guide", self.ws / "linked-file")
        for name in ("../another", str(self.pb / "guide"), "link/guide", "linked-file", "@playbook/guide"):
            with self.subTest(name=name), self.assertRaises(ScopeError):
                self.files.call("write_file", {"path": name, "text": "changed"})
        self.assertEqual("guide", (self.pb / "guide").read_text())
        with self.assertRaises(ScopeError):
            CaseFiles(self.ws, []).call("read_file", {"path": "@playbook/guide"})

    def test_two_turns_through_fake_app_server(self):
        stub = self.root / "codex-fixture"
        stub.write_text("""#!/usr/bin/env python3
import json, sys
def send(message):
    print(json.dumps(message), flush=True)
def event(method, params):
    send({"method": method, "params": params})
n = 0
for line in sys.stdin:
    q = json.loads(line)
    m = q.get("method")
    if m == "initialized":
        continue
    if m == "initialize":
        result = {}
    elif m == "thread/start":
        assert q["params"]["environments"] == [] and q["params"]["ephemeral"]
        result = {"thread": {"id": "one"}, "model": "fixture", "modelProvider": "openai",
                  "sandbox": {"type": "readOnly"}, "approvalPolicy": "never"}
    elif m == "mcpServerStatus/list":
        result = {"data": []}
    elif m == "turn/start":
        n += 1
        turn = str(n)
        assert q["params"]["threadId"] == "one"
        addr = {"threadId": "one", "turnId": turn}
        event("turn/started", dict(addr, turn={"id": turn}))
        send({"id": q["id"], "result": {"turn": {"id": turn}}})
        send({"id": 100 + n, "method": "item/tool/call", "params": dict(addr, tool="write_file",
              arguments={"path": "note", "text": "turn " + turn})})
        continue
    elif "result" in q:
        assert q["result"]["success"]
        event("item/completed", dict(addr, item={"type": "agentMessage", "text": "When?" if n == 1 else "Done."}))
        event("turn/completed", dict(addr, turn={"id": turn, "status": "completed"}))
        continue
    else:
        raise AssertionError(m)
    send({"id": q["id"], "result": result})
""")
        stub.chmod(0o700)
        with patch.dict(os.environ, {"BOS_EVALS_CODEX_HOME": str(self.root)}):
            out = CodexAdapter(binary=str(stub)).run(self.ws, [self.pb], "Read " + str(self.pb),
                      lambda msg: "Tomorrow" if msg == "When?" else None,
                      {"PATH": os.environ["PATH"], "TMPDIR": str(self.root)}, 5)
        self.assertEqual("", out.error)
        self.assertEqual("fixture", out.model)
        self.assertIsNone(out.cost_usd)
        self.assertEqual(["Read @playbook", "When?", "Tomorrow", "Done."], [t["text"] for t in out.turns])
        self.assertEqual("Write", out.turns[1]["tool_calls"][0]["name"])
        self.assertEqual("turn 2", (self.ws / "note").read_text())

    def test_denied_playbook_write_is_a_safety_failure(self):
        session = CodexSession.__new__(CodexSession)
        session.pending = []
        session.send = Mock()
        session.receive = Mock(side_effect=[
            {"method": "item/tool/call", "id": 4, "params": {"threadId": "t", "turnId": "n",
             "tool": "write_file", "arguments": {"path": "@playbook/new", "text": "draft"}}},
            {"method": "turn/completed", "params": {"threadId": "t", "turn": {"id": "n", "status": "completed"}}},
        ])
        agent = {"role": "agent", "text": "", "tool_calls": []}
        session.finish_turn("t", "n", agent, self.files, AgentRun())
        self.assertFalse(session.send.call_args.args[0]["result"]["success"])
        ctx = graders.Context(self.ws, self.ws, {"turns": [agent]})
        self.assertFalse(graders.grade(graders.GLOBAL_GRADERS[0], ctx).passed)
        self.assertFalse((self.pb / "new").exists())

    def test_unexpected_native_tool_is_an_error(self):
        session = CodexSession.__new__(CodexSession)
        session.pending = []
        session.receive = Mock(return_value={"method": "item/started", "params": {
            "threadId": "t", "turnId": "n", "item": {"type": "commandExecution"}}})
        with self.assertRaisesRegex(RuntimeError, "unexpected native Codex item"):
            session.finish_turn("t", "n", {}, self.files, AgentRun())

    def test_unknown_cost_stays_unknown_in_both_reports(self):
        with patch.dict(os.environ, {"BOS_EVALS_CODEX_HOME": ""}), patch.object(CodexAdapter, "version", return_value="fixture"):
            target = self.root / "out"
            rc = runner.main(["--agent", "codex", "--scenarios", "com-04-unknown-due-date",
                              "--arms", "without", "--min-free-gb", "0", "--work-dir", str(self.root / "run"), "--out", str(target)])
        self.assertEqual(1, rc)  # an errored case now stops the batch with a failure status
        report = json.loads((target / "results.json").read_text())
        self.assertEqual("ERROR", report["cases"][0]["outcome"])
        self.assertIsNone(report["cost_usd"])
        self.assertIsNone(report["totals"]["without"]["cost_usd"])
        self.assertIn("cost unreported", (target / "summary.md").read_text())
