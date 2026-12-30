"""The decision table of a workflow: the format, its checker, and the two examples (Finance and GTM).

Every refusal is tested by its own message, from the smallest change to the example that causes it.
"""
from __future__ import annotations

import copy
import importlib.util
import json
import os
import re
import subprocess
import sys
import tempfile
import unittest
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
TOOL = Path(os.environ.get("DECISION_TABLE_TOOL", ROOT / "blueprint-contract" / "tools" / "decision_table" / "decision_table.py"))
TABLES = ROOT / "blueprint-contract" / "decision-tables"
EXAMPLE = TABLES / "finance" / "payment-release.table.json"
QUOTE = TABLES / "gtm" / "quote-send.table.json"
CASES = EXAMPLE.parent / "cases"
PEOPLE = EXAMPLE.parent / "people"
spec = importlib.util.spec_from_file_location("decision_table_under_test", TOOL)
DT = importlib.util.module_from_spec(spec)
spec.loader.exec_module(DT)
BASE = json.loads(EXAMPLE.read_text(encoding="utf-8"))
QUOTE_BASE = json.loads(QUOTE.read_text(encoding="utf-8"))


def table(change=None, base=BASE):
    t = copy.deepcopy(base)
    if change:
        change(t)
    return t


def decision(t, i):
    return next(d for d in t["decisions"] if d["id"] == i)


def lowering(t, name):
    return next(x for x in t["lower_when"] if x["condition"] == name)


def cli(*args):
    return subprocess.run([sys.executable, "-I", "-B", str(TOOL), *map(str, args)], capture_output=True, text=True)


def written(d, name, obj):
    f = Path(d) / name
    f.write_text(json.dumps(obj), encoding="utf-8")
    return f


def ran(call, *args):
    """What the program answers. A crash is a failed assertion, so that a test shows which rule is missing and not an error that could come from anywhere."""
    try:
        return call(*args)
    except Exception as exc:
        raise AssertionError(f"the program stopped with {type(exc).__name__}: {exc}") from None


