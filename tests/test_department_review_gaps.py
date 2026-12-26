"""Four gaps that an outside review of a newer department pair found, checked against the nine pairs that were already here, and the tenth and eleventh (Product management, then Hardware and firmware) that follow the same rules.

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
    "hardware-firmware": ("hardware-engineer", "daily-expiry-check", True),
}
FILES = {"customer-experience": ("customer-support", "customer-reviewer"), "executive-management": ("executive-analyst", "executive-reviewer"),
         "finance": ("finance-operator", "finance-reviewer"), "it-cybersecurity": ("it-operator", "it-reviewer"), "legal-compliance": ("legal-operator", "legal-reviewer"),
         "operations": ("operations-coordinator", "operations-reviewer"), "project-management": ("project-planner", "project-reviewer"),
         "quality-management": ("quality-operator", "quality-reviewer"),
         "hardware-firmware": ("hardware-engineer", "hardware-reviewer")}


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
                     "project-management", "quality-management", "product-management", "hardware-firmware"):
            flat = " ".join(sh.raw_sheet(pair).split())
            self.assertEqual(flat.count(RULE), 1, pair)  # the same rule, word for word, once, in each of the eleven sheets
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
                               "finance-reservation", "reservation", "spend-reservation", "contact-policy", "contact-owner", "jurisdiction", "capacity", "capability", "clearances", "consent", "adviser-review", "permission")},
    **{s: STATE for s in ("custody", "site-conditions", "identity-state", "payee-details", "claim-record", "protection-state", "break-glass-state", "isolation-tests",
                          "people-event", "competence", "calibration", "recurrence", "access-readback", "payroll-cutoff", "send-queue", "equipment-checks", "case-state", "site-readiness")},
}
OWN_TEXT = "the approved text cites the evidence with its as-of date, so it names what it was derived from; a later change is a new draft, and the act reads the sources again"
OWN_EVIDENCE = {  # a route whose draft relies on its own evidence only: (pair, route): (reason, why)
    ("customer-experience", "R9"): ("a closing check: the outcome it proved is in the text and the case state is read again when it closes", OWN_TEXT),
    ("finance", "R09"): ("a margin and price analysis: the figures and definitions are in the text", OWN_TEXT),
    ("finance", "R13"): ("draft policies with blanks: nothing in them is derived from a record", OWN_TEXT),
    ("it-cybersecurity", "IT01"): ("an asset and tool list: each entry names its source system and date", OWN_TEXT),
    ("it-cybersecurity", "IT10, retention gaps"): ("retention gaps: each names its record, schedule and date", OWN_TEXT),
    ("it-cybersecurity", "IT10, access gaps"): ("access gaps: each names its record and date", OWN_TEXT),
    ("customer-experience", "R8, themes and defects"): ("case themes and repeat defects: the counts are in the text", OWN_TEXT),
    ("quality-management", "R05, placing a hold"): ("placing a hold: the stop and the revocations are all it needs, so it goes on at once", OWN_TEXT),
    ("quality-management", "R01, training gaps"): ("training gaps: each names the record it was found in", OWN_TEXT),
    ("people-culture", "R01, role card"): ("a role card: the capabilities and outcomes are the text", OWN_TEXT),
    ("people-culture", "R07, forms and policy text"): ("blank forms and policy text: nothing in them is derived from a record", OWN_TEXT),
    ("hardware-firmware", "R6, placing a halt or a hold"): ("placing a halt or a hold: the stop and the revocations are all it needs, so it goes on at once and never waits for a record", OWN_TEXT),
    ("product-management", "R2, requests and scores"): ("requests in the askers' words with their scores: the inputs are shown beside each score", OWN_TEXT),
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
    ("people-culture", "R10"): ("single points by role ID: each is shown with its record and date", OWN_TEXT),
    ("people-culture", "R11"): ("a yearly plan and totals: the totals are in the text", OWN_TEXT),
}
RECORDED = (("people-culture", "R01, capacity gap", "capacity-baseline"),
            ("people-culture", "R09", "policy"),
            ("quality-management", "R01, procedures", "revision"),
            ("quality-management", "R02", "revision"),
            ("quality-management", "R04", "revision"),
            ("quality-management", "R07", "revision"),
            ("quality-management", "R10", "revision"),
            ("finance", "R02, invoices", "billing-event"),
            ("finance", "R07, accounts pack", "recipient-list"),
            ("finance", "R10, outreach", "recipient-list"),
            ("finance", "R06, tax filings", "filing-calendar"),
            ("finance", "R11, go or no-go and application", "facility-terms"),
            ("finance", "R12, duties list", "filing-calendar"),
            ("finance", "R14, cap table comparison", "share-register"),
            ("customer-experience", "R11, terms and notices", "terms-register"),
            ("customer-experience", "R3", "device-state"),
            ("people-culture", "R03, evidence pack and recommendation", "plan"),
            ("product-management", "R3", "recipients"),
            ("product-management", "R4", "recipients"),
            ("product-management", "R6, slip notice", "recipients"),
            ("product-management", "R7", "recipients"),
            ("product-management", "R8", "recipients"),
            ("product-management", "R2, replies to askers", "recipients"),
            ("customer-experience", "R8, help article", "article-basis"),
            ("customer-experience", "R1, drafted reply", "article-basis"),
            ("customer-experience", "R1, drafted reply", "entitlement"),
            ("customer-experience", "R2", "device-state"),
            ("customer-experience", "R5, onboarding plan", "entitlement"),
            ("customer-experience", "R7", "terms-register"),
            ("customer-experience", "R7", "entitlement"),
            ("people-culture", "R07, handing over a request", "request-receipt"),
            ("people-culture", "R04", "role-record"),
            ("executive-management", "E06, evaluation", "criteria"),
            ("finance", "R06, payroll run", "payroll-input"),
            ("finance", "R08", "budget-baseline"),
            ("operations", "O02, supplier file", "vendor-record"),
            ("operations", "O03, purchase request", "vendor-record"),
            ("operations", "O04, work order", "spec-revision"),
            ("operations", "O14, pre-run evidence", "spec-revision"),
            ("project-management", "PM07, customer report", "contract-clauses"),
            ("quality-management", "R03", "supplier-approval"), ("operations", "O05, match to the order line", "po-revision"), ("operations", "O11, write-off", "custody"),
            ("operations", "O09, credit proposal", "custody"), ("quality-management", "R05, lifting a hold", "disposition-record"),
            ("hardware-firmware", "R2, recovery test", "file"), ("hardware-firmware", "R2, recovery test", "write-limits"), ("hardware-firmware", "R2, bench test", "recovery"),
            ("hardware-firmware", "R2, bench test", "file"), ("hardware-firmware", "R2, bench test", "write-limits"), ("hardware-firmware", "R3, approval before the write", "file"), ("hardware-firmware", "R3, approval before the write", "revision"),
            ("hardware-firmware", "R3, approval before the write", "recovery"), ("hardware-firmware", "R3, approval before the write", "bench"), ("hardware-firmware", "R3, approval before the write", "devices"), ("hardware-firmware", "R3", "bench-person"),
            ("hardware-firmware", "R3, approval before the write", "it-confirmation"), ("hardware-firmware", "R3, approval before the write", "write-limits"), ("hardware-firmware", "R4, batch approval", "devices"),
            ("hardware-firmware", "R4, batch approval", "read-back"), ("hardware-firmware", "R4, counts", "devices"), ("hardware-firmware", "R4, going wider", "clean-batch"), ("hardware-firmware", "R5", "customer-consent"),
            ("hardware-firmware", "R5", "own-unit"), ("hardware-firmware", "R5", "safety-check"), ("hardware-firmware", "R6, resuming a halted route", "devices"))


def split(key: str) -> tuple[str, str | None]:
    route, _, activity = key.partition(", ")
    return route, activity or None


class EveryRoute(unittest.TestCase):
    def test_every_source_an_act_relies_on_is_recorded_or_its_exception_holds_in_all_three_cases(self):
        used, unrecorded, own = set(), 0, set()
        for pair, cfg in sh.SOURCES.items():
            sheet = sh.raw_sheet(pair)
            for key, (draft, act) in cfg["literal"].items():
                route, activity = split(key)
                if not act:
                    continue
                for source in act:
                    where = (pair, key, source)
                    case = lambda *a, **k: sh.route_case(sheet, pair, route, "act", *a, activity=activity, **k)  # noqa: E731
                    current, replaced, missing = case(set(), set()), case({source}), case(set(), {source})
                    other = next((x for x in sorted({x for d, a in sh.sources_table(sheet).values() for x in (d or []) + (a or [])}) if x not in act), None)
                    if other:
                        self.assertEqual(case({other}), "go", where)  # a check is scoped to the act: another route's source does not stop it
                    self.assertEqual((current, replaced), ("go", "stop"), where)  # a current source goes ahead; a replaced one stops
                    if draft is not None and source in draft:
                        self.assertEqual(missing, "stop", where)  # the approval names no revision: the act stops
                        continue
                    # not recorded: the exception must be named, with why a replacement cannot change what was approved
                    self.assertEqual(missing, "go", where)
                    unrecorded += 1
                    if draft is None:
                        self.assertIn((pair, key), OWN_EVIDENCE, where)
                        own.add((pair, key))
                    else:
                        self.assertIn(source, ACT_ONLY, where)
                        used.add(source)
        self.assertEqual(own, set(OWN_EVIDENCE))
        self.assertEqual(sorted(set(ACT_ONLY) - used), [], "an allowed exception that no route uses any more")
        self.assertGreater(unrecorded, 100)
        for reason, why in [*ACT_ONLY.values(), *OWN_EVIDENCE.values()]:
            self.assertTrue(reason and why)
            self.assertNotIn("\n", reason + why)
        for pair, key, source in RECORDED:  # the frozen bases and approved audiences are in the draft, never an exception
            draft, act = sh.sources_table(sh.raw_sheet(pair))[key]
            self.assertTrue(draft is not None and source in draft and source in act, (pair, key, source))
            self.assertNotIn(source, ACT_ONLY if source not in ("recipients", "custody") else (), (pair, key, source))


# --- 5. the missing direction: what must be true or current at the moment of the act, from the playbook's own words, route by route ---
# (pair, route, source, file, the playbook's words). A source stands in the act column of the sheet. A source of None says the route has nothing to require beyond the controls
# (a stop, a revocation, a limit or an authority), and the words give the reason. Every route of every pair is here at least once.
P = "playbooks/"
REQUIRED = [
    ("product-management", "R1", None, "candidates/product-management/ROUTES.md", "Accepted** when the owner approves the page."),
    ("product-management", "R2, replies to askers", "recipients", "candidates/product-management/ROUTES.md", "every asker is told the outcome with the reason"),
    ("product-management", "R3", "permission", "candidates/product-management/ROUTES.md", "The relationship owner confirms permission, data use, retention and withdrawal."),
    ("product-management", "R3", "recipients", "candidates/product-management/ROUTES.md", "It sets who is asked, who is missing, the window"),
    ("product-management", "R4", "plan", "candidates/product-management/ROUTES.md", "Freeze the change, the comparison, who is included, the pass rule, the cap on time and money, the stop rule and the date, before anyone is exposed."),
    ("product-management", "R4", "reservation", "candidates/product-management/ROUTES.md", "the cap on time and money"),
    ("product-management", "R5", "hold", "candidates/product-management/ROUTES.md", "Quality and Operations name any hold or support limit."),
    ("product-management", "R6, slip notice", "recipients", "candidates/product-management/ROUTES.md", "A person tells GTM and CX the same day a date slips"),
    ("product-management", "R6, roadmap", "sources", "candidates/product-management/ROUTES.md", "the function supplying the people confirms capacity"),
    ("product-management", "R6, slip notice", "sources", "candidates/product-management/ROUTES.md", "the function supplying the people confirms capacity"),
    ("product-management", "R7", "plan", "candidates/product-management/ROUTES.md", "the one frozen at admission, with the frozen list of required rows"),
    ("product-management", "R7", "hold", "candidates/product-management/ROUTES.md", "Missing evidence is a hold, not a pass with a note."),
    ("product-management", "R8", "hold", "candidates/product-management/ROUTES.md", "Retirement closes only after verified withdrawal"),
    ("product-management", "R8", "recipients", "candidates/product-management/ROUTES.md", "CX and GTM the notice to users"),
    ("customer-experience", "R1, drafted reply", "entitlement", P + "customer-experience/ROUTES.md", "Authenticate contact and check relationship/entitlement through trusted source"),
    ("customer-experience", "R1, drafted reply", "contact-holds", P + "customer-experience/ROUTES.md", "recipient, purpose, content, suppression, accessibility, claim and frequency checks pass"),
    ("customer-experience", "R1, drafted reply", "article-basis", P + "customer-experience/ROUTES.md", "Use currently approved version-matched KB"),
    ("customer-experience", "R2", "device-state", P + "customer-experience/ROUTES.md", "Confirm product/version, legal entity, customer/site/device binding from inventory and current identity"),
    ("customer-experience", "R3", "lease", P + "customer-experience/ROUTES.md", "device-scoped lease and idempotency"),
    ("customer-experience", "R3", "device-state", P + "customer-experience/ROUTES.md", "Preflight: match current device/customer/tenant and target state"),
    ("customer-experience", "R4", "quality-hold", P + "customer-experience/ROUTES.md", "block affected replacement/return handoffs while the hold source is stale, conflicting or unavailable"),
    ("customer-experience", "R5, onboarding plan", "entitlement", P + "customer-experience/ROUTES.md", "GTM provides accepted scope, entitlement, promises, relationship owner, contacts/preferences"),
    ("customer-experience", "R5, onboarding plan", "contact-holds", P + "customer-experience/ROUTES.md", "deduplicated with shared contact policy"),
    ("customer-experience", "R5, health score", "contact-holds", P + "customer-experience/ROUTES.md", "deduplicated with shared contact policy"),
    ("customer-experience", "R6, recovery options", "contact-holds", P + "customer-experience/ROUTES.md", "conflicting discretionary chasing and marketing are held under XFI-06 while unresolved"),
    ("customer-experience", "R6, complaint timeline", "limits", P + "customer-experience/ROUTES.md", "check Finance/Ops/Legal and authority"),
    ("customer-experience", "R6, recovery options", "limits", P + "customer-experience/ROUTES.md", "check Finance/Ops/Legal and authority"),
    ("customer-experience", "R7", "reservation", P + "customer-experience/ROUTES.md", "Reserve aggregate worst-case exposure through Finance before binding promise"),
    ("customer-experience", "R7", "quality-hold", P + "customer-experience/ROUTES.md", "open authorisations and Quality holds"),
    ("customer-experience", "R7", "terms-register", P + "customer-experience/ROUTES.md", "Validate contract/policy version, transaction"),
    ("customer-experience", "R7", "entitlement", P + "customer-experience/ROUTES.md", "item/serial, jurisdiction, dates, eligibility, identity and requested remedy"),
    ("customer-experience", "R7", "case-state", P + "customer-experience/ROUTES.md", "Identify duplicate claims, fraud indicators without accusation, open authorisations"),
    ("customer-experience", "R8, help article", "article-basis", P + "customer-experience/FORMS/KNOWLEDGE_BASE_ARTICLE.md", "material change to a specification or contract affecting the article, mark it under review and block linked macros until re-tested"),
    ("customer-experience", "R9", "case-state", P + "customer-experience/ROUTES.md", "Check all obligations, incident restrictions, open action states, accepted dependencies and downstream evidence."),
    ("customer-experience", "R9", "contact-holds", P + "customer-experience/ROUTES.md", "Audit automatic closure rules and any closure-triggered surveys"),
    ("customer-experience", "R10", None, P + "customer-experience/ROUTES.md", "The release owner decides; Quality may stop."),
    ("customer-experience", "R11, terms and notices", "terms-register", P + "customer-experience/ROUTES.md", "Legal keeps the one register of customer terms, with versions and review dates."),
    ("executive-management", "E01", "authority", P + "executive-management/ROUTES.md", "Acceptance: owner-authenticated charter revision"),
    ("executive-management", "E02", "baseline", P + "executive-management/ROUTES.md", "Acceptance: authenticated owner decision, new baseline revision"),
    ("executive-management", "E03", "capacity", P + "executive-management/ROUTES.md", "Read the PM board and resource owners' confirmed capacity."),
    ("executive-management", "E03", "baseline", P + "executive-management/ROUTES.md", "against the last approved baseline"),
    ("executive-management", "E04", "reservation", P + "executive-management/ROUTES.md", "Acceptance: Finance reservation IDs and owner confirmations referenced, not copied."),
    ("executive-management", "E05", "attendees", "recipes/book-a-meeting/RECIPE.md", "They must be exactly the ones the person agreed."),
    ("executive-management", "E05", "calendar", "recipes/book-a-meeting/RECIPE.md", "Compare the time with the organiser's own calendar."),
    ("executive-management", "E06, role definition", "capability", P + "executive-management/ROUTES.md", "Assign only to a runtime whose verified capability fits."),
    ("executive-management", "E06, evaluation", "capability", P + "executive-management/ROUTES.md", "Assign only to a runtime whose verified capability fits."),
    ("executive-management", "E06, evaluation", "criteria", P + "executive-management/ROUTES.md", "improvement period with criteria frozen at its start"),
    ("executive-management", "E07, board and investor drafts", "recipients", P + "executive-management/ROUTES.md", "Acceptance: verified pack revision and authenticated recipient list."),
    ("executive-management", "E07, quarterly and monthly drafts", "recipients", P + "executive-management/ROUTES.md", "Acceptance: verified pack revision and authenticated recipient list."),
    ("executive-management", "E07, board and investor drafts", "clearances", P + "executive-management/ROUTES.md", "External distribution needs owner sign-off and Legal where required."),
    ("executive-management", "E08", "authority", P + "executive-management/ROUTES.md", "The owner may accept business risk within appetite, with scope, expiry and review date."),
    ("executive-management", "E09", "authority", P + "executive-management/ROUTES.md", "the deputy acts within written scope and expiry"),
    ("executive-management", "E10", None, P + "executive-management/ROUTES.md", "Propose the smallest fix (RSP)"),
    ("executive-management", "E11, claim check", "clearances", P + "executive-management/ROUTES.md", "No public claim without dated evidence and approval from the evidence owner, GTM and Legal."),
    ("finance", "R01", "ledger-period", P + "finance/ROUTES.md", "No posting to closed period"),
    ("finance", "R01", "approval-record", P + "finance/ROUTES.md", "novel/material, related-party and manual journals need exact approval"),
    ("finance", "R02, invoices", "billing-event", P + "finance/ROUTES.md", "Trigger only the verified contract-specific billing event"),
    ("finance", "R02, reminders", "contact-policy", P + "finance/ROUTES.md", "check relationship owner and current CX complaint, lawful purpose/suppression and cadence before any reminder"),
    ("finance", "R03", "reservation", P + "finance/ROUTES.md", "If no approved reservation, report unrecorded obligation and escalate"),
    ("finance", "R04", "payee-details", P + "finance/ROUTES.md", "independent verification of beneficiary changes"),
    ("finance", "R04", "reservation", P + "finance/ROUTES.md", "existing liabilities/reservation, no duplicates, approval, balances and current policy"),
    ("finance", "R05", "balance", P + "finance/ROUTES.md", "Match cleared bank/provider balances to ledger by account/currency"),
    ("finance", "R06, payroll run", "payroll-input", P + "finance/ROUTES.md", "People owns authorised employee changes and payroll inputs"),
    ("finance", "R06, tax filings", "filing-calendar", P + "finance/ROUTES.md", "maintain jurisdiction/entity calendar with verified sources, due dates, backups and dependencies"),
    ("finance", "R06, payroll run", "payee-details", P + "finance/ROUTES.md", "flag new bank accounts, ghosts and anomalies"),
    ("finance", "R07, accounts pack", "ledger-period", P + "finance/ROUTES.md", "Freeze cutoff and version"),
    ("finance", "R07, reconciliations and variances", "ledger-period", P + "finance/ROUTES.md", "Freeze cutoff and version"),
    ("finance", "R07, accounts pack", "recipient-list", P + "finance/ROUTES.md", "Version, restrict and verify audience"),
    ("finance", "R08", "budget-baseline", P + "finance/ROUTES.md", "Report cumulative planned and actual cost against the last approved budget baseline"),
    ("finance", "R08", "reservation", P + "finance/ROUTES.md", "Reserve before commitment via shared protocol"),
    ("finance", "R09", None, P + "finance/ROUTES.md", "no independent price, employment, investment or supplier cancellation decision"),
    ("finance", "R10, outreach", "contact-policy", P + "finance/ROUTES.md", "under lawful contact policy, permission and suppression"),
    ("finance", "R10, outreach", "recipient-list", P + "finance/ROUTES.md", "external send only under eligible verified route/authority"),
    ("finance", "R10, outreach", "send-queue", P + "finance/ROUTES.md", "The authorised queue owner first confirms the hold or cancellation of each queued item"),
    ("finance", "R11, go or no-go and application", "facility-terms", P + "finance/ROUTES.md", "Track lender/grant eligibility, covenants, security, conditions precedent"),
    ("finance", "R11, claim", "claim-record", P + "finance/ROUTES.md", "Grant claims tie to eligible evidence and avoid double funding."),
    ("finance", "R12, duties list", "filing-calendar", P + "finance/ROUTES.md", "a local adviser confirms every duty in writing before it goes on the calendar"),
    ("finance", "R13", "mandate", P + "finance/ROUTES.md", "The owner decides every limit"),
    ("finance", "R14, cap table comparison", "share-register", P + "finance/ROUTES.md", "Acceptance: register, certificates, filings, option records and cap table agree"),
    ("it-cybersecurity", "IT01", None, P + "it-cybersecurity/ROUTES.md", "I0 to I1; read scopes only."),
    ("it-cybersecurity", "IT02", "people-event", P + "it-cybersecurity/ROUTES.md", "Trigger: authenticated People event (joiner, mover, leaver) or access request."),
    ("it-cybersecurity", "IT02", "approval-state", P + "it-cybersecurity/ROUTES.md", "the requester's manager or record owner approves business need"),
    ("it-cybersecurity", "IT03", "issuance-policy", P + "it-cybersecurity/ROUTES.md", "the credential owner approves against issuance policy"),
    ("it-cybersecurity", "IT03", "isolation-tests", P + "it-cybersecurity/ROUTES.md", "Before first use run the ten credential isolation tests, CI-01 to CI-10, in the actual execution context"),
    ("it-cybersecurity", "IT04", None, P + "it-cybersecurity/ROUTES.md", "Signing and root keys stay with the credential owner or an isolated issuer."),
    ("it-cybersecurity", "IT05", "test-scope", P + "it-cybersecurity/ROUTES.md", "Authorised testing only, under an exact scope (targets, window, techniques, stop contact, data handling)"),
    ("it-cybersecurity", "IT05", "protection-state", P + "it-cybersecurity/ROUTES.md", "missing protection blocks any route that cites it as a boundary"),
    ("it-cybersecurity", "IT06", None, P + "it-cybersecurity/ROUTES.md", "Provider failover only between approved providers whose terms, data policy and capability were checked"),
    ("it-cybersecurity", "IT12", None, P + "it-cybersecurity/ROUTES.md", "any resulting change, test or spend follows its own route."),
    ("operations", "O12", None, P + "operations/ROUTES.md", "agents never rate risk, clear a person or decide that an incident is not reportable."),
    ("customer-experience", "R1, triage and facts", None, P + "customer-experience/ROUTES.md", "Categorise priority and affected scope, assign case owner and next update."),
    ("customer-experience", "R11, damage claim record", None, P + "customer-experience/ROUTES.md", "Property damage claims: safety first, facts without opinion on fault, same-day notice to Legal, the insurance owner and Quality."),
    ("customer-experience", "R8, themes and defects", None, P + "customer-experience/ROUTES.md", "Analyse privacy-minimised case clusters, denominators, severity, version, false positives and reproducibility."),
    ("executive-management", "E11, review", "sources", P + "executive-management/ROUTES.md", "Numbers show period, source, method and limits; unknown stays unknown."),
    ("finance", "R02, customer checks", "mandate", P + "finance/ROUTES.md", "Before terms or a limit, check the customer against official sources in proportion to the exposure, and record who decided."),
    ("finance", "R10, research and pipeline", "mandate", P + "finance/ROUTES.md", "Keep BAU capacity ring-fenced."),
    ("finance", "R12, views and matching", "mandate", P + "finance/ROUTES.md", "no cross-entity permission inheritance"),
    ("finance", "R14, event checklist", "mandate", P + "finance/ROUTES.md", "Confirm authority and take qualified tax advice before anything moves"),
    ("it-cybersecurity", "IT11, guides and awareness", "legal-review", P + "it-cybersecurity/ROUTES.md", "Legal checks data protection content"),
    ("operations", "O02, comparison", None, P + "operations/ROUTES.md", "Compare landed cost, quality, resilience and lead-time ranges"),
    ("operations", "O13, office routine", None, P + "operations/ROUTES.md", "run supplies, cleaning, closing check, calls, files and paper from one routine."),
    ("people-culture", "R01, role card", None, P + "people-culture/ROUTES.md", "Prepare role requirements as observable capabilities and outcomes, decision rights, interfaces"),
    ("people-culture", "R07, forms and policy text", None, P + "people-culture/ROUTES.md", "Never mix case data into general records, memory or analytics."),
    ("product-management", "R2, requests and scores", None, "candidates/product-management/ROUTES.md", "Accepted** when a reader can recalculate each score and trace each request to its asker."),
    ("project-management", "PM07, views, measures and contacts", "sources", P + "project-management/ROUTES.md", "views tested before sharing"),
    ("operations", "O05, receipt record", "hold", P + "operations/ROUTES.md", "initial pending/hold if Quality acceptance required, no ATP before eligibility"),
    ("operations", "O05, match to the order line", "po-revision", P + "operations/ROUTES.md", "Match receipt to PO line/version"),
    ("operations", "O09, credit proposal", "custody", P + "operations/ROUTES.md", "no assumed credit for return in transit"),
    ("operations", "O11, cost review", None, P + "operations/ROUTES.md", "Model trade-offs and downside; no automatic contract renewal or disposal."),
    ("operations", "O11, write-off", "custody", P + "operations/ROUTES.md", "custody/disposition evidence required"),
    ("quality-management", "R05, placing a hold", None, P + "quality-management/ROUTES.md", "create or request hold without waiting for review"),
    ("quality-management", "R05, problem record and scope", "containment", P + "quality-management/ROUTES.md", "Quality confirms actual digital and physical containment receipts"),
    ("quality-management", "R05, lifting a hold", "hold", P + "quality-management/ROUTES.md", "Gates recheck the current hold at that boundary, not only at preflight"),
    ("quality-management", "R05, lifting a hold", "disposition-record", P + "quality-management/ROUTES.md", "Before lift require independently verified disposition completion"),
    ("it-cybersecurity", "IT07", "break-glass-state", P + "it-cybersecurity/ROUTES.md", "must not remove the last break-glass path"),
    ("it-cybersecurity", "IT07", "reporting-decision", P + "it-cybersecurity/ROUTES.md", "Legal decides reporting and d"),
    ("it-cybersecurity", "IT08", "lease-state", P + "it-cybersecurity/ROUTES.md", "apply current revocations, policy epoch and leases before anything resumes"),
    ("it-cybersecurity", "IT09", "legal-review", P + "it-cybersecurity/ROUTES.md", "Legal reviews terms; Finance reserves spend; the security owner approves providers for sensitive data."),
    ("it-cybersecurity", "IT09", "approval-state", P + "it-cybersecurity/ROUTES.md", "the security owner approves providers for sensitive data"),
    ("it-cybersecurity", "IT10, retention gaps", "identity-state", P + "it-cybersecurity/ROUTES.md", "Knowledge search must enforce the source system's access rights at query time"),
    ("it-cybersecurity", "IT10, access gaps", "identity-state", P + "it-cybersecurity/ROUTES.md", "Knowledge search must enforce the source system's access rights at query time"),
    ("it-cybersecurity", "IT10, retention gaps", "legal-hold", P + "it-cybersecurity/ROUTES.md", "Retention and deletion follow the schedule, with legal holds from Legal"),
    ("it-cybersecurity", "IT11, request triage", "identity-state", P + "it-cybersecurity/ROUTES.md", "Verify the requester through the identity provider before anything touching access"),
    ("it-cybersecurity", "IT11, remote help", "identity-state", P + "it-cybersecurity/ROUTES.md", "Verify the requester through the identity provider before anything touching access"),
    ("it-cybersecurity", "IT11, remote help", "consent", P + "it-cybersecurity/ROUTES.md", "Remote help needs the user's consent in each session."),
    ("legal-compliance", "L01", "approved-version", P + "legal-compliance/ROUTES.md", "compare counterparty drafts clause by clause against the approved positions record"),
    ("legal-compliance", "L02", "finance-reservation", P + "legal-compliance/ROUTES.md", "Check Finance has reserved the exposure where the contract commits spend (XFI-01)"),
    ("legal-compliance", "L02", "signatory-authority", P + "legal-compliance/ROUTES.md", "the signatory is authorised for the entity, document class and value"),
    ("legal-compliance", "L03", "confirmed-date", P + "legal-compliance/ROUTES.md", "computed response deadlines are confirmed by the qualified owner"),
    ("legal-compliance", "L04", "terms-check", P + "legal-compliance/ROUTES.md", "Retrieve current terms, acceptable use and data terms; record version, retrieval date and the intended use."),
    ("legal-compliance", "L05", "publication-gate", P + "legal-compliance/ROUTES.md", "ownership review complete, licence decision recorded, notices present, secrets and personal data scan clean, maintainer approval"),
    ("legal-compliance", "L06", "confirmed-date", P + "legal-compliance/ROUTES.md", "Filing calendar per entity and jurisdiction, verified by the qualified owner"),
    ("legal-compliance", "L07", "confirmed-date", P + "legal-compliance/ROUTES.md", "the qualified owner confirms applicability and effective date"),
    ("legal-compliance", "L08", "hold-status", P + "legal-compliance/ROUTES.md", "Retention and deletion follow the schedule; legal holds win."),
    ("legal-compliance", "L09, notification reply", "reporting-decision", P + "legal-compliance/ROUTES.md", "Legal and the security owner decide reporting and disclosure"),
    ("legal-compliance", "L09, notification reply", "confirmed-date", P + "legal-compliance/ROUTES.md", "its deadline from the moment of awareness as the qualified owner determines it"),
    ("legal-compliance", "L09, log and deadline", "confirmed-date", P + "legal-compliance/ROUTES.md", "its deadline from the moment of awareness as the qualified owner determines it"),
    ("legal-compliance", "L10", "hold-status", P + "legal-compliance/ROUTES.md", "apply a legal hold on request of the qualified owner across affected systems and confirm with owners"),
    ("legal-compliance", "L10", "conflicts-check", P + "legal-compliance/ROUTES.md", "Run a conflicts check before instructing counsel"),
    ("legal-compliance", "L11", None, P + "legal-compliance/ROUTES.md", "Legal never decides the employment outcome."),
    ("legal-compliance", "L12", "access-grant", P + "legal-compliance/ROUTES.md", "Data room access is named, scoped and expiring with Finance and IT"),
    ("operations", "O01", "authority", P + "operations/ROUTES.md", "Calculate safety stock/reorder by policy, not arbitrary service targets."),
    ("operations", "O02, supplier file", "vendor-record", P + "operations/ROUTES.md", "Approved vendor + revision/scope in authoritative vendor master"),
    ("operations", "O03, purchase request", "vendor-record", P + "operations/ROUTES.md", "Approved need, vendor/catalogue/terms, quotation"),
    ("operations", "O03, purchase request", "reservation", P + "operations/ROUTES.md", "Finance reservation incl. taxes, FX, freight, duties, fees, recurring/minimum order liabilities"),
    ("operations", "O03, amend and cancel", "reservation", P + "operations/ROUTES.md", "Finance reservation incl. taxes, FX, freight, duties, fees, recurring/minimum order liabilities"),
    ("operations", "O03, purchase request", "limits", P + "operations/ROUTES.md", "Missing cap/terms or unknown outcome blocks repeat."),
    ("operations", "O03, amend and cancel", "limits", P + "operations/ROUTES.md", "Missing cap/terms or unknown outcome blocks repeat."),
    ("operations", "O04, work order", "spec-revision", P + "operations/ROUTES.md", "Approved BOM/spec/revision, routings, available parts, qualified resources"),
    ("operations", "O04, work order", "hold", P + "operations/ROUTES.md", "no substitute, rework or process change without approved engineering/Quality decision"),
    ("operations", "O04, capacity request", "hold", P + "operations/ROUTES.md", "no substitute, rework or process change without approved engineering/Quality decision"),
    ("operations", "O06", "reservation", P + "operations/ROUTES.md", "Current reservation ID or explicit no availability"),
    ("operations", "O06", "custody", P + "operations/ROUTES.md", "Transfers require destination receipt, unknown custody blocks."),
    ("operations", "O07", "customs-clearance", P + "operations/ROUTES.md", "Missing customs data blocks international shipment."),
    ("operations", "O07", "hold", P + "operations/ROUTES.md", "recheck hold at actual dispatch/handoff"),
    ("operations", "O08", "site-conditions", P + "operations/ROUTES.md", "Preflight before work and changed site conditions."),
    ("operations", "O09, return record", "custody", P + "operations/ROUTES.md", "existing replacement/return IDs, custody and condition"),
    ("operations", "O09, replacement request", "reservation", P + "operations/ROUTES.md", "reserve only eligible replacement"),
    ("operations", "O09, return record", "hold", P + "operations/ROUTES.md", "Returned goods isolated until Quality disposition"),
    ("operations", "O09, replacement request", "hold", P + "operations/ROUTES.md", "Returned goods isolated until Quality disposition"),
    ("operations", "O10, containment", "hold", P + "operations/ROUTES.md", "use Quality's current hold revision/epoch"),
    ("operations", "O10, continuity actions", "hold", P + "operations/ROUTES.md", "use Quality's current hold revision/epoch"),
    ("operations", "O10, containment", "custody", P + "operations/ROUTES.md", "Transferred or unknown-custody units are recorded not confirmed contained"),
    ("operations", "O13, equipment", "equipment-checks", P + "operations/ROUTES.md", "An item overdue for a required safety or calibration check is out of use and out of the plan"),
    ("operations", "O14, pre-run evidence", "spec-revision", P + "operations/ROUTES.md", "Unknown revision, tooling ownership or substances evidence blocks the run."),
    ("operations", "O14, pre-run evidence", "hold", P + "operations/ROUTES.md", "Pre-run checks all passed by their owners"),
    ("operations", "O14, manufacturer file", "hold", P + "operations/ROUTES.md", "Pre-run checks all passed by their owners"),
    ("people-culture", "R01, capacity gap", "capacity-baseline", P + "people-culture/ROUTES.md", "against the last approved capacity baseline (XFI-04)"),
    ("people-culture", "R01, capacity gap", "decision-record", P + "people-culture/ROUTES.md", "Executive approves headcount and new accountable roles."),
    ("people-culture", "R02", "finance-exposure", P + "people-culture/ROUTES.md", "Offers and pay are human decisions with Finance exposure check."),
    ("people-culture", "R02", "jurisdiction", P + "people-culture/ROUTES.md", "check with adviser for jurisdiction"),
    ("people-culture", "R03, evidence pack and recommendation", "plan", P + "people-culture/ROUTES.md", "Before the period starts, freeze an evaluation plan"),
    ("people-culture", "R03, evidence pack and recommendation", "decision-record", P + "people-culture/ROUTES.md", "the role owner decides. Never automatic."),
    ("people-culture", "R03, evaluation plan", "leases", P + "people-culture/ROUTES.md", "revoke identities and leases via IT"),
    ("people-culture", "R03, evidence pack and recommendation", "leases", P + "people-culture/ROUTES.md", "revoke identities and leases via IT"),
    ("people-culture", "R04", "access-readback", P + "people-culture/ROUTES.md", "Read back access state from IT; an open grant after the deadline is an incident."),
    ("people-culture", "R04", "payroll-cutoff", P + "people-culture/ROUTES.md", "final payroll input to Finance"),
    ("people-culture", "R04", "role-record", P + "people-culture/ROUTES.md", "IT access request for exactly the approved role"),
    ("people-culture", "R05", "reservation", P + "people-culture/ROUTES.md", "no spend commitment without reservation"),
    ("people-culture", "R06", None, P + "people-culture/ROUTES.md", "Agents never rate, rank or score a person"),
    ("people-culture", "R07, handing over a request", "request-receipt", P + "people-culture/ROUTES.md", "Log it the same day, name a human owner, and ask Legal for the deadline and exemptions"),
    ("people-culture", "R08", "decision-record", P + "people-culture/ROUTES.md", "Any pay, bonus or benefit change needs a recorded human decision within an approved budget."),
    ("people-culture", "R08", "payroll-cutoff", P + "people-culture/ROUTES.md", "Missed cut-off goes to the urgent path."),
    ("people-culture", "R09", "policy", P + "people-culture/ROUTES.md", "publish only the approved version with effective date and supersession"),
    ("people-culture", "R09", "adviser-review", P + "people-culture/ROUTES.md", "adviser reviews legal content"),
    ("people-culture", "R10", "decision-record", P + "people-culture/ROUTES.md", "Emergency cover is a human decision recorded with expiry."),
    ("people-culture", "R11", "consent", P + "people-culture/ROUTES.md", "staff stories need written consent"),
    ("people-culture", "R11", "reservation", P + "people-culture/ROUTES.md", "inside a reserved budget"),
    ("project-management", "PM01", "sources", P + "project-management/ROUTES.md", "link goal, outcome, business case/options"),
    ("project-management", "PM02", None, P + "project-management/ROUTES.md", "Owner marks each do, later, merge or drop"),
    ("project-management", "PM03", "reservations", P + "project-management/ROUTES.md", "Confirm ID/expiry and prerequisites before ready"),
    ("project-management", "PM04", None, P + "project-management/ROUTES.md", "no unapproved external reminder"),
    ("project-management", "PM05", "baseline", P + "project-management/ROUTES.md", "invalidate stale approvals, recheck capacity"),
    ("project-management", "PM06", "hold", P + "project-management/ROUTES.md", "hold blocks acceptance"),
    ("project-management", "PM06", "sources", P + "project-management/ROUTES.md", "Exact artifact/revision and evidence against original agreed criteria"),
    ("project-management", "PM07, customer report", "recipients", P + "project-management/ROUTES.md", "relationship owner approves report and recipients (XFI-06)"),
    ("project-management", "PM07, customer report", "contract-clauses", P + "project-management/ROUTES.md", "Legal confirms clauses"),
    ("project-management", "PM07, readiness", "site-readiness", P + "project-management/ROUTES.md", "Gates met before people travel"),
    ("project-management", "PM08", "baseline", P + "project-management/ROUTES.md", "against the last approved baseline (XFI-04)"),
    ("project-management", "PM09", "hold", P + "project-management/ROUTES.md", "Sponsor accepts closure, cannot waive protected gates"),
    ("project-management", "PM09", "reservations", P + "project-management/ROUTES.md", "reconciled release of unused capacity"),
    ("project-management", "PM10", "hold", P + "project-management/ROUTES.md", "stale, conflicting or missing hold source blocks affected nodes"),
    ("quality-management", "R01, procedures", "revision", P + "quality-management/ROUTES.md", "verify revision in use before work"),
    ("quality-management", "R01, training gaps", "competence", P + "quality-management/ROUTES.md", "Process owner verifies actual competency"),
    ("quality-management", "R02", "revision", P + "quality-management/ROUTES.md", "Freeze exact revisions"),
    ("quality-management", "R03", "supplier-approval", P + "quality-management/ROUTES.md", "Quality defines evidence/acceptance and approved supplier quality scope"),
    ("quality-management", "R03", "hold", P + "quality-management/ROUTES.md", "hold affected receipt and investigate"),
    ("quality-management", "R04", "revision", P + "quality-management/ROUTES.md", "Confirm current revision, scope, acceptance plan, identity, valid method, equipment calibration at time of measurement"),
    ("quality-management", "R04", "competence", P + "quality-management/ROUTES.md", "measurement uncertainty where relevant, competence, environmental conditions"),
    ("quality-management", "R06", "action-acceptance", P + "quality-management/ROUTES.md", "Independent Quality verifies implementation"),
    ("quality-management", "R06", "recurrence", P + "quality-management/ROUTES.md", "define effectiveness cohort, time window, denominator, leading indicators and recurrence test before closure"),
    ("quality-management", "R07", "legal-determination", P + "quality-management/ROUTES.md", "qualified Legal/regulatory owner to determine actual jurisdictions, deadlines and reporting/recall obligations"),
    ("quality-management", "R07", "notice-authority", P + "quality-management/ROUTES.md", "Use approved emergency plan with backups"),
    ("quality-management", "R08, equipment", "calibration", P + "quality-management/ROUTES.md", "check at measurement and release"),
    ("quality-management", "R08, affected results", "calibration", P + "quality-management/ROUTES.md", "check at measurement and release"),
    ("quality-management", "R08, affected results", "containment", P + "quality-management/ROUTES.md", "Trace from inputs/supplier lots through transformations"),
    ("quality-management", "R09", "auditor-independence", P + "quality-management/ROUTES.md", "Approve audit scope, criteria, auditor independence and competence"),
    ("quality-management", "R09", "action-acceptance", P + "quality-management/ROUTES.md", "An action moves to another function only when that function accepts it."),
    ("quality-management", "R10", "compliance-confirmation", P + "quality-management/ROUTES.md", "confirmed in writing by a qualified person"),
    ("quality-management", "R10", "revision", P + "quality-management/ROUTES.md", "Any change to design, component, supplier, factory, label, brand or market gets a change check before release."),
    ("hardware-firmware", 'R1', 'revision', 'candidates/hardware-firmware/ROUTES.md', 'Stops** if the revision is Unknown or the certificate question is unanswered.'),
    ("hardware-firmware", 'R1', 'hold', 'candidates/hardware-firmware/ROUTES.md', 'it goes to Quality and to the qualified person for the certificate question (rule 18) before R3'),
    ("hardware-firmware", 'R1', 'file', 'candidates/hardware-firmware/ROUTES.md', 'The Lead records its SHA-256 digest, the file it replaces and the devices.'),
    ("hardware-firmware", 'R2, simulation and test plan', None, 'candidates/hardware-firmware/ROUTES.md', 'In SHADOW only read: simulate, fill the approvals and run the model.'),
    ("hardware-firmware", 'R2, recovery test', 'file', 'candidates/hardware-firmware/ROUTES.md', 'A record for another file or revision does not count, and the file is never its own way back.'),
    ("hardware-firmware", 'R2, recovery test', 'revision', 'candidates/hardware-firmware/ROUTES.md', 'Stops** on a missing reading or a stale revision.'),
    ("hardware-firmware", 'R2, recovery test', 'devices', 'candidates/hardware-firmware/ROUTES.md', 'one spare board the business can afford to lose, the known-good file, a named bench person and no device in the field'),
    ("hardware-firmware", 'R2, recovery test', 'bench-person', 'candidates/hardware-firmware/ROUTES.md', 'a named bench person and no device in the field'),
    ("hardware-firmware", 'R2, recovery test', 'hold', 'candidates/hardware-firmware/ROUTES.md', 'Where mains voltage, a battery, heat, movement or radio is involved, a risk assessment and a tested stop that works without the agent come first.'),
    ("hardware-firmware", 'R2, recovery test', 'write-limits', 'candidates/hardware-firmware/CORE_RULES.md', 'the limits for supply voltage, temperature and the largest gap between readings written down'),
    ("hardware-firmware", 'R2, bench test', 'recovery', 'candidates/hardware-firmware/ROUTES.md', 'Then, with that PASS, the bench test of the new file.'),
    ("hardware-firmware", 'R2, bench test', 'file', 'candidates/hardware-firmware/ROUTES.md', 'records PASS, FAIL or NOT CHECKED for this exact digest and revision, with date, time and tester.'),
    ("hardware-firmware", 'R2, bench test', 'revision', 'candidates/hardware-firmware/ROUTES.md', 'Stops** on a missing reading or a stale revision.'),
    ("hardware-firmware", 'R2, bench test', 'devices', 'candidates/hardware-firmware/ROUTES.md', 'on the same kind of spare board'),
    ("hardware-firmware", 'R2, bench test', 'bench-person', 'candidates/hardware-firmware/ROUTES.md', 'a named bench person and no device in the field'),
    ("hardware-firmware", 'R2, bench test', 'hold', 'candidates/hardware-firmware/ROUTES.md', 'Where mains voltage, a battery, heat, movement or radio is involved, a risk assessment and a tested stop that works without the agent come first.'),
    ("hardware-firmware", 'R2, bench test', 'write-limits', 'candidates/hardware-firmware/CORE_RULES.md', 'the limits for supply voltage, temperature and the largest gap between readings written down'),
    ("hardware-firmware", 'R3, approval before the write', 'recovery', 'candidates/hardware-firmware/ROUTES.md', "R2 is accepted with the verifier's PASS, and the owner has named the decider, the verifier and the bench person, none of them the author."),
    ("hardware-firmware", 'R3, approval before the write', 'bench', 'candidates/hardware-firmware/CORE_RULES.md', "and after it the verifier's passing bench record for exactly this file and hardware revision, each with its date, time and tester"),
    ("hardware-firmware", 'R3, approval before the write', 'file', 'candidates/hardware-firmware/ROUTES.md', 'Just before acting the agent checks the form again against the file in hand, the device read, the time and the readings'),
    ("hardware-firmware", 'R3, approval before the write', 'revision', 'candidates/hardware-firmware/CORE_RULES.md', "the verifier's passing bench record for exactly this file and hardware revision"),
    ("hardware-firmware", 'R3, approval before the write', 'devices', 'candidates/hardware-firmware/ROUTES.md', 'the device read, the time and the readings'),
    ("hardware-firmware", 'R3, approval before the write', 'write-limits', 'candidates/hardware-firmware/CORE_RULES.md', 'the limits for supply voltage, temperature and the largest gap between readings written down'),
    ("hardware-firmware", 'R3, approval before the write', 'write-limits', 'candidates/hardware-firmware/CORE_RULES.md', 'and one time window'),
    ("hardware-firmware", 'R3, approval before the write', 'write-limits', 'candidates/hardware-firmware/ROUTES.md', 'Any reading outside the limits, a missing one, a different file, device or revision, or a halt stops the write.'),
    ("hardware-firmware", 'R3, approval before the write', 'stop', 'candidates/hardware-firmware/ROUTES.md', 'or a halt stops the write'),
    ("hardware-firmware", 'R3, approval before the write', 'bench-person', 'candidates/hardware-firmware/ROUTES.md', 'The bench person named on the form is at the bench.'),
    ("hardware-firmware", 'R3, approval before the write', 'it-confirmation', 'candidates/hardware-firmware/ROUTES.md', "and for a device in the field, the business's own included, IT's confirmation of the digest"),
    ("hardware-firmware", 'R3, approval before the write', 'hold', 'candidates/hardware-firmware/FORMS/FLASH_APPROVAL.md', 'Quality hold and certificate question'),
    ("hardware-firmware", 'R4, batch approval', 'devices', 'candidates/hardware-firmware/ROUTES.md', 'The batch has its own approval, naming each device, with the first unit already confirmed.'),
    ("hardware-firmware", 'R4, batch approval', 'read-back', 'candidates/hardware-firmware/ROUTES.md', 'A device is written only when the one before it is confirmed.'),
    ("hardware-firmware", 'R4, batch approval', 'bench-person', 'candidates/hardware-firmware/ROUTES.md', 'The named bench person is present at every unit'),
    ("hardware-firmware", 'R4, batch approval', 'it-confirmation', 'candidates/hardware-firmware/ROUTES.md', 'IT confirms for each device in the field'),
    ("hardware-firmware", 'R4, batch approval', 'write-limits', 'candidates/hardware-firmware/CORE_RULES.md', 'one time window'),
    ("hardware-firmware", 'R4, batch approval', 'hold', 'candidates/hardware-firmware/FORMS/FLASH_APPROVAL.md', 'Quality hold and certificate question'),
    ("hardware-firmware", 'R4, counts', 'devices', 'candidates/hardware-firmware/ROUTES.md', 'count from the devices, not the logs: written, read back clean, failed and silent.'),
    ("hardware-firmware", 'R4, counts', 'outcomes', 'candidates/hardware-firmware/ROUTES.md', 'A silent device is not a success, and a failed one is stranded until recovered (R6).'),
    ("hardware-firmware", 'R4, going wider', 'devices', 'candidates/hardware-firmware/ROUTES.md', 'every device of the batch came back clean'),
    ("hardware-firmware", 'R4, going wider', 'clean-batch', 'candidates/hardware-firmware/ROUTES.md', 'Only when the first unit and every device of the batch came back clean'),
    ("hardware-firmware", 'R2, recovery test result', 'readings', 'candidates/hardware-firmware/ROUTES.md', 'the test shows that the known-good file brings it back and it starts and works'),
    ("hardware-firmware", 'R2, recovery test result', 'file', 'candidates/hardware-firmware/ROUTES.md', 'The verifier records PASS, FAIL or NOT CHECKED with the digest, the revision, the date and time and who tested.'),
    ("hardware-firmware", 'R2, bench test result', 'readings', 'candidates/hardware-firmware/ROUTES.md', 'The verifier repeats the digest, reads the raw readings and records PASS, FAIL or NOT CHECKED for this exact digest and revision'),
    ("hardware-firmware", 'R2, bench test result', 'recovery', 'candidates/hardware-firmware/ROUTES.md', 'Then, with that PASS, the bench test of the new file.'),
    ("hardware-firmware", 'R3, result after the write', 'readings', 'candidates/hardware-firmware/ROUTES.md', 'The agent writes once and the readings are watched: one before, one inside, one after, and no gap over the form\'s limit.'),
    ("hardware-firmware", 'R3, result after the write', 'devices', 'candidates/hardware-firmware/ROUTES.md', 'The device is read back and the digest compared. The verifier records the result.'),
    ("hardware-firmware", 'R3, result after the write', 'file', 'candidates/hardware-firmware/ROUTES.md', 'The device is read back and the digest compared.'),
    ("hardware-firmware", 'R3, result after the write', 'revision', 'candidates/hardware-firmware/ROUTES.md', 'a different file, device or revision'),
    ("hardware-firmware", 'R3, result after the write', 'write-limits', 'candidates/hardware-firmware/ROUTES.md', 'Any reading outside the limits, a missing one'),
    ("hardware-firmware", 'R3, result after the write', 'stop', 'candidates/hardware-firmware/ROUTES.md', 'or a halt stops the write'),
    ("hardware-firmware", 'R5', 'customer-consent', 'candidates/hardware-firmware/ROUTES.md', 'The relationship owner records that the customer consented to this change on this device, and how they can refuse.'),
    ("hardware-firmware", 'R5', 'customer-consent', 'candidates/hardware-firmware/ROUTES.md', 'Stops** if any is missing or the customer withdraws.'),
    ("hardware-firmware", 'R5', 'safety-check', 'candidates/hardware-firmware/ROUTES.md', 'The qualified person checks how and where the device is used.'),
    ("hardware-firmware", 'R5', 'bench-person', 'candidates/hardware-firmware/ROUTES.md', 'A person must be present with the device, and if nobody can be, nothing is written.'),
    ("hardware-firmware", 'R5', 'it-confirmation', 'candidates/hardware-firmware/ROUTES.md', 'IT confirms the digest, as for every device in the field.'),
    ("hardware-firmware", 'R5', 'own-unit', 'candidates/hardware-firmware/ROUTES.md', 'An own unit of the same revision has been updated and read back'),
    ("hardware-firmware", 'R5', 'recovery', 'candidates/hardware-firmware/ROUTES.md', "the way back works without the customer's help"),
    ("hardware-firmware", 'R6, review and counts', None, 'candidates/hardware-firmware/ROUTES.md', 'Accepted** when each stranded device has an owner and a date, and the cause is recorded or marked Unknown.'),
    ("hardware-firmware", 'R6, placing a halt or a hold', None, 'candidates/hardware-firmware/CORE_RULES.md', 'stops the affected work at once, with power removed by the person at the bench'),
    ("hardware-firmware", 'R6, resuming a halted route', 'stop', 'candidates/hardware-firmware/ROUTES.md', 'the owner decides to resume a halted route'),
    ("hardware-firmware", 'R6, resuming a halted route', 'devices', 'candidates/hardware-firmware/ROUTES.md', 'A stranded device is never dropped from the count.'),
    ("hardware-firmware", 'R6, resuming a halted route', 'revision', 'candidates/hardware-firmware/ROUTES.md', 'Quality gets the affected revision'),
    ("hardware-firmware", 'R6, resuming a halted route', 'hold', 'candidates/hardware-firmware/CONTROL_AND_INTERFACES.md', 'a halt or hold from Quality, Legal or IT stands until its owner lifts it'),
]
CONTROLS = {"stop", "revocations", "policy-epoch", "limits", "stop-and-revocation", "leases", "authority", "mandate", "identity-state", "reservation", "hold"}
# Business systems whose part is checked by a person because the reviewer sees only an extract (departments/README.md, "Reading what a route relies on"): the sheet lists such a
# source for the draft and for the act, on every route that lists the system, though no playbook quote names it.
PERSON_CHECK = {"crm", "alerts", "board", "cases"}


def flat(path: str) -> str:
    return " ".join((ROOT / path).read_text(encoding="utf-8").split())


class MissingDirection(unittest.TestCase):
    def test_each_quote_is_still_in_its_playbook_and_each_required_source_stands_in_the_act_column(self):
        texts = {}
        for pair, route, source, path, quote in REQUIRED:
            where = (pair, route, source)
            texts.setdefault(path, flat(path))
            self.assertIn(" ".join(quote.split()), texts[path], where)  # word for word
            table = sh.sources_table(sh.raw_sheet(pair))
            self.assertIn(route, table, where)
            act = table[route][1]
            if source is None:
                self.assertTrue(act is None or set(act) <= CONTROLS | set(ACT_ONLY) | PERSON_CHECK, where)  # nothing to require beyond the controls and the named exceptions
            else:
                self.assertTrue(act and source in act, where)

    def test_every_route_of_every_pair_is_in_the_table(self):
        listed = {(p, r) for p, r, *_ in REQUIRED}
        routes = {(pair, route) for pair, cfg in sh.SOURCES.items() for route in cfg["literal"]}
        self.assertEqual(sorted(routes - listed), [])
        self.assertEqual(sorted(listed - routes), [])
        self.assertGreater(len(REQUIRED), 150)


# --- 6. a source belongs to an activity, not to a whole route ---
SPLIT_SENTENCE = ("A route whose outputs need different sources has one row for each activity, named after the route, a comma and the activity; the task names the activity, "
                  "and for an unnamed or unknown activity the carrier combines the sources of every row of that route, the draft's and the act's separately.")


class Activities(unittest.TestCase):
    def split_routes(self):
        for pair in sh.SOURCES:
            sheet = sh.raw_sheet(pair)
            for route in sorted({k.split(", ", 1)[0] for k in sh.sources_table(sheet) if ", " in k}):
                yield pair, sheet, route, sh.activities(sheet, route)

    def test_with_a_source_missing_the_activity_that_needs_it_stops_the_other_goes_on_and_an_unnamed_one_stops(self):
        count = 0
        for pair, sheet, route, acts in self.split_routes():
            table = sh.sources_table(sheet)
            self.assertGreaterEqual(len(acts), 2, (pair, route))
            for a in acts:
                for b in acts:
                    if a == b:
                        continue
                    (da, aa), (db, ab) = table[a], table[b]
                    name = lambda k: k.split(", ", 1)[1]  # noqa: E731
                    for source in set(aa or []) - set(ab or []):
                        count += 1
                        for kind in ("bad", "missing") if source in (da or []) else ("bad",):  # an act-only source has no baseline to be missing
                            args = ({source}, set()) if kind == "bad" else (set(), {source})
                            self.assertEqual(sh.route_case(sheet, pair, route, "act", *args, activity=name(a)), "stop", (pair, a, b, source, kind))
                            self.assertEqual(sh.route_case(sheet, pair, route, "act", *args, activity=name(b)), "go", (pair, a, b, source, kind))
                            self.assertEqual(sh.route_case(sheet, pair, route, "act", *args), "stop", (pair, route, source, kind, "unnamed"))
                            self.assertEqual(sh.route_case(sheet, pair, route, "act", *args, activity="an activity nobody named"), "stop", (pair, route, source, kind, "unknown"))
                    for source in set(da or []) - set(db or []):
                        count += 1
                        self.assertEqual(sh.route_case(sheet, pair, route, "draft", {source}, activity=name(a)), "stop", (pair, a, source, "draft"))
                        self.assertEqual(sh.route_case(sheet, pair, route, "draft", {source}, activity=name(b)), "go", (pair, b, source, "draft"))
                        self.assertEqual(sh.route_case(sheet, pair, route, "draft", {source}), "stop", (pair, route, source, "draft unnamed"))
        self.assertGreater(count, 60)

    def test_the_strictest_row_is_the_union_and_the_sheets_say_how_an_activity_is_named(self):
        for pair, sheet, route, acts in self.split_routes():
            table = sh.sources_table(sheet)
            self.assertEqual(set(table[route][1] or []), {x for a in acts for x in (table[a][1] or [])}, (pair, route))
            self.assertEqual(set(table[route][0] or []), {x for a in acts for x in (table[a][0] or [])}, (pair, route))
            self.assertIn(SPLIT_SENTENCE, " ".join(sheet.split()), pair)
        for pair in sh.SOURCES:
            flat_ = " ".join(sh.raw_sheet(pair).split())
            self.assertIn(SPLIT_SENTENCE, flat_, pair)

    def test_the_named_cases_do_not_stop_unrelated_work(self):
        for pair, activity_ok, route, source in (("people-culture", "forms and policy text", "R07", "request-receipt"), ("customer-experience", "themes and defects", "R8", "article-basis"),
                                                 ("it-cybersecurity", "guides and awareness", "IT11", "consent"), ("operations", "continuity actions", "O10", "custody")):
            sheet = sh.raw_sheet(pair)
            self.assertEqual(sh.route_case(sheet, pair, route, "act", {source}, activity=activity_ok), "go", (pair, route))
            self.assertEqual(sh.route_case(sheet, pair, route, "act", {source}), "stop", (pair, route))
        # a costed plan needs no reservation; spend does, and spend is another route's act
        it = sh.sources_table(sh.raw_sheet("it-cybersecurity"))
        self.assertNotIn("spend-reservation", it["IT12"][1])
        # Operations O09: custody is needed for the return record; a credit recommendation waits for a person's verification
        ops = sh.raw_sheet("operations")
        self.assertIn("custody", sh.sources_table(ops)["O09, return record"][1])
        self.assertIn("custody", sh.sources_table(ops)["O09, credit proposal"][1])

    def test_the_six_decisions_each_stop_alone_and_the_ordinary_work_goes_on(self):
        ops, qual, it = sh.raw_sheet("operations"), sh.raw_sheet("quality-management"), sh.raw_sheet("it-cybersecurity")
        rc = sh.route_case
        # O09: a request that proposes credit, a replacement request included, waits for the verified custody; an ordinary replacement request goes on
        self.assertEqual(rc(ops, "operations", "O09", "act", {"custody"}, activity="credit proposal"), "stop")
        self.assertEqual(rc(ops, "operations", "O09", "act", {"custody"}, activity="replacement request"), "go")
        self.assertEqual(rc(ops, "operations", "O09", "act", {"custody"}), "stop")
        # O05: recording the report goes on; confirming the match needs the purchase order revision
        self.assertEqual(rc(ops, "operations", "O05", "act", {"po-revision"}, activity="match to the order line"), "stop")
        self.assertEqual(rc(ops, "operations", "O05", "act", {"po-revision"}, activity="receipt record"), "go")
        self.assertEqual(rc(ops, "operations", "O05", "act", {"po-revision"}), "stop")
        # O11: a cost review goes on; a write-off needs custody and disposition evidence
        self.assertEqual(rc(ops, "operations", "O11", "act", {"custody"}, activity="write-off"), "stop")
        self.assertEqual(rc(ops, "operations", "O11", "act", {"custody"}, activity="cost review"), "go")
        self.assertEqual(rc(ops, "operations", "O11", "act", {"custody"}), "stop")
        # Quality R05: placing a hold goes on at once, with everything else unavailable; lifting one needs the verified disposition record
        everything = {"hold", "limits", "containment", "reservation", "disposition-record"}
        self.assertEqual(rc(qual, "quality-management", "R05", "act", everything, activity="placing a hold"), "go")
        self.assertEqual(rc(qual, "quality-management", "R05", "act", {"disposition-record"}, activity="lifting a hold"), "stop")
        self.assertEqual(rc(qual, "quality-management", "R05", "act", {"disposition-record"}, activity="problem record and scope"), "go")
        self.assertEqual(rc(qual, "quality-management", "R05", "act", {"disposition-record"}), "stop")
        self.assertEqual(rc(qual, "quality-management", "R05", "act", set(), {"disposition-record"}, activity="lifting a hold"), "stop")
        # IT12: the plan is approved by the person; spend follows its own route, and the same plan can be used for both
        self.assertNotIn("spend-reservation", sh.sources_table(it)["IT12"][1])
        self.assertEqual(rc(it, "it-cybersecurity", "IT12", "act", {"spend-reservation"}), "go")  # approving the plan
        self.assertEqual(rc(it, "it-cybersecurity", "IT09", "act", {"spend-reservation"}), "stop")  # a spend: another route's act, which needs the reservation
        flat_ = " ".join(it.split())
        self.assertIn("| Approves the plan; any resulting change, test or spend follows its own route |", flat_)
        self.assertNotIn("Approves plan and spend", flat_)
        # IT06 and O12 stay out: no act of those routes names the decision
        self.assertNotRegex(" ".join(next(l for l in it.split("\n") if l.startswith("| IT06 | ")).split()), r"(?i)failover|provider")
        self.assertNotRegex(" ".join(next(l for l in ops.split("\n") if l.startswith("| O12 | ")).split()), r"(?i)work starts|start work")
        self.assertIn("a request that proposes credit, a replacement request included, waits for a person's verification of the return's custody and condition", " ".join(ops.split()))


if __name__ == "__main__":
    unittest.main()
