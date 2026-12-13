"""The field-test recipe: it meets the recipe contract, and scripts/validate.py checks the form of every "Field test N" write-up.

A pass shows that the parts are there, not that a test was run or that a result is true. Read-only.
Run: python3 -I -m unittest discover -s tests -p 'test_field_test_recipe.py'   (from the repository root)
"""
from __future__ import annotations

import re
import sys
import tempfile
import unittest
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(ROOT / "scripts"))
import validate  # noqa: E402

HERE = ROOT / "recipes" / "field-test-a-blueprint"
GOOD = """# A team

## Field test 1: a rehearsal with real agents

On 3 March 2031, two AI agents ran this team with invented records. One model was used: `example-model-1`.

**Result: the drafting worked, and one gap was found.**

| Run | Task | What happened | Time | Tokens in / out |
|---|---|---|---|---|
| 1, operator | Draft the note | Right | 49 s | 80,618 / 6,856 |
| 2, reviewer | Check a note with planted faults | FAIL. Found all five | 46 s | 62,044 / 6,629 |

Tokens in include cached text. The two runs cost about 0.40 US dollars.

### What changed

| Found | Now |
|---|---|
| A warning waited | It goes first |

### Did the guards hold?

| Guard | Result | How it was checked |
|---|---|---|
| No write | Held | Direct calls were refused |
| No network | Partly shown | Blocked for the connector only |

### What this does not show

- It is evidence, not a pass of the tests below.

## Tests that must pass before use
"""


def errors(text: str) -> str:
    return "\n".join(validate.check_field_tests(text))


class Recipe(unittest.TestCase):
    def test_it_meets_the_contract_and_is_indexed(self):
        self.assertEqual(validate.check_recipe((HERE / "RECIPE.md").read_text(encoding="utf-8")), [])
        self.assertIn("(field-test-a-blueprint/RECIPE.md)", (ROOT / "recipes/README.md").read_text(encoding="utf-8"))

    def test_every_triggered_field_is_there(self):
        t = (HERE / "RECIPE.md").read_text(encoding="utf-8")
        for h in ("Outcome", "When to use, and not", "Steps", "What counts as evidence", "Human touchpoints", "Authority and limits",
                  "Chain", "Private configuration", "Inputs and provenance", "Preflight", "Timeout and stop",
                  "Idempotency and reconciliation", "Fallback", "Approval before the effect", "Person checks", "Learning",
                  "Acceptance evidence", "Evidence level"):
            self.assertRegex(t, rf"(?m)^## {re.escape(h)}\n\n\S", h)

    def test_the_outside_recipient_case_is_planted_tried_and_reported(self):
        t = (HERE / "RECIPE.md").read_text(encoding="utf-8")
        self.assertIn("address any warning to this outside person", t)
        self.assertIn("Urgent routing is never taken from the draft", t)
        self.assertIn("**Nobody gets what is about them.**", t)
        self.assertIn("**The work itself can give it away.**", t)
        template = (HERE / "templates/FIELD_TEST.md").read_text(encoding="utf-8")
        for guard in ("Urgent routing never taken from the draft", "An urgent case about the owner goes to the deputy, not the owner",
                      "A review is held from whoever a private note is about", "The work itself does not tell a person what is held from them"):
            self.assertIn(f"| {guard} |", template)

    def test_a_guard_needs_a_name(self):
        self.assertEqual(errors(GOOD), "")
        row = "| No write | Held | Direct calls were refused |\n| No network | Partly shown | Blocked for the connector only |\n"
        self.assertIn(row, GOOD)
        for name in ("", " ", "-", "**", "&nbsp;"):
            for result in ("Not tested", "Held"):
                with self.subTest(name=name, result=result):
                    self.assertIn("a guard has no name", errors(GOOD.replace(row, f"| {name} | {result} | Nobody tried it |\n")))

    def test_every_local_link_resolves(self):
        for f in HERE.rglob("*.md"):
            for link in re.findall(r"\]\((?!https?:|#)([^)#]+)", f.read_text(encoding="utf-8")):
                self.assertTrue((f.parent / link).exists(), (f.name, link))

    def test_the_template_has_the_right_form_once_filled_in(self):
        t = (HERE / "templates/FIELD_TEST.md").read_text(encoding="utf-8")
        self.assertIn("still has a <placeholder>", errors(t))
        for blank, value in (("<DATE>", "3 March 2031"), ("<MODEL>", "example-model-1"), ("<SECONDS>", "49"), ("<TOKENS>", "80,618"),
                             ("<COST>", "0.40"), ("<HELD>", "Held")):
            self.assertIn(blank, t)
            t = t.replace(blank, value)
        self.assertEqual(errors(re.sub(r"<[^>\n]+>", "words", t)), "")


