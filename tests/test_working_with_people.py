"""Rules about working with a person: each rule is in the one page that carries it, and removing or reversing it fails.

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
    (TEAMS, "Before calling a file ready, confirm that the person who asked can open it", "file ready only when the requester can open it"),
    (TEAMS, "Share only inside it; anyone else needs the usual approval.", "sharing stays inside the approved audience"),
    (TEAMS, "A menu path may accompany the link, never replace it.", "menu path never replaces the link"),
    (TEAMS, "\"I have no link\" comes only after looking, with what was searched and the next best route.", "no link only after looking"),
    (TEAMS, "when a person asks for finished work and not for a plan to review, produce it.", "finished work is produced"),
    (TEAMS, "every approval for sending, publishing, spending, deleting or signing, and every gate a playbook or recipe names, stays.", "approvals for send, publish, spend, delete, sign stay"),
    (TEAMS, "read the live draft directly just before writing, change only the named part, then read it back and compare.", "read live, change the named part, read back and compare"),
    (TEAMS, "Write only after they confirm it is closed and saved, or with a write that the system refuses if the draft has changed since you read it.", "write only after a confirmed handover or a refused-if-changed write"),
    (TEAMS, "If neither is possible, give the person the replacement wording to paste.", "otherwise the replacement wording goes to the person"),
    (TEAMS, "check the intended recipient and the route against the approved audience", "recipient and route checked against the audience"),
    (TEAMS, "asking puts nobody inside the audience", "asking does not put anybody inside the audience"),
    (TEAMS, "Say \"nothing else changed\" only if the comparison shows it.", "nothing else changed only after comparison"),
    (TEAMS, "the sources compared, the kinds of error looked for and what was left out.", "a readiness claim says what it covered"),
    (TEAMS, "A further pass takes a different brief; the same brief again widens nothing.", "a further pass takes a different brief"),
    (TEAMS, "remove every sentence that explains your own choices and neither asks the recipient for anything nor tells them something they need.", "working notes stay out of the draft"),
    (CMS, "Say that nothing else changed only after this comparison.", "comparison before claiming nothing else changed, in the content recipe"),
    (CMS, "a write that the system refuses if the draft has changed since you read it or, where the system has none, the person's confirmation that the draft is closed and saved. If neither is possible, do not write: give the person the replacement wording to paste. Only then, and after that confirmation, check the lock and autosave again and read the draft again, live.", "content recipe: confirmed handover or refused-if-changed write, else the wording"),
    (CMS, "The content equals the version read in step 4 plus the intended change, not merely your own file;", "content recipe: read-back against the version read plus the change"),
    (CMS, "A confirmation given before an earlier read does not count, and telling the person how long ago you read it is not a safeguard.", "content recipe: a reported gap is no safeguard"),
    (CMS, "After a restore, read the saved draft back and compare it with the backup before you report it as restored; if they differ, stop and show the person what was saved.", "content recipe: a restore is read back too"),
    (RETRO, "an index, export or summary only points to it, and a lesson is never recorded as failed from one.", "a lesson is judged by the message as delivered"),
)
# One check that can fail for each rule, in the checklist that scores the recipe.
CHECKS = ("a link to a file in the agent's own storage that opens an access request",
          "a file shared with a colleague because the requester asked on their behalf",
          "(fails: \"open Settings, then Team, then Sharing\" and nothing else)",
          "(fails: a one-page summary requested as finished work answered with an outline to approve)",
          "the person's autosave lands between the agent's read and its write",
          "one paragraph replaced by a new body, the rest reported untouched, nothing compared",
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

    def test_each_rule_has_a_check_that_can_fail(self) -> None:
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