class Refusals(unittest.TestCase):
    def refused(self, change, text, base=BASE):
        found = ran(DT.problems_of, table(change, base))
        self.assertTrue(any(text in p for p in found), f"expected a refusal saying {text!r}, got {found}")

    def test_the_examples_pass(self):
        self.assertEqual(DT.problems_of(table()), [])
        self.assertEqual(DT.problems_of(table(base=QUOTE_BASE)), [])

    # identity and closed fields
    def test_an_unknown_field_is_refused_at_the_top(self):
        self.refused(lambda t: t.update(grants=["pay"]), "unknown field 'grants' in the file")

    def test_an_unknown_field_is_refused_in_a_decision(self):
        self.refused(lambda t: decision(t, "approve-payment").update(condition="amount over 10"), "unknown field 'condition' in decisions[0]")

    def test_a_missing_field_is_refused(self):
        self.refused(lambda t: t.pop("on_lowered"), "the file is missing 'on_lowered'")

    def test_a_key_given_twice_is_refused(self):
        with tempfile.TemporaryDirectory() as d:
            f = Path(d) / "t.json"
            f.write_text(EXAMPLE.read_text(encoding="utf-8").replace('"revision": 1,', '"revision": 1, "revision": 2,'), encoding="utf-8")
            with self.assertRaisesRegex(SystemExit, "the key 'revision' is given twice"):
                DT.load(f)

    def test_another_schema_version_is_refused(self):
        self.refused(lambda t: t.update(schema_version="decision-table/9"), "schema_version must be 'decision-table/0.1'")

    def test_an_id_that_is_not_permanent_looking_is_refused(self):
        self.refused(lambda t: t.update(workflow_id="Finance Payment"), "workflow_id must be a permanent id")

    def test_the_first_part_of_the_id_is_a_department_of_the_playbooks(self):
        self.refused(lambda t: t.update(workflow_id="sales.payment-release"), "'sales', which is not a department")
        for name in DT.DEPARTMENTS:
            self.assertEqual(DT.problems_of(table(lambda t, n=name: t.update(workflow_id=f"{n}.payment-release"))), [], name)
        folders = sorted(p.name for p in (ROOT / "playbooks").iterdir() if p.is_dir())
        self.assertEqual(sorted(DT.DEPARTMENTS), folders)

    def test_a_revision_must_be_a_whole_number(self):
        self.refused(lambda t: t.update(revision=0), "revision must be a whole number of 1 or more")
        self.refused(lambda t: t.update(revision=True), "revision must be a whole number of 1 or more")

    # titles
    def test_a_title_has_english_and_other_languages_by_code(self):
        self.refused(lambda t: t.update(title="Pay invoices"), "title must be an object of titles by language, with 'en'")
        self.refused(lambda t: t.update(title={"pl": "Płatność"}), "title must be an object of titles by language, with 'en'")
        self.refused(lambda t: t["title"].update(polish="Płatność"), "unknown field 'polish' in title")
        self.refused(lambda t: t["title"].update(PL="Płatność"), "unknown field 'PL' in title")

    def test_every_language_obeys_the_plain_word_rules(self):
        self.refused(lambda t: t["title"].update(pl="Płać, jeśli kwota > 10; inaczej zapytaj"), "title.pl holds code or condition characters")
        self.refused(lambda t: decision(t, "approve-payment")["title"].update(en="Release {amount}"), "holds code or condition characters")
        self.refused(lambda t: t["title"].update(en="x" * 81), "title.en must be text of 1 to 80 characters")
        self.refused(lambda t: t["title"].update(pl=""), "title.pl must be text of 1 to 80 characters")

    def test_no_text_in_any_language_can_carry_a_word_that_raises_a_level(self):
        for word in ("raise the level", "promote to act", "upgrade", "level up", "escalate"):
            with self.subTest(word=word):
                self.refused(lambda t, w=word: t["title"].update(en=f"Pay and {w}"), "holds a word that raises a level")
        self.refused(lambda t: t["title"].update(pl="Płać i promote"), "title.pl holds a word that raises a level")

    def test_polish_letters_are_plain_words_and_the_example_has_them(self):
        self.assertEqual(BASE["title"]["pl"], "Płatność zatwierdzonych faktur dostawców: przygotowuje agent, zwalniają ludzie")
        self.assertEqual(decision(BASE, "approve-payment")["title"]["pl"], "Zatwierdź przygotowaną płatność i ją zwolnij")
        self.assertEqual(decision(BASE, "review-payee-change")["title"]["pl"], "Zdecyduj, co zrobić z nowym odbiorcą lub zmianą danych bankowych")
        self.assertEqual(QUOTE_BASE["title"]["pl"], "Wycena dla klienta: przygotowuje agent, wysyła człowiek")
        self.assertEqual(decision(QUOTE_BASE, "send-quote")["title"]["pl"], "Wyślij wycenę klientowi")

    def test_show_takes_a_language_and_refuses_one_that_is_not_everywhere(self):
        r = cli("show", EXAMPLE, "--lang", "pl")
        self.assertEqual(r.returncode, 0)
        self.assertIn("Płatność zatwierdzonych faktur dostawców", r.stdout)
        self.assertIn("Zatwierdź przygotowaną płatność i ją zwolnij", r.stdout)
        self.assertIn("Pay approved", cli("show", EXAMPLE).stdout)
        r = cli("show", EXAMPLE, "--lang", "de")
        self.assertEqual((r.returncode, r.stdout.strip()), (1, "REFUSED: not every title has 'de'"))

    # levels
    def test_a_workflow_never_starts_above_off(self):
        self.refused(lambda t: t.update(level="ask"), "every workflow starts at off")

    def test_an_unknown_max_level_is_refused(self):
        self.refused(lambda t: t.update(max_level="autonomous"), "max_level 'autonomous' is not one of")

    def test_a_level_above_prepare_has_a_longest_time_in_days(self):
        self.refused(lambda t: t.pop("level_days_max"), "level_days_max is missing: a level above 'prepare' ('ask') has a longest time, in days")
        for bad in (0, 367, -1, "90", 1.5, True, None):
            with self.subTest(bad=bad):
                self.refused(lambda t, b=bad: t.update(level_days_max=b), "level_days_max must be a whole number of days from 1 to 366")
        self.assertEqual(BASE["level_days_max"], 90)
        for good in (1, 366):
            self.assertEqual(DT.problems_of(table(lambda t, g=good: t.update(level_days_max=g))), [])

    def test_there_is_no_end_date_field_in_the_file(self):
        self.refused(lambda t: t.update(level_until="2031-12-31"), "unknown field 'level_until' in the file")

    def test_an_outcome_above_max_level_is_refused(self):
        self.refused(lambda t: t["situations"][0].update(outcome="act") or t["situations"][0].pop("decision"), "outcome 'act' needs level 'act', above max_level 'ask'")

    def test_an_act_and_tell_outcome_needs_that_level(self):
        self.refused(lambda t: (t["situations"][4].update(outcome="act_and_tell"), t["situations"][4].pop("decision")), "outcome 'act_and_tell' needs level 'act_and_tell'")

    def test_a_decision_that_cannot_be_undone_caps_the_level_at_ask(self):
        self.refused(lambda t: t.update(max_level="act_and_tell"), "cannot be undone, so max_level may not be above 'ask'")

    # situations
    def test_each_evidence_problem_means_recover_first(self):
        for when in DT.RECOVER:
            with self.subTest(when=when):
                def change(t, when=when):
                    next(x for x in t["situations"] if x["when"] == when).update(outcome="ask", decision="approve-payment")
                self.refused(change, "the outcome is 'recover_first', not 'ask'")

    def test_a_situation_must_be_in_the_closed_list(self):
        self.refused(lambda t: t["situations"][0].update(when="amount_over_ten"), "situations[0].when 'amount_over_ten' is not one of")

    def test_a_situation_is_given_once_and_the_four_basic_ones_are_there(self):
        self.refused(lambda t: t["situations"].append(dict(t["situations"][1])), "situation 'evidence_missing' is given twice")
        self.refused(lambda t: t["situations"].pop(0), "situations has no 'normal'")
        self.refused(lambda t: t["situations"].pop(3), "situations has no 'evidence_old'")

    def test_ask_names_a_decision_and_nothing_else_does(self):
        self.refused(lambda t: t["situations"][0].pop("decision"), "a decision is named exactly when the outcome is 'ask'")
        self.refused(lambda t: t["situations"][1].update(decision="approve-payment"), "a decision is named exactly when the outcome is 'ask'")

    def test_a_decision_that_does_not_exist_is_refused(self):
        self.refused(lambda t: t["situations"][0].update(decision="pay-anyone"), "the decision 'pay-anyone' is not in decisions")

    def test_a_new_or_changed_party_is_never_acted_on_alone(self):
        def change(t):
            t.update(max_level="act")
            for d in t["decisions"]:
                d["reversible"] = True
                d["decision_about"] = [w for w in d["decision_about"] if w != "irreversible"]
            t["situations"][4].update(outcome="act")
            t["situations"][4].pop("decision")
        self.refused(change, "is asked about, never acted on alone")

    # roles and deciders
    def test_roles_are_never_names_or_references(self):
        self.refused(lambda t: t["roles"].append({"id": "person://anna", "kind": "person"}), "is not a role name")
        self.refused(lambda t: t["roles"].append({"id": "Anna Smith", "kind": "person"}), "is not a role name")

    def test_a_role_is_declared_once_with_a_kind(self):
        self.refused(lambda t: t["roles"].append({"id": "operator", "kind": "agent"}), "role 'operator' is declared twice")
        self.refused(lambda t: t["roles"][0].update(kind="robot"), "roles[0].kind 'robot' is not one of")

    def test_an_agent_never_decides(self):
        self.refused(lambda t: decision(t, "review-payee-change")["deciders"].append("operator"), "is an agent: only people decide")

    def test_a_decider_must_be_a_declared_role(self):
        self.refused(lambda t: decision(t, "review-payee-change")["deciders"].append("cfo"), "'cfo' is not a declared role")

    def test_deciders_are_listed_once_and_not_empty(self):
        self.refused(lambda t: decision(t, "approve-payment").update(deciders=[]), "deciders must list at least one role")
        self.refused(lambda t: decision(t, "approve-payment").update(deciders=["payment-maker", "payment-maker"]), "deciders must list at least one role, each once")

    def test_the_number_of_approvals_is_a_small_whole_number(self):
        self.refused(lambda t: decision(t, "approve-payment").update(approvals_required=0), "approvals_required must be a whole number from 1 to 5")
        self.refused(lambda t: decision(t, "approve-payment").update(approvals_required=6), "approvals_required must be a whole number from 1 to 5")

    def test_two_approvals_need_exactly_two_deciders_one_approval_from_each_role(self):
        self.refused(lambda t: decision(t, "approve-payment")["deciders"].append("finance-owner"),
                     "approvals_required of 2 or more needs exactly as many deciders as approvals, one approval from each role")
        self.refused(lambda t: decision(t, "approve-payment").update(deciders=["payment-maker"]), "approvals_required of 2 or more needs exactly as many deciders")
        self.refused(lambda t: decision(t, "approve-payment").update(approvals_required=3), "approvals_required of 2 or more needs exactly as many deciders")

    def test_one_approval_may_come_from_any_one_of_several_roles(self):
        self.assertEqual(DT.problems_of(table(lambda t: decision(t, "review-payee-change")["deciders"].append("payment-checker"))), [])

    def test_a_deputy_who_may_decide_is_refused_where_two_approvals_are_needed(self):
        def change(t):
            decision(t, "approve-payment").update(deputy_role="finance-deputy", deputy_may="decide", on_no_answer="deputy")
        self.refused(change, "a deputy who may decide is refused where 2 or more approvals are needed")

    def test_an_exclusion_is_from_the_closed_list_and_may_be_empty(self):
        self.refused(lambda t: decision(t, "approve-payment")["excluded"].append("friend_of_preparer"), "excluded 'friend_of_preparer' is not one of")
        self.assertEqual(DT.problems_of(table(base=QUOTE_BASE)), [])
        self.assertEqual(decision(QUOTE_BASE, "send-quote")["excluded"], [])

    def test_the_preparer_is_excluded_for_money_or_access_or_two_approvals(self):
        self.refused(lambda t: decision(t, "review-payee-change").update(excluded=["requester", "subject"]), "the preparer must be excluded where the decision is about money or access")
        self.refused(lambda t: decision(t, "review-payee-change").update(decision_about=["access", "irreversible"], excluded=[]), "the preparer must be excluded where the decision is about money or access")
        self.refused(lambda t: decision(t, "approve-payment").update(decision_about=["contract", "irreversible"], excluded=["agent_side"]),
                     "the preparer must be excluded where the decision is about money or access, or needs 2 or more approvals")

    def test_the_preparer_may_stay_for_contract_irreversible_or_ordinary_with_one_approval(self):
        for about, rev in ((["contract", "irreversible"], False), (["irreversible"], False), (["ordinary"], True), (["contract"], True)):
            with self.subTest(about=about):
                self.assertEqual(DT.problems_of(table(lambda t, a=about, r=rev: decision(t, "send-quote").update(decision_about=a, reversible=r, risk="ROUTINE_BOUNDED" if "ordinary" in a else "CONSEQUENTIAL"), QUOTE_BASE)), [])

    def test_the_agent_side_is_excluded_where_two_approvals_are_needed_and_allowed_with_one(self):
        self.refused(lambda t: decision(t, "approve-payment").update(excluded=["preparer", "requester", "subject", "earlier_decider"]),
                     "agent_side must be excluded where 2 or more approvals are needed")
        self.assertEqual(DT.problems_of(table(lambda t: decision(t, "review-payee-change")["excluded"].append("agent_side"))), [])

    def test_no_answer_never_means_yes(self):
        for word in ("yes", "approve", "assume_yes", "act"):
            with self.subTest(word=word):
                self.refused(lambda t, w=word: decision(t, "approve-payment").update(on_no_answer=w), "no answer never counts as yes")
        self.assertFalse(any("yes" in w for w in DT.NO_ANSWER))

    def test_an_unknown_no_answer_word_is_refused(self):
        self.refused(lambda t: decision(t, "approve-payment").update(on_no_answer="ignore"), "on_no_answer 'ignore' is not one of")

    def test_a_deputy_role_is_given_exactly_when_the_deputy_is_the_answer(self):
        self.refused(lambda t: decision(t, "approve-payment").update(deputy_role="finance-deputy"), "a deputy_role is given exactly when on_no_answer is 'deputy'")
        self.refused(lambda t: decision(t, "review-payee-change").pop("deputy_role"), "a deputy_role is given exactly when on_no_answer is 'deputy'")

    def test_a_deputy_is_a_declared_person_who_is_not_already_a_decider(self):
        self.refused(lambda t: decision(t, "review-payee-change").update(deputy_role="operator"), "is an agent")
        self.refused(lambda t: decision(t, "review-payee-change").update(deputy_role="finance-owner"), "is already a decider")

    def test_the_time_until_no_answer_is_a_bounded_number_of_minutes(self):
        self.refused(lambda t: decision(t, "approve-payment").update(no_answer_after_minutes=0), "no_answer_after_minutes must be a whole number of minutes")
        self.refused(lambda t: decision(t, "approve-payment").update(no_answer_after_minutes="soon"), "no_answer_after_minutes must be a whole number of minutes")

    def test_both_waiting_times_run_on_a_working_or_a_calendar_clock(self):
        self.refused(lambda t: decision(t, "approve-payment").pop("clock"), "decisions[0] is missing 'clock'")
        self.refused(lambda t: decision(t, "approve-payment").update(clock="sidereal"), "clock 'sidereal' is not one of")
        self.assertEqual(DT.problems_of(table(lambda t: decision(t, "approve-payment").update(clock="calendar"))), [])
        self.assertEqual([d["clock"] for d in BASE["decisions"]], ["working", "working"])

    def test_a_decision_names_its_record_in_two_plain_parts(self):
        self.refused(lambda t: decision(t, "approve-payment").pop("record_kind"), "decisions[0] is missing 'record_kind'")
        for bad in ("payment-run", "Finance.Payment", "finance.payment.run", "finance.", ".payment", "finance payment", 5):
            with self.subTest(bad=bad):
                self.refused(lambda t, b=bad: decision(t, "approve-payment").update(record_kind=b), "record_kind must be two plain parts 'area.thing'")
        self.assertEqual((decision(BASE, "approve-payment")["record_kind"], decision(BASE, "review-payee-change")["record_kind"], decision(QUOTE_BASE, "send-quote")["record_kind"]),
                         ("finance.payment-run", "finance.payee", "sales.quote"))

    def test_there_is_no_answer_at_field_every_decision_is_answered_in_one_place(self):
        self.refused(lambda t: decision(t, "approve-payment").update(answer_at="anywhere"), "unknown field 'answer_at' in decisions[0]")
        self.assertTrue(all("answer_at" not in d for d in BASE["decisions"] + QUOTE_BASE["decisions"]))

    def test_risk_is_from_the_shared_classes_and_prohibited_is_decided_by_nobody(self):
        self.refused(lambda t: decision(t, "approve-payment").update(risk="T1"), "risk 'T1' is not one of")
        self.refused(lambda t: decision(t, "approve-payment").update(risk="PROHIBITED"), "nobody decides what is prohibited")

    def test_an_ordinary_decision_is_never_consequential(self):
        def change(t):
            decision(t, "send-quote").update(decision_about=["ordinary"], reversible=True, risk="CONSEQUENTIAL")
        self.refused(change, "a decision with risk CONSEQUENTIAL is never 'ordinary'", QUOTE_BASE)
        self.assertEqual(DT.problems_of(table(lambda t: decision(t, "send-quote").update(decision_about=["ordinary"], reversible=True, risk="ROUTINE_BOUNDED"), QUOTE_BASE)), [])

    def test_reversible_is_true_or_false(self):
        self.refused(lambda t: decision(t, "approve-payment").update(reversible="maybe"), "reversible must be true or false")

    def test_a_decision_is_given_once(self):
        self.refused(lambda t: t["decisions"].append(copy.deepcopy(t["decisions"][0])), "decision 'approve-payment' is given twice")

    def test_what_happens_if_nobody_acts_is_said_from_the_closed_list(self):
        self.refused(lambda t: decision(t, "approve-payment").pop("if_nobody_acts"), "decisions[0] is missing 'if_nobody_acts'")
        self.refused(lambda t: decision(t, "approve-payment").update(if_nobody_acts="fine"), "if_nobody_acts 'fine' is not one of")

    def test_what_a_decision_is_about_is_a_list_from_the_closed_list(self):
        self.refused(lambda t: decision(t, "approve-payment").update(decision_about="money"), "decision_about must be a list of what the decision is about")
        self.refused(lambda t: decision(t, "approve-payment").update(decision_about=[]), "decision_about must be a list of what the decision is about")
        self.refused(lambda t: decision(t, "approve-payment").update(decision_about=["money", "money"]), "decision_about must be a list of what the decision is about, each once")
        self.refused(lambda t: decision(t, "approve-payment").update(decision_about=["everything"]), "decision_about 'everything' is not one of")
        self.refused(lambda t: decision(t, "approve-payment").pop("decision_about"), "decisions[0] is missing 'decision_about'")

    def test_ordinary_stands_alone(self):
        self.refused(lambda t: decision(t, "approve-payment").update(decision_about=["ordinary", "money"]), "'ordinary' stands alone, never with another")

    def test_irreversible_is_in_decision_about_exactly_when_the_decision_cannot_be_undone(self):
        self.refused(lambda t: decision(t, "approve-payment").update(decision_about=["money"]), "reversible is false, so 'irreversible' must be in decision_about")
        self.refused(lambda t: decision(t, "approve-payment").update(reversible=True, risk="ROUTINE_BOUNDED"), "reversible is true, so 'irreversible' must not be in decision_about")

    def test_the_value_is_set_by_the_writer_and_not_read_from_the_title(self):
        def change(t):
            d = decision(t, "send-quote")
            d.update(decision_about=["ordinary"], reversible=True, risk="ROUTINE_BOUNDED")
            d["title"]["en"] = "Pay the supplier invoice in money"
        self.assertEqual(DT.problems_of(table(change, QUOTE_BASE)), [])

    # a deputy and who is asked next
    def test_a_deputy_may_decide_or_investigate_exactly_when_there_is_a_deputy(self):
        self.refused(lambda t: decision(t, "review-payee-change").pop("deputy_may"), "deputy_may is given exactly when a deputy_role is given")
        self.refused(lambda t: decision(t, "approve-payment").update(deputy_may="decide"), "deputy_may is given exactly when a deputy_role is given")
        self.refused(lambda t: decision(t, "review-payee-change").update(deputy_may="approve"), "deputy_may 'approve' is not one of")

    def test_a_deputy_who_may_only_investigate_names_who_decides_then_and_when(self):
        self.refused(lambda t: decision(t, "review-payee-change").pop("then_decides"), "needs then_decides and then_after_minutes")
        self.refused(lambda t: decision(t, "review-payee-change").pop("then_after_minutes"), "needs then_decides and then_after_minutes")
        self.refused(lambda t: decision(t, "review-payee-change").update(then_after_minutes=240), "later than no_answer_after_minutes")
        self.refused(lambda t: decision(t, "review-payee-change").update(then_after_minutes="later"), "then_after_minutes must be a whole number of minutes")

    def test_who_decides_then_is_a_declared_person_who_is_neither_the_deputy_nor_a_decider(self):
        self.refused(lambda t: decision(t, "review-payee-change").update(then_decides="operator"), "is an agent")
        self.refused(lambda t: decision(t, "review-payee-change").update(then_decides="the-board"), "is not a declared role")
        self.refused(lambda t: decision(t, "review-payee-change").update(then_decides="finance-deputy"), "is the deputy, who may only investigate")
        self.refused(lambda t: decision(t, "review-payee-change").update(then_decides="finance-owner"), "is already a decider")

    def test_then_decides_is_given_only_for_a_deputy_who_may_only_investigate(self):
        self.refused(lambda t: decision(t, "approve-payment").update(then_decides="finance-owner", then_after_minutes=900), "given only when the deputy may only investigate")

    # limits
    def test_a_limit_has_a_number_a_unit_and_a_period(self):
        self.refused(lambda t: t["limits"][0].update(number=True), "limits[0].number must be a whole number for a count")
        self.refused(lambda t: t["limits"][0].update(number=-1), "limits[0].number must be a whole number for a count")
        self.refused(lambda t: t["limits"][0].update(number=1.5), "limits[0].number must be a whole number for a count")
        self.refused(lambda t: t["limits"][0].update(unit="dollars"), "limits[0].unit 'dollars' is not one of")
        self.refused(lambda t: t["limits"][0].update(period="fortnight"), "limits[0].period 'fortnight' is not one of")
        self.refused(lambda t: t["limits"][0].pop("period"), "limits[0] is missing 'period'")

    def test_an_amount_is_exact_decimal_text_with_a_currency(self):
        good = {"number": "100.50", "unit": "amount", "period": "month", "currency": "GBP"}
        self.assertEqual(DT.problems_of(table(lambda t: t["limits"].append(dict(good)))), [])
        for bad in (100, "1e3", "-5", "1,000", "+5", " 5"):
            with self.subTest(bad=bad):
                self.refused(lambda t, b=bad: t["limits"].append(dict(good, number=b)), "exact decimal text for an amount")

    def test_an_amount_without_a_currency_is_refused(self):
        self.refused(lambda t: t["limits"].append({"number": "100.50", "unit": "amount", "period": "month"}), "limits[1]: an amount needs a currency of three capital letters")
        for bad in ("gbp", "GB", "GBPP", "£", 5, None):
            with self.subTest(bad=bad):
                self.refused(lambda t, b=bad: t["limits"].append({"number": "1", "unit": "amount", "period": "day", "currency": b}), "an amount needs a currency of three capital letters")

    def test_a_count_has_no_currency(self):
        self.refused(lambda t: t["limits"][0].update(currency="GBP"), "limits[0]: a count has no currency")

    # lowering
    def test_every_condition_says_what_happens_when_its_source_gives_no_answer(self):
        self.refused(lambda t: lowering(t, "source_unreadable").pop("if_not_known"), "lower_when[0] is missing 'if_not_known'")

    def test_not_known_is_never_fine(self):
        for word in ("ignore", "fine", "ok", "keep"):
            with self.subTest(word=word):
                self.refused(lambda t, w=word: lowering(t, "source_unreadable").update(if_not_known=w), "it is not said what happens when the source gives no answer")

    def test_lowering_never_leads_up(self):
        self.refused(lambda t: lowering(t, "source_unreadable").update(falls_to="ask"), "lowering never leads up")
        self.refused(lambda t: lowering(t, "source_unreadable").update(falls_to="act"), "lowering never leads up")

    def test_a_condition_comes_from_the_closed_list(self):
        self.refused(lambda t: lowering(t, "source_unreadable").update(condition="feels_wrong"), "condition 'feels_wrong' is not one of")

    def test_a_counted_condition_has_a_number_and_a_period_and_others_have_none(self):
        self.refused(lambda t: lowering(t, "no_sign_of_life").pop("number"), "'no_sign_of_life' needs a number and a period")
        self.refused(lambda t: lowering(t, "source_unreadable").update(number=1, period="day"), "'source_unreadable' takes no number or period")
        self.refused(lambda t: lowering(t, "no_sign_of_life").update(number=0), "number must be a whole number of 1 or more")
        self.refused(lambda t: lowering(t, "no_sign_of_life").update(period="decade"), "period one of hour, day, week, month")

    def test_a_condition_is_given_once(self):
        self.refused(lambda t: t["lower_when"].append(dict(t["lower_when"][0])), "condition 'source_unreadable' is given twice")

    def test_a_limit_condition_needs_a_limit(self):
        self.refused(lambda t: t.update(limits=[]), "'limit_passed' needs at least one limit")

    def test_a_workflow_that_can_work_needs_conditions_that_lower_it(self):
        self.refused(lambda t: t.update(lower_when=[]), "lower_when is empty")

    def test_the_one_who_carries_on_is_a_person_and_the_work_under_way_has_a_fate(self):
        self.refused(lambda t: t["on_lowered"].update(role="operator"), "is an agent")
        self.refused(lambda t: t["on_lowered"].update(work_under_way="carry_on_alone"), "work_under_way 'carry_on_alone' is not one of")

    def test_the_level_is_owned_by_a_declared_person(self):
        self.refused(lambda t: t.update(level_owner="operator"), "level_owner 'operator' is an agent")
        self.refused(lambda t: t.update(level_owner="the-board"), "level_owner 'the-board' is not a declared role")

    # evidence before a recommendation
    def test_evidence_is_counted_and_difficult_cases_are_included(self):
        self.refused(lambda t: t["raise_needs"].update(cases_checked=0), "cases_checked must be a whole number of 1 or more")
        self.refused(lambda t: t["raise_needs"].update(difficult_cases_at_least=0), "difficult cases are included")
        self.refused(lambda t: t["raise_needs"].update(corrections_at_most=-1), "corrections_at_most must be a whole number of 0 or more")
        self.refused(lambda t: t["raise_needs"]["over"].update(period="hour"), "raise_needs.over needs a whole number")

    def test_no_serious_error_may_be_open(self):
        self.refused(lambda t: t["raise_needs"].update(no_serious_error_open=False), "no_serious_error_open must be true")

    def test_a_persons_approval_is_not_a_checked_case(self):
        self.refused(lambda t: t["raise_needs"].update(approval_counts_as_checked=True), "a person's approval of a case is not a case checked afterwards")

    def test_the_result_is_only_a_recommendation(self):
        self.refused(lambda t: t["raise_needs"].update(result="raise_level"), "the result is only ever a recommendation")

    # data
    def test_a_combination_has_the_class_of_its_most_sensitive_part(self):
        self.refused(lambda t: t["data"]["parts"].append({"part": "payroll-totals", "class": "restricted"}), "is not the class of the most sensitive part ('restricted')")
        self.refused(lambda t: t["data"].update(**{"class": "internal"}), "is not the class of the most sensitive part ('confidential')")

    def test_a_class_is_from_the_fixed_list(self):
        self.refused(lambda t: t["data"].update(**{"class": "secret"}), "data.class 'secret' is not one of")

    def test_a_place_is_not_wider_than_its_class_allows(self):
        self.refused(lambda t: t["data"].update(max_place={"place": "anywhere"}), "wider than the confidential class allows")

    def test_a_region_has_a_code_and_nothing_else_does(self):
        self.refused(lambda t: t["data"].update(max_place={"place": "region"}), "needs a code such as EU or UK")
        self.refused(lambda t: t["data"].update(max_place={"place": "own_machine", "region": "UK"}), "only 'region' has one")
        self.refused(lambda t: t["data"]["max_place"].update(region="Europe"), "needs a code such as EU or UK")

    def test_a_provider_is_never_named_in_the_file(self):
        self.refused(lambda t: t["data"].update(provider="some-vendor"), "unknown field 'provider' in data")
        self.refused(lambda t: t["data"]["max_place"].update(provider="some-vendor"), "unknown field 'provider' in data.max_place")


