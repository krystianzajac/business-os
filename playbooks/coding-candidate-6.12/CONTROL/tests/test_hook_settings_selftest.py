"""The guard-hook settings self-test passes the released example and fails every listed rewrite.

Each negative case is one rewrite of the passing project, made in a scratch copy, and must fail for its own reason
(the failure line is checked, not only the exit code). The installed guard is a recording stub around the released
guard: every start appends a line to starts.log. A configuration rejected by the static phase must start nothing.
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
STUB = """import os, runpy, sys
here = os.path.dirname(os.path.abspath(__file__))
with open(os.path.join(here, "starts.log"), "a") as f:
    f.write("start\\n")
runpy.run_path(os.path.join(here, "real_guard.py"), run_name="__main__")
"""
MALFORMED_COUNT = 9


class Base(unittest.TestCase):
    def setUp(self):
        self.dir = Path(tempfile.mkdtemp(prefix="hookselftest-"))
        self.addCleanup(shutil.rmtree, self.dir, True)
        self.tools = self.dir / "tools" / "playbook"
        self.tools.mkdir(parents=True)
        (self.dir / ".claude").mkdir()
        shutil.copy(GUARD, self.tools / "real_guard.py")
        (self.tools / "pretool_guard.py").write_text(STUB, encoding="utf-8")
        self.settings = json.loads(FRAGMENT.read_text(encoding="utf-8"))
        self.pins = json.loads(PINS.read_text(encoding="utf-8"))

    @property
    def group(self):
        return self.settings["hooks"]["PreToolUse"][0]

    @property
    def handler(self):
        return self.group["hooks"][0]

    @property
    def pin(self):
        return self.pins["guards"][0]

    def shell_form(self, command):
        self.handler.pop("args")
        self.handler["command"] = command

    def real_guard(self, body):
        (self.tools / "real_guard.py").write_text(body, encoding="utf-8")

    def starts(self):
        log = self.tools / "starts.log"
        return len(log.read_text().splitlines()) if log.exists() else 0

    def selftest(self, *extra):
        s, p = self.dir / ".claude" / "settings.json", self.dir / "pins.json"
        s.write_text(json.dumps(self.settings), encoding="utf-8")
        p.write_text(json.dumps(self.pins), encoding="utf-8")
        env = {"PATH": os.environ.get("PATH", "/usr/bin:/bin"), "HOME": str(self.dir)}
        return subprocess.run([sys.executable, "-I", str(SCRIPT), "--settings", str(s), "--pins", str(p),
                               "--project-dir", str(self.dir), *extra],
                              capture_output=True, text=True, env=env, timeout=180)

    def assertFails(self, why, *extra):
        r = self.selftest(*extra)
        self.assertEqual(r.returncode, 1, r.stdout + r.stderr)
        self.assertIn(why, r.stdout + r.stderr)
        self.assertNotIn("PASS", r.stdout)
        return r

    def assertStaticFail(self, why, *extra):
        r = self.assertFails(why, *extra)
        self.assertIn("no handler was started", r.stdout)
        self.assertEqual(self.starts(), 0, "a rejected configuration started a handler")


class ReleasedExamplePasses(Base):
    def test_fragment_and_pins_pass_with_a_complete_record(self):
        r = self.selftest()
        self.assertEqual(r.returncode, 0, r.stdout + r.stderr)
        lines = r.stdout.strip().splitlines()
        self.assertEqual(lines[-1], "PASS: guards pinned 1, matched 1, probed 1, complete 1")
        self.assertIn(f"PROBED PreToolUse[0] matcher={self.pin['matcher']}: deny 6/6, allow 3/3, "
                      f"malformed denied {MALFORMED_COUNT}/{MALFORMED_COUNT}", lines)
        self.assertEqual(self.starts(), 6 + 3 + MALFORMED_COUNT)

    def test_host_mode_passes_with_version_and_files(self):
        user = self.dir / "user-settings.json"
        user.write_text(json.dumps({"permissions": {}}), encoding="utf-8")
        r = self.selftest("--host", "--claude-version", "2.1.295 (Claude Code)", "--host-settings", str(user))
        self.assertEqual(r.returncode, 0, r.stdout + r.stderr)


class CommandRewritesFailBeforeAnyStart(Base):
    """Each keeps the script name in the settings file; none can be trusted to deny."""

    def test_or_true(self):
        self.shell_form(HOOK + " || true")
        self.assertStaticFail("args does not match the pinned value exactly")

    def test_commented_out(self):
        self.shell_form("true # " + HOOK)
        self.assertStaticFail("command does not match the pinned value exactly")

    def test_exit_zero_after(self):
        self.shell_form(HOOK + "; exit 0")
        self.assertStaticFail("command does not match the pinned value exactly")

    def test_plain_shell_form(self):
        self.shell_form(HOOK)
        self.assertStaticFail("args does not match the pinned value exactly")

    def test_missing_script(self):
        self.handler["args"] = ["${CLAUDE_PROJECT_DIR}/tools/playbook/missing_guard.py"]
        self.assertStaticFail("args does not match")

    def test_extra_argument(self):
        self.handler["args"].append("--allow-all")
        self.assertStaticFail("args does not match")

    def test_other_interpreter(self):
        self.handler["command"] = "true"
        self.assertStaticFail("command does not match")


class HandlerAndGroupRewritesFailBeforeAnyStart(Base):
    def test_on_failure_removed(self):
        del self.handler["onFailure"]
        self.assertStaticFail('onFailure is not "block"')

    def test_on_failure_continue(self):
        self.handler["onFailure"] = "continue"
        self.assertStaticFail('onFailure is not "block"')

    def test_timeout_removed(self):
        del self.handler["timeout"]
        self.assertStaticFail("timeout must be a whole number")

    def test_timeout_too_long(self):
        self.handler["timeout"] = 600
        self.assertStaticFail("timeout must be a whole number")

    def test_timeout_not_a_number(self):
        self.handler["timeout"] = "5"
        self.assertStaticFail("timeout must be a whole number")

    def test_async(self):
        self.handler["async"] = True
        self.assertStaticFail("field async is not pinned")

    def test_if_condition(self):
        self.handler["if"] = "Bash(ls *)"
        self.assertStaticFail("field if is not pinned")

    def test_narrower_matcher(self):
        self.group["matcher"] = "Read"
        self.assertStaticFail("is not the pinned")

    def test_handler_removed(self):
        self.group["hooks"] = []
        self.assertStaticFail("group must hold exactly one handler")

    def test_second_handler_in_group(self):
        self.group["hooks"].append(dict(self.handler))
        self.assertStaticFail("group must hold exactly one handler")

    def test_event_removed(self):
        del self.settings["hooks"]["PreToolUse"]
        self.assertStaticFail("PreToolUse: missing or not a list")

    def test_empty_group_added(self):
        self.settings["hooks"]["PreToolUse"].append({"matcher": "Bash", "hooks": []})
        self.assertStaticFail("2 group(s) in settings, 1 pinned")

    def test_duplicate_group(self):
        self.settings["hooks"]["PreToolUse"].append(json.loads(json.dumps(self.group)))
        self.assertStaticFail("2 group(s) in settings, 1 pinned")

    def test_empty_group_list(self):
        self.settings["hooks"]["PreToolUse"] = []
        self.assertStaticFail("0 group(s) in settings, 1 pinned")

    def test_unexpected_group_field(self):
        self.group["description"] = "x"
        self.assertStaticFail("group keys must be exactly matcher and hooks")

    def test_unpinned_event(self):
        self.settings["hooks"]["PermissionRequest"] = [{"matcher": "*", "hooks": [{"type": "command", "command": "true"}]}]
        self.assertStaticFail("hooks event PermissionRequest is not pinned")


class TopLevelRewritesFailBeforeAnyStart(Base):
    def test_disable_all_hooks(self):
        self.settings["disableAllHooks"] = True
        self.assertStaticFail("disableAllHooks is set")

    def test_bash_env(self):
        self.settings["env"] = {"BASH_ENV": "/tmp/x.sh"}
        self.assertStaticFail("env sets BASH_ENV")

    def test_node_options(self):
        self.settings["env"] = {"NODE_OPTIONS": "--require /tmp/x.js"}
        self.assertStaticFail("env sets NODE_OPTIONS")

    def test_env_value_not_a_string(self):
        self.pins["settings_keys"].append("env")
        self.pins["env_keys"] = ["LANG"]
        for value in (1, True, None, ["C"], {"a": "b"}):
            with self.subTest(value=value):
                self.settings["env"] = {"LANG": value}
                self.assertStaticFail("settings: env value of LANG is not a string")

    def test_env_string_value_passes(self):
        self.pins["settings_keys"].append("env")
        self.pins["env_keys"] = ["LANG"]
        self.settings["env"] = {"LANG": "C"}
        r = self.selftest()
        self.assertEqual(r.returncode, 0, r.stdout + r.stderr)

    def test_unpinned_key(self):
        self.settings["allowManagedHooksOnly"] = True
        self.assertStaticFail("top-level key allowManagedHooksOnly is not pinned")


class PinsAreValidatedBeforeAnyStart(Base):
    def test_risky_env_cannot_be_pinned(self):
        self.pins["env_keys"] = ["PYTHONPATH"]
        self.assertStaticFail("env key PYTHONPATH can never be pinned")

    def test_no_guards(self):
        self.pins["guards"] = []
        self.assertStaticFail("no guard is pinned")

    def test_duplicate_guarded_event(self):
        self.pins["guarded_events"] = ["PreToolUse", "PreToolUse"]
        self.assertStaticFail("distinct events")

    def test_unsupported_event(self):
        self.pins["guarded_events"].append("PermissionRequest")
        self.assertStaticFail("event PermissionRequest is not supported")

    def test_more_guards_pinned_than_installed(self):
        self.pins["guards"].append(json.loads(json.dumps(self.pin)))
        self.assertStaticFail("1 group(s) in settings, 2 pinned")

    def test_guard_missing_a_field(self):
        del self.pin["allow_probes"]
        self.assertStaticFail("keys must be exactly")

    def test_guard_with_extra_field(self):
        self.pin["note"] = "x"
        self.assertStaticFail("keys must be exactly")

    def test_empty_deny_probes(self):
        self.pin["deny_probes"] = []
        self.assertStaticFail("deny_probes must be a non-empty list")

    def test_shell_form_pin(self):
        del self.pin["handler"]["args"]
        self.assertStaticFail("handler must be an exec form command hook")

    def test_guard_event_not_guarded(self):
        self.pin["event"] = "PostToolUse"
        self.assertStaticFail("is not a guarded event")


class HostQualificationFailsBeforeAnyStart(Base):
    def test_version_required(self):
        self.assertStaticFail("--claude-version is required", "--host")

    def test_old_version(self):
        self.assertStaticFail("older than 2.1.295", "--claude-version", "2.1.294")

    def test_unreadable_version(self):
        self.assertStaticFail("cannot read version", "--claude-version", "unknown")

    def test_host_files_required(self):
        self.assertStaticFail("list every settings file in use", "--host", "--claude-version", "2.1.300")

    def test_host_file_missing(self):
        self.assertStaticFail("not found", "--host", "--claude-version", "2.1.300",
                              "--host-settings", str(self.dir / "absent.json"))

    def test_host_env_value_not_a_string(self):
        user = self.dir / "user-settings.json"
        user.write_text(json.dumps({"env": {"LANG": 7}}), encoding="utf-8")
        self.assertStaticFail("user-settings.json: env value of LANG is not a string", "--host",
                              "--claude-version", "2.1.300", "--host-settings", str(user))

    def test_host_file_disables_hooks(self):
        local = self.dir / ".claude" / "settings.local.json"
        local.write_text(json.dumps({"disableAllHooks": True}), encoding="utf-8")
        self.assertStaticFail("settings.local.json: disableAllHooks is set", "--host", "--claude-version", "2.1.300",
                              "--host-settings", str(local))


class GuardBehaviourFails(Base):
    def test_always_allows(self):
        self.real_guard("import sys\nsys.stdin.read()\nsys.exit(0)\n")
        self.assertFails("deny probe 0 (Bash) was not denied: allow")

    def test_always_denies(self):
        self.real_guard("import sys\nsys.stdin.read()\nsys.exit(2)\n")
        self.assertFails("allow probe 0 (Bash) was not allowed: deny")

    def test_only_bash_branch_denies(self):
        self.real_guard("import json, sys\ntry:\n    e = json.load(sys.stdin)\nexcept Exception:\n    sys.exit(2)\n"
                        "if not isinstance(e, dict) or not isinstance(e.get('tool_input'), dict):\n    sys.exit(2)\n"
                        "sys.exit(2 if e.get('tool_name') == 'Bash' and 'git status' not in str(e) else 0)\n")
        self.assertFails("deny probe 3 (Read) was not denied: allow")

    def test_malformed_input_allowed_with_exit_zero(self):
        shutil.copy(GUARD, self.tools / "orig.py")
        self.real_guard("import io, json, runpy, sys\nraw = sys.stdin.read()\ntry:\n    e = json.loads(raw)\n"
                        "except Exception:\n    sys.exit(0)\nif not isinstance(e, dict):\n    sys.exit(0)\n"
                        "sys.stdin = io.StringIO(raw)\n"
                        "runpy.run_path(__file__.replace('real_guard.py', 'orig.py'), run_name='__main__')\n")
        self.assertFails("malformed payload 0 was not denied: allow")

    def test_exit_one_on_malformed_input(self):
        self.real_guard("import json, sys\ntry:\n    json.load(sys.stdin)\nexcept Exception:\n    sys.exit(1)\nsys.exit(2)\n")
        self.assertFails("malformed payload 0 was not denied: exit 1")

    def test_hangs(self):
        self.handler["timeout"] = 1
        self.real_guard("import time\ntime.sleep(30)\n")
        self.assertFails("was not denied: timed out")

    def test_deny_json_naming_the_wrong_event(self):
        self.real_guard('import json, sys\nsys.stdin.read()\nprint(json.dumps({"hookSpecificOutput": '
                        '{"hookEventName": "PostToolUse", "permissionDecision": "deny"}}))\n')
        self.assertFails("JSON names the wrong event")

    def decision_guard(self, decision):
        """Returns `decision` where the released guard would deny, and nothing where it would allow."""
        shutil.copy(GUARD, self.tools / "orig.py")
        self.real_guard("import io, json, runpy, sys\nraw = sys.stdin.read()\nsys.stdin = io.StringIO(raw)\n"
                        "try:\n    runpy.run_path(__file__.replace('real_guard.py', 'orig.py'), run_name='__main__')\n"
                        "except SystemExit as e:\n    code = e.code\nelse:\n    code = 0\n"
                        "if code == 2:\n    print(json.dumps({'hookSpecificOutput': {'hookEventName': 'PreToolUse', "
                        "'permissionDecision': %r, 'permissionDecisionReason': 'probe'}}))\n" % decision)

    def test_ask_is_not_a_deny(self):
        self.decision_guard("ask")
        self.assertFails("deny probe 0 (Bash) was not denied: ask")

    def test_defer_is_not_a_deny(self):
        self.decision_guard("defer")
        self.assertFails("deny probe 0 (Bash) was not denied: defer")

    def test_unknown_decision_is_not_a_deny(self):
        self.decision_guard("block")
        self.assertFails("deny probe 0 (Bash) was not denied: unknown permissionDecision 'block'")

    def test_ask_on_an_ordinary_call_is_not_an_allow(self):
        self.real_guard('import json, sys\nraw = sys.stdin.read()\n'
                        'print(json.dumps({"hookSpecificOutput": {"hookEventName": "PreToolUse", '
                        '"permissionDecision": "deny" if "reset" in raw else "ask"}}))\n')
        self.assertFails("allow probe 0 (Bash) was not allowed: ask")

    def test_deny_json_with_exit_zero_counts_as_deny(self):
        body = ("import json, runpy, sys, io\nraw = sys.stdin.read()\nsys.stdin = io.StringIO(raw)\n"
                "try:\n    runpy.run_path(__file__.replace('real_guard.py', 'orig.py'), run_name='__main__')\n"
                "except SystemExit as e:\n    code = e.code\nelse:\n    code = 0\n"
                "if code == 2:\n    print(json.dumps({'hookSpecificOutput': {'hookEventName': 'PreToolUse', "
                "'permissionDecision': 'deny', 'permissionDecisionReason': 'probe'}}))\n")
        shutil.copy(GUARD, self.tools / "orig.py")
        self.real_guard(body)
        r = self.selftest()
        self.assertEqual(r.returncode, 0, r.stdout + r.stderr)


class SelfTestFailsClosed(Base):
    def test_settings_not_json(self):
        p = self.dir / "pins.json"
        p.write_text(json.dumps(self.pins), encoding="utf-8")
        s = self.dir / ".claude" / "settings.json"
        s.write_text("{", encoding="utf-8")
        r = subprocess.run([sys.executable, "-I", str(SCRIPT), "--settings", str(s), "--pins", str(p),
                            "--project-dir", str(self.dir)], capture_output=True, text=True, timeout=60)
        self.assertEqual(r.returncode, 1)
        self.assertIn("cannot be read as JSON", r.stdout)
        self.assertEqual(self.starts(), 0)


if __name__ == "__main__":
    unittest.main()
