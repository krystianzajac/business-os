"""Four gaps that an outside review of a newer department pair found, checked against the nine pairs that were already here.

1. A daily deadline check that runs on weekdays only misses what falls due, or turns urgent, on a Saturday, a Sunday or a public holiday.
2. Operations: a privacy report must hold the affected work, as the playbook's rule 11 says to stop it.
3. Where a line names several recipients, the playbook's own words decide whether every one of them must be reached (the first eligible fallback then
   takes the place of one who is excluded) or whether any one is enough (no fallback is added).
4. An approval must record the revision of a frozen plan, or of the revision a release rests on, when a later act relies on it; otherwise an act whose
   approval names no revision goes ahead.

Offline only. It reads the Blueprints, the team sheets and the playbooks; it does not show that any agent obeys them.
"""
from __future__ import annotations

import datetime
import json
import re
import sys
import unittest
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(Path(__file__).resolve().parent))
import test_department_shared_rules as sh  # noqa: E402

DEPARTMENTS = ROOT / "blueprint-contract" / "departments"
ADD = sh.ADD
RULE = ('Where a line carries the mark "(also added when any usual recipient is concerned)" in the last column, and one of its usual recipients is, or may be, the person '
        "concerned, the others still get the warning and the first eligible fallback takes the excluded one's place, so every required recipient stays covered. On a line "
        "without the mark, the warning goes to the usual recipients who are still eligible, and to the first eligible fallback only when none of them is.")

# --- 1. weekends ---
DAILY = {  # pair: (the file of the agent that owns the daily check, the check, the sheet table that lists the schedule or None)
    "customer-experience": ("customer-support", "daily-open-case-list", True),
    "executive-management": ("executive-analyst", "daily-exception-sweep", True),
    "finance": ("finance-operator", "daily-cash-check", False),
    "it-cybersecurity": ("it-operator", "daily-checks", False),
    "legal-compliance": ("legal-operator", "daily-deadline-sweep", False),
    "operations": ("operations-coordinator", "daily-exception-and-atp-reconciliation", True),
    "project-management": ("project-planner", "daily-exception-sweep", True),
    "quality-management": ("quality-operator", "daily-sweep", False),
}
FILES = {"customer-experience": ("customer-support", "customer-reviewer"), "executive-management": ("executive-analyst", "executive-reviewer"),
         "finance": ("finance-operator", "finance-reviewer"), "it-cybersecurity": ("it-operator", "it-reviewer"), "legal-compliance": ("legal-operator", "legal-reviewer"),
         "operations": ("operations-coordinator", "operations-reviewer"), "project-management": ("project-planner", "project-reviewer"),
         "quality-management": ("quality-operator", "quality-reviewer")}


def spec(pair: str, name: str) -> dict:
    return json.loads((DEPARTMENTS / pair / f"{name}.blueprint.json").read_text(encoding="utf-8"))["spec"]


def duties(pair: str) -> list[dict]:
    return [o for name in FILES[pair] for o in spec(pair, name)["obligations"]]


def field(text: str, low: int, high: int) -> set[int]:
    out: set[int] = set()
    for part_ in text.split(","):
        if part_ == "*":
            out |= set(range(low, high + 1))
        elif "-" in part_:
            a, b = part_.split("-")
            out |= set(range(int(a), int(b) + 1))
        else:
            out.add(int(part_))
    return out


def fires_on(cron: str, day: datetime.date) -> bool:
    """Whether a five-field cron fires on this real date: its day of the month, month and weekday (0 or 7 is Sunday) all evaluated."""
    _, _, dom, month, dow = cron.split()
    weekday = day.isoweekday() % 7
    days_ok, dow_ok = day.day in field(dom, 1, 31), weekday in {d % 7 for d in field(dow, 0, 7)}
    both = dom != "*" and dow != "*"
    return day.month in field(month, 1, 12) and ((days_ok or dow_ok) if both else (days_ok and dow_ok))


