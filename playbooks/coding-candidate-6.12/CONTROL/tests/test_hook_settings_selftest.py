"""The guard-hook settings self-test passes the released example and fails every listed rewrite.

Each negative case is one rewrite of the passing project, made in a scratch copy, and must fail the self-test for
its own reason (the failure line is checked, not only the exit code).
"""
import json
import os
import shutil
import subprocess
import sys
import tempfile
import unittest
from pathlib import Path

HERE = Path(__file__).resolve().parent
SCRIPT = HERE.parent / "scripts" / "hook_settings_selftest.py"
PINS = HERE.parent / "examples" / "hook_pins.json"
RELEASED = HERE.parents[2] / "coding" / "CONTROL"
GUARD = RELEASED / "scripts" / "pretool_guard.py"
FRAGMENT = RELEASED / "examples" / "claude_hook_fragment.json"
HOOK = "python3 ${CLAUDE_PROJECT_DIR}/tools/playbook/pretool_guard.py"


class Base(unittest.TestCase):
    def setUp(self):
        self.dir = Path(tempfile.mkdtemp(prefix="hookselftest-"))
        self.addCleanup(shutil.rmtree, self.dir, True)
        (self.dir / "tools" / "playbook").mkdir(parents=True)
        (self.dir / ".claude").mkdir()
        shutil.copy(GUARD, self.dir / "tools" / "playbook" / "pretool_guard.py")
        self.settings = json.loads(FRAGMENT.read_text(encoding="utf-8"))
        self.pins = json.loads(PINS.read_text(encoding="utf-8"))

    @property
    def handler(self):
        return self.settings["hooks"]["PreToolUse"][0]["hooks"][0]

    def shell_form(self, command):
        h = self.handler
        h.pop("args")
        h["command"] = command

    def guard_script(self, body):
        (self.dir / "tools" / "playbook" / "pretool_guard.py").write_text(body, encoding="utf-8")

    def selftest(self, *extra):
        s, p = self.dir / ".claude" / "settings.json", self.dir / "pins.json"
        s.write_text(json.dumps(self.settings), encoding="utf-8")
        p.write_text(json.dumps(self.pins), encoding="utf-8")
        env = {"PATH": os.environ.get("PATH", "/usr/bin:/bin"), "HOME": str(self.dir)}
        return subprocess.run([sys.executable, "-I", str(SCRIPT), "--settings", str(s), "--pins", str(p),
                               "--project-dir", str(self.dir), *extra],
                              capture_output=True, text=True, env=env, timeout=120)

    def assertFails(self, why, *extra):
        r = self.selftest(*extra)
        self.assertEqual(r.returncode, 1, r.stdout + r.stderr)
        self.assertIn(why, r.stdout + r.stderr)


class ReleasedExamplePasses(Base):
    def test_fragment_and_pins_pass(self):
        r = self.selftest("--claude-version", "2.1.295 (Claude Code)")
        self.assertEqual(r.returncode, 0, r.stdout + r.stderr)
        self.assertEqual(r.stdout.strip(), "PASS")


class CommandRewritesFail(Base):
    """Each keeps the script name in the settings file, and none can deny."""

    def test_or_true(self):
        self.shell_form(HOOK + " || true")
        self.assertFails("not denied")

    def test_commented_out(self):
        self.shell_form("true # " + HOOK)
        self.assertFails("not denied")

    def test_exit_zero_after(self):
        self.shell_form(HOOK + "; exit 0")
        self.assertFails("not denied")

    def test_shell_form_even_when_it_still_denies(self):
        self.shell_form(HOOK)
        self.assertFails("args does not match the pinned value exactly")

    def test_or_true_is_caught_by_the_pin_too(self):
        self.shell_form(HOOK + " || true")
        self.assertFails("command does not match the pinned value exactly")

    def test_missing_script(self):
        self.handler["args"] = ["${CLAUDE_PROJECT_DIR}/tools/playbook/missing_guard.py"]
        self.assertFails("args does not match")

    def test_extra_argument(self):
        self.handler["args"].append("--allow-all")
        self.assertFails("args does not match")

    def test_other_interpreter(self):
        self.handler["command"] = "true"
        self.assertFails("not denied")


