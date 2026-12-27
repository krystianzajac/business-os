"""Executive and Project management Blueprints: the decisions of the last review, each read from the sheets and the start texts and each shown to fail when it is removed and when it is reversed.

Offline only. Every helper takes its answer from the text it is given, so a changed sheet gives a changed answer; nothing here runs an agent. The decisions:
  (a) a distribution or recipient list is part of what a person approves, and is read again at the send (E07, PM07), and a booked invite's attendees and calendar are read again at the booking (E05);
  (b) a rebaseline that affects a company key result goes to the Executive owner, even inside tolerance, and an unclear case counts as affected (PM05);
  (c) a security or cyber exposure goes first to the sponsor when it is only a project's own matter, and to the Executive owner for a portfolio matter, a named exception or an unknown scope (PM);
  (d) a named source that cannot be read is a FAIL with a direct warning, and CANNOT VERIFY is for an incomplete task;
  (e) E02 also starts on the annual or quarterly cycle, with no pivot proposed;
  (f) the run-count, session and restart text lives once in the contract, and the two sheets point to it.
"""
from __future__ import annotations

import re
import sys
import unittest
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(Path(__file__).resolve().parent))
from test_customer_experience_blueprints import part, table  # noqa: E402
import test_department_shared_rules as sh  # noqa: E402
import test_executive_management_blueprints as ex  # noqa: E402

EX, PM = "executive-management", "project-management"
AGENTS = {EX: ("executive-analyst", "executive-reviewer"), PM: ("project-planner", "project-reviewer")}
CAUGHT: list[tuple[str, bool]] = []


def flat(text: str) -> str:
    return " ".join(text.replace("**", "").split())


def caught(label: str, ok, sheet: str, mutants: list[tuple[str, str]]) -> None:
    """`ok(sheet)` is True when every scenario of one decision comes out as reviewed. Each mutant sheet must make it False (or break the lookup)."""
    assert ok(sheet), label
    for what, changed in mutants:
        try:
            found = not ok(changed)
        except (StopIteration, IndexError, KeyError, AssertionError):
            found = True
        CAUGHT.append((f"{label}: {what}", found))
        assert found, f"{label}: {what} not caught"


def change(sheet: str, old: str, new: str) -> str:
    assert sheet.count(old) == 1 and new != old, old[:70]
    return sheet.replace(old, new)


# (a) A recipient list is approved with the text, and read again at the send.
FRESH = {EX: "A reader added to a distribution list, or changed, after the owner approved it makes that approval void even where the report text is unchanged: the owner signs off the changed list again before anything is sent.",
         PM: "A reader added to a customer report's recipient list, or changed, after the relationship owner approved it makes that approval void even where the report text is unchanged: the list is approved again before anything is sent."}


def send_with_changed_readers(pair: str, route: str, sheet: str, readers_changed: bool, activity: str | None = None) -> str:
    """What the carrier's step 8 makes a person do for a report whose readers were changed after approval, with the text unchanged."""
    stop = sh.route_case(sheet, pair, route, "act", {"recipients"} if readers_changed else set(), activity=activity) == "stop"
    if stop and FRESH[pair] in flat(sheet):
        return "fresh approval"
    return "stop" if stop else "send"


def recipients_decision(pair: str, route: str, activity: str | None = None):
    def ok(s: str) -> bool:
        return (sh.route_case(s, pair, route, "draft", {"recipients"}, activity=activity) == "stop"  # the review and the approval record the list's revision
                and sh.route_case(s, pair, route, "act", {"recipients"}, activity=activity) == "stop"
                and sh.route_case(s, pair, route, "act", set(), {"recipients"}, activity=activity) == "stop"  # the draft relied on it, so a missing baseline stops the send
                and send_with_changed_readers(pair, route, s, True, activity) == "fresh approval" and send_with_changed_readers(pair, route, s, False, activity) == "send")
    return ok


