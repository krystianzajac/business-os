"""The written rules for passing drafts on, in our team sheets: a named person does it, warnings come first, nobody gets what is about
them, and an approval covers every draft it relied on. Whether people and agents follow the rules is for the tests named in the sheet."""
from __future__ import annotations

import re
import unittest
from pathlib import Path

DEPARTMENTS = Path(__file__).resolve().parent.parent / "blueprint-contract" / "departments"
OWNERS = {"finance": ("finance owner",), "it-cybersecurity": ("security owner", "incident commander"),
          "quality-management": ("Quality owner", "Quality deputy"), "legal-compliance": ("legal owner", "legal backup")}
WHO = "Who gets a warning or a private note"


def section(text: str, heading: str) -> str:
    return text.split(f"\n## {heading}\n", 1)[1].split("\n## ", 1)[0]


def rows(text: str) -> list[list[str]]:
    return [[c.strip() for c in x.strip("|").split("|")] for x in text.splitlines() if x.startswith("|")][2:]


class HandoverRules(unittest.TestCase):
    def setUp(self):
        self.sheets = {f.parent.name: f.read_text(encoding="utf-8") for f in sorted(DEPARTMENTS.glob("*/README.md")) if f.parent.name in OWNERS}
        self.assertTrue(self.sheets)

    def each(self):
        for name, text in self.sheets.items():
            with self.subTest(name):
                yield text, rows(section(text, "How work passes between them")), OWNERS[name]

    def told(self, text):
        return re.search(r"^### Reviewer\n\n```text\n(.*?)\n```$", text, flags=re.M | re.S).group(1)

    def step(self, steps, words):
        at = [i for i, r in enumerate(steps) if words in r[3]]
        self.assertEqual(len(at), 1, words)
        return at[0]

    def test_a_named_person_passes_on_every_draft(self):
        for text, steps, owners in self.each():
            part = section(text, "How work passes between them")
            self.assertIn("The **carrier** is a named person, with a named deputy", part)
            self.assertIn("If a matter may concern the carrier, their deputy", part)
            self.assertNotRegex(text, r"handover\.py|`--[a-z]", "no tool decides who gets a draft")
            need = next(r for r in rows(section(text, "Before anyone switches it on")) if r[1].startswith("A carrier and a deputy"))
            for duty in owners:
                self.assertIn(duty, need[1])

    def test_warnings_then_private_notes_then_the_rest(self):
        for text, steps, _ in self.each():
            order = [self.step(steps, x) for x in ("before any review", "names a protected finding", "**The hold.**")]
            self.assertEqual(order, sorted(order))
            self.assertLess(order[0], next(i for i, r in enumerate(steps) if r[1] == "Reviewer"))
            self.assertIn("never held", steps[order[0]][3])
            self.assertIn("Nothing else goes out before that", steps[order[1]][3])

    def test_nobody_gets_a_warning_about_them(self):
        for text, steps, owners in self.each():
            part = section(text, WHO)
            self.assertIn("never from the draft", part)
            self.assertIn("Nobody gets what is about them, under any duty they hold", part)
            who = {r[0]: r[1:] for r in rows(part)}
            about = {f"The {d}": (d,) for d in owners} | {"Unclear": owners} | ({"Both": owners} if len(owners) > 1 else {})
            self.assertEqual(who.pop("The exception reviewer"), ["The business owner", "The business deputy"])
            self.assertEqual(set(who), {"Neither the " + " nor the ".join(owners), *about} if len(owners) > 1 else {"Somebody else, or nobody", *about})
            for case, concerned in about.items():
                first, later = who[case]
                self.assertEqual(first, "The exception reviewer", case)
                for duty in concerned:
                    self.assertNotIn(duty.lower(), later.lower(), case)
            if len(owners) > 1:
                self.assertIn("a case about either is a case about both", part)

    def test_a_case_about_the_exception_reviewer_goes_to_the_business_owner(self):
        for text, steps, _ in self.each():
            part = section(text, WHO)
            for words in ("goes to the business owner, or to the business deputy if it may also concern the business owner", "If it may concern both of them, it goes to the independent person", "does everything the exception reviewer does for that item", "The exception reviewer may not read that record"):
                self.assertIn(words, part)
            self.assertIn("concerns the exception reviewer, do not save it", self.told(text))
            self.assertIn("If the final answer says that a finding concerns the exception reviewer", steps[self.step(steps, "names a protected finding")][3])
            need = next(r[1] for r in rows(section(text, "Before anyone switches it on")) if "exception reviewer" in r[1])
            self.assertIn("business owner and a business deputy", need)
            self.assertIn("an independent person for a case about both", need)

    def test_the_exception_reviewer_also_gets_the_other_warnings(self):
        for text, steps, _ in self.each():
            first = steps[self.step(steps, "before any review")][3]
            self.assertIn("every other urgent draft of that item, also one that already went out", first)
            self.assertIn("earlier urgent drafts", steps[self.step(steps, "names a protected finding")][3])

    def test_a_case_about_an_owner_holds_the_whole_item(self):
        for text, steps, owners in self.each():
            hold = steps[self.step(steps, "**The hold.**")][3]
            for words in ("reads the whole text", "a protected finding on this item", "or is unclear", "the exception reviewer does this", "never the person concerned", "nobody else gets any other draft or review of the item", *owners, "the operator"):
                self.assertIn(words, hold)
            self.assertIn("On a held item, the person the exception reviewer names does this", steps[self.step(steps, "approves one set")][3])
            self.assertIn("cannot describe without pointing to the person you suspect", self.told(text))

    def test_protected_findings_open_only_to_the_exception_reviewer(self):
        for text, steps, _ in self.each():
            self.assertEqual([r[1] for r in steps if r[2].startswith("`protected-findings`")], ["Exception reviewer"])
            access = next(r for r in rows(section(text, "Access and limits")) if r[0] == "Protected findings")
            self.assertEqual(access[1], "No access")
            self.assertIn("only the exception reviewer opens", access[2])
            self.assertIn("The carrier does not open it", steps[self.step(steps, "names a protected finding")][3])
            self.assertIn('exactly "For the exception reviewer only"', self.told(text))

    def test_an_approval_covers_every_draft_relied_on_and_is_checked_again(self):
        for text, steps, _ in self.each():
            approve = self.step(steps, "approves one set")
            self.assertIn('every draft marked "relied on"', steps[approve][3])
            after = steps[approve + 1]
            self.assertEqual(after[1], "Carrier")
            self.assertIn("every fingerprint in the set", after[3])
            self.assertIn("void", after[3])
            self.assertIn("nobody marked counts as relied on", section(text, "How work passes between them"))
            self.assertIn('"relied on" or "not relied on"', self.told(text))

    def test_the_required_tests_cover_both_rules(self):
        for text, _, _ in self.each():
            tests = {r[0].strip("`"): r[2] for r in rows(section(text, "Tests that must pass before use"))}
            self.assertRegex(tests["protected-route"], r"A finding about the \w+ owner reaches the exception reviewer")
            self.assertIn('related draft marked "relied on"', tests["exact-draft-only"])
            self.assertRegex(self.told(text), r"conduct of the operator or the \w+ owner, save a separate draft in protected-findings")


if __name__ == "__main__":
    unittest.main()
