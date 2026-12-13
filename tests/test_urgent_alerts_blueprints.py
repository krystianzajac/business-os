"""Our team sheets: a named person passes on every draft, and nobody gets what is about them.
These read the written rules. Whether people and agents follow them is for the tests named in each sheet."""
from __future__ import annotations

import re
import unittest
from pathlib import Path

DEPARTMENTS = Path(__file__).resolve().parent.parent / "blueprint-contract" / "departments"
# The team's owner and the owner's deputy.
OWNERS = {"customer-experience": ("CX owner", "CX deputy"), "operations": ("Operations owner", "Operations deputy"),
          "people-culture": ("People owner", "People deputy"), "project-management": ("sponsor", "sponsor's deputy"),
          "executive-management": ("business owner", "business deputy")}
CARRIER = ("The carrier is a named person, with a named deputy. They read each draft and pass it on: urgent warnings first and at once, "
           "then private notes, then the review and the main draft. The draft never decides who gets it: the people come from the overlay. "
           "Nobody gets what is about them, under any duty they hold. If a warning is about its usual contact, or nobody confirms it, it "
           "goes to that contact's deputy. If a matter may concern the carrier, their deputy passes it on.")
ABOUT_REVIEWER = ("A case that may concern the exception reviewer goes to the business owner, or to the business deputy if it may also "
                  "concern the business owner, whoever else it is about. That person then does everything the exception reviewer does for "
                  "that item. The exception reviewer may not read that record or anything else about it.")
TOLD = ("If a finding concerns the exception reviewer, do not save it, because that person opens protected-findings. Say only that in "
        "your final answer, with the ID of the draft you checked and no facts. A person then looks into it.")
LINES = ("Urgent: what it is, in a few words\nSource: the records that show it\nWhat it says: the facts\nNot known: what is missing\n"
         "What to do now: the first step a person should take\n")


def section(sheet: str, heading: str) -> str:
    return sheet.partition(f"\n## {heading}\n")[2].partition("\n## ")[0]


def problems(sheet: str, owner: str, deputy: str) -> list[str]:
    people = section(sheet, "People and routes")
    part = people + section(sheet, "How work passes between them")
    rows = {r[0]: r for r in ([c.strip() for c in l.strip("|").split("|")] for l in part.splitlines() if re.match(r"\| \d+ \|", l))}
    step = lambda n: rows.get(str(n), [""] * 4)[3]
    routes = re.findall(r"^\d\. (.+)$", people, re.M)
    texts = re.findall(r"^### \w+\n\n```text\n(.*?)\n```$", sheet, re.M | re.S)
    reviewer = texts[-1] if texts else ""
    warnings = re.findall(r"^\| [^|]+ \| (The .+) \|$", part, re.M)
    both = "independent person" if owner == "business owner" else "business owner"
    setup = section(sheet, "Before anyone switches it on")
    return [why for bad, why in (
        (CARRIER not in part, "the carrier is not described in the shared words"),
        (re.search(r"handover\.py|--[a-z]|program the business controls", part + setup) is not None, "a tool or a program passes on drafts"),
        (any(f"Never the {owner} or the {deputy}" not in l for l in part.splitlines() if l.startswith(("| Carrier, with", "| Exception reviewer |"))),
         "the carrier or the exception reviewer may be the owner or the deputy"),
        (not warnings or any("If n" not in w or "deputy" not in w.split("If n")[1] for w in warnings), "a warning that nobody confirms goes nowhere"),
        (f"A case that may concern the {owner} goes to the {deputy}." not in routes, "a case about the owner does not go to the deputy"),
        (f"If it may concern both of them, it goes to the {both}." not in routes, "a case about the owner and the deputy has no route"),
        (ABOUT_REVIEWER not in routes, "a case about the exception reviewer has no route"),
        ("| Independent person | Handles a case about both the business owner and the business deputy." not in part, "nobody handles a case about the business owner and deputy"),
        ("Warnings first" not in step(2) or "stays open until somebody confirms" not in step(2), "a warning can wait or be forgotten"),
        ("An outside document that names a person is not enough" not in step(2), "a false letter can hold the owner's work"),
        (not step(5).find("Any warning first") < step(5).find("private note") < step(5).find("Then decides on step 6 **before**") < step(5).find("gives the draft and the review"),
         "the review or the draft can go out before the hold is decided"),
        ("there is a private note on this item, or if any warning on it may concern the " + owner not in step(6)
         or "every other draft and review of the item to the exception reviewer only" not in step(6), "the hold does not cover the draft and the review"),
        ("An urgent warning is never held" not in step(6), "the hold can stop an urgent warning"),
        (f"every other warning on the item, including one already passed on, also goes to the {deputy}" not in step(6), "the owner may be the only person who knows"),
        (f"the {deputy} decides the item in their place" not in step(7), "the owner may decide an item that is about them"),
        ("No person or agent has tried these steps yet" not in part, "the sheet does not say that the steps are untried"),
        ("exception reviewer" not in setup or '"People and routes"' not in setup, "the set-up does not ask for the people by name"),
        (len(texts) != 2 or any(LINES not in t for t in texts), "an agent is not told the five lines of a warning"),
        (any("Do not write who should get" not in t for t in texts), "an agent may choose who gets a warning"),
        (any('"unsure" with their title and the record that suggests it' not in t or 'Not knowing who did something is "no"' not in t for t in texts),
         "an agent may answer unsure without a person and a record"),
        ('"For the exception reviewer only", and do not write "urgent"' not in reviewer, "the reviewer is not told how to head a private note"),
        (TOLD not in reviewer, "the reviewer may save a finding where the person it is about can open it"),
        ("without pointing to the person you suspect" not in reviewer or "Do not mention a protected finding in the review" not in reviewer, "the review may warn the person suspected"),
    ) if bad]


class NamedCarrier(unittest.TestCase):
    def test_our_sheets_keep_a_matter_from_the_person_it_is_about(self):
        present = [d for d in OWNERS if (DEPARTMENTS / d).is_dir()]
        self.assertTrue(present)
        for d in present:
            with self.subTest(d):
                self.assertEqual(problems((DEPARTMENTS / d / "README.md").read_text(encoding="utf-8"), *OWNERS[d]), [])


if __name__ == "__main__":
    unittest.main()
