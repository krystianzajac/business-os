"""A person's decision is final: the rule stands in the always-read rules of all eleven playbooks, in the Coding lead profile and the
Coding instruction file form, in the repository's AGENTS.md and in the recipe one-list-of-decisions. Each part is checked for its decisive
words; a negative case takes those words out of a COPY of the text and expects the same check to refuse it.

Run: python3 -I -B -m unittest discover -s tests -p test_persons_decision_is_final.py
"""
import pathlib
import re
import unittest

ROOT = pathlib.Path(__file__).resolve().parent.parent
PLAYBOOKS = ROOT / "playbooks"
RECIPE_DIR = ROOT / "recipes" / "one-list-of-decisions"

HEAD = "A person's decision is final"
DEPARTMENT_WORDS = ("**A person's decision is final.**", "stands above every agent's idea, plan, note and preference", "The newest one wins",
                    "Never override it", "reopen it or ask for it again", "never hold an older one against it", "one list of these decisions",
                    "in the person's own words", "read it before they change a plan, correct another agent or ask a question",
                    "(../../recipes/one-list-of-decisions/RECIPE.md)", "Where this playbook names an approval, it is given by that route")
CODING_CORE_WORDS = ("**A person's decision is final:**", "overrides every agent's idea, plan and note", "the newest wins", "Never override, reinterpret, reopen or re-ask it",
                     "Read the shared list of decisions first (`AGENTS/lead.md`)")
LEAD_WORDS = DEPARTMENT_WORDS[:-2] + ("recipe `one-list-of-decisions`", "Where this playbook names an approval, it is given by that route")
FORM_WORDS = ("The owner's decision is final", "read the list of decisions", "never override or re-ask one")
AGENTS_WORDS = ("A person's decision is final", "the newest wins", "Never override, reinterpret, reopen or ask for it again", "shared list of decisions",
                "(recipes/one-list-of-decisions/RECIPE.md)", "it is given by that route")
RECIPE_WORDS = ("what it does not change", "look at the next runs", "Add it at once", "the person's own words", "The newest entry wins", "Replaced", "never quoted as valid", "is not asked again",
                "what the person told THEM", "never overrules", "never an agent's reading", "carries that agent's name and place",
                "does not replace an approval", "An end date ends it", "up to and including that day", "may be asked again, once", "the owner's word stands",
                "A newer date alone never beats the person who has the say", "it binds nobody, the last decision in force stays", "If one of these settles it, nobody is asked", "the decision in force stays as it was",
                "Only a subject with no decision in force then counts as not decided", "who decided it")


def flat(path):
    return " ".join(pathlib.Path(path).read_text(encoding="utf-8").split())


def missing(text, words):
    return [w for w in words if w not in text]


def example_problems(page):
    """What the example list gets wrong about its own rules: one entry in force per subject, nothing past its end date in force, each kind of open entry shown."""
    today = re.search(r"as they were on (\d{4}-\d\d-\d\d)", page)
    if not today:
        return ["no date of the list"]
    parts, out = {}, []
    for part in page.split("\n## ")[1:]:
        rows = [[c.strip() for c in l.strip("|").split("|")] for l in part.splitlines() if l.startswith("|")][2:]
        parts[part.splitlines()[0]] = rows
    if list(parts) != ["In force", "To be settled", "Replaced"]:
        return ["the three headings are not there in order"]
    force = parts["In force"]
    subjects = [r[0] for r in force]
    out += ["two entries in force on one subject"] if len(set(subjects)) != len(subjects) else []
    out += ["in force without who decided it: " + r[0] for r in force if not r[2]]
    out += ["in force after its end date: " + r[0] for r in force if r[4] and r[4] < today.group(1)]
    out += [] if any(r[4] for r in force) else ["no entry in force with an end date"]
    out += ["settled without an entry in force: " + r[0] for r in parts["To be settled"] if r[0] not in subjects]
    text = " ".join(r[3] + " " + r[4] for r in parts["To be settled"])
    out += [] if "cannot be found" in text and "not the owner" in text else ["no entry without a source"]
    out += [] if "has the say" in text and "One question to the owner" in text else ["no two people who differ"]
    by = {r[0]: r[2] for r in force}
    out += ["the owner is asked about what the owner has decided: " + r[0] for r in parts["To be settled"] if "question to the owner" in r[4] and by.get(r[0]) == "Owner"]
    out += [] if "Settled without a question" in page and "the owner is not asked" in page else ["no conflict that is settled without a question"]
    out += ["ended after the date of the list: " + r[0] for r in parts["Replaced"] if r[4] > today.group(1)]
    out += [] if any("Its own end date" in r[5] for r in parts["Replaced"]) else ["no entry that ended by its own date"]
    return out


