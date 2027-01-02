"""The know-what-nobody-is-watching recipe, its example list and its script, offline, on invented data. The example is read as a fixed form; each
negative case changes a copy of the text and must be refused by its own message. The script's tests set the clock themselves and never wait.
tests/test_know_what_nobody_is_watching_safeguards.py takes each check out of a COPY of the script and expects the test that names it to fail.

Run: python3 -I -B -m unittest discover -s tests -p test_know_what_nobody_is_watching.py
"""
import contextlib
import datetime
import importlib.util
import io
import json
import os
import re
import sys
import tempfile
import unittest
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(ROOT / "scripts"))
import validate  # noqa: E402

FOLDER = ROOT / "recipes" / "know-what-nobody-is-watching"
RECIPE = (FOLDER / "RECIPE.md").read_text(encoding="utf-8")
EXAMPLE = (FOLDER / "templates" / "EXAMPLE_LIST.md").read_text(encoding="utf-8")
SCRIPT = Path(os.environ.get("WATCHED_SCRIPT", FOLDER / "scripts" / "watched.py"))  # set only by the safeguards test, to run these tests on a copy
spec = importlib.util.spec_from_file_location("watched_under_test", SCRIPT)
W = importlib.util.module_from_spec(spec)
spec.loader.exec_module(W)

COLUMNS = ["Depends on", "Kind", "Owner", "Check", "Too old after (hours)", "Last good (hours ago)", "Last seen to fire (days ago)", "Now", "Then the person"]
KINDS = {"model", "fallback", "credential", "credit", "quota", "backup", "job", "memory", "channel", "monitor", "cost"}


def rows_of(page):
    table = [l for l in page.split("\n") if l.startswith("|")]
    return [[c.strip() for c in l.strip("|").split("|")] for l in table[2:]], [c.strip() for c in table[0].strip("|").split("|")] if table else []


def problems(page):
    """What is wrong with an example list, as a list of words. Empty means it keeps its rules."""
    out = []
    if not re.match(r"# Example Ltd, .* List \d{4}-W\d\d\n", page):
        out.append("no Example Ltd, no list number")
    rows, head = rows_of(page)
    if head != COLUMNS:
        return out + ["the columns are not the fixed ones"]
    gaps = old = unproven = 0
    for r in rows:
        name, kind, owner, check, limit, good, fired, now, then = r
        if len(r) != 9 or not (name and owner and then):
            out.append("a row has no name, owner or action: " + name)
            continue
        if kind not in KINDS:
            out.append("unknown kind: " + name)
        if check == "none":
            gaps += 1
            if now != "gap":
                out.append("a row without a check is not shown as a gap: " + name)
            if (limit, good) != ("not set", "not known"):
                out.append("a gap shows a number where nothing is known: " + name)
            continue
        if not (limit.isdigit() and good.isdigit() and int(limit) > 0 and (fired.isdigit() or fired == "never")):
            out.append("a limit, an age or a time of firing is not a number: " + name)
            continue
        want = "too old" if int(good) > int(limit) else "unproven" if fired == "never" else "ok"
        if now != want:
            out.append(f"Now says {now} and the numbers say {want}: {name}")
        old += want == "too old"
        unproven += fired == "never"
        if kind == "fallback" and int(limit) > 2:
            out.append("a fallback is called good on a call older than two hours: " + name)
        if kind == "channel" and "the test mailbox of the message to customers was closed" in page and not (fired.isdigit() and 7 <= int(fired) <= 35):
            out.append("last month's test is not the last time the check fired: " + name)
        if kind == "fallback" and not all(w in check.lower() for w in ("test call", "balance", "vendor, account and billing differ")):
            out.append("a fallback without a recent call, credit and a different vendor, account and billing: " + name)
    kinds = {r[1] for r in rows}
    if not {"model", "fallback", "credential", "credit", "backup", "job", "memory", "channel", "monitor", "cost"} <= kinds:
        out.append("a kind of dependency is missing")
    restore = [r for r in rows if r[1] == "backup" and "restore" in r[3].lower()]
    if not restore:
        out.append("no restore test for the backup")
    monitor = [r for r in rows if r[1] == "monitor" and "another service" in r[3] and "not arrived" in r[3]]
    if not monitor:
        out.append("no daily report whose absence is raised outside the agent")
    if not any(r[1] == "model" and "retirement notices" in r[3] for r in rows):
        out.append("no comparison with retirement notices")
    m = re.search(r"Rows: (\d+)\. Without a check: (\d+)\. Too old: (\d+)\. Never seen to fire: (\d+)\.", page)
    if not m or tuple(map(int, m.groups())) != (len(rows), gaps, old, unproven):
        out.append("the counts do not match the rows")
    tail = re.search(r"(\d+) rows have no check and are counted\. (\d+) row is too old\. (\d+) check was never seen to fire\.", page)
    if not tail or tuple(map(int, tail.groups())) != (gaps, old, unproven):
        out.append("what the owner reads does not match the rows")
    if not re.search(r"## Last month's test\n\n.*heard in \d+ hours?, in plain words: \".*\"", page):
        out.append("no monthly test with who heard, when and in what words")
    if re.search(r"(?i)\b(january|february|march|april|may|june|july|august|september|october|november|december)\b|\b20\d\d-\d\d-\d\d\b|@|https?://", re.sub(r"\b\d{4}-W\d\d\b", "", page)):
        out.append("a date, an address or a link")
    return out