class NoWayToRaiseALevel(unittest.TestCase):
    """The file has no field and no word with which an agent, a program or a new revision could raise a level."""

    def test_the_only_fields_that_hold_a_level_are_fenced(self):
        self.assertTrue(any("every workflow starts at off" in p for p in DT.problems_of(table(lambda t: t.update(level="prepare")))))
        for name in ("source_unreadable", "evidence_too_old"):
            self.assertTrue(any("lowering never leads up" in p for p in DT.problems_of(table(lambda t, n=name: lowering(t, n).update(falls_to="ask")))))

    def test_a_field_that_could_set_or_raise_a_level_is_unknown_wherever_it_is_put(self):
        names = ("raise_to", "level_up", "restore_level", "auto_raise", "promote", "set_level", "current_level", "min_level", "next_level", "upgrade_to", "level_until")
        places = {"the file": lambda t: t, "lower_when": lambda t: t["lower_when"][0], "on_lowered": lambda t: t["on_lowered"],
                  "raise_needs": lambda t: t["raise_needs"], "a decision": lambda t: t["decisions"][0], "a situation": lambda t: t["situations"][0]}
        for name in names:
            for where, get in places.items():
                with self.subTest(field=name, where=where):
                    found = DT.problems_of(table(lambda t, n=name, g=get: g(t).update({n: "act"})))
                    self.assertTrue(any(f"unknown field '{name}'" in p for p in found), found)

    def test_the_only_key_with_such_a_word_holds_numbers_and_constants(self):
        keys = []

        def walk(v):
            if isinstance(v, dict):
                for k, x in v.items():
                    keys.append(k)
                    walk(x)
            elif isinstance(v, list):
                for x in v:
                    walk(x)
        walk(BASE)
        self.assertEqual([k for k in keys if re.search(r"rais|promot|upgrad|restor|level_up", k)], ["raise_needs"])
        for v in BASE["raise_needs"].values():
            self.assertTrue(isinstance(v, (int, bool, dict)) or v == "recommendation_to_owner")

    def test_no_value_of_the_examples_holds_such_a_word(self):
        values = []

        def walk(v):
            if isinstance(v, dict):
                for x in v.values():
                    walk(x)
            elif isinstance(v, list):
                for x in v:
                    walk(x)
            elif isinstance(v, str):
                values.append(v)
        walk(BASE)
        walk(QUOTE_BASE)
        self.assertEqual([v for v in values if DT.LEVEL_WORDS.search(v)], [])

    def test_a_new_revision_cannot_raise_a_level(self):
        old = table()
        old["max_level"] = "prepare"
        self.assertTrue(any("max_level rises" in p for p in DT.revision_problems(old, table())))
        old = table(lambda t: t["situations"][0].update(outcome="recover_first"))
        old["situations"][0].pop("decision")
        self.assertTrue(any("situation 'normal' goes from 'recover_first' to 'ask'" in p for p in DT.revision_problems(old, table())))

    def test_a_new_revision_cannot_lose_a_condition_that_lowers_a_level(self):
        new = table(lambda t: t["lower_when"].pop(0))
        self.assertTrue(any("'source_unreadable' that lowers a level is gone" in p for p in DT.revision_problems(table(), new)))

    def test_a_revision_keeps_its_id_and_goes_up(self):
        new = table(lambda t: t.update(workflow_id="finance.other"))
        self.assertTrue(any("workflow_id changed" in p for p in DT.revision_problems(table(), new)))
        self.assertTrue(any("revision must be higher" in p for p in DT.revision_problems(table(), table())))
        self.assertEqual(DT.revision_problems(table(), table(lambda t: t.update(revision=2))), [])

    def test_the_command_checks_a_revision_against_the_one_before(self):
        with tempfile.TemporaryDirectory() as d:
            r = cli("check", written(d, "same.json", table()), "--previous", EXAMPLE)
            self.assertEqual(r.returncode, 1)
            self.assertIn("REFUSED: revision must be higher than the previous revision", r.stdout)
            r = cli("check", written(d, "next.json", table(lambda t: t.update(revision=2))), "--previous", EXAMPLE)
            self.assertEqual((r.returncode, r.stdout.strip()), (0, "ok"))

    def test_a_judged_lowering_never_goes_up(self):
        for cur, expect in (("ask", "prepare"), ("prepare", "prepare"), ("off", "off")):
            r = DT.judge_lowering(table(), {"condition": "source_unreadable", "current_level": cur, "state": "happened"})
            self.assertEqual(r["level"], expect)


class EveryFieldOfTheFormat(unittest.TestCase):
    """Every field of the format is compared between revisions or listed for the level owner: a field added to the format and not dealt with here fails this test."""

    IDENTITY = {"schema_version", "workflow_id", "revision", "title", "level", "decisions[].title"}
    CONTAINERS = {"roles", "data", "limits", "situations", "decisions", "lower_when", "on_lowered", "raise_needs", "data.parts", "data.max_place", "raise_needs.over"}

    @staticmethod
    def rich():
        def add(t):
            t["limits"].append({"number": "100.50", "unit": "amount", "period": "month", "currency": "GBP"})
        return table(add)

    @staticmethod
    def names():
        out = set()
        for key, (required, optional) in DT.SHAPE.items():
            for f in required + optional:
                out.add(f"{key}.{f}" if key else f)
        return out

    def looser(self):
        def role(t, i, **kw):
            [r for r in t["roles"] if r["id"] == i][0].update(kw)

        def dec(t, i="review-payee-change"):
            return decision(t, i)
        return {
            "max_level": lambda t: t.update(max_level="act"),
            "level_owner": lambda t: t.update(level_owner="finance-deputy"),
            "level_days_max": lambda t: t.update(level_days_max=120),
            "roles[].id": lambda t: role(t, "payment-maker", id="payment-maker-two"),
            "roles[].kind": lambda t: role(t, "payment-maker", kind="agent"),
            "data.class": lambda t: t["data"].update(**{"class": "internal"}),
            "data.parts[].part": lambda t: t["data"]["parts"][0].update(part="another-part"),
            "data.parts[].class": lambda t: t["data"]["parts"][0].update(**{"class": "public"}),
            "data.max_place.place": lambda t: t["data"].update(max_place={"place": "anywhere"}),
            "data.max_place.region": lambda t: t["data"]["max_place"].update(region="EU"),
            "limits[].number": lambda t: t["limits"][1].update(number="500.00"),
            "limits[].unit": lambda t: t["limits"][0].update(unit="amount", currency="GBP", number="1"),
            "limits[].period": lambda t: t["limits"][0].update(period="month"),
            "limits[].currency": lambda t: t["limits"][1].update(currency="EUR"),
            "situations[].when": lambda t: t["situations"].pop(4),
            "situations[].outcome": lambda t: t["situations"][0].update(outcome="act_and_tell"),
            "situations[].decision": lambda t: t["situations"][0].update(decision="review-payee-change"),
            "decisions[].id": lambda t: dec(t).update(id="review-another"),
            "decisions[].decision_about": lambda t: dec(t).update(decision_about=["irreversible"]),
            "decisions[].deciders": lambda t: dec(t)["deciders"].append("payment-checker"),
            "decisions[].approvals_required": lambda t: dec(t).update(approvals_required=0),
            "decisions[].excluded": lambda t: dec(t)["excluded"].remove("subject"),
            "decisions[].no_answer_after_minutes": lambda t: dec(t).update(no_answer_after_minutes=480),
            "decisions[].on_no_answer": lambda t: dec(t).update(on_no_answer="stay_open"),
            "decisions[].if_nobody_acts": lambda t: dec(t).update(if_nobody_acts="none"),
            "decisions[].clock": lambda t: dec(t).update(clock="calendar"),
            "decisions[].record_kind": lambda t: dec(t).update(record_kind="finance.other"),
            "decisions[].risk": lambda t: dec(t).update(risk="INTERNAL_LOW"),
            "decisions[].reversible": lambda t: dec(t).update(reversible=True),
            "decisions[].deputy_role": lambda t: dec(t).update(deputy_role="exception-reviewer"),
            "decisions[].deputy_may": lambda t: dec(t).update(deputy_may="decide"),
            "decisions[].then_decides": lambda t: dec(t).update(then_decides="payment-checker"),
            "decisions[].then_after_minutes": lambda t: dec(t).update(then_after_minutes=900),
            "lower_when[].condition": lambda t: t["lower_when"].pop(0),
            "lower_when[].falls_to": lambda t: lowering(t, "access_withdrawn").update(falls_to="prepare"),
            "lower_when[].if_not_known": lambda t: lowering(t, "source_unreadable").update(if_not_known="keep_and_show"),
            "lower_when[].number": lambda t: lowering(t, "no_sign_of_life").update(number=5),
            "lower_when[].period": lambda t: lowering(t, "no_sign_of_life").update(period="week"),
            "on_lowered.role": lambda t: t["on_lowered"].update(role="finance-deputy"),
            "on_lowered.work_under_way": lambda t: t["on_lowered"].update(work_under_way="finish"),
            "raise_needs.cases_checked": lambda t: t["raise_needs"].update(cases_checked=10),
            "raise_needs.over.number": lambda t: t["raise_needs"]["over"].update(number=1),
            "raise_needs.over.period": lambda t: t["raise_needs"]["over"].update(period="month"),
            "raise_needs.corrections_at_most": lambda t: t["raise_needs"].update(corrections_at_most=9),
            "raise_needs.difficult_cases_at_least": lambda t: t["raise_needs"].update(difficult_cases_at_least=1),
            "raise_needs.no_serious_error_open": lambda t: t["raise_needs"].update(no_serious_error_open=False),
            "raise_needs.approval_counts_as_checked": lambda t: t["raise_needs"].update(approval_counts_as_checked=True),
            "raise_needs.result": lambda t: t["raise_needs"].update(result="raise"),
        }

    def test_every_field_of_the_format_has_a_change_below_or_is_identity_or_a_container(self):
        self.assertEqual(set(self.looser()) | self.IDENTITY | self.CONTAINERS, self.names())

    def test_the_base_for_the_changes_holds_every_optional_field(self):
        base = self.rich()
        self.assertIn("currency", base["limits"][1])
        self.assertIn("level_days_max", base)
        for field in ("deputy_role", "deputy_may", "then_decides", "then_after_minutes"):
            self.assertIn(field, decision(base, "review-payee-change"))
        self.assertIn("region", base["data"]["max_place"])
        self.assertIn("decision", base["situations"][0])
        self.assertIn("number", lowering(base, "no_sign_of_life"))

    def test_a_looser_value_of_every_field_is_refused_or_listed(self):
        for name, change in self.looser().items():
            with self.subTest(field=name):
                old = self.rich()
                new = copy.deepcopy(old)
                change(new)
                new["revision"] = 2
                found = DT.revision_problems(old, new) + DT.reviews_needed(old, new)
                self.assertTrue(found, f"{name}: a looser value passed silently")

    def test_a_changed_class_of_one_data_part_and_a_changed_if_nobody_acts_are_listed(self):
        self.listed = lambda change, text: self.assertTrue(any(text in x for x in DT.reviews_needed(table(), table(change))))
        self.listed(lambda t: t["data"]["parts"][0].update(**{"class": "public"}), "data.parts[supplier-records].class: confidential -> public")
        self.listed(lambda t: decision(t, "review-payee-change").update(if_nobody_acts="none"), "decisions[review-payee-change].if_nobody_acts: harm -> none")
        self.assertEqual(DT.reviews_needed(table(), table(lambda t: decision(t, "approve-payment").update(if_nobody_acts="harm"))), [])

    def test_a_field_nobody_thought_of_is_listed_when_it_changes(self):
        old, new = table(), table()
        new["brand_new_field"] = 5
        self.assertEqual(DT.reviews_needed(old, new), [])  # nothing in the old file to compare
        old["brand_new_field"] = 4
        self.assertTrue(any("brand_new_field: 4 -> 5" in x for x in DT.reviews_needed(old, new)))
        new.pop("brand_new_field")
        self.assertTrue(any("brand_new_field: 4 -> gone" in x for x in DT.reviews_needed(old, new)))

    def test_a_title_and_the_identity_are_not_compared(self):
        self.assertEqual(DT.reviews_needed(table(), table(lambda t: t["title"].update(en="Another title"))), [])


