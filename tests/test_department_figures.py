"""The rule for figures is written once, and each team's sheet and delivered start texts apply it: no agent works out a figure that a decision depends on."""
from __future__ import annotations

import json
import re
import sys
import unittest
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
import test_department_readable_sources as readable  # noqa: E402

ROOT = Path(__file__).resolve().parent.parent
DEPARTMENTS = readable.DEPARTMENTS
RULE = (DEPARTMENTS / "README.md").read_text(encoding="utf-8")
HEADING = "\n## Figures that a decision depends on\n"
ANCHOR = "../README.md#figures-that-a-decision-depends-on"
OLD_WORDING = ["Work out the figures from the source records", "Recompute each score", "Recompute each status colour", "Compute each project's colour", "work out every date again",
               "show how you worked out every date", "Count what happened from the devices", "are recomputed from", "is recomputed from", "A count is recomputed"]
RULE_MUST = ["no agent in a team works one out", "closed list", "worked out twice", "never a skip", "`Figures: NAME, NAME`", "`Figure NAME: VALUE UNIT`", "named exhibit `figures`",
             "`Source figures: revision R`", "`source_changed`", "never overwritten", "does not state a sheet's revision", "does not recalculate", "at least three or all if fewer",
             "is never PASS", "CANNOT VERIFY", "`smallest-group`", "Why the second look stays independent", "A derived date is a figure", "and the approval names it", "`--record figures=ID`", "two items of one route have two sheets at once", "no list of public holidays", "the qualified person's", "start date, direction, length and rule", "does not repeat the arithmetic", "What is not covered"]


A_PERSON_DECIDES, THE_CONNECTOR_COMPARES, NO_DECISION_DEPENDS, NOT_YET = "a person decides", "the connector compares", "no decision depends on it", "not yet converted"
PD, CC, ND, NY = A_PERSON_DECIDES, THE_CONNECTOR_COMPARES, NO_DECISION_DEPENDS, NOT_YET
MENTION = re.compile(r"(?i)\b(amounts?|counts?|counted|dates?|deadlines?|ages?|aged|shares?|scores?|scored|limits?|caps?|totals?|expir\w*|overdue|due|cost|cut-offs?|windows?|fresh\w*|stale|older|days?|hours?|weeks?|months?|years?|colour|percent|rate|sums?|number|quantity|quantities|price|budget|exposure|forecast)\b")
# A route row whose route text (the sheet's table "Routes") mentions an amount, count, date, age, share, score or limit, and that does not list `figures`: why not.
# "not yet converted" is a gap that is open; the others say that no program has to work anything out for this row.
LEFT_WITHOUT_FIGURES = {
    ('customer-experience', 'R1, drafted reply'): ND,
    ('customer-experience', 'R3'): CC,
    ('customer-experience', 'R5, onboarding plan'): ND,
    ('customer-experience', 'R6, complaint timeline'): NY,
    ('customer-experience', 'R6, recovery options'): PD,
    ('customer-experience', 'R8, help article'): ND,
    ('customer-experience', 'R11, terms and notices'): PD,
    ('customer-experience', 'R11, damage claim record'): PD,
    ('executive-management', 'E02'): PD,
    ('executive-management', 'E05'): PD,
    ('executive-management', 'E06, role definition'): ND,
    ('executive-management', 'E06, evaluation'): ND,
    ('executive-management', 'E07, board and investor drafts'): NY,
    ('executive-management', 'E08'): PD,
    ('executive-management', 'E09'): NY,
    ('executive-management', 'E11, claim check'): NY,
    ('finance', 'R02, invoices'): PD,
    ('finance', 'R02, reminders'): PD,
    ('finance', 'R02, customer checks'): PD,
    ('finance', 'R03'): NY,
    ('finance', 'R11, go or no-go and application'): NY,
    ('finance', 'R11, claim'): NY,
    ('finance', 'R13'): ND,
    ('finance', 'R14, cap table comparison'): NY,
    ('finance', 'R14, event checklist'): ND,
    ('hardware-firmware', 'R3, result after the write'): NY,
    ('hardware-firmware', 'R4, going wider'): PD,
    ('hardware-firmware', 'R6, placing a halt or a hold'): ND,
    ('hardware-firmware', 'R6, resuming a halted route'): PD,
    ('it-cybersecurity', 'IT06'): NY,
    ('it-cybersecurity', 'IT12'): PD,
    ('legal-compliance', 'L07'): ND,
    ('legal-compliance', 'L09, notification reply'): NY,
    ('operations', 'O02, supplier file'): NY,
    ('operations', 'O02, comparison'): NY,
    ('operations', 'O03, amend and cancel'): PD,
    ('operations', 'O05, receipt record'): PD,
    ('operations', 'O05, match to the order line'): NY,
    ('operations', 'O11, write-off'): PD,
    ('operations', 'O13, office routine'): ND,
    ('people-culture', 'R02'): ND,
    ('people-culture', 'R06'): ND,
    ('people-culture', 'R09'): PD,
    ('people-culture', 'R10'): PD,
    ('product-management', 'R1'): PD,
    ('product-management', 'R2, replies to askers'): ND,
    ('product-management', 'R3'): PD,
    ('product-management', 'R5'): ND,
    ('product-management', 'R6, slip notice'): ND,
    ('project-management', 'PM01'): PD,
    ('project-management', 'PM02'): ND,
    ('project-management', 'PM03'): NY,
    ('project-management', 'PM05'): NY,
    ('project-management', 'PM10'): NY,
    ('quality-management', 'R01, training gaps'): ND,
    ('quality-management', 'R02'): PD,
    ('quality-management', 'R07'): NY,
}