class Recipe(unittest.TestCase):
    def test_it_meets_the_contract_is_registered_in_no_package_and_indexed(self):
        self.assertEqual(validate.check_recipe(RECIPE), [])
        self.assertEqual(validate.check_versions(ROOT), [])
        reg = json.loads((ROOT / "packages.json").read_text(encoding="utf-8"))["packages"]
        self.assertEqual([p["id"] for p in reg].count("know-what-nobody-is-watching"), 1)
        self.assertEqual([p["id"] for p in reg if "know-what-nobody-is-watching" in p.get("recipes", [])], [])
        index = (ROOT / "recipes" / "README.md").read_text(encoding="utf-8")
        self.assertEqual(index.count("(know-what-nobody-is-watching/RECIPE.md)"), 1)
        self.assertNotIn("exception", index.lower())
        self.assertEqual(sorted(p.relative_to(FOLDER).as_posix() for p in FOLDER.rglob("*") if p.is_file()),
                         ["NOTICE.md", "RECIPE.md", "scripts/watched.py", "templates/EXAMPLE_LIST.md"])

    def test_a_warning_goes_to_the_owner_once_with_a_date_to_ask_again(self):
        for words in ("also one that passed, goes to the owner the first time", "a date to ask again", "repeat it only if it changes or gets worse",
                      "beside the list, not on a row", "Read that note at every check, before you report",
                      "The first check that works on or after the date raises it again"):
            self.assertIn(words, RECIPE)
        self.assertEqual(RECIPE.count("the note of warnings sent, "), 2)                 # both lists of what a run reads

    def test_the_owner_sees_only_what_is_new_worse_or_due(self):
        self.assertNotIn("every line from step 5", RECIPE)
        for words in ("each line from step 5 that is new, worse or due again", "the full output of the check stays in the record",
                      'Monday: "New: no limit', 'Tuesday, unchanged: "1 warning waiting', 'Wednesday, the quota is 95% used: "Worse:', 'on Saturday: "Due again:'):
            self.assertIn(words, RECIPE)

    def test_the_rules_are_stated(self):
        text = RECIPE.replace("**", "")
        for phrase in ("A row with no check stays on the list and is shown as a gap and counted", "retirement notices", "Warn early",
                       "a replacement that has been tested", "Never switch by itself", "a successful call within the last two hours, enough credit now, and no shared vendor, account or billing with the primary",
                       "Watch the age of the last good result, not only errors", "restore test", "A change in daily spend", "a day and a week after",
                       "One daily report, also on a good day", "by a route that does not depend on the agent", "Once a month, break one thing on purpose",
                       "in a safe place", "in plain words, with the action", "never seen to fire is unproven", "never removed to make the count smaller",
                       "models, fallbacks, credentials, credit, quotas, backups, scheduled jobs, memory, delivery channels and the monitors themselves"):
            self.assertIn(phrase, text.replace("Models, fallbacks", "models, fallbacks") if phrase.startswith("models") else text)
        steps = re.findall(r"(?m)^(\d+)\. \[([^\]]+)\]", RECIPE)
        self.assertEqual([int(n) for n, _ in steps], list(range(1, 10)))
        self.assertLess(len(RECIPE.splitlines()), 85)

    def test_what_exists_is_linked_and_the_links_resolve(self):
        for target in ("agent-runtime-upgrade/RECIPE.md", "register-recurring-responsibility/RECIPE.md", "stay-current/RECIPE.md",
                       "../../playbooks/coding/CONTROL/WATCHDOG_SETUP.md", "../../playbooks/coding/OPERATIONS/OBSERVABILITY_AND_RECOVERY.md",
                       "../../playbooks/it-cybersecurity/START_HERE.md"):
            self.assertIn("](../%s)" % target if not target.startswith("..") else "](%s)" % target, RECIPE)
        for link in re.findall(r"\]\(([^)#]+)\)", RECIPE):
            self.assertTrue((FOLDER / link).resolve().exists(), link)

    def test_the_wording_is_plain(self):
        for text in (RECIPE, EXAMPLE, SCRIPT.read_text(encoding="utf-8")):
            self.assertNotRegex(text, "[\u2013\u2014]")
            self.assertNotRegex(text, r"#\d+|issue \d")


