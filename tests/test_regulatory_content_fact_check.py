"""The fact-check recipe: it states its rules, and its invented example keeps them. A changed example must be refused.

Run: python3 -I -B -m unittest discover -s tests -p test_regulatory_content_fact_check.py
"""
from __future__ import annotations

import copy
import json
import re
import unittest
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
FOLDER = ROOT / "recipes" / "regulatory-content-fact-check"
TEXT = (FOLDER / "RECIPE.md").read_text(encoding="utf-8")
FIELDS = ("quote", "who", "trigger", "deadline", "exceptions", "territory", "in_force_from", "last_amended", "edition", "date_checked")
SOURCE = TEXT.split("Source, edition of 1 March 2026: ")[1].split("\n")[0]
EXAMPLE = json.loads(re.search(r"```json\n(.*?)\n```", TEXT, re.S).group(1))
HEDGES = ("can", "may", "might")


def problems(example, source=SOURCE):
    """What is wrong with a filled-in example, as a list of words; empty when it keeps every rule."""
    found = []
    claims = example["claims"]
    for c in claims:
        if c["verdict"] not in ("confirmed", "fix", "cannot confirm"):
            found.append("verdict " + c["id"])
        if c["verdict"] == "cannot confirm":
            continue
        if any(not c.get(f) for f in FIELDS):
            found.append("empty field " + c["id"])
        if c["quote"] not in source:
            found.append("quote not in source " + c["id"])
        if c["in_force_from"] == c["last_amended"]:
            found.append("in force from is last amended " + c["id"])
    n = example["counts"]
    waiting = sum(c["verdict"] == "cannot confirm" for c in claims)
    if (n["claims"], n["confirmed"], n["fix"], n["waiting"]) != (len(claims), sum(c["verdict"] == "confirmed" for c in claims), sum(c["verdict"] == "fix" for c in claims), waiting):
        found.append("counts")
    if (waiting > 0) != (n["article"] == "waits"):
        found.append("a waiting claim must hold the article")
    s = example["short"]
    quote = next(c["quote"] for c in claims if c["id"] == s["from"])
    for word in HEDGES:
        if re.search(r"\b%s\b" % word, quote) and not re.search(r"\b%s\b" % word, s["text"]):
            found.append("hedge lost: " + word)
    f = example["fix"]
    if f["old"] in f["finished_copy"]:
        found.append("fix not in the finished copy")
    if len(f["searched"]) < 3:
        found.append("not searched everywhere")
    return found


class Recipe(unittest.TestCase):
    def test_the_example_keeps_every_rule(self):
        self.assertEqual(problems(EXAMPLE), [])
        self.assertEqual(EXAMPLE["counts"], {"claims": 4, "confirmed": 2, "fix": 1, "waiting": 1, "article": "waits"})

    def test_a_changed_example_is_refused(self):
        def changed(edit):
            e = copy.deepcopy(EXAMPLE)
            edit(e)
            return problems(e)
        self.assertIn("empty field c1", changed(lambda e: e["claims"][0].update(deadline="")))
        self.assertIn("quote not in source c1", changed(lambda e: e["claims"][0].update(quote="An employer must give each worker a harness.")))
        self.assertIn("in force from is last amended c1", changed(lambda e: e["claims"][0].update(in_force_from="2026-02-10")))
        self.assertIn("counts", changed(lambda e: e["counts"].update(confirmed=3)))
        self.assertIn("a waiting claim must hold the article", changed(lambda e: e["counts"].update(article="goes out")))
        self.assertIn("hedge lost: may", changed(lambda e: e["short"].update(text="An inspector will ask for the harness record.")))
        self.assertIn("fix not in the finished copy", changed(lambda e: e["fix"].update(finished_copy="Summary: work above 3 metres always needs a harness.")))
        self.assertIn("not searched everywhere", changed(lambda e: e["fix"].update(searched=["summary"])))

    def test_the_recipe_states_its_rules(self):
        for words, why in (("| Status | draft-only |", "not draft-only"), ("exact sentence of the source", "the exact sentence is missing"),
                           ("in force from (not the same as last amended)", "in force from is not separate"), ("the edition of a standard", "the edition is missing"),
                           ("the date checked", "the date checked is missing"), ("\"can\" and \"may\" stay", "hedges are not kept"),
                           ("no \"most\", no timeline", "shortened texts may be stronger than the source"), ("the whole text and every derived text", "the search after a correction is missing"),
                           ("one tick per fix", "the fix list is missing"), ("checks the finished copy of every text, not the fix list", "the fix list is not checked against the copy"),
                           ("opens the sources themselves", "the reviewer may use the writer's quotes"), ("The reviewer does not edit", "the reviewer may edit"),
                           ("that claim waits, and so does the article", "an unread source does not hold the article"), ("It gives no legal advice", "legal advice is not excluded"),
                           ("Tested offline on invented data", "the evidence line is missing"), ("not used in a business yet", "the evidence line is missing")):
            self.assertIn(words, TEXT, why)

    def test_every_step_says_who_acts_and_the_numbers_run(self):
        steps = re.findall(r"^(\d+)\. \[(agent|agent, person decides|person)\] ", TEXT.split("## Steps")[1].split("\n## ")[0], re.M)
        self.assertEqual([int(n) for n, _ in steps], list(range(1, 11)))
        self.assertIn("\n10. [agent, person decides] Publish only", TEXT)

    def test_the_folder_is_text_only_and_small_and_without_long_dashes(self):
        self.assertEqual(sorted(p.name for p in FOLDER.iterdir()), ["NOTICE.md", "RECIPE.md"])
        for p in FOLDER.iterdir():
            self.assertNotRegex(p.read_text(encoding="utf-8"), "[–—]", p.name)
        self.assertLess(len(TEXT.splitlines()), 80)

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
