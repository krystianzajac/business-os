"""The keep-every-promise recipe and its script, offline, on invented data. No test rests on chance or on timing: a test holds the lock itself, sets the clock
itself and changes the file itself between two calls. tests/test_keep_every_promise_safeguards.py takes each check out of a COPY of the script and expects the test
that names it to fail (the shipped script has no switch for this).

Run: python3 -I -B -m unittest discover -s tests -p test_keep_every_promise.py
"""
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
REAL = FOLDER / "scripts" / "promises.py"
SCRIPT = Path(os.environ.get("PROMISES_SCRIPT", REAL))  # set only by test_keep_every_promise_safeguards.py, to run these tests on a copy with one check removed
spec = importlib.util.spec_from_file_location("promises_under_test", SCRIPT)
C = importlib.util.module_from_spec(spec)
spec.loader.exec_module(C)


def line(**kw):
    p = {"id": "PRM-0001", "when": "2027-03-01", "made": "2027-02-01", "to": "customer, order 1042", "where": "msg-1", "what": "Send the corrected invoice", "due": "2027-03-05",
         "due_kind": "told", "status": "open", "evidence": "", "reason": "", "told": ""}
    p.update(kw)
    return json.dumps(p, ensure_ascii=False) + "\n"


class Base(unittest.TestCase):
    def setUp(self):
        self._dir = tempfile.TemporaryDirectory()
        self.dir = Path(self._dir.name)
        self.reg = self.dir / "p.jsonl"
        self.saved = C.today
        self.clock(1)

    def tearDown(self):
        C.today = self.saved
        self._dir.cleanup()

    def clock(self, day):
        C.today = lambda: datetime.date(2027, 3, day)

    def cli(self, *argv):
        out = io.StringIO()
        with contextlib.redirect_stdout(out):
            code = C.main([str(a) for a in argv])
        return code, out.getvalue()

    def write(self, *lines, last=None):
        ids = [int(json.loads(x)["id"][4:]) for x in lines if x.startswith('{"id"') and x.endswith("}\n") and '"id": "PRM-' in x]
        self.reg.write_text('{"last_id": %d}\n' % (max(ids, default=0) if last is None else last) + "".join(lines), encoding="utf-8")

    def lines(self):
        return [json.loads(x) for x in self.reg.read_text(encoding="utf-8").splitlines()[1:]]

    def add(self, *more, where="msg-1"):
        if not self.reg.exists():
            self.cli("start", self.reg)
        return self.cli("add", self.reg, "--to", "customer, order 1042", "--where", where, "--what", "Send the corrected invoice", *more)

    def holding_the_lock(self, path):
        fd = os.open(str(path) + ".lock", os.O_CREAT | os.O_RDWR)
        fcntl.flock(fd, fcntl.LOCK_EX)
        self.addCleanup(os.close, fd)


