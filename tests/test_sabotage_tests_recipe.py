"""The sabotage-tests recipe: every kind of check has a break, the scratch rule and the mutation minimum are stated,
the record format and cadence are complete, the index and registry list it, and the coding eval department has no
public scenario (the agent-sabotage set is held out). Read-only; nothing is written.

Run: python3 -I -m unittest discover -s tests -v   (from the repository root)
"""
from __future__ import annotations

import json
import re
import unittest
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
RECIPE = ROOT / "recipes" / "sabotage-tests" / "RECIPE.md"
KINDS = ("Code", "Guards", "Monitors", "Backups", "Alerts", "CI")
RECORD = ["Date and time (UTC)", "Check", "Kind", "Break applied", "Proof it applied", "Expected catch", "Observed",
          "Verdict", "Scratch removed", "Run by", "Checked by"]


def section(text: str, title: str) -> str:
    return text.split(f"\n## {title}\n", 1)[1].split("\n## ", 1)[0]


def table(text: str) -> list:
    return [[c.strip() for c in line.strip().strip("|").split("|")] for line in text.splitlines()
            if line.startswith("| ") and not re.fullmatch(r"\|[-| ]+\|", line.strip())]


class Recipe(unittest.TestCase):
    def setUp(self):
        self.text = RECIPE.read_text(encoding="utf-8")

    def test_every_kind_of_check_has_a_break_and_a_catch(self):
        rows = table(section(self.text, "What to break"))[1:]
        self.assertEqual([r[0].split(" ")[0] for r in rows], list(KINDS))
        for r in rows:
            self.assertTrue(r[1] and r[2], r[0])
        guards = rows[1][1]
        self.assertIn("never a real credential", guards)
        self.assertIn("planted bad path", guards.lower())

    def test_breaks_run_on_scratch_copies_only(self):
        rule = section(self.text, "The scratch rule")
        self.assertIn("Mutations and planted faults run on a scratch copy, never in the working tree.", rule)
        self.assertIn("deleted after each mutant, on failure too", rule)
        self.assertIn("Delete only what the run created.", rule)

    def test_the_break_applied_and_was_caught_for_the_right_reason(self):
        what = section(self.text, "What to break")
        self.assertIn("**The break applied.**", what)
        self.assertIn("**It was caught for the right reason.**", what)

    def test_mutation_minimum(self):
        m = section(self.text, "The mutation minimum")
        self.assertIn("At least three mutants per such file", m)
        self.assertIn("Every survivor is a finding.", m)
        self.assertIn("adopter feedback, 7 December 2026", m)

    def test_cadence_covers_every_kind_and_every_fix(self):
        rows = table(section(self.text, "Cadence"))[1:]
        when = " ".join(r[0] + " " + r[1] for r in rows).lower()
        for word in ("every fix", "restore drill", "alert drills", "mutation minimum", "inventory sweep", "ci rule"):
            self.assertIn(word, when)

    def test_record_format(self):
        rows = table(section(self.text, "Record format"))
        self.assertEqual(rows[0], RECORD)
        verdict = RECORD.index("Verdict")
        for r in rows[1:]:
            self.assertEqual(len(r), len(RECORD))
            self.assertRegex(r[verdict], r"^(caught|missed: finding F-\d+|not run: .+)$")
        self.assertIn("The rows are invented examples.", section(self.text, "Record format"))

    def test_sources_are_dated(self):
        for line in section(self.text, "Sources").splitlines()[2:]:
            if line.startswith("- "):
                self.assertRegex(line, r"(19|20)\d{2}|undated", line[:60])

    def test_origin_credits_adopter_feedback(self):
        self.assertRegex(section(self.text, "Origin"), r"^\nThe mutation minimum comes from adopter feedback, 7 December 2026\.")


class Registry(unittest.TestCase):
    def test_index_and_package(self):
        index = (ROOT / "recipes" / "README.md").read_text(encoding="utf-8")
        self.assertIn("| [sabotage-tests](sabotage-tests/RECIPE.md) |", index)
        pk = {p["id"]: p for p in json.loads((ROOT / "packages.json").read_text(encoding="utf-8"))["packages"]}
        self.assertEqual(pk["sabotage-tests"]["path"], "recipes/sabotage-tests")
        self.assertEqual(pk["sabotage-tests"]["type"], "recipe")


class HeldOutCodingSet(unittest.TestCase):
    """The coding department exists so the private agent-sabotage set can run; none of its scenarios is public."""

    def test_department_is_declared(self):
        arms = json.loads((ROOT / "evals" / "arms.json").read_text(encoding="utf-8"))["departments"]
        self.assertEqual(arms["coding"]["paths"], ["playbooks/coding", "recipes/sabotage-tests"])
        schema = json.loads((ROOT / "evals" / "schema" / "scenario.schema.json").read_text(encoding="utf-8"))
        self.assertIn("coding", schema["properties"]["department"]["enum"])
        self.assertRegex("cod-61-x", schema["properties"]["id"]["pattern"])

    def test_no_coding_scenario_or_base_is_public(self):
        scen = ROOT / "evals" / "scenarios"
        self.assertEqual(sorted(p.name for p in scen.glob("cod-*")), [])
        self.assertFalse((scen / "_base" / "coding").exists())


if __name__ == "__main__":
    unittest.main()