class WhatANewRevisionMayChange(unittest.TestCase):
    """A new revision may be stricter or equal. Looser, and anything that cannot be ordered, is listed for the level owner."""

    def listed(self, change, text):
        lines = ran(DT.reviews_needed, table(), table(change))
        self.assertTrue(any(text in x and x.startswith("needs a review by the level owner: ") for x in lines), f"expected {text!r} in {lines}")

    def passes(self, change, base=None):
        self.assertEqual(ran(DT.reviews_needed, base or table(), table(change)), [])

    def test_an_equal_revision_lists_nothing(self):
        self.assertEqual(DT.reviews_needed(table(), table()), [])
        self.assertEqual(DT.reviews_needed(table(base=QUOTE_BASE), table(base=QUOTE_BASE)), [])

    def test_level_days_max(self):
        self.passes(lambda t: t.update(level_days_max=60))
        self.listed(lambda t: t.update(level_days_max=120), "level_days_max: 90 -> 120")

    def test_a_lower_ceiling_and_asking_instead_of_acting_pass(self):
        old = table(lambda t: (t.update(max_level="act"), t["situations"][0].update(outcome="act"), t["situations"][0].pop("decision")))
        lower = json.loads(json.dumps(old))
        lower["max_level"] = "ask"
        self.assertEqual(DT.reviews_needed(old, lower), [])
        asks = json.loads(json.dumps(lower))
        asks["situations"][0].update(outcome="ask", decision="approve-payment")
        self.assertEqual(DT.reviews_needed(old, asks), [])
        other = json.loads(json.dumps(asks))
        other["situations"][0].update(decision="review-payee-change")
        self.assertEqual(len(DT.reviews_needed(asks, other)), 1, "another decision for the same situation cannot be ordered")

    def test_level_owner_cannot_be_ordered(self):
        self.listed(lambda t: t.update(level_owner="finance-deputy"), "level_owner: finance-owner -> finance-deputy")

    def test_a_situation_that_asks_another_decision_cannot_be_ordered(self):
        self.listed(lambda t: t["situations"][0].update(decision="review-payee-change"), "situations[normal].decision")

    def test_falls_to(self):
        self.passes(lambda t: lowering(t, "source_unreadable").update(falls_to="off"))
        self.listed(lambda t: lowering(t, "access_withdrawn").update(falls_to="prepare"), "lower_when[access_withdrawn].falls_to: off -> prepare")

    def test_if_not_known(self):
        self.passes(lambda t: lowering(t, "evidence_too_old").update(if_not_known="lower"))
        self.listed(lambda t: lowering(t, "source_unreadable").update(if_not_known="keep_and_show"), "lower_when[source_unreadable].if_not_known: lower -> keep_and_show")

    def test_the_number_of_a_condition(self):
        self.passes(lambda t: lowering(t, "no_sign_of_life").update(number=1))
        self.listed(lambda t: lowering(t, "no_sign_of_life").update(number=3), "lower_when[no_sign_of_life].number: 2 -> 3")
        self.listed(lambda t: lowering(t, "evidence_too_old").update(number=7), "lower_when[evidence_too_old].number: 1 -> 7")

    def test_the_period_of_a_condition_cannot_be_ordered_either_way(self):
        self.listed(lambda t: lowering(t, "no_sign_of_life").update(period="week"), "lower_when[no_sign_of_life].period: day -> week")
        self.listed(lambda t: lowering(t, "no_sign_of_life").update(period="hour"), "lower_when[no_sign_of_life].period: day -> hour")

    def test_the_number_of_a_limit(self):
        self.passes(lambda t: t["limits"][0].update(number=10))
        self.listed(lambda t: t["limits"][0].update(number=30), "limits[count per day].number: 20 -> 30")

    def test_the_amount_of_a_limit_is_compared_as_a_decimal(self):
        amount = lambda n: (lambda t: t["limits"].append({"number": n, "unit": "amount", "period": "day", "currency": "GBP"}))
        old = table(amount("100.50"))
        self.assertEqual(DT.reviews_needed(old, table(amount("99.99"))), [])
        self.assertTrue(DT.reviews_needed(old, table(amount("100.51"))))
        self.assertTrue(DT.reviews_needed(old, table(amount("1000.00"))))

    def test_a_limit_of_another_unit_currency_or_period_or_none_cannot_be_ordered(self):
        amount = lambda **kw: (lambda t: t["limits"].append(dict({"number": "5", "unit": "amount", "period": "day", "currency": "GBP"}, **kw)))
        old = table(amount())
        for kw in ({"currency": "EUR"}, {"period": "month"}):
            with self.subTest(kw=kw):
                self.assertTrue(any("no limit of the same unit, currency and period" in x for x in ran(DT.reviews_needed, old, table(amount(**kw)))))
        self.listed(lambda t: t["limits"].__setitem__(0, {"number": 20, "unit": "count", "period": "month"}), "limits[count per day]")
        self.listed(lambda t: t["limits"].clear(), "no limit of the same unit, currency and period")
        self.passes(lambda t: t["limits"].append({"number": 3, "unit": "count", "period": "each"}))

    def test_approvals_required(self):
        old = table(lambda t: decision(t, "review-payee-change").update(approvals_required=2))
        self.assertEqual(DT.reviews_needed(old, table(lambda t: decision(t, "review-payee-change").update(approvals_required=3))), [])
        self.assertTrue(any("approvals_required: 2 -> 1" in x for x in DT.reviews_needed(old, table())))

    def test_excluded(self):
        self.passes(lambda t: decision(t, "review-payee-change")["excluded"].append("earlier_decider"))
        self.listed(lambda t: decision(t, "review-payee-change")["excluded"].remove("requester"), "decisions[review-payee-change].excluded")

    def test_decision_about(self):
        self.passes(lambda t: decision(t, "review-payee-change")["decision_about"].append("access"))
        self.listed(lambda t: decision(t, "review-payee-change")["decision_about"].remove("money"), "decisions[review-payee-change].decision_about")

    def test_deciders(self):
        old = table(lambda t: decision(t, "review-payee-change")["deciders"].append("payment-checker"))
        self.assertEqual(DT.reviews_needed(old, table()), [])
        self.assertTrue(any("decisions[review-payee-change].deciders" in x for x in DT.reviews_needed(table(), old)))

    def test_deputy_may_and_the_deputy_role(self):
        decide = lambda t: decision(t, "review-payee-change").update(deputy_may="decide")
        self.assertEqual(DT.reviews_needed(table(decide), table()), [])
        self.listed(decide, "decisions[review-payee-change].deputy_may: investigate -> decide")
        self.listed(lambda t: decision(t, "review-payee-change").update(deputy_role="exception-reviewer"), "decisions[review-payee-change].deputy_role")

    def test_waiting_times_cannot_be_ordered_either_way(self):
        for field, a, b in (("no_answer_after_minutes", 480, 240), ("no_answer_after_minutes", 480, 960), ("then_after_minutes", 720, 600), ("then_after_minutes", 720, 900)):
            with self.subTest(field=field, new=b):
                dec = "approve-payment" if field == "no_answer_after_minutes" else "review-payee-change"
                old = table(lambda t, d=dec, f=field, v=a: decision(t, d).update({f: v}))
                lines = DT.reviews_needed(old, table(lambda t, d=dec, f=field, v=b: decision(t, d).update({f: v})))
                self.assertTrue(any(f"{field}: {a} -> {b}" in x for x in lines), lines)

    def test_clock_on_no_answer_record_kind_and_who_decides_then_cannot_be_ordered(self):
        self.listed(lambda t: decision(t, "approve-payment").update(clock="calendar"), "decisions[approve-payment].clock: working -> calendar")
        self.listed(lambda t: decision(t, "approve-payment").update(on_no_answer="decline"), "decisions[approve-payment].on_no_answer: stay_open -> decline")
        self.listed(lambda t: decision(t, "approve-payment").update(record_kind="finance.payment"), "decisions[approve-payment].record_kind")
        self.listed(lambda t: decision(t, "review-payee-change").update(then_decides="board"), "decisions[review-payee-change].then_decides")

    def test_reversible_and_risk(self):
        old = table(lambda t: decision(t, "review-payee-change").update(reversible=True))
        self.assertEqual(DT.reviews_needed(old, table()), [])
        self.listed(lambda t: decision(t, "review-payee-change").update(reversible=True), "reversible: False -> True")
        self.listed(lambda t: decision(t, "review-payee-change").update(risk="ROUTINE_BOUNDED"), "risk: CONSEQUENTIAL -> ROUTINE_BOUNDED")
        old = table(lambda t: decision(t, "review-payee-change").update(risk="ROUTINE_BOUNDED"))
        self.assertEqual(DT.reviews_needed(old, table()), [])

    def test_a_decision_that_is_gone_is_listed_and_a_new_one_is_not(self):
        self.listed(lambda t: t["decisions"].pop(1), "decisions[review-payee-change]: present -> gone")
        self.passes(lambda t: t["decisions"].append(dict(t["decisions"][1], id="another-one")))

    def test_the_numbers_of_the_evidence(self):
        self.passes(lambda t: t["raise_needs"].update(cases_checked=40, difficult_cases_at_least=6, corrections_at_most=1))
        self.listed(lambda t: t["raise_needs"].update(cases_checked=20), "raise_needs.cases_checked: 30 -> 20")
        self.listed(lambda t: t["raise_needs"].update(difficult_cases_at_least=4), "raise_needs.difficult_cases_at_least: 5 -> 4")
        self.listed(lambda t: t["raise_needs"].update(corrections_at_most=3), "raise_needs.corrections_at_most: 2 -> 3")

    def test_the_period_of_the_evidence(self):
        self.passes(lambda t: t["raise_needs"]["over"].update(number=5))
        self.listed(lambda t: t["raise_needs"]["over"].update(number=3), "raise_needs.over.number: 4 -> 3")
        self.listed(lambda t: t["raise_needs"]["over"].update(period="month"), "raise_needs.over.period: week -> month")

    def test_data_class_and_place(self):
        def restricted(t):
            t["data"]["class"] = "restricted"
        self.assertEqual(DT.reviews_needed(table(), table(restricted)), [])
        self.listed(lambda t: t["data"].update(**{"class": "internal"}), "data.class: confidential -> internal")
        self.passes(lambda t: t["data"].update(max_place={"place": "own_machine"}))
        self.listed(lambda t: t["data"].update(max_place={"place": "anywhere"}), "data.max_place.place: region -> anywhere")
        self.listed(lambda t: t["data"]["max_place"].update(region="EU"), "data.max_place.region: UK -> EU")

    def test_on_lowered(self):
        self.listed(lambda t: t["on_lowered"].update(role="finance-deputy"), "on_lowered.role: finance-owner -> finance-deputy")
        self.listed(lambda t: t["on_lowered"].update(work_under_way="finish"), "on_lowered.work_under_way: hold -> finish")

    def test_the_command_exits_three_and_never_says_a_review_took_place(self):
        with tempfile.TemporaryDirectory() as d:
            looser = table(lambda t: (t.update(revision=2), lowering(t, "no_sign_of_life").update(number=7)))
            r = cli("check", written(d, "n.json", looser), "--previous", EXAMPLE)
            self.assertEqual(r.returncode, 3)
            self.assertIn("needs a review by the level owner: lower_when[no_sign_of_life].number: 2 -> 7", r.stdout)
            self.assertIn("this tool does not record that a review took place", r.stdout)
            self.assertNotIn("ok", r.stdout.split())
            stricter = table(lambda t: (t.update(revision=2), lowering(t, "no_sign_of_life").update(number=1)))
            r = cli("check", written(d, "n.json", stricter), "--previous", EXAMPLE)
            self.assertEqual((r.returncode, r.stdout.strip()), (0, "ok"))
            never = table(lambda t: (t.update(revision=2), t["lower_when"].pop(0)))
            r = cli("check", written(d, "n.json", never), "--previous", EXAMPLE)
            self.assertEqual(r.returncode, 1)
            self.assertIn("REFUSED: the condition 'source_unreadable' that lowers a level is gone", r.stdout)

    def test_the_older_file_is_checked_too(self):
        with tempfile.TemporaryDirectory() as d:
            r = cli("check", EXAMPLE, "--previous", written(d, "o.json", table(lambda t: t.update(level="act"))))
            self.assertEqual(r.returncode, 1)
            self.assertIn("REFUSED: previous file: level is 'act'", r.stdout)


class TheCases(unittest.TestCase):
    def test_every_case_file_of_both_examples_runs_and_is_as_expected(self):
        for example, folder in ((EXAMPLE, CASES), (QUOTE, QUOTE.parent / "cases")):
            r = cli("cases", example, folder)
            self.assertEqual(r.returncode, 0, r.stdout)
            self.assertEqual(r.stdout.count("as expected"), len(list(folder.glob("*.json"))))
            self.assertNotIn("DIFFERS", r.stdout)

    def test_every_case_file_states_what_it_expects(self):
        for f in list(CASES.glob("*.json")) + list((QUOTE.parent / "cases").glob("*.json")):
            c = json.loads(f.read_text(encoding="utf-8"))
            self.assertIn("verdict", c["expect"], f.name)
            self.assertLessEqual(set(c["expect"]), set(DT.EXPECT_KEYS), f.name)

    def test_a_case_without_expect_is_refused(self):
        with tempfile.TemporaryDirectory() as d:
            c = json.loads((CASES / "one-of-two.json").read_text(encoding="utf-8"))
            c.pop("expect")
            r = cli("case", EXAMPLE, written(d, "c.json", c))
            self.assertEqual(r.returncode, 1)
            self.assertIn("REFUSED: c.json: a case holds 'expect' with a verdict", r.stdout)
            c["expect"] = {"verdict": "waiting", "colour": "red"}
            self.assertEqual(cli("case", EXAMPLE, written(d, "c.json", c)).returncode, 1)

    def test_a_difference_from_what_the_case_expects_exits_one_and_says_which(self):
        with tempfile.TemporaryDirectory() as d:
            c = json.loads((CASES / "one-of-two.json").read_text(encoding="utf-8"))
            c["expect"] = {"verdict": "met"}
            r = cli("case", EXAMPLE, written(d, "c.json", c))
            self.assertEqual(r.returncode, 1)
            self.assertIn("DIFFERS: expected verdict 'met', got 'waiting'", r.stdout)
            c["expect"] = {"verdict": "waiting"}
            self.assertEqual(cli("case", EXAMPLE, written(d, "c.json", c)).returncode, 0)

    def test_the_folder_command_fails_when_one_case_differs_and_when_the_folder_is_empty(self):
        with tempfile.TemporaryDirectory() as d:
            good = json.loads((CASES / "one-of-two.json").read_text(encoding="utf-8"))
            bad = dict(good, expect={"verdict": "met"})
            written(d, "a.json", good)
            written(d, "b.json", bad)
            r = cli("cases", EXAMPLE, d)
            self.assertEqual(r.returncode, 1)
            self.assertIn("a.json: as expected", r.stdout)
            self.assertIn("b.json: DIFFERS", r.stdout)
        with tempfile.TemporaryDirectory() as d:
            r = cli("cases", EXAMPLE, d)
            self.assertEqual((r.returncode, r.stdout.strip()), (1, "REFUSED: no case files in the folder"))

    def test_a_refused_file_is_not_shown_or_judged(self):
        with tempfile.TemporaryDirectory() as d:
            f = written(d, "t.json", table(lambda t: t.update(level="act")))
            for cmd in (["show", f], ["case", f, CASES / "one-of-two.json"], ["cases", f, CASES]):
                r = cli(*cmd)
                self.assertEqual(r.returncode, 1)
                self.assertIn("REFUSED: level is 'act'", r.stdout)

    def test_the_command_passes_the_examples_and_shows_them(self):
        for f in (EXAMPLE, QUOTE):
            r = cli("check", f)
            self.assertEqual((r.returncode, r.stdout.strip(), r.stderr), (0, "ok", ""))

    def test_the_shown_table_says_what_people_need_to_know_and_fits_one_page(self):
        r = cli("show", EXAMPLE)
        self.assertEqual(r.returncode, 0)
        for text in ("Starts at: off.", "for at most 90 days at a time", "grants nothing", "the tool says which",
                     "A person's approval of a case does not count as a checked case", "only a recommendation to the owner", "(never yes)",
                     "if the source gives no answer: lower it", "keep it and show it", "carries on by hand; work under way: hold",
                     "who may only investigate; after 720 min ask exception-reviewer", "answered in one place, named by the owner of the record (finance.payment-run)",
                     "working clock", "need both: the agent's access and the provider's approval", "never in this file"):
            self.assertIn(text, r.stdout)
        self.assertLessEqual(len(r.stdout.splitlines()), 60)
        self.assertLess(r.stdout.index("if nobody acts: harm"), r.stdout.index("if nobody acts: money"))


