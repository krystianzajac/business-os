"""Each check of the promise script is a safeguard that a named test needs: take the check out of a COPY of the script, and that test must fail.

Run: python3 -I -B -m unittest discover -s tests -p test_keep_every_promise_safeguards.py
"""
import os
import re
import subprocess
import sys
import tempfile
import unittest
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
REAL = ROOT / "recipes" / "keep-every-promise" / "scripts" / "promises.py"
TESTS = ROOT / "tests" / "test_keep_every_promise.py"

# Each row: the check, the exact text it is in the script (once), what it becomes with the check taken out, the test that must then fail.
SAFEGUARDS = [
    ("two writers: the lock", "fcntl.flock(fd, fcntl.LOCK_EX | fcntl.LOCK_NB)", "pass", "test_a_held_lock_refuses_the_second_writer_and_nothing_is_written"),
    ("two writers: write only if unchanged", "if read(path) != raw:", "if False:", "test_a_write_from_a_stale_read_is_refused"),
    ("two writers: read again after a change", "        if append(path, raw, json.dumps(p, ensure_ascii=False)", "        if True or append(path, raw, json.dumps(p, ensure_ascii=False)",
     "test_a_writer_that_ignores_the_lock_loses_nothing_either"),
    ("a clock that goes backwards, on writing", '        if newest and day(p["when"]) < newest:\n', "        if False:\n", "test_a_clock_that_goes_backwards_is_refused_and_reported"),
    ("a line written before the one above it", "(newest and day(p[\"when\"]) < newest)", "False", "test_a_clock_that_goes_backwards_is_refused_and_reported"),
    ("a promise found later is due from the day it was made", "due = a.due or a.look_at or (made + ", "due = a.due or a.look_at or (a.t + ", "test_a_promise_found_later_keeps_the_day_it_was_made_and_is_due_from_that_day"),
    ("made is a real day and not after the line", 'if not day(p["made"]) or day(p["made"]) > day(p["when"]):', "if False:", "test_the_day_it_was_made_is_a_real_day_not_after_today_and_never_changes"),
    ("a closed promise stays closed", 'if prev["status"] != "open":', "if False:", "test_a_closed_promise_stays_closed"),
    ("a new date needs a reason", 'if not visible(p["reason"]):', "if False:",
     "test_the_check_rejects_a_hand_written_new_date_without_reason_or_told"),
    ("a told date needs where the person was told", 'if "told" in (prev["due_kind"], p["due_kind"]) and not visible(p["told"]):', "if False:",
     "test_the_check_rejects_a_hand_written_new_date_without_reason_or_told"),
    ("evidence has the form of a reference", 'not (reference(p["evidence"]) and', 'not (visible(p["evidence"]) and', "test_kept_and_withdrawn_need_evidence_that_is_not_the_promise_itself"),
    ("evidence is not the promise itself", 'p["evidence"].strip() != p["where"].strip()', "True", "test_kept_and_withdrawn_need_evidence_that_is_not_the_promise_itself"),
    ("what was promised never changes", "if any(p[k] != prev[k] for k in FIXED):", "if False:", "test_what_was_promised_never_changes_under_one_id"),
    ("a missing register is an error", "    if not raw:\n", "    if False:\n", "test_a_missing_register_is_an_error_never_silence_and_only_start_creates_one"),
    ("start never overwrites", 'with open(a.reg, "x") as f:', 'with open(a.reg, "w") as f:', "test_a_missing_register_is_an_error_never_silence_and_only_start_creates_one"),
    ("the last number is kept", 'if not why and int(p["id"][4:]) > last:', "if False:", "test_the_last_number_is_kept_so_that_the_highest_entry_can_be_removed"),
    ("two kinds of date at once", "if a.due and a.look_at:", "if False:", "test_both_kinds_of_date_at_once_are_refused"),
    ("no contact details", '"@" in p["to"] or', '"@" in "" or', "test_contact_details_whole_messages_and_unseen_text_are_refused"),
    ("no copy of a whole message", "if any(len(p[k]) > n for k, n in LIMITS.items()):", "if False:", "test_contact_details_whole_messages_and_unseen_text_are_refused"),
    ("a promise past its date is listed", 'if p["status"] == "open" and day(p["due"]) <= t +', 'if False and day(p["due"]) <= t +',
     "test_the_check_lists_what_is_due_or_overdue_and_nothing_else_one_line_each"),
    ("no control character in a field", 'if any(unicodedata.category(c)[0] == "C" for v in p.values() for c in v):', "if False:", "test_a_promise_text_cannot_forge_a_line"),
]


def run_test(script, test):
    """One named test on the given copy of the script. A fault in the copy must show as a failed assertion: an error that stops the run is not a caught fault."""
    return subprocess.run([sys.executable, "-I", "-B", "-m", "unittest", "discover", "-s", str(ROOT / "tests"), "-p", "test_keep_every_promise.py", "-k", test],
                          capture_output=True, text=True, env=dict(os.environ, PROMISES_SCRIPT=str(script)), timeout=300)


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
                compile(changed, "changed copy", "exec")  # a copy that is not valid Python proves nothing
                with tempfile.TemporaryDirectory() as d:
                    copy = Path(d) / "promises.py"
                    copy.write_text(changed, encoding="utf-8")
                    run = run_test(copy, test)
                    said = run.stdout + run.stderr
                    self.assertIn("Ran 1 test", said, test + " did not run")
                    self.assertNotEqual(run.returncode, 0, "with the check taken out, " + test + " still passes")
                    self.assertRegex(said, r"FAILED \(failures=[0-9]+\)", test + " must fail by its own assertion, not by an error:\n" + said)


if __name__ == "__main__":
    unittest.main()
