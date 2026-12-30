"""Every playbook's first page states the four principles, word for word, because a playbook can be installed on its own."""
import unittest
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
# Add "gtm" here when its first page carries the section.
PLAYBOOKS = ("coding", "finance", "it-cybersecurity", "quality-management", "legal-compliance", "operations",
             "customer-experience", "people-culture", "project-management", "executive-management",
             "code-health", "product-management")
LINES = (
    "## How we work",
    "These four principles apply to all work under this playbook. They never override a safety rule or an approval.",
    "- 🐸 **Boiling Frog Protocol: stay focused.** Compare the work with the last plan the owner approved, not with last week. Report slow drift before it becomes a crisis.",
    "- ✂️ **Ruthless Simplicity Protocol: keep it simple.** Delete or simplify before you add. Never remove a safeguard to make something simpler.",
    "- 🏀 **Ball Non-Dropping Protocol: never drop a ball.** Give every commitment an owner and a date. Say at once when it is late or blocked.",
    "- **Kitchen Council: decide better together.** For a decision that is hard or costly to reverse, ask for independent views before anyone sees the others, and keep the disagreements. The owner decides, not the council.",
)


def problems(text):
    """Return what is wrong with the section in one first page; an empty list means it is complete."""
    if text.count(LINES[0] + "\n") != 1:
        return ["the section must appear exactly once"]
    start = text.index(LINES[0])
    end = text.find("\n## ", start + 1)
    found = [line for line in text[start:end if end != -1 else None].splitlines() if line]
    bad = [f"missing or changed: {line}" for line in LINES if line not in found]
    bad += [f"not part of the section: {line}" for line in found if line not in LINES]
    if not bad and found != list(LINES):
        bad.append("the lines are in another order")
    if "## Reading order" in text and start > text.index("## Reading order"):
        bad.append("the section must come before the reading order")
    return bad


class FourPrinciples(unittest.TestCase):
    def test_every_first_page_has_the_section(self):
        for name in PLAYBOOKS:
            with self.subTest(playbook=name):
                page = ROOT / "playbooks" / name / "START_HERE.md"
                self.assertEqual(problems(page.read_text(encoding="utf-8")), [])

    def test_a_missing_or_changed_line_is_found(self):
        page = "# Title\n\n" + "\n\n".join(LINES) + "\n\n## Reading order\n"
        self.assertEqual(problems(page), [])
        for line in LINES:
            with self.subTest(line=line[:40]):
                self.assertNotEqual(problems(page.replace(line + "\n", "", 1)), [])
                self.assertNotEqual(problems(page.replace(line, line[:-1], 1)), [])


if __name__ == "__main__":
    unittest.main()