def rule_text(core_rules_text, number_pattern=r"\d+"):
    """The first bullet under the heading Authority, as one line, with its rule number."""
    section = core_rules_text.split("## Authority\n", 1)[1]
    first = next(l for l in section.splitlines() if l.startswith("- "))
    m = re.match(r"- \*\*(%s)\.\*\* (.*)" % number_pattern, first)
    return (int(m.group(1)), m.group(2)) if m else (None, first)


def departments():
    return sorted(p.parent.name for p in PLAYBOOKS.glob("*/CORE_RULES.md") if p.parent.name != "coding")


class Present(unittest.TestCase):
    def test_there_are_thirteen_playbooks_besides_coding(self):
        self.assertEqual(len(departments()), 13)

    def test_the_ten_core_rules_have_it_first_under_authority_with_the_next_free_number(self):
        for name in departments():
            with self.subTest(name):
                text = (PLAYBOOKS / name / "CORE_RULES.md").read_text(encoding="utf-8")
                number, body = rule_text(text)
                self.assertEqual(missing(" ".join(body.split()), DEPARTMENT_WORDS), [])
                others = [int(n) for n in re.findall(r"(?m)^- \*\*(\d+)\.\*\*", text)]
                rest = [n for n in others if n not in (number + 1, number + 2) and not (name == "gtm" and n == 29)]    # 29: GTM's later rule on confident copy
                self.assertEqual(number, max(rest), "it takes the next free number")
                self.assertEqual(others.count(number), 1)

    def test_coding_core_rules_have_it_first_in_rule_2_and_stay_under_the_word_limit(self):
        text = (PLAYBOOKS / "coding" / "CORE_RULES.md").read_text(encoding="utf-8")
        number, body = rule_text(text)
        self.assertEqual(number, 2)
        self.assertTrue(body.startswith("**Authority:** **" + HEAD), body[:80])
        self.assertEqual(missing(" ".join(body.split()), CODING_CORE_WORDS), [])
        self.assertLess(len(text.split()), 800)

    def test_the_coding_lead_profile_has_the_full_text_next_to_never_ask_about_your_own_work(self):
        text = (PLAYBOOKS / "coding" / "AGENTS" / "lead.md").read_text(encoding="utf-8")
        self.assertEqual(missing(" ".join(text.split()), LEAD_WORDS), [])
        self.assertEqual(text.count(HEAD), 1)
        self.assertLess(text.index(HEAD), text.index("Never ask the owner about your own work"))
        between = text[text.index(HEAD):text.index("Never ask the owner about your own work")]
        self.assertLess(len(between), 1800, "next to it: no other section between")
        self.assertNotIn("\n## ", between)

    def test_the_coding_instruction_file_form_says_it_under_start_here_and_stays_short(self):
        text = (PLAYBOOKS / "coding" / "FORMS" / "CLAUDE.md").read_text(encoding="utf-8")
        start = text.split("## Start here", 1)[1].split("\n## ", 1)[0]
        self.assertEqual(missing(" ".join(start.split()), FORM_WORDS), [])
        self.assertLess(len(text.split()), 700)

    def test_agents_md_has_the_point(self):
        self.assertEqual(missing(flat(ROOT / "AGENTS.md"), AGENTS_WORDS), [])

    def test_the_recipe_has_its_rules_and_its_template(self):
        self.assertEqual(missing(flat(RECIPE_DIR / "RECIPE.md"), RECIPE_WORDS), [])
        self.assertTrue((RECIPE_DIR / "NOTICE.md").is_file())
        template = flat(RECIPE_DIR / "templates" / "DECISIONS.md")
        for word in ("Example Ltd", "Replaced", "In the person's own words", "Heard by", "Decided by", "Until"):
            self.assertIn(word, template)

    def test_the_example_shows_an_end_a_missing_source_and_two_people_who_differ(self):
        self.assertEqual(example_problems((RECIPE_DIR / "templates" / "DECISIONS.md").read_text(encoding="utf-8")), [])

    def test_the_readme_names_it_among_the_principles(self):
        self.assertIn("recipes/one-list-of-decisions/RECIPE.md", flat(ROOT / "README.md"))

    def test_the_text_is_free_of_dashes_that_the_repository_check_refuses(self):
        pages = [PLAYBOOKS / n / "CORE_RULES.md" for n in departments()] + [PLAYBOOKS / "coding" / x for x in ("CORE_RULES.md", "AGENTS/lead.md", "FORMS/CLAUDE.md")]
        pages += [ROOT / "AGENTS.md"] + sorted(RECIPE_DIR.rglob("*.md"))
        for page in pages:
            for line in page.read_text(encoding="utf-8").splitlines():
                if HEAD in line or page.parent == RECIPE_DIR:
                    self.assertNotRegex(line, "[\u2013\u2014]", page.name)