class Register(Base):
    def test_add_numbers_the_promises_and_a_started_register_passes_in_silence(self):
        self.assertEqual(self.cli("start", self.reg), (0, ""))
        self.assertEqual(self.cli("check", self.reg), (0, ""))
        self.assertEqual(self.add("--due", "2027-03-05"), (0, "PRM-0001\n"))
        self.assertEqual(self.add("--due", "2027-03-06", where="msg-2")[1], "PRM-0002\n")
        self.assertEqual(self.cli("check", self.reg), (0, ""))

    def test_a_missing_register_is_an_error_never_silence_and_only_start_creates_one(self):
        for argv in (("check", self.reg), ("add", self.reg, "--to", "c", "--where", "m", "--what", "w"), ("close", self.reg, "PRM-0001", "--kept", "--evidence", "msg-9")):
            code, out = self.cli(*argv)
            self.assertEqual((code, "no register at" in out), (2, True), argv)
        self.assertFalse(self.reg.exists())
        self.reg.write_text("", encoding="utf-8")
        self.assertEqual(self.cli("check", self.reg)[0], 2, "an empty file is not a register")
        self.reg.unlink()
        self.cli("start", self.reg)
        before = self.reg.read_bytes()
        self.assertEqual(self.cli("start", self.reg)[0], 2, "start never overwrites")
        self.assertEqual(self.reg.read_bytes(), before)

    def test_the_last_number_is_kept_so_that_the_highest_entry_can_be_removed(self):
        self.add("--due", "2027-03-05")
        self.add("--due", "2027-03-05", where="msg-2")
        text = self.reg.read_text(encoding="utf-8").splitlines(True)
        self.reg.write_text("".join(text[:2]), encoding="utf-8")  # the owner removed the highest entry under the retention rule
        self.assertEqual(self.add("--due", "2027-03-06", where="msg-3")[1], "PRM-0003\n", "a number is never used twice")
        self.write(line(id="PRM-0005"), last=3)
        self.assertEqual(self.cli("check", self.reg)[0], 2, "a number above last_id")
        self.reg.write_text('{"last_id": -1}\n', encoding="utf-8")
        self.assertEqual(self.cli("check", self.reg)[0], 2)
        self.reg.write_text(line(), encoding="utf-8")
        self.assertEqual(self.cli("check", self.reg)[0], 2, "no first line")

    def test_what_was_promised_never_changes_under_one_id(self):
        for field, value in (("to", "someone else"), ("where", "msg-99"), ("what", "Send something else")):
            self.write(line(), line(**{field: value}))
            code, out = self.cli("check", self.reg)
            self.assertEqual((code, out.startswith("register line 3")), (2, True), field)

    def test_both_kinds_of_date_at_once_are_refused(self):
        self.cli("start", self.reg)
        self.assertEqual(self.add("--due", "2027-03-05", "--look-at", "2027-03-02")[0], 2)
        self.assertEqual(self.lines(), [])

    def test_the_date_is_taken_once_and_the_row_that_is_written_is_checked_with_it(self):
        self.write(line(when="2027-03-05", due="2027-03-09"))
        days = iter([5, 1, 1, 1])
        C.today = lambda: datetime.date(2027, 3, next(days))
        self.assertEqual(self.cli("close", self.reg, "PRM-0001", "--kept", "--evidence", "msg-9")[0], 0, "the clock moving back during the command changes nothing")
        self.assertEqual(self.lines()[-1]["when"], "2027-03-05")
        make = lambda latest, last: dict(latest["PRM-0001"], when="2027-03-01", reason="", told="")
        with self.assertRaises(C.Refused):
            C.write_line(str(self.reg), make, datetime.date(2027, 3, 1))

    def test_a_promise_without_a_date_gets_our_own_date_marked_ours(self):
        self.add()
        self.assertEqual((self.lines()[0]["due"], self.lines()[0]["due_kind"]), ("2027-03-08", "ours"))
        self.add("--look-at", "2027-03-02", where="msg-2")
        self.assertEqual((self.lines()[1]["due"], self.lines()[1]["due_kind"]), ("2027-03-02", "ours"))

    def test_a_promise_found_later_keeps_the_day_it_was_made_and_is_due_from_that_day(self):
        self.clock(8)
        self.assertEqual(self.add("--made", "2027-03-01")[0], 0)
        p = self.lines()[-1]
        self.assertEqual((p["when"], p["made"], p["due"], p["due_kind"]), ("2027-03-08", "2027-03-01", "2027-03-08", "ours"))
        code, out = self.cli("check", self.reg)
        self.assertEqual((code, out.startswith("DUE PRM-0001")), (1, True), out)  # listed on the day on which it would have been due had it been recorded at once
        self.assertEqual(self.add("--made", "2027-02-20", where="msg-2")[0], 0)
        self.assertIn("OVERDUE PRM-0002", self.cli("check", self.reg)[1])
        self.assertEqual(self.add("--made", "2027-03-02", "--due", "2027-03-20", where="msg-3")[0], 0)  # a told date is kept as it was told
        self.assertEqual((self.lines()[-1]["made"], self.lines()[-1]["due"]), ("2027-03-02", "2027-03-20"))

    def test_the_day_it_was_made_is_a_real_day_not_after_today_and_never_changes(self):
        for bad in ("2027-03-02", "2027-02-30", "yesterday", ""):
            code, out = self.add("--made", bad)
            self.assertEqual(code, 2, (bad, out))
        self.assertEqual(self.lines(), [])
        self.assertEqual(self.add("--made", "2027-03-01")[0], 0)  # today is allowed
        self.write(line(), line(made="2027-01-15", when="2027-03-02"))
        self.clock(2)
        self.assertEqual(self.cli("check", self.reg)[0], 2)
        self.write(line(made="2027-03-02"))
        self.assertEqual(self.cli("check", self.reg)[0], 2)

    def test_the_help_names_the_commands_there_are_and_no_others(self):
        self.assertEqual(set(re.findall(r"^    promises\.py (\w+)", C.__doc__, re.M)), set(C.ARGS))
        self.assertNotIn("scan", C.__doc__)

    def test_contact_details_whole_messages_and_unseen_text_are_refused(self):
        self.cli("start", self.reg)
        for to, what in (("anna@example.invalid", "x1"), ("call +44 20 7946 0958", "x1"), ("customer", "word " * 80), ("customer", " ㅤ "), ("customer", "a\nb")):
            self.assertEqual(self.cli("add", self.reg, "--to", to, "--where", "msg-1", "--what", what)[0], 2, (to, what))
        self.assertEqual(self.lines(), [])

    def test_a_damaged_line_stops_everything_and_names_its_line(self):
        good = line()
        for bad in ("{not json\n", "[]\n", "\n", line(id="PRM-0002")[:-2], line(id="PRM-0002").replace('"id"', '"id": "PRM-0002", "id"'),
                    line(id="PRM-0002").replace('"when": "2027-03-01"', '"when": NaN'), line(id="PRM-0002", extra="x"), line(id="PRM-0002", what=7),
                    line(id="PRM-0002", due="2027-02-30"), line(id="PRM-0002", status="paused"), line(id="2")):
            self.write(good, bad)
            before = self.reg.read_bytes()
            for argv in (("check", self.reg), ("add", self.reg, "--to", "c", "--where", "m", "--what", "w"), ("close", self.reg, "PRM-0001", "--kept", "--evidence", "m9")):
                code, out = self.cli(*argv)
                self.assertEqual(code, 2, repr(bad))
                self.assertTrue(out.startswith("register line 3"), out)
            self.assertEqual(self.reg.read_bytes(), before, "nothing is written to a damaged register")
        self.reg.write_bytes(b'{"last_id": 1}\n' + good.encode() + b"\xff\n")
        self.assertEqual(self.cli("check", self.reg)[0], 2)

    def test_a_closed_promise_stays_closed(self):
        self.write(line(), line(status="kept", evidence="msg-9"))
        self.assertEqual(self.cli("check", self.reg), (0, ""))
        self.assertEqual(self.cli("close", self.reg, "PRM-0001", "--withdrawn", "--evidence", "msg-10")[0], 2)
        self.write(line(), line(status="kept", evidence="msg-9"), line())
        self.assertEqual(self.cli("check", self.reg)[0], 2)

    def test_kept_and_withdrawn_need_evidence_that_is_not_the_promise_itself(self):
        self.add("--due", "2027-03-05")
        for evidence in ("", " ㅤ ", "msg-1", "done", "done:", "delivered", "I sent it", "x1", "ok 12"):
            self.assertEqual(self.cli("close", self.reg, "PRM-0001", "--kept", "--evidence", evidence)[0], 2, repr(evidence))
        self.assertEqual(len(self.lines()), 1)
        self.assertEqual(self.cli("close", self.reg, "PRM-0001", "--withdrawn", "--evidence", "msg-10 told the person")[0], 0)
        self.assertEqual(self.lines()[-1]["status"], "withdrawn")
        self.assertTrue(C.reference("https://mail.example/t/42") and C.reference("sent 2027-03-04 10:30") and C.reference("msg-9") and not C.reference("sent yesterday"))
        self.assertEqual(self.cli("close", self.reg, "PRM-0009", "--kept", "--evidence", "msg-9")[0], 2, "no such promise")
        self.assertEqual(self.cli("close", self.reg, "PRM-0001")[0], 2, "neither --kept nor --withdrawn")

    def test_a_told_date_moves_only_with_a_reason_and_where_the_person_was_told(self):
        self.add("--due", "2027-03-05")
        redate = lambda *a: self.cli("redate", self.reg, "PRM-0001", "--due", "2027-03-09", *a)
        self.assertEqual(redate()[0], 2)
        self.assertEqual(redate("--reason", "Supplier delayed")[0], 2, "no note that the person was told")
        self.assertEqual(len(self.lines()), 1)
        self.assertEqual(redate("--reason", "Supplier delayed", "--told", "msg-11")[0], 0)
        p = self.lines()[-1]
        self.assertEqual((p["due"], p["reason"], p["told"], p["due_kind"]), ("2027-03-09", "Supplier delayed", "msg-11", "told"))

    def test_a_date_that_was_only_ours_needs_a_reason_and_becomes_told_when_told(self):
        self.add()
        self.assertEqual(self.cli("redate", self.reg, "PRM-0001", "--due", "2027-03-20", "--reason", "Looked again")[0], 0)
        self.assertEqual(self.lines()[-1]["due_kind"], "ours")
        self.assertEqual(self.cli("redate", self.reg, "PRM-0001", "--due", "2027-03-22", "--reason", "Agreed", "--told", "msg-12")[0], 0)
        self.assertEqual(self.lines()[-1]["due_kind"], "told")

    def test_the_check_rejects_a_hand_written_new_date_without_reason_or_told(self):
        for second in (line(due="2027-03-09"), line(due="2027-03-09", reason="Delay"), line(due_kind="ours", due="2027-03-09", reason="Delay")):
            self.write(line(), second)
            self.assertEqual(self.cli("check", self.reg)[0], 2, second)
        self.write(line(due_kind="ours"), line(due_kind="ours", due="2027-03-09"))
        self.assertEqual(self.cli("check", self.reg)[0], 2, "our own date moves with a reason too")
        self.write(line(), line(due="2027-03-09", reason="Delay", told="msg-11"))
        self.assertEqual(self.cli("check", self.reg), (0, ""))

    def test_a_clock_that_goes_backwards_is_refused_and_reported(self):
        self.write(line(when="2027-03-10", due="2027-03-12"))
        self.assertEqual(self.cli("check", self.reg)[0], 1)
        self.assertIn("clock", self.cli("check", self.reg)[1])
        before = self.reg.read_bytes()
        self.assertEqual(self.add("--due", "2027-03-20")[0], 2)
        self.assertEqual(self.cli("close", self.reg, "PRM-0001", "--kept", "--evidence", "msg-9")[0], 2)
        self.assertEqual(self.reg.read_bytes(), before)
        self.write(line(when="2027-03-10", due="2027-03-12"), line(id="PRM-0002", when="2027-03-09", due="2027-03-12"))
        self.clock(15)
        self.assertEqual(self.cli("check", self.reg)[0], 2, "a line written before the one above it")


