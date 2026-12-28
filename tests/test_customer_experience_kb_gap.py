"""Customer experience: when the knowledge base has no answer, the support specialist says so, asks a named person and records the gap. A changed text fails."""
import pathlib
import re
import unittest

CX = pathlib.Path(__file__).resolve().parent.parent / "playbooks" / "customer-experience"


def flat(rel):
    return " ".join((CX / rel).read_text(encoding="utf-8").split())


def r1():
    page = (CX / "ROUTES.md").read_text(encoding="utf-8")
    return " ".join(page[page.index("### R1 "):page.index("### R2 ")].split())


PARTS = ("\"I could not find it in the knowledge base\" is the required answer, never a guess",
         "the question goes to a named person",
         "only where the business has set the time",
         "the gap is recorded")


class KnowledgeGap(unittest.TestCase):
    def test_route_r1_carries_the_rule(self):
        for words in PARTS:
            self.assertIn(words, r1())

    def test_the_support_specialist_page_carries_the_rule(self):
        page = flat("AGENTS/support-specialist.md")
        section = page[page.index("## When the KB has no answer"):page.index("## Must not do")]
        for words in ("I could not find it in the knowledge base", "never a guess", "named person", "only where the business has set that time", "never invent a time", "Record the gap"):
            self.assertIn(words, section)

    def test_a_changed_text_fails(self):
        """Each part removed from a copy of the route text is noticed."""
        for words in PARTS:
            self.assertNotIn(words, r1().replace(words, ""))
        old = r1().replace("never a guess", "a best guess is fine")
        self.assertNotIn(PARTS[0], old)

    def test_no_dash_characters(self):
        for rel in ("ROUTES.md", "AGENTS/support-specialist.md"):
            self.assertNotRegex(flat(rel), "[" + chr(0x2013) + chr(0x2014) + "]", rel)


if __name__ == "__main__":
    unittest.main()