class TakenOutOfACopy(unittest.TestCase):
    """For each part: delete each decisive word from a copy of the real text and the same check must refuse the copy."""

    def test_an_example_that_breaks_its_own_rules_is_refused(self):
        page = (RECIPE_DIR / "templates" / "DECISIONS.md").read_text(encoding="utf-8")
        cases = {"in force after its end date": ("| 2027-12-31 |", "| 2027-04-30 |"), "in force without who decided it": ("| Workshop lead | 2027-04-28", "|  | 2027-04-28"),
                 "two entries in force": ("| Order of repairs in the workshop |", "| Supplier for oak boards |"), "no entry without a source": ("cannot be found", "is known"),
                 "no two people who differ": ("One question to the owner", "Wait"), "no entry that ended by its own date": ("Its own end date", "Unknown"),
                 "the owner is asked about what the owner has decided": ('then the tables." | Workshop lead |', 'then the tables." | Owner |'),
                 "no conflict that is settled without a question": ("Settled without a question", "Open"),
                 "the three headings": ("## To be settled", "## Open")}
        for want, (old, new) in cases.items():
            with self.subTest(want):
                self.assertIn(old, page)
                self.assertTrue([p for p in example_problems(page.replace(old, new, 1)) if want in p], want)

    def check_each(self, text, words):
        self.assertEqual(missing(text, words), [])
        for word in words:
            with self.subTest(removed=word):
                self.assertNotEqual(missing(text.replace(word, ""), words), [], "the check did not notice that the words were gone")

    def test_department_core_rules(self):
        for name in departments():
            with self.subTest(name):
                self.check_each(" ".join(rule_text((PLAYBOOKS / name / "CORE_RULES.md").read_text(encoding="utf-8"))[1].split()), DEPARTMENT_WORDS)

    def test_the_rule_taken_out_whole_leaves_no_first_authority_rule_with_the_head(self):
        for name in departments():
            with self.subTest(name):
                text = (PLAYBOOKS / name / "CORE_RULES.md").read_text(encoding="utf-8")
                copy = "\n".join(l for l in text.splitlines() if HEAD not in l)
                self.assertNotIn(HEAD, rule_text(copy)[1])

    def test_coding_core_rules(self):
        self.check_each(" ".join(rule_text((PLAYBOOKS / "coding" / "CORE_RULES.md").read_text(encoding="utf-8"))[1].split()), CODING_CORE_WORDS)

    def test_lead_profile(self):
        self.check_each(flat(PLAYBOOKS / "coding" / "AGENTS" / "lead.md"), LEAD_WORDS)

    def test_instruction_file_form(self):
        self.check_each(flat(PLAYBOOKS / "coding" / "FORMS" / "CLAUDE.md"), FORM_WORDS)

    def test_agents_md(self):
        self.check_each(flat(ROOT / "AGENTS.md"), AGENTS_WORDS)

    def test_recipe(self):
        self.check_each(flat(RECIPE_DIR / "RECIPE.md"), RECIPE_WORDS)


if __name__ == "__main__":
    unittest.main()
