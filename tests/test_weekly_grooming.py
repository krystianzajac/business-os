"""The weekly-grooming recipe: it meets the recipe contract, states its rules, and its filled-in example keeps its own limits.
The example page is read as a fixed form (headings, labelled lines). A negative case for each limit changes a copy of the
text and must be refused. This shows the example obeys the rules, not that a page works in a business.

Run: python3 -I -B -m unittest discover -s tests -p test_weekly_grooming.py
"""
import json
import os
import re
import shutil
import subprocess
import sys
import tempfile
import unittest
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(ROOT / "scripts"))
import validate  # noqa: E402
sys.path.insert(0, str(ROOT / "tests"))
from caught import not_proved  # noqa: E402

SHIPPED = ROOT / "recipes" / "weekly-grooming"
FOLDER = Path(os.environ.get("GROOMING_COPY", SHIPPED))
RECIPE = (FOLDER / "RECIPE.md").read_text(encoding="utf-8")
EXAMPLE = (FOLDER / "templates" / "EXAMPLE_PAGE.md").read_text(encoding="utf-8")
FIELDS = ("Why here", "For", "Costs or blocks", "Recommendation", "Smallest next step", "Your answer")
CHOICES = ("next", "later", "drop", "leave open")
ORDER = ("unanswered", "promised", "later three times", "over the limit", "new")
MONTHS = r"january|february|march|april|june|july|august|september|october|november|december|jan|feb|mar|apr|jun|jul|aug|sep|sept|oct|nov|dec"
ID = r"R-\d+"


def resolve(in_progress, limit, answers):
    """The rule of step 6 worked out: answers is {id: next/later/drop}. Returns (written ids, ids that wait for the one question)."""
    after = (set(in_progress) | {i for i, a in answers.items() if a == "next"}) - {i for i, a in answers.items() if a in ("later", "drop")}
    if len(after) <= limit:
        return set(answers), set()
    conflict = {i for i in after if i not in in_progress or i not in answers}
    return {i for i in answers if i not in conflict}, conflict


