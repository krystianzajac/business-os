"""The fact-check recipe: it states its rules, and its invented example keeps them. A changed example must be refused.

Run: python3 -I -B -m unittest discover -s tests -p test_regulatory_content_fact_check.py
"""
from __future__ import annotations

import datetime
import json
import re
import unittest
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
FOLDER = ROOT / "recipes" / "regulatory-content-fact-check"
TEXT = (FOLDER / "RECIPE.md").read_text(encoding="utf-8")
FIELDS = ("Exact sentence", "Who must do it", "Trigger", "Deadline", "Exceptions", "Territory", "In force from", "Last amended", "Edition", "Date checked")
EXAMPLE_FILE = FOLDER / "templates" / "EXAMPLE_FACT_CHECK.md"
EXAMPLE = EXAMPLE_FILE.read_text(encoding="utf-8")
HEDGES = ("can", "may", "might")


def problems(page):
    """What is wrong with the example page, as a list of words; empty when it keeps every rule. It reads the page as a person gets it."""
    found = []
    source = " ".join(re.findall(r"^> (.+)$", page, re.M))
    facts = re.search(r"edition of (\S+)\. Applies in the (.+?) only\. In force from (\S+)\. Last amended (\S+)\.", page)
    if not facts:
        return ["the source does not say its edition, territory and dates"]
    stated = dict(zip(("Edition", "Territory", "In force from", "Last amended"), facts.groups()))
    claims = {}
    for number, body in re.findall(r"^### Claim (\d+)\n(.*?)(?=^### |^Claims: |\Z)", page, re.M | re.S):
        claims[number] = dict(re.findall(r"^- ([^:]+): (.*)$", body, re.M))
    verdicts = {n: c.get("Verdict") for n, c in claims.items()}
    for n, c in claims.items():
        if verdicts[n] not in ("confirmed", "fix", "cannot confirm"):
            found.append("verdict " + n)
        if verdicts[n] == "cannot confirm":
            continue
        if any(not c.get(f) for f in FIELDS):
            found.append("empty field in claim " + n)
        if c.get("Exact sentence", "") not in source:
            found.append("sentence not in source, claim " + n)
        for field, value in stated.items():
            if c.get(field) != value:
                found.append("%s is not the source's, claim %s" % (field.lower(), n))
    line = re.search(r"^Claims: (\d+)\. Confirmed: (\d+)\. Fix: (\d+)\. Cannot confirm: (\d+)\.$", page, re.M)
    counts = tuple(int(x) for x in line.groups()) if line else None
    if counts != (len(claims), *(list(verdicts.values()).count(v) for v in ("confirmed", "fix", "cannot confirm"))):
        found.append("counts")
    waiting = [n for n, v in verdicts.items() if v == "cannot confirm"]
    result = re.search(r"^\*\*Result: (.*)\*\*$", page, re.M)
    expected = "This article waits: claim %s cannot be confirmed, because its source could not be read." % waiting[0] if len(waiting) == 1 else None
    if waiting and (not result or result.group(1) != expected):
        found.append("the result line must name the waiting claim")
    if not waiting and (not result or result.group(1).startswith("This article waits")):
        found.append("the result line must not hold a finished article")
    who = re.search(r"Written by: (.+?)\. Reviewed by: (.+?)(?:,|\.)", page)
    if not who or who.group(1) == who.group(2) or "did not write" not in page or "opened the sources" not in page:
        found.append("the reviewer must be a different one, and open the sources")
    short = re.search(r"^Source sentence: (.+)\n\nPost: (.+)$", page, re.M)
    for word in HEDGES:
        if short and re.search(r"\b%s\b" % word, short.group(1)) and not re.search(r"\b%s\b" % word, short.group(2)):
            found.append("hedge lost: " + word)
    after = re.search(r"^Finished sentence, after: (.+)$", page, re.M)
    before = re.search(r"^Finished sentence, before: (.+)$", page, re.M)
    row = re.search(r"^\| \d+ \| fix \| (.+?) \| (.+?) \| yes \|$", page, re.M)
    if not (row and before and after and row.groups() == (before.group(1), after.group(1))):
        found.append("the finished sentence is not the reviewer's wording")
    day = datetime.date.fromisoformat(stated["In force from"])
    carries = {"who": r"\ban employer\b", "start": r"\bFrom %d %s\b" % (day.day, day.strftime("%B %Y")), "territory": r"\bin the %s\b" % re.escape(stated["Territory"]),
               "condition": r"before work at a height above 3 metres", "whom it leaves out": r"unless a fixed guard rail is in place"}
    for what, words in carries.items():
        if not after or not re.search(words, after.group(1)):
            found.append("the finished sentence lost: " + what)
    fix = re.search(r"^\| 1 \| (.+?) \| (.+?) \| (\d+) \| \[(.)\] \|$", page, re.M)
    if not fix or not after or fix.group(1) in after.group(1).lower() or fix.group(4) != "x" or len(fix.group(2).split(",")) < 3:
        found.append("the fix is not ticked off against the finished copy, or not searched everywhere")
    return found


