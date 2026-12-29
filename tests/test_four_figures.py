"""Four figures for each workflow: the rules are stated once, and the invented example adds up. Each rule is taken from a copy, and its own test must fail.

Run: python3 -I -B -m unittest discover -s tests -p test_four_figures.py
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

RECIPES = Path(__file__).resolve().parent.parent / "recipes"
NAMES = ["Finished correctly", "Human effort", "Errors found later", "Cost"]
HOUR = 30  # GBP, as the example says


def read(rel):
    return (Path(os.environ.get("FIGURES_COPY", RECIPES)) / rel).read_text(encoding="utf-8")


def section():
    return read("kpi-dashboard-and-review/RECIPE.md").split("## Four figures for each workflow\n", 1)[1].split("\n## ")[0]


def columns():
    """The example table, one dictionary for each column: before AI, with AI, counted again."""
    rows = [[c.strip() for c in l.strip("|").split("|")] for l in section().split("**Example, invented.**")[1].splitlines() if l.startswith("|")]
    return [{r[0]: r[i] for r in rows[2:]} for i in (1, 2, 3)]


class Rules(unittest.TestCase):
    def test_four_figures_together_and_never_without_their_cases(self):
        self.assertEqual(re.findall(r"(?m)^\| ([A-Z][a-z ]+) \|", section().split("**Compared")[0])[1:], NAMES)
        self.assertIn("always together, each with its number of cases. A figure without its number of cases is not shown.", section())

    def test_finished_correctly_is_of_all_started(self):
        self.assertIn("of all cases started, with both numbers. Failed and unfinished cases stay in the count", section())

    def test_a_later_error_corrects_the_earlier_figure(self):
        self.assertIn("each with the date it was found. A later error corrects the earlier figure", section())

    def test_a_cost_without_a_source_is_not_known(self):
        self.assertIn('If any part has no source, the cost is "not known", never 0', section())

    def test_the_comparison_with_before_counts_the_same_way(self):
        self.assertIn("count the same four in the same way, on the same kind of cases, over a stated period before the agent started", section())

    def test_the_first_workflow_counts_them_before_and_after(self):
        text = read("choose-and-prove-first-workflow/RECIPE.md")
        self.assertIn("also count the [four figures](../kpi-dashboard-and-review/RECIPE.md#four-figures-for-each-workflow) for the work as it is done now.", text)
        self.assertIn("Count the starting number and the four figures again, in the same way.", text)


class Example(unittest.TestCase):
    def test_every_column_has_the_four_figures_each_with_its_cases(self):
        self.assertIn("**Example, invented.**", section())
        self.assertIn(f"A person's hour costs GBP {HOUR}", section())
        for column in columns():
            self.assertEqual(list(column), NAMES)
            self.assertRegex(column["Finished correctly"], r"^\d+ of 20 started$")
            for name in NAMES[1:]:
                self.assertTrue(column[name].endswith(", 20 cases"), column[name])

    def test_the_later_error_and_its_fix_are_counted(self):
        _, first, again = columns()
        number = lambda column, name: int(re.match(r"\d+", column[name])[0])
        self.assertTrue(first["Errors found later"].startswith("none found yet"))
        self.assertRegex(again["Errors found later"], r"^1, found 24 March")
        self.assertEqual(number(again, "Finished correctly"), number(first, "Finished correctly") - number(again, "Errors found later"))
        self.assertEqual(number(again, "Human effort"), number(first, "Human effort") + 15)

    def test_the_costs_add_up_and_an_unknown_cost_is_not_zero(self):
        before, *with_ai = columns()
        self.assertTrue(before["Cost"].startswith("not known ("), before["Cost"])
        for column in with_ai:
            total, ai, tools, people = map(float, re.match(r"GBP ([\d.]+) \(AI ([\d.]+), tools ([\d.]+), people ([\d.]+)\)", column["Cost"]).groups())
            self.assertEqual(people, int(column["Human effort"].split()[0]) * HOUR / 60)
            self.assertEqual(total, ai + tools + people)


ROWS = (  # (what is taken out or broken, recipe, text, what stands there instead, the test that must fail)
    ("cases with each figure", "kpi-dashboard-and-review", " A figure without its number of cases is not shown.", "", "Rules.test_four_figures_together_and_never_without_their_cases"),
    ("of all started", "kpi-dashboard-and-review", "of all cases started", "of the cases finished", "Rules.test_finished_correctly_is_of_all_started"),
    ("the later correction", "kpi-dashboard-and-review", "A later error corrects the earlier figure", "A later error is noted", "Rules.test_a_later_error_corrects_the_earlier_figure"),
    ("not known", "kpi-dashboard-and-review", 'is "not known", never 0', "is 0", "Rules.test_a_cost_without_a_source_is_not_known"),
    ("the same way before", "kpi-dashboard-and-review", "in the same way, on the same kind of cases", "as well as can be", "Rules.test_the_comparison_with_before_counts_the_same_way"),
    ("before the agent starts", "choose-and-prove-first-workflow", "for the work as it is done now.", "later.", "Rules.test_the_first_workflow_counts_them_before_and_after"),
    ("an earlier figure left uncorrected", "kpi-dashboard-and-review", "| 18 of 20 started |", "| 19 of 20 started |", "Example.test_the_later_error_and_its_fix_are_counted"),
    ("a wrong sum", "kpi-dashboard-and-review", "GBP 79.50", "GBP 72.00", "Example.test_the_costs_add_up_and_an_unknown_cost_is_not_zero"),
    ("zero for unknown", "kpi-dashboard-and-review", "| not known (no source for tools), 20 cases |", "| GBP 0.00, 20 cases |", "Example.test_the_costs_add_up_and_an_unknown_cost_is_not_zero"),
    ("a figure without cases", "kpi-dashboard-and-review", "| 300 minutes, 20 cases |", "| 300 minutes |", "Example.test_every_column_has_the_four_figures_each_with_its_cases"),
)


class Removed(unittest.TestCase):
    def test_each_rule_taken_out_fails_by_its_own_assertion(self):
        for name, recipe, old, new, test in ROWS:
            with self.subTest(name), tempfile.TemporaryDirectory() as folder:
                for part in ("kpi-dashboard-and-review", "choose-and-prove-first-workflow"):
                    shutil.copytree(RECIPES / part, Path(folder) / part)
                path = Path(folder) / recipe / "RECIPE.md"
                text = path.read_text(encoding="utf-8")
                self.assertEqual(text.count(old), 1)
                path.write_text(text.replace(old, new), encoding="utf-8")
                run = subprocess.run([sys.executable, "-I", "-B", __file__, test], capture_output=True, text=True, env=dict(os.environ, FIGURES_COPY=folder), timeout=120)
                self.assertEqual(not_proved(run.returncode, run.stdout + run.stderr), "", run.stdout + run.stderr)


if __name__ == "__main__":
    unittest.main()
