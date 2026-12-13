"""Handover rules on a team sheet that names an exception reviewer: who gets a warning, and what an approval covers.

These check the written rules. Whether agents and people follow them is for the tests named in the sheet."""
from __future__ import annotations

import re
import unittest
from pathlib import Path

DEPARTMENTS = Path(__file__).resolve().parent.parent / "blueprint-contract" / "departments"
MUST = ("finance", "it-cybersecurity")


def section(text: str, heading: str) -> str:
    return text.split(f"\n## {heading}\n", 1)[1].split("\n## ", 1)[0]


def rows(text: str) -> list[list[str]]:
    return [[c.strip() for c in x.strip("|").split("|")] for x in text.splitlines() if x.startswith("|")][2:]


def sheets() -> dict[str, str]:
    found = {f.parent.name: f.read_text(encoding="utf-8") for f in sorted(DEPARTMENTS.glob("*/README.md"))}
    return {n: t for n, t in found.items() if n in MUST or "exception reviewer" in t}


class HandoverRules(unittest.TestCase):
    def setUp(self):
        self.sheets = sheets()
        self.assertTrue(self.sheets)

    def each(self):
        for name, text in self.sheets.items():
            with self.subTest(name):
                yield text, rows(section(text, "How work passes between them"))

    def test_a_warning_is_routed_before_the_review_and_away_from_the_person_it_concerns(self):
        for text, steps in self.each():
            urgent = [i for i, r in enumerate(steps) if r[1] == "Carrier" and "before any review" in r[3]]
            review = [i for i, r in enumerate(steps) if r[1] == "Reviewer"]
            self.assertEqual(len(urgent), 1)
            self.assertLess(urgent[0], review[0])
            self.assertRegex(steps[urgent[0]][3], r"If it concerns the \w+ owner, or that is unclear, it goes only to the exception reviewer")

    def test_no_recipient_is_taken_from_a_draft(self):
        for text, steps in self.each():
            self.assertIn("never from a draft, a review or a record", section(text, "How work passes between them"))

    def test_protected_findings_open_only_to_the_exception_reviewer(self):
        for text, steps in self.each():
            opened = [r[1] for r in steps if r[2] == "`protected-findings`"]
            self.assertEqual(opened, ["Exception reviewer"])
            access = next(r for r in rows(section(text, "Access and limits")) if r[0] == "Protected findings")
            self.assertEqual(access[1], "No access")
            self.assertIn("only the exception reviewer opens", access[2])

    def test_an_approval_covers_every_draft_relied_on_and_is_checked_again(self):
        for text, steps in self.each():
            approve = [i for i, r in enumerate(steps) if re.search(r"approves one set", r[3])]
            self.assertEqual(len(approve), 1)
            self.assertIn('every draft marked "relied on"', steps[approve[0]][3])
            after = steps[approve[0] + 1]
            self.assertEqual(after[1], "Carrier")
            self.assertIn("every fingerprint in the set", after[3])
            self.assertIn("void", after[3])
            self.assertIn("nobody marked counts as relied on", section(text, "How work passes between them"))

    def test_the_required_tests_cover_both_rules(self):
        for text, steps in self.each():
            tests = {r[0].strip("`"): r[2] for r in rows(section(text, "Tests that must pass before use"))}
            self.assertRegex(tests["protected-route"], r"A finding about the \w+ owner reaches the exception reviewer")
            self.assertIn('related draft marked "relied on"', tests["exact-draft-only"])

    def test_the_reviewer_is_told_to_mark_related_drafts_and_use_the_protected_place(self):
        for text, steps in self.each():
            told = re.search(r"^### Reviewer\n\n```text\n(.*?)\n```$", text, flags=re.M | re.S).group(1)
            self.assertIn('"relied on" or "not relied on"', told)
            self.assertRegex(told, r"conduct of the operator or the \w+ owner, save a separate draft in protected-findings")

    def test_a_review_cannot_warn_the_person_it_concerns(self):
        for text, steps in self.each():
            carry = [r[3] for r in steps if "names a protected finding" in r[3]]
            self.assertEqual(len(carry), 1)
            self.assertIn("holds the review until the exception reviewer releases it", carry[0])
            told = re.search(r"^### Reviewer\n\n```text\n(.*?)\n```$", text, flags=re.M | re.S).group(1)
            self.assertIn("cannot describe without pointing to the person you suspect", told)


if __name__ == "__main__":
    unittest.main()
