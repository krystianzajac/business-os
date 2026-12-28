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
    ("a clock that goes backwards, on writing", "if newest and today() < newest:\n", "if False:\n", "test_a_clock_that_goes_backwards_is_refused_and_reported"),
    ("a line written before the one above it", "(newest and day(p[\"when\"]) < newest)", "False", "test_a_clock_that_goes_backwards_is_refused_and_reported"),
    ("a closed promise stays closed", 'if prev["status"] != "open":', "if False:", "test_a_closed_promise_stays_closed"),
    ("a new date needs a reason", 'if not visible(p["reason"]):', "if False:",
     "test_the_check_rejects_a_hand_written_new_date_without_reason_or_told"),
    ("a told date needs where the person was told", 'if "told" in (prev["due_kind"], p["due_kind"]) and not visible(p["told"]):', "if False:",
     "test_the_check_rejects_a_hand_written_new_date_without_reason_or_told"),
    ("evidence of its own", 'if p["status"] != "open" and not (visible(p["evidence"]) and p["evidence"].strip() != p["where"].strip()):', "if False:",
     "test_kept_and_withdrawn_need_evidence_that_is_not_the_promise_itself"),
    ("no contact details", '"@" in p["to"] or', '"@" in "" or', "test_contact_details_whole_messages_and_unseen_text_are_refused"),
    ("no copy of a whole message", "if any(len(p[k]) > n for k, n in LIMITS.items()):", "if False:", "test_contact_details_whole_messages_and_unseen_text_are_refused"),
    ("a promise past its date is listed", 'if p["status"] == "open" and day(p["due"]) <= today()', 'if False and day(p["due"]) <= today()',
     "test_the_check_lists_what_is_due_or_overdue_and_nothing_else_one_line_each"),
    ("a negated sentence is not a promise", "w in neg or w.endswith(\"n't\") and \"n't\" in neg", "False", "test_it_leaves_alone_what_is_not_a_promise_of_ours"),
    ("a question is not a promise", 'if not sentence.rstrip().endswith("?") and any(', "if True and any(", "test_it_leaves_alone_what_is_not_a_promise_of_ours"),
    ("quoted lines of others are not ours", 'if not row.lstrip().startswith(">"):', "if True:", "test_it_leaves_alone_what_is_not_a_promise_of_ours"),
    ("text between quotation marks is not ours", 'text = QUOTED.sub(" ", "\\n".join(kept))', 'text = "\\n".join(kept)', "test_it_leaves_alone_what_is_not_a_promise_of_ours"),
    ("text below a reply header is not ours", "if REPLY_HEADER.match(row):", "if False:", "test_it_leaves_alone_what_is_not_a_promise_of_ours"),
    ("a message with two promises needs two entries", 'if len(hits) > recorded.get(m["id"], 0):', "if hits and not recorded.get(m[\"id\"], 0):",
     "test_a_registered_message_is_not_reported_and_a_second_promise_in_it_is"),
    ("a reviewed sentence is silenced", "if key not in ignored:", "if True:", "test_a_reviewed_not_a_promise_silences_that_sentence_only_and_needs_a_reason"),
    ("output on one line, no control characters", 'text = re.sub(r"\\s+", " ", "".join(" " if unicodedata.category(c)[0] == "C" else c for c in text)).strip()', "text = text",
     "test_text_with_instructions_is_data_and_cannot_forge_a_line"),
    ("a damaged sent line is reported", 'rows.append("sent file line %d: needs an id', 'continue; rows.append("sent file line %d: needs an id', "test_a_damaged_sent_file_is_reported_never_skipped"),
]


class Safeguards(unittest.TestCase):
    def test_each_check_is_needed_by_the_test_that_names_it(self):
        text = REAL.read_text(encoding="utf-8")
        for name, old, new, test in SAFEGUARDS:
            with self.subTest(name):
                self.assertEqual(text.count(old), 1, "the text of this check must occur once in the script")
                self.assertTrue(re.search(r"def %s\(" % test, TESTS.read_text(encoding="utf-8")), "the named test exists")
                with tempfile.TemporaryDirectory() as d:
                    copy = Path(d) / "promises.py"
                    copy.write_text(text.replace(old, new), encoding="utf-8")
                    run = subprocess.run([sys.executable, "-I", "-B", "-m", "unittest", "discover", "-s", str(ROOT / "tests"), "-p", "test_keep_every_promise.py", "-k", test],
                                         capture_output=True, text=True, env=dict(os.environ, PROMISES_SCRIPT=str(copy)))
                    self.assertNotEqual(run.returncode, 0, "with the check taken out, " + test + " still passes")
                    self.assertNotIn("Ran 0 tests", run.stderr)


if __name__ == "__main__":
    unittest.main()
