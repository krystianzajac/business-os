"""The monthly search visibility report recipe: it states its rules, and its invented example keeps them. A changed example must be refused.

Run: python3 -I -B -m unittest discover -s tests -p test_monthly_search_visibility_report.py
"""
from __future__ import annotations

import copy
import datetime
import json
import re
import unittest
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
FOLDER = ROOT / "recipes" / "monthly-search-visibility-report"
TEXT = (FOLDER / "RECIPE.md").read_text(encoding="utf-8")
EXAMPLE = json.loads(re.search(r"```json\n(.*?)\n```", TEXT, re.S).group(1))


def days(a, b):
    return (datetime.date.fromisoformat(b) - datetime.date.fromisoformat(a)).days


def problems(e):
    """What is wrong with a filled-in example, as a list of words; empty when it keeps every rule."""
    found = []
    asked = e["services"]["asked"]
    questions = sorted({r["q"] for r in e["results"]})
    if len(asked) != len(set(asked)) or set(asked) & set(e["services"]["not_asked"]):
        found.append("services")
    if {r["service"] for r in e["results"]} != set(asked):
        found.append("a result for a service that was not asked, or none for one that was")
    if len(e["results"]) != len(questions) * len(asked):
        found.append("every question must be asked of every service")
    for r in e["results"]:
        if r["of"] != e["per_question"] or e["per_question"] < 3:
            found.append("each question is asked at least three times, alike")
        if not 0 <= r["appeared"] <= r["of"]:
            found.append("appeared out of range")
    total, seen = sum(r["of"] for r in e["results"]), sum(r["appeared"] for r in e["results"])
    if "%d of %d" % (seen, total) not in e["headline"] or "%d of %d" % (seen, total) != e["bad"].replace("appeared in ", ""):
        found.append("the headline counts do not add up")
    if e["good"] not in e["headline"] or e["bad"] not in e["headline"]:
        found.append("the headline must name the good and the bad")
    if any(c["id"] not in questions for c in e["question_set"]["changed"]):
        found.append("a changed question is not in the set")
    d = e["search_data"]
    if d["status"] == "no data" and (d["gap_days"] != days(d["last_success"], e["report_date"]) or d["last_success"] >= e["report_date"]):
        found.append("the gap does not match the date of the last successful look")
    if d["status"] != "no data" and not d.get("last_success"):
        found.append("data without a date")
    if len(e["proposals"]) > 5 or any(not p["owner"] for p in e["proposals"]):
        found.append("at most five proposals, each with an owner")
    for o in e["open"]:
        if o["age_days"] != days(o["opened"], e["report_date"]):
            found.append("age of an open proposal")
    if re.search(r"\b(because|due to|caused|so that)\b", e["headline"] + " ".join(p["what"] for p in e["proposals"])) or e["causes"] != "none claimed":
        found.append("a cause is claimed")
    if e["technical"]["source"] != "ai-ready-website report" or not e["technical"]["date"]:
        found.append("the technical state comes from the ai-ready-website report, with its date")
    return found


