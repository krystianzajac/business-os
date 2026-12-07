"""AGENTS.md keeps the rules for agents other than Claude Code (standard library only)."""
import unittest
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent


class OtherAgents(unittest.TestCase):
    def setUp(self):
        self.text = " ".join((ROOT / "AGENTS.md").read_text(encoding="utf-8").split())

    def test_direct_instruction_is_word_for_word(self):
        self.assertIn(
            "If you are not Claude Code, adapt each step to your own tools, keep every safety rule even when you "
            "must implement it differently, and report any gap you could not bridge through the owner's feedback route.",
            self.text,
        )

    def test_mandatory_controls_keep_timing_and_enforcement(self):
        self.assertIn("A wrapper the agent may skip is not enough for a mandatory control", self.text)
        self.assertIn("If your tool cannot enforce it at the same point, hold the affected action and report the gap.", self.text)

    def test_separate_session_is_not_an_independent_identity(self):
        self.assertIn("Where a role needs an independent identity, a separate session is not enough", self.text)


if __name__ == "__main__":
    unittest.main()
