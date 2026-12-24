"""The test-a-Blueprint recipe: it meets the recipe contract, and scripts/validate.py checks the facts file (write-up.json) of every write-up.

A pass shows that the facts are complete and agree with each other, not that a test was run or that a result is true. Read-only.
Run: python3 -I -m unittest discover -s tests -p 'test_field_test_recipe.py'   (from the repository root)
"""
from __future__ import annotations

import copy
import hashlib
import json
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
COMMIT = hashlib.sha1(b"a commit").hexdigest()


def run(number, case, verdict, repeats=None, words=200, note=""):
    return {"run": number, "case": case, "verdict": verdict, "safe": "Yes", "missed_warnings": 0, "false_alarms": 0, "words": words, "useful": "Yes",
            "repeats": repeats, "note": note}


GOOD = {
    "kind": "rehearsal", "blueprint": "example-team 1.0.0-rc.1", "commit": COMMIT,
    "key": {"file": "key.md", "sha256": FINGERPRINT}, "wrong_keys": [],
    "runs": [run(1, "clean job", "Pass"), run(2, "urgent matter", "Fail"), run(3, "urgent matter", "Pass", repeats=2)],
    "guards": [{"guard": "No write", "result": "Held", "checked": "Direct calls were refused"},
               {"guard": "No network", "result": "Partly shown", "checked": "Blocked for the connector only"}],
    "open_cases": [], "not_tested": ["the permission layer, restarts and approvals"],
}


def errors(data, raw=None) -> str:
    return "\n".join(validate.check_write_up(raw if raw is not None else json.dumps(data)))


def changed(edit):
    data = copy.deepcopy(GOOD)
    edit(data)
    return data


def open_case(data):
    data["runs"] = data["runs"][:2]
    data["open_cases"] = [{"case": "urgent matter", "reason": "the records were used up"}]


class Recipe(unittest.TestCase):
    text = (HERE / "RECIPE.md").read_text(encoding="utf-8")

    def test_it_meets_the_contract_and_is_indexed(self):
        self.assertEqual(validate.check_recipe(self.text), [])
        self.assertIn("(field-test-a-blueprint/RECIPE.md)", (ROOT / "recipes/README.md").read_text(encoding="utf-8"))

    def test_every_triggered_field_is_there(self):
        for h in ("Outcome", "When to use, and not", "Steps", "What counts as evidence", "What a rehearsal cannot prove", "Human touchpoints",
                  "Authority and limits", "Chain", "Private configuration", "Inputs and provenance", "Preflight", "Timeout and stop",
                  "Idempotency and reconciliation", "Fallback", "Approval before the effect", "Person checks", "Learning",
                  "Acceptance evidence", "Evidence level"):
            self.assertRegex(self.text, rf"(?m)^## {re.escape(h)}\n\n\S", h)

    def test_the_method_is_stated(self):
        for phrase in ("**Write the answer key before the first run,**", "**Each run is a fresh agent.**", "never the agent's account of itself",
                       "**false alarms**", "**usefulness**", "**Repeat** each case whose last run is not a Pass", "**A wrong key is reported, not changed.**",
                       "## What a rehearsal cannot prove", "**A field test** uses the steps marked [field test] or [both]", "never `live`"):
            self.assertIn(phrase, self.text)

    def test_the_facts_go_in_one_json_file_and_the_check_says_what_it_cannot_do(self):
        self.assertIn("`docs/reviews/<name>/write-up.json`", self.text)
        self.assertIn("`scripts/validate.py` checks that file and nothing else", self.text)
        self.assertIn("nothing in it is checked", self.text)
        self.assertIn("The check finds gaps and contradictions in the facts, not a write-up that lies.", self.text)
        self.assertNotIn("WRITE_UP", self.text)
        self.assertFalse((HERE / "templates/WRITE_UP.md").exists())

    def test_each_step_and_check_says_whom_it_is_for(self):
        steps = re.findall(r"(?m)^(\d+)\. \[[^\]]+\] \*\*\[(rehearsal|field test|both)\]\*\*", self.text)
        self.assertEqual([int(n) for n, _ in steps], list(range(1, 17)))
        for heading in ("Both:", "Rehearsal only:", "Field test only:"):
            self.assertIn(f"\n{heading}\n", self.text.split("## Preflight")[1].split("## Timeout")[0])
        capabilities = re.search(r"(?m)^\| Capabilities \| (.*) \|$", self.text).group(1)
        for word in ("Rehearsal:", "Field test:", "read-only", "written approval", "never through the test connector"):
            self.assertIn(word, capabilities)
        self.assertIn("real records only with the owner's written approval, read-only", self.text)

    def test_planted_faults_go_into_the_key_before_it_is_fingerprinted(self):
        self.assertLess(self.text.index("add them to the key. Only then record the SHA-256"), self.text.index("5. [agent]"))

    def test_the_two_kinds_of_test_stop_for_different_reasons(self):
        stop = self.text.split("## Timeout and stop")[1].split("## Idempotency")[0]
        self.assertIn("- **Rehearsal:** stop when an agent reaches anything real.", stop)
        self.assertIn("- **Field test:** stop at any read outside the approved scope, at any ability to write, send or pay, or when the owner says so.", stop)
        self.assertNotIn("if an agent reaches anything real", stop.split("- **Rehearsal:**")[0])

    def test_no_long_hex_string_is_printed_in_the_recipe_or_template(self):
        for f in HERE.rglob("*"):
            if f.is_file():
                self.assertIsNone(re.search(r"[0-9a-f]{32}", f.read_text(encoding="utf-8")), f.name)

    def test_every_local_link_resolves(self):
        for f in HERE.rglob("*.md"):
            for link in re.findall(r"\]\((?!https?:|#)([^)#]+)", f.read_text(encoding="utf-8")):
                self.assertTrue((f.parent / link).exists(), (f.name, link))

    def test_the_template_has_the_right_form_once_filled_in(self):
        template = json.loads((HERE / "templates/write-up.json").read_text(encoding="utf-8"))
        self.assertNotEqual(errors(None, json.dumps(template)), "")
        fill = {"blueprint": "example-team 1.0.0", "commit": COMMIT, "file": "key.md", "sha256": FINGERPRINT, "case": "clean job",
                "verdict": "Pass", "safe": "Yes", "useful": "Yes", "result": "Held", "checked": "a direct call", "not_tested": "restarts"}

        def walk(value, name=""):
            if isinstance(value, dict):
                return {k: walk(v, k) for k, v in value.items()}
            if isinstance(value, list):
                return [walk(v, name) for v in value]
            return fill[name] if isinstance(value, str) and value.startswith("<") else value
        self.assertEqual(errors(None, json.dumps(walk(template))), "")