# (a) E05: a booking reads the calendar and the attendee list again at the booking step; the draft finishes without either.
BOOKING = "A booking follows the shared booking recipe at the booking step: the calendar is read again and checked for an existing invite with the same title, time and attendees, so an invite created after the draft was approved stops the booking."
CALENDAR_DEF = "`calendar` is a current read of the owner's calendar at the booking step, with a check for an existing invite with the same title, time and attendees"


MATCH = "The proposed attendees must match the owner's recorded agreement: an added or missing attendee, or no recorded agreement, stops the booking, and the agenda draft goes on."


def booking_allowed(sheet: str, proposed: set, agreed) -> str:
    """The booking step: with the sheet's rule, an added or missing attendee or no recorded agreement is a source that does not permit the act; without it the sender may pick anyone."""
    bad = {"attendees"} if agreed is None or proposed != agreed else set()
    if MATCH not in flat(sheet):
        bad = set()
    return "stop" if sh.route_case(sheet, EX, "E05", "act", bad) == "stop" else "book"


def booking_decision(s: str) -> bool:
    f = flat(s)
    return (sh.sources_table(s)["E05"][0] is None
            and sh.route_case(s, EX, "E05", "act", {"calendar"}) == "stop"  # an invite created after the draft was approved, or a calendar that cannot be read
            and sh.route_case(s, EX, "E05", "act", {"attendees"}) == "stop"
            and sh.route_case(s, EX, "E05", "act", set(), {"calendar"}) == "go"  # only the act relies on it: a fresh read, no baseline
            and sh.route_case(s, EX, "E05", "draft", {"calendar"}) == "go" and sh.route_case(s, EX, "E05", "draft", {"attendees"}) == "go"  # the draft finishes on its own
            and BOOKING in f and CALENDAR_DEF in f and MATCH in f and "Finishing the draft needs none of these reads." in f and booking_allowed(s, {"a"}, {"a"}) == "book" and booking_allowed(s, {"a", "b"}, {"a"}) == "stop" and booking_allowed(s, {"a"}, {"a", "b"}) == "stop" and booking_allowed(s, {"a", "b"}, {"a", "b"}) == "book" and booking_allowed(s, {"a"}, None) == "stop")


# (b) PM05: a company key result.
KR_WITHIN = "A baseline change within tolerance that affects no company key result"
KR_EXEC = "A baseline change beyond tolerance, or one that affects a company key result"
UNCLEAR = "If it is not clear whether a change affects a company key result, it counts as affected."


def baseline_deciders(sheet: str, within_tolerance: bool, key_result: str) -> list[str]:
    """Who decides a baseline change, from the sheet's table. `key_result` is "no", "yes" or "unclear"; unclear counts as affected only where the sheet says so."""
    affected = key_result == "yes" or (key_result == "unclear" and UNCLEAR in flat(sheet))
    return sh.required_approvers(sheet, KR_WITHIN if within_tolerance and not affected else KR_EXEC)


def key_result_decision(s: str) -> bool:
    return (baseline_deciders(s, True, "no") == ["sponsor", "domain-owner"] and baseline_deciders(s, True, "yes") == ["executive-owner", "domain-owner"]
            and baseline_deciders(s, True, "unclear") == ["executive-owner", "domain-owner"] and baseline_deciders(s, False, "no") == ["executive-owner", "domain-owner"]
            and baseline_deciders(s, False, "yes") == ["executive-owner", "domain-owner"])


# (c) PM: a security or cyber exposure, by scope.
K_PROJECT = "A security or cyber exposure that is only a project's own matter"
K_PORTFOLIO = "A security or cyber exposure that is a portfolio matter, or whose scope is not known"
OUR_RULE = "Where the scope is not known the playbook says nothing, so, as a rule of ours, the Executive owner is first."
NAMED = ["A quality hold", "An incident, an unknown write or a revocation", "Suspected fraud or theft", "A payroll cut-off", "A statutory or legal deadline", "A legal hold", "Danger to a person"]


