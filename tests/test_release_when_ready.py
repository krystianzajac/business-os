"""A change is released as fast as possible, in production at a pre-agreed time: the rule stays in each of its places."""
import unittest
from pathlib import Path

CODING = Path(__file__).resolve().parents[1] / "playbooks" / "coding"
# each place holds both cases: not in production (on green checks) and in production (a pre-agreed time)
PLACES = {
    "CORE_RULES.md": ("as soon as checks are green; in production, at a pre-agreed time", "keep other ready work moving",),
    "MASTER_PLAYBOOK.md": ("Not in production yet: a change goes live the moment its own required checks are green", "In production: also as fast as possible, at a time agreed beforehand with the product's owner",
                           "people use the product for their work", "as soon as the release is in sight", "a standing agreement", "with a way back", "not saved or sent",
                           "no collecting of changes", "later than the next day names the thing it waits for",
                           "in production at the next agreed time, or earlier if the owner agrees", "estimates in hours", "once for the same commit",
                           "A second model family for T1 and every release"),
    "AGENTS/lead.md": ("Ready work that is not live has a named thing it waits for; otherwise release it now", "Not in production: the moment its required checks are green",
                       "In production (people use it for their work): at a time agreed beforehand with the product's owner", "time from ready to live"),
    "START_HERE.md": ("Is it in production, and if so, which times suit for releases?", "not in production: release as fast as possible, the moment the required checks are green",
                      "in production: as fast as possible, at that pre-agreed time"),
    "BOOTSTRAP/QUALITY_BASELINE.md": ("Before a release that joins several components or batches, play one ordinary day",),
}


class ReleaseWhenReady(unittest.TestCase):
    def test_the_rule_is_in_each_place(self):
        for page, sentences in PLACES.items():
            text = " ".join((CODING / page).read_text(encoding="utf-8").split())
            for sentence in sentences:
                with self.subTest(page=page, sentence=sentence):
                    self.assertIn(sentence, text)


if __name__ == "__main__":
    unittest.main()