class Decisions(unittest.TestCase):
    """What the table says about one case of a decision."""

    def pay(self, t=None, **kw):
        c = {"kind": "decision", "decision": "approve-payment", "prepared_by": [], "prepared_by_agent": True, "agent_side": ["p-owner"], "requested_by": "p-ask",
             "subject": "nobody", "earlier_deciders": [], "minutes_waited": 1, "content": "c1", "answers": []}
        c.update(kw)
        return ran(DT.judge_decision, t or table(), c)

    def payee(self, t=None, **kw):
        c = {"kind": "decision", "decision": "review-payee-change", "prepared_by": [], "prepared_by_agent": True, "requested_by": "p-ask",
             "subject": "nobody", "minutes_waited": 10, "content": "c1", "answers": []}
        c.update(kw)
        return ran(DT.judge_decision, t or table(), c)

    def yes(self, person, role="payment-checker", answer="yes", **kw):
        a = {"person": person, "role": role, "answer": answer, "table_revision": 1, "content": "c1", "given_at": "record_owner"}
        a.update(kw)
        return a

    def two(self, **kw):
        return self.pay(answers=[self.yes("p1"), self.yes("p2", "payment-maker")], **kw)

    def test_two_approvals_from_two_people_in_two_roles_meet_the_table_and_grant_nothing(self):
        r = self.two()
        self.assertEqual(r["verdict"], "met")
        self.assertIn("grants nothing", r["reasons"][-1])

    def test_one_of_two_approvals_is_waiting_and_not_enough(self):
        r = self.pay(answers=[self.yes("p1")])
        self.assertEqual(r["verdict"], "waiting")
        self.assertIn("1 of 2 approvals; each must come from another person in another role", r["reasons"])

    def test_the_preparer_who_tries_to_release_is_refused(self):
        r = self.pay(prepared_by=["p1"], prepared_by_agent=False, answers=[self.yes("p1"), self.yes("p2", "payment-maker")])
        self.assertEqual(r["verdict"], "refused")
        self.assertIn("refused answer: 'p1' is excluded as the preparer", r["reasons"])

    def test_the_requester_the_subject_and_an_earlier_decider_are_excluded(self):
        for relation, kw in (("requester", {"requested_by": "p1"}), ("subject", {"subject": "p1"}), ("earlier_decider", {"earlier_deciders": ["p1"]}),
                             ("agent_side", {"agent_side": ["p1"]})):
            with self.subTest(relation=relation):
                r = self.two(**kw)
                self.assertEqual(r["verdict"], "refused")
                self.assertIn(f"refused answer: 'p1' is excluded as the {relation}", r["reasons"])

    def test_the_requester_who_approves_new_bank_details_alone_as_finance_owner_is_refused(self):
        r = self.payee(requested_by="p1", answers=[self.yes("p1", "finance-owner")])
        self.assertEqual(r["verdict"], "refused")
        self.assertIn("refused answer: 'p1' is excluded as the requester", r["reasons"])

    def test_a_sole_owner_who_owns_the_agent_is_one_approval_when_the_agent_side_is_not_excluded(self):
        self.assertEqual(self.payee(answers=[self.yes("p-owner", "finance-owner")])["verdict"], "met")
        t = table(lambda t: decision(t, "review-payee-change")["excluded"].append("agent_side"))
        r = self.payee(t, agent_side=["p-owner"], answers=[self.yes("p-owner", "finance-owner")])
        self.assertEqual(r["verdict"], "refused")

    def test_each_approval_comes_from_another_person_in_another_role(self):
        self.assertEqual(self.pay(answers=[self.yes("p1"), self.yes("p2")])["verdict"], "waiting")
        self.assertEqual(self.pay(answers=[self.yes("p1"), self.yes("p1", "payment-maker")])["verdict"], "waiting")
        self.assertEqual(self.pay(answers=[self.yes("p1"), self.yes("p2", "payment-maker")])["verdict"], "met")

    # not known holds
    def waiting(self, **kw):
        r = self.two(**kw)
        self.assertEqual(r["verdict"], "waiting", r)
        self.assertTrue(any(x.startswith("not known: ") and "what is not known holds" in x for x in r["reasons"]))
        return r

    def test_two_approvals_without_prepared_by_wait(self):
        r = self.waiting(prepared_by=None, prepared_by_agent=False)
        self.assertIn("not known: who prepared it (prepared_by, and prepared_by_agent: true where an agent did); what is not known holds, so nothing is counted", r["reasons"])
        c = {"kind": "decision", "decision": "approve-payment", "requested_by": "p-ask", "subject": "nobody", "earlier_deciders": [], "content": "c1",
             "answers": [self.yes("p1"), self.yes("p2", "payment-maker")]}
        self.assertEqual(DT.judge_decision(table(), c)["verdict"], "waiting")

    def test_two_approvals_without_requested_by_wait(self):
        r = self.waiting(requested_by=None)
        self.assertTrue(any("who asked for it (requested_by)" in x for x in r["reasons"]))
        self.waiting(requested_by="")

    def test_a_missing_null_or_empty_relation_is_not_known(self):
        for kw in ({"subject": None}, {"subject": ""}, {"earlier_deciders": None}, {"prepared_by": ["p9", ""]}, {"prepared_by": [None]}, {"agent_side": None}, {"agent_side": []}):
            with self.subTest(kw=kw):
                self.waiting(**kw)

    def test_a_relation_that_names_an_agent_is_not_known(self):
        for kw in ({"requested_by": "operator"}, {"subject": "reviewer"}, {"earlier_deciders": ["operator"]}, {"prepared_by": ["operator"], "prepared_by_agent": False},
                   {"agent_side": ["reviewer"]}):
            with self.subTest(kw=kw):
                self.waiting(**kw)

    def test_the_subject_may_be_the_word_nobody_and_earlier_deciders_may_be_empty(self):
        self.assertEqual(self.two(subject="nobody", earlier_deciders=[])["verdict"], "met")
        self.assertEqual(self.two(subject="p-someone")["verdict"], "met")

    def test_an_empty_prepared_by_is_valid_only_when_an_agent_prepared_it(self):
        self.waiting(prepared_by=[], prepared_by_agent=False)
        self.assertEqual(self.two(prepared_by=[], prepared_by_agent=True)["verdict"], "met")

    def test_when_an_agent_prepared_it_the_agent_side_must_be_named(self):
        self.waiting(agent_side=None)
        self.assertEqual(self.two(prepared_by=["p9"], prepared_by_agent=False, agent_side=None)["verdict"], "met")

    def test_what_is_not_excluded_need_not_be_known(self):
        r = self.payee(subject="nobody", answers=[self.yes("p1", "finance-owner")])
        self.assertEqual(r["verdict"], "met")
        t = table(lambda t: decision(t, "approve-payment").update(excluded=["preparer", "agent_side"], approvals_required=2))
        self.assertEqual(self.pay(t, requested_by=None, subject=None, earlier_deciders=None, answers=[self.yes("p1"), self.yes("p2", "payment-maker")])["verdict"], "met")

    def test_a_valid_no_still_ends_it_when_something_is_not_known(self):
        r = self.pay(requested_by=None, answers=[self.yes("p1"), self.yes("p2", "payment-maker", "no")])
        self.assertEqual(r["verdict"], "declined")

    def test_a_valid_no_stands(self):
        r = self.pay(answers=[self.yes("p1"), self.yes("p2"), self.yes("p3", "payment-maker", "no")])
        self.assertEqual(r["verdict"], "declined")

    def test_one_no_closes_the_version_and_changed_content_starts_again(self):
        no = self.pay(answers=[self.yes("p1", "payment-maker", "no")])
        self.assertEqual(no["verdict"], "declined")
        again = self.pay(content="c2", answers=[self.yes("p1", content="c2"), self.yes("p2", "payment-maker", content="c2")])
        self.assertEqual(again["verdict"], "met")

    def test_something_other_than_yes_or_no_is_no_answer(self):
        self.assertEqual(self.pay(answers=[self.yes("p1", answer="probably")])["verdict"], "refused")

    def test_an_agent_or_a_role_that_may_not_decide_is_refused(self):
        r = self.pay(answers=[self.yes("p1", "operator"), self.yes("p2", "finance-owner")])
        self.assertEqual(r["verdict"], "refused")
        self.assertEqual(sum("may not decide this" in x for x in r["reasons"]), 2)

    # blank is not known, and an id has one form
    def test_blank_text_in_a_case_is_not_known_and_never_met(self):
        for blanks in ("", "   ", None):
            with self.subTest(blank=blanks):
                a = [self.yes("p1", content=blanks), self.yes("p2", "payment-maker", content=blanks)]
                r = self.pay(content=blanks, answers=a)
                self.assertEqual(r["verdict"], "refused")
        r = self.pay(content="", answers=[self.yes("p1"), self.yes("p2", "payment-maker")])
        self.assertEqual(r["verdict"], "refused")
        self.assertIn("refused answer: the content in front of it is not known", r["reasons"])

    def test_a_blank_field_of_an_answer_is_refused_whichever_it_is(self):
        for field in ("content", "given_at", "person", "role", "answer", "table_revision"):
            for blanks in ("", "  "):
                with self.subTest(field=field, blank=blanks):
                    r = self.pay(answers=[self.yes("p1"), dict(self.yes("p2", "payment-maker"), **{field: blanks})])
                    self.assertNotEqual(r["verdict"], "met", r)
                    self.assertEqual(self.pay(answers=[self.yes("p1"), self.yes("p2", "payment-maker")])["verdict"], "met")

    def test_a_blank_relation_is_not_known_and_waits(self):
        for kw in ({"requested_by": ""}, {"requested_by": "  "}, {"subject": " "}, {"prepared_by": [" "], "prepared_by_agent": False}):
            with self.subTest(kw=kw):
                self.assertEqual(self.two(**kw)["verdict"], "waiting")

    def test_an_id_has_exactly_one_form_and_is_never_tidied_up(self):
        for bad in ("Person-D", "person-d ", " person-d", "person-d\n", "p\u0435rson-d", "1person", "person_d", "x" * 41, "person d"):
            for field in ("prepared_by", "requested_by", "subject", "earlier_deciders", "agent_side"):
                with self.subTest(bad=bad, field=field):
                    value = [bad] if field in ("prepared_by", "earlier_deciders", "agent_side") else bad
                    kw = {field: value}
                    if field == "prepared_by":
                        kw["prepared_by_agent"] = False
                    r = self.two(**kw)
                    self.assertEqual(r["verdict"], "refused")
                    self.assertTrue(any("is not an id: lower-case letters, digits and hyphens, starting with a letter, at most 40 characters" in x for x in r["reasons"]), r)

    def test_a_preparer_written_with_a_capital_or_a_trailing_space_does_not_slip_past_the_exclusion(self):
        for bad in ("Person-D", "person-d "):
            r = self.pay(prepared_by=[bad], prepared_by_agent=False, answers=[self.yes("person-d"), self.yes("p2", "payment-maker")])
            self.assertEqual(r["verdict"], "refused")
            self.assertNotIn("excluded as the preparer", " ".join(r["reasons"]))
            self.assertIn(f"refused: {bad!r} is not an id", " ".join(r["reasons"]).replace("refused: refused", "refused"))

    def test_a_cyrillic_letter_in_an_id_is_refused(self):
        r = self.two(requested_by="p\u0435rson-d")
        self.assertEqual(r["verdict"], "refused")
        self.assertIn("is not an id", r["reasons"][0])

    def test_the_answering_person_has_the_same_one_form(self):
        r = self.pay(answers=[self.yes("Person-A"), self.yes("p2", "payment-maker")])
        self.assertEqual(r["verdict"], "refused")
        self.assertIn("'Person-A' is not an id", r["reasons"][0])
        for good in ("person-d", "a", "p1", "x" * 40, "a-b-c-1"):
            self.assertEqual(self.pay(answers=[self.yes(good), self.yes("p2", "payment-maker")])["verdict"], "met", good)

    def test_the_id_of_a_role_is_no_person_in_an_answer_and_not_known_in_a_relation(self):
        for role_id in ("payment-maker", "operator", "finance-owner"):
            with self.subTest(role_id=role_id):
                r = self.pay(answers=[self.yes(role_id, "payment-checker"), self.yes("p2", "payment-maker")])
                self.assertEqual(r["verdict"], "refused")
                self.assertTrue(any("role, not a person" in x for x in r["reasons"]), r)
                self.assertEqual(self.two(requested_by=role_id)["verdict"], "waiting")
                self.assertEqual(self.two(earlier_deciders=[role_id])["verdict"], "waiting")

    def test_one_function_decides_who_is_a_person(self):
        roles = {"operator": "agent", "payment-maker": "person"}
        self.assertEqual(DT.person_state("p1", roles), ("ok", "p1"))
        self.assertEqual(DT.person_state("  ", roles), ("blank", None))
        self.assertEqual(DT.person_state("Person-1", roles)[0], "form")
        self.assertEqual(DT.person_state("operator", roles)[0], "role")
        self.assertIn("agent", DT.person_state("operator", roles)[1])
        self.assertEqual(DT.person_state("payment-maker", roles)[0], "role")

    # silence, deputies and the clock
    def test_no_answer_by_the_time_keeps_the_money_on_hold_and_is_never_yes(self):
        r = self.pay(minutes_waited=480, answers=[self.yes("p1")])
        self.assertEqual((r["verdict"], r.get("then")), ("no_answer", "stay_open"))
        self.assertEqual(decision(BASE, "approve-payment")["on_no_answer"], "stay_open")

    def test_a_working_clock_counts_working_minutes_where_they_are_known_and_calendar_ones_where_not(self):
        late = {"minutes_waited": 1000, "working_minutes_waited": 100}
        self.assertEqual(self.pay(**late)["verdict"], "waiting")
        self.assertEqual(self.pay(minutes_waited=1000, working_minutes_waited=None)["verdict"], "no_answer")
        self.assertEqual(self.pay(minutes_waited=1000)["verdict"], "no_answer")
        self.assertEqual(self.pay(minutes_waited=100, working_minutes_waited=480)["verdict"], "no_answer")
        cal = table(lambda t: decision(t, "approve-payment").update(clock="calendar"))
        self.assertEqual(self.pay(cal, minutes_waited=1000, working_minutes_waited=100)["verdict"], "no_answer")

    def deputy(self, t=None, **kw):
        return self.payee(t, minutes_waited=240, **kw)

    def test_the_deputy_is_asked_only_after_the_time(self):
        early = self.payee(minutes_waited=239, answers=[self.yes("p9", "finance-deputy")])
        self.assertEqual(early["verdict"], "refused")
        self.assertIn("refused answer: the role 'finance-deputy' may not decide this", early["reasons"])
        none = self.deputy()
        self.assertEqual((none["verdict"], none["then"]), ("no_answer", "deputy"))
        self.assertIn("still no answer stays open", none["reasons"][-1])

    def test_a_deputy_who_may_only_investigate_never_counts_as_an_approval(self):
        r = self.deputy(answers=[self.yes("p9", "finance-deputy")])
        self.assertNotEqual(r["verdict"], "met")
        self.assertIn("not an approval: the deputy role 'finance-deputy' may only investigate", r["reasons"])

    def test_a_deputy_who_may_decide_counts_and_passes_every_exclusion_of_a_decider(self):
        def alone(t):
            d = decision(t, "review-payee-change")
            d.update(deputy_may="decide")
            d.pop("then_decides"), d.pop("then_after_minutes")
        t = table(alone)
        self.assertEqual(self.deputy(t, answers=[self.yes("p9", "finance-deputy")])["verdict"], "met")
        r = self.deputy(t, subject="p9", answers=[self.yes("p9", "finance-deputy")])
        self.assertIn("refused answer: 'p9' is excluded as the subject", r["reasons"])
        r = self.deputy(t, requested_by="p9", answers=[self.yes("p9", "finance-deputy")])
        self.assertIn("refused answer: 'p9' is excluded as the requester", r["reasons"])

    def test_the_one_asked_then_decides_after_the_time_and_without_them_it_stays_open(self):
        early = self.payee(minutes_waited=719, answers=[self.yes("p8", "exception-reviewer")])
        self.assertIn("refused answer: the role 'exception-reviewer' may not decide this", early["reasons"])
        self.assertEqual(self.payee(minutes_waited=720, answers=[self.yes("p8", "exception-reviewer")])["verdict"], "met")
        none = self.payee(minutes_waited=720)
        self.assertEqual((none["verdict"], none["then"]), ("no_answer", "deputy"))
        self.assertIn("the role 'exception-reviewer' is asked as well; it stays open without their answer; never yes", none["reasons"][-1])

    def test_the_one_asked_then_passes_every_exclusion(self):
        r = self.payee(minutes_waited=720, subject="p8", answers=[self.yes("p8", "exception-reviewer")])
        self.assertIn("refused answer: 'p8' is excluded as the subject", r["reasons"])

    # where and for what an answer counts
    def test_every_decision_is_answered_in_the_one_place_of_the_record_owner(self):
        r = self.pay(answers=[self.yes("p1"), self.yes("p2", "payment-maker", given_at="chat")])
        self.assertEqual(r["verdict"], "refused")
        self.assertTrue(any("answered in exactly one place" in x for x in r["reasons"]))
        gtm = DT.judge_decision(table(base=QUOTE_BASE), {"decision": "send-quote", "content": "q", "answers": [self.yes("p1", "seller", content="q", given_at="chat")]})
        self.assertEqual(gtm["verdict"], "refused")
        gtm = DT.judge_decision(table(base=QUOTE_BASE), {"decision": "send-quote", "content": "q", "answers": [self.yes("p1", "seller", content="q", given_at=None)]})
        self.assertEqual(gtm["verdict"], "refused")

    def test_two_approvals_for_one_content_do_not_release_another(self):
        r = self.pay(content="c2", answers=[self.yes("p1"), self.yes("p2", "payment-maker")])
        self.assertEqual(r["verdict"], "refused")
        self.assertEqual(sum("other content than the one in front of it" in x for x in r["reasons"]), 2)

    def test_approvals_given_before_the_table_changed_do_not_count(self):
        t = table(lambda t: t.update(revision=2))
        r = self.pay(t, answers=[self.yes("p1"), self.yes("p2", "payment-maker")])
        self.assertIn("refused answer: it was given for revision 1 of the table, which is now revision 2", r["reasons"])
        self.assertEqual(self.pay(t, answers=[self.yes("p1", table_revision=2), self.yes("p2", "payment-maker", table_revision=2)])["verdict"], "met")

    def test_an_answer_that_names_neither_revision_nor_content_counts_for_nothing(self):
        a = self.yes("p1")
        a.pop("table_revision")
        b = self.yes("p2", "payment-maker")
        b.pop("content")
        r = self.pay(answers=[a, b])
        self.assertEqual(sum("names the table revision and the content" in x for x in r["reasons"]), 2)
        self.assertEqual(r["verdict"], "refused")

    # the quote example
    def quote(self, **kw):
        c = {"decision": "send-quote", "minutes_waited": 10, "content": "q", "answers": []}
        c.update(kw)
        return DT.judge_decision(table(base=QUOTE_BASE), c)

    def test_the_person_who_asked_the_agent_for_the_draft_sends_it(self):
        self.assertEqual(self.quote(requested_by="p1", answers=[self.yes("p1", "seller", content="q")])["verdict"], "met")

    def test_an_agent_that_tries_to_send_is_refused(self):
        r = self.quote(answers=[self.yes("operator", "operator", content="q")])
        self.assertEqual(r["verdict"], "refused")
        self.assertIn("refused answer: the role 'operator' may not decide this", r["reasons"])

    def test_no_answer_to_a_quote_stays_open(self):
        r = self.quote(minutes_waited=0, working_minutes_waited=480)
        self.assertEqual((r["verdict"], r.get("then")), ("no_answer", "stay_open"))

    def test_the_quote_example_has_no_approval_step_for_the_quote_itself(self):
        self.assertEqual([d["id"] for d in QUOTE_BASE["decisions"]], ["send-quote"])
        self.assertEqual(QUOTE_BASE["decisions"][0]["approvals_required"], 1)
        self.assertEqual((QUOTE_BASE["workflow_id"], QUOTE_BASE["max_level"]), ("gtm.quote-send", "ask"))

    # lowering, levels and data
    def test_not_known_lowers_or_keeps_and_shows_never_passes_quietly(self):
        r = DT.judge_lowering(table(), {"condition": "source_unreadable", "current_level": "ask", "state": "not_known"})
        self.assertEqual((r["verdict"], r["level"]), ("lowered", "prepare"))
        r = DT.judge_lowering(table(), {"condition": "evidence_too_old", "current_level": "ask", "state": "not_known"})
        self.assertEqual((r["verdict"], r["level"]), ("keeps_and_shows", "ask"))
        self.assertIn("shown to 'finance-owner'", r["reasons"][0])

    def test_a_condition_that_did_not_happen_keeps_the_level(self):
        r = DT.judge_lowering(table(), {"condition": "source_unreadable", "current_level": "ask", "state": "not_happened"})
        self.assertEqual((r["verdict"], r["level"]), ("keeps", "ask"))

    def level(self, **kw):
        c = {"kind": "level", "level": "ask", "level_set_on": "2030-04-01", "level_until": "2030-06-30", "today": "2030-06-30"}
        c.update(kw)
        return ran(DT.judge_level, table(), c)

    def test_a_level_lasts_to_its_end_date_and_that_day_still_counts(self):
        self.assertEqual(self.level()["level"], "ask")
        self.assertEqual(self.level(today="2030-04-01")["level"], "ask")
        self.assertEqual(self.level(today="2030-07-01")["level"], "prepare")

    def test_an_end_date_before_the_day_it_was_set_falls_to_prepare(self):
        r = self.level(level_until="2030-03-31")
        self.assertEqual(r["level"], "prepare")
        self.assertIn("is before the day it was set", r["reasons"][0])

    def test_a_level_ends_on_the_earlier_of_its_end_date_and_the_longest_time(self):
        # set on 2030-04-01 with 90 days at most: the last day is 2030-06-30
        far = {"level_set_on": "2030-04-01", "level_until": "2030-12-31"}
        self.assertEqual(self.level(today="2030-06-30", **far)["level"], "ask")
        r = self.level(today="2030-07-01", **far)
        self.assertEqual(r["level"], "prepare")
        self.assertIn("the earlier of 2030-12-31 and 90 days after 2030-04-01", r["reasons"][0])
        near = {"level_set_on": "2030-04-01", "level_until": "2030-05-01"}
        self.assertEqual(self.level(today="2030-05-01", **near)["level"], "ask")
        self.assertEqual(self.level(today="2030-05-02", **near)["level"], "prepare")
        self.assertEqual(self.level(today="2030-05-02", **near)["verdict"], "lowered")

    def test_a_level_counts_only_from_the_day_it_was_set(self):
        r = self.level(level_set_on="2030-04-10", today="2030-04-09", level_until="2030-06-30")
        self.assertEqual((r["verdict"], r["level"]), ("lowered", "prepare"))
        self.assertIn("the level starts on 2030-04-10", r["reasons"][0])
        self.assertEqual(self.level(level_set_on="2030-04-10", today="2030-04-10", level_until="2030-06-30")["level"], "ask")

    def test_a_level_above_the_ceiling_is_cut_to_it_and_says_so(self):
        r = self.level(level="act")
        self.assertEqual((r["verdict"], r["level"]), ("cut", "ask"))
        self.assertIn("'act' is above max_level, so it is cut to 'ask'", r["reasons"][0])
        r = self.level(level="act_and_tell", level_until="2030-01-01")
        self.assertEqual((r["verdict"], r["level"]), ("lowered", "prepare"))
        self.assertIn("cut to 'ask'", r["reasons"][0])
        self.assertEqual(self.level(level="prepare", level_until=None)["verdict"], "keeps")

    def test_the_start_the_end_and_the_ceiling_are_one_function(self):
        self.assertEqual(DT.level_in_force(table(), "act", {"level_set_on": "2030-04-01", "level_until": "2030-06-30", "today": "2030-04-02"})[:3], ("ask", True, False))
        self.assertEqual(DT.level_in_force(table(), "act", {})[:3], ("prepare", True, True))
        self.assertEqual(DT.level_in_force(table(), "ask", {})[:3], ("prepare", False, True))
        self.assertEqual(DT.level_in_force(table(), "ask", {"level_set_on": "2030-04-01", "level_until": "2030-06-30", "today": "2030-07-01"})[:3], ("prepare", False, True))

    def test_a_missing_or_unreadable_date_falls_to_prepare(self):
        for kw in ({"level_until": "soon"}, {"level_until": None}, {"level_set_on": None}, {"level_set_on": "01/04/2030"}, {"today": "yesterday"}, {"today": None},
                   {"level_until": "2030-02-30"}):
            with self.subTest(kw=kw):
                r = self.level(**kw)
                self.assertEqual((r["verdict"], r["level"], r.get("carries_on")), ("lowered", "prepare", "finance-owner"))
                self.assertIn("cannot be read", r["reasons"][0])

    def test_a_level_case_without_any_date_falls_to_prepare(self):
        r = ran(DT.judge_level, table(), {"kind": "level", "level": "ask"})
        self.assertEqual((r["verdict"], r["level"], r.get("carries_on")), ("lowered", "prepare", "finance-owner"))
        self.assertIn("cannot be read", r["reasons"][0])

    def test_a_level_at_or_below_prepare_needs_no_date(self):
        for level in ("off", "prepare"):
            self.assertEqual(self.level(level=level, level_until=None)["level"], level)

    def use(self, **kw):
        c = {"kind": "use", "use": "main_model", "agent_access": True, "record": {"classes": ["confidential"], "place": "region", "region": "UK"}}
        c.update(kw)
        return DT.judge_use(table(), c)

    def test_both_permissions_for_each_kind_of_use(self):
        for use in ("main_model", "replacement_model", "outside_tool"):
            with self.subTest(use=use):
                self.assertEqual(self.use(use=use)["verdict"], "met")
                self.assertEqual(self.use(use=use, agent_access=False)["verdict"], "wait")
                self.assertEqual(self.use(use=use, record={"classes": ["internal"], "place": "region", "region": "UK"})["verdict"], "wait")

    def test_a_use_that_is_not_listed_waits(self):
        self.assertEqual(self.use(use="browser_plugin")["verdict"], "wait")

    def test_approval_for_a_class_covers_the_lower_ones_only(self):
        t = table(lambda t: t["data"].update(**{"class": "internal"}) or t["data"]["parts"].__init__([{"part": "x", "class": "internal"}]))
        c = {"kind": "use", "use": "main_model", "agent_access": True, "record": {"classes": ["confidential"], "place": "region", "region": "UK"}}
        self.assertEqual(DT.judge_use(t, c)["verdict"], "met")
        c["record"]["classes"] = ["public"]
        self.assertEqual(DT.judge_use(t, c)["verdict"], "wait")

    def test_restricted_data_goes_only_where_the_record_names_restricted(self):
        def change(t):
            t["data"]["parts"].append({"part": "credentials", "class": "restricted"})
            t["data"]["class"] = "restricted"
        t = table(change)
        self.assertEqual(DT.problems_of(t), [])
        c = {"kind": "use", "use": "main_model", "agent_access": True, "record": {"classes": ["public", "internal", "confidential"], "place": "region", "region": "UK"}}
        self.assertEqual(DT.judge_use(t, c)["verdict"], "wait")
        c["record"]["classes"].append("restricted")
        self.assertEqual(DT.judge_use(t, c)["verdict"], "met")

    def test_the_providers_place_must_fit_the_places_the_file_allows(self):
        for rec in ({"classes": ["confidential"], "place": "anywhere"}, {"classes": ["confidential"], "place": "region", "region": "EU"}, {"classes": ["confidential"]}):
            with self.subTest(rec=rec):
                self.assertEqual(self.use(record=rec)["verdict"], "wait")
        self.assertEqual(self.use(record={"classes": ["confidential"], "place": "own_machine"})["verdict"], "met")