class Recipe(unittest.TestCase):
    def test_the_example_keeps_every_rule(self):
        self.assertEqual(problems(EXAMPLE), [])
        self.assertEqual(sum(r["of"] for r in EXAMPLE["results"]), 24)
        self.assertEqual(sum(r["appeared"] for r in EXAMPLE["results"]), 3)

    def test_a_changed_example_is_refused(self):
        def changed(edit):
            e = copy.deepcopy(EXAMPLE)
            edit(e)
            return problems(e)
        self.assertIn("each question is asked at least three times, alike", changed(lambda e: e["results"][0].update(of=1)))
        self.assertIn("the headline counts do not add up", changed(lambda e: e["results"][0].update(appeared=0)))
        self.assertIn("the headline must name the good and the bad", changed(lambda e: e.update(headline="Example Ltd appeared in 3 of 24 sampled answers.")))
        self.assertIn("the gap does not match the date of the last successful look", changed(lambda e: e["search_data"].update(gap_days=0)))
        self.assertIn("at most five proposals, each with an owner", changed(lambda e: e["proposals"].append({"what": "x", "owner": ""})))
        self.assertIn("at most five proposals, each with an owner", changed(lambda e: e.update(proposals=e["proposals"] * 3)))
        self.assertIn("age of an open proposal", changed(lambda e: e["open"][0].update(age_days=3)))
        self.assertIn("a cause is claimed", changed(lambda e: e.update(causes="the new page layout")))
        self.assertIn("every question must be asked of every service", changed(lambda e: e["results"].pop()))
        self.assertIn("services", changed(lambda e: e["services"]["not_asked"].append("Service A")))

    def test_the_recipe_states_its_rules(self):
        for words, why in (("| Status | draft-only |", "not draft-only"), ("**Authority, here:** none from this recipe.", "authority is not denied"),
                           ("It is read-only", "read-only is not stated"), ("Do not run the checks a second time", "the technical checks are repeated"),
                           ("latest `ai-ready-website` report", "the source of the technical state is missing"), ("at least three", "the number of asks is missing"),
                           ("never yes or no", "the form 1 of 3 is missing"), ("added, removed or reworded", "changes to the question set are not marked"),
                           ("which AI services were really asked", "the services asked are not named"), ("Never write zero for missing data", "missing data may become zero"),
                           ("the date of the last successful look", "the date of the last look is missing"), ("at most five proposals, each with an owner", "the proposal limit is missing"),
                           ("its age in days", "the age of open proposals is missing"), ("names the good and the bad together", "the headline rule is missing"),
                           ("never gives a cause", "a cause may be claimed from a small sample"), ("unverified", "referred sign-ups may be believed"),
                           ("Tested offline on invented data", "the evidence line is missing"), ("not used in a business yet", "the evidence line is missing")):
            self.assertIn(words, TEXT, why)

    def test_every_step_says_who_acts_and_the_numbers_run(self):
        steps = re.findall(r"^(\d+)\. \[(agent|agent, person decides|person)\] ", TEXT.split("## Steps")[1].split("\n## ")[0], re.M)
        self.assertEqual([int(n) for n, _ in steps], list(range(1, 9)))
        self.assertIn("\n8. [agent, person decides] Hand the report", TEXT)

    def test_the_folder_is_text_only_and_small_and_without_long_dashes(self):
        self.assertEqual(sorted(p.name for p in FOLDER.iterdir()), ["NOTICE.md", "RECIPE.md"])
        for p in FOLDER.iterdir():
            self.assertNotRegex(p.read_text(encoding="utf-8"), "[–—]", p.name)
        self.assertLess(len(TEXT.splitlines()), 80)

    def test_every_relative_link_resolves(self):
        for link in re.findall(r"\]\(([^)#]+)\)", TEXT):
            self.assertTrue((FOLDER / link).resolve().exists(), link)

    def test_registered_once_in_no_package_list_and_indexed_once(self):
        data = json.loads((ROOT / "packages.json").read_text(encoding="utf-8"))
        found = [p for p in data["packages"] if p["id"] == FOLDER.name]
        self.assertEqual([(p["version"], p["status"], p["requires"]) for p in found], [("0.1.0-rc.1", "candidate", ["recipe-contract"])])
        for p in data["packages"]:
            if p["id"] != FOLDER.name:
                self.assertNotIn(FOLDER.name, json.dumps(p), p["id"])
        self.assertEqual(json.dumps(data["profiles"]).count(FOLDER.name), 0)
        self.assertEqual((ROOT / "recipes" / "README.md").read_text(encoding="utf-8").count("(%s/RECIPE.md)" % FOLDER.name), 1)
        self.assertIn("v0.1.0-rc.1, candidate", TEXT)


if __name__ == "__main__":
    unittest.main()
