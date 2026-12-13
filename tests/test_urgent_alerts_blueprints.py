"""Our team sheets: a named person passes on drafts, and the agents stop on a matter about the business's own people.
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
# The same words as in templates/playbook/AGENTS/README.md.
RULE = """**Not for cases about the business's own people.**

- **When to stop:** if a matter may be about what somebody in the business did, failed to do or hid, or could gain from, or if that is unsure, the agent stops work on that item. Being named in a record, a late task or an ordinary mistake is not enough to stop.
- **What the agent says:** it does not describe the matter or hint at it in any draft, review, warning or answer. For that item its final answer gives only the item's ID and "Stopped: a matter for the independent person."
- **What is kept:** the source records stay as they are. Only the reviewer, which is the verifier or the devil's advocate, saves what it has, in `protected-findings`. Only the independent person opens that place, and does so every working day.
- **What the carrier does:** passes on that ID and sentence to the independent person and nothing else, and holds the item until the business says how it goes on.
- **Who handles it:** the business, under its own policy, outside the agent team.
- **Danger to a person:** the agent still saves the normal urgent warning, with the danger and the first step only, naming nobody and hinting at nobody. If it cannot do that, it only stops. The independent person gets a copy of that warning, unless the agent said only "Stopped."
- **A matter about the independent person:** the agent saves nothing about the matter and says only "Stopped." If there is also a danger to a person, the rule on danger above still applies. The business needs its own route for this.

Known limits: the carrier learns that a matter exists on that item. What an agent other than the reviewer noticed reaches the independent person only if the carrier passes the message on. A matter about the independent person has no route through the agents."""
TOLD = ("did, failed to do or hid, or could gain from, or if you are unsure, stop work on that item.", "a late task or an ordinary mistake is not enough to stop.",
        "Do not describe the matter or hint at it in any draft, review, warning or answer.",
        'your final answer gives only its ID and "Stopped: a matter for the independent person."',
        "with the danger and the first step only, naming nobody and hinting at nobody.", "If you cannot do that, only stop.",
        'If the matter may be about the independent person, whom your task names, save nothing about the matter and say only "Stopped." The rule on a danger to a person still applies.')
SAVED = ("Save no review of it. Save what you have as a separate draft in protected-findings, with exactly \"For the independent person only\" as its "
         "title and first line, and do not mention that draft anywhere.")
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
        (RULE not in people, "the rule on the business's own people is not in the shared words"),
        (re.search(r"exception reviewer|sensitive case|normal route|team list", sheet) is not None, "an earlier route is still there"),
        (re.search(r"handover\.py|--[a-z]|program the business controls", part + setup) is not None, "a tool or a program passes on drafts"),
        ("the people come from the overlay, never from a draft" not in people, "a draft may decide who gets it"),
        (f"passes it on. Never the {owner} or the {deputy} |" not in people, "the carrier may be the owner or the deputy"),
        (any(f"| {who}" not in people for who in (owner[0].upper() + owner[1:] + ", with a deputy", "Carrier, with a deputy", "Independent person | Takes every matter"))
         or "ppoints the independent person" not in people or "Act for their own area" not in people, "somebody is missing from the people"),
        (not warnings or any("If n" not in w or "deputy" not in w.split("If n")[1] for w in warnings), "a warning that nobody confirms goes nowhere"),
        ("Warnings first" not in step(2) or "stays open until somebody confirms" not in step(2), "a warning can wait or be forgotten"),
        ("passes on only the danger and the first step, and holds the item" not in step(2), "a warning can tell the usual people about a matter"),
        ("the independent person gets a copy of the warning at the same time, unless the agent said only \"Stopped.\"" not in step(2), "the person a danger is about may be the only one who knows"),
        ('marked "Stopped"' not in step(2) or "goes no further" not in step(2), "a stopped item can go on to the reviewer"),
        (not -1 < step(5).find("Any warning first") < step(5).find('every item marked "Stopped"') < step(5).find("Nothing else goes out before that") < step(5).find("gives the draft and the review"),
         "a review can go out before a stopped item is held"),
        ("holds the item and tells the independent person only that there is one" not in step(5), "a carrier who sees such a matter has no rule"),
        ("No person or agent has tried these steps yet" not in part, "the sheet does not say that the steps are untried"),
        ("only the independent person can open" not in setup or '"People and routes"' not in setup or "names the independent person" not in setup
         or "The business's own policy and route" not in setup, "the set-up does not ask for the people, the place and the policy"),
        (len(texts) != 2 or any(LINES not in t for t in texts), "an agent is not told the five lines of a warning"),
        (any("Do not write who should get" not in t for t in texts), "an agent may choose who gets a warning"),
        (any(x not in t for t in texts for x in TOLD), "an agent is not told when and how to stop"),
        ("protected-findings" in "".join(texts[:1]), "an agent that has no access is told to save a protected finding"),
        (SAVED not in reviewer, "the reviewer is not told how to save what it has"),
    ) if bad]


class NamedCarrier(unittest.TestCase):
    def test_our_sheets_stop_the_agents_on_a_matter_about_the_business_own_people(self):
        present = [d for d in OWNERS if (DEPARTMENTS / d).is_dir()]
        self.assertTrue(present)
        for d in present:
            with self.subTest(d):
                self.assertEqual(problems((DEPARTMENTS / d / "README.md").read_text(encoding="utf-8"), *OWNERS[d]), [])


if __name__ == "__main__":
    unittest.main()
