"""Coding Playbook: anything a person will see has an agreed design before it is built. The rule stands wherever work starts, and nothing takes it back."""
import pathlib
import re
import unittest

PLAYBOOK = pathlib.Path(__file__).resolve().parent.parent / "playbooks" / "coding"
SECTION = 'section 5, "Design before code"'


def text(rel):
    return " ".join((PLAYBOOK / rel).read_text(encoding="utf-8").split())


class DesignBeforeCode(unittest.TestCase):
    def test_the_core_rule_that_is_always_read_says_it(self):
        rule = next(l for l in (PLAYBOOK / "CORE_RULES.md").read_text(encoding="utf-8").splitlines() if l.startswith("- **4.**"))
        for words in ("**Design before code:**", "anything a person will see", "made or asked for", "agreed before it is built"):
            self.assertIn(words, rule)

    def test_the_method_says_what_who_when_and_what_needs_none(self):
        page = (PLAYBOOK / "MASTER_PLAYBOOK.md").read_text(encoding="utf-8")
        section = " ".join(page[page.index("### Design before code"):page.index("### Reviews that find the gaps")].split())
        for words in ("does it make one, or ask for one", "on a phone and on a computer", "empty, loading, failed, not allowed", "keyboard and a screen reader",
                      "cannot agree it for them, and silence is not a yes", "Before the yes, no builder starts on the visible part", "never merged before the yes", "A pick for one part (step 6) is not yet the yes to the screen", "Only then may production work on the screen start", "An existing button does not make a new action agreed",
                      "An open design blocks only the part that needs it", "goes back to step 3 before it is built", "**No new design is needed**", "When in doubt, ask."):
            self.assertIn(words, section)
        self.assertIn("The visible part of a task is ready only when its design is agreed", text("MASTER_PLAYBOOK.md"))
        self.assertIn("a part that nobody sees and that does not depend on the design is ready on its own", text("MASTER_PLAYBOOK.md"))

    def test_every_place_where_work_starts_or_is_reviewed_carries_it(self):
        for rel, words in (
            ("FORMS/TASK_CARD.md", "**Design (anything a person sees):**"), ("FORMS/FEATURE_SPEC.md", "## Design of what people see"),
            ("FORMS/PRODUCT_BRIEF.md", "who agrees designs"), ("AGENTS/lead.md", SECTION), ("AGENTS/implementer.md", "do not build the visible part, tell the lead"),
            ("AGENTS/ux-reviewer.md", "A visible change with no agreed design is a finding"), ("AGENTS/combined-reviewer.md", "names an agreed design"),
            ("ROUTES/NEW_SOFT.md", SECTION), ("ROUTES/EXISTING_SOFT.md", SECTION), ("START_HERE.md", SECTION)):
            with self.subTest(rel):
                self.assertIn(words, text(rel))

    def test_the_agent_looks_for_an_existing_design_and_asks_before_making_one(self):
        page = (PLAYBOOK / "MASTER_PLAYBOOK.md").read_text(encoding="utf-8")
        section = " ".join(page[page.index("### Design before code"):page.index("### Reviews that find the gaps")].split())
        for words in ("looks for a design that already exists or is being made", "in this product, and in the business's other products, teams and design systems",
                      "asks the owner, in one line, whether there is one", "uses or extends that one and makes no second design", "The task card names where it looked"):
            self.assertIn(words, section)
        card = text("FORMS/TASK_CARD.md")
        self.assertIn("where you looked for an existing or ongoing design", card)
        self.assertIn("what the owner answered", card)

    def test_an_open_design_is_written_down_as_not_agreed(self):
        self.assertIn("NOT AGREED: only mock-ups to choose from, the visible part is not built", text("FORMS/TASK_CARD.md"))
        self.assertIn("NOT AGREED: the visible part is not built", text("FORMS/FEATURE_SPEC.md"))

    def test_no_route_leaves_the_look_of_the_product_to_the_agent(self):
        for page in PLAYBOOK.rglob("*.md"):
            if page.name != "CHANGELOG.md":
                self.assertNotRegex(" ".join(page.read_text(encoding="utf-8").split()), r"(?i)ordinary design decisions", page.name)

    def test_in_both_routes_the_design_comes_before_the_building_step(self):
        for rel, build in (("ROUTES/NEW_SOFT.md", "Implement a demonstrably usable"), ("ROUTES/EXISTING_SOFT.md", "Implement the smallest fix")):
            page = text(rel)
            self.assertLess(page.index("Design before code"), page.index(build), rel)
            head = (PLAYBOOK / rel).read_text(encoding="utf-8").split("\n## ")[2 if "EXIST" in rel else 2]
            numbers = [int(n) for n in re.findall(r"(?m)^(\d+)\. ", head)]
            self.assertEqual(numbers, list(range(1, len(numbers) + 1)), rel)


if __name__ == "__main__":
    unittest.main()
