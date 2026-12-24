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

NEW = "## New findings\n\n| ID | What happened | Cause | Change | Owner | By | Sign |\n|---|---|---|---|---|---|---|\n"
OPEN = "## Open changes\n\n| ID | Change | Result | Evidence |\n|---|---|---|---|\n"
CHANGE = "Every quote gets a second read before it is sent"
OTHER = "Every invoice is matched to its order before it is sent"


def finding(week, n, change=CHANGE, owner="Office owner", by=None):
    return f"| {week}-{n} | A quote went out with the wrong total | The total was typed by hand | {change} | {owner} | {by or week} | No quote corrected after sending |\n"


def listed(cid, change=CHANGE, result="HELD", evidence="No corrected quotes this week"):
    return f"| {cid} | {change} | {result} | {evidence} |\n"


def retro(week, new="", open_="", quiet=False):
    return f"# Weekly retro, week of {week}\n\n" + ((C.QUIET + "\n\n") if quiet else "") + NEW + new + "\n" + OPEN + open_


W1 = retro("2026-11-30", new=finding("2026-11-30", 1))
W2 = retro("2026-12-07", open_=listed("2026-11-30-1", result="NOT DONE", evidence="Not started; raised again"), quiet=True)
W3 = retro("2026-12-14", open_=listed("2026-11-30-1"), quiet=True)
TWO = retro("2026-11-30", new=finding("2026-11-30", 1) + finding("2026-11-30", 2, owner="Sales owner"))
CASES = {  # rule: a retro that breaks only that rule, its previous retro (or None), and whether --first is given
    "rule_week": (W2.replace("week of 2026-12-07", "last week"), W1, False),
    "rule_quiet_or_findings": (retro("2026-12-07", open_=listed("2026-11-30-1")), W1, False),
    "rule_finding_complete": (retro("2026-12-07", new=finding("2026-12-07", 1, owner=""), open_=listed("2026-11-30-1")), W1, False),
    "rule_predecessor": (W1, None, False),
    "rule_open_changes_listed": (retro("2026-12-07", quiet=True), W1, False),
}