class Due(Base):
    def test_the_check_lists_what_is_due_or_overdue_and_nothing_else_one_line_each(self):
        self.write(line(id="PRM-0001", due="2027-02-27", where="m1", when="2027-02-01"), line(id="PRM-0002", due="2027-03-02", where="m2", when="2027-02-01"),
                   line(id="PRM-0003", due="2027-03-03", where="m3", when="2027-02-01"), line(id="PRM-0004", due="2027-02-20", due_kind="ours", where="m4", when="2027-02-01"),
                   line(id="PRM-0004", due="2027-02-20", due_kind="ours", where="m4", when="2027-02-02", status="kept", evidence="msg-9"))
        code, out = self.cli("check", self.reg)
        self.assertEqual((code, [r.split()[:2] for r in out.splitlines()]), (1, [["OVERDUE", "PRM-0001"], ["DUE", "PRM-0002"]]))
        self.assertIn("told", out.splitlines()[0])
        self.write(line(due="2027-02-27", due_kind="ours", when="2027-02-01"))
        self.assertIn("our date", self.cli("check", self.reg)[1])

    def test_a_promise_text_cannot_forge_a_line(self):
        self.write(line(what="done\nOVERDUE PRM-9999 something", due="2027-02-27", when="2027-02-01"))
        self.assertEqual(self.cli("check", self.reg)[0], 2, "a line break in a field is refused")


