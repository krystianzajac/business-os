"""The outside check in register-recurring-responsibility: silent, empty and repeated alarms are each caught.

Run: python3 -I -m unittest discover -s tests -p 'test_recurring_routines.py'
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
FOLDER = ROOT / "recipes" / "register-recurring-responsibility"
DATA = json.loads((FOLDER / "examples" / "ROUTINES.json").read_text(encoding="utf-8"))
NOW = "2027-03-12T12:00:00+00:00"
LATE, CASH = 0, 1      # places in "jobs"


class Check(unittest.TestCase):
    def run_it(self, *changes, lines=None):
        data, now = copy.deepcopy(DATA), NOW
        for path, value in changes:
            if path == ("now",):
                now = value
                continue
            *parents, last = path
            place = data
            for key in parents:
                place = place[key]
            if value is None and isinstance(place, list):
                del place[last]
            else:
                place[last] = value
        with tempfile.TemporaryDirectory() as folder:
            path = Path(folder) / "file.json"
            path.write_text(json.dumps(data), encoding="utf-8")
            extra = []
            if lines is not None:
                extra = [str(Path(folder) / "runs.txt")]
                Path(extra[0]).write_text(lines, encoding="utf-8")
            r = subprocess.run([sys.executable, "-I", "-B", str(FOLDER / "check_routines.py"), str(path), *extra, *(["--now", now] if now else [])], capture_output=True, text=True)
        return r.returncode, r.stdout + r.stderr

    def new(self, words, *changes):
        code, out = self.run_it(*changes)
        self.assertEqual(code, 1, out)
        self.assertRegex(out, r"(?m)^NEW .*" + re.escape(words))
        self.assertEqual(len(re.findall(r"(?m)^(?:NEW|AGAIN) ", out)), 1, out)
        return out

    def quiet(self, *changes):
        code, out = self.run_it(*changes)
        self.assertEqual(code, 0, out)
        return out

    def unusable(self, *changes):
        code, out = self.run_it(*changes)
        self.assertEqual(code, 2, out)
        self.assertNotIn("Traceback", out)

    def test_the_example_is_clean(self):
        self.assertEqual(self.quiet(), "Checked at %s for Dana Reed\nNOTHING NEW\nREMEMBER {}\n" % NOW)

    def test_a_missed_run_counts_only_after_its_window(self):
        self.new("late-promises shows no run in its log: 2027-03-11. Tell Dana Reed", (("runs", 3), None))
        self.new("cash-forecast shows no run in its log: 2027-03-12. Tell Sam Cole", (("now",), "2027-03-12T14:00:00+00:00"))
        self.quiet((("now",), "2027-03-12T13:59:00+00:00"))      # today's window is still open

    def test_the_window_follows_the_clock_change(self):
        summer = ((("jobs", CASH, "expect_from"), "2027-04-02"), (("raised",), {}), (("jobs", LATE, "expect_from"), "2027-04-03"),
                  (("jobs", LATE, "inputs"), []), (("sent",), []))
        self.quiet(*summer, (("now",), "2027-04-02T12:59:00+00:00"))
        self.new("cash-forecast shows no run in its log: 2027-04-02", *summer, (("now",), "2027-04-02T13:00:00+00:00"))

    def test_a_monthly_job(self):
        monthly = (("jobs", CASH), {**DATA["jobs"][CASH], "days": [], "day_of_month": 10})
        self.new("cash-forecast shows no run in its log: 2027-03-10", monthly)
        self.quiet(monthly, (("runs", 5, "when"), "2027-03-10"))

    def test_running_is_not_delivering(self):
        for nothing in ("", "  "):
            self.new("late-promises ran but delivered nothing: 2027-03-11", (("runs", 3, "evidence"), nothing))
        self.new("late-promises started and did not finish: 2027-03-11", (("runs", 3, "result"), ""))
        self.new("late-promises failed: 2027-03-11", (("runs", 3, "result"), "failed"))
        self.quiet((("runs", 3, "result"), "nothing today"), (("runs", 3, "evidence"), ""))

    def test_a_job_that_runs_many_times_a_day(self):
        job = {k: v for k, v in DATA["jobs"][CASH].items() if k not in ("days", "at", "window_minutes")}
        job.update(id="inbox", expect_from="2027-03-12", silent_after_minutes=60)

        def check(*runs):
            return (("jobs",), DATA["jobs"] + [job]), (("runs",), DATA["runs"] + [
                {"job": "inbox", "when": "2027-03-12T%s:00+00:00" % at, "result": result, "evidence": proof} for at, result, proof in runs])

        def hourly(*skip, **instead):
            return check(*(("%02d:00" % h, *instead.get("h%d" % h, ("delivered", "3 read"))) for h in range(13) if h not in skip))

        self.quiet(*hourly())
        self.new("inbox shows no run in its log: 2027-03-12 04:00+00:00 to 2027-03-12 06:00+00:00. Tell Sam Cole", *hourly(5))
        self.new("2027-03-12 11:00+00:00 to now", *hourly(12), (("now",), "2027-03-12T12:30:00+00:00"))
        self.new("2027-03-12 00:00+00:00 to 2027-03-12 02:00+00:00", *hourly(0, 1))
        self.quiet(*hourly(h5=("nothing today", "")))
        future, runs = hourly(12)
        runs[1].append({"job": "inbox", "when": "2027-03-13T09:00:00+00:00", "result": "delivered", "evidence": "3 read"})
        self.new("2027-03-12 11:00+00:00 to now", future, runs, (("now",), "2027-03-12T12:30:00+00:00"))
        for nothing in (("delivered", " "), ("failed", ""), ("", "")):
            self.new("inbox ran but delivered nothing: 2027-03-12 04:00+00:00 to 2027-03-12 06:00+00:00", *hourly(h5=nothing))
        self.new("shows no run in its log", *hourly(5, 6, h7=("failed", "")))      # one outage, one alarm
        code, out = self.run_it(*hourly(5, h6=("failed", ""), h7=("failed", "")))
        self.assertIn("inbox ran but delivered nothing: 2027-03-12 06:00+00:00 to 2027-03-12 08:00+00:00", out)
        code, out = self.run_it(*check())
        self.assertIn("inbox shows no run in its log", out)
        self.assertNotIn("delivered nothing", out)
        self.unusable((("jobs",), DATA["jobs"] + [{**job, "silent_after_minutes": 0}]))

    def test_one_line_for_each_run_is_enough(self):
        lines = "".join("%s\t%s\t%s\t%s\n" % (r["when"] + "T07:30:00+00:00", r["job"], r["result"], r["evidence"]) for r in DATA["runs"])
        code, out = self.run_it((("runs",), []), lines=lines)
        self.assertEqual((code, out), (0, "Checked at %s for Dana Reed\nNOTHING NEW\nREMEMBER {}\n" % NOW))
        self.assertIn("shows no run in its log: 2027-03-11", self.run_it((("runs",), []), lines=lines.replace("2027-03-11", "2027-03-10"))[1])
        night = (("jobs", CASH, "timezone"), "Pacific/Auckland"), (("jobs", CASH, "expect_from"), "2027-03-12"), (("sent",), [])
        self.quiet(*night, (("runs", 5, "when"), "2027-03-11T22:00:00+00:00"))      # already the 12th in the job's own time zone
        self.assertEqual(self.run_it((("runs",), []), lines="\n" + lines + "\n \n")[0], 0)
        for bad in ("07:30\tlate-promises\tdelivered\tlist\n", "late-promises ran\n"):      # a time without a date is no proof
            self.assertEqual(self.run_it(lines=bad)[0], 2)

    def test_two_runs_for_one_date_and_an_unknown_job(self):
        self.new("late-promises delivered twice for one date: 2027-03-11", (("runs",), DATA["runs"] + [DATA["runs"][3]]))
        self.quiet((("runs",), DATA["runs"][:3] + [{**DATA["runs"][3], "result": "failed"}] + DATA["runs"][3:]))     # a retry that worked
        self.new("old-report runs, and nobody registered it", (("runs",), DATA["runs"] + [{**DATA["runs"][3], "job": "old-report"}]))
        self.new("late-promises has no owner", (("jobs", LATE, "owner"), " "))

    def test_the_timer_waits_for_one_watched_run(self):
        first = DATA["jobs"][LATE]["first_run"]
        for bad in ({}, {**first, "watched_by": ""}, {**first, "date": "2027-03-09"}):
            self.new("switch the timer off", (("jobs", LATE, "first_run"), bad))
        self.quiet((("jobs", LATE, "timer"), False), (("jobs", LATE, "first_run"), {}))

    def test_the_first_run_of_a_monitor_acts_on_nothing(self):
        acted = (("jobs", LATE, "first_run", "acted_on"), 12)
        self.new("acted on 12 old items in its first run", acted)
        self.quiet(acted, (("jobs", LATE, "monitor"), False))

    def test_an_input_that_goes_quiet_is_raised_though_the_job_ran(self):
        for seen in ("2027-03-11T05:59:00+00:00", "", "2027-03-13T00:00:00+00:00"):
            self.new("its input 'task board export' has gone quiet", (("jobs", LATE, "inputs", 0, "last_seen"), seen))
        self.quiet((("jobs", LATE, "inputs", 0, "last_seen"), "2027-03-11T06:00:00+00:00"))

    def test_anything_sent_has_a_plan_and_an_end(self):
        for answer in DATA["sent"][0]["if"]:
            self.new("without a full plan (%s)" % answer, (("sent", 0, "if", answer), ""))
        self.new("without a full plan (owner)", (("sent", 0, "owner"), ""))
        self.new("without a full plan (give-up date)", (("sent", 0, "give_up_on"), ""))
        self.new("close it, and do not send it again", (("sent", 0, "give_up_on"), "2027-03-12"))
        self.quiet((("sent", 0, "give_up_on"), "2027-03-12"), (("sent", 0, "closed"), True))

    def test_the_same_problem_is_not_a_new_alarm_every_day(self):
        missed = (("runs", 3), None)
        out = self.new("shows no run in its log", missed)
        memory = json.loads(out.split("REMEMBER ")[1])
        self.assertEqual(memory, {"missed:late-promises:2027-03-11": NOW})
        out = self.quiet(missed, (("raised",), {"missed:late-promises:2027-03-11": "2027-03-06T12:00:00+00:00"}))
        self.assertIn("still open, raised 2027-03-06: late-promises shows no run in its log: 2027-03-11", out)      # never hidden
        self.assertIn("2027-03-06T12", out.split("REMEMBER ")[1])
        for old in ("2027-03-05T12:00:00+00:00", "2027-03-13T12:00:00+00:00"):
            code, out = self.run_it(missed, (("raised",), {"missed:late-promises:2027-03-11": old}))
            self.assertEqual(code, 1, out)
            self.assertIn("AGAIN late-promises shows no run in its log", out)
        out = self.quiet((("raised",), {"missed:late-promises:2027-03-11": "2027-03-11T12:00:00+00:00"}))
        self.assertIn("solved: missed:late-promises:2027-03-11", out)
        self.assertIn("REMEMBER {}", out)
        self.new("late-promises failed", (("runs", 2, "result"), "failed"), missed, (("raised",), {"missed:late-promises:2027-03-11": "2027-03-11T12:00:00+00:00"}))

    def test_new_dates_are_never_hidden_behind_an_old_alarm(self):
        raised = (("raised",), {"missed:late-promises:2027-03-10": "2027-03-11T12:00:00+00:00"})
        longer = (("runs",), [r for r in DATA["runs"] if r["when"] not in ("2027-03-10", "2027-03-11")])
        self.assertIn("no run in its log: 2027-03-10, 2027-03-11. Tell", self.quiet(longer, raised))      # the same stretch, with its new date
        again = (("runs",), [r for r in DATA["runs"] if r["when"] not in ("2027-03-10", "2027-03-12")])
        out = self.new("shows no run in its log: 2027-03-12", again, raised, (("now",), "2027-03-12T13:30:00+00:00"))
        self.assertIn("still open, raised 2027-03-11: late-promises shows no run in its log: 2027-03-10", out)

    def test_the_computer_clock_is_used_unless_a_time_is_given(self):
        code, out = self.run_it((("now",), ""), (("jobs", LATE, "expect_from"), "2020-01-06"), (("runs",), []))
        self.assertEqual(code, 1, out)
        self.assertNotIn("Checked at 2027-03-12T12:00:00", out)

    def test_an_unusable_file_never_passes(self):
        for change in ((("now",), "2027-03-12T12:00:00"), (("remind_after_days",), 0), (("jobs", LATE, "days"), ["monday"]), (("jobs", LATE, "days"), []),
                       (("jobs", LATE, "day_of_month"), 3), (("jobs", LATE, "timezone"), "Nowhere"), (("jobs", LATE, "window_minutes"), 0),
                       (("jobs", CASH, "id"), "late-promises"), (("runs", 0, "result"), "ok"), (("jobs", LATE, "timer"), "cron"), (("report_to",), " "), (("jobs", LATE, "inputs", 0, "quiet_after_hours"), 0), (("runs",), None)):
            with self.subTest(change):
                self.unusable(change)
        self.unusable((("now",), "2027-03-12T12:00:00"), (("jobs", LATE, "inputs"), []))      # no time zone anywhere


class Pages(unittest.TestCase):
    def test_the_recipe_says_what_the_script_checks(self):
        recipe, page = ((FOLDER / name).read_text(encoding="utf-8") for name in ("RECIPE.md", "ROUTINES.md"))
        self.assertIn("| Status | draft-only |", recipe)
        for words in ("A job cannot report its own silence.", "ran but delivered nothing", "acts on nothing it finds", "the date to give up", "an input that has gone quiet", "not a new alarm every day"):
            self.assertIn(words, recipe)
        for anchor in re.findall(r"ROUTINES\.md#([a-z-]+)", recipe):
            self.assertIn("## " + anchor.replace("-", " ").capitalize(), page)
        rows = re.findall(r"^\| ([^|]+) \| [^|]+ \| [^|]+ \| [^|]+ \|$", page.split("## Default routines")[1], re.M)
        self.assertEqual(len(rows) - 1, 11)
        self.assertIn("It switches nothing on.", page)


if __name__ == "__main__":
    unittest.main()
