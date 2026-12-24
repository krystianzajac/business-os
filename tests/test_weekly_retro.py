"""The weekly-retro recipe and its check, offline, on invented retros. Each rule of the check has a test that
rejects a retro, and a test that the same retro passes when that rule is removed from the list, so no test
passes while the rule is missing. This proves the form is checked, not that a cause or a sign is good.

Run: python3 -I -B -m unittest discover -s tests -p test_weekly_retro.py
"""
import importlib.util
import re
import subprocess
import sys
import tempfile
import unittest
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
FOLDER = ROOT / "recipes" / "weekly-retro"
spec = importlib.util.spec_from_file_location("check_retro_under_test", FOLDER / "scripts" / "check_retro.py")
C = importlib.util.module_from_spec(spec)
spec.loader.exec_module(C)

HEAD = "| What happened | Cause | Change to the way of working | Owner | By | Sign it worked |\n|---|---|---|---|---|---|\n"
CLOSE = "## Last week's changes\n\n| Change | Result | Evidence |\n|---|---|---|\n"
CHANGE = "Every quote gets a second read before it is sent"


def retro(week, closing="", findings=None, quiet=False):
    text = f"# Weekly retro, week of {week}\n\n"
    text += (C.QUIET + "\n\n") if quiet else ""
    text += CLOSE + closing + "\n## Findings\n\n" + HEAD + (findings or "")
    return text


ROW = f"| A quote went out with the wrong total | The total was typed by hand | {CHANGE} | Office owner | 2026-12-04 | No quote corrected after sending in two weeks |\n"
PREV = retro("2026-11-30", findings=ROW)
GOOD = retro("2026-12-07", closing=f"| {CHANGE} | HELD | No corrected quotes this week |\n", quiet=True)
CASES = {  # rule, a retro that breaks only that rule, the previous retro it is checked against
    "rule_week": (GOOD.replace("week of 2026-12-07", "last week"), PREV),
    "rule_quiet_or_findings": (retro("2026-12-07", closing=f"| {CHANGE} | HELD | fine |\n"), PREV),
    "rule_finding_complete": (retro("2026-12-07", closing=f"| {CHANGE} | HELD | fine |\n", findings=ROW.replace("Office owner", "")), PREV),
    "rule_last_week_closed": (GOOD.replace("| HELD |", "|  |"), PREV),
}


class Check(unittest.TestCase):
    def test_a_quiet_week_that_closes_last_week_passes(self):
        self.assertEqual(C.check(GOOD, PREV), [])

    def test_a_week_with_a_finding_passes(self):
        self.assertEqual(C.check(retro("2026-12-07", closing=f"| {CHANGE} | NOT DONE | Not started; raised again |\n", findings=ROW.replace("2026-12-04", "2026-12-14")), PREV), [])

    def test_every_rule_has_a_case(self):
        self.assertEqual({r.__name__ for r in C.RULES}, set(CASES))

    def test_each_rule_rejects_and_the_test_depends_on_it(self):
        for name, (bad, prev) in CASES.items():
            with self.subTest(rule=name):
                self.assertTrue(C.check(bad, prev), "the broken retro was accepted")
                rest = tuple(r for r in C.RULES if r.__name__ != name)
                self.assertEqual(C.check(bad, prev, rest), [], "another rule also rejects it, so this test does not show the rule")

    def test_a_date_before_the_week_and_a_notional_date_fail(self):
        for bad in ("2026-12-01", "2026-02-30", "soon"):
            with self.subTest(date=bad):
                self.assertTrue(C.check(retro("2026-12-07", findings=ROW.replace("2026-12-04", bad))))

    def test_a_result_that_is_not_one_of_the_three_fails(self):
        self.assertTrue(C.check(GOOD.replace("| HELD |", "| Probably |"), PREV))

    def test_a_previous_retro_from_a_later_week_fails(self):
        self.assertTrue(C.check(GOOD, retro("2026-12-14", findings=ROW)))

    def test_command_line_exit_codes(self):
        with tempfile.TemporaryDirectory() as d:
            files = {}
            for name, text in (("good", GOOD), ("bad", CASES["rule_last_week_closed"][0]), ("prev", PREV)):
                files[name] = Path(d) / f"{name}.md"
                files[name].write_text(text, encoding="utf-8")
            run = lambda *a: subprocess.run([sys.executable, "-I", "-B", str(FOLDER / "scripts" / "check_retro.py"), *map(str, a)], capture_output=True, text=True)
            self.assertEqual(run(files["good"], files["prev"]).returncode, 0)
            self.assertEqual(run(files["bad"], files["prev"]).returncode, 1)
            self.assertEqual(run().returncode, 2)


