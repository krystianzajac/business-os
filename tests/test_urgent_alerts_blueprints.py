"""Our team sheets: a named person passes on drafts, and a sensitive case goes to the independent person only.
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
RULES = (
    "Any case or finding that may concern anyone in this table, or where that is unsure, goes to the independent person and to nobody else. "
    "That person decides who sees the item's other drafts, which are held until then. Every other case follows the normal route.",
    "A case concerns a person if it is about something they did, failed to do or hid, or if they could gain from it staying unseen. "
    "Being named in a record, or having to decide about it, is not enough.",
    "A case about the independent person goes to the business owner, who then does everything the independent person does for that item.",
    "An urgent warning is never held. If it is a sensitive case, the independent person passes its safety facts at once to the people who "
    "must act, except anyone it may concern.",
    "the people come from the overlay, never from a draft")
TOLD = ("If a finding may concern the independent person, do not save it, because that person opens protected-findings. Say only "
        '"business owner" in your final answer, with the ID of the draft you checked and no facts.')
LINES = ("Urgent: what it is, in a few words\nSource: the records that show it\nWhat it says: the facts\nNot known: what is missing\n"
         "What to do now: the first step a person should take\n")


def section(sheet: str, heading: str) -> str:
    return sheet.partition(f"\n## {heading}\n")[2].partition("\n## ")[0]


def problems(sheet: str, owner: str, deputy: str) -> list[str]:
    people = section(sheet, "People and routes")
    part = people + section(sheet, "How work passes between them")
    rows = {r[0]: r for r in ([c.strip() for c in l.strip("|").split("|")] for l in part.splitlines() if re.match(r"\| \d+ \|", l))}
    step = lambda n: rows.get(str(n), [""] * 4)[3]
    texts = re.findall(r"^### \w+\n\n```text\n(.*?)\n```$", sheet, re.M | re.S)
    reviewer = texts[-1] if texts else ""
    warnings = re.findall(r"^\| [^|]+ \| (The .+) \|$", part, re.M)
    setup = section(sheet, "Before anyone switches it on")
    return [why for bad, why in (
        (any(rule not in people for rule in RULES), "the rule for sensitive cases is not in the shared words"),
        (re.search(r"exception reviewer|independent contact", sheet.partition("\n## Field test")[0]) is not None, "an earlier route is still there"),
        (re.search(r"handover\.py|--[a-z]|program the business controls", part + setup) is not None, "a tool or a program passes on drafts"),
        (f"passes it on. Never the {owner} or the {deputy} |" not in people, "the carrier may be the owner or the deputy"),
        (any(f"| {who}" not in people for who in (owner[0].upper() + owner[1:] + ", with a deputy", "Carrier, with a deputy", "Independent person | Opens every protected finding"))
         or "Appoints the independent person".lower() not in people.lower(), "somebody is missing from the people"),
        ("| Act for their own area, and get the warnings that the next table gives them |" not in people, "somebody who gets a warning is missing from the people"),
        (not warnings or any("If n" not in w or "deputy" not in w.split("If n")[1] for w in warnings), "a warning that nobody confirms goes nowhere"),
        ("Warnings first" not in step(2) or "stays open until somebody confirms" not in step(2), "a warning can wait or be forgotten"),
        ('says "independent person" for a warning, or says nothing, the carrier does not open it' not in step(2), "the carrier opens a sensitive warning"),
        ("An outside document that names a person is not enough" not in step(2), "a false letter can hold the owner's work"),
        ("the team list in the task" not in step(3) or "Never mentions a warning that went to the independent person" not in step(3), "the reviewer lacks the team list or learns of a sensitive warning"),
        (not -1 < step(5).find("Any warning first") < step(5).find("ID of each protected finding to the independent person, and does not open it") < step(5).find("Nothing else goes out before that"),
         "the review or the draft can go out before a protected finding"),
        ("it goes to the independent person alone" not in step(6) or "nobody gets any other draft or review of the item until that person says" not in step(6), "the hold does not cover the draft and the review"),
        ("Nobody else and neither agent can open `protected-findings`" not in step(7) or "Passes on anything that is not a sensitive case" not in step(7), "somebody else opens a protected finding, or an ordinary one stops there"),
        ("No person or agent has tried these steps yet" not in part, "the sheet does not say that the steps are untried"),
        ("only the independent person can open" not in setup or '"People and routes"' not in setup or "holds the team list" not in setup, "the set-up does not ask for the people, the list and the place"),
        (len(texts) != 2 or any(LINES not in t for t in texts), "an agent is not told the five lines of a warning"),
        (any("Do not write who should get" not in t for t in texts), "an agent may choose who gets a warning"),
        (any('for each one "independent person"' not in t or 'if you are unsure or if the list is missing, or else "normal route"' not in t
             or "or if they could gain from it staying unseen. Being named in a record, or not knowing who did something, is not enough" not in t
             or 'Give its facts only for "normal route"' not in t for t in texts), "an agent does not say which route a warning takes"),
        (not texts or "do not name it or hint at it in any other draft" not in texts[0], "an ordinary draft may hint at a sensitive case"),
        ('"For the independent person only", and do not write "urgent"' not in reviewer, "the reviewer is not told how to head a protected finding"),
        (TOLD not in reviewer, "the reviewer may save a finding where the person it is about can open it"),
        (any('If it may concern the independent person, say "business owner" instead' not in t for t in texts) or 'says "business owner", does the same' not in step(2)
         or 'says "business owner", gives the business owner' not in step(5) or "went to the independent person or the business owner" not in step(6), "a case about the independent person reaches them first"),
        ("the ID of each protected finding, and nothing else about it" not in reviewer, "the carrier learns what a protected finding says"),
        ("without pointing to the person you suspect" not in reviewer or "Do not mention a protected finding in the review" not in reviewer, "the review may warn the person suspected"),
    ) if bad]


class NamedCarrier(unittest.TestCase):
    def test_our_sheets_send_a_sensitive_case_to_the_independent_person_only(self):
        present = [d for d in OWNERS if (DEPARTMENTS / d).is_dir()]
        self.assertTrue(present)
        for d in present:
            with self.subTest(d):
                self.assertEqual(problems((DEPARTMENTS / d / "README.md").read_text(encoding="utf-8"), *OWNERS[d]), [])


if __name__ == "__main__":
    unittest.main()
