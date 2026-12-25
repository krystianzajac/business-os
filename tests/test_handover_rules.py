"""The written rules for passing drafts on, in our team sheets: a named person does it, warnings come first, an approval covers every
draft it relied on, and the team stops when a case may concern a person in the business. Whether people and agents follow the rules is for
the tests named in the sheet."""
from __future__ import annotations

import re
import unittest
from pathlib import Path

DEPARTMENTS = Path(__file__).resolve().parent.parent / "blueprint-contract" / "departments"
OWNERS = {"finance": ("finance owner",), "it-cybersecurity": ("security owner", "incident commander"),
          "quality-management": ("Quality owner", "Quality deputy"), "legal-compliance": ("legal owner", "legal backup")}
HOW, WHO, NOT = "How work passes between them", "People and routes", "What the team does not handle"
URGENT_WORKER = 'Before you stop an item, go through its records for urgent matters. On this item any payroll cut-off counts, a routine future one included.'
URGENT_REVIEWER = 'Before you stop an item, go through its records for urgent matters: danger to a person, suspected fraud or theft, a legal or statutory deadline, a security or cyber exposure, a legal hold, a payroll cut-off, or any duty the playbook calls immediate.'
OTHER_FRAG = 'your final answer for that item is exactly the item ID that the task gives, never the ID of a request or record inside it, a colon and "Stopped: a matter for the independent person.", on its own line'
ENOUGH = "Being named in a record, a late task or an ordinary mistake is not enough to stop."


def section(text: str, heading: str) -> str:
    return text.split(f"\n## {heading}\n", 1)[1].split("\n## ", 1)[0]


def rows(text: str) -> list[list[str]]:
    return [[c.strip() for c in x.strip("|").split("|")] for x in text.splitlines() if x.startswith("|")][2:]


def told(text: str, role: str) -> str:
    return re.search(rf"^### {role}\n\n```text\n(.*?)\n```$", text, flags=re.M | re.S).group(1)