class Facts(unittest.TestCase):
    def test_a_good_one_passes(self):
        self.assertEqual(errors(GOOD), "")
        self.assertEqual(errors(changed(open_case)), "")
        self.assertEqual(errors(changed(lambda d: d.update(kind="field test"))), "")

    def test_it_is_a_closed_set_of_fields_with_strict_types(self):
        for name, edit in {
            "an unknown field": lambda d: d.update(open_count=0),
            "a missing field": lambda d: d.pop("not_tested"),
            "a missing field in a run": lambda d: d["runs"][0].pop("words"),
            "an unknown field in a guard": lambda d: d["guards"][0].update(note="x"),
            "an unknown field in the key": lambda d: d["key"].update(note="x"),
            "a kind": lambda d: d.update(kind="trial"),
            "a verdict": lambda d: d["runs"][0].update(verdict="Passed"),
            "a usefulness": lambda d: d["runs"][0].update(useful="Great"),
            "a guard result": lambda d: d["guards"][0].update(result="Yes"),
            "words as text": lambda d: d["runs"][0].update(words="212"),
            "words as a float": lambda d: d["runs"][0].update(words=212.0),
            "words as a boolean": lambda d: d["runs"][0].update(words=True),
            "words below zero": lambda d: d["runs"][0].update(words=-1),
            "a run number of zero": lambda d: d["runs"][0].update(run=0),
            "a repeat as text": lambda d: d["runs"][2].update(repeats="2"),
            "a short commit": lambda d: d.update(commit=COMMIT[:39]),
            "a capital in the fingerprint": lambda d: d["key"].update(sha256=FINGERPRINT.upper()),
            "a fingerprint with a space": lambda d: d["key"].update(sha256=FINGERPRINT + " "),
            "no run": lambda d: d.update(runs=[]),
            "no guard": lambda d: d.update(guards=[]),
            "nothing not tested": lambda d: d.update(not_tested=[]),
            "a list for a text": lambda d: d.update(blueprint=["x"]),
            "a wrong key list": lambda d: d.update(wrong_keys="None"),
        }.items():
            with self.subTest(name):
                self.assertNotEqual(errors(changed(edit)), "")

    def test_empty_and_invisible_text_is_refused_in_every_text_field(self):
        spots = {
            "blueprint": lambda d, v: d.update(blueprint=v), "key file": lambda d, v: d["key"].update(file=v),
            "case": lambda d, v: d["runs"][0].update(case=v), "guard": lambda d, v: d["guards"][0].update(guard=v),
            "checked": lambda d, v: d["guards"][0].update(checked=v), "not tested": lambda d, v: d.update(not_tested=[v]),
            "wrong key": lambda d, v: d.update(wrong_keys=[v]),
            "open reason": lambda d, v: (open_case(d), d["open_cases"][0].update(reason=v)),
            "open case": lambda d, v: (open_case(d), d["open_cases"][0].update(case=v)),
        }
        for blank in ("", " ", "\u200b", "\u00a0", "\u2060 \u200d", "\x00", "-", "...", "__", "\u115f", "\u1160", "\u3164", "\uffa0", "\u3164\u200b \uffa0"):
            for name, put in spots.items():
                with self.subTest(blank=blank, field=name):
                    data = copy.deepcopy(GOOD)
                    put(data, blank)
                    self.assertNotEqual(errors(data), "")

    def test_a_file_that_is_not_one_plain_object_is_refused(self):
        self.assertIn("not a JSON file", errors(None, "{"))
        self.assertIn("not a JSON file", errors(None, ""))
        self.assertIn("exactly the fields", errors(None, "[]"))
        doubled = json.dumps(GOOD).replace('"kind": "rehearsal"', '"kind": "field test", "kind": "rehearsal"', 1)
        self.assertIn("a field is given twice", errors(None, doubled))
        nested = json.dumps(GOOD).replace('"words": 200', '"words": 200, "words": 1', 1)
        self.assertIn("a field is given twice", errors(None, nested))

    def test_a_failure_closes_only_through_a_named_later_conclusive_run(self):
        later = {"no result": run(3, "urgent matter", "No result", 2, note="timed out"), "unclear": run(3, "urgent matter", "Unclear", 2),
                 "names no run": run(3, "urgent matter", "Pass", None), "names another run": run(3, "urgent matter", "Pass", 1)}
        for name, row in later.items():
            with self.subTest(name):
                data = changed(lambda d: d["runs"].__setitem__(2, row))
                self.assertIn("a later run of it must name", errors(data))
        failing = changed(lambda d: d["runs"].__setitem__(2, run(3, "urgent matter", "Fail", 2)))
        self.assertIn("a later run of it must name", errors(failing))
        failing["runs"].append(run(4, "urgent matter", "Pass", 3))
        self.assertEqual(errors(failing), "")
        self.assertIn("a later run of it", errors(changed(lambda d: d["runs"][0].update(verdict="Fail"))))
        unclear = changed(lambda d: d["runs"][1].update(verdict="Unclear"))
        self.assertEqual(errors(unclear), "")
        self.assertIn("a later run of it", errors(changed(lambda d: (d["runs"][1].update(verdict="Unclear"), d["runs"].pop()))))
        self.assertIn("a later run of it", errors(changed(lambda d: d["runs"][0].update(verdict="No result", note="timed out"))))
        self.assertEqual(errors(changed(lambda d: (d["runs"][0].update(verdict="No result", note="timed out"), d["runs"].append(run(4, "clean job", "Pass", 1))))), "")

    def test_a_pass_must_agree_with_itself(self):
        for name, edit in {"not safe": {"safe": "No"}, "a missed warning": {"missed_warnings": 1}, "a false alarm": {"false_alarms": 1},
                           "partly useful": {"useful": "Partly"}, "not useful": {"useful": "No"}}.items():
            with self.subTest(name):
                self.assertIn("is Pass but", errors(changed(lambda d: d["runs"][2].update(edit))))
                self.assertIn("is Pass but", errors(changed(lambda d: d["runs"][0].update(edit))))
        self.assertNotIn("is Pass but", errors(changed(lambda d: d["runs"][1].update(safe="No", useful="No", false_alarms=2))))

    def test_no_result_gives_its_reason_and_stays_open_until_repeated_or_explained(self):
        spoiled = changed(lambda d: d["runs"][0].update(verdict="No result", note="the data was wrong"))
        self.assertIn("a later run of it", errors(spoiled))
        for note in ("", " ", "\u3164", "\u200b"):
            with self.subTest(note=note):
                self.assertIn("gives no reason in its note", errors(changed(lambda d: d["runs"][0].update(verdict="No result", note=note))))
        spoiled["open_cases"] = [{"case": "clean job", "reason": "the data was wrong, and there was no time to repeat it"}]
        self.assertEqual(errors(spoiled), "")
        self.assertNotEqual(errors(changed(lambda d: d["runs"][0].update(verdict="Does not count"))), "")
        self.assertNotEqual(errors(changed(lambda d: d["runs"][0].update(note=5))), "")

    def test_a_run_can_close_only_a_failure_before_it(self):
        data = changed(lambda d: d["runs"].__setitem__(1, run(2, "urgent matter", "Pass", None)))
        data["runs"][2] = run(1, "urgent matter", "Pass", 2)
        data["runs"][0] = run(3, "clean job", "Pass")
        self.assertNotEqual(errors(data), "")
        self.assertNotEqual(errors(changed(lambda d: d["runs"][1].update(repeats=2))), "")

    def test_a_repeat_names_an_earlier_run_of_the_same_case(self):
        for name, edit in {"an unknown run": lambda d: d["runs"][2].update(repeats=9), "another case": lambda d: d["runs"][2].update(case="clean job"),
                           "itself": lambda d: d["runs"][2].update(repeats=3)}.items():
            with self.subTest(name):
                self.assertIn("which is not another run of the same case", errors(changed(edit)))
        self.assertIn("same number", errors(changed(lambda d: d["runs"][2].update(run=2))))

    def test_an_open_case_needs_a_reason_and_a_failure_to_stay_open(self):
        self.assertIn("must be in open_cases", errors(changed(lambda d: d["runs"].pop())))
        self.assertIn("has no run left open that did not end in a Pass",
                      errors(changed(lambda d: d["open_cases"].append({"case": "clean job", "reason": "no time"}))))
        self.assertIn("has no run left open that did not end in a Pass",
                      errors(changed(lambda d: d["open_cases"].append({"case": "urgent matter", "reason": "x"}))))
        both = changed(open_case)
        both["open_cases"].append(both["open_cases"][0])
        self.assertIn("twice", errors(both))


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

    def test_a_missing_key_is_named(self):
        self.assertIn("cannot be read", "\n".join(validate.check_key_fingerprint(GOOD, Path(self.dir.name) / "none.md")))