SATURDAY, SUNDAY = datetime.date(2027, 1, 16), datetime.date(2027, 1, 17)  # clear of every monthly and quarterly duty
HOLIDAYS = (datetime.date(2027, 1, 1), datetime.date(2027, 12, 27))  # a Friday and a Monday that are public holidays in the business's usual calendar


class WeekendDeadlines(unittest.TestCase):
    def test_a_daily_check_runs_on_a_saturday_a_sunday_and_a_public_holiday_and_nothing_else_does(self):
        for pair, (agent, duty_id, _) in DAILY.items():
            with self.subTest(pair=pair):
                every = duties(pair)
                daily = next(o for o in every if o["id"] == duty_id)
                for day in (SATURDAY, SUNDAY, *HOLIDAYS):
                    self.assertTrue(fires_on(daily["cron"], day), f"{daily['cron']} on {day}")
                for day in (SATURDAY, SUNDAY):
                    self.assertEqual([o["id"] for o in every if fires_on(o["cron"], day)], [duty_id], day)  # no weekly or monthly report became daily
                # a day-of-month duty that falls on a weekend is evaluated on its real date, and the daily check still runs that day
                monthly = [o for o in every if o["cron"].split()[2] != "*"]
                self.assertTrue(monthly)
                weekend_dates = [d for o in monthly for d in (datetime.date(2027, 1, 1) + datetime.timedelta(n) for n in range(365))
                                 if d.isoweekday() >= 6 and fires_on(o["cron"], d)]
                self.assertTrue(weekend_dates, pair)
                for d in weekend_dates:
                    self.assertTrue(fires_on(daily["cron"], d), d)

    def test_a_daily_check_with_nothing_to_report_stays_silent_and_the_sheet_says_who_is_reachable(self):
        for pair, (agent, duty_id, listed) in DAILY.items():
            with self.subTest(pair=pair):
                daily = next(o for o in spec(pair, agent)["obligations"] if o["id"] == duty_id)
                self.assertIn("Nothing when clean.", daily["description"])
                self.assertIn("Every day, weekends too:", daily["description"])
                sheet = sh.raw_sheet(pair)
                carrier = next(l for l in sheet.split("\n") if re.match(r"\| \d+ \| A carrier and a deputy", l))
                self.assertIn("reachable whenever the agents work and on every day the daily check runs, weekends and public holidays included", carrier)
                if listed:
                    row = next(l for l in sheet.split("\n") if l.startswith(f"| `{duty_id}` |"))
                    self.assertIn(f"`{daily['cron']}`", row)
                    self.assertIn("Every day, weekends and public holidays included:", row)
                    self.assertRegex(row, r"leaves nothing when")

    def test_each_sheet_lists_a_weekend_exercise_with_a_recorded_handover_among_what_is_outstanding(self):
        core = "a Saturday or a Sunday with no other task, the daily check finds a due item and the carrier or deputy passes it on"
        for pair in DAILY:
            with self.subTest(pair=pair):
                flat = " ".join(sh.raw_sheet(pair).split())
                self.assertEqual(flat.count("A weekend exercise with a recorded handover to the owner"), 1)
                self.assertIn(core, flat)


# --- 2. a privacy report holds the affected work (Operations) ---
OPS = "operations"


def ops_hold_lists() -> dict[str, str]:
    """The four places that list what holds the affected item: each agent's text and the carrier's two steps."""
    coordinator = " ".join(" ".join(spec(OPS, "operations-coordinator")["startText"]).split())
    reviewer = " ".join(" ".join(spec(OPS, "operations-reviewer")["startText"]).split())
    sheet = " ".join(sh.raw_sheet(OPS).split())
    return {
        "coordinator": re.search(r"Held items: for (.*?), save the warning and also hold the affected item", coordinator).group(1),
        "reviewer": re.search(r"If a draft or a warning shows (.*?), also say in the review that the affected item is held", reviewer).group(1),
        "step 2": re.search(r"For a warning about (.*?), the carrier also holds the affected item and every draft that shares", sheet).group(1),
        "step 5": re.search(r"When a warning from the reviewer, or its review, shows (.*?), the carrier also holds the affected item and every other draft", sheet).group(1),
    }


