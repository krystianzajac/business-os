"""The written rules for passing drafts on, in our team sheets: a named person does it, warnings come first, one rule for every
sensitive case, and an approval covers every draft it relied on. Whether people and agents follow the rules is for the tests named in the sheet."""
from __future__ import annotations

import re
import unittest
from pathlib import Path

DEPARTMENTS = Path(__file__).resolve().parent.parent / "blueprint-contract" / "departments"
OWNERS = {"finance": ("finance owner",), "it-cybersecurity": ("security owner", "incident commander"),
          "quality-management": ("Quality owner", "Quality deputy"), "legal-compliance": ("legal owner", "legal backup")}
WHO = "People and routes"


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

    def test_one_rule_for_every_sensitive_case(self):
        """Anything that may concern anybody in the table goes to one independent person. There is no second route."""
        for text, steps, owners in self.each():
            part = section(text, WHO)
            people = " ".join(r[0] for r in rows(part))
            for who in (*owners, "carrier and their deputy", "business owner and the business deputy"):
                self.assertIn(who, people)
            self.assertNotIn("independent person", people, "that person is nobody in the table")
            for words in ("may concern anyone in this table, or where that is unsure, goes to the independent person and to nobody else", "which are held until then", "never from the draft"):
                self.assertIn(words, part)
            for told in (part, *(r[3] for r in steps), *re.findall(r"^```text\n(.*?)\n```$", text, flags=re.M | re.S)):
                self.assertNotRegex(told.lower(), "exception reviewer|not concerned", "no other route")
            self.assertIn("An urgent warning is never held", part)
            need = " ".join(r[1] for r in rows(section(text, "Before anyone switches it on")))
            for words in ("An independent person, by name", "a business owner and a business deputy", "team list"):
                self.assertIn(words, need)

    def test_the_carrier_does_not_open_a_sensitive_draft(self):
        for text, steps, _ in self.each():
            first = steps[self.step(steps, "before any review")][3]
            self.assertIn("the carrier does not open it", first)
            self.assertIn("goes to the independent person alone", first)
            self.assertIn("every other urgent draft of that item, also one that already went out", first)
            for role in ("Operator", "Reviewer"):
                told = re.search(rf"^### {role}\n\n```text\n(.*?)\n```$", text, flags=re.M | re.S).group(1)
                self.assertIn("team list in your task", told)
            self.assertIn('"business owner" if it may concern the independent person, "independent person" if it may concern somebody else on the team list, if you are unsure or if the list is missing', text)

    def test_a_case_about_the_independent_person_goes_to_the_business_owner(self):
        for text, steps, _ in self.each():
            self.assertIn("A case about the independent person goes to the business owner, who then does everything", section(text, WHO))
            for words in ("before any review", "names a protected finding"):
                self.assertIn('"business owner"', steps[self.step(steps, words)][3])
            self.assertIn("If a finding may concern the independent person, do not save it", self.told(text))

    def test_a_sensitive_warning_still_reaches_the_people_who_must_act(self):
        for text, steps, _ in self.each():
            self.assertIn("passes its safety facts at once to the people who must act, except anyone it may concern", section(text, WHO))

    def test_a_sensitive_case_holds_the_whole_item(self):
        for text, steps, _ in self.each():
            hold = steps[self.step(steps, "**The hold.**")][3]
            for words in ("reads the whole text", "if a case or finding on this item went to the independent person", "decides who sees every other draft and review of the item", "Until then nobody gets them"):
                self.assertIn(words, hold)
            self.assertIn("On a held item, the person the independent person names does this", steps[self.step(steps, "approves one set")][3])
            self.assertIn("cannot describe without pointing to the person you suspect", self.told(text))

    def test_protected_findings_open_only_to_the_exception_reviewer(self):
        for text, steps, _ in self.each():
            self.assertEqual([r[1] for r in steps if r[2].startswith("`protected-findings`")], ["Independent person"])
            access = next(r for r in rows(section(text, "Access and limits")) if r[0] == "Protected findings")
            self.assertEqual(access[1], "No access")
            self.assertIn("only the independent person opens", access[2])
            self.assertIn("The carrier does not open it", steps[self.step(steps, "names a protected finding")][3])
            self.assertIn('exactly "For the independent person only"', self.told(text))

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
            self.assertRegex(tests["protected-route"], r"A finding about the \w+ owner reaches the independent person")
            self.assertIn('related draft marked "relied on"', tests["exact-draft-only"])
            self.assertRegex(self.told(text), r"conduct of the operator or of anybody on the team list in your task, save a separate draft in protected-findings")


if __name__ == "__main__":
    unittest.main()
