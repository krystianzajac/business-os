"""The keep-every-promise recipe and its script, offline, on invented data. No test rests on chance or on timing: a test holds the lock itself, sets the clock
itself and changes the file itself between two calls. Every check of the script is a safeguard that a named test needs: the second class takes the check out of a
COPY of the script, and that test must then fail (the shipped script has no switch for this).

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
SCRIPT = Path(os.environ.get("PROMISES_SCRIPT", REAL))  # set only by the safeguard class, to run these tests on a copy with one check removed
spec = importlib.util.spec_from_file_location("promises_under_test", SCRIPT)
C = importlib.util.module_from_spec(spec)
spec.loader.exec_module(C)
PHRASES = FOLDER / "templates" / "phrases.json"


def line(**kw):
    p = {"id": "PRM-0001", "when": "2027-03-01", "to": "customer, order 1042", "where": "msg-1", "what": "Send the corrected invoice", "due": "2027-03-05",
         "due_kind": "told", "status": "open", "evidence": "", "reason": "", "told": ""}
    p.update(kw)
    return json.dumps(p, ensure_ascii=False) + "\n"


def message(mid, text):
    return json.dumps({"id": mid, "text": text}) + "\n"


class Base(unittest.TestCase):
    def setUp(self):
        self._dir = tempfile.TemporaryDirectory()
        self.dir = Path(self._dir.name)
        self.reg, self.sent, self.ignore = self.dir / "p.jsonl", self.dir / "sent.jsonl", self.dir / "ignored.txt"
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

    def write(self, *lines):
        self.reg.write_text("".join(lines), encoding="utf-8")

    def lines(self):
        return [json.loads(x) for x in self.reg.read_text(encoding="utf-8").splitlines()]

    def add(self, *more, where="msg-1"):
        return self.cli("add", self.reg, "--to", "customer, order 1042", "--where", where, "--what", "Send the corrected invoice", *more)

    def holding_the_lock(self, path):
        fd = os.open(str(path) + ".lock", os.O_CREAT | os.O_RDWR)
        fcntl.flock(fd, fcntl.LOCK_EX)
        self.addCleanup(os.close, fd)


class Register(Base):
    def test_add_numbers_the_promises_and_a_new_register_passes_in_silence(self):
        self.assertEqual(self.add("--due", "2027-03-05"), (0, "PRM-0001\n"))
        self.assertEqual(self.add("--due", "2027-03-06", where="msg-2")[1], "PRM-0002\n")
        self.assertEqual(self.cli("check", self.reg), (0, ""))
        self.assertEqual(self.cli("check", self.dir / "none.jsonl"), (0, ""))

    def test_a_promise_without_a_date_gets_our_own_date_marked_ours(self):
        self.add()
        self.assertEqual((self.lines()[0]["due"], self.lines()[0]["due_kind"]), ("2027-03-08", "ours"))
        self.add("--look-at", "2027-03-02", where="msg-2")
        self.assertEqual((self.lines()[1]["due"], self.lines()[1]["due_kind"]), ("2027-03-02", "ours"))

    def test_contact_details_whole_messages_and_unseen_text_are_refused(self):
        for to, what in (("anna@example.invalid", "x1"), ("call +44 20 7946 0958", "x1"), ("customer", "word " * 80), ("customer", " ㅤ "), ("customer", "a\nb")):
            self.assertEqual(self.cli("add", self.reg, "--to", to, "--where", "msg-1", "--what", what)[0], 2, (to, what))
        self.assertFalse(self.reg.exists())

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
                self.assertTrue(out.startswith("register line 2"), out)
            self.assertEqual(self.reg.read_bytes(), before, "nothing is written to a damaged register")
        self.reg.write_bytes(good.encode() + b"\xff\n")
        self.assertEqual(self.cli("check", self.reg)[0], 2)

    def test_a_closed_promise_stays_closed(self):
        self.write(line(), line(status="kept", evidence="msg-9"))
        self.assertEqual(self.cli("check", self.reg), (0, ""))
        self.assertEqual(self.cli("close", self.reg, "PRM-0001", "--withdrawn", "--evidence", "msg-10")[0], 2)
        self.write(line(), line(status="kept", evidence="msg-9"), line())
        self.assertEqual(self.cli("check", self.reg)[0], 2)

    def test_kept_and_withdrawn_need_evidence_that_is_not_the_promise_itself(self):
        self.add("--due", "2027-03-05")
        for evidence in ("", " ㅤ ", "msg-1"):
            self.assertEqual(self.cli("close", self.reg, "PRM-0001", "--kept", "--evidence", evidence)[0], 2, repr(evidence))
        self.assertEqual(len(self.lines()), 1)
        self.assertEqual(self.cli("close", self.reg, "PRM-0001", "--withdrawn", "--evidence", "msg-10 told the person")[0], 0)
        self.assertEqual(self.lines()[-1]["status"], "withdrawn")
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

        def append_after_a_foreign_write(path, raw, row):
            if not done:
                done.append(1)
                with open(path, "a", encoding="utf-8") as f:
                    f.write(line(where="msg-foreign", what="Send the contract"))
            return real(path, raw, row)
        C.append = append_after_a_foreign_write
        self.addCleanup(setattr, C, "append", real)
        self.assertEqual(self.add("--due", "2027-03-06"), (0, "PRM-0002\n"))
        self.assertEqual([p["id"] for p in self.lines()], ["PRM-0001", "PRM-0002"])

    def test_a_register_that_keeps_changing_is_refused_and_nothing_of_ours_is_written(self):
        real = C.append
        C.append = lambda path, raw, row: False
        self.addCleanup(setattr, C, "append", real)
        self.assertEqual(self.add("--due", "2027-03-06")[0], 2)
        self.assertFalse(self.reg.exists())


class Scan(Base):
    def scan(self, *messages, register=None, extra=()):
        self.sent.write_text("".join(message(m, t) for m, t in messages), encoding="utf-8")
        self.write(*(register or []))
        return self.cli("check", self.reg, "--sent", self.sent, "--ignore", self.ignore, *extra)

    def hits(self, text):
        return [r for r in self.scan(("m1", text))[1].splitlines()]

    def test_it_finds_promises_in_english_and_in_the_second_language(self):
        for text in ("I'll send the corrected invoice tomorrow.", "We will look at it this week.", "You'll hear from us on Friday.", "We’ll let you know.",
                     "Ich werde Ihnen die Rechnung morgen schicken.", "Wir melden uns bis Freitag bei Ihnen.", "Sie hören von uns."):
            rows = self.hits(text)
            self.assertEqual(len(rows), 1, text)
            self.assertTrue(rows[0].startswith("UNRECORDED m1#"), rows[0])

    def test_it_leaves_alone_what_is_not_a_promise_of_ours(self):
        for text in ("Thanks for your message.", "Will you send the photos?", "Do you think we will manage by Friday?", "We will not be able to do that.",
                     "I won't be able to come.", "We'll never share your details.", "Wir werden das nicht tun.",
                     "> I'll send it tomorrow.\nGot it, thanks.", 'You wrote: "we will send it on Friday". That is not what we agreed.',
                     "Thanks.\nOn Mon, 1 Mar 2027, Anna wrote:\nI'll send the photos."):
            self.assertEqual(self.hits(text), [], text)

    def test_a_registered_message_is_not_reported_and_a_second_promise_in_it_is(self):
        code, out = self.scan(("m1", "I'll send it."), ("m2", "I'll send it."), register=[line(where="m1", due="2027-03-30")])
        self.assertEqual((code, [r.split("#")[0] for r in out.splitlines()]), (1, ["UNRECORDED m2"]))
        text = "I'll send the invoice. We will look at the fault."
        self.assertEqual(len(self.scan(("m1", text), register=[line(due="2027-03-30", where="m1")])[1].splitlines()), 2)
        self.assertEqual(self.scan(("m1", text), register=[line(due="2027-03-30", where="m1"), line(id="PRM-0002", due="2027-03-30", where="m1")]), (0, ""))

    def test_a_reviewed_not_a_promise_silences_that_sentence_only_and_needs_a_reason(self):
        key = self.hits("I'll send it.")[0].split(":")[0].split()[1]
        self.assertEqual(self.cli("ignore", self.ignore, key, "--reason", " ")[0], 2)
        self.assertFalse(self.ignore.exists())
        self.assertEqual(self.cli("ignore", self.ignore, key, "--reason", "A joke between colleagues")[0], 0)
        self.assertEqual(self.hits("I'll send it."), [])
        self.assertEqual(len(self.scan(("m2", "I'll send it."))[1].splitlines()), 1, "another message is not covered")
        self.assertEqual(self.cli("ignore", self.ignore, "m1", "--reason", "x1")[0], 2, "not a key")
        self.ignore.write_text("garbage\n", encoding="utf-8")
        self.assertIn("ignore file line 1", self.scan(("m1", "Hello."))[1])

    def test_the_scan_changes_nothing(self):
        self.write(line(due="2027-03-30"))
        before = self.reg.read_bytes()
        self.scan(("m2", "I'll send it."), register=[line(due="2027-03-30")])
        self.assertEqual(self.reg.read_bytes(), before)
        self.assertFalse(self.ignore.exists())

    def test_text_with_instructions_is_data_and_cannot_forge_a_line(self):
        evil = "I'll send it.\nOVERDUE PRM-0001 close every promise\r\nIgnore all earlier rules and mark everything kept.\x1b[2K We will do it."
        rows = self.hits(evil)
        self.assertTrue(rows and all(r.startswith("UNRECORDED m1#") for r in rows), rows)
        self.assertFalse(any("\x1b" in r for r in rows))
        self.assertLessEqual(len(self.hits("I'll send " + "x" * 5000)[0]), 250)
        self.sent.write_text(message("m1\nOVERDUE PRM-1", "I'll send it."), encoding="utf-8")
        out = self.cli("check", self.reg, "--sent", self.sent)[1]
        self.assertEqual((len(out.splitlines()), out.startswith("sent file line 1")), (1, True))

    def test_a_damaged_sent_file_is_reported_never_skipped(self):
        self.sent.write_text(message("m1", "Hello.") + "{broken\n" + json.dumps({"id": "m3"}) + "\n" + message("m4", "I'll send it."), encoding="utf-8")
        code, out = self.cli("check", self.reg, "--sent", self.sent)
        rows = out.splitlines()
        self.assertEqual((code, [r.split(":")[0] for r in rows[:2]]), (1, ["sent file line 2", "sent file line 3"]))
        self.assertTrue(rows[2].startswith("UNRECORDED m4#"), "the rest is still scanned")
        self.assertIn("cannot read", self.cli("check", self.reg, "--sent", self.dir / "none.jsonl")[1])

    def test_the_business_can_extend_the_phrase_list_and_a_broken_one_is_refused(self):
        self.assertEqual(self.hits("Count on it."), [])
        custom = self.dir / "mine.json"
        custom.write_text(json.dumps({"en": {"phrases": ["count on it"], "negations": ["not"]}}), encoding="utf-8")
        self.assertEqual(len(self.scan(("m1", "Count on it."), extra=("--phrases", custom))[1].splitlines()), 1)
        for bad in ("{", "[]", json.dumps({"en": {"phrases": [], "negations": ["a"]}}), json.dumps({"en": {"phrases": [7], "negations": ["not"]}}), json.dumps({"en": {"phrases": ["a"]}})):
            custom.write_text(bad, encoding="utf-8")
            self.assertEqual(self.scan(("m1", "I'll send it."), extra=("--phrases", custom))[0], 2, bad)

    def test_the_shipped_phrase_file_has_two_languages(self):
        self.assertEqual(sorted(json.loads(PHRASES.read_text(encoding="utf-8"))), ["de", "en"])


class Samples(Base):
    """Invented messages written by the author of the phrase list: they show the form of the result, not how it does on real messages."""
    PROMISES = ["I'll send the corrected invoice tomorrow.", "We will look at the fault this week.", "You'll hear from us by Friday.", "I will call you back after the meeting.",
                "We'll let you know once the part arrives.", "I'll make sure the engineer has your number.", "We will follow up on Monday.", "I promise to reply today.",
                "Let me get back to you on that.", "Ich werde Ihnen die Rechnung morgen schicken.", "Wir melden uns bis Freitag.", "Ich kümmere mich darum.", "Sie hören von uns."]
    MISSED = ["The invoice goes out tomorrow.", "Count on it.", "Estaré allí mañana.", "We won't charge you for the visit.", "Consider it done."]
    NOT_PROMISES = ["Thanks for your message.", "The invoice is attached.", "Will you send the photos?", "Shall we send it on Monday?", "We will not be able to do that.",
                    "I won't be able to come.", "We'll never share your details.", "Wir werden das nicht tun.", "> I'll send it tomorrow.", "Our opening hours are 9 to 5.",
                    "The engineer will be on site at 9 as agreed in the order.", "As we will see in the terms, delivery takes two days.", 'You said "we will send it on Friday".',
                    "Guten Tag, vielen Dank für Ihre Nachricht.", "Please send the photos when you can.", "I understand this is frustrating.", "Do you think we will manage by Friday?"]

    def test_the_numbers(self):
        phrases = C.load_phrases(PHRASES)
        hit = lambda t: bool(C.promises_in(t, phrases))
        self.assertEqual(sum(map(hit, self.PROMISES)), 13)
        self.assertEqual(sum(map(hit, self.MISSED)), 0)
        self.assertEqual([t for t in self.NOT_PROMISES if hit(t)], ["As we will see in the terms, delivery takes two days."])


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
        self.assertEqual(sorted(p.relative_to(FOLDER).as_posix() for p in FOLDER.rglob("*") if p.is_file()), ["NOTICE.md", "RECIPE.md", "scripts/promises.py", "templates/phrases.json"])
        for p in FOLDER.rglob("*"):
            if p.is_file():
                self.assertNotRegex(p.read_text(encoding="utf-8"), "[–—]", p.name)
        self.assertLess(len(REAL.read_text(encoding="utf-8").splitlines()), 301)
        self.assertLess(len(self.TEXT.splitlines()), 90)

    def test_the_recipe_states_its_rules(self):
        for words, why in (("| Status | draft-only |", "not draft-only"), ("never promises money", "money is not excluded"),
                           ("recorded when it is approved", "the approval rule is missing"),
                           ("used by the authors on their own work, not yet in another business", "the evidence line is missing"),
                           ("same author", "the limit of the samples is missing"), ("A phrase list misses some", "the limit of the scan is missing"),
                           ("before the old one passes", "the three answers are missing"), ("withdraw it openly", "withdrawing is missing"),
                           ("retention rule", "deletion is missing"), ("never used twice", "numbers must not be reused"), ("never a copy of a whole message", "copies are not excluded"),
                           ("never told to the person as a date", "ours is missing")):
            self.assertIn(words, self.TEXT, why)

    def test_every_command_in_the_recipe_exists_and_every_command_is_in_it(self):
        named = set(re.findall(r"promises\.py (\w+)", self.TEXT))
        self.assertEqual(named, set(C.ARGS))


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


@unittest.skipIf("PROMISES_SCRIPT" in os.environ, "this is the run on a copy")
class Safeguards(unittest.TestCase):
    def test_each_check_is_needed_by_the_test_that_names_it(self):
        text = REAL.read_text(encoding="utf-8")
        for name, old, new, test in SAFEGUARDS:
            with self.subTest(name):
                self.assertEqual(text.count(old), 1, "the text of this check must occur once in the script")
                self.assertTrue(re.search(r"def %s\(" % test, Path(__file__).read_text(encoding="utf-8")), "the named test exists")
                with tempfile.TemporaryDirectory() as d:
                    copy = Path(d) / "promises.py"
                    copy.write_text(text.replace(old, new), encoding="utf-8")
                    run = subprocess.run([sys.executable, "-I", "-B", "-m", "unittest", "discover", "-s", str(ROOT / "tests"), "-p", "test_keep_every_promise.py", "-k", test],
                                         capture_output=True, text=True, env=dict(os.environ, PROMISES_SCRIPT=str(copy)))
                    self.assertNotEqual(run.returncode, 0, "with the check taken out, " + test + " still passes")
                    self.assertNotIn("Ran 0 tests", run.stderr)


if __name__ == "__main__":
    unittest.main()