class PrivacyReportHolds(unittest.TestCase):
    def test_a_privacy_report_is_held_in_both_agents_and_both_carrier_steps_and_unrelated_work_goes_on(self):
        lists = ops_hold_lists()
        for place, text in lists.items():
            self.assertIn("a privacy report", text, place)
            self.assertIn("danger to a person", text, place)  # the older triggers are still there
            self.assertIn("a security or cyber exposure", text, place)
        # the item and the drafts that share its order, booking or stock line wait; an unrelated draft does not
        drafts = {"D1": "order-a", "D2": "order-a", "D3": "order-b"}
        held = {d for d, line in drafts.items() if line == "order-a"} if all("a privacy report" in t for t in lists.values()) else {"D1"}
        self.assertEqual(held, {"D1", "D2"})
        sheet = " ".join(sh.raw_sheet(OPS).split())
        self.assertIn("draft that shares its order, booking or stock line", sheet)
        self.assertIn("carry on with unrelated work", " ".join(" ".join(spec(OPS, "operations-coordinator")["startText"]).split()))
        for place in lists:  # taking it out of any one place is found
            changed = dict(lists, **{place: lists[place].replace("a privacy report", "")})
            self.assertFalse(all("a privacy report" in t for t in changed.values()), place)

    def test_a_privacy_report_in_operations_goes_by_the_catch_all_row_and_the_business_adds_its_contact(self):
        flat = " ".join(sh.raw_sheet(OPS).split())
        self.assertIn("A privacy report has no row in the playbook, so it goes by the row for any other urgent duty, to the Ops owner, and the business adds its privacy contact", flat)
        self.assertIn('"privacy": null', (ROOT / "playbooks" / "operations" / "CONFIG.template.json").read_text(encoding="utf-8").replace('"privacy":null', '"privacy": null'))

    def test_a_privacy_report_found_first_by_the_operations_reviewer_gets_its_own_warning_and_holds_related_work(self):
        reviewer = " ".join(" ".join(spec(OPS, "operations-reviewer")["startText"]).split())
        sheet = " ".join(sh.raw_sheet(OPS).split())
        lists = ops_hold_lists()
        # no warning from the coordinator is needed: the reviewer's own sentence reaches every matter that holds the item, the privacy report included
        warn = re.search(r"If a danger, or any matter that holds the affected item, is urgent and no warning in your task covers it, also save a warning as a draft of its own", reviewer)
        self.assertTrue(warn)
        self.assertIn("a privacy report", lists["reviewer"])
        self.assertIn("a privacy report", lists["step 5"])
        self.assertIn("shares its order, booking or stock line", sheet)
        self.assertIn("the carrier also holds the affected item and every other draft that shares its order, booking or stock line", sheet)

    def test_each_reviewer_can_raise_its_own_warning_for_every_matter_that_holds_work(self):
        for pair, (_, reviewer) in {**FILES, "people-culture": ("people-specialist", "people-reviewer"), "product-management": ("product-practitioner", "product-reviewer")}.items():
            with self.subTest(pair=pair):
                path = DEPARTMENTS / pair / f"{reviewer}.blueprint.json"
                text = " ".join((" ".join(json.loads(path.read_text(encoding="utf-8"))["spec"].get("startText") or []) or sh.raw_sheet(pair)).split())
                self.assertIn("If a danger, or any matter that holds the affected item, is urgent and no warning in your task covers it", text)
                self.assertNotIn("If a danger is urgent and no warning in your task covers it", text)

    def test_customer_experience_is_left_as_it_is_because_its_playbook_stops_nothing_for_privacy(self):
        rules = (ROOT / "playbooks" / "customer-experience" / "CORE_RULES.md").read_text(encoding="utf-8")
        self.assertNotRegex(rules, r"(?i)stop[^\n]*privacy|privacy[^\n]*stop")  # its rule 11 is about emergencies and human coverage


