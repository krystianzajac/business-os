"""The Coding v6.12 candidate's scratch items: one scratch subfolder per agent in the brief, a "Scratch paths written"
line in the verifier and reviewer reports, and an optional supervisor listing of root-level scratch files.

Run: python3 -I -m unittest discover -s tests -v   (from the repository root)
"""
from __future__ import annotations

import re
import unittest
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
README = ROOT / "playbooks" / "coding-candidate-6.12" / "README.md"
RELEASED = ROOT / "playbooks" / "coding"


def item(prefix: str) -> str:
    text = README.read_text(encoding="utf-8")
    m = re.search(r"^- " + re.escape(prefix) + r"(.+)$", text, re.M)
    if m is None:
        raise AssertionError(f"candidate README item missing: {prefix}")
    return m.group(1)


class ScratchRule(unittest.TestCase):
    def test_brief_line(self) -> None:
        rule = item("`TEMPLATES/TASK_CARD.md`, the agent brief (implementer, verifier and reviewer briefs), ")
        self.assertIn(
            '"Use `<scratch>/<your-agent-name>/` for every temporary file; never write at the scratch root."', rule
        )

    def test_report_line_for_verifier_and_reviewer(self) -> None:
        rule = item("`AGENTS/independent-verifier.md` and `AGENTS/combined-reviewer.md`, ")
        self.assertIn("**Scratch paths written**", rule)
        self.assertIn("under the agent's own subfolder", rule)

    def test_supervisor_check_is_optional_and_not_a_guard(self) -> None:
        rule = item("`AGENTS/lead.md`, the periodic supervision check, ")
        self.assertIn("**optional**", rule)
        self.assertIn("newer than the session start", rule)
        self.assertIn("It is a listing, not a guard", rule)

    def test_released_files_targeted_exist(self) -> None:
        for rel in ("TEMPLATES/TASK_CARD.md", "AGENTS/independent-verifier.md", "AGENTS/combined-reviewer.md", "AGENTS/lead.md"):
            self.assertTrue((RELEASED / rel).is_file(), rel)


if __name__ == "__main__":
    unittest.main()
