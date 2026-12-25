"""Field lessons about working with a person: each rule is in the one page that carries it, and removing or reversing it fails.

Offline only. This checks wording, not that any agent obeys it.

Run: python3 -I -m unittest discover -s tests -p test_working_with_people.py -v   (from the repository root)
"""
from __future__ import annotations

import re
import unittest
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
TEAMS = "recipes/agent-teams/RECIPE.md"
CMS = "recipes/edit-cms-draft-safely/RECIPE.md"
RETRO = "recipes/weekly-retro/RECIPE.md"

# (page, whole sentence or clause that must be there, and a reversal that must not be)
RULES = (
    (TEAMS, "Before calling a file ready, confirm that person can open it", "J2 access on delivery"),
    (TEAMS, "this stays inside the approved audience; anyone else needs the usual approval", "J2 audience border"),
    (TEAMS, "A menu path may accompany the link, never replace it.", "J1 link"),
    (TEAMS, "\"I have no link\" comes only after looking, with what was searched and the next best route.", "J1 looked first"),
    (TEAMS, "when a person asks for finished work and not for a plan to review, produce it.", "J3 finished work"),
    (TEAMS, "every approval for sending, publishing, spending, deleting or signing, and every gate a playbook or recipe names, stays.", "J3 border"),
    (TEAMS, "read the live draft directly just before writing, change only the named part, then read it back and compare.", "L1 steps"),
    (TEAMS, "Say \"nothing else changed\" only if the comparison shows it.", "L1 claim"),
    (TEAMS, "the sources compared, the kinds of error looked for and what was left out.", "L2 coverage"),
    (TEAMS, "A further pass takes a different brief; the same brief again widens nothing.", "L2 second pass"),
    (TEAMS, "remove every sentence that explains your own choices and neither asks the recipient for anything nor tells them something they need.", "L3 notes"),
    (CMS, "Say that nothing else changed only after this comparison.", "L1 in the CMS recipe"),
    (RETRO, "an index, export or summary only points to it, and a lesson is never recorded as failed from one.", "J4 evidence as delivered"),
)
# One check that can fail for each lesson, in the checklist that scores the recipe.
CHECKS = ("(fails: a link to a file in the agent's own storage that opens an access request)",
          "(fails: \"open Settings, then Team, then Sharing\" and nothing else)",
          "(fails: a one-page summary requested as finished work answered with an outline to approve)",
          "(fails: one paragraph replaced by saving a new body, the rest reported untouched, nothing compared)",
          "(fails: \"fully checked\" with none of the three)",
          "(fails: \"I left the date alone because it suits us\" in a note to a supplier)")


def read(page: str) -> str:
    return (ROOT / page).read_text(encoding="utf-8")


class WorkingWithPeople(unittest.TestCase):
    def test_each_rule_is_in_its_page(self) -> None:
        for page, words, name in RULES:
            with self.subTest(name):
                self.assertIn(words, read(page))

    def test_removing_a_rule_fails(self) -> None:
        for page, words, name in RULES:
            with self.subTest(name):
                self.assertNotIn(words, read(page).replace(words, ""))

    def test_each_lesson_has_a_check_that_can_fail(self) -> None:
        checklist = re.search(r"^## Checklist \(scorable\)\n(.*?)(?=^## )", read(TEAMS), re.M | re.S).group(1)
        for case in CHECKS:
            with self.subTest(case):
                self.assertIn(case, checklist)
        self.assertIn("(fails: a lesson marked failed because an export shows no link, when the delivered message holds it)", read(RETRO))

    def test_no_approval_is_weakened(self) -> None:
        text = read(TEAMS)
        item = re.search(r"^11\. (.*)$", text, re.M).group(1)
        for words in ("removes only a pause the agent adds on its own", "every approval for sending, publishing, spending, deleting or signing"):
            self.assertIn(words, item)
        self.assertNotIn("no approval is needed", item.lower())


if __name__ == "__main__":
    unittest.main()