# --- 3. one of several required recipients is excluded ---
def playbook_text(pair: str, path: str) -> str:
    return " ".join((ROOT / "playbooks" / pair / path).read_text(encoding="utf-8").split())


# (pair, the sheet line's kind, whether the playbook requires every named recipient, the file and the words that decide it)
LINES = [
    ("it-cybersecurity", "A payroll cut-off that an IT change puts at risk", True, "AGENTS/README.md", "at once to the People owner, with the Finance owner"),
    ("it-cybersecurity", "A SEV1 or SEV2 signal, a credential reachable by an identity it was not issued to", True, "AGENTS/lead.md", "to the commander, deputy and security owner"),
    ("legal-compliance", "Suspected tampering with a signed copy or an unexpected signer", True, "AGENTS/verifier.md", "goes at once to the human legal owner and IT (L02)"),
    ("legal-compliance", "A signed copy that does not match the approved hash", True, "ROUTES.md", "holds as suspected tampering or fraud and goes to the legal owner and IT"),
    ("legal-compliance", "Suspected tampering, an unexpected signer or altered text found by the verifier", True, "AGENTS/verifier.md", "goes at once to the human legal owner and IT (L02)"),
    ("quality-management", "Serious risk or harm", False, "AGENTS/README.md", "if the accountable Quality human and the deputy are the person concerned, conflicted or unavailable"),
    ("quality-management", "Suspected falsified evidence", False, "AGENTS/README.md", "if the accountable Quality human and the deputy are the person concerned, conflicted or unavailable"),
    ("quality-management", "Credible harm, an unknown or stale hold source, transfer of held units, or pressure on a reviewer", False, "AGENTS/lead.md", "and to independent escalation if both are conflicted or unavailable"),
    ("quality-management", "Urgent harm or a stale hold source", False, "AGENTS/qms-steward.md", "and to independent escalation if both are conflicted or unavailable"),
    ("project-management", "A warning where the Lead is implicated", False, "AGENTS/README.md", "raises the matter directly with the sponsor or the Executive owner"),
    ("project-management", "A blocking finding suppressed, or the Lead implicated, raised by the devil's advocate", False, "AGENTS/devils-advocate.md", "raise it directly with the sponsor or the Executive owner"),
]