class Recipe(unittest.TestCase):
    TEXT = (FOLDER / "RECIPE.md").read_text(encoding="utf-8")
    RULES = (
        ("| Status | draft-only |", "not draft-only"),
        ("never for a matter about somebody's conduct: that goes to the independent person", "conduct is not sent to the independent person"),
        ("The retro holds no scores or rankings of people.", "scores of people are allowed"),
        ("Leave out every name of a person", "names of people are allowed"),
        ("\"Be more careful\" and \"remind people\" are not changes.", "a vague change is allowed"),
        ("an owner, a date, and a sign", "a change needs no owner, date or sign"),
        ("The person decides each change", "an agent decides a change"),
        ("The agent never edits a playbook, a control or an instruction file itself.", "an agent may edit a playbook"),
        ("`Nothing to report this week.` and still close last week's changes", "a quiet week skips last week's changes"),
        ("A point that comes back in three retros becomes a written proposal", "a repeated point stays in the retro"),
        ("This recipe grants no authority.", "the recipe grants authority"),
        ("Nothing is sent to anyone outside the business", "the recipe may send"),
    )

    def test_it_states_each_rule(self):
        for text, why in self.RULES:
            with self.subTest(why=why):
                self.assertIn(text, self.TEXT)
                self.assertNotIn(text, self.TEXT.replace(text, ""))

    def test_it_is_at_most_two_pages(self):
        self.assertLess(len(self.TEXT.split()), 1100)

    def test_the_template_names_the_columns_the_check_reads(self):
        t = (FOLDER / "templates" / "RETRO.md").read_text(encoding="utf-8")
        self.assertIn("| What happened | Cause | Change to the way of working | Owner | By | Sign it worked |", t)
        self.assertIn("## Last week's changes", t)
        self.assertIn(C.QUIET, t)

    def test_the_recipe_is_registered_once_and_listed(self):
        import json
        pk = [p for p in json.loads((ROOT / "packages.json").read_text())["packages"] if p["id"] == "weekly-retro"]
        self.assertEqual(len(pk), 1)
        self.assertIn("(weekly-retro/RECIPE.md)", (ROOT / "recipes" / "README.md").read_text())
        self.assertNotIn("WEEKLY_RETRO", self.TEXT)


class Playbooks(unittest.TestCase):
    WITH = ("coding", "gtm", "customer-experience", "executive-management", "finance", "it-cybersecurity", "legal-compliance",
            "operations", "people-culture", "project-management", "quality-management", "product-management")

    def test_each_playbook_points_to_the_recipe_and_to_no_core_rule(self):
        import json
        registered = {p["id"]: p for p in json.loads((ROOT / "packages.json").read_text())["packages"]}
        for pid in self.WITH:
            with self.subTest(playbook=pid):
                base = ROOT / ("candidates" if pid == "product-management" else "playbooks") / pid
                self.assertIn("weekly-retro", registered[pid]["recipes"])
                if pid != "product-management":  # its first page has no recipe table; the cookbook says which route uses which
                    self.assertIn("recipes/weekly-retro/RECIPE.md", (base / "START_HERE.md").read_text())
                self.assertIn("recipes/weekly-retro/RECIPE.md", (base / "COOKBOOK.md").read_text())
                text = "\n".join(f.read_text() for f in sorted(base.rglob("*.md")) if f.name != "CHANGELOG.md")
                self.assertIn("Hold one every week with the recipe", text)
                self.assertIn("which has its own check", text)
                self.assertNotIn("WEEKLY_RETRO", text)
                self.assertNotIn("proposed separately", text)


if __name__ == "__main__":
    unittest.main()
