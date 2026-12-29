"""The council-session recipe has two uses, one honest label for its roster, asks about data before it sends and keeps every dissent. Each rule is taken from a copy, and its own test must fail.

Run: python3 -I -B -m unittest discover -s tests -p test_council_two_uses.py
"""
import os
import re
import shutil
import subprocess
import sys
import tempfile
import unittest
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
from caught import not_proved  # noqa: E402

FOLDER = Path(__file__).resolve().parent.parent / "recipes" / "council-session"


def read(rel):
    return (Path(os.environ.get("COUNCIL_COPY", FOLDER)) / rel).read_text(encoding="utf-8")


def steps(use):
    part = read("RECIPE.md").split(f"### {use}\n", 1)[1]
    return re.findall(r"(?m)^\d+\. (.*)$", re.split(r"(?m)^##", part)[0])


def labels():
    part = read("RECIPE.md").split("## The label\n", 1)[1].split("\n## ")[0]
    return {m[0]: (m[1], m[2]) for m in re.findall(r"(?m)^\| (Different vendors|Different models|Same model) \| (.*?) \| (.*?) \|$", part)}


class Uses(unittest.TestCase):
    def test_two_uses_each_with_its_own_steps(self):
        self.assertIn("| ADVISE | Several views before a decision |", read("RECIPE.md"))
        self.assertIn("| CHECK | Several readers look for faults in a finished document |", read("RECIPE.md"))
        self.assertEqual(len(steps("ADVISE")), 12)
        self.assertEqual(len(steps("CHECK")), 5)


class Label(unittest.TestCase):
    def test_three_labels_each_with_what_it_is_worth(self):
        self.assertEqual(sorted(labels()), ["Different models", "Different vendors", "Same model"])
        for holds, worth in labels().values():
            self.assertTrue(holds and worth)
        self.assertIn("Every result carries exactly one of these labels.", read("RECIPE.md"))

    def test_independent_is_said_only_of_different_vendors(self):
        self.assertIn("Independent is said only of different vendors.", read("RECIPE.md"))
        self.assertIn("Not called independent", labels()["Different models"][1])
        self.assertIn("Never called independent", labels()["Same model"][1])

    def test_the_record_and_the_scorer_carry_the_label(self):
        self.assertIn("- Label: different vendors, different models or same model: [ ]", read("templates/SESSION_RECORD.md"))
        self.assertIn("only different vendors is called independent", read("templates/SCORING_CHECKLIST.md"))


class Safeguards(unittest.TestCase):
    def test_data_is_checked_before_anything_is_sent(self):
        check = steps("CHECK")
        asked = [i for i, s in enumerate(check) if "Apply [Data handling](#data-handling) before anything is sent." in s]
        self.assertEqual(asked, [1])
        self.assertIn("Send each reader", check[2])
        data = read("RECIPE.md").split("## Data handling\n", 1)[1].split("\n## ")[0]
        self.assertIn("Before anything is sent, check for each member what the data class allows it to see.", data)
        self.assertIn("blueprint-contract/building-blocks/DATA_CLASSES.md", data)

    def test_dissent_is_always_shown(self):
        self.assertIn("**Preserve dissent.** The record lists every dissenting position and every open objection", read("RECIPE.md"))
        self.assertIn("stays in the list with the dispute. No vote removes it.", steps("CHECK")[3])


ROWS = (  # (what is taken out, file, text, what stands there instead, the test that must fail)
    ("the second use", "RECIPE.md", "### CHECK\n", "### CHECK\n\n## Other\n", "Uses.test_two_uses_each_with_its_own_steps"),
    ("a label", "RECIPE.md", "| Same model | At least", "| Alike | At least", "Label.test_three_labels_each_with_what_it_is_worth"),
    ("what a label is worth", "RECIPE.md", "Not called independent |", "|", "Label.test_independent_is_said_only_of_different_vendors"),
    ("same model is never independent", "RECIPE.md", "Never called independent", "Called independent", "Label.test_independent_is_said_only_of_different_vendors"),
    ("the label in the record", "templates/SESSION_RECORD.md", "- Label:", "- Note:", "Label.test_the_record_and_the_scorer_carry_the_label"),
    ("data before sending, CHECK", "RECIPE.md", " Apply [Data handling](#data-handling) before anything is sent.", "", "Safeguards.test_data_is_checked_before_anything_is_sent"),
    ("data before sending, both", "RECIPE.md", "Before anything is sent, check for each member", "Check for each member", "Safeguards.test_data_is_checked_before_anything_is_sent"),
    ("dissent, ADVISE", "RECIPE.md", "lists every dissenting position", "lists the main dissenting position", "Safeguards.test_dissent_is_always_shown"),
    ("dissent, CHECK", "RECIPE.md", "No vote removes it.", "A majority may remove it.", "Safeguards.test_dissent_is_always_shown"),
)


class Removed(unittest.TestCase):
    def test_each_rule_taken_out_fails_by_its_own_assertion(self):
        for name, rel, old, new, test in ROWS:
            with self.subTest(name), tempfile.TemporaryDirectory() as folder:
                copy = Path(folder) / "council-session"
                shutil.copytree(FOLDER, copy)
                text = (copy / rel).read_text(encoding="utf-8")
                self.assertEqual(text.count(old), 1)
                (copy / rel).write_text(text.replace(old, new), encoding="utf-8")
                run = subprocess.run([sys.executable, "-I", "-B", __file__, test], capture_output=True, text=True, env=dict(os.environ, COUNCIL_COPY=str(copy)), timeout=120)
                self.assertEqual(not_proved(run.returncode, run.stdout + run.stderr), "", run.stdout + run.stderr)


if __name__ == "__main__":
    unittest.main()