class ExcludedRecipient(unittest.TestCase):
    def test_customer_experience_gives_the_carrier_one_answer_for_the_privacy_and_legal_row(self):
        sheet = sh.raw_sheet("customer-experience")
        row = next(l for l in sheet.split("\n") if l.startswith("| Privacy and Legal owners"))
        self.assertIn(ADD, row)
        self.assertIn("Acts for their own area", playbook_text("customer-experience", "AGENTS/README.md"))
        flat = " ".join(sheet.split())
        self.assertIn(RULE, flat)
        self.assertNotIn("Where a row has two usual recipients and one of them is concerned, the other still receives it at once.", flat)

    def line(self, pair: str, kind: str) -> list[str]:
        return next(r for r in sh.routes_sheet(sh.raw_sheet(pair)) if r[1].startswith(kind))

    def test_the_mark_is_on_a_line_exactly_where_the_playbook_requires_every_named_recipient(self):
        for pair, kind, every, path, words in LINES:
            with self.subTest(pair=pair, kind=kind):
                self.assertIn(words, playbook_text(pair, path))
                row = self.line(pair, kind)
                self.assertEqual(ADD in row[3], every)
                usual, fallbacks = sh.routes_ids(row[2]), sh.routes_ids(row[3])
                for out in usual:
                    got = sh.routes_eligible(row, {out})
                    self.assertTrue(set(usual) - {out} <= set(got))  # the others still get it
                    if every and fallbacks:  # the first eligible fallback takes the excluded one's place
                        self.assertEqual([x for x in got if x not in usual], fallbacks[:1])
                    else:  # any one is enough: no fallback is added while one usual recipient is left
                        self.assertEqual([x for x in got if x not in usual], [])
                if every and fallbacks:
                    got = sh.routes_eligible(row, {usual[0], fallbacks[0]})
                    self.assertEqual([x for x in got if x not in usual], fallbacks[1:2])  # the first eligible one, not the first one

    def test_one_general_sentence_gives_the_carrier_one_answer_on_every_line(self):
        for pair in ("customer-experience", "executive-management", "finance", "it-cybersecurity", "legal-compliance", "operations", "people-culture",
                     "project-management", "quality-management", "product-management"):
            flat = " ".join(sh.raw_sheet(pair).split())
            self.assertEqual(flat.count(RULE), 1, pair)  # the same rule, word for word, once, in each of the ten sheets
            for older in ("Where two people share a line, the other receives it", "Where a line names two usual recipients, each receives it in their own right",
                          "Where the row of the Privacy and Legal owners has two usual recipients"):
                self.assertNotIn(older, flat, pair)
        legal = " ".join(sh.raw_sheet("legal-compliance").split())
        self.assertIn("the rule under People and routes says who else gets it when one of them is concerned", legal)
        self.assertNotIn("the board takes the place of the one concerned", legal)  # the board replaces nobody on a line without the mark
        deadline = self.line("legal-compliance", "No signatory or qualified owner can act before a deadline")
        self.assertEqual(sh.routes_eligible(deadline, {"board"}), ["legal-owner"])
        # the lines that name several recipients and carry the mark are exactly those where the playbook requires every one of them
        marked = {pair: sorted(r[1][:40] for r in sh.routes_sheet(sh.raw_sheet(pair)) if len(sh.routes_ids(r[2])) > 1 and ADD in r[3])
                  for pair in ("it-cybersecurity", "legal-compliance", "quality-management")}
        self.assertEqual(marked["it-cybersecurity"], sorted(k[:40] for p, k, e, *_ in LINES if p == "it-cybersecurity" and e))
        self.assertEqual(marked["legal-compliance"], sorted(k[:40] for p, k, e, *_ in LINES if p == "legal-compliance" and e))
        self.assertEqual(marked["quality-management"], ["A recall", "A serious incident", "A statutory or legal reporting deadline"])


# --- 4. the approval records the frozen plan, or the revision the act rests on ---
FROZEN = (("people-culture", "R03", "plan"), ("quality-management", "R04", "revision"))


class FrozenRevision(unittest.TestCase):
    def test_an_act_stops_when_its_approval_names_no_revision_of_the_frozen_source_and_when_it_was_replaced(self):
        for pair, route, source in FROZEN:
            with self.subTest(pair=pair, route=route):
                sheet = sh.raw_sheet(pair)
                draft, act = sh.sources_table(sheet)[route]
                self.assertIn(source, draft)  # the draft's review and approval record it
                self.assertIn(source, act)
                self.assertEqual(sh.route_case(sheet, pair, route, "act", set(), {source}), "stop")  # no revision recorded in the approval
                self.assertEqual(sh.route_case(sheet, pair, route, "act", {source}), "stop")  # replaced under unchanged text
                self.assertEqual(sh.route_case(sheet, pair, route, "draft", {source}), "stop")  # a draft is not finished on a changed one
                self.assertEqual(sh.route_case(sheet, pair, route, "act", set(), set()), "go")  # with every source read and recorded, it goes on

    def test_a_permission_that_is_read_afresh_at_the_act_needs_no_recorded_revision(self):
        # The recipient list and the mandate decide whether the act is allowed now; a replaced one that no longer permits it stops the act, so
        # no revision is recorded for them. A plan or a revision decides what the draft was judged against, so it is.
        fin = sh.raw_sheet("finance")
        for route, source in (("R05", "mandate"),):
            draft, act = sh.sources_table(fin)[route]
            self.assertIn(source, act)
            self.assertNotIn(source, draft)
            self.assertEqual(sh.route_case(fin, "finance", route, "act", {source}), "stop")
        self.assertIn("A reader list that changed after sign-off is reported in the draft and stops the send", " ".join(fin.split()))


