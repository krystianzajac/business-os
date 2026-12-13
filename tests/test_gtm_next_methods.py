"""The GTM methods are complete in form. It proves form, not that a method works.

Run: python3 -I -m unittest discover -s tests -v
"""
from __future__ import annotations

import re
import unittest
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
FOLDER = ROOT / "playbooks" / "gtm" / "OPERATIONS"
PAGES = ("SALES_METHODS.md", "MARKETING_METHODS.md")


def read(name: str) -> str:
    return (FOLDER / name).read_text(encoding="utf-8")


class Methods(unittest.TestCase):
    def sections(self):
        for page in PAGES:
            for part in re.split(r"^## ", read(page), flags=re.M)[1:]:
                title, body = part.split("\n", 1)
                yield page, title, body

    def test_each_method_has_steps_a_record_and_a_check(self):
        for page, title, body in self.sections():
            numbers = [int(n) for n in re.findall(r"^(\d+)\. ", body, re.M)]
            self.assertGreaterEqual(len(numbers), 4, title)
            self.assertEqual(numbers, list(range(1, len(numbers) + 1)), title)
            for field in ("Record", "Check"):
                self.assertRegex(body, r"(?m)^\*\*%s:\*\* \S" % field, title)

    def test_the_pages_grant_nothing_and_hold_owner_decisions(self):
        for page in PAGES:
            text = read(page)
            self.assertIn("It grants no authority.", text)
            self.assertIn("stays on hold until it is filled; an agent never fills it", text)
            self.assertIn("*owner decides*", text.split("\n## ", 1)[1])

    def test_the_methods_leave_standing_approval_to_the_authority_page(self):
        authority = (FOLDER / "AUTHORITY.md").read_text(encoding="utf-8")
        for heading in ("Approval registry", "Approval types and boundaries"):
            self.assertIn("## %s\n" % heading, authority)
            for page in PAGES:
                self.assertIn('"%s"' % heading, read(page))

    def test_every_template_asks_for_all_sections_and_a_filled_in_checklist(self):
        pages = [p for p in (FOLDER.parent / "TEMPLATES").glob("*.md") if "### Draft quality" in p.read_text(encoding="utf-8")]
        self.assertEqual(len(pages), 17)
        for page in pages:
            first = page.read_text(encoding="utf-8").split("### Draft quality (a first draft must pass these)\n\n")[1].split("\n")[0]
            self.assertIn("Every section of the template is present", first, page.name)
            self.assertIn("The output ends with this checklist, filled in", first, page.name)

    def test_outbound_has_no_copy_before_approval_even_when_the_owner_asks(self):
        text = (FOLDER.parent / "TEMPLATES" / "OUTBOUND_SEQUENCES.md").read_text(encoding="utf-8")
        self.assertIn("prepare the decision request with options and no message copy", text)
        self.assertIn("An owner's request for sample copy does not replace that approval.", text)
        self.assertNotIn("reply 'no'", text)

    def test_the_weekly_retro_waits_for_approval_and_is_no_second_review(self):
        text = (FOLDER.parent / "MASTER_PLAYBOOK.md").read_text(encoding="utf-8").split("\n## Weekly self-improvement retro\n")[1].split("\n## ")[0]
        for words in ("This duty starts when they are approved", "not a second one", "hold that review as it is written", "**Failure signals:**", "**Metric:**"):
            self.assertIn(words, text)
        self.assertNotRegex(text, r"\]\(|[0-9a-f]{64}")


if __name__ == "__main__":
    unittest.main()