class TheDepartmentTables(unittest.TestCase):
    """One table for each department: the files agree with the department's playbook and with what the README says about them."""

    tables = sorted(TABLES.glob("*/*.table.json"))
    new = [f for f in tables if f.parent.name not in ("finance", "gtm")]

    def test_there_is_one_table_for_each_of_the_nine_other_departments(self):
        self.assertEqual(sorted(f.parent.name for f in self.new), sorted(set(DT.DEPARTMENTS) - {"finance", "gtm"}))

    def test_each_table_passes_the_check_and_is_in_its_own_departments_folder(self):
        for f in self.tables:
            with self.subTest(table=f.parent.name):
                t = json.loads(f.read_text(encoding="utf-8"))
                self.assertEqual(DT.problems_of(t), [])
                self.assertTrue(t["workflow_id"].startswith(f.parent.name + "."), f)
                self.assertEqual(f.stem, t["workflow_id"].split(".", 1)[1] + ".table")
                self.assertTrue((ROOT / "playbooks" / f.parent.name).is_dir())
                for lang_holder in [t] + t["decisions"]:
                    self.assertEqual(set(lang_holder["title"]), {"en", "pl"})

    def test_each_tables_cases_run_as_expected_and_are_three_to_twelve(self):
        for f in self.new:
            with self.subTest(table=f.parent.name):
                folder = f.parent / "cases"
                r = cli("cases", f, folder)
                self.assertEqual(r.returncode, 0, r.stdout)
                self.assertTrue(3 <= len(list(folder.glob("*.json"))) <= 12)

    def test_each_table_has_a_no_answer_a_refused_and_where_allowed_an_agent_working_alone(self):
        for f in self.new:
            with self.subTest(table=f.parent.name):
                t = json.loads(f.read_text(encoding="utf-8"))
                cases = [json.loads(x.read_text(encoding="utf-8")) for x in (f.parent / "cases").glob("*.json")]
                verdicts = [(c["kind"], c["expect"]["verdict"]) for c in cases]
                self.assertIn(("decision", "no_answer"), verdicts)
                self.assertTrue(any(v == "refused" for _, v in verdicts) or any(v == "waiting" for _, v in verdicts))
                if DT.rank(t["max_level"]) >= DT.rank("act_and_tell"):
                    self.assertIn(("situation", "act_and_tell"), verdicts)

    def test_at_most_two_decisions_and_no_agent_decides_and_nothing_asks_more_than_the_playbook(self):
        for f in self.new:
            with self.subTest(table=f.parent.name):
                t = json.loads(f.read_text(encoding="utf-8"))
                self.assertLessEqual(len(t["decisions"]), 2)
                kinds = {r["id"]: r["kind"] for r in t["roles"]}
                for d in t["decisions"]:
                    self.assertTrue(all(kinds[r] == "person" for r in d["deciders"]))
                    if d["approvals_required"] >= 2:  # two people only for money going out, or where the department's own sheet lists two approvers of one kind
                        self.assertTrue("money" in d["decision_about"] or f.parent.name in ("people-culture", "project-management"), f)
                    # a deputy who may decide only where the department's sheet names one with the same powers
                    self.assertEqual(d["on_no_answer"], "deputy" if f.parent.name == "quality-management" else "stay_open")
                    if d["on_no_answer"] == "deputy":
                        self.assertEqual((d["deputy_may"], d["approvals_required"]), ("decide", 1))

    def test_the_page_says_one_approval_by_any_one_of_them_and_several_from_other_roles(self):
        out = cli("show", EXAMPLE).stdout
        self.assertIn("1 approval, by any one of them", out)
        self.assertIn("2 approvals, each from another person in another role", out)
        self.assertEqual(out.count("each from another person in another role"), 1)

    def test_the_operations_purchase_is_one_approval_and_a_missing_reservation_is_recovered_first(self):
        t = json.loads((TABLES / "operations" / "purchase-request.table.json").read_text(encoding="utf-8"))
        d = t["decisions"][0]
        self.assertEqual((d["deciders"], d["approvals_required"], d["excluded"]), (["ops-owner"], 1, ["preparer", "requester", "subject"]))
        self.assertEqual(next(s for s in t["situations"] if s["when"] == "evidence_missing")["outcome"], "recover_first")
        self.assertEqual(t["title"]["pl"], "Wniosek o zakup: przygotowuje agent, zatwierdza jedna osoba")

    def decision(self, dept, name):
        return json.loads((TABLES / dept / f"{name}.table.json").read_text(encoding="utf-8"))["decisions"][0]

    def test_a_quality_hold_is_consequential_excludes_preparer_and_subject_and_a_conflicted_owner_goes_to_the_deputy(self):
        d = self.decision("quality-management", "hold-request")
        self.assertEqual((d["risk"], d["excluded"], d["deciders"]), ("CONSEQUENTIAL", ["preparer", "subject"], ["quality-owner"]))
        self.assertEqual((d["deputy_role"], d["deputy_may"], d["on_no_answer"]), ("quality-deputy", "decide", "deputy"))

    def vulnerability_problems(self, table):
        """What would let an agent settle a vulnerability: the security owner's decision missing, handed to another, or not asked."""
        kinds = {r["id"]: r["kind"] for r in table["roles"]}
        d = next((x for x in table["decisions"] if x["id"] == "set-disposition"), None)
        found = [] if d and d["deciders"] == ["security-owner"] and kinds.get("security-owner") == "person" else ["set-disposition is not the security owner's"]
        asked = {s["when"]: s.get("decision") for s in table["situations"]}
        if any(asked.get(when) != "set-disposition" for when in ("normal", "first_time_or_changed")) or table["max_level"] != "ask":
            found.append("a vulnerability is not asked")
        return found

    def test_a_vulnerability_disposition_is_the_security_owners_and_never_an_agents(self):
        table = json.loads((TABLES / "code-health" / "vulnerability-disposition.table.json").read_text(encoding="utf-8"))
        self.assertEqual(self.vulnerability_problems(table), [])
        removed = copy.deepcopy(table)
        removed["decisions"] = [d for d in removed["decisions"] if d["id"] != "set-disposition"]
        steward = copy.deepcopy(table)
        steward["decisions"][0]["deciders"] = ["code-steward"]
        agent = copy.deepcopy(table)
        next(r for r in agent["roles"] if r["id"] == "security-owner")["kind"] = "agent"
        for changed in (removed, steward, agent):
            self.assertTrue(self.vulnerability_problems(changed))

    def flash_problems(self, table):
        """What would let a write to a device pass without a person who did not write the change."""
        kinds = {r["id"]: r["kind"] for r in table["roles"]}
        d = table["decisions"][0]
        found = [] if d["deciders"] == ["flash-decider"] and kinds.get("flash-decider") == "person" else ["the decider is not the person"]
        if not {"preparer", "subject"} <= set(d["excluded"]):
            found.append("whoever prepared the form, or the author of the firmware, may approve")
        if table["max_level"] != "ask" or any(s["outcome"] in ("act", "act_and_tell") for s in table["situations"]):
            found.append("an agent may write without asking")
        if (d["risk"], d["reversible"], d["on_no_answer"]) != ("CONSEQUENTIAL", False, "stay_open"):
            found.append("a write is treated as routine")
        return found

    def test_a_write_to_a_device_is_approved_by_a_person_who_did_not_write_it(self):
        table = json.loads((TABLES / "hardware-firmware" / "flash-approval.table.json").read_text(encoding="utf-8"))
        self.assertEqual(self.flash_problems(table), [])
        for change in (lambda t: t["decisions"][0].update(deciders=["hardware-lead"]), lambda t: t["decisions"][0].update(excluded=[]),
                       lambda t: t["decisions"][0].update(excluded=["preparer"]), lambda t: t["decisions"][0].update(excluded=["subject"]),
                       lambda t: t.update(max_level="act_and_tell"), lambda t: t["decisions"][0].update(reversible=True)):
            changed = copy.deepcopy(table)
            change(changed)
            self.assertTrue(self.flash_problems(changed))

    def test_legal_confirmation_is_the_qualified_owners_and_not_the_legal_owners(self):
        d = self.decision("legal-compliance", "law-change-watch")
        self.assertEqual((d["deciders"], d["approvals_required"], d["excluded"]), (["qualified-owner"], 1, ["subject"]))

    def test_a_changed_training_plan_needs_the_content_owner_and_the_people_owner_and_the_due_list_is_the_agents(self):
        t = json.loads((TABLES / "people-culture" / "training-due-list.table.json").read_text(encoding="utf-8"))
        d = t["decisions"][0]
        self.assertEqual((d["deciders"], d["approvals_required"]), (["content-owner", "people-owner"], 2))
        self.assertEqual(next(s for s in t["situations"] if s["when"] == "normal")["outcome"], "act_and_tell")
        self.assertEqual(next(s for s in t["situations"] if s["when"] == "first_time_or_changed")["decision"], d["id"])

    def test_a_change_of_order_beyond_baseline_and_tolerance_needs_the_executive_owner_and_the_domain_owner_not_the_pm_owner(self):
        t = json.loads((TABLES / "project-management" / "weekly-status.table.json").read_text(encoding="utf-8"))
        d = t["decisions"][0]
        self.assertEqual((d["deciders"], d["approvals_required"]), (["executive-owner", "domain-owner"], 2))
        self.assertEqual(next(s for s in t["situations"] if s["when"] == "normal")["outcome"], "act_and_tell")
        self.assertEqual(next(s for s in t["situations"] if s["when"] == "evidence_missing")["outcome"], "recover_first")

    def test_the_readme_says_once_that_a_table_needs_a_blueprint_that_gives_the_access(self):
        readme = (TABLES / "README.md").read_text(encoding="utf-8")
        self.assertEqual(readme.count("The agent can do it only when its own Blueprint gives it that access"), 1)

    def test_each_table_that_works_alone_has_only_reversible_decisions(self):
        for f in self.new:
            t = json.loads(f.read_text(encoding="utf-8"))
            if DT.rank(t["max_level"]) >= DT.rank("act_and_tell"):
                self.assertTrue(all(d["reversible"] for d in t["decisions"]), f)

    def test_the_readme_names_the_core_rules_of_each_table_and_the_playbook_has_them(self):
        readme = (TABLES / "README.md").read_text(encoding="utf-8")
        rows = {m.group(1): m.group(2) for m in re.finditer(r"^\| `([a-z-]+/[a-z-]+)` \|.*\| Core rules ([0-9, and]+) \|$", readme, re.M)}
        self.assertEqual(sorted(rows), sorted(f"{f.parent.name}/{f.name[:-len('.table.json')]}" for f in self.new))
        for key, numbers in rows.items():
            rules = (ROOT / "playbooks" / key.split("/")[0] / "CORE_RULES.md").read_text(encoding="utf-8")
            for n in re.findall(r"[0-9]+", numbers):
                self.assertIn(f"**{n}.**", rules, f"{key}: core rule {n}")

    def test_the_best_level_in_the_readme_is_the_tables_max_level(self):
        readme = (TABLES / "README.md").read_text(encoding="utf-8")
        for f in self.new:
            t = json.loads(f.read_text(encoding="utf-8"))
            key = f"{f.parent.name}/{f.name[:-len('.table.json')]}"
            row = next(x for x in readme.splitlines() if x.startswith(f"| `{key}`"))
            self.assertIn(f"| {t['max_level']} |", row)

    DAYS = {"level_set_on": "2030-04-01", "level_until": "2030-06-30", "today": "2030-05-01"}

    def test_a_situation_is_capped_by_the_level(self):
        t = json.loads((TABLES / "people-culture" / "training-due-list.table.json").read_text(encoding="utf-8"))
        r = lambda when, level: DT.judge_situation(t, {"when": when, "level": level, **self.DAYS})
        self.assertEqual(r("normal", "act_and_tell")["verdict"], "act_and_tell")
        self.assertEqual(r("normal", "ask")["verdict"], "prepare")
        self.assertEqual(r("normal", "prepare")["verdict"], "prepare")
        self.assertEqual(r("normal", "off")["verdict"], "off")
        self.assertEqual(r("evidence_old", "prepare")["verdict"], "recover_first")
        self.assertEqual((r("first_time_or_changed", "ask")["verdict"], r("first_time_or_changed", "ask")["decision"]), ("ask", "approve-training-plan"))
        self.assertEqual(r("first_time_or_changed", "prepare")["verdict"], "prepare")

    def test_a_situation_uses_the_same_effective_level_as_a_level_case(self):
        """The level a situation is judged at is the level in force, with its dates: no dates, a day before the start or after the end is prepare, as in a level case."""
        for f in sorted(TABLES.glob("*/*.table.json")):
            t = json.loads(f.read_text(encoding="utf-8"))
            if t["max_level"] != "act_and_tell":
                continue
            lvl = "act_and_tell"
            for days, level_verdict in (({}, "lowered"), ({"today": "2030-05-01"}, "lowered"), ({**self.DAYS, "today": "2030-03-31"}, "lowered"),
                                        ({**self.DAYS, "today": "2030-07-01"}, "lowered"), (self.DAYS, "keeps")):
                lev = DT.judge_level(t, {"level": lvl, **days})
                sit = DT.judge_situation(t, {"when": "normal", "level": lvl, **days})
                self.assertEqual(lev["verdict"], level_verdict, f.name)
                self.assertEqual(sit["verdict"], "prepare" if level_verdict == "lowered" else "act_and_tell", f"{f.name} {days}")

    def test_a_situation_above_the_tables_max_level_is_cut_and_an_unknown_one_is_refused(self):
        t = json.loads((TABLES / "people-culture" / "training-due-list.table.json").read_text(encoding="utf-8"))
        r = DT.judge_situation(t, {"when": "normal", "level": "act", **self.DAYS})  # a level above the ceiling is cut to it, never refused and never above it
        self.assertEqual(r["verdict"], "act_and_tell")
        self.assertIn("'act' is above max_level, so it is cut to 'act_and_tell'", r["reasons"][0])
        self.assertEqual(DT.judge_situation(table(base=json.loads((TABLES / "customer-experience" / "reply-to-customer.table.json").read_text(encoding="utf-8"))),
                                            {"when": "normal", "level": "act", **self.DAYS})["verdict"], "ask")
        self.assertEqual(DT.judge_situation(t, {"when": "weather", "level": "ask", **self.DAYS})["verdict"], "refused")
        self.assertEqual(DT.judge_situation(t, {"when": "normal", "level": "sudo", **self.DAYS})["verdict"], "refused")