def problems(page):
    """What is wrong with an example page, as a list of words. Empty means it keeps its limits."""
    out = []
    if not re.match(r"# Example Ltd, .* Page \d{4}-W\d\d-\d+\n", page):
        out.append("no Example Ltd, no page number")
    body = page.split("## Items to decide")[1] if "## Items to decide" in page else ""
    items = re.split(r"(?m)^### ", body.split("## Decisions beyond")[0])[1:]
    if not 1 <= len(items) <= 7:
        out.append("not one to seven items")
    ids, ranks = [], []
    for n, item in enumerate(items, 1):
        m = re.match(rf"{n}\. ({ID}) \S", item)
        if not m:
            out.append(f"item {n} is not numbered in order with its own ID")
        else:
            ids.append(m.group(1))
        got = {}
        for line in item.split("\n")[1:]:
            m = re.fullmatch(r"- ([A-Za-z ]+): (\S.*)", line)
            if m:
                got[m.group(1)] = m.group(2)
        for f in FIELDS:
            if f not in got:
                out.append(f"item {n} has no '{f}'")
        rec = got.get("Recommendation", "")
        if not rec.lower().startswith(CHOICES) or "because" not in rec:
            out.append(f"item {n} recommendation is not one of the four choices with a reason")
        if got.get("Your answer", "") != "next / later / drop (reason) / leave open":
            out.append(f"item {n} does not offer the four choices, with a reason for drop")
        if "send" in item.lower() and "after you approve" not in item and "before you approve" not in item and "sent only" not in item:
            out.append(f"item {n} sends something without the owner's approval")
        why = got.get("Why here", "").lower()
        rank = [k for k, w in zip(ORDER, ("unanswered", "promised", "later three times", "over the limit", "new")) if w in why]
        ranks.append(ORDER.index(rank[0]) if rank else 99)
        if "later three times in a row" in why and not rec.lower().startswith("drop"):
            out.append(f"item {n} was later three times in a row and is not proposed for dropping")
        if "about" in got.get("Costs or blocks", "") and not re.search(r"from the|invoice", got["Costs or blocks"]):
            out.append(f"item {n} has an estimate without its basis")
    if ranks != sorted(ranks) or 99 in ranks:
        out.append("items are not in the fixed order")
    if len(set(ids)) != len(ids):
        out.append("a doubled ID")
    # totals: every count equals its list
    def listed(label):
        m = re.search(rf"(?m)^- {label}: (\d+): (.*)$", page)
        return (int(m.group(1)), re.findall(ID, m.group(2))) if m else (None, [])
    for label in ("Marked done from a record", "Promised and did not happen"):
        c, l = listed(label)
        if c is None or c != len(l):
            out.append(f"'{label}': count and list differ")
    done = listed("Marked done from a record")[1]
    if len(done) != len(re.findall(r"\((?:message|order|invoice) [A-Z]-?\d+", page.split("## One question")[0])):
        out.append("a finished item has no record")
    wip = re.search(r"Work in progress: (\d+) of (\d+) allowed: (.*)\.", page)
    if not wip or int(wip.group(1)) != len(re.findall(ID, wip.group(3))) or int(wip.group(1)) > int(wip.group(2)):
        out.append("work in progress is missing, over the limit, or its count differs from its list")
    q = re.search(r"Close or merge these (\d+)\? (.*)", page)
    qids = re.findall(rf"({ID}) (?:is|waited)", q.group(2)) if q else []
    waiting = re.search(r"(\d+) more decisions wait: (.*?)\. Say", page)
    wids = re.findall(ID, waiting.group(2)) if waiting else []
    others = re.search(r"(\d+) others unchanged", page)
    total = re.search(r"Open items: (\d+) in total: (\d+) here, (\d+) more decisions wait, (\d+) in the question below, (\d+) others unchanged", page)
    if not (q and qids and int(q.group(1)) == len(qids)):
        out.append("the question's count differs from its names")
    if wids and len(items) < 7:
        out.append("decisions wait although the page has room for them")
    if waiting and int(waiting.group(1)) != len(wids):
        out.append("the waiting decisions' count differs from their names")
    if not (total and others and int(total.group(5)) == int(others.group(1)) and total.group(1, 2, 3, 4) == tuple(map(str, (sum(map(int, total.group(2, 3, 4, 5))) , len(items), len(wids), len(qids))))):
        out.append("the totals do not add up")
    if re.search(rf"(?i)\b({MONTHS})\b|\b\d{{4}}-\d\d-\d\d\b|\b\d{{1,2}}/\d{{1,2}}\b|\b20\d\d\b", re.sub(r"\b\d{4}-W\d\d-\d+\b", "", page)):
        out.append("a date")
    for m in re.finditer(r"about (GBP )?\d+(?! hours| days)", page):
        if not m.group(1):
            out.append("an amount without its currency")
    if "GBP" not in page:
        out.append("no currency")
    return out