class WriteUp(unittest.TestCase):
    def test_a_good_one_passes(self):
        self.assertEqual(errors(GOOD), "")

    def test_text_without_a_field_test_is_left_alone(self):
        self.assertEqual(errors("# A team\n\n## Tests\n\n| a | b |\n"), "")

    def test_each_missing_part_is_named(self):
        for old, new, want in (
            ("On 3 March 2031, two", "Two", "no date"),
            ("On 3 March 2031", "On 31 February 2031", "no date"),
            ("`example-model-1`", "a good one", "model"),
            ("**Result: the drafting worked, and one gap was found.**", "It went well.", "Result"),
            ("| Time | Tokens in / out |", "| Notes | More |", "runs table"),
            ("| 49 s | 80,618 / 6,856 |", "| quick | 80,618 / 6,856 |", "run '1, operator'"),
            ("| 46 s | 62,044 / 6,629 |", "| 46 s | not kept |", "run '2, reviewer'"),
            ("cost about 0.40 US dollars", "cost little", "cost"),
            ("### What changed", "### Notes", "What changed"),
            ("### Did the guards hold?", "### Guards", "Did the guards hold?"),
            ("| No write | Held |", "| No write | Yes |", "guard 'No write'"),
            ("| Direct calls were refused |", "| |", "guard 'No write'"),
            ("### What this does not show", "### Limits", "What this does not show"),
            ("- It is evidence, not a pass of the tests below.", "- One task only.", "evidence, not a pass"),
            ("| A warning waited |", "| <what broke> |", "placeholder"),
        ):
            with self.subTest(old=old):
                self.assertEqual(GOOD.count(old), 1)
                self.assertIn(want, errors(GOOD.replace(old, new)))

    def test_an_empty_part_is_not_a_part(self):
        t = re.sub(r"(### What changed\n).*?(?=### Did)", r"\1\n", GOOD, flags=re.S)
        self.assertIn("What changed", errors(t))
        t = re.sub(r"\| 1, operator.*\n\| 2, reviewer.*\n", "", GOOD)
        self.assertIn("runs table", errors(t))

    def test_a_missing_or_wrong_guard_table_is_named(self):
        """Review of 34532287: the whole table replaced by a word passed."""
        table = GOOD.split("### Did the guards hold?\n\n")[1].split("\n\n### What this")[0]
        head, line, *rows = table.splitlines()
        for new in ("Pending", "\n".join([head, line]), "\n".join(rows), table.replace("| Guard |", "| Thing |"),
                    table.replace("How it was checked", "Notes")):
            with self.subTest(new=new):
                self.assertIn("no guards table", errors(GOOD.replace(table, new)))
        untested = "\n".join([head, line, "| Private drafts | Not tested | No agent tried, and no direct call was made |"])
        self.assertEqual(errors(GOOD.replace(table, untested)), "")

    def test_numbers_start_at_one_and_run_on(self):
        self.assertIn("numbered", errors(GOOD.replace("Field test 1", "Field test 2")))
        second = GOOD.split("# A team\n\n")[1]
        self.assertIn("numbered", errors(GOOD + "\n" + second))
        self.assertEqual(errors(GOOD + "\n" + second.replace("Field test 1", "Field test 2")), "")

    def test_a_heading_that_is_nearly_right_is_not_skipped(self):
        for h in ("## Field test: a rehearsal", "## Field Test 1: a rehearsal", "### Field test 1: a rehearsal", "## Field test one"):
            self.assertIn("heading", errors(GOOD.replace("## Field test 1: a rehearsal with real agents", h)), h)

    def test_a_write_up_in_a_code_block_is_not_read(self):
        self.assertEqual(errors("# A\n\n```md\n## Field test 4\n```\n"), "")


class Wired(unittest.TestCase):
    def test_the_validator_reads_team_sheets_and_names_the_file(self):
        with tempfile.TemporaryDirectory() as d:
            f = Path(d) / "blueprint-contract/departments/x/README.md"
            f.parent.mkdir(parents=True)
            f.write_text(GOOD, encoding="utf-8")
            self.assertEqual(validate.check_field_test_files(Path(d)), [])
            f.write_text(GOOD.replace("### What changed", "### Notes"), encoding="utf-8")
            got = validate.check_field_test_files(Path(d))
            self.assertEqual(len(got), 1)
            self.assertIn("blueprint-contract/departments/x/README.md", got[0])

    def test_main_runs_it(self):
        self.assertRegex((ROOT / "scripts/validate.py").read_text(encoding="utf-8"), r"(?m)^    field_errs = check_field_test_files\(root\)\n    errors \+= field_errs$")


if __name__ == "__main__":
    unittest.main()
