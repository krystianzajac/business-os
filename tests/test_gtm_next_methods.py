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


# A public page teaches a general rule and never points to a record that its reader cannot open.
PRIVATE = re.compile(
    r"\b(?:(?:ADR|RM|RR|FF|FO|XFI)-(?:[A-Z]+-)?|CC-[A-Z]+)\d+|\bK-\d+\b|programme[ ]evidence|field[ ](?:observation|feedback)"
    r"|adopter[ ]feedback|gap[ ]analys|private[ ](?:source|record id|analys)", re.I)


class Methods(unittest.TestCase):
    def test_no_page_points_to_a_record_that_readers_cannot_open(self):
        for text in ("ADR" + "-0000", "RM" + "-XX-0000", "K" + "-0000", "programme" + " evidence", "field" + " observation", "gap" + " analysis"):
            self.assertRegex(text, PRIVATE)
        pages = [*sorted(p for p in (ROOT / "playbooks/gtm").rglob("*") if p.is_file()), ROOT / "docs/ecosystem/gtm-next-gaps.md"]
        for page in pages:
            for number, line in enumerate(page.read_text(encoding="utf-8").splitlines(), 1):
                self.assertNotRegex(line, PRIVATE, f"{page.relative_to(ROOT)}:{number}")

    def test_the_gap_list_is_a_work_list_and_no_candidate_package_remains(self):
        self.assertTrue((ROOT / "docs/ecosystem/gtm-next-gaps.md").is_file())
        self.assertFalse((ROOT / "candidates/gtm-3.1").exists())
        self.assertNotIn("gtm-3.1", (ROOT / "packages.json").read_text(encoding="utf-8"))
        self.assertNotIn("gtm-3.1", (ROOT / "templates/playbook/not-refreshed.json").read_text(encoding="utf-8"))

    def sections(self):
        for page in PAGES:
            for part in re.split(r"^## ", read(page), flags=re.M)[1:]:
                title, body = part.split("\n", 1)
                yield page, title, body

    def test_the_lead_names_a_model_and_no_role_file_inherits_one(self):
        section = read("BOOTSTRAP_AND_RUNTIME.md").split("## Model routing\n")[1].split("\n## ")[0]
        self.assertIn("always name one", section)
        agents = FOLDER.parent / "AGENTS"
        self.assertIn('"Model routing"', (agents / "lead.md").read_text(encoding="utf-8"))
        for page in agents.glob("*.md"):
            front = page.read_text(encoding="utf-8").split("\n---\n")[0]
            self.assertNotRegex(front, r"(?im)^\s*model\s*:", page.name)  # the Model: line is in the body (templates v4)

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
        pages = [p for p in (FOLDER.parent / "FORMS").glob("*.md") if "### Draft quality" in p.read_text(encoding="utf-8")]
        self.assertEqual(len(pages), 17)
        for page in pages:
            first = page.read_text(encoding="utf-8").split("### Draft quality (a first draft must pass these)\n\n")[1].split("\n")[0]
            self.assertIn("Every section of the template is present", first, page.name)
            self.assertIn("The output ends with this checklist, filled in", first, page.name)

    def test_outbound_may_be_drafted_at_any_time_and_nothing_is_sent_before_approval(self):
        text = (FOLDER.parent / "FORMS" / "OUTBOUND_SEQUENCES.md").read_text(encoding="utf-8")
        self.assertIn("Draft at any time; without them, nothing is sent.", text)
        self.assertIn("- [ ] Nothing is sent without the T3 approval reference and channel matrix from section 1.", text)
        self.assertNotIn("reply 'no'", text)

    def test_the_weekly_retro_follows_the_recipe_and_is_no_second_review(self):
        text = (FOLDER.parent / "MASTER_PLAYBOOK.md").read_text(encoding="utf-8").split("\n## Weekly self-improvement retro\n")[1].split("\n## ")[0]
        for words in ("Hold one every week with the recipe", "`weekly-retro`", "which has its own check", "not a second one", "**Failure signals:**", "**Metric:**"):
            self.assertIn(words, text)
        for gone in ("WEEKLY_RETRO", "proposed separately", "are approved", "SHA-256"):
            self.assertNotIn(gone, text)
        self.assertNotRegex(text, r"[0-9a-f]{64}")


if __name__ == "__main__":
    unittest.main()