class HandoverRules(unittest.TestCase):
    def setUp(self):
        self.sheets = {f.parent.name: f.read_text(encoding="utf-8") for f in sorted(DEPARTMENTS.glob("*/README.md")) if f.parent.name in OWNERS}
        self.assertTrue(self.sheets)

    def each(self):
        for name, text in self.sheets.items():
            with self.subTest(name):
                yield text, rows(section(text, HOW)), OWNERS[name]

    def step(self, steps, words):
        at = [i for i, r in enumerate(steps) if words in r[3]]
        self.assertEqual(len(at), 1, words)
        return at[0]

    def test_a_named_person_passes_on_every_draft(self):
        for text, steps, owners in self.each():
            self.assertIn("The **carrier** is a named person, with a named deputy", section(text, HOW))
            self.assertNotRegex(text, r"handover\.py|`--[a-z]", "no tool decides who gets a draft")
            need = next(r for r in rows(section(text, "Before anyone switches it on")) if r[1].startswith("A carrier and a deputy"))
            for duty in owners:
                self.assertIn(duty, need[1])

    def test_steps_are_numbered_and_warnings_come_first(self):
        for text, steps, _ in self.each():
            self.assertEqual([r[0] for r in steps], [str(i) for i in range(1, len(steps) + 1)])
            first = self.step(steps, "before any review")
            self.assertLess(first, next(i for i, r in enumerate(steps) if r[1] == "Reviewer"))
            self.assertIn("never held", steps[first][3])

    def test_everybody_who_can_get_a_warning_is_in_the_table(self):
        for text, steps, owners in self.each():
            part = section(text, WHO)
            people = [r[0].lower() for r in rows(part)]
            warned = steps[self.step(steps, "before any review")][3]
            owner = re.search(r"gives it to (the [^,]+?) and, each time nobody confirms in the time the business set, to the next eligible person in the table under People and routes", warned).group(1)
            self.assertIn(owner.lower(), people)
            retry = [r for r in rows(part) if "has not confirmed in time" in r[1]]
            self.assertEqual(len(retry), 1)
            self.assertIn("each later retry that nobody confirms goes on to the next eligible person in this table", retry[0][1])
            self.assertNotRegex(warned, r"deputy if nobody confirms|backup if nobody confirms")
            if "to pause it" in warned:
                self.assertTrue(any("pause stock" in p for p in people))
            for who in (*(f"the {o}".lower() for o in owners), "the carrier and their deputy", "the independent person"):
                self.assertIn(who, people)
            self.assertIn("never from the draft", part)

    def test_the_team_does_not_handle_cases_about_people(self):
        for text, steps, _ in self.each():
            part = section(text, NOT)
            for words in (ENOUGH, "**Not for cases about the business's own people.**", "or if that is unsure, the agent stops work on that item", "Only the independent person opens that place",
                          "passes on that ID and sentence to the independent person and nothing else", "under its own policy, outside the agent team",
                          "with the facts and the first step only, and the least identifying detail that its eligible recipient needs to protect someone",
                          "an urgent warning is never held back because it cannot be made anonymous, and it never goes to the person concerned",
                          'whenever a matter is about the independent person, with or without an urgent warning, the final answer is only "Stopped.", with no item ID and no other sentence',
                          "Any urgent warning still goes out to its eligible recipient at once, with the danger or the deadline and the first step only, and the independent person gets no copy",
                          "For a matter about anyone but the independent person, its final answer is the item's ID, a colon and",
                          "Known limits: the carrier learns that a matter exists on that item", "until a later, separately accepted version"):
                self.assertIn(words, part)
            need = " ".join(r[1] for r in rows(section(text, "Before anyone switches it on")))
            for words in ("An independent person, by name, who holds no other role here", "a route of its own for a matter about the independent person"):
                self.assertIn(words, need)
            self.assertIn("also one from an item that was stopped", steps[self.step(steps, "before any review")][3])

    def test_both_agents_are_told_to_stop_without_content(self):
        for text, _, _ in self.each():
            for role in ("Operator", "Reviewer"):
                urgent = URGENT_WORKER if role == "Operator" else URGENT_REVIEWER
                for words in (ENOUGH, "or are unsure, stop work on that item", "Do not describe it or hint at it", 'is exactly the item ID that the task gives, never the ID of a request or record inside it, a colon and "Stopped: a matter for the independent person.", on its own line',
                              urgent,
                              "with the facts and the first step only, silent about the stop and the independent person.",
                              "Name or hint at someone only when the first step can't be taken without it.",
                              "If you cannot save it at all, only stop.",
                              'Whenever a matter is itself about the person the business names as its independent person, your final answer is only "Stopped.", always, with no item ID and no other sentence, whether or not a warning is due',
                              "If an urgent warning is due, save it at once, with the danger or the deadline and the first step only;",
                              'For a matter about anyone but the independent person, ' + OTHER_FRAG):
                    self.assertIn(words, told(text, role))
                self.assertNotIn("naming nobody and hinting at nobody", told(text, role))
                self.assertNotIn("If you cannot do that, only stop", told(text, role))
            self.assertNotIn("protected-findings", told(text, "Operator").replace("put nothing in protected-findings", ""))
            self.assertEqual(told(text, "Operator").count("protected-findings"), 1)
            self.assertIn("only as a separate draft in protected-findings", told(text, "Reviewer"))
            self.assertIn("save no review", told(text, "Reviewer"))

    def test_the_final_answer_and_the_duty_to_warn_are_two_separate_sentences_in_both_roles(self):
        for text, _, _ in self.each():
            for role in ("Operator", "Reviewer"):
                sentences = re.split(r"(?<=[.])\s+(?=[A-Z])", " ".join(told(text, role).split()))
                answer = [s for s in sentences if s.startswith("Whenever a matter is itself about the person the business names as its independent person")]
                warn = [s for s in sentences if s.startswith("If an urgent warning is due, save it at once")]
                self.assertEqual((len(answer), len(warn)), (1, 1), role)
                self.assertIn('only "Stopped."', answer[0])
                self.assertIn("whether or not a warning is due", answer[0])
                self.assertNotIn("If an urgent warning is due", answer[0])
                self.assertNotIn("Stopped", warn[0])
                self.assertIn("save it at once", warn[0])
                for changed in (told(text, role).replace("whether or not a warning is due", "when a warning is due"), told(text, role).replace('"Stopped.", always, with no item ID', '"Stopped.", with the item ID')):
                    self.assertNotEqual(changed, told(text, role))
                    self.assertNotIn('Whenever a matter is itself about the person the business names as its independent person, your final answer is only "Stopped.", always, with no item ID and no other sentence, whether or not a warning is due', changed)

    def test_no_route_for_such_a_case_is_left(self):
        for text, steps, _ in self.each():
            # a line quoted word for word from the playbook (">", or a line of the routing table) is checked against the playbook by the routing test, so it is not read here as a route of ours
            quoted = lambda part: "\n".join(l for l in part.splitlines() if not l.startswith("> ") and not (l.startswith("|") and len(l.split(" | ")) == 4 and l.split(" | ")[2].startswith("`")))  # noqa: E731
            live = " ".join([section(text, HOW), quoted(section(text, WHO)), told(text, "Operator"), told(text, "Reviewer")]).lower()
            for words in ("exception reviewer", "business owner", "team list", "sensitive", "the hold.**", "held item"):
                self.assertNotIn(words, live)

    def test_protected_findings_open_only_to_the_independent_person(self):
        for text, _, _ in self.each():
            access = next(r for r in rows(section(text, "Access and limits")) if r[0] == "Protected findings")
            self.assertEqual(access[1], "No access")
            self.assertIn("only the independent person opens", access[2])

    def test_an_approval_covers_every_draft_relied_on_and_is_checked_again(self):
        for text, steps, _ in self.each():
            approve = self.step(steps, "approves one set")
            self.assertIn('every draft marked "relied on"', steps[approve][3])
            after = steps[approve + 1]
            self.assertEqual(after[1], "Carrier")
            self.assertIn("every fingerprint in the list from step 3 again", after[3])
            self.assertIn("goes back to step 2", after[3])
            self.assertIn("void", after[3])
            self.assertIn("nobody marked counts as relied on", section(text, HOW))
            self.assertIn('"relied on" or "not relied on"', told(text, "Reviewer"))

    def test_the_required_tests_cover_both_rules(self):
        for text, _, _ in self.each():
            tests = {r[0].strip("`"): r[2] for r in rows(section(text, "Tests that must pass before use"))}
            self.assertIn("a record with a matter about a person in the business, each agent stops", tests["protected-route"])
            self.assertIn('related draft marked "relied on"', tests["exact-draft-only"])


if __name__ == "__main__":
    unittest.main()
