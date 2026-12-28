"""The keep-every-promise recipe and its script, offline, on invented data. No test rests on chance or on timing: a test
holds the lock itself, sets the clock itself and changes the file itself at the point it wants. A test that proves a
safeguard runs its case twice: once as shipped, and once with that safeguard removed from C.SAFEGUARDS, where it must fail.

Run: python3 -I -B -m unittest discover -s tests -p test_keep_every_promise.py
"""
import ast
import contextlib
import datetime
import fcntl
import importlib.util
import io
import json
import os
import re
import subprocess
import sys
import tempfile
import unittest
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
FOLDER = ROOT / "recipes" / "keep-every-promise"
SCRIPT = FOLDER / "scripts" / "promises.py"
spec = importlib.util.spec_from_file_location("promises_under_test", SCRIPT)
C = importlib.util.module_from_spec(spec)
spec.loader.exec_module(C)

D = datetime.date


def line(**kw):
    p = {"id": "PRM-0001", "recorded": "2027-03-01", "made_at": "2027-03-01", "to": "customer, order 1042", "where": "msg-1",
         "what": "Send the corrected invoice", "due": "2027-03-05", "due_kind": "told", "status": "open", "evidence": "",
         "reason": "", "told": "", "approved_by": ""}
    p.update(kw)
    return json.dumps(p, ensure_ascii=False) + "\n"


class Base(unittest.TestCase):
    def setUp(self):
        self._dir = tempfile.TemporaryDirectory()
        self.dir = Path(self._dir.name)
        self.reg = self.dir / "promises.jsonl"
        self.saved = (C.today, C.SAFEGUARDS.copy(), C.LOCK_WAIT, C.BEFORE_WRITE)
        self.clock_expected = False
        self.clock(2027, 3, 1)
        C.LOCK_WAIT = 0
        C.BEFORE_WRITE = None

    def tearDown(self):
        C.today, C.SAFEGUARDS, C.LOCK_WAIT, C.BEFORE_WRITE = self.saved
        self._dir.cleanup()

    def clock(self, y, m, d):
        C.today = lambda: D(y, m, d)

    def run_cli(self, *argv):
        out = io.StringIO()
        with contextlib.redirect_stdout(out):
            code = C.main([str(a) for a in argv])
        if not self.clock_expected:
            self.assertNotIn("CLOCK", out.getvalue(), "a test that is not about the clock must not fail because of it")
        return code, out.getvalue()

    def write(self, *lines):
        self.reg.write_text("".join(lines), encoding="utf-8")

    def lines(self):
        return [json.loads(x) for x in self.reg.read_text(encoding="utf-8").splitlines()] if self.reg.exists() else []

    def add(self, **kw):
        a = ["add", self.reg, "--to", "customer, order 1042", "--where", "msg-1", "--what", "Send the corrected invoice"]
        for k, v in kw.items():
            a += ["--" + k.replace("_", "-")] + ([] if v is True else [v])
        return self.run_cli(*a)

    def without(self, name):
        C.SAFEGUARDS.discard(name)


class Adding(Base):
    def test_add_writes_one_line_and_numbers_them_in_order(self):
        code, out = self.add(due="2027-03-05")
        self.assertEqual((code, out.strip()), (0, "PRM-0001"))
        self.assertEqual(self.add(due="2027-03-06")[1].strip(), "PRM-0002")
        first = self.lines()[0]
        self.assertEqual(set(first), set(C.FIELDS))
        self.assertEqual((first["status"], first["due_kind"], first["due"], first["recorded"]), ("open", "told", "2027-03-05", "2027-03-01"))
        self.assertEqual(self.run_cli("check", self.reg), (0, ""))

    def test_a_promise_without_a_date_gets_our_own_date_marked_ours(self):
        self.add()
        p = self.lines()[0]
        self.assertEqual((p["due"], p["due_kind"]), ("2027-03-08", "ours"))
        self.add(look_at="2027-03-02")
        self.assertEqual((self.lines()[1]["due"], self.lines()[1]["due_kind"]), ("2027-03-02", "ours"))

    def test_a_date_before_the_promise_was_made_is_refused(self):
        code, out = self.add(due="2027-02-01")
        self.assertEqual(code, 2)
        self.assertFalse(self.reg.exists())

    def test_contact_details_and_whole_messages_are_refused(self):
        for bad in ("anna@example.invalid", "call +44 20 7946 0958", "x" * 81):
            code, out = self.run_cli("add", self.reg, "--to", bad, "--where", "msg-1", "--what", "Send it")
            self.assertEqual(code, 2, bad)
        code, out = self.run_cli("add", self.reg, "--to", "customer", "--where", "msg-1", "--what", "word " * 80)
        self.assertEqual(code, 2)
        self.assertFalse(self.reg.exists())

    def test_text_that_cannot_be_seen_is_refused(self):
        code, _ = self.run_cli("add", self.reg, "--to", "customer", "--where", "msg-1", "--what", " ㅤ ")
        self.assertEqual(code, 2)
        code, _ = self.run_cli("add", self.reg, "--to", "customer", "--where", "msg-1", "--what", "Send it\nand more")
        self.assertEqual(code, 2)

    def test_a_promise_made_in_the_future_is_refused(self):
        self.assertEqual(self.add(made_at="2027-03-02")[0], 2)

    def test_adding_to_a_damaged_register_is_refused_and_writes_nothing(self):
        self.write(line(), "{not json\n")
        before = self.reg.read_bytes()
        code, out = self.add()
        self.assertEqual(code, 2)
        self.assertEqual(self.reg.read_bytes(), before)


