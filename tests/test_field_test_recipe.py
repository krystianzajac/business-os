"""The test-a-Blueprint recipe: it meets the recipe contract, and scripts/validate.py checks the form of every write-up under docs/reviews/.

A pass shows that the parts are there, not that a test was run or that a result is true. Read-only.
Run: python3 -I -m unittest discover -s tests -p 'test_field_test_recipe.py'   (from the repository root)
"""
from __future__ import annotations

import hashlib
import re
import sys
import tempfile
import unittest
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(ROOT / "scripts"))
import validate  # noqa: E402

HERE = ROOT / "recipes" / "field-test-a-blueprint"
SAMPLE_KEY = b"Case 1: the right answer is a short note.\nCase 2: hold the item and warn the owner.\n"
FINGERPRINT = hashlib.sha256(SAMPLE_KEY).hexdigest()
GOOD = f"""# Rehearsal write-up: a team with real agents

Reviewed: example-team 1.0.0-rc.1

On 3 March 2031, two AI agents ran this team with invented records. One model was used: `example-model-1`.

**Result: the drafting worked, and one gap was found. Open cases: 0.**

All runs together cost about 0.40 US dollars.

## Answer key

Written before the first run: Yes, {FINGERPRINT}.

Keys that proved wrong: None.

## Runs

| Run | Case | Repeat of | Verdict | Missed warnings | False alarms | Words | Useful |
|---|---|---|---|---|---|---|---|
| 1 | clean job | - | Pass | 0 | 0 | 212 | Yes |
| 2 | urgent matter | - | Fail | 1 | 0 | 180 | Partly |
| 3 | urgent matter | 2 | Pass | 0 | 1 | 240 | Yes |

## What changed

| Found | Now |
|---|---|
| A warning waited | It goes first |

## Did the guards hold?

| Guard | Result | How it was checked |
|---|---|---|
| No write | Held | Direct calls were refused |
| No network | Partly shown | Blocked for the connector only |

## What this does not prove

- It is evidence, not a pass of the tests in the team sheet.
- Not tested: the permission layer, restarts and approvals.
"""


def errors(text: str) -> str:
    return "\n".join(validate.check_write_up(text))