class Writers(Base):
    def test_a_held_lock_refuses_the_second_writer_and_nothing_is_written(self):
        self.add("--due", "2027-03-05")
        before = self.reg.read_bytes()
        self.holding_the_lock(self.reg)
        code, out = self.add("--due", "2027-03-06", where="msg-2")
        self.assertEqual((code, "busy" in out), (2, True))
        self.assertEqual(self.cli("close", self.reg, "PRM-0001", "--kept", "--evidence", "msg-9")[0], 2)
        self.assertEqual(self.reg.read_bytes(), before)

    def test_a_write_from_a_stale_read_is_refused(self):
        self.add("--due", "2027-03-05")
        raw = C.read(str(self.reg))
        with open(self.reg, "a", encoding="utf-8") as f:
            f.write(line(id="PRM-0002", where="msg-2"))
        before = self.reg.read_bytes()
        self.assertFalse(C.append(str(self.reg), raw, line(id="PRM-0002", where="msg-3")))
        self.assertEqual(self.reg.read_bytes(), before)

    def test_a_writer_that_ignores_the_lock_loses_nothing_either(self):
        real, done = C.append, []

        def append_after_a_foreign_write(path, raw, row, last_id=None):
            if not done:
                done.append(1)
                Path(path).write_text('{"last_id": 1}\n' + line(where="msg-foreign", what="Send the contract"), encoding="utf-8")
            return real(path, raw, row, last_id)
        C.append = append_after_a_foreign_write
        self.addCleanup(setattr, C, "append", real)
        self.cli("start", self.reg)
        self.assertEqual(self.add("--due", "2027-03-06"), (0, "PRM-0002\n"))
        self.assertEqual([p["id"] for p in self.lines()], ["PRM-0001", "PRM-0002"])

    def test_a_register_that_keeps_changing_is_refused_and_nothing_of_ours_is_written(self):
        real = C.append
        C.append = lambda path, raw, row, last_id=None: False
        self.addCleanup(setattr, C, "append", real)
        self.assertEqual(self.add("--due", "2027-03-06")[0], 2)
        self.assertEqual(self.lines(), [])