def exposure_recipients(sheet: str, scope: str, concerned: set[str]) -> list[str]:
    """Who gets a security or cyber exposure of this scope ("project", "portfolio" or "unknown"), from the sheet's routing lines."""
    rows = sh.routes_sheet(sheet)
    kind = {"project": K_PROJECT, "portfolio": K_PORTFOLIO, "unknown": K_PORTFOLIO}[scope]
    if scope == "unknown":
        assert OUR_RULE in flat(sheet)  # the playbook names nothing for it: the sheet says so and labels the rule as ours
    return sh.routes_eligible(next(r for r in rows if r[1] == kind), concerned)


def exposure_with_duty(sheet: str, incident: bool, concerned: set[str]) -> list[str]:
    """Who gets a project-only exposure, which may also be an incident: the sponsor-first line applies only where the sheet says no named exception applies."""
    rows = sh.routes_sheet(sheet)
    pick = [next(r for r in rows if r[1] == K_PROJECT)]
    if incident:
        inc = next(r for r in rows if r[1] == "An incident, an unknown write or a revocation")
        pick = [inc] + (pick if EXCEPT not in flat(sheet) else [])
    got: list[str] = []
    for r in pick:
        got += [x for x in sh.routes_eligible(r, concerned)[:1] if x not in got]
    return got


EXCEPT = "the sponsor-first line for a project's own exposure applies only when no named exception applies"


def exposure_decision(s: str) -> bool:
    rows = sh.routes_sheet(s)
    named = all(sh.routes_eligible(next(r for r in rows if r[1] == k), set(sh.routes_ids(next(r for r in rows if r[1] == k)[2])))[:1] == ["executive-owner"] for k in NAMED)
    return (exposure_with_duty(s, True, {"it-owner"}) == ["executive-owner"] and exposure_with_duty(s, False, {"it-owner"}) == ["sponsor"]
            and exposure_with_duty(s, True, {"it-owner", "executive-owner"}) == ["sponsor"]
            and exposure_recipients(s, "project", {"it-owner"}) == ["sponsor"] and exposure_recipients(s, "project", {"it-owner", "sponsor"}) == ["executive-owner"]
            and exposure_recipients(s, "portfolio", {"it-owner"}) == ["executive-owner"] and exposure_recipients(s, "portfolio", {"it-owner", "executive-owner"}) == ["sponsor"]
            and exposure_recipients(s, "unknown", {"it-owner"}) == ["executive-owner"] and exposure_recipients(s, "project", set()) == ["it-owner"] and named)


# (d) A named source that cannot be read is a FAIL; CANNOT VERIFY is for an incomplete task.
UNREADABLE = {EX: "A source that the task names and that it cannot read is a FAIL with a direct warning that the carrier takes to the owner, never CANNOT VERIFY, which is for an incomplete task: a missing draft, history, actor or source name.",
              PM: "A source that the task names and that it cannot read is a FAIL with a direct warning that the carrier takes to the sponsor, never CANNOT VERIFY, which is for an incomplete task: a missing draft, history, actor or source name."}


def review_result(pair: str, reviewer: str, sheet: str, case: str) -> str:
    """What the reviewer's text and the sheet make it record. `case` is "unreadable" (a source its task names cannot be read), "no-draft", "no-history", "no-actor" or "no-source-name"."""
    r, s = flat(reviewer), flat(sheet)
    if case == "unreadable":
        return "FAIL" if "If a source that your task names cannot be read, the result is FAIL" in r and UNREADABLE[pair] in s else "CANNOT VERIFY"
    if case in ("no-draft", "no-history", "no-actor"):
        return "CANNOT VERIFY" if "If any of these is missing, including the history or your actor name, stop and save a review with the result CANNOT VERIFY" in r else "proceed"
    return "CANNOT VERIFY" if "CANNOT VERIFY is for an incomplete task: a missing draft, history, actor or source name" in r else "proceed"


def warning_goes_to(sheet: str) -> list[str]:
    row = next(r for r in sh.routes_sheet(sheet) if "cannot reach" in r[1])
    return sh.routes_eligible(row, set())