class Example(unittest.TestCase):
    def test_the_example_keeps_its_own_rules(self):
        self.assertEqual(problems(EXAMPLE), [])

    def test_each_rule_is_refused_by_its_own_message(self):
        cases = {
            "a gap not shown as a gap": ("| none | not set | not known | never | gap | Add a check of the share", "| none | not set | not known | never | ok | Add a check of the share", "not shown as a gap"),
            "a gap that shows a zero": ("| none | not set | not known | never | gap | Add a check of the share", "| none | not set | 0 | never | gap | Add a check of the share", "a gap shows a number"),
            "a row too old marked ok": ("| 26 | 30 | 14 | too old |", "| 26 | 30 | 14 | ok |", "Now says ok and the numbers say too old"),
            "a row never seen to fire marked ok": ("| 26 | 2 | never | unproven |", "| 26 | 2 | never | ok |", "numbers say unproven"),
            "a limit that is not a number": ("| 192 | 70 | 12 | ok |", "| soon | 70 | 12 | ok |", "not a number"),
            "no owner": ("| model | Operations lead |", "| model |  |", "no name, owner or action"),
            "no action": ("Read the notice, ask for a tested replacement, decide the date; nothing is switched by itself", "", "no name, owner or action"),
            "unknown kind": ("| backup | IT lead | Age of", "| files | IT lead | Age of", "unknown kind"),
            "a fallback without a different vendor": ("and a check that its vendor, account and billing differ from the main model's | 2 | 1", "| 2 | 1", "different vendor"),
            "a fallback without a call": ("Hourly test call, balance read, and a check that its vendor, account and billing differ from the main model's | 2 | 1", "Daily balance read, and a check that its vendor, account and billing differ from the main model's | 2 | 1", "recent call, credit"),
            "a fallback checked once a day": ("| 2 | 1 | 20 |", "| 26 | 5 | 20 |", "older than two hours"),
            "a firing before last month's test": ("| 26 | 30 | 14 |", "| 26 | 30 | 60 |", "last month's test"),
            "no restore test": ("Monthly restore of the newest copy into a scratch place", "Monthly look at the copy", "no restore test"),
            "no retirement notices": ("with the provider's retirement notices", "with a list", "retirement notices"),
            "a daily report checked by the agent": ("A scheduler on another service tells the owner when the day's report has not arrived", "The agent tells the owner when it is late", "outside the agent"),
            "no credit row": ("| credit | Finance lead |", "| cost | Finance lead |", "kind of dependency is missing"),
            "counts do not match": ("Rows: 13.", "Rows: 14.", "counts do not match"),
            "owner's summary differs": ("2 rows have no check", "3 rows have no check", "owner reads"),
            "no monthly test": ("heard in 2 hours", "heard", "monthly test"),
            "a date": ("this week.", "this week, since 3 March 2027-03-03.", "a date"),
            "another business": ("# Example Ltd", "# A shop", "no Example Ltd"),
            "a column gone": ("| Owner | Check |", "| Check |", "columns"),
        }
        for name, (old, new, message) in cases.items():
            with self.subTest(name):
                self.assertIn(old, EXAMPLE, "the case does not match the example")
                found = problems(EXAMPLE.replace(old, new, 1))
                self.assertTrue(any(message in f for f in found), (name, found))


def row(**kw):
    r = {"name": "Nightly backup", "kind": "backup", "owner": "IT lead", "check": "Age of the newest good copy", "max_age_hours": 26,
         "last_good": "2027-03-01T06:00:00Z", "last_fired": "2027-02-20T06:00:00Z", "action": "Run the backup by hand"}
    r.update(kw)
    return json.dumps(r) + "\n"