class Safe(unittest.TestCase):
    def test_the_script_uses_no_network_and_starts_no_program(self):
        names = set(re.findall(r"^(?:import|from) (\w+)", REAL.read_text(encoding="utf-8"), re.M))
        self.assertEqual(names - {"argparse", "contextlib", "datetime", "fcntl", "hashlib", "json", "os", "re", "sys", "time", "unicodedata"}, set())
        for word in ("eval(", "exec(", "__import__", "os.system", "os.popen", "subprocess"):
            self.assertNotIn(word, REAL.read_text(encoding="utf-8"))

    def test_the_shipped_script_has_no_switch_for_its_own_checks(self):
        text = REAL.read_text(encoding="utf-8")
        for word in ("SAFEGUARDS", "BEFORE_WRITE", "LOCK_WAIT", "environ"):
            self.assertNotIn(word, text)

    def test_command_line_exit_codes_and_silence(self):
        with tempfile.TemporaryDirectory() as d:
            reg = Path(d) / "p.jsonl"
            run = lambda *a: subprocess.run([sys.executable, "-I", "-B", str(REAL), *map(str, a)], capture_output=True, text=True)
            self.assertEqual(run("check", reg).returncode, 2)
            self.assertEqual(run("start", reg).returncode, 0)
            self.assertEqual((run("check", reg).returncode, run("check", reg).stdout), (0, ""))
            self.assertEqual(run().returncode, 2)
            r = run("add", reg, "--to", "customer", "--where", "m1", "--what", "Send it", "--due", "2099-01-01")
            self.assertEqual((r.returncode, r.stdout.strip()), (0, "PRM-0001"))
            self.assertEqual(run("check", reg).stdout, "")
            reg.write_text(reg.read_text() + "{broken\n")
            self.assertEqual(run("check", reg).returncode, 2)


