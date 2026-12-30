"""New evidence opens a decision again on the record. A text check: it proves what the pages say, not that a team does it.

Run: python3 -I -B -m unittest discover -s tests -p test_reopened_decision.py   (from the repository root)
"""
import unittest
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
OLD = "only that person reopens the decision"
NEW = ("From that moment the decision is recorded as open again (awaiting_authority), so it never counts as settled while the question stands. "
       "What to decide stays with that person alone; an agent's own idea or preference is never such a reason (rule {}).")
RULE = {"code-health": 18, "product-management": 18, "hardware-firmware": 20}


def pages():
    return {f.relative_to(ROOT).as_posix(): f.read_text(encoding="utf-8") for f in (ROOT / "playbooks").rglob("*.md")}


def problems(texts):
    out = [f"old sentence: {name}" for name, text in texts.items() if OLD in " ".join(text.split()).lower()]
    for playbook, rule in RULE.items():
        text = texts[f"playbooks/{playbook}/CONTROL_AND_INTERFACES.md"]
        work = [l for l in text.splitlines() if l.startswith("- **Consequential work.**")]
        if len(work) != 1 or NEW.format(rule) not in work[0]:
            out.append(f"new sentence missing: {playbook}")
        if not any(l.startswith("|") and l.rstrip().endswith("| awaiting_authority |") for l in text.splitlines()):
            out.append(f"state not in the table: {playbook}")
        if f"**{rule}.** **A person's decision is final.**" not in texts[f"playbooks/{playbook}/CORE_RULES.md"]:
            out.append(f"wrong rule number: {playbook}")
    return out


class ReopenedDecision(unittest.TestCase):
    def test_the_pages_say_it(self):
        self.assertEqual(problems(pages()), [])

    def test_each_break_is_caught(self):
        for playbook, rule in RULE.items():
            name = f"playbooks/{playbook}/CONTROL_AND_INTERFACES.md"
            good = pages()
            for label, old, new, expected in (
                    ("old sentence back", NEW.format(rule), "Only that person reopens\nthe decision.", f"old sentence: {name}"),
                    ("new sentence gone", NEW.format(rule), "", f"new sentence missing: {playbook}"),
                    ("state gone", "| awaiting_authority |", "| blocked |", f"state not in the table: {playbook}")):
                with self.subTest(playbook=playbook, label=label):
                    self.assertIn(old, good[name])
                    self.assertIn(expected, problems({**good, name: good[name].replace(old, new)}))

    def test_the_old_sentence_is_caught_in_any_other_playbook(self):
        texts = pages()
        name = "playbooks/finance/CONTROL_AND_INTERFACES.md"
        texts[name] += "\nOnly that person reopens the decision.\n"
        self.assertEqual(problems(texts), [f"old sentence: {name}"])


if __name__ == "__main__":
    unittest.main()