class Recipe(unittest.TestCase):
    def test_the_example_keeps_every_rule(self):
        self.assertEqual(problems(EXAMPLE), [])
        self.assertIn("Claims: 4. Confirmed: 2. Fix: 1. Cannot confirm: 1.", EXAMPLE)

    def test_a_changed_example_is_refused(self):
        def changed(old, new):
            self.assertEqual(EXAMPLE.count(old), 1, old)
            return problems(EXAMPLE.replace(old, new))
        self.assertIn("empty field in claim 1", changed("- Deadline: before the work", "- Deadline: "))
        self.assertIn("sentence not in source, claim 1", changed("- Exact sentence: An employer must give", "- Exact sentence: Every employer must give"))
        self.assertIn("in force from is not the source's, claim 1", changed("- In force from: 2027-07-01\n- Last amended: 2026-02-10\n- Edition: 2026-03-01\n- Date checked: 2026-12-28\n- Verdict: confirmed\n\n### Claim 2", "- In force from: 2026-02-10\n- Last amended: 2026-02-10\n- Edition: 2026-03-01\n- Date checked: 2026-12-28\n- Verdict: confirmed\n\n### Claim 2"))
        self.assertIn("counts", changed("Confirmed: 2. Fix: 1.", "Confirmed: 3. Fix: 0."))
        self.assertIn("the result line must name the waiting claim", changed("waits: claim 4 cannot", "waits: claim 3 cannot"))
        self.assertIn("the result line must name the waiting claim", changed("**Result: This article waits: claim 4 cannot be confirmed, because its source could not be read.**", "**Result: This article is ready.**"))
        self.assertIn("hedge lost: may", changed("Post: An inspector may ask", "Post: An inspector will ask"))
        self.assertIn("the fix is not ticked off against the finished copy, or not searched everywhere", changed("Finished sentence, after: From 1 July 2027, an employer", "Finished sentence, after: It always needs a harness: an employer"))
        self.assertIn("the fix is not ticked off against the finished copy, or not searched everywhere", changed("| 3 | [x] |", "| 3 | [ ] |"))
        self.assertIn("the reviewer must be a different one, and open the sources", changed("Reviewed by: Reviewer 1", "Reviewed by: Writer 1"))

    def test_each_field_is_compared_with_the_source_and_not_with_another_field(self):
        one = EXAMPLE.replace("- Edition: 2026-03-01", "- Edition: 1999-03-01", 1)
        self.assertEqual(problems(one), ["edition is not the source's, claim 1"])
        for field, value in (("Territory", "Province of Elm"), ("Last amended", "2020-01-01"), ("In force from", "2028-07-01")):
            page = re.sub(r"(### Claim 3\n(?:- .*\n)*?- %s: ).*" % field, r"\g<1>" + value, EXAMPLE)
            self.assertEqual(problems(page), ["%s is not the source's, claim 3" % field.lower()])
        # a law that is amended and comes into force on the same day is no mistake
        same = EXAMPLE.replace("Last amended 2026-02-10", "Last amended 2027-07-01").replace("- Last amended: 2026-02-10", "- Last amended: 2027-07-01")
        self.assertEqual(problems(same), [])

    def test_the_finished_sentence_loses_nothing_of_the_rule(self):
        new = re.search(r"^Finished sentence, after: (.+)$", EXAMPLE, re.M).group(1)
        self.assertEqual(EXAMPLE.count(new), 2)
        for part, what in ((", unless a fixed guard rail is in place", "whom it leaves out"), ("From 1 July 2027, ", "start"), (" in the Province of Tarn", "territory"),
                           ("an employer", "who"), (" before work at a height above 3 metres", "condition")):
            self.assertIn(part, new)
            self.assertIn("the finished sentence lost: " + what, problems(EXAMPLE.replace(new, new.replace(part, ""))))
        self.assertIn("the finished sentence is not the reviewer's wording", problems(EXAMPLE.replace("after: " + new, "after: " + new.replace("each worker", "workers"))))

    def test_the_recipe_states_its_rules(self):
        for words, why in (("| Status | draft-only |", "not draft-only"), ("exact sentence of the source", "the exact sentence is missing"),
                           ("in force from (not the same as last amended)", "in force from is not separate"), ("the edition of a standard", "the edition is missing"),
                           ("the date checked", "the date checked is missing"), ("\"can\" and \"may\" stay", "hedges are not kept"),
                           ("no \"most\", no timeline", "shortened texts may be stronger than the source"), ("the whole text and every derived text", "the search after a correction is missing"),
                           ("one tick per fix", "the fix list is missing"), ("checks the finished copy of every text, not the fix list", "the fix list is not checked against the copy"),
                           ("opens the sources themselves", "the reviewer may use the writer's quotes"), ("The reviewer does not edit", "the reviewer may edit"),
                           ("that claim waits, and so does the article", "an unread source does not hold the article"), ("It gives no legal advice", "legal advice is not excluded"),
                           ("Tested offline on invented data", "the evidence line is missing")):
            self.assertIn(words, TEXT, why)
        self.assertNotIn("used in a business", TEXT, "the recipe says nothing about whether a business has used it")

    def test_every_step_says_who_acts_and_the_numbers_run(self):
        steps = re.findall(r"^(\d+)\. \[(agent|agent, person decides|person)\] ", TEXT.split("## Steps")[1].split("\n## ")[0], re.M)
        self.assertEqual([int(n) for n, _ in steps], list(range(1, 11)))
        self.assertIn("\n10. [agent, person decides] Publish only", TEXT)

    def test_the_folder_is_text_only_and_small_and_without_long_dashes(self):
        files = sorted(p.relative_to(FOLDER).as_posix() for p in FOLDER.rglob("*") if p.is_file())
        self.assertEqual(files, ["NOTICE.md", "RECIPE.md", "templates/EXAMPLE_FACT_CHECK.md"])
        for name in files:
            self.assertNotRegex((FOLDER / name).read_text(encoding="utf-8"), "[\\u2013\\u2014]", name)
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
