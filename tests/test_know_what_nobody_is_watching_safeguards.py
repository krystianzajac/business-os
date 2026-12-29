"""Each check of the list script is a safeguard that a named test needs: take the check out of a COPY of the script, and that test must fail.
A changed copy must be valid Python before it counts: a copy that does not compile would fail every test and prove nothing.

Run: python3 -I -B -m unittest discover -s tests -p test_know_what_nobody_is_watching_safeguards.py
"""
import os
import re
import subprocess
import sys
import tempfile
import unittest
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
REAL = ROOT / "recipes" / "know-what-nobody-is-watching" / "scripts" / "watched.py"
TESTS = ROOT / "tests" / "test_know_what_nobody_is_watching.py"

# Each row: the check, the exact text it is in the script (once), what it becomes with the check taken out, the test that must then fail.
SAFEGUARDS = [
    ("a row without a check is a gap", 'if not r["check"]:', "if False:", "test_a_row_without_a_check_is_a_gap_and_counted"),
    ("a result past its limit is old", 't - good > datetime.timedelta(hours=r["max_age_hours"])', "False", "test_a_last_good_result_that_is_too_old_is_listed_with_its_action"),
    ("the limit is not stretched", 't - good > datetime.timedelta(hours=r["max_age_hours"])', 't - good > datetime.timedelta(hours=r["max_age_hours"] + 1)',
     "test_the_limit_itself_is_still_good_and_one_second_past_it_is_not"),
    ("no good result at all is old", "if not good or t - good >", "if good and t - good >", "test_a_check_that_has_never_a_good_result_is_old_not_quiet"),
    ("a check never seen to fire is unproven", "if not fired:", "if False:", "test_a_check_never_seen_to_fire_is_listed_as_unproven"),
    ("a time in the future is a clock problem", "if when and when > t + SKEW:", "if False:", "test_a_time_in_the_future_is_a_clock_problem_not_a_good_result"),
    ("a wrong time never hides an old result", "        if not good or t - good >", "        if not (fired and fired > t + SKEW) and not good or not (fired and fired > t + SKEW) and t - good >", "test_a_firing_in_the_future_does_not_hide_a_result_that_is_too_old"),
    ("bytes that are not text name their line", 'raw.count(b"\\n", 0, e.start) + 1', "1", "test_bytes_that_are_not_text_are_named_with_their_own_line"),
    ("a fallback has a limit of two hours", 'if r["check"] and r["kind"] == "fallback" and r["max_age_hours"] > FALLBACK_HOURS:', "if False:", "test_a_fallback_is_never_called_good_on_a_call_older_than_two_hours"),
    ("a cut off list is an error", 'if not text.endswith("\\n"):', "if False:", "test_a_missing_empty_or_cut_off_list_is_an_error_never_a_quiet_day"),
    ("a missing list is an error", "except FileNotFoundError:", "except ZeroDivisionError:", "test_a_missing_empty_or_cut_off_list_is_an_error_never_a_quiet_day"),
    ("a field given twice is refused", "if len(dict(items)) != len(items):", "if False:", "test_a_damaged_row_stops_the_check_and_names_its_line"),
    ("the fields are exactly the fixed ones", "or set(r) != set(FIELDS):", "or False:", "test_a_damaged_row_stops_the_check_and_names_its_line"),
    ("the limit is a whole number", 'type(r["max_age_hours"]) is not int', "False", "test_a_damaged_row_stops_the_check_and_names_its_line"),
    ("the kind is a known one", 'if r["kind"] not in KINDS:', "if False:", "test_a_damaged_row_stops_the_check_and_names_its_line"),
    ("who looks and what the person does are written", 'if not all(visible(r[k]) for k in ("name", "owner", "action")):', "if False:",
     "test_a_damaged_row_stops_the_check_and_names_its_line"),
    ("a time is a real time", 'if any(r[k] and not stamp(r[k]) for k in ("last_good", "last_fired")):', "if False:", "test_a_damaged_row_stops_the_check_and_names_its_line"),
    ("a check has a limit", 'or r["max_age_hours"] < 1):', "or False):", "test_a_damaged_row_stops_the_check_and_names_its_line"),
    ("no control character in a field", 'if any(unicodedata.category(c)[0] == "C" for k in FIELDS', "if False and any(unicodedata.category(c)[0] == \"C\" for k in FIELDS",
     "test_a_damaged_row_stops_the_check_and_names_its_line"),
    ("a name is used once", 'r["name"] in names', "False", "test_two_rows_with_the_same_name_are_refused"),
    ("the script reads and sends nothing else", "import sys\n", "import sys\nimport socket\n", "test_the_script_reads_one_file_and_sends_nothing"),
]


def run_test(script, test):
    """One named test on the given copy of the script. A fault in the copy must show as a failed assertion: an error that stops the run is not a caught fault."""
    return subprocess.run([sys.executable, "-I", "-B", "-m", "unittest", "discover", "-s", str(ROOT / "tests"), "-p", "test_know_what_nobody_is_watching.py", "-k", test],
                          capture_output=True, text=True, env=dict(os.environ, WATCHED_SCRIPT=str(script)), timeout=300)


class Safeguards(unittest.TestCase):
    def test_each_named_test_passes_on_the_unchanged_script(self):
        for test in sorted({row[3] for row in SAFEGUARDS}):
            with self.subTest(test=test):
                run = run_test(REAL, test)
                said = run.stdout + run.stderr
                self.assertEqual(run.returncode, 0, said)
                self.assertIn("Ran 1 test", said)

    def test_each_check_is_needed_by_the_test_that_names_it(self):
        text = REAL.read_text(encoding="utf-8")
        for name, old, new, test in SAFEGUARDS:
            with self.subTest(name):
                self.assertEqual(text.count(old), 1, "the text of this check must occur once in the script")
                self.assertTrue(re.search(r"def %s\(" % test, TESTS.read_text(encoding="utf-8")), "the named test exists")
                changed = text.replace(old, new)
                compile(changed, "changed copy", "exec")  # a changed copy that is not valid Python proves nothing
                with tempfile.TemporaryDirectory() as d:
                    copy = Path(d) / "watched.py"
                    copy.write_text(changed, encoding="utf-8")
                    run = run_test(copy, test)
                    said = run.stdout + run.stderr
                    self.assertIn("Ran 1 test", said, test + " did not run")
                    self.assertNotEqual(run.returncode, 0, "with the check taken out, " + test + " still passes")
                    self.assertRegex(said, r"FAILED \(failures=[0-9]+\)", test + " must fail by its own assertion, not by an error:\n" + said)

    def test_a_copy_that_is_not_valid_python_does_not_count(self):
        with self.assertRaises(SyntaxError):
            compile(REAL.read_text(encoding="utf-8").replace('if not r["check"]:', "if not r[check:"), "changed copy", "exec")


if __name__ == "__main__":
    unittest.main()
