"""Start instructions on the team sheets match the Blueprints: real playbook files, and exactly the drafts each agent may make."""
from __future__ import annotations

import json
import re
import unittest
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
HEADING = "## What each agent is told at the start"
SHEETS = {p.parent: p.read_text(encoding="utf-8") for p in sorted((ROOT / "blueprint-contract" / "departments").glob("*/README.md"))}
SHEETS = {folder: text for folder, text in SHEETS.items() if HEADING in text}


def told(sheet: str, role: str) -> str:
    return re.search(rf"^### {role}\n\n```text\n(.*?)\n```$", sheet, flags=re.M | re.S).group(1)


def may_draft(folder: Path, agent: str) -> list[str]:
    spec = json.loads(next(folder.glob(f"*-{agent}.blueprint.json")).read_text(encoding="utf-8"))["spec"]
    return sorted(c.split(".")[0] for c in spec["permissions"]["allow"] if c.endswith(".draft"))


class StartInstructions(unittest.TestCase):
    def test_at_least_one_sheet_has_them(self):
        self.assertTrue(SHEETS)

    def test_every_playbook_file_named_exists(self):
        for folder, sheet in SHEETS.items():
            for role in ("Operator", "Reviewer"):
                files = re.findall(r"[A-Za-z_/-]+\.md", told(sheet, role))
                self.assertGreaterEqual(len(files), 3)
                for f in files:
                    self.assertTrue((ROOT / "candidates" / folder.name / f).is_file(), f"{folder.name} {role}: {f}")

    def test_the_operator_is_told_exactly_what_it_may_draft(self):
        for folder, sheet in SHEETS.items():
            with self.subTest(folder.name):
                listed = re.search(r"save drafts in: ([a-z, -]+)\.", told(sheet, "Operator")).group(1)
                self.assertEqual(sorted(listed.split(", ")), may_draft(folder, "operator"))

    def test_the_reviewer_is_sent_only_to_where_it_may_draft(self):
        for folder, sheet in SHEETS.items():
            with self.subTest(folder.name):
                self.assertEqual(set(re.findall(r"(?:review|draft) in ([a-z]+)", told(sheet, "Reviewer"))), set(may_draft(folder, "reviewer")))


if __name__ == "__main__":
    unittest.main()