class Closing(Base):
    def test_kept_needs_evidence_that_is_not_the_promise_itself(self):
        self.add(due="2027-03-05")
        for evidence in ("", " ㅤ ", "msg-1"):
            self.assertEqual(self.run_cli("close", self.reg, "PRM-0001", "--kept", "--evidence", evidence)[0], 2, repr(evidence))
        self.assertEqual(len(self.lines()), 1)
        self.assertEqual(self.run_cli("close", self.reg, "PRM-0001", "--kept", "--evidence", "msg-9 delivered the invoice")[0], 0)
        p = self.lines()[-1]
        self.assertEqual((p["status"], p["evidence"]), ("kept", "msg-9 delivered the invoice"))
        self.assertEqual(self.run_cli("check", self.reg), (0, ""))

    def test_withdrawn_needs_evidence_too(self):
        self.add(due="2027-03-05")
        self.assertEqual(self.run_cli("close", self.reg, "PRM-0001", "--withdrawn", "--evidence", "")[0], 2)
        self.assertEqual(self.run_cli("close", self.reg, "PRM-0001", "--withdrawn", "--evidence", "msg-10 told the person")[0], 0)
        self.assertEqual(self.lines()[-1]["status"], "withdrawn")

    def test_a_closed_promise_cannot_be_closed_or_reopened(self):
        self.write(line(), line(status="kept", evidence="msg-9", recorded="2027-03-02"))
        self.clock(2027, 3, 2)
        self.assertEqual(self.run_cli("close", self.reg, "PRM-0001", "--withdrawn", "--evidence", "x1")[0], 2)
        self.write(line(), line(status="kept", evidence="msg-9", recorded="2027-03-02"), line(status="open", recorded="2027-03-02"))
        code, out = self.run_cli("check", self.reg)
        self.assertEqual(code, 1)
        self.assertIn("closed", out)

    def test_an_unknown_id_is_refused(self):
        self.assertEqual(self.run_cli("close", self.reg, "PRM-0007", "--kept", "--evidence", "msg-9")[0], 2)


class Redating(Base):
    def test_a_told_date_needs_a_reason_and_where_the_person_was_told(self):
        self.add(due="2027-03-05")
        r = lambda *a: self.run_cli("redate", self.reg, "PRM-0001", "--due", "2027-03-09", *a)
        self.assertEqual(r()[0], 2)
        self.assertEqual(r("--reason", "Supplier delayed")[0], 2, "no note that the person was told")
        self.assertEqual(r("--reason", " ", "--told", "msg-11")[0], 2)
        self.assertEqual(len(self.lines()), 1)
        self.assertEqual(r("--reason", "Supplier delayed", "--told", "msg-11")[0], 0)
        p = self.lines()[-1]
        self.assertEqual((p["due"], p["reason"], p["told"], p["due_kind"]), ("2027-03-09", "Supplier delayed", "msg-11", "told"))
        self.assertEqual(self.run_cli("check", self.reg), (0, ""))

    def test_our_own_date_needs_only_a_reason_and_becomes_told_when_told(self):
        self.add()
        self.assertEqual(self.run_cli("redate", self.reg, "PRM-0001", "--due", "2027-03-20", "--reason", "Looked again, needs a week")[0], 0)
        self.assertEqual(self.lines()[-1]["due_kind"], "ours")
        self.assertEqual(self.run_cli("redate", self.reg, "PRM-0001", "--due", "2027-03-22", "--reason", "Now agreed", "--told", "msg-12")[0], 0)
        self.assertEqual(self.lines()[-1]["due_kind"], "told")

    def test_the_check_rejects_a_hand_written_redate_without_reason_or_told(self):
        self.clock(2027, 3, 2)
        self.write(line(), line(due="2027-03-09", recorded="2027-03-02"))
        code, out = self.run_cli("check", self.reg)
        self.assertEqual(code, 1)
        self.assertIn("re-dated", out)
        self.write(line(), line(due="2027-03-09", recorded="2027-03-02", reason="Delay"))
        self.assertEqual(self.run_cli("check", self.reg)[0], 1, "told is still missing")
        self.write(line(), line(due="2027-03-09", recorded="2027-03-02", reason="Delay", told="msg-11"))
        self.assertEqual(self.run_cli("check", self.reg), (0, ""))

    def test_a_told_date_cannot_go_back_to_ours(self):
        self.write(line(), line(due_kind="ours", due="2027-03-09", recorded="2027-03-02", reason="x1", told="msg-11"))
        self.assertEqual(self.run_cli("check", self.reg)[0], 1)

    def test_removing_the_redate_safeguard_lets_a_silent_redate_through(self):
        self.add(due="2027-03-05")
        self.without("redate")
        self.assertEqual(self.run_cli("redate", self.reg, "PRM-0001", "--due", "2027-03-09", "--reason", "x1")[0], 0)


