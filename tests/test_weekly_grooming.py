"""The weekly-grooming recipe: it meets the recipe contract, states its rules, and its filled-in example keeps its own limits.
The example page is read as a fixed form (headings, labelled lines). A negative case for each limit changes a copy of the
text and must be refused. This shows the example obeys the rules, not that a page works in a business.

Run: python3 -I -B -m unittest discover -s tests -p test_weekly_grooming.py
"""
import json
import re
import sys
import unittest
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(ROOT / "scripts"))
import validate  # noqa: E402

FOLDER = ROOT / "recipes" / "weekly-grooming"
RECIPE = (FOLDER / "RECIPE.md").read_text(encoding="utf-8")
EXAMPLE = (FOLDER / "templates" / "EXAMPLE_PAGE.md").read_text(encoding="utf-8")
FIELDS = ("For", "Costs or blocks", "Recommendation", "Smallest next step", "Your answer")
CHOICES = ("next", "later", "drop")
MONTHS = r"january|february|march|april|june|july|august|september|october|november|december|jan|feb|mar|apr|jun|jul|aug|sep|sept|oct|nov|dec"


def problems(page):
    """What is wrong with an example page, as a list of words. Empty means it keeps its limits."""
    out = []
    items = re.split(r"(?m)^### ", page)[1:]
    if "Example Ltd" not in page.split("\n", 1)[0]:
        out.append("not Example Ltd")
    if not 1 <= len(items) <= 7:
        out.append("not one to seven items")
    for n, item in enumerate(items, 1):
        if not re.match(rf"{n}\. \S", item):
            out.append(f"item {n} is not numbered in order")
        got = {}
        for line in item.split("\n")[1:]:
            m = re.fullmatch(r"- ([A-Za-z ]+): (\S.*)", line)
            if m:
                got[m.group(1)] = m.group(2)
        for f in FIELDS:
            if f not in got:
                out.append(f"item {n} has no '{f}'")
        rec = got.get("Recommendation", "")
        if not rec.split(" ")[0].strip(",.").lower() in CHOICES or "because" not in rec and "was" not in rec and "," not in rec:
            out.append(f"item {n} recommendation is not next, later or drop with a reason")
        if "weeks in a row" in item and not rec.lower().startswith("drop"):
            out.append(f"item {n} was later three weeks in a row and is not proposed for dropping")
    if not re.search(r"(?m)^\d+ others unchanged\.$", page):
        out.append("no count of the others")
    m = re.search(r"Work in progress: (\d+) of (\d+) allowed", page)
    if not m or int(m.group(1)) > int(m.group(2)):
        out.append("work in progress is missing or over the limit")
    for label in ("Finished since last week", "Promised and did not happen", "Waiting longest", "Tidied by the agent"):
        if not re.search(rf"(?m)^- {label}: \S", page):
            out.append(f"no line '{label}'")
    if not re.search(r"Tidied by the agent: \d+ \(", page):
        out.append("tidied things are not counted with their kinds")
    if re.search(rf"(?i)\b({MONTHS})\b|\b\d{{4}}-\d\d-\d\d\b|\b20\d\d\b|\b\d{{1,2}}/\d{{1,2}}\b", page):
        out.append("a date")
    return out


class Recipe(unittest.TestCase):
    def test_it_meets_the_contract_and_is_listed_once_in_no_package(self):
        self.assertEqual(validate.check_recipe(RECIPE), [])
        self.assertEqual(validate.check_versions(ROOT), [])
        reg = json.loads((ROOT / "packages.json").read_text(encoding="utf-8"))["packages"]
        self.assertEqual([p["id"] for p in reg].count("weekly-grooming"), 1)
        for p in reg:
            self.assertNotIn("weekly-grooming", p.get("recipes", []), p["id"])
        self.assertIn("(weekly-grooming/RECIPE.md)", (ROOT / "recipes" / "README.md").read_text(encoding="utf-8"))
        self.assertTrue((FOLDER / "NOTICE.md").is_file())
        self.assertEqual(sorted(p.name for p in FOLDER.rglob("*") if p.is_file()), ["EXAMPLE_PAGE.md", "NOTICE.md", "RECIPE.md"])

    def test_it_is_short_and_has_no_script(self):
        self.assertLess(len(RECIPE.splitlines()), 80)
        self.assertFalse(list(FOLDER.rglob("*.py")) + list(FOLDER.rglob("*.sh")) + list(FOLDER.rglob("*.js")))

    def test_the_rules_are_stated(self):
        for phrase in ("at most seven items", "31 others unchanged", "Never tidy an item that holds a promise", "one answer can bring it back",
                       "A recommendation is not a decision", "nothing changes for it", "Work already authorised carries on",
                       "the date of the page and who decided", "not raised again unless something new", "The owner sets how many items may be in progress",
                       "only the owner moves one out", "three weeks in a row is proposed for dropping", "After two weeks without an answer the agent asks once",
                       "No date is invented", "Estimates only with their basis", "never to decide priorities, money, people or promises",
                       "The retro looks back", "never followed"):
            self.assertIn(phrase, RECIPE.replace("**", ""))
        steps = re.findall(r"(?m)^(\d+)\. \[([^\]]+)\]", RECIPE)
        self.assertEqual([int(n) for n, _ in steps], list(range(1, 9)))
        self.assertEqual([w for _, w in steps if "person" in w], ["person decides"])

    def test_the_wording_is_plain(self):
        for text in (RECIPE, EXAMPLE):
            self.assertNotRegex(text, "[\u2013\u2014]")
            self.assertNotRegex(text, r"#\d+|issue \d")


class Example(unittest.TestCase):
    def test_the_example_keeps_its_own_limits(self):
        self.assertEqual(problems(EXAMPLE), [])

    def test_each_limit_is_refused_when_broken(self):
        item = "### 6. Extra\n- For: x.\n- Costs or blocks: y.\n- Recommendation: later, because z.\n- Smallest next step: w.\n- Your answer: next / later / drop\n\n"
        cases = {
            "eight items": EXAMPLE.replace("## Everything else", item + item.replace("6.", "7.") + item.replace("6.", "8.") + "## Everything else"),
            "no recommendation": EXAMPLE.replace("- Recommendation: next, because it blocks paid", "- Why: next, because it blocks paid"),
            "no next step": EXAMPLE.replace("- Smallest next step: ask the supplier for the quote in writing.\n", ""),
            "no choice": EXAMPLE.replace("Recommendation: drop. It was", "Recommendation: keep. It was"),
            "later three times and not dropped": EXAMPLE.replace("Recommendation: drop. It was", "Recommendation: later. It was"),
            "no count": EXAMPLE.replace("31 others unchanged.", "the rest are fine."),
            "over the limit": EXAMPLE.replace("3 of 4 allowed", "5 of 4 allowed"),
            "a date": EXAMPLE.replace("open for 11 weeks", "open since 3 March"),
            "another business": EXAMPLE.replace("# Example Ltd", "# A shop"),
        }
        for name, page in cases.items():
            with self.subTest(name):
                self.assertNotEqual(page, EXAMPLE)
                self.assertTrue(problems(page), name)

    def test_a_list_of_seven_is_allowed(self):
        item = "### {n}. Extra\n- For: x.\n- Costs or blocks: y.\n- Recommendation: later, because z.\n- Smallest next step: w.\n- Your answer: next / later / drop\n\n"
        page = EXAMPLE.replace("## Everything else", item.format(n=6) + item.format(n=7) + "## Everything else")
        self.assertEqual(problems(page), [])


if __name__ == "__main__":
    unittest.main()