def team_folders():
    return sorted(p for p in DEPARTMENTS.iterdir() if p.is_dir())


def delivered(folder: Path, blueprint: Path) -> str:
    """The text that a role is given: the Blueprint's own start text, or where it has none the sheet's block for that role."""
    spec = json.loads(blueprint.read_text(encoding="utf-8"))["spec"]
    if spec.get("startText"):
        return "\n".join(spec["startText"])
    role = spec["roles"][0].capitalize()
    found = re.findall(rf"^### {role}\n\n```text\n(.*?)\n```$", (folder / "README.md").read_text(encoding="utf-8"), flags=re.M | re.S)
    assert len(found) == 1, f"{folder.name}: {len(found)} start texts for {role}"
    return found[0]


def roles(folder: Path):
    for bp in sorted(folder.glob("*.blueprint.json")):
        yield bp, json.loads(bp.read_text(encoding="utf-8"))["spec"]["roles"] == ["reviewer"]


def figures_rule_missing(text: str, reviewer: bool) -> list[str]:
    """What the delivered text of a role must say about figures, as departments/README.md has it."""
    if reviewer:
        must = ["Do not recalculate a figure.", "(for a date: its start, direction, length and rule)", "`Figure NAME: VALUE UNIT`", "`figures` exhibit", "character for character", "a FAIL naming the figure", "CANNOT VERIFY, never PASS",
                "operation, field, filter and source", "at least three rows of the source yourself", "rows used and left out", "`smallest-group`", "`Source figures: revision R`"]
    else:
        must = ["Never work out a sum, count, date comparison, derived date, age, score or colour", "`figures` exhibit", "`Figures: NAME, NAME`", "`Figure NAME: VALUE UNIT`", "\"Not done\", with no number",
                "do not state the exhibit's revision", "`smallest-group`"]
    return [m for m in must if m not in text]


def figures_rows(sheet: str) -> list[str]:
    """The routes whose row in "What each route relies on" lists `figures` for the draft AND for the act (a draft that relies on it is read again at the act)."""
    return [r[0] for r in readable.rows(readable.section(sheet, "What each route relies on")) if "figures" in readable.names(r[1])
            and ("figures" in readable.names(r[2]) or r[2].strip() == "no act")]