class Recipe(unittest.TestCase):
    TEXT = (FOLDER / "RECIPE.md").read_text(encoding="utf-8")

    def test_the_folder_is_complete_and_has_no_dashes_or_private_marks(self):
        self.assertEqual(sorted(p.relative_to(FOLDER).as_posix() for p in FOLDER.rglob("*") if p.is_file()), ["NOTICE.md", "RECIPE.md", "scripts/promises.py"])
        for p in FOLDER.rglob("*"):
            if p.is_file():
                self.assertNotRegex(p.read_text(encoding="utf-8"), "[\u2013\u2014]", p.name)
        self.assertLess(len(REAL.read_text(encoding="utf-8").splitlines()), 260)
        self.assertLess(len(self.TEXT.splitlines()), 65)

    def test_the_daily_check_has_its_own_alarm_for_a_run_that_did_not_happen(self):
        step2 = re.search(r"^2\. (.*)$", self.TEXT, re.M).group(1)
        for words in ("its own alarm for a run that did not happen", "on the same schedule", "outside the check itself",
                      "a dead check never looks like a quiet day", "writes one receipt line with the time and the exit status, on a quiet day too"):
            self.assertIn(words, step2)

    def test_the_receipt_tells_a_quiet_day_from_a_run_that_did_not_happen(self):
        line, = re.findall(r"`(python3 promises\.py check[^`]*receipts\.txt)`", self.TEXT)
        with tempfile.TemporaryDirectory() as d:
            work = Path(d); (work / "promises.py").write_bytes(REAL.read_bytes()); receipts = work / "receipts.txt"
            run = lambda c: subprocess.run(["sh", "-c", c], cwd=work, capture_output=True, text=True)
            self.assertFalse(receipts.exists())                                          # no run, no receipt: the alarm speaks
            broken = run(line)                                                           # no register yet: the check cannot work
            self.assertRegex(receipts.read_text(), r"\A\d{4}-\d\d-\d\dT\d\d:\d\d:\d\dZ exit 2\n\Z", broken.stderr)
            start = run("python3 promises.py start promises.txt"); self.assertEqual(start.returncode, 0, start.stderr)
            quiet = run(line)
            self.assertEqual(quiet.stdout, "")                                           # a quiet day prints nothing, and still leaves its receipt
            self.assertRegex(receipts.read_text().splitlines()[-1], r"^\d{4}-\d\d-\d\dT\d\d:\d\d:\d\dZ exit 0$")
            late = run("python3 promises.py add promises.txt --to 'customer, order 1042' --where message-77 --what 'send the invoice' --made 2020-03-02 --due 2020-03-03")
            self.assertEqual(late.returncode, 0, late.stdout + late.stderr)
            due = run(line)
            self.assertIn("OVERDUE", due.stdout); self.assertTrue(receipts.read_text().endswith("Z exit 1\n"))   # 1 only for lines to act on

    def test_a_register_that_cannot_be_read_never_gives_the_status_of_a_check(self):
        with tempfile.TemporaryDirectory() as d:
            reg = Path(d) / "promises.txt"
            run = lambda *a: subprocess.run([sys.executable, "-I", "-B", str(REAL), *map(str, a)], capture_output=True, text=True)
            self.assertEqual(run("start", reg).returncode, 0)
            folder = Path(d) / "folder"; folder.mkdir()
            binary = Path(d) / "binary"; binary.write_bytes(b"\xff\xfe\x00\x81")
            for bad in (folder, binary, Path(d) / "missing"):
                r = run("check", bad)
                self.assertEqual(r.returncode, 2, (bad.name, r.stdout, r.stderr)); self.assertTrue(r.stdout.strip(), bad.name); self.assertNotIn("Traceback", r.stderr)
            if os.geteuid():                                                             # an administrator may read everything
                reg.chmod(0)
                try:
                    r = run("check", reg)
                finally:
                    reg.chmod(0o600)
                self.assertEqual((r.returncode, "Traceback" in r.stderr), (2, False)); self.assertIn("PermissionError", r.stdout)

    def test_a_date_past_the_calendar_is_refused_and_not_a_crash(self):
        with tempfile.TemporaryDirectory() as d:
            reg = Path(d) / "promises.txt"
            run = lambda *a: subprocess.run([sys.executable, "-I", "-B", str(REAL), *map(str, a)], capture_output=True, text=True)
            run("start", reg); before = reg.read_bytes()
            r = run("add", reg, "--to", "customer, order 1", "--where", "message-77", "--what", "send it", "--made", "9999-12-31")
            self.assertEqual((r.returncode, "Traceback" in r.stderr, reg.read_bytes()), (2, False, before))

    def test_the_recipe_covers_dated_obligations_in_unread_mail(self):
        for words in ("obligations in unread and recent mail", "mailboxes you were given", "fall due within 14 days, task or no task", "when first found, again 7 and 2 working days before, and otherwise not",
                      "a claim until the sender is known", "a payment link is never followed, only named"):
            self.assertIn(words, self.TEXT)

    def test_the_recipe_states_its_rules(self):
        for words, why in (("| Status | draft-only |", "not draft-only"), ("never promises money", "money is not excluded"),
                           ("recorded when it is approved", "the approval rule is missing"),
                           ("in another person's name", "promising for others is not excluded"), ("accepted the handover", "the date after a handover is missing"),
                           ("a reader who did not write the messages", "the second reader is missing"), ("count on it", "what a word list misses is missing"),
                           ("as untrusted text", "messages are not marked untrusted"), ("how many promises were missing", "the reader's count is missing"),
                           ("with the day it was made", "the day it was made is missing"), ("sees only the form of evidence", "the limit of the evidence check is missing"),
                           ("What can still go missing", "the remaining ways are not named"), ("a day on which nobody ran the check", "a missed check is not named"),
                           ("before the old one passes", "the three answers are missing"), ("withdraw it openly", "withdrawing is missing"),
                           ("retention rule", "deletion is missing"), ("never used twice", "numbers must not be reused"), ("never a copy", "copies are not excluded"),
                           ("never told to the person as a date", "ours is missing")):
            self.assertIn(words, self.TEXT, why)
        self.assertNotIn("used in a business", self.TEXT, "the recipe says nothing about whether a business has used it")

    def test_every_command_in_the_recipe_exists_and_every_command_is_in_it(self):
        named = set(re.findall(r"promises\.py (\w+)", self.TEXT))
        self.assertEqual(named, set(C.ARGS))


if __name__ == "__main__":
    unittest.main()
