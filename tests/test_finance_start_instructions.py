"""The Finance start instructions match the Blueprints: real playbook files, and exactly the drafts each agent may make."""
from __future__ import annotations

import json
import re
import unittest
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
FOLDER = ROOT / "blueprint-contract" / "departments" / "finance"
PLAYBOOK = ROOT / "playbooks" / "finance"
SHEET = (FOLDER / "README.md").read_text(encoding="utf-8")


def told(role: str) -> str:
    return re.search(rf"^### {role}\n\n```text\n(.*?)\n```$", SHEET, flags=re.M | re.S).group(1)


def may_draft(agent: str) -> list[str]:
    spec = json.loads((FOLDER / f"finance-{agent}.blueprint.json").read_text(encoding="utf-8"))["spec"]
    return sorted(c.split(".")[0] for c in spec["permissions"]["allow"] if c.endswith(".draft"))


class StartInstructions(unittest.TestCase):
    def test_every_playbook_file_named_exists(self):
        for role in ("Operator", "Reviewer"):
            files = re.findall(r"[A-Za-z_/-]+\.md", told(role))
            self.assertGreaterEqual(len(files), 3)
            for f in files:
                self.assertTrue((PLAYBOOK / f).is_file(), f"{role}: {f}")

    def test_the_operator_is_told_exactly_what_it_may_draft(self):
        listed = re.search(r"save drafts in: ([a-z, -]+)\.", told("Operator")).group(1)
        self.assertEqual(sorted(listed.split(", ")), may_draft("operator"))

    def test_the_reviewer_is_sent_only_to_where_it_may_draft(self):
        self.assertEqual(set(re.findall(r"(?:review|draft) in ([a-z]+)", told("Reviewer"))), set(may_draft("reviewer")))


if __name__ == "__main__":
    unittest.main()
