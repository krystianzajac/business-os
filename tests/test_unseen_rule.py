"""The shared agent rule for unseen answers (RM-MC-012) stays in the agent-teams recipe, which coding and GTM leads both use.

Run: python3 -I -m unittest discover -s tests -v   (from the repository root)
"""
from __future__ import annotations

import re
import unittest
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
RECIPE = ROOT / "recipes" / "agent-teams" / "RECIPE.md"


class UnseenAnswerRule(unittest.TestCase):
    def setUp(self) -> None:
        self.text = RECIPE.read_text(encoding="utf-8")
        m = re.search(r"^6a\. \*\*Answers that may not have landed:\*\* (.+)$", self.text, re.M)
        self.assertIsNotNone(m, "rule 6a is missing from the agent-teams recipe")
        self.rule = m.group(1)

    def test_logs_only_what_may_not_have_landed(self) -> None:
        for words in ("non-trivial question", "may not have reached them", "person's own words", "unseen-answer.schema.json"):
            self.assertIn(words, self.rule)

    def test_never_logs_trivial_or_acknowledged(self) -> None:
        self.assertIn("Never log a trivial answer or one the person clearly acknowledged.", self.rule)

    def test_checklist_scores_it(self) -> None:
        self.assertIn("- [ ] Only non-trivial answers that may not have landed were logged as unseen answers", self.text)


if __name__ == "__main__":
    unittest.main()