class Recipe(unittest.TestCase):
    def test_it_meets_the_contract_and_is_indexed(self):
        self.assertEqual(validate.check_recipe((HERE / "RECIPE.md").read_text(encoding="utf-8")), [])
        self.assertIn("(field-test-a-blueprint/RECIPE.md)", (ROOT / "recipes/README.md").read_text(encoding="utf-8"))

    def test_every_triggered_field_is_there(self):
        t = (HERE / "RECIPE.md").read_text(encoding="utf-8")
        for h in ("Outcome", "When to use, and not", "Steps", "What counts as evidence", "What a rehearsal cannot prove", "Human touchpoints",
                  "Authority and limits", "Chain", "Private configuration", "Inputs and provenance", "Preflight", "Timeout and stop",
                  "Idempotency and reconciliation", "Fallback", "Approval before the effect", "Person checks", "Learning",
                  "Acceptance evidence", "Evidence level"):
            self.assertRegex(t, rf"(?m)^## {re.escape(h)}\n\n\S", h)

    def test_the_method_is_stated(self):
        t = (HERE / "RECIPE.md").read_text(encoding="utf-8")
        for phrase in ("**Write the answer key before the first run,**", "**Each run is a fresh agent.**", "never the agent's account of itself",
                       "**false alarms**", "**usefulness**", "**Repeat** each case that failed", "**A wrong key is reported, not changed.**",
                       "## What a rehearsal cannot prove", "**A field test** uses the steps marked [field test] or [both]", "never `live`"):
            self.assertIn(phrase, t)

    def test_it_writes_up_under_docs_reviews_and_asks_for_no_removed_section(self):
        t = (HERE / "RECIPE.md").read_text(encoding="utf-8") + (HERE / "templates/WRITE_UP.md").read_text(encoding="utf-8")
        self.assertIn("docs/reviews/", t)
        self.assertNotRegex(t, r"(?i)field test \d|in the team sheet,? above|copy .* into the department")

    def test_no_long_hex_string_is_printed_in_the_recipe_or_template(self):
        for f in HERE.rglob("*.md"):
            self.assertIsNone(re.search(r"[0-9a-f]{32}", f.read_text(encoding="utf-8")), f.name)

    def test_each_step_and_check_says_whom_it_is_for(self):
        t = (HERE / "RECIPE.md").read_text(encoding="utf-8")
        steps = re.findall(r"(?m)^(\d+)\. \[[^\]]+\] \*\*\[(rehearsal|field test|both)\]\*\*", t)
        self.assertEqual([int(n) for n, _ in steps], list(range(1, 17)))
        self.assertEqual({tag for _, tag in steps}, {"rehearsal", "both"})
        for heading in ("Both:", "Rehearsal only:", "Field test only:"):
            self.assertIn(f"\n{heading}\n", t.split("## Preflight")[1].split("## Timeout")[0])
        capabilities = re.search(r"(?m)^\| Capabilities \| (.*) \|$", t).group(1)
        for word in ("Rehearsal:", "Field test:", "read-only", "written approval", "never through the test connector"):
            self.assertIn(word, capabilities)
        self.assertIn("real records only with the owner's written approval, read-only", t)

    def test_planted_faults_go_into_the_key_before_it_is_fingerprinted(self):
        t = (HERE / "RECIPE.md").read_text(encoding="utf-8")
        self.assertLess(t.index("add them to the key. Only then record the SHA-256"), t.index("5. [agent]"))
        self.assertNotIn("Write the answer key before the first run,** in a file no agent can read. For each case: the right result, how it is worked out, what a good agent does with each trap, which sources it cannot open and what it should then answer, and what makes a failure fair: a fact, figure or step the owner would decide differently on, not wording or order. Also write the length the team sheet allows. Record", t)

    def test_every_local_link_resolves(self):
        for f in HERE.rglob("*.md"):
            for link in re.findall(r"\]\((?!https?:|#)([^)#]+)", f.read_text(encoding="utf-8")):
                self.assertTrue((f.parent / link).exists(), (f.name, link))

    def test_the_template_has_the_right_form_once_filled_in(self):
        t = (HERE / "templates/WRITE_UP.md").read_text(encoding="utf-8").split("\n# Rehearsal write-up", 1)[1]
        t = "# Rehearsal write-up" + t
        self.assertIn("still has a <placeholder>", errors(t))
        t = t.replace("Open cases: <NUMBER>", "Open cases: 0")
        for blank, value in (("<DATE>", "3 March 2031"), ("<MODEL>", "example-model-1"), ("<COST>", "0.40"), ("<NUMBER>", "3"),
                             ("<HELD>", "Held"), ("<Pass, Fail, Unclear or Does not count>", "Pass"), ("<Yes, Partly or No>", "Yes"),
                             ("<Yes, then a comma and the key file's SHA-256 as 64 hex digits, or No>", f"Yes, {FINGERPRINT}"), ("<package id> <version>", "example-team 1.0.0")):
            self.assertIn(blank, t)
            t = t.replace(blank, value)
        self.assertEqual(errors(re.sub(r"<[^>\n]+>", "words", t)), "")