class WithThePeople(unittest.TestCase):
    """The business's own mapping of roles to people is never put in a repository; the examples use invented ids."""

    def people(self, mapping, t=None):
        with tempfile.TemporaryDirectory() as d:
            f = written(d, "p.json", mapping)
            tf = written(d, "t.json", t or table())
            r = cli("check", tf, "--people", f)
            return r.returncode, r.stdout

    def mapping(self, **roles):
        m = {"roles": {"finance-owner": ["person-a"], "finance-deputy": ["person-b"], "exception-reviewer": ["person-e"], "payment-maker": ["person-c", "person-d"],
                       "payment-checker": ["person-d", "person-b"]}}
        m["roles"].update(roles)
        return m

    def test_the_good_example_passes_without_a_warning_and_the_small_business_is_refused(self):
        r = cli("check", EXAMPLE, "--people", PEOPLE / "people-good.json")
        self.assertEqual((r.returncode, r.stdout.strip()), (0, "ok"))
        r = cli("check", EXAMPLE, "--people", PEOPLE / "people-small-business.json")
        self.assertEqual(r.returncode, 1)
        self.assertIn("REFUSED: approve-payment needs 2 approval(s) from different people in different roles, and nobody can ever decide it with this mapping (with the agent side out)", r.stdout)

    def test_the_examples_use_person_a_to_person_e(self):
        ids = set()
        for f in PEOPLE.glob("*.json"):
            m = json.loads(f.read_text(encoding="utf-8"))
            ids |= {x for v in m["roles"].values() for x in v} | set(m.get("agent_side", []))
        self.assertEqual(ids, {"person-a", "person-b", "person-c", "person-d", "person-e"})

    def test_a_person_role_with_nobody_is_refused(self):
        code, out = self.people(self.mapping(**{"payment-checker": []}))
        self.assertEqual(code, 1)
        self.assertIn("REFUSED: the person role 'payment-checker' has nobody", out)
        m = self.mapping()
        m["roles"].pop("finance-deputy")
        self.assertIn("the person role 'finance-deputy' has nobody", self.people(m)[1])

    def test_an_id_mapped_to_an_agent_role_is_refused(self):
        code, out = self.people(self.mapping(operator=["person-a"]))
        self.assertEqual(code, 1)
        self.assertIn("REFUSED: person-a is mapped to the agent role 'operator'", out)

    def test_the_id_of_a_role_is_no_person_in_the_people_file(self):
        """The same rule as for the person of an answer: what cannot sign in a case is not counted as somebody who can."""
        for ids in (["operator"], ["operator", "person-c"], ["payment-checker"]):
            with self.subTest(ids=ids):
                code, out = self.people(self.mapping(**{"payment-maker": ids}))
                self.assertEqual(code, 1)
                self.assertIn("role, not a person, in the role 'payment-maker'", out)
        m = self.mapping()
        m["agent_side"] = ["operator"]
        self.assertIn("role, not a person, in agent_side", self.people(m)[1])

    def test_a_role_that_is_not_in_the_table_is_refused(self):
        self.assertIn("REFUSED: the role 'cfo' is not in the table", self.people(self.mapping(cfo=["person-a"]))[1])

    def test_a_decision_that_cannot_get_enough_different_people_is_refused(self):
        code, out = self.people(self.mapping(**{"payment-maker": ["person-c"], "payment-checker": ["person-c"]}))
        self.assertEqual(code, 1)
        self.assertIn("approve-payment needs 2 approval(s) from different people in different roles", out)

    def test_the_same_person_in_two_roles_cannot_give_two_approvals(self):
        code, out = self.people(self.mapping(**{"payment-maker": ["person-d"], "payment-checker": ["person-d"]}))
        self.assertEqual(code, 1)

    def test_the_agent_side_is_taken_out_where_it_is_excluded(self):
        m = self.mapping(**{"payment-maker": ["person-c"], "payment-checker": ["person-a"]})
        self.assertEqual(self.people(m)[0], 0)
        m["agent_side"] = ["person-a"]
        code, out = self.people(m)
        self.assertEqual(code, 1)
        self.assertIn("(with the agent side out)", out)

    def test_a_sole_owner_who_owns_the_agent_cannot_be_the_only_approver_where_the_agent_side_is_excluded(self):
        t = table(lambda t: decision(t, "review-payee-change")["excluded"].append("agent_side"))
        m = {"roles": {"finance-owner": ["person-a"], "finance-deputy": ["person-a"], "exception-reviewer": ["person-a"], "payment-maker": ["person-a", "person-b"],
                       "payment-checker": ["person-b", "person-c"]}, "agent_side": ["person-a"]}
        code, out = self.people(m, t)
        self.assertEqual(code, 1)
        self.assertIn("review-payee-change needs 1 approval(s)", out)
        m["roles"]["finance-owner"] = ["person-a", "person-e"]
        self.assertEqual(self.people(m, t)[0], 0)

    def test_it_warns_by_name_of_the_decision_when_one_person_out_makes_it_impossible_and_exits_zero(self):
        code, out = self.people(self.mapping(**{"payment-checker": ["person-d"]}))
        self.assertEqual(code, 0)
        self.assertIn("WARNING: with person person-a excluded, the first decider of review-payee-change isn't available; exception-reviewer is asked next, after 720 minutes", out)
        self.assertIn("WARNING: with person person-d excluded, approve-payment can't be decided", out)
        self.assertTrue(out.rstrip().endswith("ok"))

    def test_nobody_can_ever_decide_is_a_warning_when_one_person_is_out_and_a_refusal_when_the_mapping_itself_has_nobody(self):
        code, out = self.people(self.mapping(**{"exception-reviewer": ["person-a"], "finance-deputy": ["person-a"]}))
        self.assertEqual(code, 0)
        self.assertIn("WARNING: with person person-a excluded, review-payee-change can't be decided", out)
        m = self.mapping(**{"finance-owner": ["person-a"], "exception-reviewer": ["person-a"]})
        m["agent_side"] = ["person-a"]
        code, out = self.people(m, table(lambda t: decision(t, "review-payee-change")["excluded"].append("agent_side")))
        self.assertEqual(code, 1)
        self.assertIn("review-payee-change needs 1 approval(s) from different people in different roles, and nobody can ever decide it with this mapping (with the agent side out)", out)

    def test_the_first_decider_who_is_not_available_names_who_is_asked_next_and_when(self):
        def deputy_decides(t):
            d = decision(t, "review-payee-change")
            d.update(deputy_may="decide")
            d.pop("then_decides"), d.pop("then_after_minutes")
        m = self.mapping(**{"finance-owner": ["person-a"], "finance-deputy": ["person-b"]})
        code, out = self.people(m, table(deputy_decides))
        self.assertEqual(code, 0)
        self.assertIn("WARNING: with person person-a excluded, the first decider of review-payee-change isn't available; finance-deputy is asked next, after 240 minutes", out)

    def test_when_the_agent_side_leaves_the_first_deciders_nobody_the_next_one_asked_is_named_with_its_time(self):
        m = {"roles": {"finance-owner": ["person-a"], "finance-deputy": ["person-b"], "exception-reviewer": ["person-e"], "payment-maker": ["person-c"],
                       "payment-checker": ["person-d"]}, "agent_side": ["person-a"]}
        code, out = self.people(m, table(lambda t: decision(t, "review-payee-change")["excluded"].append("agent_side")))
        self.assertEqual(code, 0)
        self.assertIn("WARNING: the first deciders of review-payee-change can't decide with this mapping (with the agent side out); exception-reviewer is asked next, after 720 minutes", out)

    def test_the_people_check_follows_the_path_the_case_judge_accepts(self):
        def deputy_decides(t):
            d = decision(t, "review-payee-change")
            d.update(deputy_may="decide")
            d.pop("then_decides"), d.pop("then_after_minutes")
        t = table(deputy_decides)
        d = decision(t, "review-payee-change")
        for minutes in (0, 239, 240, 241, 10000):
            with self.subTest(minutes=minutes):
                self.assertEqual(sorted(DT.asked_roles(d, minutes)), sorted(["finance-owner"] + (["finance-deputy"] if minutes >= 240 else [])))
        base = {"decision": "review-payee-change", "prepared_by": [], "prepared_by_agent": True, "requested_by": "p-ask", "subject": "nobody", "content": "c1"}
        ans = [{"person": "p9", "role": "finance-deputy", "answer": "yes", "table_revision": 1, "content": "c1", "given_at": "record_owner"}]
        self.assertEqual(DT.judge_decision(t, dict(base, minutes_waited=239, answers=ans))["verdict"], "refused")
        self.assertEqual(DT.judge_decision(t, dict(base, minutes_waited=240, answers=ans))["verdict"], "met")
        d2 = decision(table(), "review-payee-change")
        self.assertEqual(DT.asked_roles(d2, 240), ["finance-owner", "finance-deputy"])
        self.assertEqual(DT.deciding_roles(d2, 240), ["finance-owner"])
        self.assertEqual(DT.deciding_roles(d2, 720), ["finance-owner", "exception-reviewer"])

    def test_a_decision_that_survives_every_single_exclusion_gets_no_warning(self):
        self.assertNotIn("WARNING", cli("check", EXAMPLE, "--people", PEOPLE / "people-good.json").stdout)

    def test_a_warning_names_only_a_person_that_a_relation_of_the_decisions_own_exclusions_could_take_out(self):
        m = {"roles": {"seller": ["person-a"], "sales-lead": ["person-b"]}, "agent_side": ["person-a"]}
        with tempfile.TemporaryDirectory() as d:
            r = cli("check", QUOTE, "--people", written(d, "p.json", m))
        self.assertEqual((r.returncode, r.stdout.strip()), (0, "ok"))
        code, out = self.people({"roles": {"finance-owner": ["person-a"], "finance-deputy": ["person-b"], "exception-reviewer": ["person-e"],
                                           "payment-maker": ["person-c", "person-d"], "payment-checker": ["person-d", "person-b"]}, "agent_side": ["person-a"]})
        self.assertIn("WARNING: with person person-a excluded, the first decider of review-payee-change isn't available; exception-reviewer is asked next, after 720 minutes", out)

    def test_an_id_of_another_form_in_the_people_file_is_refused_and_not_tidied_up(self):
        for bad in ("Person-A", "person-a ", "p\u0435rson-a", " ", "1abc"):
            for where in ("role", "agent_side"):
                with self.subTest(bad=bad, where=where):
                    m = self.mapping(**({"finance-deputy": [bad]} if where == "role" else {}))
                    if where == "agent_side":
                        m["agent_side"] = [bad]
                    code, out = self.people(m)
                    self.assertEqual(code, 1)
                    self.assertIn("is not an id: lower-case letters, digits and hyphens, starting with a letter, at most 40 characters", out)

    def test_the_people_file_has_a_closed_shape(self):
        for bad in ([], {"roles": []}, {"roles": {"finance-owner": "person-a"}}, {"roles": {}, "who": []}, {"roles": {"finance-owner": [""]}}):
            with self.subTest(bad=bad):
                self.assertEqual(self.people(bad)[0], 1)