class Recipe(unittest.TestCase):
    def test_it_meets_the_contract_and_ships_in_project_management_only(self):
        self.assertEqual(validate.check_recipe(RECIPE), [])
        self.assertEqual(validate.check_versions(ROOT), [])
        reg = json.loads((ROOT / "packages.json").read_text(encoding="utf-8"))["packages"]
        self.assertEqual([p["id"] for p in reg].count("weekly-grooming"), 1)
        self.assertEqual([p["id"] for p in reg if "weekly-grooming" in p.get("recipes", [])], ["project-management"])
        self.assertIn("(weekly-grooming/RECIPE.md)", (ROOT / "recipes" / "README.md").read_text(encoding="utf-8"))
        self.assertTrue((FOLDER / "NOTICE.md").is_file())
        self.assertEqual(sorted(p.name for p in FOLDER.rglob("*") if p.is_file()), ["EXAMPLE_PAGE.md", "NOTICE.md", "RECIPE.md"])

    def test_it_is_short_and_has_no_script(self):
        self.assertLess(len(RECIPE.splitlines()), 85)
        self.assertFalse(list(FOLDER.rglob("*.py")) + list(FOLDER.rglob("*.sh")) + list(FOLDER.rglob("*.js")))

    def test_the_rules_are_stated(self):
        for phrase in ("at most seven items, always in this order", "unanswered from last week (oldest first)", "31 others unchanged",
                       "Never touch an item that holds a promise", "ONE question with their names", "A cleared dependency makes an item ready; it does not close it",
                       "Mark as done only what a record shows as done", "A recommendation is not a decision", "nothing changes for it", "Work already authorised carries on",
                       "An answer belongs to the page it was given to", "a correction gets the next number", "Look at all answers together first",
                       "write only what does not conflict and ask ONE question: how many have to wait, and which ones", "is not raised again unless something new has happened",
                       "The owner sets how many items may be in progress", "only the owner moves one out", "three weeks in a row is proposed for dropping",
                       "After two weeks without an answer the agent asks once", "No date is invented", "Estimates only with their basis",
                       "nothing is sent before the owner approves it", "never to decide priorities, money, people or promises",
                       "The retro looks back", "never followed", "2 more decisions wait", "](../../playbooks/project-management/ROUTES.md)",
                       "its choices, merge included"):
            self.assertIn(phrase, RECIPE.replace("**", ""))
        self.assertTrue((ROOT / "playbooks/project-management/ROUTES.md").is_file())
        steps = re.findall(r"(?m)^(\d+)\. \[([^\]]+)\]", RECIPE)
        self.assertEqual([int(n) for n, _ in steps], list(range(1, 9)))
        self.assertEqual([w for _, w in steps if "person" in w], ["person decides"])

    def test_the_wording_is_plain(self):
        for text in (RECIPE, EXAMPLE):
            self.assertNotRegex(text, "[\u2013\u2014]")
            self.assertNotRegex(text, r"#\d+|issue \d")


class FourWords(unittest.TestCase):
    def test_the_four_choices_are_offered(self):
        self.assertIn("next, later, drop (with a reason in half a sentence) or leave open.", RECIPE)
        self.assertIn("recommendation (next, later, drop or leave open, with the reason)", RECIPE)

    def test_leave_open_is_a_choice_and_not_looked_at_is_not(self):
        self.assertIn("Leave open is a choice: the owner has looked and decides to leave the item as it is; it does not count as unanswered", RECIPE)
        self.assertIn("No answer is not that choice: the item was not looked at", RECIPE)

    def test_a_drop_with_a_promise_or_money_first_asks_who_is_told(self):
        self.assertIn("Before a drop of an item that holds a promise or money is written, the agent asks who will be told.", RECIPE)
        self.assertIn("Before I write a drop of an item that holds a promise or money, I ask who will be told.", EXAMPLE)

    def test_a_yes_has_a_scope_and_an_end(self):
        self.assertIn("A yes has a scope and an end date: a next covers what the page names", RECIPE)
        self.assertIn("holds until the end the owner has set; beyond either, the agent asks again.", RECIPE)
        self.assertRegex(EXAMPLE, r"A next covers the smallest next step shown and, as you set it, holds for two pages, up to and including page \d{4}-W\d\d-\d+\.")

    def test_no_page_still_lists_other_choices(self):
        old = re.compile(r"(?i)do, later, (merge|drop)|later, merge|merge or drop|next, later,? or drop|next / later / drop(?! \(reason\) / leave open)")
        for folder in ("playbooks", "candidates", "blueprint-contract", "recipes"):
            for path in (ROOT / folder).rglob("*"):
                if path.suffix in (".md", ".json") and path.name not in ("CHANGELOG.md", "REVIEW.md", "VALIDATION.md"):
                    self.assertNotRegex(path.read_text(encoding="utf-8"), old, str(path))


ROWS = (  # (what is taken out, file, text, what stands there instead, the test that must fail)
    ("the fourth choice", "RECIPE.md", " or leave open. A recommendation", ". A recommendation", "FourWords.test_the_four_choices_are_offered"),
    ("leave open is a choice", "RECIPE.md", "Leave open is a choice", "Leave open is no answer", "FourWords.test_leave_open_is_a_choice_and_not_looked_at_is_not"),
    ("not looked at", "RECIPE.md", "No answer is not that choice", "No answer is that choice", "FourWords.test_leave_open_is_a_choice_and_not_looked_at_is_not"),
    ("who is told", "RECIPE.md", "Before a drop of an item that holds a promise or money is written, the agent asks who will be told. ", "", "FourWords.test_a_drop_with_a_promise_or_money_first_asks_who_is_told"),
    ("the scope and end of a yes", "RECIPE.md", "A yes has a scope and an end date", "A yes stands", "FourWords.test_a_yes_has_a_scope_and_an_end"),
)


