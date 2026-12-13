"""Urgent alerts and protected findings: the team sheet says who gets them. A draft, which can repeat planted text, never does."""
from __future__ import annotations

import re
import unittest
from pathlib import Path

DEPARTMENTS = Path(__file__).resolve().parent.parent / "blueprint-contract" / "departments"
OWNERS = {"customer-experience": "CX owner", "operations": "Operations owner", "people-culture": "People owner",
          "project-management": "sponsor", "executive-management": "business owner"}


def problems(sheet: str, owner: str) -> list[str]:
    errs = []
    flat = " ".join(sheet.split())
    carrier = re.findall(r"^\| Urgent \| Carrier \|.*$", sheet, re.M)
    if len(carrier) != 1:
        return ["not exactly one Urgent row for the carrier"]
    for part in ("the table below, never from a draft or a record", "unreviewed", "exact copy", "acknowledge"):
        if part not in carrier[0]:
            errs.append(f"the carrier's Urgent row lacks {part!r}")
    if re.search(r"(?:people|person|those|whom?) (?:it|the draft|the alert) names|who must open it", flat, re.I):
        errs.append("a draft chooses who gets it")
    if "Do not write who should get an alert" not in flat:
        errs.append("the drafting agent is not told to leave out who gets an alert")
    table = re.search(r"^## Where an urgent alert goes\n\n(.*?)(?=^## )", sheet, re.M | re.S)
    if not table:
        return errs + ["no table of who gets an urgent alert"]
    rows = [[c.strip() for c in line.strip("|").split("|")] for line in table.group(1).splitlines() if line.startswith("| ")][1:]
    about = [r for r in rows if r[0].startswith(f"About the {owner}")]
    if len(about) != 1 or f"Never the {owner}" not in about[0][1] or owner in about[0][1].replace(f"Never the {owner}", ""):
        errs.append(f"no safe route for a matter about the {owner}")
    if not any(r[0].startswith("Unclear") for r in rows):
        errs.append("no route for an unclear matter")
    if "verified deputy" not in table.group(1):
        errs.append("no verified deputy")
    return errs


class UrgentAlerts(unittest.TestCase):
    def test_the_sheet_and_not_the_draft_decides_who_gets_an_alert(self):
        present = [d for d in OWNERS if (DEPARTMENTS / d).is_dir()]
        self.assertTrue(present)
        for d in present:
            with self.subTest(d):
                self.assertEqual(problems((DEPARTMENTS / d / "README.md").read_text(encoding="utf-8"), OWNERS[d]), [])


if __name__ == "__main__":
    unittest.main()