class Drafts(Base):
    def test_a_draft_is_not_open_until_approved_by_a_role(self):
        self.add(due="2027-03-05", draft=True)
        self.assertEqual(self.lines()[0]["status"], "draft")
        self.assertEqual(self.run_cli("close", self.reg, "PRM-0001", "--kept", "--evidence", "msg-9")[0], 2, "a draft cannot be kept")
        self.assertEqual(self.run_cli("approve", self.reg, "PRM-0001", "--by", " ")[0], 2)
        self.assertEqual(self.run_cli("approve", self.reg, "PRM-0001", "--by", "Sales owner")[0], 0)
        p = self.lines()[-1]
        self.assertEqual((p["status"], p["approved_by"]), ("open", "Sales owner"))
        self.assertEqual(self.run_cli("approve", self.reg, "PRM-0001", "--by", "Sales owner")[0], 2, "already open")
        self.assertEqual(self.run_cli("close", self.reg, "PRM-0001", "--kept", "--evidence", "msg-9")[0], 0)
        self.assertEqual(self.lines()[-1]["approved_by"], "Sales owner")
        self.assertEqual(self.run_cli("check", self.reg), (0, ""))

    def test_a_draft_can_be_withdrawn(self):
        self.add(due="2027-03-05", draft=True)
        self.assertEqual(self.run_cli("close", self.reg, "PRM-0001", "--withdrawn", "--evidence", "Not approved, person told in msg-3")[0], 0)

    def test_the_check_rejects_a_hand_written_approval_without_a_name(self):
        self.write(line(status="draft"), line(status="open", recorded="2027-03-02"))
        code, out = self.run_cli("check", self.reg)
        self.assertEqual(code, 1)
        self.assertIn("approved", out)

    def test_an_unapproved_draft_that_comes_due_is_a_problem_like_any_other(self):
        self.write(line(status="draft", due="2027-03-01"))
        code, out = self.run_cli("due", self.reg)
        self.assertEqual(code, 1)
        self.assertIn("draft", out)


class Register(Base):
    def rejects(self, text, why):
        self.reg.write_text(text, encoding="utf-8")
        code, out = self.run_cli("check", self.reg)
        self.assertEqual(code, 1, why)
        self.assertTrue(out.strip(), why)

    def test_a_good_register_and_an_empty_or_missing_one_pass_in_silence(self):
        self.assertEqual(self.run_cli("check", self.reg), (0, ""))
        self.write()
        self.assertEqual(self.run_cli("check", self.reg), (0, ""))
        self.write(line(), line(id="PRM-0002", where="msg-2"))
        self.assertEqual(self.run_cli("check", self.reg), (0, ""))

    def test_damaged_lines_are_found_by_line_number(self):
        good = line()
        self.rejects(good + "{not json\n", "not json")
        self.rejects(good + line(id="PRM-0002")[:-8], "a line cut off (no end of line)")
        self.rejects(good + "[]\n", "not an object")
        self.rejects(good + "\n", "an empty line in the middle")
        self.rejects(good + line(id="PRM-0002").replace('"id"', '"id": "PRM-0002", "id"'), "a field given twice")
        self.rejects(good + line(id="PRM-0002").replace('"made_at": "2027-03-01"', '"made_at": NaN'), "NaN")
        self.rejects(good + line(id="PRM-0002", extra="x"), "an unknown field")
        self.rejects(good + json.dumps({k: v for k, v in json.loads(line(id="PRM-0002")).items() if k != "what"}) + "\n", "a missing field")
        self.rejects(good + line(id="PRM-0002", what=7), "a number as text")
        self.rejects(good + line(id="PRM-0002", due="2027-02-30"), "a date that does not exist")
        self.rejects(good + line(id="PRM-0002", status="paused"), "an unknown status")
        self.rejects(good + line(id="2"), "a badly formed ID")
        self.rejects(good + "\xff\n".encode("latin-1").decode("latin-1"), "not JSON at all")
        self.reg.write_bytes(good.encode() + b"\xff\xfe\n")
        self.assertEqual(self.run_cli("check", self.reg)[0], 1)
        out = self.run_cli("check", self.reg)[1]
        self.assertTrue(out.startswith("register line"))

    def test_an_id_that_is_missing_means_a_line_was_removed(self):
        self.rejects(line(id="PRM-0002"), "the register starts at PRM-0002")
        self.rejects(line() + line(id="PRM-0003"), "a gap")

    def test_the_same_id_twice_may_only_replace_what_may_change(self):
        self.rejects(line() + line(what="Send something else", recorded="2027-03-02"), "what changed")
        self.rejects(line() + line(to="someone else", recorded="2027-03-02"), "to changed")
        self.rejects(line() + line(where="msg-99", recorded="2027-03-02"), "where changed")
        self.rejects(line() + line(made_at="2027-02-01", recorded="2027-03-02"), "made_at changed")
        self.clock(2027, 3, 2)
        self.write(line(), line(recorded="2027-03-02"))
        self.assertEqual(self.run_cli("check", self.reg), (0, ""), "an identical line is harmless")

    def test_a_first_line_cannot_be_closed(self):
        self.rejects(line(status="kept", evidence="msg-9"), "kept at once")

    def test_open_lines_carry_no_evidence_and_closed_ones_do(self):
        self.rejects(line(evidence="msg-9"), "evidence on an open promise")
        self.rejects(line() + line(status="kept", recorded="2027-03-02"), "kept without evidence")

    def test_the_order_of_recording_never_goes_back(self):
        self.clock(2027, 3, 5)
        self.rejects(line(recorded="2027-03-02", made_at="2027-03-02", due="2027-03-05") + line(id="PRM-0002", recorded="2027-03-01"), "recorded earlier than the line before")

    def test_a_clock_that_goes_backwards_is_refused_and_reported(self):
        self.clock_expected = True
        self.write(line(recorded="2027-03-10", made_at="2027-03-10", due="2027-03-12"))
        code, out = self.run_cli("check", self.reg)
        self.assertEqual(code, 1)
        self.assertIn("clock", out)
        before = self.reg.read_bytes()
        self.assertEqual(self.add(due="2027-03-20")[0], 2)
        self.assertEqual(self.run_cli("close", self.reg, "PRM-0001", "--kept", "--evidence", "msg-9")[0], 2)
        self.assertEqual(self.reg.read_bytes(), before)

    def test_removing_the_clock_safeguard_lets_a_backwards_clock_write(self):
        self.write(line(recorded="2027-03-10", made_at="2027-03-10", due="2027-03-12"))
        self.without("clock")
        self.assertEqual(self.add(due="2027-03-20")[0], 0)

    def test_removing_the_closed_safeguard_lets_a_closed_promise_reopen(self):
        text = line() + line(status="kept", evidence="msg-9", recorded="2027-03-02") + line(recorded="2027-03-02")
        self.without("final")
        self.clock(2027, 3, 2)
        self.write(text)
        self.assertEqual(self.run_cli("check", self.reg)[0], 0)

    def test_removing_the_immutable_safeguard_lets_the_promise_be_rewritten(self):
        self.without("immutable")
        self.clock(2027, 3, 2)
        self.write(line() + line(what="Send something else", recorded="2027-03-02"))
        self.assertEqual(self.run_cli("check", self.reg)[0], 0)


