"""The choose-and-prove-first-workflow recipe: its example adds up, and a thin or unsafe start is refused.

Run: python3 -I -m unittest discover -s tests -p 'test_first_workflow_recipe.py'
"""
from __future__ import annotations

import copy
import json
import re
import subprocess
import sys
import tempfile
import unittest
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
FOLDER = ROOT / "recipes" / "choose-and-prove-first-workflow"
RECIPE = (FOLDER / "RECIPE.md").read_text(encoding="utf-8")
EXAMPLE = (FOLDER / "examples" / "PROMISES_LIST.md").read_text(encoding="utf-8")
DATA = json.loads(re.search(r"```json\n(.*?)```", EXAMPLE, re.S)[1])


class Check(unittest.TestCase):
    def run_it(self, check, data):
        with tempfile.TemporaryDirectory() as folder:
            path = Path(folder) / "file.json"
            path.write_text(json.dumps(data), encoding="utf-8")
            r = subprocess.run([sys.executable, "-I", "-B", str(FOLDER / "check_first_workflow.py"), check, str(path)], capture_output=True, text=True)
        return r.returncode, r.stdout + r.stderr

    def changed(self, *changes):
        data = copy.deepcopy(DATA)
        for path, value in changes:
            *parents, last = path
            place = data
            for key in parents:
                place = place[key]
            place[last] = value
        return data

    def refused(self, words, check, *changes):
        code, out = self.run_it(check, self.changed(*changes))
        self.assertEqual(code, 1, out)
        self.assertIn("REFUSED", out)
        self.assertIn(words, out)

    def passes(self, check, *changes):
        code, out = self.run_it(check, self.changed(*changes))
        self.assertEqual(code, 0, out)
        return out

    def test_the_example_passes_and_its_text_matches_its_file(self):
        out = self.passes("self-check")
        self.assertIn("Promises      2 of 8   weakest: start with the Project management playbook", out)
        self.assertIn("Written work  3 of 8   weakest: start with the Quality management playbook", out)
        self.assertEqual(out.count("weakest"), 2)
        self.assertIn("disagree on: 1, 4, 7, 8, 9, 12\n", out)
        self.assertIn("disagreed on questions 1, 4, 7, 8, 9 and 12", EXAMPLE)
        self.passes("plan")
        out = self.passes("raise")
        for i, r in enumerate(DATA["rounds"], 1):
            share = 100 * r["corrected"] // r["checked"]
            self.assertIn("| %d | %d | %d | %d percent |" % (i, r["checked"], r["corrected"], share), EXAMPLE)
            self.assertIn("Round %d: %d of %d corrected, %d.0 percent" % (i, r["corrected"], r["checked"], share), out)
        self.assertEqual(DATA["starting_number"]["count"] * 100 / DATA["starting_number"]["out_of"], 15)

    def test_the_self_check_needs_all_twelve_answers_from_both(self):
        for who in ("owner", "doer"):
            for answers in ([1] * 11, [1] * 11 + [3], [1] * 11 + [True], []):
                self.refused("all twelve questions", "self-check", (("self_check", who), answers))
        out = self.passes("self-check", (("self_check", "owner"), [1] * 12), (("self_check", "doer"), [1] * 12))
        self.assertIn("More than two areas are equally weak: the owner chooses", out)
        self.assertIn("disagree on: nothing", out)

    def test_an_unsafe_first_workflow_is_refused(self):
        for risk in ("CONSEQUENTIAL", "PROHIBITED", "NEW_OR_CHANGED", ""):
            self.refused("a first workflow is INTERNAL_LOW or ROUTINE_BOUNDED", "plan", (("workflow", "class"), risk))
        for name in (" ", "AI assistant"):
            self.refused("no named person checked", "plan", (("workflow", "never_list_checked_by"), name))
        for need in ("often", "written_rules", "measurable", "easy_to_undo"):
            self.refused("'%s' is not true" % need.replace("_", " "), "plan", (("workflow", need), False))

    def test_no_start_without_a_number_and_its_source(self):
        for field in ("what", "when", "source"):
            self.refused("the starting number needs", "plan", (("starting_number", field), ""))
        self.refused("the starting number needs", "plan", (("starting_number", "count"), 41))

    def test_tasks_are_five_to_eight_and_a_named_person_checks_each(self):
        task = DATA["tasks"][0]
        for n in (4, 9):
            self.refused("5 to 8 tasks, not %d" % n, "plan", (("tasks",), [task] * n))
        for n in (5, 8):
            self.passes("plan", (("tasks",), [task] * n))
        self.refused("L0 to L3", "plan", (("tasks", 0, "may_earn"), "L4"))
        for name in ("", "the agent", "AI assistant"):
            self.refused("name the person", "plan", (("tasks", 5, "checked_by"), name))

    def test_the_rules_are_fixed_before_the_run(self):
        for day in ("2027-01-07", "2027-01-20"):
            self.refused("not fixed before the run", "plan", (("shadow", "success_fixed"), day))
        self.passes("plan", (("shadow", "starts"), ""))
        for nothing in ([], [" "]):
            self.refused("say what counts as success", "plan", (("shadow", "success"), nothing))
        self.refused("2 workflows run in shadow, and the limit is 1", "plan", (("shadow", "running_now"), 2))
        for name in ("", "the agent"):
            self.refused("retire the old way", "plan", (("shadow", "old_way_retired_by"), name))
        self.refused("below 100 percent", "plan", (("shadow", "highest_rate_percent"), 100))

    def test_autonomy_stays_while_the_rate_rises_or_the_sample_is_small(self):
        self.refused("the correction rate rose", "raise", (("rounds", 1), DATA["rounds"][2]), (("rounds", 2), {"checked": 50, "corrected": 5, "success_held": [True, True], "reasons": [{"task": 3, "reason": "date missed", "kind": "one case", "cases": 5}]}))
        self.refused("round 3: 39 cases are too few", "raise", (("rounds", 2, "checked"), 39))
        self.refused("round 2: 39 cases are too few", "raise", (("rounds", 1, "checked"), 39))
        self.passes("raise", (("rounds", 0, "checked"), 39))     # an early small round does not block for ever
        self.refused("at least two", "raise", (("rounds",), DATA["rounds"][2:]))
        self.refused("at least two", "raise", (("rounds",), []))
        self.refused("more corrections than checked cases", "raise", (("rounds", 0, "checked"), 8))
        self.refused("success", "raise", (("shadow", "success"), []))     # the plan still has to hold

    def test_a_high_rate_or_a_serious_error_takes_autonomy_down(self):
        self.refused("above the highest rate of 10 percent: every raised task goes down one level now", "raise", (("rounds",), DATA["rounds"][:2]))
        self.refused("a serious error is open: every raised task goes down one level now", "raise", (("serious_errors_open",), 1))
        self.passes("raise", (("shadow", "highest_rate_percent"), 8))
        self.assertIn("Only a person raises it again.", RECIPE)

    def test_success_is_recorded_and_has_to_hold(self):
        self.refused("a success condition failed in the latest round: no late promise missed", "raise", (("rounds", 2, "success_held", 0), False))
        for held in ([], [True], [True, "yes"]):
            self.refused("say for each success condition", "raise", (("rounds", 2, "success_held"), held))

    def test_the_starting_number_is_counted_again(self):
        self.assertIn("Starting number: 15.0 percent, now 15.0 percent", self.passes("raise"))
        for again in ({}, {"count": 1, "out_of": 20, "when": ""}, {"count": 21, "out_of": 20, "when": "round 3"}):
            self.refused("count the starting number again", "raise", (("number_now",), again))
        self.refused("worse than before", "raise", (("number_now", "count"), 4))
        self.passes("raise", (("number_now", "count"), 1))
        self.refused("worse than before", "raise", (("starting_number", "better"), "higher"), (("number_now", "count"), 1))
        self.refused("lower or a higher", "plan", (("starting_number", "better"), ""))

    def test_each_correction_names_its_task(self):
        self.assertIn("Corrections in the latest round: task 1: 4\n", self.passes("raise"))
        for task in (0, 7, "1"):
            self.refused("needs the number of its task", "raise", (("rounds", 2, "reasons", 0, "task"), task))

    def test_a_newcomer_can_start_from_the_blank_file(self):
        blank = json.loads((FOLDER / "BLANK.json").read_text(encoding="utf-8"))
        self.assertEqual(set(blank), set(DATA))
        code, out = self.run_it("self-check", blank)
        self.assertEqual((code, "all twelve questions" in out), (1, True), out)
        self.assertEqual(self.run_it("plan", blank)[0], 1)
        self.assertEqual(self.run_it("raise", blank)[0], 1)
        self.assertEqual(self.run_it("self-check", {**blank, "self_check": DATA["self_check"]})[0], 0)
        self.assertIn("'self_check' is missing. Start from a copy of BLANK.json", self.run_it("self-check", {"answers": []})[1])

    def test_every_correction_has_a_reason_and_a_kind(self):
        for field, value in (("reason", ""), ("kind", "other"), ("cases", 3)):
            self.refused("round 3: every correction needs a reason", "raise", (("rounds", 2, "reasons", 0, field), value))

    def test_an_unusable_file_never_passes(self):
        for check in ("self-check", "plan", "raise", "other"):
            self.assertEqual(self.run_it(check, {})[0], 2)
        for path, value in ((("shadow", "starts"), "soon"), (("starting_number", "count"), "6"), (("rounds", 0, "checked"), 0), (("tasks", 0, "checked_by"), None)):
            code, out = self.run_it("raise", self.changed((path, value)))
            self.assertEqual(code, 2, out)
            self.assertNotIn("Traceback", out)