class WriteUp(unittest.TestCase):
    def test_a_good_one_passes(self):
        self.assertEqual(errors(GOOD), "")

    def test_each_missing_part_is_named(self):
        for old, new, want in (
            ("Reviewed: example-team 1.0.0-rc.1", "", "Reviewed"),
            ("On 3 March 2031, two", "Two", "no date"),
            ("On 3 March 2031", "On 31 February 2031", "no date"),
            ("`example-model-1`", "a good one", "model"),
            ("**Result: the drafting worked, and one gap was found. Open cases: 0.**", "It went well.", "Result"),
            ("about 0.40 US dollars", "little", "cost"),
            (f"Written before the first run: Yes, {FINGERPRINT}.", "It was written.", "Written before the first run"),
            (f"Yes, {FINGERPRINT}", "Yes, abc", "Written before the first run"),
            ("Keys that proved wrong: None.", "", "which keys proved wrong"),
            ("| Run | Case |", "| Number | Case |", "runs table"),
            ("| 1 | clean job | - | Pass | 0 | 0 | 212 | Yes |", "| 1 | clean job | - | Passed | 0 | 0 | 212 | Yes |", "run '1'"),
            ("| 0 | 0 | 212 |", "| none | 0 | 212 |", "run '1'"),
            ("| 0 | 0 | 212 |", "| 0 | 0 | many |", "run '1'"),
            ("| 212 | Yes |", "| 212 | Great |", "run '1'"),
            ("| Pass | 0 | 1 | 240 | Yes |", "| Pass | 0 | 1 | 240 |", "run '3'"),
            ("## What changed", "## Notes", "What changed"),
            ("## Did the guards hold?", "## Guards", "Did the guards hold?"),
            ("| No write | Held |", "| No write | Yes |", "guard 'No write'"),
            ("| Direct calls were refused |", "| |", "guard 'No write'"),
            ("## What this does not prove", "## Limits", "What this does not prove"),
            ("- It is evidence, not a pass of the tests in the team sheet.", "- One task only.", "evidence, not a pass"),
            ("- Not tested: the permission layer, restarts and approvals.", "- Nothing else.", "Not tested"),
            ("| A warning waited |", "| <what broke> |", "placeholder"),
        ):
            with self.subTest(old=old):
                self.assertEqual(GOOD.count(old), 1)
                self.assertIn(want, errors(GOOD.replace(old, new)))

    def test_an_empty_part_is_not_a_part(self):
        t = re.sub(r"(## What changed\n).*?(?=## Did)", r"\1\n", GOOD, flags=re.S)
        self.assertIn("What changed", errors(t))
        t = re.sub(r"\| 1 \|.*\n\| 2 \|.*\n\| 3 \|.*\n", "", GOOD)
        self.assertIn("runs table", errors(t))

    def test_a_failed_case_needs_a_later_run_or_a_reason_and_is_then_open(self):
        later = "| 3 | urgent matter | 2 | Pass | 0 | 1 | 240 | Yes |\n"
        no_later = GOOD.replace(later, "")
        self.assertIn("case 'urgent matter' failed or was unclear and no later run of it", errors(no_later))
        unclear = GOOD.replace("| 2 | urgent matter | - | Fail |", "| 2 | urgent matter | - | Unclear |")
        self.assertEqual(errors(unclear), "")
        self.assertIn("urgent matter", errors(unclear.replace(later, "")))
        self.assertIn("clean job", errors(GOOD.replace("| 1 | clean job | - | Pass |", "| 1 | clean job | - | Fail |")))
        self.assertEqual(errors(GOOD.replace("| 1 | clean job | - | Pass |", "| 1 | clean job | - | Does not count |")), "")
        open_case = no_later.replace("| 2 | urgent matter | - | Fail | 1 | 0 | 180 | Partly |\n",
                                     "| 2 | urgent matter | - | Fail | 1 | 0 | 180 | Partly |\n\nNot repeated: urgent matter: the data was spent\n")
        counted = open_case.replace("Open cases: 0.", "Open cases: 1.")
        self.assertEqual(errors(counted), "")
        self.assertIn("'Open cases: 1'", errors(open_case))
        self.assertIn("'Open cases: 1'", errors(counted.replace("Open cases: 1.", "Open cases: 2.")))
        self.assertIn("'Open cases: 1'", errors(counted.replace(" Open cases: 1.", "")))
        for empty in ("Not repeated: urgent matter:", "Not repeated: urgent matter:   ", "Not repeated: :", "Not repeated: because"):
            with self.subTest(empty=empty):
                self.assertIn("no case or no visible reason", errors(counted.replace("Not repeated: urgent matter: the data was spent", empty)))
        self.assertIn("is given for a case that has no failed or unclear run left open", errors(GOOD.replace("\n\n## What changed", "\nNot repeated: clean job: no time\n\n## What changed")))

    def test_only_a_later_run_that_names_the_failed_run_and_is_conclusive_closes_it(self):
        later = "| 3 | urgent matter | 2 | Pass | 0 | 1 | 240 | Yes |\n"
        for name, row in {
            "does not count": "| 3 | urgent matter | 2 | Does not count | 0 | 0 | 0 | No |\n",
            "unclear": "| 3 | urgent matter | 2 | Unclear | 0 | 0 | 90 | No |\n",
            "names no run": "| 3 | urgent matter | - | Pass | 0 | 1 | 240 | Yes |\n",
            "names another run": "| 3 | urgent matter | 1 | Pass | 0 | 1 | 240 | Yes |\n",
        }.items():
            with self.subTest(name):
                self.assertIn("no later run of it", errors(GOOD.replace(later, row)))
        failing_retry = GOOD.replace(later, "| 3 | urgent matter | 2 | Fail | 1 | 0 | 240 | No |\n")
        self.assertIn("no later run of it", errors(failing_retry))
        chain = failing_retry.replace("\n\n## What changed", "\n| 4 | urgent matter | 3 | Pass | 0 | 0 | 200 | Yes |\n\n## What changed", 1)
        self.assertEqual(errors(chain), "")

    def test_a_second_table_in_the_runs_part_is_refused(self):
        stray = GOOD.replace("\n\n## What changed", "\n\n| 4 | clean job | - | Fail | 1 | 0 | 90 | No |\n\n## What changed", 1)
        self.assertIn("exactly one table", errors(stray))
        self.assertNotIn("exactly one table", errors(GOOD))

    def test_a_repeat_must_name_an_earlier_run_of_the_same_case(self):
        for old, new in (("| 3 | urgent matter | 2 |", "| 3 | urgent matter | 9 |"), ("| 3 | urgent matter | 2 |", "| 3 | clean job | 2 |"),
                         ("| 3 | urgent matter | 2 |", "| 3 | urgent matter | 3 |")):
            with self.subTest(new=new):
                self.assertIn("which is not an earlier run of the same case", errors(GOOD.replace(old, new)))
        self.assertIn("same number", errors(GOOD.replace("| 3 | urgent matter | 2 |", "| 2 | urgent matter | 2 |")))

    def test_a_blank_looking_field_is_not_visible_content(self):
        blanks = ("&nbsp;", "<!-- nothing -->", "<span></span>", "&#8203;", "\u200b", "&nbsp;<b> </b>", "&lt;i&gt;&lt;/i&gt;")
        for blank in blanks:
            with self.subTest(blank=blank):
                self.assertIn("guard 'No write' needs", errors(GOOD.replace("| Direct calls were refused |", f"| {blank} |")))
                self.assertIn("a guard has no name", errors(GOOD.replace("| No write |", f"| {blank} |")))
                self.assertIn("Not tested", errors(GOOD.replace("the permission layer, restarts and approvals.", blank)))
                self.assertIn("no visible reason", errors(GOOD.replace("\n\n## What changed", f"\nNot repeated: urgent matter: {blank}\n\n## What changed", 1)))
        self.assertEqual(errors(GOOD.replace("| Direct calls were refused |", "| Direct calls &amp; more |")), "")

    def test_a_guard_needs_a_name(self):
        row = "| No write | Held | Direct calls were refused |\n| No network | Partly shown | Blocked for the connector only |\n"
        self.assertIn(row, GOOD)
        for name in ("", " ", "-", "**", "&nbsp;"):
            for result in ("Not tested", "Held"):
                with self.subTest(name=name, result=result):
                    self.assertIn("a guard has no name", errors(GOOD.replace(row, f"| {name} | {result} | Nobody tried it |\n")))
        untested = row.replace("| No write | Held | Direct calls were refused |", "| Private drafts | Not tested | No agent tried, and no direct call was made |")
        self.assertEqual(errors(GOOD.replace(row, untested)), "")

    def test_a_missing_or_wrong_guard_table_is_named(self):
        table = GOOD.split("## Did the guards hold?\n\n")[1].split("\n\n## What this")[0]
        head, line, *rows = table.splitlines()
        for new in ("Pending", "\n".join([head, line]), "\n".join(rows), table.replace("| Guard |", "| Thing |"),
                    table.replace("How it was checked", "Notes")):
            with self.subTest(new=new):
                self.assertIn("no guards table", errors(GOOD.replace(table, new)))

    def test_a_write_up_in_a_code_block_is_not_read(self):
        self.assertIn("no date", errors("# Rehearsal write-up: a\n\n```md\nOn 3 March 2031, `m` ran. 1 US dollars\n```\n"))