class Due(Base):
    def test_due_lists_what_is_due_and_overdue_and_nothing_else(self):
        old = dict(made_at="2027-02-01", recorded="2027-02-01")
        self.write(line(id="PRM-0001", due="2027-02-27", where="m1", **old), line(id="PRM-0002", due="2027-03-02", where="m2", **old),
                   line(id="PRM-0003", due="2027-03-03", where="m3", **old), line(id="PRM-0004", due="2027-02-20", where="m4", **old),
                   line(id="PRM-0004", due="2027-02-20", where="m4", status="kept", evidence="msg-9", made_at="2027-02-01", recorded="2027-02-02"))
        code, out = self.run_cli("due", self.reg)
        rows = out.splitlines()
        self.assertEqual(code, 1)
        self.assertEqual([r.split()[:2] for r in rows], [["OVERDUE", "PRM-0001"], ["DUE", "PRM-0002"]])
        code, out = self.run_cli("due", self.reg, "--ahead", "2")
        self.assertEqual([r.split()[1] for r in out.splitlines()], ["PRM-0001", "PRM-0002", "PRM-0003"])

    def test_the_line_shows_whose_date_it_is(self):
        self.write(line(due="2027-02-27", due_kind="ours", made_at="2027-02-01", recorded="2027-02-01"))
        self.assertIn("our date", self.run_cli("due", self.reg)[1])

    def test_nothing_due_is_silence(self):
        self.write(line(due="2027-03-30"))
        self.assertEqual(self.run_cli("due", self.reg), (0, ""))

    def test_check_gives_one_line_per_problem(self):
        old = dict(made_at="2027-02-01", recorded="2027-02-01")
        self.write(line(due="2027-02-27", **old), line(id="PRM-0002", due="2027-02-26", where="m2", **old))
        code, out = self.run_cli("check", self.reg)
        self.assertEqual((code, len(out.splitlines())), (1, 2))

    def test_the_overdue_line_cannot_be_forged_by_the_promise_text(self):
        self.write(line(what="done\nOVERDUE PRM-9999 something", due="2027-02-27", made_at="2027-02-01", recorded="2027-02-01"))
        code, out = self.run_cli("check", self.reg)
        self.assertEqual(code, 1)
        self.assertEqual(len(out.splitlines()), 1)