class Script(unittest.TestCase):
    def setUp(self):
        self._dir = tempfile.TemporaryDirectory()
        self.path = Path(self._dir.name) / "list.jsonl"
        self.saved = W.now
        W.now = lambda: datetime.datetime(2027, 3, 1, 12, 0, 0, tzinfo=datetime.timezone.utc)

    def tearDown(self):
        W.now = self.saved
        self._dir.cleanup()

    def cli(self, *lines, raw=None):
        self.path.write_text("".join(lines), encoding="utf-8") if raw is None else self.path.write_bytes(raw)
        out = io.StringIO()
        with contextlib.redirect_stdout(out):
            code = W.main(["check", str(self.path)])
        return code, out.getvalue()

    def test_a_row_with_a_check_a_recent_result_and_a_check_seen_to_fire_passes_in_silence(self):
        self.assertEqual(self.cli(row()), (0, ""))

    def test_a_row_without_a_check_is_a_gap_and_counted(self):
        code, out = self.cli(row(name="Request quota", kind="quota", check="", max_age_hours=0, last_good="", last_fired="", action="Add a check"), row())
        self.assertEqual(code, 1)
        self.assertIn("GAP Request quota (quota), owner IT lead: no check. Then: Add a check", out)
        self.assertEqual(out.splitlines()[-1], "ROWS 2, GAPS 1, OLD 0, UNPROVEN 0, CLOCK 0")
        self.assertNotIn("OLD", out.splitlines()[0])

    def test_a_last_good_result_that_is_too_old_is_listed_with_its_action(self):
        code, out = self.cli(row(last_good="2027-02-28T09:00:00Z"))
        self.assertEqual(code, 1)
        self.assertIn("OLD Nightly backup (backup), owner IT lead: last good result 27 hours ago, too old after 26 hours. Then: Run the backup by hand", out)
        self.assertEqual(out.splitlines()[-1], "ROWS 1, GAPS 0, OLD 1, UNPROVEN 0, CLOCK 0")

    def test_the_limit_itself_is_still_good_and_one_second_past_it_is_not(self):
        self.assertEqual(self.cli(row(last_good="2027-02-28T10:00:00Z"))[0], 0)
        self.assertEqual(self.cli(row(last_good="2027-02-28T09:59:59Z"))[0], 1)

    def test_a_check_that_has_never_a_good_result_is_old_not_quiet(self):
        code, out = self.cli(row(last_good=""))
        self.assertEqual(code, 1)
        self.assertIn("OLD Nightly backup (backup), owner IT lead: no good result recorded", out)

    def test_a_check_never_seen_to_fire_is_listed_as_unproven(self):
        code, out = self.cli(row(last_fired=""))
        self.assertEqual(code, 1)
        self.assertIn("UNPROVEN Nightly backup", out)
        self.assertEqual(out.splitlines()[-1], "ROWS 1, GAPS 0, OLD 0, UNPROVEN 1, CLOCK 0")

    def test_a_time_in_the_future_is_a_clock_problem_not_a_good_result(self):
        code, out = self.cli(row(last_good="2027-03-02T12:00:00Z"))
        self.assertEqual(code, 1)
        self.assertIn("CLOCK Nightly backup", out)
        self.assertIn("last_good is in the future", out)
        self.assertFalse([l for l in out.splitlines() if l.startswith("OLD")])
        self.assertTrue(out.splitlines()[-1].endswith("CLOCK 1"))

    def test_a_firing_in_the_future_does_not_hide_a_result_that_is_too_old(self):
        code, out = self.cli(row(max_age_hours=1, last_good="2027-03-01T09:59:00Z", last_fired="2027-03-01T12:20:00Z"))
        self.assertEqual(code, 1)
        self.assertIn("last_fired is in the future", out)
        self.assertEqual(out.splitlines()[-1], "ROWS 1, GAPS 0, OLD 1, UNPROVEN 0, CLOCK 1")
        self.assertEqual([l.split("Then: ")[1] for l in out.splitlines() if l.startswith("OLD")], ["Run the backup by hand"])

    def test_two_clocks_may_differ_by_five_minutes_and_not_more(self):
        self.assertEqual(self.cli(row(last_good="2027-03-01T12:05:00Z", last_fired="2027-03-01T12:05:00Z")), (0, ""))
        code, out = self.cli(row(last_good="2027-03-01T12:05:01Z", last_fired="2027-03-01T12:05:01Z"))
        self.assertEqual((code, len([l for l in out.splitlines() if l.startswith("CLOCK")])), (1, 2))
        self.assertIn("up to five minutes ahead is allowed", RECIPE)

    def test_a_fallback_is_never_called_good_on_a_call_older_than_two_hours(self):
        """The row of a stale fallback: a call five hours ago, a check seen to fire, a limit of 26 hours."""
        code, out = self.cli(row(kind="fallback", last_good="2027-03-01T07:00:00Z", max_age_hours=26))
        self.assertEqual((code, "list line 1: a fallback counts only with a call in the last 2 hours" in out), (2, True), out)
        self.assertEqual(self.cli(row(kind="fallback", last_good="2027-03-01T10:00:00Z", max_age_hours=3))[0], 2)
        self.assertEqual(self.cli(row(kind="fallback", last_good="2027-03-01T10:00:00Z", max_age_hours=2)), (0, ""))
        self.assertIn("OLD", self.cli(row(kind="fallback", last_good="2027-03-01T09:59:59Z", max_age_hours=2))[1])
        self.assertEqual(self.cli(row(last_good="2027-03-01T07:00:00Z", max_age_hours=26)), (0, ""))  # the limit is for fallbacks only

    def test_bytes_that_are_not_text_are_named_with_their_own_line(self):
        for n in (1, 2, 3):
            good = b"".join(row(name="Row %d" % i).encode() for i in range(1, n))
            self.assertEqual(self.cli(raw=good + b'{"name": "\xff"}\n'), (2, "list line %d: not UTF-8 text\n" % n))

    def test_a_missing_empty_or_cut_off_list_is_an_error_never_a_quiet_day(self):
        out = io.StringIO()
        with contextlib.redirect_stdout(out):
            self.assertEqual(W.main(["check", str(self.path)]), 2)
        self.assertTrue(out.getvalue().startswith("no list at "))
        self.assertEqual(self.cli(raw=b"")[0], 2)
        self.assertEqual(self.cli(raw=row().rstrip("\n").encode())[0], 2)
        self.assertEqual(self.cli(raw=b"\xff\xfe\n")[0], 2)

    def test_a_damaged_row_stops_the_check_and_names_its_line(self):
        for name, bad in {"not json": "nothing\n", "a field twice": row()[:-2] + ', "owner": "x"}\n', "a field missing": '{"name": "x"}\n',
                          "a limit as text": row(max_age_hours="26"), "a bool as the limit": row(max_age_hours=True), "a negative limit": row(max_age_hours=-1),
                          "an unknown kind": row(kind="thing"), "an invalid time": row(last_good="yesterday"), "no owner": row(owner=" "), "no action": row(action=""),
                          "a check with no limit": row(max_age_hours=0), "a control character": row(owner="a\u0007b"), "a constant": row()[:-2] + ', "x": NaN}\n'}.items():
            with self.subTest(name):
                code, out = self.cli(row(name="First"), bad.replace("Nightly backup", "Second") if '"name"' in bad and "Nightly" in bad else bad)
                self.assertEqual((code, out.startswith("list line 2: ")), (2, True), out)

    def test_two_rows_with_the_same_name_are_refused(self):
        code, out = self.cli(row(), row())
        self.assertEqual((code, "list line 2: the name is used twice" in out), (2, True))

    def test_a_text_field_cannot_forge_a_line(self):
        code, out = self.cli(row(name="x\nGAP forged", last_good=""))
        self.assertEqual(code, 2)
        code, out = self.cli(row(action="Do this GAP forged (model), owner x: no check", last_good=""))
        self.assertEqual(len([l for l in out.splitlines() if l.startswith("GAP")]), 0)

    def test_the_script_reads_one_file_and_sends_nothing(self):
        text = SCRIPT.read_text(encoding="utf-8")
        for word in ("socket", "urllib", "http.client", "smtplib", "subprocess", "os.system", "requests"):
            self.assertNotIn(word, text)
        self.assertLess(len(text.splitlines()), 150)

    def test_the_example_list_of_a_business_is_read_as_the_same_rows(self):
        """Each row of the example page, written as the script reads it, gives the status that the page shows."""
        rows, _ = rows_of(EXAMPLE)
        lines = []
        for name, kind, owner, check, limit, good, fired, now, then in rows:
            hours = lambda h: (W.now() - datetime.timedelta(hours=int(h))).strftime("%Y-%m-%dT%H:%M:%SZ")
            lines.append(row(name=name, kind=kind, owner=owner, check="" if check == "none" else check, max_age_hours=24 if check == "none" else int(limit), action=then,
                             last_good="" if check == "none" else hours(good), last_fired="" if fired == "never" else hours(int(fired) * 24)))
        code, out = self.cli(*lines)
        self.assertEqual(code, 1)
        for name, kind, owner, check, limit, good, fired, now, then in rows:
            shown = [l for l in out.splitlines() if l.startswith(("GAP", "OLD", "UNPROVEN")) and (" " + name + " (") in l]
            expected = {"gap": "GAP", "too old": "OLD", "unproven": "UNPROVEN", "ok": None}[now]
            self.assertEqual([s.split(" ")[0] for s in shown], [expected] if expected else [], name)


if __name__ == "__main__":
    unittest.main()