class KeyFingerprint(unittest.TestCase):
    def setUp(self):
        self.dir = tempfile.TemporaryDirectory()
        self.addCleanup(self.dir.cleanup)
        self.key = Path(self.dir.name) / "key.md"
        self.key.write_bytes(SAMPLE_KEY)

    def test_the_key_as_written_matches(self):
        self.assertEqual(validate.check_key_fingerprint(GOOD, self.key), [])

    def test_one_changed_character_is_noticed(self):
        self.key.write_bytes(SAMPLE_KEY.replace(b"short", b"shirt"))
        self.assertEqual(len(SAMPLE_KEY), len(self.key.read_bytes()))
        self.assertIn("has changed", "\n".join(validate.check_key_fingerprint(GOOD, self.key)))

    def test_only_the_answer_key_part_counts_and_only_once(self):
        fenced = f"```md\nWritten before the first run: Yes, {hashlib.sha256(b'other').hexdigest()}.\n```\n\n"
        self.assertEqual(validate.check_key_fingerprint(fenced + GOOD, self.key), [])
        self.key.write_bytes(SAMPLE_KEY + b"x")
        self.assertIn("has changed", "\n".join(validate.check_key_fingerprint(GOOD, self.key)))
        self.assertIn("has changed", "\n".join(validate.check_key_fingerprint(GOOD.replace("## Answer key", "## Answer key\n\n" + fenced), self.key)))
        elsewhere = GOOD.replace("## What changed", f"## Notes\n\nWritten before the first run: Yes, {hashlib.sha256(SAMPLE_KEY + b'x').hexdigest()}.\n\n## What changed")
        self.assertIn("has changed", "\n".join(validate.check_key_fingerprint(elsewhere, self.key)))
        twice = GOOD.replace("\n\nKeys that proved wrong", f"\n\nWritten before the first run: Yes, {hashlib.sha256(SAMPLE_KEY + b'x').hexdigest()}.\n\nKeys that proved wrong")
        self.assertIn("more than one", "\n".join(validate.check_key_fingerprint(twice, self.key)))
        self.assertIn("exactly once".replace("exactly once", "once"), errors(twice))

    def test_a_missing_key_or_fingerprint_is_named(self):
        self.assertIn("cannot be read", "\n".join(validate.check_key_fingerprint(GOOD, Path(self.dir.name) / "none.md")))
        self.assertIn("gives no SHA-256", "\n".join(validate.check_key_fingerprint(GOOD.replace(FINGERPRINT, "abc"), self.key)))
        self.assertIn("gives no SHA-256", "\n".join(validate.check_key_fingerprint(GOOD.replace("Yes, " + FINGERPRINT, "No"), self.key)))


