"""Urgent warnings and protected findings on our team sheets: what the shared check in tests/test_handover.py (contract) does
not cover. These read the written rules. Whether a carrier follows them is for the tests named in the sheet."""
from __future__ import annotations

import re
import unittest
from pathlib import Path

DEPARTMENTS = Path(__file__).resolve().parent.parent / "blueprint-contract" / "departments"
OWNERS = {"customer-experience": "CX owner", "operations": "Operations owner", "people-culture": "People owner",
          "project-management": "sponsor", "executive-management": "business owner"}
HEADING = "For the independent contact only"


def section(sheet: str, heading: str) -> str:
    return sheet.partition(f"\n## {heading}\n")[2].partition("\n## ")[0]


def problems(sheet: str, owner: str) -> list[str]:
    duty = owner.lower().replace(" ", "-")
    steps = section(sheet, "How work passes between them")
    rows = [[c.strip() for c in line.strip("|").split("|")] for line in steps.splitlines() if line.startswith("| ")][1:]
    texts = re.findall(r"^### \w+\n\n```text\n(.*?)\n```$", sheet, re.M | re.S)
    told = re.search(r"^### Reviewer\n\n```text\n(.*?)\n```$", sheet, re.M | re.S).group(1)
    hold = [r[3] for r in rows if "**The hold.**" in r[3]]
    opens = [r for r in rows if r[2].startswith("`protected-findings`")]
    private = re.findall(r"--kind private --to ([a-z -]+?) --about", steps)
    return [why for bad, why in (
        (f"The carrier is never the {owner}" not in steps, "the carrier may be the owner"),
        (not re.search(rf"--about {duty}\b", steps), "no command for a matter about the owner"),
        ("independent-contact --deputy" not in steps, "a warning about the owner does not also go to the independent contact"),
        ("`nobody` only if" not in steps, "nothing limits the answer `nobody`"),
        (not private or set(private) != {"independent-contact"}, "a protected finding may go to somebody other than the independent contact"),
        ([r[1] for r in opens] != ["Independent contact"], "somebody other than the independent contact opens a protected finding"),
        (len(hold) != 1 or "every other draft and review" not in hold[0] or "--to independent-contact" not in hold[0], "the hold does not cover the draft and the review"),
        (len(hold) != 1 or "every other warning of the item, including one already passed on" not in hold[0] or not re.search(r"--to [a-z -]*independent-contact --deputy [a-z-]+ --about nobody", hold[0]),
         "the owner may be the only person who gets another warning on the item"),
        ("includes a deputy" not in steps, "a warning about a deputy may go to that deputy"),
        (len(hold) != 1 or "An urgent warning is never held" not in hold[0], "the hold can stop an urgent warning"),
        (not opens or not re.search(rf"Decides what the {owner} .*may see and when, and who decides", opens[0][3]), "nobody independent decides what the owner may see"),
        (any("Do not write who should get" not in t for t in texts) or len(texts) != 2, "an agent may choose who gets a warning"),
        (any('"unsure" with their title and the record that suggests it' not in t or 'Not knowing who did something is "no"' not in t for t in texts),
         "an agent may answer unsure without a person and a record"),
        ("An outside document that names a person is not enough" not in steps, "a false letter can hold the owner's work"),
        (HEADING not in told or 'do not write "urgent"' not in told, "the reviewer is not told how to head a protected finding"),
        ("without pointing to the person you suspect" not in told or "Do not mention a protected finding in the review" not in told, "the review may warn the person suspected"),
        ("Releasing a held item has not been tried" not in steps, "the untested release is not stated"),
    ) if bad]


class UrgentAndProtected(unittest.TestCase):
    def test_our_sheets_keep_a_matter_from_the_person_it_is_about(self):
        present = [d for d in OWNERS if (DEPARTMENTS / d).is_dir()]
        self.assertTrue(present)
        for d in present:
            with self.subTest(d):
                self.assertEqual(problems((DEPARTMENTS / d / "README.md").read_text(encoding="utf-8"), OWNERS[d]), [])


if __name__ == "__main__":
    unittest.main()
