"""Four recipes with a shared file or record: it is written only if it is unchanged since it was read, otherwise read again, merged, and said so.
Each check reads the real recipe and fails on a copy with the sentence taken out.

Run: python3 -I -m unittest discover -s tests -p test_lost_updates.py
"""
import re
import unittest
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
RULE = "only if it is unchanged since you read it; otherwise read it again, merge, and say so."
# recipe, the step that writes (a number), what the step must name
PLACES = (("cold-email-send-watch-and-resume", 17, "shared campaign or record"),
          ("durable-memory-and-resume", 2, "several writers"),
          ("durable-memory-and-resume", 4, "resume point"),
          ("register-recurring-responsibility", 3, "shared register"),
          ("trade-secret-capture", 2, "Write the register"))


def step(text, number):
    return re.search(r"^%d\. (.*)$" % number, text, re.M).group(1)


def problems(name, number, what, text):
    s = step(text, number)
    return [] if what in s and RULE in s else [f"{name} step {number} does not say it"]


class LostUpdates(unittest.TestCase):
    def text(self, name):
        return (ROOT / "recipes" / name / "RECIPE.md").read_text(encoding="utf-8")

    def test_the_real_recipes_say_it_at_the_step_that_writes(self):
        for name, number, what in PLACES:
            with self.subTest(name=name, step=number):
                self.assertEqual(problems(name, number, what, self.text(name)), [])

    def test_a_recipe_without_the_sentence_fails(self):
        for name, number, what in PLACES:
            with self.subTest(name=name, step=number):
                old = self.text(name)
                new = old.replace(RULE, "")
                self.assertNotEqual(old, new)
                self.assertTrue(problems(name, number, what, new))
                # one step only: the same sentence elsewhere does not stand in for it
                lines = [l for l in old.splitlines() if not l.startswith(f"{number}. ")]
                self.assertTrue(problems(name, number, what, "\n".join(lines) + f"\n{number}. x"))


if __name__ == "__main__":
    unittest.main()