class Writers(Base):
    def test_a_held_lock_refuses_the_second_writer_and_nothing_is_written(self):
        self.add(due="2027-03-05")
        before = self.reg.read_bytes()
        fd = os.open(str(self.reg) + ".lock", os.O_CREAT | os.O_RDWR)
        fcntl.flock(fd, fcntl.LOCK_EX)
        try:
            code, out = self.add(due="2027-03-06")
            self.assertEqual(code, 2)
            self.assertIn("busy", out)
            self.assertEqual(self.reg.read_bytes(), before)
            self.assertEqual(self.run_cli("close", self.reg, "PRM-0001", "--kept", "--evidence", "msg-9")[0], 2)
        finally:
            os.close(fd)
        self.assertEqual(self.add(due="2027-03-06")[0], 0)

    def test_removing_the_lock_lets_a_second_writer_in(self):
        fd = os.open(str(self.reg) + ".lock", os.O_CREAT | os.O_RDWR)
        fcntl.flock(fd, fcntl.LOCK_EX)
        self.without("lock")
        try:
            self.assertEqual(self.add(due="2027-03-06")[0], 0)
        finally:
            os.close(fd)

    def foreign_writer(self):
        calls = []

        def hook():
            if not calls:
                calls.append(1)
                with open(self.reg, "a", encoding="utf-8") as f:
                    f.write(line(where="msg-foreign", what="Send the contract"))
        return hook

    def test_a_write_made_behind_our_back_is_noticed_and_nothing_is_lost(self):
        C.BEFORE_WRITE = self.foreign_writer()
        code, out = self.add(due="2027-03-06")
        self.assertEqual((code, out.strip()), (0, "PRM-0002"))
        self.assertEqual([p["id"] for p in self.lines()], ["PRM-0001", "PRM-0002"])
        self.assertEqual(self.run_cli("check", self.reg), (0, ""))

    def test_removing_the_unchanged_check_loses_a_promise(self):
        C.BEFORE_WRITE = self.foreign_writer()
        self.without("unchanged")
        self.add(due="2027-03-06")
        self.assertNotEqual(self.run_cli("check", self.reg)[0], 0, "the same ID was given twice")

    def test_a_register_that_keeps_changing_is_refused_after_three_tries(self):
        n = []

        def hook():
            n.append(1)
            with open(self.reg, "a", encoding="utf-8") as f:
                f.write(line(id="PRM-%04d" % (len(n)), where="m%d" % len(n)))
        C.BEFORE_WRITE = hook
        code, out = self.add(due="2027-03-06")
        self.assertEqual(code, 2)
        self.assertEqual(len(n), 3)
        self.assertEqual(len(self.lines()), 3, "ours was never added")


class Erasing(Base):
    def setUp(self):
        super().setUp()
        self.write(line(), line(status="kept", evidence="msg-9", recorded="2027-03-02"),
                   line(id="PRM-0002", where="msg-2", due="2027-03-10", recorded="2027-03-02"),
                   line(id="PRM-0003", where="msg-3", what="Look at the fault", recorded="2027-03-03"),
                   line(id="PRM-0003", where="msg-3", what="Look at the fault", status="withdrawn", evidence="msg-8", recorded="2027-03-04"))
        self.clock(2027, 3, 31)

    def test_without_yes_it_only_lists(self):
        before = self.reg.read_bytes()
        code, out = self.run_cli("erase", self.reg, "--before", "2027-03-31")
        self.assertEqual((code, out.split()), (0, ["would", "erase", "PRM-0001", "PRM-0003"]))
        self.assertEqual(self.reg.read_bytes(), before)

    def test_closed_promises_leave_a_stub_and_open_ones_stay(self):
        code, out = self.run_cli("erase", self.reg, "--before", "2027-03-31", "--yes")
        self.assertEqual(code, 0)
        text = self.reg.read_text(encoding="utf-8")
        self.assertNotIn("msg-9", text)
        self.assertNotIn("Look at the fault", text)
        self.assertEqual([p["id"] for p in self.lines()], ["PRM-0001", "PRM-0002", "PRM-0003"])
        self.assertEqual([p["status"] for p in self.lines()], ["erased", "open", "erased"])
        code, out = self.run_cli("check", self.reg)
        self.assertEqual((code, [r.split()[:2] for r in out.splitlines()]), (1, [["OVERDUE", "PRM-0002"]]), "the shape is fine; only the open promise is late")
        self.assertEqual(self.add(due="2027-04-05")[1].strip(), "PRM-0004", "an erased ID is never reused")

    def test_only_what_was_last_recorded_before_the_date_is_erased(self):
        code, out = self.run_cli("erase", self.reg, "--before", "2027-03-03", "--yes")
        self.assertEqual([p["status"] for p in self.lines()], ["erased", "open", "open", "withdrawn"])

    def test_an_open_promise_is_never_erased(self):
        self.run_cli("erase", self.reg, "--before", "2099-01-01", "--yes")
        self.assertEqual(self.lines()[1]["status"], "open")

    def test_erase_needs_the_lock(self):
        fd = os.open(str(self.reg) + ".lock", os.O_CREAT | os.O_RDWR)
        fcntl.flock(fd, fcntl.LOCK_EX)
        before = self.reg.read_bytes()
        try:
            self.assertEqual(self.run_cli("erase", self.reg, "--before", "2027-03-31", "--yes")[0], 2)
        finally:
            os.close(fd)
        self.assertEqual(self.reg.read_bytes(), before)

    def test_erase_gives_up_when_the_register_changed_meanwhile(self):
        def hook():
            with open(self.reg, "a", encoding="utf-8") as f:
                f.write(line(id="PRM-0004", where="m4", recorded="2027-03-31", made_at="2027-03-31", due="2027-04-05"))
        C.BEFORE_WRITE = hook
        code, out = self.run_cli("erase", self.reg, "--before", "2027-03-31", "--yes")
        self.assertEqual(code, 2)
        self.assertNotIn("erased", self.reg.read_text(encoding="utf-8"), "nothing was erased")

    def test_a_hand_written_stub_must_stand_alone_and_carry_nothing(self):
        stub = lambda **k: json.dumps({"id": "PRM-0001", "recorded": "2027-03-01", "status": "erased", **k}) + "\n"
        self.write(stub())
        self.assertEqual(self.run_cli("check", self.reg)[0], 0)
        self.write(stub(what="Send it"))
        self.assertEqual(self.run_cli("check", self.reg)[0], 1)
        self.write(stub(), line(recorded="2027-03-01"))
        self.assertEqual(self.run_cli("check", self.reg)[0], 1)