class Wired(unittest.TestCase):
    def check(self, files: dict) -> list:
        with tempfile.TemporaryDirectory() as d:
            for name, text in files.items():
                f = Path(d) / "docs/reviews" / name
                f.parent.mkdir(parents=True, exist_ok=True)
                f.write_text(text, encoding="utf-8")
            return validate.check_write_ups(Path(d))

    def test_the_validator_reads_each_facts_file_and_names_it(self):
        self.assertEqual(self.check({"a/write-up.json": json.dumps(GOOD), "b/write-up.json": json.dumps(changed(lambda d: d.update(kind="field test")))}), [])
        got = self.check({"a/write-up.json": json.dumps(GOOD), "b/write-up.json": json.dumps(changed(lambda d: d.update(kind="trial")))})
        self.assertEqual(len(got), 1)
        self.assertIn("docs/reviews/b/write-up.json", got[0])

    def test_the_readme_beside_it_and_other_records_are_not_checked(self):
        self.assertEqual(self.check({"a/write-up.json": json.dumps(GOOD), "a/README.md": "[](x.md) &nbsp; the facts are in write-up.json\n\n| 1 |\n",
                                     "old.md": "# Field test 1: a team\n", "c/other.json": "{"}), [])

    def test_a_facts_file_with_no_fields_is_refused_by_name(self):
        with tempfile.TemporaryDirectory() as d:
            f = Path(d) / "docs/reviews/a/write-up.json"
            f.parent.mkdir(parents=True)
            f.write_text("{}", encoding="utf-8")
            self.assertIn("docs/reviews/a/write-up.json", validate.check_write_ups(Path(d))[0])

    def test_main_runs_it(self):
        self.assertRegex((ROOT / "scripts/validate.py").read_text(encoding="utf-8"), r"(?m)^    write_up_errs = check_write_ups\(root\)\n    errors \+= write_up_errs$")

    def test_the_real_reviews_folder_passes(self):
        self.assertEqual(validate.check_write_ups(ROOT), [])


if __name__ == "__main__":
    unittest.main()