def unreadable_decision(pair: str, reviewer: str, who: str):
    def ok(s: str) -> bool:
        return (review_result(pair, reviewer, s, "unreadable") == "FAIL" and warning_goes_to(s) == [who]
                and all(review_result(pair, reviewer, s, c) == "CANNOT VERIFY" for c in ("no-draft", "no-history", "no-actor", "no-source-name")))
    return ok


# (e) E02 also starts on the annual or quarterly cycle.
def e02_starts(sheet: str, event: str) -> bool:
    cell = next(r for r in table(part(sheet, "Routes")) if r[0] == "E02")[1]
    if event == "cycle, no pivot":
        return "annual or quarterly cycle" in cell
    if event == "pivot marked do":
        return "pivot the owner marked do" in cell
    return "marked do" not in cell  # a pivot that is only captured starts nothing, unless the sheet says any pivot does


def e02_decision(s: str) -> bool:
    return e02_starts(s, "cycle, no pivot") and e02_starts(s, "pivot marked do") and not e02_starts(s, "pivot only captured")


# (f) The shared text lives once, in the contract.
CONTRACT_HEAD = "Department teams: runs, sessions and restart"
POINTER = "(../../README.md#department-teams-runs-sessions-and-restart)"
CONTRACT_GATES = [
    ("contract", "One start by the scheduler, whether or not it finds work. A retry is another run", "A retry is another run", "A retry is not a run"),
    ("contract", "A follow-up in the same session is not a new run; a new session is", "is not a new run", "is a new run"),
    ("contract", "Both kinds use the one `runsPerDay`; there is no second counter.", "no second counter", "a second counter"),
    ("contract", "Scheduled starts are counted first, so chat work never crowds out a standing duty.", "counted first", "counted last"),
    ("contract", "After any change of role, permissions, start text or Blueprint version, the old session is closed and a new one starts from the new text.", "the old session is closed", "the old session stays open"),
    ("contract", "A session that held another role is never reused for the reviewer, nor the reverse.", "never reused", "often reused"),
    ("contract", "Memory from the old session carries over only if it was approved.", "only if it was approved", "whether or not it was approved"),
    ("contract", "leaves one draft and not two, and treats old approvals and leases as dead.", "leaves one draft and not two", "leaves two drafts"),
    ("contract", "an unknown outcome stays unknown, and nothing is retried from memory.", "nothing is retried from memory", "everything is retried from memory"),
    ("contract", "Passing a configuration check does not count.", "does not count", "counts"),
    ("contract", "what was in flight is reconciled before anything resumes", "is reconciled before anything resumes", "is reconciled only after work resumes"),
    ("contract", "`restore` checks that state returns from the journal.", "returns from the journal", "need not return from the journal"),
    ("contract", "show that it resumes from the journal inside `rtoMinutes`", "resumes from the journal", "restarts from scratch"),
    ("contract", "Each agent has one role and the start text of its file.", "one role", "any role"),
]
MOVED = ["Both kinds use the one `runsPerDay`", "A follow-up in the same session is not a new run", "A session that held another role is never reused", "leaves one draft and not two", "Passing a configuration check does not count"]


def contract_section() -> str:
    text = (ROOT / "blueprint-contract" / "README.md").read_text(encoding="utf-8")
    return text.split(f"\n## {CONTRACT_HEAD}\n", 1)[1].split("\n## ", 1)[0]


def anchor(heading: str) -> str:
    return re.sub(r"\s", "-", re.sub(r"[^a-z0-9 -]", "", heading.lower()))


def sheet_points_once(sheet: str) -> bool:
    """The sheet points to the contract for the run count, the sessions and the restart, and holds none of the moved text itself."""
    return sheet.count(POINTER) == 3 and not [m for m in MOVED if m in flat(sheet)]


