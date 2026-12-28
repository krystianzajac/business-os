"""The monthly search visibility report recipe: it states its rules, and its invented example keeps them. A changed example must be refused.

Run: python3 -I -B -m unittest discover -s tests -p test_monthly_search_visibility_report.py
"""
from __future__ import annotations

import datetime
import json
import re
import unittest
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
FOLDER = ROOT / "recipes" / "monthly-search-visibility-report"
TEXT = (FOLDER / "RECIPE.md").read_text(encoding="utf-8")
EXAMPLE = (FOLDER / "templates" / "EXAMPLE_REPORT.md").read_text(encoding="utf-8")


def days(a, b):
    return (datetime.date.fromisoformat(b) - datetime.date.fromisoformat(a)).days


def section(page, name):
    found = re.search(r"^## %s.*?\n(.*?)(?=^## |\Z)" % re.escape(name), page, re.M | re.S)
    return found.group(1) if found else ""


def rows(text):
    return [[c.strip() for c in line.strip("|").split("|")] for line in text.splitlines() if line.startswith("|") and not line.startswith("|---")][1:]


def problems(page):
    """What is wrong with the example page, as a list of words; empty when it keeps every rule. It reads the page as the owner gets it."""
    found = []
    date = re.search(r"^Report date: (\S+?)\.", page, re.M).group(1)
    headline = re.search(r"^\*\*Headline: (.*)\*\*$", page, re.M).group(1)
    grid = rows(section(page, "Did"))
    cells = [re.fullmatch(r"(\d+) of (\d+)", c) for r in grid for c in r[1:]]
    if not cells or None in cells:
        found.append("every cell reads n of m")
        return found
    seen, total = sum(int(c.group(1)) for c in cells), sum(int(c.group(2)) for c in cells)
    if any(int(c.group(1)) > int(c.group(2)) or int(c.group(2)) < 3 for c in cells):
        found.append("each question is asked at least three times")
    if "%d of %d" % (seen, total) not in headline:
        found.append("the headline counts do not add up")
    facts = section(page, "Facts")
    sums = re.search(r"(\d+) questions x (\d+) services x (\d+) = (\d+) asks", facts)
    if not sums or int(sums.group(4)) != total or int(sums.group(1)) * int(sums.group(2)) * int(sums.group(3)) != total or int(sums.group(1)) != len(grid) or int(sums.group(2)) != len(section(page, "Did").splitlines()[1].split("|")) - 3:
        found.append("the number of asks does not match the table")
    if not re.search(r"Not asked: \w", facts) or "AI services asked" not in facts:
        found.append("which AI services were asked")
    if not re.search(r"\bnot\b|missing|cannot|could not", headline) and not re.search(r"\bbut\b", headline):
        found.append("the headline must name the good and the bad")
    gap = section(page, "What could not")
    d = re.search(r"Search data: no data\. Last successful look: (\S+?)\. The gap is (\d+) days\.", gap)
    if not d or int(d.group(2)) != days(d.group(1), date) or days(d.group(1), date) <= 0:
        found.append("the gap does not match the date of the last successful look")
    if re.search(r"\b0 (visits|sign-ups|clicks)\b", page):
        found.append("missing data written as zero")
    proposals = rows(section(page, "Proposals"))
    declared = re.search(r"^## Proposals \((\d+), at most 5\)", page, re.M)
    if not declared or int(declared.group(1)) != len(proposals) or len(proposals) > 5 or any(not r[1] for r in proposals):
        found.append("at most five proposals, each with an owner")
    for r in rows(section(page, "Still open")):
        if r[2] != "%d days" % days(r[1], date):
            found.append("age of an open proposal")
    if re.search(r"\b(because|due to|caused|as a result of)\b", page):
        found.append("a cause is claimed")
    if "ai-ready-website report of" not in facts or "not run again" not in facts:
        found.append("the technical state comes from the ai-ready-website report")
    if len(page.splitlines()) > 60:
        found.append("longer than a screen and a half")
    return found


class Recipe(unittest.TestCase):
    def test_the_example_keeps_every_rule(self):
        self.assertEqual(problems(EXAMPLE), [])
        self.assertIn("3 of 24", EXAMPLE)

    def test_the_reader_sees_each_question_in_full_and_not_only_its_number(self):
        rows = [r for r in EXAMPLE.splitlines() if r.startswith("| q")]
        self.assertEqual(len(rows), 4)
        for r in rows:
            self.assertRegex(r, r"^\| q\d( \(new\))? [A-Z][^|]{10,}\? \|")

    def test_a_changed_example_is_refused(self):
        def changed(old, new):
            self.assertEqual(EXAMPLE.count(old), 1, old)
            return problems(EXAMPLE.replace(old, new))
        self.assertIn("each question is asked at least three times", changed("near Tarnford? | 1 of 3 | 0 of 3 |", "near Tarnford? | 1 of 1 | 0 of 3 |"))
        self.assertIn("every cell reads n of m", changed("near Tarnford? | 1 of 3 | 0 of 3 |", "near Tarnford? | yes | 0 of 3 |"))
        self.assertIn("the headline counts do not add up", changed("Example Ltd do? | 2 of 3 |", "Example Ltd do? | 1 of 3 |"))
        self.assertIn("the number of asks does not match the table", changed("= 24 asks", "= 25 asks"))
        self.assertIn("the gap does not match the date of the last successful look", changed("The gap is 52 days", "The gap is 0 days"))
        self.assertIn("the gap does not match the date of the last successful look", changed("2026-11-14", "2026-12-14"))
        self.assertIn("the headline must name the good and the bad", changed("passes its technical checks, but Example Ltd appeared", "passes its technical checks and Example Ltd appeared"))
        self.assertIn("at most five proposals, each with an owner", changed("| web lead |", "|  |"))
        self.assertIn("at most five proposals, each with an owner", changed("## Proposals (2, at most 5)", "## Proposals (3, at most 5)"))
        self.assertIn("age of an open proposal", changed("63 days", "30 days"))
        self.assertIn("a cause is claimed", changed("This report does not say why the number is low.", "The number is low because of the new layout."))
        self.assertIn("which AI services were asked", changed("Not asked: Service C.", ""))
        self.assertIn("the technical state comes from the ai-ready-website report", changed("(not run again)", ""))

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
        files = sorted(p.relative_to(FOLDER).as_posix() for p in FOLDER.rglob("*") if p.is_file())
        self.assertEqual(files, ["NOTICE.md", "RECIPE.md", "templates/EXAMPLE_REPORT.md"])
        for name in files:
            self.assertNotRegex((FOLDER / name).read_text(encoding="utf-8"), "[\\u2013\\u2014]", name)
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
