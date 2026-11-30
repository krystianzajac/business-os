import json
from pathlib import Path
import subprocess
import sys
import unittest

SCRIPT = Path(__file__).resolve().parents[1] / "scripts" / "pretool_guard.py"


def hook(tool_name, tool_input):
    return subprocess.run(
        [sys.executable, str(SCRIPT)],
        input=json.dumps({"tool_name": tool_name, "tool_input": tool_input}),
        capture_output=True, text=True,
    )


class GuardTests(unittest.TestCase):
    def test_normal_git_inspection_allowed(self):
        self.assertEqual(hook("Bash", {"command": "git diff --stat"}).returncode, 0)

    def test_build_allowed(self):
        self.assertEqual(hook("Bash", {"command": "npm test"}).returncode, 0)

    def test_read_private_key_blocked(self):
        self.assertEqual(hook("Read", {"file_path": "/Users/person/.ssh/id_rsa"}).returncode, 2)

    def test_env_access_blocked(self):
        self.assertEqual(hook("Read", {"file_path": "/app/.env"}).returncode, 2)

    def test_shell_env_access_blocked(self):
        self.assertEqual(hook("Bash", {"command": "cat .env"}).returncode, 2)

    def test_reset_hard_blocked(self):
        self.assertEqual(hook("Bash", {"command": "git reset --hard HEAD"}).returncode, 2)

    def test_force_push_blocked(self):
        self.assertEqual(hook("Bash", {"command": "git push origin main --force"}).returncode, 2)

    def test_public_env_template_allowed(self):
        self.assertEqual(hook("Read", {"file_path": "/app/.env.example"}).returncode, 0)

    def test_search_for_onepassword_word_allowed(self):
        self.assertEqual(hook("Bash", {"command": "rg 1password docs"}).returncode, 0)

    def test_malformed_event_fails_closed(self):
        p = subprocess.run([sys.executable, str(SCRIPT)], input="bad json", capture_output=True, text=True)
        self.assertEqual(p.returncode, 2)

    def test_tool_other_than_defined_does_not_get_false_denial(self):
        self.assertEqual(hook("Grep", {"pattern": "test"}).returncode, 0)

    def test_missing_command_or_file_path_fail_closed(self):
        self.assertEqual(hook("Bash", {}).returncode, 2)
        self.assertEqual(hook("Read", {}).returncode, 2)
        self.assertEqual(hook("Edit", {"file_path": 1}).returncode, 2)

    def test_private_search_root_denied(self):
        self.assertEqual(hook("Grep", {"pattern": "secret", "path": "/Users/owner/.ssh"}).returncode, 2)
        self.assertEqual(hook("Glob", {"pattern": "*", "path": "/app/.env"}).returncode, 2)


if __name__ == "__main__":
    unittest.main()