class Check(unittest.TestCase):
    def check(self, this, prev=None, first=False):
        return C.check(this, prev, first)

    def test_a_first_week_with_a_finding_passes_with_first(self):
        self.assertEqual(self.check(W1, first=True), [])

    def test_three_weeks_with_a_quiet_one_in_the_middle(self):
        self.assertEqual(self.check(W2, W1), [])
        self.assertEqual(self.check(W3, W2), [])  # the quiet week carried the open change on, and it is now held
        self.assertEqual(self.check(retro("2026-12-21", quiet=True), W3), [])  # nothing is open after HELD

    def test_an_open_change_cannot_disappear_in_a_quiet_week(self):
        self.assertTrue(self.check(retro("2026-12-14", quiet=True), W2))

    def test_two_changes_with_the_same_text_and_different_owners_need_two_rows(self):
        both = listed("2026-11-30-1") + listed("2026-11-30-2")
        self.assertEqual(self.check(retro("2026-12-07", open_=both, quiet=True), TWO), [])
        self.assertTrue(self.check(retro("2026-12-07", open_=listed("2026-11-30-1"), quiet=True), TWO), "one row settled both")
        self.assertTrue(self.check(retro("2026-12-07", open_=listed("2026-11-30-1") * 2, quiet=True), TWO), "one ID twice")

    def test_a_dropped_change_needs_a_role_and_a_reason(self):
        for evidence, ok in (("Office owner: the supplier stopped sending quotes", True), ("dropped", False), ("Office owner:", False), ("", False)):
            with self.subTest(evidence=evidence):
                this = retro("2026-12-07", open_=listed("2026-11-30-1", result="DROPPED", evidence=evidence), quiet=True)
                self.assertEqual(not self.check(this, W1), ok)

    def test_a_dropped_change_is_closed(self):
        dropped = retro("2026-12-07", open_=listed("2026-11-30-1", result="DROPPED", evidence="Office owner: no longer needed"), quiet=True)
        self.assertEqual(self.check(retro("2026-12-14", quiet=True), dropped), [])

    def test_a_new_finding_and_a_still_open_change_are_both_carried_to_the_next_week(self):
        w2 = retro("2026-12-07", new=finding("2026-12-07", 1, change=OTHER), open_=listed("2026-11-30-1", result="NOT HELD", evidence="Two quotes still corrected"))
        self.assertEqual(self.check(w2, W1), [])
        self.assertEqual(self.check(retro("2026-12-14", open_=listed("2026-11-30-1") + listed("2026-12-07-1", OTHER), quiet=True), w2), [])
        self.assertTrue(self.check(retro("2026-12-14", open_=listed("2026-11-30-1"), quiet=True), w2), "the new change of week two was left out")

    def test_missing_doubled_unknown_and_renamed_ids_and_a_changed_text_fail(self):
        for name, this in (("unknown", listed("2026-11-30-1") + listed("2026-11-30-9")), ("renamed", listed("2026-11-30-2")),
                           ("other text", listed("2026-11-30-1", change=OTHER)), ("bad result", listed("2026-11-30-1", result="Probably"))):
            with self.subTest(case=name):
                self.assertTrue(self.check(retro("2026-12-07", open_=this, quiet=True), W1))

    def test_a_finding_needs_an_id_of_its_own_week_and_no_twin(self):
        for bad in (finding("2026-11-30", 1), finding("2026-12-07", 0), finding("2026-12-07", 1) * 2):
            with self.subTest(row=bad[:14]):
                self.assertTrue(self.check(retro("2026-12-07", new=bad, open_=listed("2026-11-30-1")), W1))

    def test_every_rule_has_a_case(self):
        self.assertEqual({r.__name__ for r in C.RULES}, set(CASES))

    def test_each_rule_rejects_and_the_test_depends_on_it(self):
        for name, (bad, prev, first) in CASES.items():
            with self.subTest(rule=name):
                self.assertTrue(C.check(bad, prev, first), "the broken retro was accepted")
                rest = tuple(r for r in C.RULES if r.__name__ != name)
                self.assertEqual(C.check(bad, prev, first, rest), [], "another rule also rejects it, so this test does not show the rule")

    def test_without_first_a_missing_or_empty_previous_file_is_an_error(self):
        self.assertTrue(self.check(W1))
        self.assertTrue(self.check(W1, ""))
        self.assertTrue(self.check(W1, "  \n"))
        self.assertTrue(self.check(W2, W1, first=True), "--first with a previous retro")

    def test_command_line_exit_codes(self):
        with tempfile.TemporaryDirectory() as d:
            files = {}
            for name, text in (("w1", W1), ("w2", W2), ("bad", CASES["rule_open_changes_listed"][0]), ("empty", "")):
                files[name] = Path(d) / f"{name}.md"
                files[name].write_text(text, encoding="utf-8")
            run = lambda *a: subprocess.run([sys.executable, "-I", "-B", str(FOLDER / "scripts" / "check_retro.py"), *map(str, a)], capture_output=True, text=True)
            self.assertEqual(run(files["w2"], files["w1"]).returncode, 0)
            self.assertEqual(run(files["bad"], files["w1"]).returncode, 1)
            self.assertEqual(run("--first", files["w1"]).returncode, 0)
            self.assertEqual(run(files["w1"], files["empty"]).returncode, 1)
            self.assertEqual(run(files["w1"], Path(d) / "missing.md").returncode, 1)
            self.assertEqual(run(files["w1"]).returncode, 2)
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
        ("Only a person may write DROPPED", "an agent may drop a change"),
        ("`2027-01-08-1`", "a change has no ID"),
        ("later weeks without a previous file are an error", "a later week may skip the previous file"),
        ("a person checks that each cause is right and each piece of evidence is true", "the check is taken for proof"),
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
        self.assertIn("| ID | What happened | Cause | Change to the way of working | Owner | By | Sign it worked |", t)
        self.assertIn("## New findings", t)
        self.assertIn("## Open changes", t)
        self.assertIn("| ID | Change | Result | Evidence |", t)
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