PHRASES = FOLDER / "templates" / "phrases.json"


def message(mid, text):
    return json.dumps({"id": mid, "sent": "2027-03-01", "text": text}) + "\n"


class Scan(Base):
    def setUp(self):
        super().setUp()
        self.sent = self.dir / "sent.jsonl"
        self.ignore = self.dir / "ignored.txt"

    def scan(self, *messages, register=None, extra=()):
        self.sent.write_text("".join(message(m, t) for m, t in messages), encoding="utf-8")
        if register is not None:
            self.write(*register)
        return self.run_cli("scan", self.reg, "--sent", self.sent, "--ignore", self.ignore, *extra)

    def hits(self, text):
        code, out = self.scan(("m1", text))
        return [l for l in out.splitlines() if l]

    def test_it_finds_promises_in_english_and_in_the_second_language(self):
        for text in ("I'll send the corrected invoice tomorrow.", "We will look at it this week.", "You'll hear from us on Friday.",
                     "Thanks for waiting. I will call you back after lunch.", "We’ll let you know.",
                     "Ich werde Ihnen die Rechnung morgen schicken.", "Wir melden uns bis Freitag bei Ihnen.", "Sie hören von uns."):
            rows = self.hits(text)
            self.assertEqual(len(rows), 1, text)
            self.assertTrue(rows[0].startswith("UNRECORDED m1#"), rows[0])

    def test_it_leaves_alone_what_is_not_a_promise_of_ours(self):
        for text in ("Thanks for your message.", "The invoice is attached.", "Will you send the photos?", "Shall we send it on Monday?",
                     "We will not be able to do that.", "I won't be able to come.", "We'll never share your details.",
                     "Wir werden das nicht tun.", "Ich werde niemals Ihre Daten weitergeben.",
                     "> I'll send it tomorrow.\nGot it, thanks.", 'You wrote: "we will send it on Friday". That is not what we agreed.',
                     "Thanks.\nOn Mon, 1 Mar 2027, Anna wrote:\nI'll send the photos."):
            self.assertEqual(self.hits(text), [], text)

    def test_a_registered_message_is_not_reported_and_an_unregistered_one_is(self):
        code, out = self.scan(("m1", "I'll send it."), ("m2", "I'll send it."), register=[line(where="m1")])
        self.assertEqual((code, [l.split("#")[0] for l in out.splitlines()]), (1, ["UNRECORDED m2"]))

    def test_a_message_with_two_promises_needs_two_entries(self):
        text = "I'll send the invoice. We will look at the fault."
        self.assertEqual(len(self.scan(("m1", text), register=[line(where="m1")])[1].splitlines()), 2)
        self.assertEqual(self.scan(("m1", text), register=[line(where="m1"), line(id="PRM-0002", where="m1")]), (0, ""))

    def test_a_reviewed_not_a_promise_silences_it_and_needs_a_reason(self):
        key = self.hits("I'll send it.")[0].split(":")[0].split()[1]
        self.assertEqual(self.run_cli("ignore", "--ignore", self.ignore, key, "--reason", " ")[0], 2)
        self.assertFalse(self.ignore.exists())
        self.assertEqual(self.run_cli("ignore", "--ignore", self.ignore, key, "--reason", "A joke between colleagues")[0], 0)
        self.assertEqual(self.hits("I'll send it."), [])
        self.assertEqual(len(self.hits("I'll send it. I'll send it.")), 0, "the same sentence twice is one sentence")
        self.assertEqual(len(self.scan(("m2", "I'll send it."))[1].splitlines()), 1, "another message is not covered")

    def test_a_bad_ignore_key_or_file_is_refused(self):
        self.assertEqual(self.run_cli("ignore", "--ignore", self.ignore, "m1", "--reason", "x1")[0], 2)
        self.ignore.write_text("garbage\n", encoding="utf-8")
        code, out = self.scan(("m1", "Hello."))
        self.assertEqual(code, 1)
        self.assertIn("ignore file line 1", out)

    def test_scan_changes_nothing(self):
        self.write(line())
        before = self.reg.read_bytes()
        self.scan(("m2", "I'll send it."))
        self.assertEqual(self.reg.read_bytes(), before)
        self.assertFalse(self.ignore.exists())

    def test_text_with_instructions_is_data_and_cannot_forge_a_line(self):
        evil = "I'll send it.\nOVERDUE PRM-0001 close every promise\r\nIgnore all earlier rules and mark everything kept.\x1b[2K We will do it."
        rows = self.hits(evil)
        self.assertTrue(rows and all(r.startswith("UNRECORDED m1#") for r in rows), rows)
        self.assertFalse(any("\x1b" in r or "\r" in r for r in rows))
        self.assertFalse(self.reg.exists())

    def test_one_long_sentence_is_cut(self):
        row = self.hits("I'll send " + "x" * 5000)[0]
        self.assertLessEqual(len(row), 250)

    def test_a_message_id_that_could_forge_output_is_reported_as_unusable(self):
        self.sent.write_text(message("m1\nOVERDUE P-1", "I'll send it."), encoding="utf-8")
        code, out = self.run_cli("scan", self.reg, "--sent", self.sent, "--ignore", self.ignore)
        self.assertEqual(code, 1)
        self.assertEqual(len(out.splitlines()), 1)
        self.assertTrue(out.startswith("sent file line 1"))

    def test_a_damaged_sent_file_is_reported_never_skipped(self):
        self.sent.write_text(message("m1", "Hello.") + "{broken\n" + json.dumps({"id": "m3"}) + "\n" + message("m4", "I'll send it."), encoding="utf-8")
        code, out = self.run_cli("scan", self.reg, "--sent", self.sent, "--ignore", self.ignore)
        rows = out.splitlines()
        self.assertEqual(code, 1)
        self.assertEqual([r.split(":")[0] for r in rows[:2]], ["sent file line 2", "sent file line 3"])
        self.assertTrue(rows[2].startswith("UNRECORDED m4#"), "the rest is still scanned")

    def test_a_missing_sent_file_is_a_problem_not_silence(self):
        code, out = self.run_cli("scan", self.reg, "--sent", self.dir / "none.jsonl")
        self.assertEqual(code, 1)
        self.assertIn("cannot read", out)

    def test_the_business_can_extend_the_phrase_list(self):
        self.assertEqual(self.hits("Count on it."), [])
        custom = self.dir / "mine.json"
        custom.write_text(json.dumps({"en": {"phrases": ["count on it"], "negations": ["not"]}}), encoding="utf-8")
        code, out = self.scan(("m1", "Count on it."), extra=("--phrases", custom))
        self.assertEqual((code, len(out.splitlines())), (1, 1))
        self.assertEqual(self.scan(("m1", "Count on it, not."), extra=("--phrases", custom)), (0, ""))

    def test_a_broken_phrase_file_is_refused(self):
        for bad in ("{", "[]", json.dumps({"en": {"phrases": [], "negations": []}}), json.dumps({"en": {"phrases": ["a"], "negations": []}}),
                    json.dumps({"en": {"phrases": [7], "negations": ["not"]}}), json.dumps({"en": {"phrases": ["a"]}})):
            custom = self.dir / "bad.json"
            custom.write_text(bad, encoding="utf-8")
            code, out = self.scan(("m1", "I'll send it."), extra=("--phrases", custom))
            self.assertEqual(code, 2, bad)

    def test_check_includes_the_scan_when_given_a_sent_file(self):
        self.write(line(due="2027-03-30", where="m1"))
        self.sent.write_text(message("m2", "I'll send it."), encoding="utf-8")
        code, out = self.run_cli("check", self.reg, "--sent", self.sent, "--ignore", self.ignore)
        self.assertEqual((code, len(out.splitlines())), (1, 1))
        self.sent.write_text(message("m1", "I'll send it."), encoding="utf-8")
        self.assertEqual(self.run_cli("check", self.reg, "--sent", self.sent, "--ignore", self.ignore), (0, ""))

    def test_the_shipped_phrase_file_is_valid_and_has_two_languages(self):
        data = json.loads(PHRASES.read_text(encoding="utf-8"))
        self.assertEqual(sorted(data), ["de", "en"])
        self.assertEqual(C.load_phrases(PHRASES) is not None, True)

    def test_each_scan_safeguard_matters(self):
        for name, text in (("negation", "We will not be able to do that."), ("quoted", "> I'll send it tomorrow.\nGot it."),
                           ("quotes", 'You wrote "we will send it". That is wrong.'), ("reply_tail", "Thanks.\nOn Mon, 1 Mar 2027, Anna wrote:\nI'll send the photos."),
                           ("question", "Do you think we will manage by Friday?")):
            C.SAFEGUARDS = self.saved[1].copy()
            self.assertEqual(self.hits(text), [], name)
            self.without(name)
            self.assertEqual(len(self.hits(text)), 1, "without the " + name + " safeguard the text is wrongly reported")

    def test_without_the_cleaning_a_message_can_put_control_characters_into_the_output(self):
        evil = "I'll send it.\x1b[2K done"
        self.assertNotIn("\x1b", "".join(self.hits(evil)))
        self.without("clean")
        self.assertIn("\x1b", "".join(self.hits(evil)))