# --- 4b. every route of every pair: every source an act relies on is recorded by the approval, or its exception is named, with why a replacement cannot change what was approved ---
CONTROL = ("a control record (a stop, a revocation, a limit, a lease or a hold)",
           "the approved text was not derived from its content, and a replaced one that matters stops the act at the live check")
PERMISSION = ("an authority, approval, review or permission",
              "it decides whether the act is allowed now, not what was approved, and a replaced one that no longer permits the act stops it at the live check")
STATE = ("the live state of what the act touches",
         "the approved text names what it acts on and does not copy this state, and a changed state is found at the live check")
ACT_ONLY = {  # source: (reason, why a replacement cannot change what was approved)
    **{s: CONTROL for s in ("stop", "revocations", "policy-epoch", "limits", "stop-and-revocation", "leases", "lease-state", "lease", "hold", "hold-status", "quality-hold",
                            "contact-holds", "containment")},
    **{s: PERMISSION for s in ("mandate", "authority", "approval-record", "approval-state", "action-state", "one-signer-decision", "essential-notice-authority",
                               "notice-authority", "test-scope", "issuance-policy", "access-grant", "publication-gate", "terms-check", "conflicts-check", "legal-review",
                               "reporting-decision", "legal-determination", "compliance-confirmation", "action-acceptance", "decision-record", "customs-clearance",
                               "finance-reservation", "reservation", "spend-reservation", "contact-policy", "contact-owner", "jurisdiction", "capacity", "capability")},
    **{s: STATE for s in ("custody", "site-conditions", "identity-state", "payee-details", "claim-record", "protection-state", "break-glass-state", "isolation-tests",
                          "people-event", "competence", "calibration", "recurrence", "access-readback", "payroll-cutoff", "send-queue")},
}
OWN_TEXT = "the approved text cites the evidence with its as-of date, so it names what it was derived from; a later change is a new draft, and the act reads the sources again"
OWN_EVIDENCE = {  # a route whose draft relies on its own evidence only: (pair, route): (reason, why)
    ("customer-experience", "R8"): ("case themes and a help article: the counts and the version the article covers are in the text", OWN_TEXT),
    ("customer-experience", "R9"): ("a closing check: the outcome it proved is in the text and the case state is read again when it closes", OWN_TEXT),
    ("finance", "R08"): ("a budget and forecast: the figures and assumptions are in the text", OWN_TEXT),
    ("finance", "R09"): ("a margin and price analysis: the figures and definitions are in the text", OWN_TEXT),
    ("finance", "R13"): ("draft policies with blanks: nothing in them is derived from a record", OWN_TEXT),
    ("it-cybersecurity", "IT01"): ("an asset and tool list: each entry names its source system and date", OWN_TEXT),
    ("it-cybersecurity", "IT10"): ("access and retention gaps: each names its record and date", OWN_TEXT),
    ("it-cybersecurity", "IT12"): ("assurance questions and a plan: answers are cited with their dates", OWN_TEXT),
    ("legal-compliance", "L07"): ("law changes marked unverified: each names its source and date", OWN_TEXT),
    ("quality-management", "R09"): ("an audit plan and questions: each names the record it samples", OWN_TEXT),
    ("executive-management", "E05"): ("decision items, agendas and minutes drafts: the attendees are in the text and the owner's agreement is read again", OWN_TEXT),
    ("executive-management", "E10"): ("accepted outcomes and one proposed fix: the figures are in the text", OWN_TEXT),
    ("project-management", "PM02"): ("a page of items in their authors' words: the words are the text", OWN_TEXT),
    ("project-management", "PM04"): ("a sweep list and status: the computed colour is shown with its inputs", OWN_TEXT),
    ("people-culture", "R02"): ("a job advert and criteria fixed before applications open: the criteria are the text", OWN_TEXT),
    ("people-culture", "R05"): ("a training plan and due list: each date is shown with its source", OWN_TEXT),
    ("people-culture", "R06"): ("a blank form and checklist: nothing in them is derived from a record", OWN_TEXT),
    ("people-culture", "R07"): ("policy text and blank forms: nothing in them is derived from a record", OWN_TEXT),
    ("people-culture", "R10"): ("single points by role ID: each is shown with its record and date", OWN_TEXT),
    ("people-culture", "R11"): ("a yearly plan and totals: the totals are in the text", OWN_TEXT),
    ("product-management", "R2"): ("a page of requests with a drafted reply to every asker: the askers are named in the text by record ID", OWN_TEXT),
}
RECORDED = (("people-culture", "R01", "capacity-baseline"), ("people-culture", "R09", "policy"), ("quality-management", "R01", "revision"),
            ("quality-management", "R02", "revision"), ("quality-management", "R04", "revision"), ("quality-management", "R07", "revision"),
            ("quality-management", "R10", "revision"), ("finance", "R02", "billing-event"), ("finance", "R07", "recipient-list"), ("finance", "R10", "recipient-list"),
            ("finance", "R06", "filing-calendar"), ("finance", "R11", "facility-terms"), ("finance", "R12", "filing-calendar"), ("finance", "R14", "share-register"),
            ("customer-experience", "R11", "terms-register"), ("customer-experience", "R3", "device-state"), ("people-culture", "R03", "plan"),
            ("product-management", "R3", "recipients"), ("product-management", "R4", "recipients"), ("product-management", "R6", "recipients"),
            ("product-management", "R7", "recipients"), ("product-management", "R8", "recipients"))