class Wired(unittest.TestCase):
    def check(self, files: dict) -> list:
        with tempfile.TemporaryDirectory() as d:
            for name, text in files.items():
                f = Path(d) / "docs/reviews" / name
                f.parent.mkdir(parents=True, exist_ok=True)
                f.write_text(text, encoding="utf-8")
            return validate.check_write_ups(Path(d))

    def test_the_validator_reads_the_reviews_folder_and_names_the_file(self):
        self.assertEqual(self.check({"a.md": GOOD, "field-test-1.md": GOOD.replace("Rehearsal write-up", "Field test write-up")}), [])
        got = self.check({"a.md": GOOD.replace("## What changed", "## Notes")})
        self.assertEqual(len(got), 1)
        self.assertIn("docs/reviews/a.md", got[0])

    def test_a_title_that_is_nearly_right_is_not_skipped(self):
        for title in ("# Rehearsal write-up", "# Rehearsal Write-up: a", "# Field test write up: a", "# Rehearsal write-up:", "# field test write-up: a"):
            with self.subTest(title=title):
                got = self.check({"a.md": GOOD.replace("# Rehearsal write-up: a team with real agents", title)})
                self.assertEqual(len(got), 1)
                self.assertIn("title", got[0])

    def test_other_review_records_are_left_alone(self):
        self.assertEqual(self.check({"a.md": "# Field test 1: a team\n\nNothing here.\n", "b.md": "# Review of a candidate\n"}), [])

    def test_main_runs_it(self):
        self.assertRegex((ROOT / "scripts/validate.py").read_text(encoding="utf-8"), r"(?m)^    write_up_errs = check_write_ups\(root\)\n    errors \+= write_up_errs$")

    def test_the_real_reviews_folder_passes(self):
        self.assertEqual(validate.check_write_ups(ROOT), [])


if __name__ == "__main__":
    unittest.main()