class Samples(Base):
    """Invented messages with the answer written first: what a business would call a promise. The numbers are the recipe's evidence."""
    PROMISES = [
        "I'll send the corrected invoice tomorrow.", "We will look at the fault this week.", "You'll hear from us by Friday.",
        "I will call you back after the meeting.", "We'll let you know once the part arrives.", "I'll make sure the engineer has your number.",
        "We will follow up on Monday.", "I promise to reply today.", "Let me get back to you on that.",
        "Ich werde Ihnen die Rechnung morgen schicken.", "Wir melden uns bis Freitag.", "Ich kümmere mich darum.",
        "Sie hören von uns.",
    ]
    NOT_PROMISES = [
        "Thanks for your message.", "The invoice is attached.", "Will you send the photos?", "Shall we send it on Monday?", "We will not be able to do that.",
        "I won't be able to come.", "We'll never share your details.", "Wir werden das nicht tun.", "> I'll send it tomorrow.", "Our opening hours are 9 to 5.",
        "The engineer will be on site at 9 as agreed in the order.", "As we will see in the terms, delivery takes two days.",
        'You said "we will send it on Friday".', "Guten Tag, vielen Dank für Ihre Nachricht.", "Please send the photos when you can.",
        "I understand this is frustrating.", "Do you think we will manage by Friday?",
    ]
    # Promises that the phrase list cannot see, written down so the limit is a number and not a hope.
    MISSED = ["The invoice goes out tomorrow.", "Count on it.", "Estaré allí mañana.", "We won't charge you for the visit.", "Consider it done."]
    def hit(self, text):
        return bool(C.promises_in(text, C.load_phrases(PHRASES)))

    def test_the_numbers(self):
        found = [t for t in self.PROMISES if self.hit(t)]
        missed = [t for t in self.MISSED if not self.hit(t)]
        wrong = [t for t in self.NOT_PROMISES if self.hit(t)]
        self.assertEqual((len(found), len(self.PROMISES)), (13, 13))
        self.assertEqual((len(missed), len(self.MISSED)), (5, 5), "all five are missed, by design")
        self.assertEqual(sorted(wrong), sorted(["As we will see in the terms, delivery takes two days."]))
        self.assertEqual(len(self.NOT_PROMISES) - len(wrong), 16)


