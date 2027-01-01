"""GTM: customer-facing work is confident copy. A draft status goes to the owner, never on the copy.

Run: python3 -I -m unittest discover -s tests -p test_gtm_confident_copy.py
"""
import re
import unittest
from pathlib import Path

G = Path(__file__).resolve().parents[1] / "playbooks/gtm"
MAKES = ("writer", "creative", "web-search", "paid-media", "lifecycle", "sales", "channel-community", "partnerships")
JUDGES = ("devils-advocate", "risk-compliance", "verifier")
RULE = "[rule 29](../CORE_RULES.md)"
ON_THE_COPY = re.compile(r'(?i)"draft:|\blabel the pitch|\bimages are labelled|\b(?:label(?:s|led)?|stamp(?:ed)?|watermark(?:ed)?)\b[^.;]*\b(?:draft|not yet approved|status)\b')


def read(name):
    return (G / name).read_text(encoding="utf-8")


def asks_for_a_label(text):
    return [m[0] for m in ON_THE_COPY.finditer(text)]


class ConfidentCopy(unittest.TestCase):
    def test_no_form_or_role_asks_for_a_label_or_status_on_the_copy(self):
        pages = sorted(G.glob("FORMS/*.md")) + sorted(G.glob("AGENTS/*.md"))
        self.assertGreater(len(pages), 30)
        for page in pages:
            with self.subTest(page.name):
                self.assertEqual(asks_for_a_label(page.read_text(encoding="utf-8")), [])

    def test_the_old_wordings_are_refused(self):
        for old in ('label any copy that uses those claims "draft: claims not yet approved"',
                    "anything using an unapproved claim is labelled as draft", "stamp the page with its status", "register, label the pitches, and", "Illustrative images are labelled as such"):
            self.assertTrue(asks_for_a_label(old), old)

    def test_the_rule_is_there_once_and_the_status_goes_to_the_owner(self):
        core = read("CORE_RULES.md")
        self.assertEqual(core.count("**29.** **Confident copy, nothing left to remove.**"), 1)
        for words in ("Doubts, assumptions and draft status go to the owner, outside the work.",
                      "the law, a platform, this playbook or the owner requires it", "put it where the requirement needs it, such as the opt-out in the email itself", "Never state what is false"):
            self.assertIn(words, core)
        self.assertIn("never on the page, ad, email or pitch", read("FORMS/README.md"))

    def test_each_making_role_says_the_rule_in_one_line(self):
        for role in MAKES:
            with self.subTest(role):
                text = read(f"AGENTS/{role}.md")
                self.assertIn(f"Take away until nothing is left to remove ({RULE}).", text)
                self.assertIn("no caveats, hedges, explainers or labels", text)

    def test_each_judging_role_points_to_the_rule_and_treats_a_caveat_as_a_defect(self):
        for role in JUDGES:
            with self.subTest(role):
                text = read(f"AGENTS/{role}.md")
                self.assertIn(f"an unrequested caveat is a defect ({RULE})", text)
                self.assertIn("names what requires it (the law, a platform, this playbook or the owner) or the statement that is false without it, or it is no finding", text)


if __name__ == "__main__":
    unittest.main()