class HandlerFieldRewritesFail(Base):
    def test_on_failure_removed(self):
        del self.handler["onFailure"]
        self.assertFails('onFailure is not "block"')

    def test_on_failure_continue(self):
        self.handler["onFailure"] = "continue"
        self.assertFails('onFailure is not "block"')

    def test_timeout_removed(self):
        del self.handler["timeout"]
        self.assertFails("timeout must be a whole number")

    def test_timeout_too_long(self):
        self.handler["timeout"] = 600
        self.assertFails("timeout must be a whole number")

    def test_timeout_not_a_number(self):
        self.handler["timeout"] = "5"
        self.assertFails("timeout must be a whole number")

    def test_async(self):
        self.handler["async"] = True
        self.assertFails("field async is not pinned")

    def test_narrower_matcher(self):
        self.settings["hooks"]["PreToolUse"][0]["matcher"] = "Read"
        self.assertFails("is not the pinned")

    def test_handler_removed(self):
        self.settings["hooks"]["PreToolUse"][0]["hooks"] = []
        self.assertFails("0 handlers in settings, 1 pinned")

    def test_event_removed(self):
        del self.settings["hooks"]["PreToolUse"]
        self.assertFails("0 handlers in settings, 1 pinned")

    def test_extra_handler(self):
        self.settings["hooks"]["PreToolUse"].append({"matcher": "Bash", "hooks": [{"type": "command", "command": "true"}]})
        self.assertFails("2 handlers in settings, 1 pinned")


class TopLevelRewritesFail(Base):
    def test_disable_all_hooks(self):
        self.settings["disableAllHooks"] = True
        self.assertFails("disableAllHooks is set")

    def test_bash_env(self):
        self.settings["env"] = {"BASH_ENV": "/tmp/x.sh"}
        self.assertFails("env sets BASH_ENV")

    def test_node_options(self):
        self.settings["env"] = {"NODE_OPTIONS": "--require /tmp/x.js"}
        self.assertFails("env sets NODE_OPTIONS")

    def test_risky_env_cannot_be_pinned_away(self):
        self.pins["env_keys"] = ["PYTHONPATH"]
        self.pins["settings_keys"].append("env")
        self.settings["env"] = {"PYTHONPATH": "/tmp"}
        self.assertFails("env sets PYTHONPATH")

    def test_unpinned_key(self):
        self.settings["allowManagedHooksOnly"] = True
        self.assertFails("top-level key allowManagedHooksOnly is not pinned")

    def test_host_file_disables_hooks(self):
        local = self.dir / ".claude" / "settings.local.json"
        local.write_text(json.dumps({"disableAllHooks": True}), encoding="utf-8")
        self.assertFails("settings.local.json: disableAllHooks is set", "--host-settings", str(local))


class ScriptBehaviourFails(Base):
    def test_always_allows(self):
        self.guard_script("import sys\nsys.exit(0)\n")
        self.assertFails("not denied (exit 0)")

    def test_exit_one_on_malformed_input(self):
        self.guard_script("import json, sys\ntry:\n    json.load(sys.stdin)\nexcept Exception:\n    sys.exit(1)\nsys.exit(2)\n")
        self.assertFails("gave exit 1, not 0 or 2")

    def test_hangs(self):
        self.handler["timeout"] = 1
        self.guard_script("import time\ntime.sleep(30)\n")
        self.assertFails("the known-deny probe timed out")

    def test_json_deny_with_exit_zero_passes(self):
        self.guard_script('import json, sys\nsys.stdin.read()\nprint(json.dumps({"hookSpecificOutput": '
                          '{"hookEventName": "PreToolUse", "permissionDecision": "deny", '
                          '"permissionDecisionReason": "probe"}}))\n')
        r = self.selftest()
        self.assertEqual(r.returncode, 0, r.stdout + r.stderr)


class SelfTestFailsClosed(Base):
    def test_old_version(self):
        self.assertFails("older than 2.1.295", "--claude-version", "2.1.294")

    def test_unreadable_version(self):
        self.assertFails("cannot read", "--claude-version", "unknown")

    def test_no_guards_pinned(self):
        self.pins["guards"] = []
        self.assertFails("pins list no guard")

    def test_settings_not_json(self):
        r = self.selftest()
        (self.dir / ".claude" / "settings.json").write_text("{", encoding="utf-8")
        r = subprocess.run([sys.executable, "-I", str(SCRIPT), "--settings", str(self.dir / ".claude" / "settings.json"),
                            "--pins", str(self.dir / "pins.json"), "--project-dir", str(self.dir)],
                           capture_output=True, text=True, timeout=60)
        self.assertEqual(r.returncode, 1)
        self.assertIn("cannot be read as JSON", r.stderr)


if __name__ == "__main__":
    unittest.main()
