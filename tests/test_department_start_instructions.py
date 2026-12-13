"""Each team sheet tells its agents what to read, where a draft is saved and how the next agent opens it."""
from __future__ import annotations

import json
import re
import unittest
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
DEPARTMENTS = ROOT / "blueprint-contract" / "departments"
HEADING = "\n## What each agent is told at the start\n"


def playbook_folder(playbook_id: str) -> Path:
    """Where packages.json says the playbook is, because a candidate moves when it is released."""
    packages = json.loads((ROOT / "packages.json").read_text(encoding="utf-8"))["packages"]
    return ROOT / next(p["path"] for p in packages if p["id"] == playbook_id)


def sheets():
    """Every department whose team sheet has start text; a sheet without it is not checked yet."""
    return [p.parent for p in sorted(DEPARTMENTS.glob("*/README.md")) if HEADING in p.read_text(encoding="utf-8")]


def told(folder: Path, role: str) -> str:
    text = (folder / "README.md").read_text(encoding="utf-8")
    found = re.findall(rf"^### {role}\n\n```text\n(.*?)\n```$", text, flags=re.M | re.S)
    if len(found) != 1:
        raise AssertionError(f"{folder.name}: {len(found)} start texts for {role}")
    return found[0]


def agents(folder: Path):
    """(role as the sheet writes it, systems it may draft in) for each Blueprint in the folder."""
    for f in sorted(folder.glob("*.blueprint.json")):
        spec = json.loads(f.read_text(encoding="utf-8"))["spec"]
        yield spec["roles"][0].capitalize(), sorted(c.split(".")[0] for c in spec["permissions"]["allow"] if c.endswith(".draft"))


class StartInstructions(unittest.TestCase):
    def test_at_least_one_sheet_is_checked(self):
        self.assertTrue(sheets())

    def test_every_playbook_file_named_exists(self):
        for d in sheets():
            for role, _ in agents(d):
                files = re.findall(r"[A-Za-z_/-]+\.md", told(d, role))
                self.assertIn("CORE_RULES.md", files)
                self.assertTrue(any(f.startswith("AGENTS/") for f in files), f"{d.name} {role}")
                for f in files:
                    self.assertTrue((playbook_folder(d.name) / f).is_file(), f"{d.name} {role}: {f}")

    def test_each_agent_is_told_exactly_where_it_may_save(self):
        for d in sheets():
            for role, may in agents(d):
                text = told(d, role)
                if role == "Reviewer":
                    self.assertEqual(set(re.findall(r"(?:review|separate draft) in ([a-z-]+)", text)), set(may), d.name)
                else:
                    self.assertEqual(sorted(re.search(r"save drafts in: ([a-z, -]+)\.", text).group(1).split(", ")), may, d.name)

    def test_the_reviewer_is_told_it_cannot_open_the_draft_itself(self):
        for d in sheets():
            self.assertRegex(told(d, "Reviewer"), r"cannot open the \w+'s drafts", d.name)

    def test_every_handover_says_where_the_item_is(self):
        for d in sheets():
            text = (d / "README.md").read_text(encoding="utf-8")
            part = text.split("\n## How work passes between them\n", 1)[1].split("\n## ", 1)[0]
            table = [[c.strip() for c in x.strip("|").split("|")] for x in part.splitlines() if x.startswith("|")]
            self.assertEqual(table[0], ["Step", "Who", "Where the item is", "What happens"])
            self.assertGreaterEqual(len(table[2:]), 6, d.name)
            self.assertTrue(all(len(r) == 4 and all(r) for r in table[2:]), d.name)
            self.assertIn("carrier", text.split("\n## Before anyone switches it on\n", 1)[1], d.name)

    def test_each_text_will_fit_the_contract_field(self):
        for d in sheets():
            for role, _ in agents(d):
                lines = told(d, role).splitlines()
                self.assertTrue(len(lines) <= 40 and all(0 < len(x) <= 1000 for x in lines), f"{d.name} {role}")


if __name__ == "__main__":
    unittest.main()