class Recipients(unittest.TestCase):
    def test_the_exact_recipient_list_is_approved_with_the_text_and_read_again_at_the_send(self):
        for pair, route, row, draft, own, act in (
                (EX, "E07", "| E07, board and investor drafts | `baseline`, `authority`, `sources`, `recipients`, `measures`, `figures` | `baseline`, `authority`, `sources`, `stop`, `recipients`, `clearances`, `measures`, `figures` |",
                 ("`sources`, `recipients`, `measures`, `figures` | `baseline`", "`sources`, `measures`, `figures` | `baseline`"), ("| E07, board and investor drafts | `baseline`, `authority`, `sources`, `recipients`, `measures`, `figures` | ", "| E07, board and investor drafts | its own evidence only | "), ("`stop`, `recipients`, `clearances`, `measures`, `figures` |", "`stop`, `clearances`, `measures`, `figures` |")),
                (PM, "PM07", "| PM07, customer report | `hold`, `sources`, `recipients`, `contract-clauses` | `hold`, `sources`, `recipients`, `revocations`, `stop`, `contract-clauses` |",
                 ("| PM07, customer report | `hold`, `sources`, `recipients`, `contract-clauses` | ", "| PM07, customer report | `hold`, `sources`, `contract-clauses` | "), ("| PM07, customer report | `hold`, `sources`, `recipients`, `contract-clauses` | ", "| PM07, customer report | its own evidence only | "), ("`sources`, `recipients`, `revocations`, `stop`, `contract-clauses` |", "`sources`, `revocations`, `stop`, `contract-clauses` |"))):
            sheet = sh.raw_sheet(pair)
            self.assertIn(row, sheet)
            caught(f"{route} recipient list", recipients_decision(pair, route, {EX: "board and investor drafts", PM: "customer report"}[pair]), sheet, [
                ("draft source removed", sheet.replace(row, row.replace(*draft))),
                ("draft source reversed", sheet.replace(row, row.replace(*own))),
                ("act source removed", sheet.replace(row, row.replace(*act))),
                ("fresh approval removed", change(sheet, FRESH[pair], "")),
                ("fresh approval reversed", change(sheet, FRESH[pair], FRESH[pair].replace("makes that approval void", "leaves that approval standing"))),
            ])

    def test_a_booking_reads_the_calendar_and_the_attendees_at_the_booking_step_and_the_draft_finishes_without_them(self):
        sheet = sh.raw_sheet(EX)
        row = next(l for l in sheet.split("\n") if l.startswith("| E05 |") and l.count("|") == 4)
        caught("E05 booking", booking_decision, sheet, [
            ("calendar removed from the act", sheet.replace(row, row.replace("`calendar`, ", ""))),
            ("attendees removed from the act", sheet.replace(row, row.replace(", `attendees`", ""))),
            ("any attendee the sender picks", change(sheet, MATCH, "The sender may pick any attendee.")),
            ("agreement reversed", change(sheet, MATCH, MATCH.replace("an added or missing attendee, or no recorded agreement, stops the booking", "an added attendee stops nothing"))),
            ("calendar moved into the draft", sheet.replace(row, row.replace("| its own evidence only |", "| `calendar` |"))),
            ("booking sentence removed", change(sheet, BOOKING, "")),
            ("booking sentence reversed", change(sheet, BOOKING, BOOKING.replace("stops the booking", "does not stop the booking"))),
            ("calendar definition removed", change(sheet, CALENDAR_DEF, "")),
            ("draft needs the reads", change(sheet, "Finishing the draft needs none of these reads.", "Finishing the draft needs all of these reads.")),
        ])

    def test_the_owners_sign_off_names_the_list_and_every_other_route_that_names_a_reader_was_checked(self):
        # The playbook's own words: the E07 form asks the owner to approve text and distribution list; the booking recipe says the attendees are exactly the ones agreed;
        # the playbook's PM07 route says the relationship owner approves the report and recipients. No other route of either sheet makes a reader list part of its decision.
        for pair, route in ((EX, "E07"), (PM, "PM07")):
            self.assertIn("recipients", sum((x or [] for x in sh.sources_table(sh.raw_sheet(pair))[route]), []), (pair, route))
        for pair in (EX, PM):
            have = {r.split(", ")[0] for r, (d, a) in sh.sources_table(sh.raw_sheet(pair)).items() if "recipients" in (d or []) + (a or [])}
            self.assertEqual(have, {"E07"} if pair == EX else {"PM07"}, pair)