def table_row(sheet: str, source: str):
    return next((r for r in readable.rows(readable.section(sheet, readable.SECTION)) if source in readable.names(r[0])), None)


class TheRuleIsWrittenOnce(unittest.TestCase):
    def test_the_departments_readme_holds_the_rule_with_every_point(self):
        self.assertEqual(RULE.count(HEADING), 1)
        part = RULE.split(HEADING, 1)[1]
        for phrase in RULE_MUST:
            self.assertIn(phrase, part, phrase)

    def test_a_point_of_the_rule_that_is_taken_out_is_found(self):
        part = RULE.split(HEADING, 1)[1]
        for phrase in RULE_MUST:
            self.assertEqual([m for m in RULE_MUST if m not in part.replace(phrase, "")], [phrase], phrase)

    def test_each_sheet_links_the_rule_and_does_not_copy_it(self):
        for f in team_folders():
            sheet = (f / "README.md").read_text(encoding="utf-8")
            self.assertIn(ANCHOR, sheet, f.name)
            for phrase in ("worked out twice", "closed list", "does not repeat the arithmetic"):
                self.assertNotIn(phrase, sheet, f.name)


class EveryTeam(unittest.TestCase):
    def test_every_sheet_gives_figures_as_an_exhibit_for_both_agents_and_lists_it_for_some_route(self):
        for f in team_folders():
            sheet = (f / "README.md").read_text(encoding="utf-8")
            row = table_row(sheet, "figures")
            self.assertIsNotNone(row, f.name)
            self.assertEqual((readable.names(row[1]), readable.names(row[2])), (["exhibit"], ["exhibit"]), f.name)
            self.assertIn("word for word", row[3], f.name)
            self.assertTrue(figures_rows(sheet), f"{f.name}: no route relies on figures")

    def test_a_sheet_that_lists_figures_for_a_route_and_gives_no_row_for_it_fails_the_readable_sources_check(self):
        for f in team_folders():
            sheet, specs = readable.load(f)
            row = next(line for line in sheet.split("\n") if line.startswith("| `figures` |"))
            self.assertEqual(readable.problems(sheet, specs), [], f.name)
            broken = readable.problems(sheet.replace(row + "\n", ""), specs)
            self.assertTrue(any(p.startswith("figures: a draft relies on it, and the table has no row") for p in broken), (f.name, broken))

    def test_every_source_that_a_figure_reads_has_a_row_and_is_listed_next_to_figures(self):
        for f in team_folders():
            sheet = (f / "README.md").read_text(encoding="utf-8")
            keys = {k for r in readable.rows(readable.section(sheet, readable.SECTION)) for k in readable.names(r[0])}
            for r in readable.rows(readable.section(sheet, "What each route relies on")):
                if "figures" in readable.names(r[1]):
                    others = [n for n in readable.names(r[1]) if n != "figures"]
                    self.assertTrue(others, f"{f.name} {r[0]}: figures with no source to read")
                    self.assertTrue(set(readable.names(r[1])) <= keys, f"{f.name} {r[0]}")

    def test_each_delivered_text_tells_its_role_the_rule(self):
        for f in team_folders():
            for bp, reviewer in roles(f):
                text = delivered(f, bp)
                self.assertEqual(figures_rule_missing(text, reviewer), [], bp.name)
                self.assertLessEqual(len(text.split("\n")), 40, bp.name)
                self.assertLessEqual(max(map(len, text.split("\n"))), 1000, bp.name)

    def test_no_delivered_text_or_sheet_still_asks_an_agent_to_work_a_figure_out(self):
        for f in team_folders():
            for bp, _ in roles(f):
                text = delivered(f, bp)
                for old in OLD_WORDING:
                    self.assertNotIn(old, text, f"{bp.name}: {old}")
            sheet = (f / "README.md").read_text(encoding="utf-8")
            for old in ("is recomputed from", "are recomputed from"):
                self.assertNotIn(old, sheet, f"{f.name}: {old}")

    def test_a_delivered_text_without_a_point_of_the_rule_is_found(self):
        for f in team_folders():
            for bp, reviewer in roles(f):
                text = delivered(f, bp)
                for phrase in figures_rule_missing("", reviewer):
                    self.assertEqual(figures_rule_missing(text.replace(phrase, ""), reviewer), [phrase], (bp.name, phrase))

    def test_the_author_and_the_reviewer_are_told_the_same_lines_in_every_team(self):
        authors, reviewers = set(), set()
        for f in team_folders():
            for bp, reviewer in roles(f):
                line = next(x for x in delivered(f, bp).split("\n") if x.startswith(("Do not recalculate a figure.", "Never work out a sum, count, date comparison")) or
                            "Never work out a sum, count, date comparison" in x)
                (reviewers if reviewer else authors).add(line[line.index("Never work out"):] if "Never work out" in line else line)
        self.assertEqual((len(authors), len(reviewers)), (1, 1))


