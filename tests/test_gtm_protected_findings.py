"""The confidential deposit guard of the GTM playbook: who may write, and when the deposit is unavailable.

Run: python3 -I -m unittest discover -s tests -p test_gtm_protected_findings.py
"""
import importlib.util
import json
import os
import subprocess
import sys
import tempfile
import unittest
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
SCRIPT = ROOT / "playbooks" / "gtm" / "VALIDATION" / "protected_findings_guard.py"
spec = importlib.util.spec_from_file_location("protected_findings_guard", SCRIPT)
guard = importlib.util.module_from_spec(spec)
spec.loader.exec_module(guard)


def event(path, tool="Write"):
    return {"tool_name": tool, "tool_input": {"file_path": str(path)}}


class Guard(unittest.TestCase):
    def setUp(self):
        self._tmp = tempfile.TemporaryDirectory()
        self.root = Path(self._tmp.name).resolve()
        self.deposit = self.root / guard.PROTECTED
        self.deposit.mkdir(parents=True)
        os.chmod(self.deposit, 0o700)
        (self.root / ".playbook/reviews/da").mkdir(parents=True)
        (self.root / ".playbook/reviews/verifier").mkdir(parents=True)
        self.addCleanup(self._tmp.cleanup)

    def run_cli(self, role, path, *extra):
        return subprocess.run([sys.executable, "-I", str(SCRIPT), "--role", role, "--root", str(self.root), *extra],
                              input=json.dumps(event(path)), capture_output=True, text=True)

    def test_the_two_reviewers_can_deposit_and_keep_their_own_folder(self):
        for role, own in (("devils-advocate", "da"), ("verifier", "verifier")):
            self.assertIsNone(guard.decide(event(self.deposit / "item-1.md"), role, self.root), role)
            self.assertIsNone(guard.decide(event(self.root / f".playbook/reviews/{own}/f.md"), role, self.root), role)

    def test_every_other_role_is_refused_in_the_deposit(self):
        for role in guard.ROLES:
            if role in guard.DEPOSITORS:
                continue
            with self.subTest(role=role):
                self.assertIn("may not write", guard.decide(event(self.deposit / "item-1.md"), role, self.root))
                self.assertEqual(self.run_cli(role, self.deposit / "x.md").returncode, 2)

    def test_the_deposit_opens_nothing_else(self):
        for path in (self.root / "src/app.md", self.root / ".playbook/reviews/verifier/f.md", self.root / ".playbook/reviews/protected-findings-x/f.md"):
            self.assertIn("may write ONLY", guard.decide(event(path), "devils-advocate", self.root), str(path))

    def test_traversal_out_of_the_deposit_is_refused(self):
        self.assertIsNotNone(guard.decide(event(self.deposit / ".." / "da" / ".." / ".." / "x.md"), "devils-advocate", self.root))

    def test_a_missing_deposit_folder_is_refused_and_is_not_created(self):
        self.deposit.rmdir()
        self.assertIn("unavailable", guard.decide(event(self.deposit / "item.md"), "verifier", self.root))
        self.assertFalse(self.deposit.exists())
        self.assertEqual(self.run_cli("verifier", self.deposit / "item.md").returncode, 2)

    def test_a_symlinked_deposit_folder_is_refused(self):
        self.deposit.rmdir()
        elsewhere = self.root / "elsewhere"; elsewhere.mkdir(mode=0o700)
        self.deposit.symlink_to(elsewhere, target_is_directory=True)
        self.assertIn("symlink", guard.decide(event(self.deposit / "item.md"), "devils-advocate", self.root))

    def test_a_file_in_place_of_the_deposit_folder_is_refused(self):
        self.deposit.rmdir(); self.deposit.write_text("x", encoding="utf-8")
        self.assertIn("unavailable", guard.decide(event(self.deposit / "item.md"), "devils-advocate", self.root))

    def test_a_deposit_folder_readable_by_others_is_refused(self):
        os.chmod(self.deposit, 0o755)
        self.assertIn("700", guard.decide(event(self.deposit / "item.md"), "devils-advocate", self.root))
        self.assertEqual(self.run_cli("verifier", self.deposit / "item.md").returncode, 2)

    def test_the_installation_check_reports_each_fault_and_passes_a_good_folder(self):
        cli = lambda: subprocess.run([sys.executable, "-I", str(SCRIPT), "--check-folder", "--root", str(self.root)], capture_output=True, text=True)
        self.assertEqual(cli().returncode, 0)
        os.chmod(self.deposit, 0o750)
        self.assertEqual(cli().returncode, 1)
        os.chmod(self.deposit, 0o700); self.deposit.rmdir()
        self.assertEqual(cli().returncode, 1)

    def test_a_redirected_own_folder_does_not_open_anything_else(self):
        own = self.root / ".playbook/reviews/da"; own.rmdir(); (self.root / "src").mkdir()
        own.symlink_to(self.root / "src", target_is_directory=True)
        self.assertIn("redirected", guard.decide(event(own / "f.md"), "devils-advocate", self.root))
        self.assertIsNone(guard.decide(event(self.deposit / "item.md"), "devils-advocate", self.root))

    def test_edits_are_guarded_and_bad_input_fails_closed(self):
        self.assertIsNotNone(guard.decide(event(self.deposit / "f.md", "Edit"), "writer", self.root))
        self.assertIsNone(guard.decide({"tool_name": "Read", "tool_input": {"file_path": str(self.deposit / "f.md")}}, "writer", self.root))
        self.assertEqual(subprocess.run([sys.executable, "-I", str(SCRIPT), "--role", "verifier", "--root", str(self.root)], input="not json", capture_output=True, text=True).returncode, 2)
        self.assertIn("unknown role", guard.decide(event(self.deposit / "f.md"), "intruder", self.root))
        with self.assertRaises(ValueError):
            guard.decide({"tool_name": "Write"}, "verifier", self.root)


if __name__ == "__main__":
    unittest.main()