class Recipe(unittest.TestCase):
    def test_fields_questions_and_registry(self):
        heads = re.findall(r"^## (.+)$", RECIPE, re.M)
        for field in ("Outcome", "When to use, and not", "Steps", "Human touchpoints", "Authority and limits", "Chain", "Private configuration",
                      "Inputs and provenance", "Preflight", "Timeout and stop", "Idempotency and reconciliation", "Fallback",
                      "Approval before the effect, or standing mandate", "Person checks", "Learning", "Acceptance evidence", "Evidence level"):
            self.assertIn(field, heads)
        self.assertIn("| Status | draft-only |", RECIPE)
        table = RECIPE.split("## The twelve questions")[1].split("\n## ")[0]
        self.assertEqual([int(n) for n in re.findall(r"(?:\| |\? )(\d+)\. ", table)], list(range(1, 13)))
        source = (FOLDER / "check_first_workflow.py").read_text(encoding="utf-8")
        for area, playbook in re.findall(r"^\| ([A-Z][a-z ]+) \| 1?\d\. .*? \| ([A-Z][A-Za-z ]+) \| ", table, re.M):
            self.assertIn('("%s", "%s")' % (area, playbook), source)
        found = [p for p in json.loads((ROOT / "packages.json").read_text(encoding="utf-8"))["packages"] if p["id"] == FOLDER.name]
        self.assertEqual([(p["path"], p["requires"]) for p in found], [("recipes/" + FOLDER.name, ["recipe-contract"])])
        self.assertIn("`%s`, v%s, candidate" % (FOLDER.name, found[0]["version"]), RECIPE)
        self.assertEqual((ROOT / "recipes/README.md").read_text(encoding="utf-8").count("(%s/RECIPE.md)" % FOLDER.name), 1)


if __name__ == "__main__":
    unittest.main()
