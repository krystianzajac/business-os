"""The book-a-meeting recipe: an invite with neither a place nor a link is refused, and the playbooks that book meetings link it."""
import re
import unittest
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
RECIPE = (ROOT / "recipes/book-a-meeting/RECIPE.md").read_text(encoding="utf-8")
LINKED = [
    "playbooks/executive-management/FORMS/FOUNDER_DIARY_AND_BRIEF.md",
    "playbooks/executive-management/FORMS/MEETINGS_AND_MINUTES.md",
    "playbooks/customer-experience/FORMS/ONBOARDING_PLAN_30_DAYS.md",
    "playbooks/executive-management/ROUTES.md",
    "playbooks/executive-management/COOKBOOK.md",
    "playbooks/executive-management/START_HERE.md",
    "playbooks/customer-experience/ROUTES.md",
    "playbooks/customer-experience/COOKBOOK.md",
    "playbooks/customer-experience/START_HERE.md",
]


class BookAMeeting(unittest.TestCase):
    def test_neither_place_nor_link_is_refused(self):
        self.assertIn("An invite with neither is never sent or saved.", RECIPE)
        self.assertRegex(RECIPE, r"(?s)Acceptance evidence.*neither, and no default link: refused\. Nothing is sent or saved")

    def test_every_check_is_a_numbered_step(self):
        steps = re.findall(r"(?m)^\d+\. \[[^\]]+\] \*\*([\w-]+)\.\*\*", RECIPE)
        self.assertEqual(steps, ["Place", "Time", "People", "Content", "Clashes", "Approval", "Read-back"])

    def test_it_is_a_draft_with_a_notice_and_an_example(self):
        self.assertIn("| Status | draft-only |", RECIPE)
        self.assertIn("v0.1.0-rc.1", RECIPE)
        self.assertIn("## Example", RECIPE)
        self.assertTrue((ROOT / "recipes/book-a-meeting/NOTICE.md").is_file())

    def test_the_playbooks_that_book_meetings_link_it(self):
        for rel in LINKED:
            with self.subTest(rel=rel):
                self.assertRegex((ROOT / rel).read_text(encoding="utf-8"), r"\]\((\.\./)+recipes/book-a-meeting/RECIPE\.md\)")
        self.assertIn("(book-a-meeting/RECIPE.md)", (ROOT / "recipes/README.md").read_text(encoding="utf-8"))


if __name__ == "__main__":
    unittest.main()