class EveryRoute(unittest.TestCase):
    def test_every_source_an_act_relies_on_is_recorded_or_its_exception_holds_in_all_three_cases(self):
        used, unrecorded, own = set(), 0, set()
        for pair, cfg in sh.SOURCES.items():
            sheet = sh.raw_sheet(pair)
            for route, (draft, act) in cfg["routes"].items():
                if not act:
                    continue
                for source in act:
                    where = (pair, route, source)
                    current = sh.route_case(sheet, pair, route, "act", set(), set())
                    replaced = sh.route_case(sheet, pair, route, "act", {source})
                    missing = sh.route_case(sheet, pair, route, "act", set(), {source})
                    other = next((x for x in sorted({x for d, a in sh.sources_table(sheet).values() for x in (d or []) + (a or [])}) if x not in act), None)
                    if other:
                        self.assertEqual(sh.route_case(sheet, pair, route, "act", {other}), "go", where)  # a check is scoped to the act: another route's source does not stop it
                    self.assertEqual((current, replaced), ("go", "stop"), where)  # a current source goes ahead; a replaced one stops
                    if draft is not None and source in draft:
                        self.assertEqual(missing, "stop", where)  # the approval names no revision: the act stops
                        continue
                    # not recorded: the exception must be named, with why a replacement cannot change what was approved
                    self.assertEqual(missing, "go", where)
                    unrecorded += 1
                    if draft is None:
                        self.assertIn((pair, route), OWN_EVIDENCE, where)
                        own.add((pair, route))
                    else:
                        self.assertIn(source, ACT_ONLY, where)
                        used.add(source)
        self.assertEqual(own, set(OWN_EVIDENCE))
        self.assertEqual(sorted(set(ACT_ONLY) - used), [], "an allowed exception that no route uses any more")
        self.assertGreater(unrecorded, 100)
        for reason, why in [*ACT_ONLY.values(), *OWN_EVIDENCE.values()]:
            self.assertTrue(reason and why)
            self.assertNotIn("\n", reason + why)
        for pair, route, source in RECORDED:  # the frozen bases and approved audiences are in the draft, never an exception
            draft, act = sh.sources_table(sh.raw_sheet(pair))[route]
            self.assertTrue(draft is not None and source in draft and source in act, (pair, route, source))
            self.assertNotIn(source, ACT_ONLY if source not in ("recipients",) else (), (pair, route, source))


if __name__ == "__main__":
    unittest.main()