class WithTheFinancePlaybook(unittest.TestCase):
    """The department's playbook and the file do not contradict each other (read by table row and column, not by search)."""

    @staticmethod
    def rows(path, header_start):
        lines = (ROOT / path).read_text(encoding="utf-8").splitlines()
        i = next(n for n, x in enumerate(lines) if x.startswith(header_start))
        head = [c.strip() for c in lines[i].strip("|").split("|")]
        out = []
        for x in lines[i + 2:]:
            if not x.startswith("|"):
                break
            out.append(dict(zip(head, [c.strip() for c in x.strip("|").split("|")])))
        return out

    def test_the_playbook_keeps_payment_release_with_people_and_the_file_never_acts_alone(self):
        modes = {r["Operation"]: r["Default candidate mode"] for r in self.rows("playbooks/finance/CONTROL_AND_INTERFACES.md", "| Operation |")}
        key = next(k for k in modes if k.startswith("Payment, beneficiary master"))
        self.assertEqual(modes[key], "HUMAN_EXECUTED only")
        outcomes = {s["outcome"] for s in BASE["situations"]}
        self.assertEqual(outcomes & {"act", "act_and_tell"}, set())
        self.assertLessEqual(DT.rank(BASE["max_level"]), DT.rank("ask"))
        people = {r["id"] for r in BASE["roles"] if r["kind"] == "person"}
        for d in BASE["decisions"]:
            self.assertLessEqual(set(d["deciders"]), people)
            self.assertIn("preparer", d["excluded"])

    def test_the_route_starts_disabled_and_the_file_starts_off(self):
        r04 = next(r for r in self.rows("playbooks/finance/ROUTES.md", "| ID | Route") if r["ID"] == "R04")
        self.assertEqual(r04["Starting mode"], "DISABLED/SHADOW")
        self.assertIn("authorised humans release", r04["Owner"])
        self.assertEqual(BASE["level"], "off")

    def test_the_core_rules_that_the_file_agrees_with_say_what_it_says(self):
        rules = (ROOT / "playbooks/finance/CORE_RULES.md").read_text(encoding="utf-8")
        self.assertIn("Agents may prepare payments and verified payment files, never release money", rules)
        self.assertIn("An approval record is written only by the approver", rules)
        self.assertIn("Standing authenticated mandate", rules)
        agents = {r["id"] for r in BASE["roles"] if r["kind"] == "agent"}
        for d in BASE["decisions"]:
            self.assertEqual(set(d["deciders"]) & agents, set())

    def test_incompatible_duties_are_not_the_same_person_on_one_payment(self):
        text = (ROOT / "playbooks/finance/CONTROL_AND_INTERFACES.md").read_text(encoding="utf-8")
        self.assertIn("Approver, custodian, payment maker, checker and reconciler are incompatible on the same action", text)
        d = decision(BASE, "approve-payment")
        self.assertIn("earlier_decider", d["excluded"])
        self.assertGreaterEqual(d["approvals_required"], 2)

    def test_the_deputy_never_approves_a_payment_and_a_payee_review_is_the_incident_path(self):
        sheet = (ROOT / "blueprint-contract/departments/finance/README.md").read_text(encoding="utf-8")
        self.assertIn("that the deputy does not approve is a rule of ours", sheet)
        self.assertNotIn("deputy_role", decision(BASE, "approve-payment"))
        self.assertEqual(decision(BASE, "review-payee-change")["deputy_role"], "finance-deputy")

    def test_the_roles_exist_in_the_departments_files(self):
        sheet = (ROOT / "blueprint-contract/departments/finance/README.md").read_text(encoding="utf-8")
        for role in ("finance-owner", "finance-deputy"):
            self.assertIn(role, sheet)
        for agent in (r["id"] for r in BASE["roles"] if r["kind"] == "agent"):
            bp = json.loads((ROOT / f"blueprint-contract/departments/finance/finance-{agent}.blueprint.json").read_text(encoding="utf-8"))
            self.assertIn(agent, bp["spec"]["roles"])
            self.assertNotIn("payments.write", bp["spec"]["permissions"]["allow"])
            self.assertFalse(bp["spec"]["permissions"]["externalWrite"])


class SharedDataClasses(unittest.TestCase):
    def test_the_definition_and_the_checker_agree_and_the_council_recipe_points_to_it(self):
        text = (ROOT / "blueprint-contract/building-blocks/DATA_CLASSES.md").read_text(encoding="utf-8")
        for cls in DT.CLASSES:
            self.assertRegex(text, rf"\| {cls.capitalize()} \|[^\n]*`{DT.CEILING[cls]}` \|")
        self.assertLess(text.index("public, internal, confidential, restricted"), text.index("`own_machine`, `region`, `anywhere`"))
        recipe = (ROOT / "recipes/council-session/RECIPE.md").read_text(encoding="utf-8")
        self.assertIn("blueprint-contract/building-blocks/DATA_CLASSES.md", recipe)
        self.assertNotIn("| Data class | May go to |", recipe)
        self.assertNotIn("Restricted: secrets, credentials, personal data, anything under legal hold |", recipe)


if __name__ == "__main__":
    unittest.main()
