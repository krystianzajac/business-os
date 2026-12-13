"""Start texts and handovers on the team sheets: real playbook files, exact draft permissions, and a closed protected route."""
from __future__ import annotations

import json
import re
import unittest
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
DEPARTMENTS = ROOT / "blueprint-contract" / "departments"
OURS = ("customer-experience", "executive-management", "operations", "people-culture", "project-management")


def told(sheet: str, role: str) -> str:
    return re.search(rf"^### {role}\n\n```text\n(.*?)\n```$", sheet, flags=re.M | re.S).group(1)


def drafts(spec: dict) -> set[str]:
    return {c.split(".")[0] for c in spec["permissions"]["allow"] if c.endswith(".draft")}


class StartTexts(unittest.TestCase):
    def setUp(self):
        self.teams = []
        for name in OURS:
            folder = DEPARTMENTS / name
            if folder.is_dir():
                specs = {s["roles"][0]: s for s in (json.loads(p.read_text(encoding="utf-8"))["spec"] for p in folder.glob("*.json"))}
                worker = next(r for r in specs if r != "reviewer")
                self.teams.append((name, (folder / "README.md").read_text(encoding="utf-8"), worker, specs))
        self.assertTrue(self.teams)

    def test_every_playbook_file_named_exists(self):
        for name, sheet, worker, _ in self.teams:
            for role in (worker.capitalize(), "Reviewer"):
                files = re.findall(r"[A-Za-z_/-]+\.md", told(sheet, role))
                self.assertGreaterEqual(len(files), 3)
                for f in files:
                    self.assertTrue((ROOT / "playbooks" / name / f).is_file(), f"{name} {role}: {f}")

    def test_each_agent_is_told_exactly_where_it_may_draft(self):
        for name, sheet, worker, specs in self.teams:
            listed = re.search(r"save drafts in: ([a-z, -]+)\.", told(sheet, worker.capitalize())).group(1)
            self.assertEqual(set(listed.split(", ")), drafts(specs[worker]), name)
            self.assertEqual(set(re.findall(r"(?:review|draft) in ([a-z-]+)", told(sheet, "Reviewer"))), drafts(specs["reviewer"]), name)

    def test_only_the_reviewer_can_touch_protected_findings(self):
        for name, _, worker, specs in self.teams:
            held = {role: [c for c in s["permissions"]["allow"] if c.startswith("protected-findings.")] for role, s in specs.items()}
            self.assertEqual(held, {worker: [], "reviewer": ["protected-findings.draft"]}, name)

    def test_every_handover_step_names_a_place(self):
        for name, sheet, worker, specs in self.teams:
            table = sheet.split("\n## How work passes between them\n", 1)[1].split("\n## ", 1)[0]
            steps = [[c.strip() for c in x.strip("|").split("|")] for x in table.splitlines() if x.startswith("|")][2:]
            self.assertEqual([s[0] for s in steps], [str(i) for i in range(1, 9)], name)
            self.assertTrue(all(len(s) == 4 and all(s) for s in steps), name)
            self.assertEqual(set(re.findall(r"`([a-z-]+)`", steps[0][2])), drafts(specs[worker]), name)


if __name__ == "__main__":
    unittest.main()
