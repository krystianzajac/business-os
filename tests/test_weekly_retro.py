"""The weekly self-improvement retro: the core rule, the recipe's table, its checker with negative controls, the duty to
install, and every department candidate's pin. Read-only; nothing in the repository is written.

Run: python3 -I -m unittest discover -s tests -v   (from the repository root)
"""
from __future__ import annotations

import hashlib
import importlib.util
import json
import re
import subprocess
import sys
import unittest
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(ROOT / "scripts"))
import validate  # noqa: E402

HERE = ROOT / "recipes" / "weekly-retro"
spec = importlib.util.spec_from_file_location("check_retro", HERE / "check_retro.py")
check_retro = importlib.util.module_from_spec(spec)
spec.loader.exec_module(check_retro)

FIRST = (HERE / "examples/RETRO_2026-11-20.md").read_text(encoding="utf-8")
SECOND = (HERE / "examples/RETRO_2026-11-27.md").read_text(encoding="utf-8")
COLUMNS = ["ID", "Class", "Failure", "Source", "Root cause", "Process change", "Guard", "Lesson filed", "Adopted?", "Metric to watch", "Held?"]
CANDIDATES = ("customer-experience", "executive-management", "finance", "it-cybersecurity", "legal-compliance", "operations",
              "people-culture", "project-management", "quality-management")


class Rule(unittest.TestCase):
    def test_the_core_rule_names_the_four_parts_and_the_five_sources(self):
        t = " ".join((ROOT / "core/WEEKLY_RETRO.md").read_text(encoding="utf-8").split())
        for words in ("Every agent team that runs a playbook holds a self-improvement retro every week",
                      "owner corrections, missed duties, review stalls, false pass claims and incidents",
                      "the process change made, with a link", "the lesson filed upstream through the feedback channel",
                      "the metric to watch", "of whether the change held",
                      "A failure with no process change and no written reason is an unfinished retro", "A lesson is quarantined until it is adopted", "running count", "shows as missed",
                      "A retro gives no authority"):
            self.assertIn(words, t)

    def test_every_candidate_pins_the_rule_and_links_the_recipe_once(self):
        sha = hashlib.sha256((ROOT / "core/WEEKLY_RETRO.md").read_bytes()).hexdigest()
        packages = {p["id"]: p for p in json.loads((ROOT / "packages.json").read_text(encoding="utf-8"))["packages"]}
        sources = set()
        for d in CANDIDATES:
            self.assertEqual(packages[d]["core_modules"], [{"path": "core/WEEKLY_RETRO.md", "sha256": sha}], d)
            self.assertIn("weekly-retro", packages[d]["recipes"], d)
            found = validate.retro_sections(ROOT / "candidates" / d)
            self.assertEqual([f.name for f, _ in found], ["MASTER_PLAYBOOK.md"], d)
            sources.add(re.search(r"^- \*\*Failure signals:\*\* (.+)$", found[0][1], re.M).group(1))
        self.assertEqual(len(sources), len(CANDIDATES), "each playbook names its own failure sources")


class Recipe(unittest.TestCase):
    def setUp(self):
        self.t = (HERE / "RECIPE.md").read_text(encoding="utf-8")

    def test_it_meets_the_contract_with_every_triggered_field(self):
        self.assertEqual(validate.check_recipe(self.t), [])
        h = re.findall(r"^## (.+)$", self.t, re.M)
        for field in ("Outcome", "When to use, and not", "Steps", "Human touchpoints", "Authority and limits", "Chain",
                      "Private configuration", "Inputs and provenance", "Preflight", "Timeout and stop",
                      "Idempotency and reconciliation", "Fallback", "Approval before the effect, or standing mandate",
                      "Person checks", "Acceptance evidence", "Evidence level"):
            self.assertIn(field, h)

    def test_recipe_template_and_checker_agree_on_the_columns(self):
        self.assertEqual(check_retro.COLUMNS, COLUMNS)
        self.assertEqual(re.findall(r"^\| ([^|]+?) \| ", self.t.split("## The retro")[1].split("\n## ")[0], re.M), ["Column", *COLUMNS])
        header = "| " + " | ".join(COLUMNS) + " |"
        self.assertEqual((HERE / "templates/RETRO.md").read_text(encoding="utf-8").count(header), 2)

    def test_links_resolve(self):
        for f in HERE.rglob("*.md"):
            for link in re.findall(r"\]\((?!https?://|#)([^)\s#]+)", f.read_text(encoding="utf-8")):
                self.assertTrue((f.parent / link).exists(), (f.name, link))


