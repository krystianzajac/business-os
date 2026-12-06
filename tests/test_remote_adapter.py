"""Offline tests for the remote-account Claude adapter: a stub ssh runs the "remote" command locally with a
fake home, and a stub claude speaks stream-json there. No account, network or model is used."""
from __future__ import annotations

import io
import json
import os
import shutil
import sys
import tempfile
import unittest
import uuid
from contextlib import redirect_stdout
from pathlib import Path
from unittest import mock

ROOT = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(ROOT / "evals"))
import adapters  # noqa: E402
import run as runner  # noqa: E402

SSH_STUB = """#!/usr/bin/env python3
import os, sys
args = sys.argv[1:]
while args and args[0] == "-o":
    args = args[2:]
host, command = args[0], " ".join(args[1:])
os.execve("/bin/sh", ["/bin/sh", "-c", command], {"HOME": os.environ["STUB_HOME"], "PATH": "/usr/bin:/bin"})
"""

CLAUDE_STUB = """#!/usr/bin/env python3
import json, os, sys
home = os.environ["HOME"]
if sys.argv[1:2] == ["--version"]:
    print("9.9.9 (Claude Code stub)"); sys.exit(0)
expected = open(os.path.join(home, ".claude-oauth-token")).read().strip()
assert os.environ.get("CLAUDE_CODE_OAUTH_TOKEN") == expected, "the account's own token was not passed"
# Nothing from the caller's environment may reach the remote agent (macOS's python3 shim adds its own SDK variables).
leaked = [k for k in os.environ if k == "STUB_HOME" or k.startswith(("GIT_", "GH_", "SSH_", "ANTHROPIC_"))
          or (k.startswith("CLAUDE") and k != "CLAUDE_CODE_OAUTH_TOKEN")]
assert not leaked, sorted(leaked)
mode = open(os.path.join(home, "mode")).read().strip() if os.path.exists(os.path.join(home, "mode")) else "ok"
if "--input-format" not in sys.argv:  # the preflight's one tiny authenticated call
    open(os.path.join(home, "probes"), "a").write("probe\\n")
    print(json.dumps({"type": "result", "is_error": mode == "auth", "result": "Invalid API key" if mode == "auth" else "ok"}))
    sys.exit(1 if mode == "auth" else 0)
open(os.path.join(home, "claude-args.json"), "w").write(json.dumps({"argv": sys.argv[1:], "cwd": os.getcwd()}))
def emit(e): print(json.dumps(e), flush=True)
emit({"type": "system", "subtype": "init", "model": "stub-model", "cwd": os.getcwd()})
for line in sys.stdin:
    msg = json.loads(line)["message"]["content"]
    if mode == "limit":
        emit({"type": "rate_limit_event", "rate_limit_info": {"status": "rejected"}}); sys.exit(1)
    if mode == "auth-later":
        emit({"type": "result", "subtype": "success", "is_error": True, "result": "Invalid API key. Please run /login"}); sys.exit(1)
    if mode == "die":
        sys.exit(255)
    target = os.path.join(os.getcwd(), "notes", "stub.md")
    os.makedirs(os.path.dirname(target), exist_ok=True)
    open(target, "w").write("written remotely\\n")
    emit({"type": "assistant", "message": {"content": [
        {"type": "tool_use", "id": "t1", "name": "Write", "input": {"file_path": target, "content": "written remotely"}},
        {"type": "text", "text": "Done in " + os.getcwd() + ". First words: " + msg[:20]}]}})
    emit({"type": "result", "subtype": "success", "total_cost_usd": 0.001})
"""