def mentions_without_figures():
    """[(team, row label)] for each row of "What each route relies on" that lists no `figures` while its route's text in the sheet's "Routes" table mentions something that a figure could be."""
    found = []
    for f in team_folders():
        sheet = (f / "README.md").read_text(encoding="utf-8")
        routes = {r[0]: " ".join(r[1:-1]) for r in readable.rows(readable.section(sheet, "Routes"))}
        for r in readable.rows(readable.section(sheet, "What each route relies on")):
            if "figures" not in readable.names(r[1]) and MENTION.search(routes.get(r[0].split(",")[0], "")):
                found.append((f.name, r[0]))
    return found


class EveryRowIsConvertedOrSaysWhyNot(unittest.TestCase):
    def test_a_row_that_mentions_a_figure_and_lists_none_has_a_reason_and_a_reason_is_for_such_a_row(self):
        self.assertEqual(sorted(mentions_without_figures()), sorted(LEFT_WITHOUT_FIGURES))

    def test_the_reasons_are_one_of_four(self):
        self.assertTrue(set(LEFT_WITHOUT_FIGURES.values()) <= {PD, CC, ND, NY})

    def test_a_new_row_with_neither_is_found(self):
        gone = dict(LEFT_WITHOUT_FIGURES)
        key = next(iter(gone))
        del gone[key]
        self.assertEqual(sorted(set(mentions_without_figures()) - set(gone)), [key])


class Legal(unittest.TestCase):
    def test_the_legal_operator_names_the_rule_and_the_reviewer_checks_it_against_the_clause(self):
        folder = DEPARTMENTS / "legal-compliance"
        operator, reviewer = (delivered(folder, folder / f"legal-{r}.blueprint.json") for r in ("operator", "reviewer"))
        self.assertIn("name the rule that gives each date (its start, direction, length and kind of days), and take every date from the figures sheet", operator)
        self.assertIn("check each date's start, direction, length and rule against the clause: the dates come from the figures sheet", reviewer)
        for gone in ("work out every date again", "show how you worked out every date"):
            self.assertNotIn(gone, operator + reviewer)


class TheRehearsalAndTheOtherPartsAgree(unittest.TestCase):
    def test_the_finance_rehearsal_route_is_a_route_that_relies_on_figures(self):
        sheet = (DEPARTMENTS / "finance" / "README.md").read_text(encoding="utf-8")
        self.assertIn("R01", figures_rows(sheet))

    def test_the_examples_note_names_the_figures_rehearsal(self):
        text = (ROOT / "blueprint-contract" / "examples" / "test-mode" / "REHEARSAL.md").read_text(encoding="utf-8")
        self.assertIn("test_figures_rehearsal.py", text)


if __name__ == "__main__":
    unittest.main()