class Removed(unittest.TestCase):
    def test_each_rule_taken_out_fails_by_its_own_assertion(self):
        for name, rel, old, new, test in ROWS:
            with self.subTest(name), tempfile.TemporaryDirectory() as folder:
                copy = Path(folder) / "weekly-grooming"
                shutil.copytree(SHIPPED, copy)
                text = (copy / rel).read_text(encoding="utf-8")
                self.assertEqual(text.count(old), 1)
                (copy / rel).write_text(text.replace(old, new), encoding="utf-8")
                run = subprocess.run([sys.executable, "-I", "-B", __file__, test], capture_output=True, text=True, env=dict(os.environ, GROOMING_COPY=str(copy)), timeout=120)
                self.assertEqual(not_proved(run.returncode, run.stdout + run.stderr), "", run.stdout + run.stderr)


class Example(unittest.TestCase):
    def test_the_example_keeps_its_own_limits(self):
        self.assertEqual(problems(EXAMPLE), [])

    def test_each_limit_is_refused_when_broken(self):
        item = "### {n}. R-{n}0 Extra\n- Why here: new, in the order it arrived.\n- For: x.\n- Costs or blocks: y.\n- Recommendation: later, because z.\n- Smallest next step: w.\n- Your answer: next / later / drop (reason) / leave open\n\n"
        more = "".join(item.format(n=n) for n in (5, 6, 7, 8))
        cases = {
            "eight items": ("## Decisions beyond", more + "## Decisions beyond"),
            "no recommendation": ("- Recommendation: next, because it blocks", "- Why: next, because it blocks"),
            "no next step": ("- Smallest next step: draft the request for a quote; it is sent only after you approve it, and nothing is ordered without you.\n", ""),
            "no choice": ("Recommendation: drop, because", "Recommendation: keep, because"),
            "later three times and not dropped": ("Recommendation: drop, because", "Recommendation: later, because"),
            "no reason asked for drop": ("- Your answer: next / later / drop (reason) / leave open\n\n### 4.", "- Your answer: next / later / drop / leave open\n\n### 4."),
            "sent without approval": ("it is sent only after you approve it.\n- Your answer", "it is sent.\n- Your answer"),
            "an estimate without its basis": ("about 2 days, from the last two painting jobs (R-1 and R-2)", "about 2 days"),
            "wrong order": ("- Why here: unanswered since page 2027-W08-1.", "- Why here: new, in the order it arrived."),
            "no record for a finished item": ("R-10 (order O-77 delivered)", "R-10"),
            "finished count differs": ("Marked done from a record: 3:", "Marked done from a record: 4:"),
            "totals do not add up": ("37 in total", "38 in total"),
            "others differ from the total": ("31 others unchanged.", "30 others unchanged."),
            "waiting count differs": ("None this week.", "3 more decisions wait: R-30 \"Renew the van insurance\". Say \"show\"."),
            "question count differs": ("Close or merge these 2?", "Close or merge these 3?"),
            "over the limit": ("3 of 4 allowed: R-9, R-11, R-14", "5 of 4 allowed: R-9, R-11, R-14"),
            "work in progress list differs": ("3 of 4 allowed: R-9, R-11, R-14", "3 of 4 allowed: R-9, R-11"),
            "a date": ("open for 11 weeks", "open since 3 March"),
            "no currency": ("about GBP 610", "about 610"),
            "no page number": ("Page 2027-W09-1", "Page"),
            "another business": ("# Example Ltd", "# A shop"),
        }
        for name, (old, new) in cases.items():
            with self.subTest(name):
                self.assertIn(old, EXAMPLE, "the case does not match the example")
                self.assertTrue(problems(EXAMPLE.replace(old, new, 1)), name)

    def test_a_list_of_seven_is_allowed(self):
        item = "### {n}. R-{n}0 Extra\n- Why here: new, in the order it arrived.\n- For: x.\n- Costs or blocks: y.\n- Recommendation: later, because z.\n- Smallest next step: w.\n- Your answer: next / later / drop (reason) / leave open\n\n"
        page = EXAMPLE.replace("## Decisions beyond", item.format(n=5) + item.format(n=6) + item.format(n=7) + "## Decisions beyond")
        page = page.replace("4 here", "7 here").replace("37 in total", "40 in total")
        self.assertEqual(problems(page), [])


