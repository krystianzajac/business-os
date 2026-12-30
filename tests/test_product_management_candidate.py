"""Checks of the product management playbook: its small offline model runs, and its first page and boundaries are still there.

Text checks prove what the pages say, never that the rules work. The model check has a mutation that must be rejected."""
import re
import shutil
import subprocess
import sys
import tempfile
import unittest
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
PM = ROOT / "playbooks" / "product-management"
GUARD = "return score if math.isfinite(score) else None"


def run_model(path: Path) -> subprocess.CompletedProcess:
    return subprocess.run([sys.executable, "-I", "-B", str(path)], capture_output=True, text=True, timeout=120, cwd=path.parent)


class Model(unittest.TestCase):
    def test_the_model_and_its_tests_pass(self):
        r = run_model(PM / "policy_model.py")
        self.assertEqual(r.returncode, 0, r.stdout + r.stderr)

    def test_a_model_that_accepts_a_score_that_is_not_finite_is_rejected(self):
        text = (PM / "policy_model.py").read_text(encoding="utf-8")
        self.assertIn(GUARD, text)
        with tempfile.TemporaryDirectory(prefix="pm-model-") as tmp:
            copy = Path(tmp) / "policy_model.py"
            copy.write_text(text.replace(GUARD, "return score"), encoding="utf-8")
            self.assertNotEqual(run_model(copy).returncode, 0)


class FirstPage(unittest.TestCase):
    def setUp(self):
        self.start = (PM / "START_HERE.md").read_text(encoding="utf-8")

    def test_it_says_what_it_does_for_an_owner_what_to_try_first_and_what_never_to_start_with(self):
        for words in ("**What it does for an owner.**", "**Try one job first", "**Never start with**"):
            self.assertIn(words, self.start)
        self.assertLess(self.start.index("**Never start with**"), self.start.index("## Adoption instruction"))

    def test_each_neighbouring_playbook_has_a_boundary_that_says_who_decides(self):
        section = self.start.split("## Where this playbook stops")[1].split("\n## ")[0]
        for name in ("GTM", "Project management", "Customer experience", "Coding"):
            line = [l for l in section.splitlines() if l.startswith(f"- **{name}**")]
            self.assertEqual(len(line), 1, name)
            self.assertRegex(line[0], r"decide")


class Registry(unittest.TestCase):
    def test_the_playbook_is_listed_and_the_readme_names_it(self):
        import json
        entry = [p for p in json.loads((ROOT / "packages.json").read_text(encoding="utf-8"))["packages"] if p["id"] == "product-management"]
        self.assertEqual(len(entry), 1)
        self.assertIn(entry[0]["status"], ("released", "release prepared"))  # prepared again before each later version, never a candidate
        self.assertIn("playbooks/product-management", (ROOT / "README.md").read_text(encoding="utf-8"))
        self.assertNotIn("product-management", (ROOT / "candidates" / "README.md").read_text(encoding="utf-8"))
        self.assertNotIn("product-management", (ROOT / "templates" / "playbook" / "not-refreshed.json").read_text(encoding="utf-8"))


if __name__ == "__main__":
    unittest.main()