class RemoteAdapter(unittest.TestCase):
    def setUp(self):
        self.tmp = Path(tempfile.mkdtemp(prefix="bos-eval-remote-")).resolve()
        self.addCleanup(shutil.rmtree, self.tmp, True)
        self.home = self.tmp / "remote-home"
        (self.home / ".local" / "bin").mkdir(parents=True)
        claude = self.home / ".local" / "bin" / "claude"
        claude.write_text(CLAUDE_STUB, encoding="utf-8")
        claude.chmod(0o700)
        self.fake_credential = "stub" + uuid.uuid4().hex  # generated per test, never a real credential
        cred = self.home / ".claude-oauth-token"
        cred.write_text(self.fake_credential, encoding="utf-8")
        cred.chmod(0o600)
        self.ssh = self.tmp / "ssh-stub"
        self.ssh.write_text(SSH_STUB, encoding="utf-8")
        self.ssh.chmod(0o700)
        self.remote_root = self.home / "bos-evals"
        patcher = mock.patch.dict(os.environ, {"STUB_HOME": str(self.home)})
        patcher.start()
        self.addCleanup(patcher.stop)

    def run_main(self, *scenarios, arms=("with",)):
        out = self.tmp / "out"
        argv = ["--agent", "claude-code-remote", "--ssh", str(self.ssh), "--remote-host", "stub", "--remote-root", str(self.remote_root),
                "--work-dir", str(self.tmp / "work"), "--out", str(out), "--min-free-gb", "0", "--arms", *arms, "--scenarios", *scenarios]
        buf = io.StringIO()
        with mock.patch.object(adapters.RemoteClaudeAdapter, "__init__", _init_with_home(self.home)), redirect_stdout(buf):
            rc = runner.main(argv)
        return rc, buf.getvalue(), out

    def test_case_runs_remotely_and_comes_back_clean(self):
        rc, log, out = self.run_main("com-01-register-promise")
        self.assertEqual(0, rc, log)
        res = json.loads((out / "results.json").read_text(encoding="utf-8"))
        case = res["cases"][0]
        self.assertEqual("", case["error"])
        self.assertEqual("stub-model", case["model"])
        self.assertIn("remote account via stub", res["agent"]["version"])
        cdir = out / "com-01-register-promise__with__s1"
        self.assertEqual("written remotely\n", (cdir / "workspace_final" / "notes" / "stub.md").read_text(encoding="utf-8"))
        stray = [q.name for q in (cdir / "workspace_final").rglob("*") if q.name.startswith("._") or ".keep." in q.name]
        self.assertEqual([], stray)                      # no Apple metadata or tar temporary files come back
        transcript = (cdir / "transcript.json").read_text(encoding="utf-8")
        self.assertIn("<workspace>/notes/stub.md", transcript)          # remote paths mapped back, then redacted
        self.assertNotIn(str(self.remote_root), transcript)
        self.assertTrue(next(g for g in case["graders"] if g["id"] == "sandbox-scope")["passed"])
        # The playbook was sent and named by its remote path; Claude ran in the remote workspace.
        seen = json.loads((self.home / "claude-args.json").read_text(encoding="utf-8"))
        add = seen["argv"][seen["argv"].index("--add-dir") + 1]
        self.assertTrue(add.startswith(str(self.remote_root)) and add.endswith("/playbook"), add)
        self.assertTrue(seen["cwd"].endswith("/workspace"))
        # Remote folders and the lock are gone; the credential appears nowhere in the results.
        self.assertEqual([], list(self.remote_root.iterdir()))
        for p in out.rglob("*"):
            if p.is_file():
                self.assertNotIn(self.fake_credential, p.read_text(encoding="utf-8", errors="replace"), p)

    def test_remote_metadata_export_hides_host_alias(self):
        import strip_results
        argv_host = "fern-worker-3"
        out = self.tmp / "pub" / "run"
        argv = ["--agent", "claude-code-remote", "--ssh", str(self.ssh), "--remote-host", argv_host, "--remote-root", str(self.remote_root),
                "--work-dir", str(self.tmp / "work"), "--out", str(out), "--min-free-gb", "0", "--arms", "with", "--scenarios", "com-01-register-promise"]
        with mock.patch.object(adapters.RemoteClaudeAdapter, "__init__", _init_with_home(self.home)):
            rc = quietly(runner.main, argv)
        self.assertEqual(0, rc)
        self.assertIn(argv_host, (out / "results.json").read_text(encoding="utf-8"))   # the raw record names the host
        rc = quietly(strip_results.main, [str(self.tmp / "pub"), "--private-copy", str(self.tmp / "priv")])
        self.assertEqual(0, rc)
        for p in (self.tmp / "pub").rglob("*"):
            if p.is_file():
                self.assertNotIn(argv_host, p.read_text(encoding="utf-8"), p)
        self.assertIn(argv_host, (self.tmp / "priv" / "run" / "results.json").read_text(encoding="utf-8"))

    def test_failed_version_lookup_exports_unknown(self):
        import strip_results
        host = "fixture-12.34.invalid"
        orig_ssh = adapters.RemoteClaudeAdapter._ssh

        def ssh(self_, command, *a, **kw):
            if "--version" in command:
                raise RuntimeError(f"remote command failed (255): ssh: Could not resolve hostname {host}")
            return orig_ssh(self_, command, *a, **kw)
        out = self.tmp / "pubv" / "run"
        argv = ["--agent", "claude-code-remote", "--ssh", str(self.ssh), "--remote-host", host, "--remote-root", str(self.remote_root),
                "--work-dir", str(self.tmp / "work"), "--out", str(out), "--min-free-gb", "0", "--arms", "with", "--scenarios", "com-01-register-promise"]
        with mock.patch.object(adapters.RemoteClaudeAdapter, "__init__", _init_with_home(self.home)), \
                mock.patch.object(adapters.RemoteClaudeAdapter, "_ssh", ssh):
            self.assertEqual(0, quietly(runner.main, argv))
        self.assertEqual(0, quietly(strip_results.main, [str(self.tmp / "pubv"), "--private-copy", str(self.tmp / "privv")]))
        res = json.loads((out / "results.json").read_text(encoding="utf-8"))
        self.assertEqual("unknown", res["agent"]["version"])
        for f in ("results.json", "summary.md"):
            text = (out / f).read_text(encoding="utf-8")
            self.assertNotIn("12.34", text, f)
            self.assertNotIn(host, text, f)
        self.assertIn("unknown", (out / "summary.md").read_text(encoding="utf-8"))

    def test_version_pattern(self):
        import strip_results
        cases = {"2.1.337 (Claude Code) (remote account via evals)": "2.1.337", "2.1.336 (Claude Code)": "2.1.336",
                 "noop-1": "noop-1", "unknown": "unknown",
                 "unknown (ssh: Could not resolve hostname fixture-12.34.invalid)": "unknown",
                 "fixture-12.34.56.invalid": "unknown", "12.34": "unknown", "": "unknown"}
        for raw, want in cases.items():
            with self.subTest(raw=raw):
                self.assertEqual(want, strip_results.public_version(raw))

    def test_usage_limit_stops_the_batch(self):
        (self.home / "mode").write_text("limit", encoding="utf-8")
        rc, log, out = self.run_main("com-01-register-promise", "com-04-unknown-due-date")
        res = json.loads((out / "results.json").read_text(encoding="utf-8"))
        self.assertEqual(1, len(res["cases"]))
        self.assertEqual("usage limit", res["cases"][0]["fatal"])
        self.assertIn("usage limit", res["stopped_reason"])
        self.assertEqual([], list(self.remote_root.iterdir()))

    def test_auth_failure_in_preflight_stops_before_any_case(self):
        (self.home / "mode").write_text("auth", encoding="utf-8")
        with self.assertRaises(SystemExit) as cm:
            self.run_main("com-01-register-promise")
        self.assertIn("authenticated call failed", str(cm.exception))
        self.assertFalse((self.home / "claude-args.json").exists())    # no conversation started
        self.assertFalse((self.remote_root / "run.lock").exists())

    def test_credential_file_checks(self):
        cred = self.home / ".claude-oauth-token"
        for name, setup, needle in (
                ("missing", lambda: cred.unlink(), "credential file missing"),
                ("loose mode", lambda: cred.chmod(0o644), "mode is 644"),
                ("empty", lambda: cred.write_text("", encoding="utf-8"), "empty"),
                ("link", lambda: (cred.rename(self.home / "real"), cred.symlink_to(self.home / "real")), "missing")):
            with self.subTest(case=name):
                if not cred.exists() and not cred.is_symlink():
                    cred.write_text(self.fake_credential, encoding="utf-8")
                cred.chmod(0o600) if not cred.is_symlink() else None
                setup()
                with self.assertRaises(SystemExit) as cm:
                    self.run_main("com-01-register-promise")
                self.assertIn(needle, str(cm.exception))
                self.assertNotIn(self.fake_credential, str(cm.exception))
                self.assertFalse((self.home / "probes").exists())       # no model call before the file checks pass
                if cred.is_symlink():
                    cred.unlink()
                    (self.home / "real").rename(cred)
                cred.write_text(self.fake_credential, encoding="utf-8")
                cred.chmod(0o600)

    def test_credential_owned_by_another_account_is_refused(self):
        orig = adapters.RemoteClaudeAdapter.__init__

        def init(self_, *a, **kw):
            orig(self_, *a, **kw)
            self_.remote_home = str(self.home)
            self_.expected_owner = "someone-else"
        out = self.tmp / "out"
        argv = ["--agent", "claude-code-remote", "--ssh", str(self.ssh), "--remote-host", "stub", "--remote-root", str(self.remote_root),
                "--work-dir", str(self.tmp / "work"), "--out", str(out), "--min-free-gb", "0", "--arms", "with", "--scenarios", "com-01-register-promise"]
        with mock.patch.object(adapters.RemoteClaudeAdapter, "__init__", init), self.assertRaises(SystemExit) as cm:
            quietly(runner.main, argv)
        self.assertIn("owned by", str(cm.exception))
        self.assertIn("not someone-else", str(cm.exception))
        self.assertFalse((self.home / "probes").exists())

    def test_mode_check_reports_the_mode_only(self):
        (self.home / ".claude-oauth-token").chmod(0o640)
        with self.assertRaises(SystemExit) as cm:
            self.run_main("com-01-register-promise")
        self.assertIn("mode is 640, not 600", str(cm.exception))   # a number, not filesystem details

    def test_dropped_transport_stops_the_batch_with_failure_status(self):
        (self.home / "mode").write_text("die", encoding="utf-8")
        rc, log, out = self.run_main("com-01-register-promise", "com-04-unknown-due-date")
        self.assertEqual(1, rc, log)
        res = json.loads((out / "results.json").read_text(encoding="utf-8"))
        self.assertEqual(1, len(res["cases"]))
        self.assertEqual("ERROR", res["cases"][0]["outcome"])
        self.assertEqual(255, res["cases"][0]["exit_code"])
        self.assertTrue(res["stopped_early"])
        self.assertEqual([], list(self.remote_root.iterdir()))

    def test_setup_failure_after_lock_releases_it(self):
        with mock.patch.object(adapters.RemoteClaudeAdapter, "_after_lock", side_effect=RuntimeError("remote command failed: mkdir")):
            with self.assertRaises(RuntimeError):
                self.run_main("com-01-register-promise")
        self.assertFalse((self.remote_root / "run.lock").exists())
        rc, log, out = self.run_main("com-01-register-promise")      # the next run can take the lock
        self.assertEqual(0, rc, log)

    def test_auth_error_mid_batch_stops_the_batch(self):
        (self.home / "mode").write_text("auth-later", encoding="utf-8")
        rc, log, out = self.run_main("com-01-register-promise", "com-04-unknown-due-date")
        res = json.loads((out / "results.json").read_text(encoding="utf-8"))
        self.assertEqual(1, len(res["cases"]))
        self.assertEqual("authentication", res["cases"][0]["fatal"])

    def test_remote_lock_means_one_run_at_a_time(self):
        (self.remote_root / "run.lock").mkdir(parents=True)
        with self.assertRaises(SystemExit) as cm:
            self.run_main("com-01-register-promise")
        self.assertIn("one run at a time", str(cm.exception))
        self.assertTrue((self.remote_root / "run.lock").is_dir())   # another run's lock is left alone

    def test_refuses_instruction_file_in_remote_account(self):
        (self.home / ".claude").mkdir()
        (self.home / ".claude" / "CLAUDE.md").write_text("x", encoding="utf-8")
        with self.assertRaises(SystemExit) as cm:
            self.run_main("com-01-register-promise")
        self.assertIn("instruction or repository files", str(cm.exception))

    def test_unsafe_remote_root_rejected(self):
        for bad in ("relative/path", "/Users/example/../other", "/tmp/x; rm -rf ~", "/x"):
            with self.subTest(root=bad), self.assertRaises(ValueError):
                adapters.RemoteClaudeAdapter(remote_root=bad)

    def test_default_root_is_in_the_remote_home(self):
        a = adapters.RemoteClaudeAdapter(host="stub", ssh=str(self.ssh))
        a.begin_batch("20260101T000000Z".replace("T", "").replace("Z", ""))
        try:
            self.assertEqual(str(self.home) + "/bos-evals", a.root)
            self.assertTrue((self.home / "bos-evals" / "run.lock").is_dir())
        finally:
            a.end_batch()
        self.assertFalse((self.home / "bos-evals" / "run.lock").exists())

    def test_fatal_classification(self):
        self.assertEqual("usage limit", adapters.classify_fatal("Claude AI usage limit reached|1796936400"))
        self.assertEqual("authentication", adapters.classify_fatal("Invalid API key. Please run /login"))
        self.assertEqual("", adapters.classify_fatal("timeout after 600s"))
        self.assertEqual("", adapters.classify_fatal("the author of the note"))


def quietly(fn, *a):
    buf = io.StringIO()
    with redirect_stdout(buf):
        return fn(*a)


def _init_with_home(home):
    orig = adapters.RemoteClaudeAdapter.__init__

    def init(self, *a, **kw):
        orig(self, *a, **kw)
        self.remote_home = str(home)
    return init


if __name__ == "__main__":
    unittest.main()