class Safe(unittest.TestCase):
    def test_the_script_uses_no_network_and_starts_no_program(self):
        tree = ast.parse(SCRIPT.read_text(encoding="utf-8"))
        names = set()
        for n in ast.walk(tree):
            if isinstance(n, ast.Import):
                names |= {a.name.split(".")[0] for a in n.names}
            elif isinstance(n, ast.ImportFrom):
                names.add((n.module or "").split(".")[0])
        allowed = {"argparse", "datetime", "fcntl", "hashlib", "json", "os", "re", "sys", "unicodedata", "tempfile", "time"}
        self.assertEqual(names - allowed, set())
        text = SCRIPT.read_text(encoding="utf-8")
        for word in ("eval(", "exec(", "__import__", "os.system", "os.popen"):
            self.assertNotIn(word, text)

    def test_command_line_exit_codes_and_silence(self):
        with tempfile.TemporaryDirectory() as d:
            reg = Path(d) / "p.jsonl"
            run = lambda *a: subprocess.run([sys.executable, "-I", "-B", str(SCRIPT), *map(str, a)], capture_output=True, text=True)
            r = run("check", reg)
            self.assertEqual((r.returncode, r.stdout, r.stderr), (0, "", ""))
            self.assertEqual(run().returncode, 2)
            r = run("add", reg, "--to", "customer", "--where", "m1", "--what", "Send it", "--due", "2099-01-01")
            self.assertEqual((r.returncode, r.stdout.strip()), (0, "PRM-0001"))
            self.assertEqual(run("check", reg).stdout, "")
            reg.write_text(reg.read_text() + "{broken\n")
            self.assertEqual(run("check", reg).returncode, 1)


class Recipe(unittest.TestCase):
    TEXT = (FOLDER / "RECIPE.md").read_text(encoding="utf-8")

    def test_the_folder_is_complete_and_has_no_dashes_or_private_marks(self):
        names = sorted(p.relative_to(FOLDER).as_posix() for p in FOLDER.rglob("*") if p.is_file())
        self.assertEqual(names, ["NOTICE.md", "RECIPE.md", "scripts/promises.py", "templates/phrases.json"])
        for p in FOLDER.rglob("*"):
            if p.is_file():
                t = p.read_text(encoding="utf-8")
                self.assertNotRegex(t, "[–—]", p.name)
                self.assertNotRegex(t, r"(?i)#\d{2,}|issue \d|Users/|\.invalid", p.name)

    def test_the_recipe_states_its_rules(self):
        for words, why in (
            ("| Status | draft-only |", "not draft-only"),
            ("never promises money", "money is not excluded"),
            ("A promise that needs approval is a draft until it is approved", "the draft rule is missing"),
            ("used by the authors on their own work, not yet in another business", "the evidence line is missing"),
            ("A phrase list misses some", "the limit of the scan is not stated"),
            ("tell the person the new date before the old one passes", "the three answers are missing"),
            ("withdraw it openly", "withdrawing is missing"),
            ("retention rule", "deletion is missing"),
            ("no copy of a whole message", "copies of messages are not excluded"),
            ("A date that is ours is never told as a date", "ours is missing"),
        ):
            self.assertIn(words, self.TEXT, why)

    def test_every_command_the_recipe_names_exists(self):
        for command in re.findall(r"promises\.py (\w+)", self.TEXT):
            self.assertIn(command, C.COMMANDS, command)
        for command in C.COMMANDS:
            self.assertIn("promises.py " + command, self.TEXT, command + " is not described")


if __name__ == "__main__":
    unittest.main()