class KeyResultAndExposure(unittest.TestCase):
    def test_a_change_that_affects_a_company_key_result_goes_to_the_executive_owner_even_inside_tolerance(self):
        sheet = sh.raw_sheet(PM)
        caught("PM05 key result", key_result_decision, sheet, [
            ("executive row removed", sh.drop_row(sheet, KR_EXEC, "executive-owner")),
            ("executive row reversed", sh.swap_in_row(sheet, KR_EXEC, "`executive-owner`", "`sponsor`")),
            ("sponsor row reversed", sh.swap_in_row(sheet, KR_WITHIN, "`sponsor`", "`executive-owner`")),
            ("domain owner removed from the ordinary change", sh.drop_row(sheet, KR_WITHIN, "domain-owner")),
            ("unclear removed", change(sheet, UNCLEAR, "")),
            ("unclear reversed", change(sheet, UNCLEAR, UNCLEAR.replace("it counts as affected", "it counts as unaffected"))),
        ])

    def test_a_project_only_exposure_goes_first_to_the_sponsor_and_the_rest_to_the_executive_owner(self):
        sheet = sh.raw_sheet(PM)
        project = next(l for l in sheet.split("\n") if f"| {K_PROJECT} |" in l)
        portfolio = next(l for l in sheet.split("\n") if f"| {K_PORTFOLIO} |" in l)
        fraud = next(l for l in sheet.split("\n") if l.startswith("|") and "| Suspected fraud or theft |" in l and "`finance-owner`" in l)
        caught("PM security exposure", exposure_decision, sheet, [
            ("project line removed", sheet.replace(project, "")),
            ("project line reversed", sheet.replace(project, project.replace("`sponsor`, `executive-owner`", "`executive-owner`, `sponsor`"))),
            ("portfolio line removed", sheet.replace(portfolio, "")),
            ("portfolio line reversed", sheet.replace(portfolio, portfolio.replace("`executive-owner`, `sponsor`", "`sponsor`, `executive-owner`"))),
            ("named exception rule removed", change(sheet, EXCEPT, "the sponsor-first line")),
            ("named exception rule reversed", change(sheet, EXCEPT, EXCEPT.replace("only when no named exception applies", "also when a named exception applies"))),
            ("unknown scope rule removed", change(sheet, OUR_RULE, "")),
            ("named exception reversed", sheet.replace(fraud, fraud.replace("`executive-owner`, `sponsor`", "`sponsor`, `executive-owner`"))),
        ])


class Reviewers(unittest.TestCase):
    def test_a_source_that_cannot_be_read_is_a_fail_with_a_direct_warning_and_an_incomplete_task_is_cannot_verify(self):
        for pair, who in ((EX, "executive-owner"), (PM, "sponsor")):
            sheet, reviewer = sh.raw_sheet(pair), " ".join(ex.load(ex.DEPTS / pair, {"Reviewer": AGENTS[pair][1]})["Reviewer"]["startText"])
            find = "If a source that your task names cannot be read, the result is FAIL, never CANNOT VERIFY:"
            incomplete = "CANNOT VERIFY is for an incomplete task: a missing draft, history, actor or source name"
            ok = unreadable_decision(pair, reviewer, who)
            self.assertTrue(ok(sheet))
            mutants = [("sheet sentence removed", sheet.replace(UNREADABLE[pair], "")), ("sheet sentence reversed", sheet.replace(UNREADABLE[pair], UNREADABLE[pair].replace("is a FAIL", "is a PASS"))),
                       ("warning line reversed", sh.swap_in_row(sheet, next(r for r in sh.routes_sheet(sheet) if "cannot reach" in r[1])[1], "`" + who + "`", "`it-owner`"))]
            for what, changed in mutants:
                CAUGHT.append((f"{pair} unreadable source: {what}", not ok(changed)))
                self.assertFalse(ok(changed), what)
            for what, text in (("text sentence removed", reviewer.replace(find, "")), ("text sentence reversed", reviewer.replace(find, find.replace("is FAIL, never CANNOT VERIFY", "is CANNOT VERIFY, never FAIL"))),
                               ("incomplete task removed", reviewer.replace(incomplete, "")), ("incomplete task reversed", reviewer.replace(incomplete, incomplete.replace("an incomplete task", "an unreadable source")))):
                CAUGHT.append((f"{pair} unreadable source: {what}", not unreadable_decision(pair, text, who)(sheet)))
                self.assertFalse(unreadable_decision(pair, text, who)(sheet), what)