class Limit(unittest.TestCase):
    """The cases that the example prints, worked out by the rule of step 6 from the IDs and numbers that stand on the page itself."""

    def setUp(self):
        used, self.limit, ids = re.search(r"Work in progress: (\d+) of (\d+) allowed: ([^\n]*)\.", EXAMPLE).groups()
        self.limit, self.active = int(self.limit), tuple(re.findall(ID, ids))
        self.assertEqual(int(used), len(self.active))

    def after(self, answers):
        return len((set(self.active) | {i for i, a in answers.items() if a == "next"}) - {i for i, a in answers.items() if a in ("later", "drop")})

    def test_the_page_says_how_much_room_there_is_and_leaves_the_sum_to_all_the_answers(self):
        """No case is worked out on the page, because any other answer would change it. It gives the room there is now and what happens beyond the limit, and that is true for every set of answers."""
        room, limit = re.search(r"There is room for (\d+) more now\. If all your answers together come to more than (\d+) in progress, I say how many have to wait and ask which ones\.", EXAMPLE).groups()
        self.assertEqual((int(room), int(limit)), (self.limit - len(self.active), self.limit))
        self.assertNotRegex(EXAMPLE, r"(?i)suggest")  # before the answers are there, nobody knows how many have to wait, or which could
        self.assertNotRegex(EXAMPLE, r"(?i)\bif (only )?R-\d+")  # no worked case, and no suggestion that depends on one

    def test_every_set_of_answers_is_written_if_it_fits_and_asks_one_question_if_not(self):
        import itertools
        items = ("R-8", "R-11", "R-5", "R-21", "R-14")
        for choice in itertools.product((None, "next", "later", "drop"), repeat=len(items)):
            answers = {i: a for i, a in zip(items, choice) if a}
            written, waits = resolve(self.active, self.limit, answers)
            over = self.after(answers) - self.limit
            self.assertEqual(waits == set(), over <= 0, answers)
            self.assertTrue(over <= 0 or len(waits) >= over, answers)  # the question names enough items to free as many places as are missing
            self.assertFalse(waits & {i for i, a in answers.items() if a in ("later", "drop")}, answers)  # and none that already waits or is dropped
            self.assertEqual(written | (waits & set(answers)), set(answers), answers)  # no answer is lost: written, or part of the question

    def test_answers_beyond_the_limit_wait(self):
        self.assertIn("R-8", resolve(self.active, 3, {"R-8": "next"})[1])


def seven(items):
    """The rule of step 3 worked out: items are (reason, week or day, ID). Returns the seven for the page and those that are named beyond it."""
    order = sorted(items, key=lambda i: (ORDER.index(i[0]), i[1], int(i[2][2:])))
    return order[:7], order[7:]


class Order(unittest.TestCase):
    def test_the_same_items_give_the_same_seven_in_whatever_order_they_are_read(self):
        same_day = [("new", 5, f"R-{n}") for n in (31, 9, 40, 12, 33, 28, 100, 27)]
        page, beyond = seven(same_day)
        self.assertEqual((page, beyond), seven(same_day[::-1]))
        self.assertEqual([i[2] for i in beyond], ["R-100"])  # by the number, not by the text
        page, _ = seven([*same_day, ("unanswered", 7, "R-200"), ("promised", 7, "R-3")])
        self.assertEqual([i[2] for i in page[:2]], ["R-200", "R-3"])
        self.assertIn("where two are equal, the lower ID comes first", RECIPE)


if __name__ == "__main__":
    unittest.main()