class Duty(unittest.TestCase):
    def test_the_duty_is_a_protected_weekly_calendar_rule(self):
        """The fields of Connect's responsibility.schema.json v0.1. Connect's own validator is run by hand, not here."""
        r = json.loads((HERE / "templates/RESPONSIBILITY.json").read_text(encoding="utf-8"))
        self.assertEqual(set(r), {"id", "title", "function", "owner", "deputy", "entity", "jurisdiction", "timezone", "source",
                                  "due_time", "rule", "lead_time", "acceptance_evidence", "automation", "protected"})
        self.assertRegex(r["id"], r"^RR-[A-Z]{2,6}-[0-9]{3}$")
        self.assertEqual((r["rule"]["kind"], r["rule"]["rrule"]), ("calendar", "FREQ=WEEKLY;BYDAY=FR"))
        self.assertIs(r["protected"], True)
        self.assertEqual(r["automation"]["status"], "NOT_AUTOMATED")
        self.assertNotEqual(r["owner"], r["deputy"])


class Checker(unittest.TestCase):
    def assertRefused(self, needle, text, *previous):
        errs = check_retro.check(text, *previous)
        self.assertTrue(any(needle in e for e in errs), errs)

    def change(self, text, old, new):
        self.assertIn(old, text)
        return text.replace(old, new, 1)

    def test_the_worked_examples_pass(self):
        self.assertEqual(check_retro.check(FIRST), [])
        self.assertEqual(check_retro.check(SECOND, FIRST), [])

    def test_a_failure_with_no_process_change_is_refused(self):
        """The negative case of the brief: the shipped example, on the command line, for that reason alone."""
        r = subprocess.run([sys.executable, "-I", "-B", str(HERE / "check_retro.py"), str(HERE / "examples/FAILS_NO_PROCESS_CHANGE.md")],
                           capture_output=True, text=True)
        self.assertEqual(r.returncode, 1)
        self.assertEqual([l for l in r.stdout.splitlines() if l.startswith("FAIL")],
                         ["FAIL This week's failures, row 2026-11-20-1: no process change, and no written reason why none is needed"])

    def test_empty_or_stand_in_changes_are_refused(self):
        cell = "Promises now need a reservation number: [change 41](https://example.com/ops/changes/41)"
        for new in ("", "-", "None", "TBD", "We will be more careful", "None: [card](https://example.com/1)",
                    "No change needed, see [card](https://example.com/1)", "[what changed, with a link]"):
            self.assertRefused("no process change", self.change(FIRST, cell, new))

    def test_every_column_is_required(self):
        for c in COLUMNS:
            self.assertRefused("does not have exactly the columns", FIRST.replace(f"| {c} |", "| Other |"))

    def test_lesson_metric_and_source_are_required(self):
        self.assertRefused("no lesson filed", self.change(FIRST, "[Lesson 12](https://example.com/feedback/12)", "Lesson 12"))
        self.assertRefused("no metric to watch", self.change(FIRST, "per week: 1 now, 0 expected", "per week"))
        self.assertRefused("the source is not one of", self.change(FIRST, "reserved | Owner corrections", "reserved | Hearsay"))

    def test_counts_by_source_must_match_the_rows(self):
        self.assertRefused("Incidents: 1 found, but 0 row(s)", self.change(FIRST, "| Incidents | 0 |", "| Incidents | 1 |"))
        self.assertRefused("does not list each source", self.change(FIRST, "| Incidents | 0 | The incident record |\n", ""))

    def test_last_weeks_rows_are_all_checked_unchanged_and_with_evidence(self):
        row = next(l for l in SECOND.splitlines() if l.startswith("| 2026-11-20-1 |"))
        self.assertRefused("the previous retro left", self.change(SECOND, row + "\n", ""), FIRST)
        self.assertRefused("reworded", self.change(SECOND, "per week: 1 now, 0 expected | held", "per week: 1 now, 9 expected | held"), FIRST)
        self.assertRefused("no https link to its evidence", self.change(SECOND, "held: 0 of 14 promises, [promise log](https://example.com/ops/promises)", "held: 0 of 14 promises"), FIRST)
        self.assertRefused("give every earlier retro", SECOND)

    def test_a_change_that_did_not_hold_needs_a_new_and_different_change(self):
        self.assertRefused("no row this week names it", self.change(SECOND, "again after 2026-11-20-2:", "again:"), FIRST)
        old = "Review requests now tag the reviewer on duty: [change 42](https://example.com/ops/changes/42)"
        new = "A request not accepted in four working hours now moves to the deputy: [change 47](https://example.com/ops/changes/47)"
        self.assertRefused("repeats the same change", self.change(SECOND, new, old), FIRST)

    def test_the_running_count_must_follow_from_the_rows(self):
        self.assertRefused("should be: Since 2026-11-20, Held 1, Didn't hold 1, Unproven 0",
                           self.change(SECOND, "| 2026-11-20 | 1 | 1 | 0 |", "| 2026-11-20 | 2 | 0 | 0 |"), FIRST)

    def test_a_wrong_earlier_balance_is_never_carried_forward(self):
        """The count starts at zero and is rebuilt from the rows, week by week."""
        opening = self.change(FIRST, "| 2026-11-20 | 0 | 0 | 0 |", "| 2026-11-20 | 5 | 0 | 0 |")
        agreeing = self.change(SECOND, "| 2026-11-20 | 1 | 1 | 0 |", "| 2026-11-20 | 6 | 1 | 0 |")
        self.assertRefused("earlier retro 2026-11-20: the running count should be: Since 2026-11-20, Held 0", agreeing, opening)
        third = self.change(self.third("new-kind"), "| 2026-11-20 | 3 | 1 | 0 |", "| 2026-11-20 | 8 | 1 | 0 |")
        self.assertRefused("earlier retro 2026-11-27: the running count should be: Since 2026-11-20, Held 1", third, agreeing, FIRST)
        self.assertRefused("earlier retro 2026-11-20: the running count", third, agreeing, opening)

    def test_a_fault_in_any_earlier_retro_is_reported(self):
        row = next(l for l in SECOND.splitlines() if l.startswith("| 2026-11-20-1 |"))
        lost = self.change(self.change(SECOND, row + "\n", ""), "| 2026-11-20 | 1 | 1 | 0 |", "| 2026-11-20 | 0 | 1 | 0 |")
        third = self.change(self.third("new-kind"), "| 2026-11-20 | 3 | 1 | 0 |", "| 2026-11-20 | 2 | 1 | 0 |")
        self.assertRefused("earlier retro 2026-11-27: 'Last week's rows' has 2026-11-20-2; the previous retro left", third, lost, FIRST)

    def test_the_duty_and_the_recipe_ask_for_every_earlier_retro(self):
        duty = json.loads((HERE / "templates/RESPONSIBILITY.json").read_text(encoding="utf-8"))["acceptance_evidence"]
        acceptance = (HERE / "RECIPE.md").read_text(encoding="utf-8").split("\n## Acceptance evidence\n")[1].split("\n## ")[0]
        for text in (duty, acceptance):
            self.assertIn("given every earlier retro", text)

    def test_unproven_rows_are_carried_until_they_have_a_result(self):
        waiting = self.change(SECOND, "held: 0 of 14 promises, [promise log](https://example.com/ops/promises)", "unproven: no promises were sent this week")
        waiting = self.change(waiting, "| 2026-11-20 | 1 | 1 | 0 |", "| 2026-11-20 | 0 | 1 | 1 |")
        self.assertEqual(check_retro.check(waiting, FIRST), [])
        quiet = ("# Weekly retro: Fernhill operations team, 2026-12-04\n\n- Playbook and version: Operations v1.0\n- Held by: agent:a\n- Playbook metric: orders due on time\n- This week's figure: 3\n"
                 "- Previous retro: 2026-11-27\n\n" + re.search(r"## Where we looked.*?(?=## Last)", FIRST, re.S).group(0).replace("| 1 |", "| 0 |"))
        table = "| " + " | ".join(COLUMNS) + " |\n" + "|---" * 11 + "|\n"
        rows = [l.replace("check 2026-12-04", "held: 0 found, [log](https://example.com/l)") for l in waiting.splitlines() if l.startswith("| 2026-11-27-")]
        tail = "\n## This week's failures\n\n" + table + "\n## Running count\n\n| Since | Held | Didn't hold | Unproven |\n|---|---|---|---|\n| 2026-11-20 | 2 | 1 | 0 |\n"
        self.assertRefused("the previous retro left 2026-11-20-1", quiet + "## Last week's rows\n\n" + table + "\n".join(rows) + "\n" + tail, waiting, FIRST)

    def test_a_skipped_week_needs_a_missed_duty_row(self):
        late = SECOND.replace("2026-11-27", "2026-12-04").replace("check 2026-12-04", "check 2026-12-11")
        self.assertRefused("no missed-duty row for the gap", late, FIRST)

    def test_every_change_says_how_it_is_guarded(self):
        guard = "GUARDED: the order form refuses a promise without the number, [form rule](https://example.com/ops/rules/7)"
        for new in ("", "GUARDED", "DONE: the form"):
            self.assertRefused("the guard is not", self.change(FIRST, guard, new))
        self.assertRefused("GUARDED has no https link", self.change(FIRST, guard, "GUARDED: the order form"))
        self.assertRefused("GUARD_PENDING has no date", self.change(FIRST, guard, "GUARD_PENDING: the order form, soon"))
        self.assertRefused("no root cause", self.change(FIRST, "The promise template never asked about stock", ""))
        recipe = (HERE / "RECIPE.md").read_text(encoding="utf-8")
        for g in check_retro.GUARDS:
            self.assertIn(f"`{g}`", recipe)

    NONE = "NO_PROCESS_CHANGE_NEEDED: a storm closed the port for one day"

    def unchanged(self, text, change, guard, held, reason=NONE):
        for old, new in ((change, "none"), (guard, reason), (held, "not checked")):
            text = self.change(text, old, new)
        return text

    def first_unchanged(self, reason=NONE):
        return self.unchanged(FIRST, "Promises now need a reservation number: [change 41](https://example.com/ops/changes/41)",
                              "GUARDED: the order form refuses a promise without the number, [form rule](https://example.com/ops/rules/7)",
                              "check 2026-11-27", reason)

    def second_unchanged(self):
        metric = "Pass claims the verifier rejects, per week: 1 now, 0 expected | "
        return self.change(self.unchanged(SECOND, '"Passed" now needs the count sheet for every aisle: [change 48](https://example.com/ops/changes/48)',
                                          "GUARD_PENDING: the count form will refuse a missing aisle, by 2026-12-04", metric + "check 2026-12-04"),
                           "| not checked |", "| " + metric + "not checked |")

    def test_no_change_needed_passes_only_with_a_written_reason(self):
        self.assertEqual(check_retro.check(self.first_unchanged()), [])
        for reason in ("NO_PROCESS_CHANGE_NEEDED", "NO_PROCESS_CHANGE_NEEDED:", "NO_PROCESS_CHANGE_NEEDED: n/a", "NO_PROCESS_CHANGE_NEEDED: one-off"):
            self.assertRefused("no written reason why none is needed", self.first_unchanged(reason))

    def test_no_change_needed_is_refused_once_the_class_came_back(self):
        """In the same week, the week after, and after the row has left last week's table."""
        came_back = "this class of failure came back, so NO_PROCESS_CHANGE_NEEDED is not enough"
        self.assertRefused(came_back, self.first_unchanged().replace("| stalled-review |", "| unreserved-promise |"))
        second = self.second_unchanged()
        self.assertEqual(check_retro.check(second, FIRST), [])
        self.assertRefused(came_back, second.replace("| unproven-pass |", "| unreserved-promise |"), FIRST)
        self.assertRefused(came_back, self.third(), SECOND, FIRST)
        self.assertEqual(check_retro.check(self.third("new-kind"), SECOND, FIRST), [])

    def third(self, label="unreserved-promise"):
        table = "| " + " | ".join(COLUMNS) + " |\n" + "|---" * 11 + "|\n"
        rows = [l.replace("check 2026-12-04", "held: 0 found, [log](https://example.com/l)").replace("GUARD_PENDING: the count form will refuse a missing aisle, by 2026-12-04", "GUARDED: the count form, [rule](https://example.com/r)")
                for l in SECOND.splitlines() if l.startswith("| 2026-11-27-")]
        looked = re.search(r"## Where we looked.*?(?=## Last)", FIRST, re.S).group(0).replace("| 1 |", "| 0 |").replace("| Incidents | 0 |", "| Incidents | 1 |")
        return ("# Weekly retro: Fernhill operations team, 2026-12-04\n\n- Playbook and version: Operations v1.0\n- Held by: agent:a\n- Playbook metric: orders due on time\n- This week's figure: 3\n"
                "- Previous retro: 2026-11-27\n\n" + looked + "## Last week's rows\n\n" + table + "\n".join(rows)
                + "\n\n## This week's failures\n\n" + table + f"| 2026-12-04-1 | {label} | A delivery was late | Incidents | The port closed | none | {self.NONE} "
                "| [Lesson 16](https://example.com/feedback/16) | QUARANTINED, from [log](https://example.com/s) | Late deliveries: 1 now, 0 expected | not checked |\n"
                "\n## Running count\n\n| Since | Held | Didn't hold | Unproven |\n|---|---|---|---|\n| 2026-11-20 | 3 | 1 | 0 |\n")

    def test_a_no_change_row_is_not_carried_or_counted(self):
        row = next(l for l in SECOND.splitlines() if l.startswith("| 2026-11-20-1 |"))
        second = self.change(self.change(SECOND, row + "\n", ""), "| 2026-11-20 | 1 | 1 | 0 |", "| 2026-11-20 | 0 | 1 | 0 |")
        self.assertEqual(check_retro.check(second, self.first_unchanged()), [])

    def test_every_earlier_retro_is_needed(self):
        self.assertRefused("the first retro is missing", self.third("new-kind"), SECOND)

    def test_a_repeat_keeps_its_class(self):
        self.assertRefused("has a different class", self.change(SECOND, "| 2026-11-27-1 | stalled-review |", "| 2026-11-27-1 | slow-answer |"), FIRST)

    def test_a_process_only_lesson_that_came_back_is_refused(self):
        guard = "GUARDED: the review queue reassigns it, [queue rule](https://example.com/ops/rules/9)"
        self.assertRefused("PROCESS_ONLY is not enough", self.change(SECOND, guard, "PROCESS_ONLY: a firmer line in the brief"), FIRST)
        self.assertRefused("the lesson goes upstream", self.change(SECOND, "[Lesson 13, added to]", "local until it repeats: [note]"), FIRST)

    def test_a_pending_guard_is_unproven_until_it_is_in_place(self):
        guard = "GUARDED: the order form refuses a promise without the number, [form rule](https://example.com/ops/rules/7)"
        pending = "GUARD_PENDING: the order form, by 2026-11-25"
        self.assertRefused("unproven until the guard is in place", self.change(SECOND, guard, pending), self.change(FIRST, guard, pending))
        self.assertEqual(check_retro.check(SECOND, self.change(FIRST, guard, pending)), [], "the guard may be updated when carried")

    def test_a_lesson_may_stay_local_the_first_time_with_a_link(self):
        local = self.change(FIRST, "[Lesson 12]", "local until it repeats: [note 12]")
        self.assertRefused("a suspected preference stays quarantined until it happens twice", local)
        self.assertEqual(check_retro.check(self.change(local, self.ADOPTED, "QUARANTINED")), [])
        self.assertRefused("no lesson filed", self.change(FIRST, "[Lesson 12](https://example.com/feedback/12)", "local until it repeats"))

    ADOPTED = "ADOPTED by agent:fernhill-ops-lead on 2026-11-20"

    def test_every_lesson_says_whether_it_is_adopted_and_where_it_came_from(self):
        source = ", from [the owner's comment](https://example.com/ops/comments/88)"
        for new in ("", "ADOPTED", "QUARANTINED", self.ADOPTED, "QUARANTINED, from the owner's comment", "ADOPTED on 2026-11-20" + source):
            self.assertRefused("'Adopted?' is not", self.change(FIRST, self.ADOPTED + source, new))
        self.assertEqual(check_retro.check(self.change(FIRST, self.ADOPTED + source, "QUARANTINED" + source)), [])

    def test_only_a_person_or_the_lead_adopts_and_not_in_advance(self):
        self.assertRefused("only a person or the lead", self.change(FIRST, self.ADOPTED, "ADOPTED by agent:worker-3 on 2026-11-20"))
        self.assertRefused("not a date up to this retro", self.change(FIRST, self.ADOPTED, "ADOPTED by human:owner on 2026-11-21"))
        self.assertEqual(check_retro.check(self.change(FIRST, self.ADOPTED, "ADOPTED by human:owner on 2026-11-20")), [])

    def test_a_quarantined_lesson_is_not_put_to_use_as_instructions(self):
        review = ", from [the review record](https://example.com/ops/reviews/31)"
        self.assertRefused("it is still quarantined", self.change(FIRST, self.ADOPTED + review, "QUARANTINED" + review))

    def test_a_carried_lesson_may_be_adopted_but_keeps_its_source(self):
        self.assertEqual(check_retro.check(SECOND, self.change(FIRST, self.ADOPTED, "QUARANTINED")), [])
        self.assertRefused("source changed", self.change(SECOND, "[the owner's comment](https://example.com/ops/comments/88)", "[a message](https://example.com/m/1)"), FIRST)

    FIGURE = "- This week's figure: 17 of 20\n"

    def test_the_playbooks_own_metric_is_named(self):
        line = next(l for l in FIRST.splitlines() if l.startswith("- Playbook metric:")) + "\n"
        for new in ("", "- Playbook metric: \n", "- Playbook metric: [the metric]\n", line + line):
            self.assertRefused("does not name the metric", self.change(FIRST, line, new))

    def test_this_weeks_figure_is_a_measurement_in_its_own_field(self):
        for new in ("figures for week 47 are still being collected", "week 47", "47 figures still to come", "about 17 of 20", "85%", "17/20", "", "[a number]", "PASS 17", "0.5 of 1", "17 of 20.5", "17.0 of 20"):
            with self.subTest(new):
                self.assertRefused("is not a number, 'N of M'", self.change(FIRST, self.FIGURE, f"- This week's figure: {new}\n"))
        self.assertRefused("is not there exactly once", self.change(FIRST, self.FIGURE, ""))
        self.assertRefused("is not there exactly once", self.change(FIRST, self.FIGURE, self.FIGURE * 2))
        self.assertRefused("is not there exactly once", self.change(FIRST, self.FIGURE, "").replace("by the date first promised, out", "by the date first promised: 17 of 20, out"))
        self.assertRefused("out of 0", self.change(FIRST, "17 of 20", "0 of 0"))
        for new in ("21 of 20", "9007199254740993 of 9007199254740992", "1,021 of 1,020"):
            self.assertRefused("more than the whole", self.change(FIRST, "17 of 20", new))
        whole = self.change(FIRST, ", out of all orders first promised for that week", "")
        self.assertEqual(check_retro.check(self.change(whole, "17 of 20", "2.5")), [], "a metric that is not a ratio may have a decimal")
        self.assertRefused("is 'N of M' when the metric says 'out of'", self.change(FIRST, "17 of 20", "17"))
        for new in ("0 of 20", "1,017 of 1,020", "17 of 20; three were one day late"):
            self.assertEqual(check_retro.check(self.change(FIRST, "17 of 20", new)), [], new)

    def test_no_figure_needs_a_status_and_a_reason(self):
        for new in ("NO DATA:", "WITHHELD: n/a", "NO DATA: 47", "NO DATA: none", "WITHHELD: pending", "NO DATA: unknown", "WITHHELD: TBD", "NO DATA: [reason]"):
            self.assertRefused("gives no reason", self.change(FIRST, "17 of 20", new))
        self.assertRefused("is not a number, 'N of M'", self.change(FIRST, "17 of 20", "NO DATA"))
        for new in ("NO DATA: no orders were due", "WITHHELD: below the minimum group size", "WITHHELD: confidentiality", "NO DATA: shutdown"):
            self.assertEqual(check_retro.check(self.change(FIRST, "17 of 20", new)), [])

    def test_a_result_needs_a_number(self):
        self.assertRefused("no number read from the metric", self.change(SECOND, "held: 0 of 14 promises,", "held: looks fine,"), FIRST)

    def test_the_blank_template_is_refused(self):
        self.assertTrue(check_retro.check((HERE / "templates/RETRO.md").read_text(encoding="utf-8")))


if __name__ == "__main__":
    unittest.main()