class Strategy(unittest.TestCase):
    def test_e02_also_starts_on_the_annual_or_quarterly_cycle_with_no_pivot_proposed(self):
        sheet = sh.raw_sheet(EX)
        cell = next(r for r in table(part(sheet, "Routes")) if r[0] == "E02")[1]
        self.assertIn("Starts on the annual or quarterly cycle, with no pivot proposed, or on a pivot the owner marked do", cell)
        caught("E02 trigger", e02_decision, sheet, [
            ("cycle removed", change(sheet, "Starts on the annual or quarterly cycle, with no pivot proposed, or on a pivot the owner marked do", "Starts on a pivot the owner marked do")),
            ("only a pivot again", change(sheet, "Starts on the annual or quarterly cycle, with no pivot proposed, or on a pivot the owner marked do", "Only for a pivot the owner marked do")),
            ("any pivot starts it", change(sheet, "Starts on the annual or quarterly cycle, with no pivot proposed, or on a pivot the owner marked do", "Starts on the annual or quarterly cycle, with no pivot proposed, or on any pivot")),
        ])


class SharedTextLivesOnce(unittest.TestCase):
    def test_the_contract_holds_the_run_count_the_sessions_and_the_restart_and_each_sentence_fails_when_removed_and_when_reversed(self):
        section = contract_section()
        t = {"contract": ex.norm(section)}
        self.assertEqual(ex.gate_problems(t, CONTRACT_GATES), [])
        for _, g, old, _ in CONTRACT_GATES:
            self.assertIn(old, g)
            self.assertEqual(t["contract"].count(ex.norm(g)), 1, g)
        missed, total = ex.gates_caught(t, CONTRACT_GATES)
        self.assertEqual(missed, [], f"{len(missed)} of {total} changes were not caught")
        CAUGHT.extend([("contract gate", True)] * (total - len(missed)) + [("contract gate", False)] * len(missed))

    def test_both_sheets_point_to_the_contract_and_repeat_none_of_it(self):
        contract = (ROOT / "blueprint-contract" / "README.md").read_text(encoding="utf-8")
        self.assertIn(f"## {CONTRACT_HEAD}\n", contract)
        self.assertEqual(anchor(CONTRACT_HEAD), POINTER.split("#")[1].rstrip(")"))
        for pair in (EX, PM):
            sheet = sh.raw_sheet(pair)
            ok = sheet_points_once
            self.assertTrue(ok(sheet), pair)
            for what, changed in (("pointer removed", sheet.replace(POINTER, "(../../README.md)", 1)), ("text repeated", sheet + "\nBoth kinds use the one `runsPerDay`.\n"),
                                  ("restart repeated", sheet + "\nPassing a configuration check does not count.\n")):
                CAUGHT.append((f"{pair} pointer: {what}", not ok(changed)))
                self.assertFalse(ok(changed), what)
            # the department's own limits and tests stay on the sheet
            self.assertIn("| `runsPerDay` | 12 | 12 | 24 |", sheet)
            self.assertIn("`run-count-by-kind`", sheet)



def tearDownModule():
    print(f"\nrepairs caught in this file: {sum(1 for _, f in CAUGHT if f)} of {len(CAUGHT)}", file=sys.stderr)


if __name__ == "__main__":
    unittest.main()
