"""The decision table of a workflow: the format, its checker, and the Finance example.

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
TOOL = Path(os.environ.get("DECISION_TABLE_TOOL", ROOT / "blueprint-contract" / "tools" / "decision_table.py"))
EXAMPLE = ROOT / "blueprint-contract" / "decision-tables" / "finance" / "payment-release.table.json"
CASES = EXAMPLE.parent / "cases"
spec = importlib.util.spec_from_file_location("decision_table_under_test", TOOL)
DT = importlib.util.module_from_spec(spec)
spec.loader.exec_module(DT)
BASE = json.loads(EXAMPLE.read_text(encoding="utf-8"))


def table(change=None):
    t = copy.deepcopy(BASE)
    if change:
        change(t)
    return t


def decision(t, i):
    return next(d for d in t["decisions"] if d["id"] == i)


def lowering(t, name):
    return next(x for x in t["lower_when"] if x["condition"] == name)


class Refusals(unittest.TestCase):
    def refused(self, change, text):
        found = DT.problems_of(table(change))
        self.assertTrue(any(text in p for p in found), f"expected a refusal saying {text!r}, got {found}")

    def test_the_example_passes(self):
        self.assertEqual(DT.problems_of(table()), [])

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

    def test_a_revision_must_be_a_whole_number(self):
        self.refused(lambda t: t.update(revision=0), "revision must be a whole number of 1 or more")
        self.refused(lambda t: t.update(revision=True), "revision must be a whole number of 1 or more")

    # levels
    def test_a_workflow_never_starts_above_off(self):
        self.refused(lambda t: t.update(level="ask"), "every workflow starts at off")

    def test_an_unknown_max_level_is_refused(self):
        self.refused(lambda t: t.update(max_level="autonomous"), "max_level 'autonomous' is not one of")

    def test_an_outcome_above_max_level_is_refused(self):
        self.refused(lambda t: t["situations"][0].update(outcome="act", decision=None) or t["situations"][0].pop("decision"),
                     "outcome 'act' needs level 'act', above max_level 'ask'")

    def test_an_act_and_tell_outcome_needs_that_level(self):
        self.refused(lambda t: (t["situations"][4].update(outcome="act_and_tell"), t["situations"][4].pop("decision")), "outcome 'act_and_tell' needs level 'act_and_tell'")

    def test_a_decision_that_cannot_be_undone_caps_the_level_at_ask(self):
        self.refused(lambda t: t.update(max_level="act_and_tell"), "cannot be undone, so max_level may not be above 'ask'")

    # situations
    def test_each_evidence_problem_means_recover_first(self):
        for when in DT.RECOVER:
            with self.subTest(when=when):
                def change(t, when=when):
                    s = next(x for x in t["situations"] if x["when"] == when)
                    s.update(outcome="ask", decision="approve-payment")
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
            t["situations"][4].update(outcome="act")
            t["situations"][4].pop("decision")
        self.refused(change, "is asked about, never acted on alone")

    # decisions
    def test_roles_are_never_names_or_references(self):
        self.refused(lambda t: t["roles"].append({"id": "person://anna", "kind": "person"}), "is not a role name")
        self.refused(lambda t: t["roles"].append({"id": "Anna Smith", "kind": "person"}), "is not a role name")

    def test_a_role_is_declared_once_with_a_kind(self):
        self.refused(lambda t: t["roles"].append({"id": "operator", "kind": "agent"}), "role 'operator' is declared twice")
        self.refused(lambda t: t["roles"][0].update(kind="robot"), "roles[0].kind 'robot' is not one of")

    def test_an_agent_never_decides(self):
        self.refused(lambda t: decision(t, "approve-payment")["deciders"].append("operator"), "is an agent: only people decide")

    def test_a_decider_must_be_a_declared_role(self):
        self.refused(lambda t: decision(t, "approve-payment")["deciders"].append("cfo"), "'cfo' is not a declared role")

    def test_deciders_are_listed_once_and_not_empty(self):
        self.refused(lambda t: decision(t, "approve-payment").update(deciders=[]), "deciders must list at least one role")
        self.refused(lambda t: decision(t, "approve-payment").update(deciders=["payment-maker", "payment-maker"]), "deciders must list at least one role, each once")

    def test_the_number_of_approvals_is_a_small_whole_number(self):
        self.refused(lambda t: decision(t, "approve-payment").update(approvals_required=0), "approvals_required must be a whole number from 1 to 5")
        self.refused(lambda t: decision(t, "approve-payment").update(approvals_required=6), "approvals_required must be a whole number from 1 to 5")

    def test_there_are_enough_roles_for_the_approvals(self):
        self.refused(lambda t: decision(t, "approve-payment").update(approvals_required=3), "approvals_required is more than the deciders")
        self.refused(lambda t: decision(t, "approve-payment").update(deciders=["payment-maker"]), "approvals_required is more than the deciders")

    def test_an_exclusion_is_from_the_closed_list(self):
        self.refused(lambda t: decision(t, "approve-payment")["excluded"].append("friend_of_preparer"), "excluded 'friend_of_preparer' is not one of")

    def test_a_consequential_decision_excludes_the_preparer(self):
        self.refused(lambda t: decision(t, "approve-payment").update(excluded=["requester"]), "must exclude the preparer")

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

    def test_risk_is_from_the_shared_classes_and_prohibited_is_decided_by_nobody(self):
        self.refused(lambda t: decision(t, "approve-payment").update(risk="T1"), "risk 'T1' is not one of")
        self.refused(lambda t: decision(t, "approve-payment").update(risk="PROHIBITED"), "nobody decides what is prohibited")

    def test_reversible_is_true_or_false(self):
        self.refused(lambda t: decision(t, "approve-payment").update(reversible="maybe"), "reversible must be true or false")

    def test_a_decision_is_given_once(self):
        self.refused(lambda t: t["decisions"].append(copy.deepcopy(t["decisions"][0])), "decision 'approve-payment' is given twice")

    # consequence of silence, where to answer, what a deputy may do, how long a level lasts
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

    def test_each_of_the_four_other_words_forces_the_record_owner(self):
        for word in ("money", "access", "contract", "irreversible"):
            with self.subTest(word=word):
                def change(t, w=word):
                    rev = w != "irreversible"
                    decision(t, "approve-payment").update(decision_about=[w], answer_at="anywhere", reversible=rev, risk="ROUTINE_BOUNDED")
                self.refused(change, "answer_at must be 'record_owner'")
        self.refused(lambda t: decision(t, "approve-payment").update(answer_at="in_chat"), "answer_at 'in_chat' is not one of")

    def test_irreversible_is_in_about_exactly_when_the_decision_cannot_be_undone(self):
        self.refused(lambda t: decision(t, "approve-payment").update(decision_about=["money"]), "reversible is false, so 'irreversible' must be in decision_about")
        self.refused(lambda t: decision(t, "approve-payment").update(reversible=True, risk="ROUTINE_BOUNDED"), "reversible is true, so 'irreversible' must not be in decision_about")

    def test_an_ordinary_reversible_decision_may_be_answered_anywhere(self):
        def change(t):
            decision(t, "approve-payment").update(decision_about=["ordinary"], answer_at="anywhere", reversible=True, risk="ROUTINE_BOUNDED")
        self.assertEqual(DT.problems_of(table(change)), [])

    def test_the_value_is_set_by_the_writer_and_not_read_from_the_title(self):
        def change(t):
            decision(t, "approve-payment").update(title="Pay the supplier invoice in money", decision_about=["ordinary"], answer_at="anywhere", reversible=True, risk="ROUTINE_BOUNDED")
        self.assertEqual(DT.problems_of(table(change)), [])

    def test_a_deputy_may_decide_or_investigate_exactly_when_there_is_a_deputy(self):
        self.refused(lambda t: decision(t, "review-payee-change").pop("deputy_may"), "deputy_may is given exactly when a deputy_role is given")
        self.refused(lambda t: decision(t, "approve-payment").update(deputy_may="decide"), "deputy_may is given exactly when a deputy_role is given")
        self.refused(lambda t: decision(t, "review-payee-change").update(deputy_may="approve"), "deputy_may 'approve' is not one of")
        def decide_alone(t):
            d = decision(t, "review-payee-change")
            d.update(deputy_may="decide")
            d.pop("then_decides"), d.pop("then_after_minutes")
        self.assertEqual(DT.problems_of(table(decide_alone)), [])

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
        self.refused(lambda t: decision(t, "review-payee-change").update(deputy_may="decide"), "given only when the deputy may only investigate")
        self.refused(lambda t: decision(t, "approve-payment").update(then_decides="finance-owner", then_after_minutes=900), "given only when the deputy may only investigate")

    def test_a_level_above_prepare_has_an_end_date(self):
        self.refused(lambda t: t.pop("level_until"), "a level above 'prepare' ('ask') needs an end date")

    def test_the_end_date_is_a_real_day_in_one_spelling(self):
        for bad in ("2031-02-30", "31/12/2031", "2031-12-31T00:00", "20311231", "2031-1-5", 20311231, "", None):
            with self.subTest(bad=bad):
                self.refused(lambda t, b=bad: t.update(level_until=b), "level_until must be a date written as YYYY-MM-DD")

    # limits
    def test_a_limit_has_a_number_a_unit_and_a_period(self):
        self.refused(lambda t: t["limits"][0].update(number=True), "limits[0].number must be a whole number for a count")
        self.refused(lambda t: t["limits"][0].update(number=-1), "limits[0].number must be a whole number for a count")
        self.refused(lambda t: t["limits"][0].update(number=1.5), "limits[0].number must be a whole number for a count")
        self.refused(lambda t: t["limits"][0].update(unit="dollars"), "limits[0].unit 'dollars' is not one of")
        self.refused(lambda t: t["limits"][0].update(period="fortnight"), "limits[0].period 'fortnight' is not one of")
        self.refused(lambda t: t["limits"][0].pop("period"), "limits[0] is missing 'period'")

    def test_an_amount_is_exact_decimal_text(self):
        def ok(t):
            t["limits"].append({"number": "100.50", "unit": "amount", "period": "month"})
        self.assertEqual(DT.problems_of(table(ok)), [])
        for bad in (100, "1e3", "-5", "1,000", "+5", " 5"):
            with self.subTest(bad=bad):
                self.refused(lambda t, b=bad: t["limits"].append({"number": b, "unit": "amount", "period": "day"}), "exact decimal text for an amount")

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

    # free text and code
    def test_a_title_holds_plain_words_only(self):
        self.refused(lambda t: t.update(title="Pay if amount > 10; else ask"), "holds code or condition characters")
        self.refused(lambda t: decision(t, "approve-payment").update(title="Release {amount}"), "holds code or condition characters")
        self.refused(lambda t: t.update(title="x" * 81), "title must be text of 1 to 80 characters")

    def test_no_text_can_carry_a_word_that_raises_a_level(self):
        for word in ("raise the level", "promote to act", "upgrade", "level up", "escalate"):
            with self.subTest(word=word):
                self.refused(lambda t, w=word: t.update(title=f"Pay and {w}"), "holds a word that raises a level")


class NoWayToRaiseALevel(unittest.TestCase):
    """The file has no field and no word with which an agent, a program or a new revision could raise a level."""

    def test_the_only_fields_that_hold_a_level_are_fenced(self):
        self.assertTrue(any("every workflow starts at off" in p for p in DT.problems_of(table(lambda t: t.update(level="prepare")))))
        for name in ("source_unreadable", "evidence_too_old"):
            self.assertTrue(any("lowering never leads up" in p for p in DT.problems_of(table(lambda t, n=name: lowering(t, n).update(falls_to="ask")))))

    def test_a_field_that_could_set_or_raise_a_level_is_unknown_wherever_it_is_put(self):
        names = ("raise_to", "level_up", "restore_level", "auto_raise", "promote", "set_level", "current_level", "min_level", "next_level", "upgrade_to")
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
        self.assertNotIn("level", {k for k in BASE["raise_needs"]})
        for v in BASE["raise_needs"].values():
            self.assertTrue(isinstance(v, (int, bool, dict)) or v == "recommendation_to_owner")

    def test_no_value_of_the_example_holds_such_a_word(self):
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
        self.assertEqual([v for v in values if DT.LEVEL_WORDS.search(v)], [])

    def test_a_new_revision_cannot_raise_a_level(self):
        old = table()
        old["max_level"] = "prepare"
        self.assertTrue(any("max_level rises" in p for p in DT.revision_problems(old, table())))
        old = table(lambda t: t["situations"][0].update(outcome="recover_first"))
        old["situations"][0].pop("decision")
        self.assertTrue(any("situation 'normal' goes from 'recover_first' to 'ask'" in p for p in DT.revision_problems(old, table())))

    def test_a_new_revision_cannot_lower_less(self):
        new = table(lambda t: t["lower_when"].pop(0))
        self.assertTrue(any("'source_unreadable' that lowers a level is gone" in p for p in DT.revision_problems(table(), new)))
        new = table(lambda t: lowering(t, "source_unreadable").update(falls_to="ask") or lowering(t, "access_withdrawn").update(falls_to="prepare"))
        self.assertTrue(any("'access_withdrawn' lowers less than before" in p for p in DT.revision_problems(table(), new)))
        new = table(lambda t: lowering(t, "access_withdrawn").update(if_not_known="keep_and_show"))
        self.assertTrue(any("'access_withdrawn' lowers less than before" in p for p in DT.revision_problems(table(), new)))

    def test_a_revision_keeps_its_id_and_goes_up(self):
        new = table(lambda t: t.update(workflow_id="finance.other"))
        self.assertTrue(any("workflow_id changed" in p for p in DT.revision_problems(table(), new)))
        self.assertTrue(any("revision must be higher" in p for p in DT.revision_problems(table(), table())))
        self.assertEqual(DT.revision_problems(table(), table(lambda t: t.update(revision=2))), [])

    def test_the_command_checks_a_revision_against_the_one_before(self):
        with tempfile.TemporaryDirectory() as d:
            same = Path(d) / "same.json"
            same.write_text(EXAMPLE.read_text(encoding="utf-8"), encoding="utf-8")
            r = subprocess.run([sys.executable, "-I", "-B", str(TOOL), "check", str(same), "--previous", str(EXAMPLE)], capture_output=True, text=True)
            self.assertEqual(r.returncode, 1)
            self.assertIn("REFUSED: revision must be higher than the previous revision", r.stdout)
            nxt = Path(d) / "next.json"
            nxt.write_text(json.dumps(table(lambda t: t.update(revision=2))), encoding="utf-8")
            r = subprocess.run([sys.executable, "-I", "-B", str(TOOL), "check", str(nxt), "--previous", str(EXAMPLE)], capture_output=True, text=True)
            self.assertEqual((r.returncode, r.stdout.strip()), (0, "ok"))

    def test_a_judged_lowering_never_goes_up(self):
        for cur, expect in (("ask", "prepare"), ("prepare", "prepare"), ("off", "off")):
            r = DT.judge_lowering(table(), {"condition": "source_unreadable", "current_level": cur, "state": "happened"})
            self.assertEqual(r["level"], expect)


class TheExample(unittest.TestCase):
    def run_case(self, name, file=EXAMPLE):
        r = subprocess.run([sys.executable, "-I", "-B", str(TOOL), "case", str(file), str(CASES / name)], capture_output=True, text=True)
        return r.returncode, json.loads(r.stdout) if r.stdout.startswith("{") else r.stdout

    def test_the_command_passes_the_example(self):
        r = subprocess.run([sys.executable, "-I", "-B", str(TOOL), "check", str(EXAMPLE)], capture_output=True, text=True)
        self.assertEqual((r.returncode, r.stdout.strip(), r.stderr), (0, "ok", ""))

    def test_the_preparer_who_tries_to_release_is_refused(self):
        code, r = self.run_case("preparer-releases.json")
        self.assertEqual((code, r["verdict"]), (1, "refused"))
        self.assertIn("refused answer: 'person-a' is excluded as the preparer", r["reasons"])

    def test_one_of_two_approvals_is_waiting_and_not_enough(self):
        code, r = self.run_case("one-of-two.json")
        self.assertEqual((code, r["verdict"]), (0, "waiting"))
        self.assertIn("1 of 2 approvals; each must come from another person in another role", r["reasons"])

    def test_no_answer_by_the_time_declines_and_is_never_yes(self):
        code, r = self.run_case("no-answer.json")
        self.assertEqual((r["verdict"], r["then"]), ("no_answer", "stay_open"))
        self.assertNotEqual(r["verdict"], "met")
        self.assertEqual(decision(BASE, "approve-payment")["on_no_answer"], "stay_open")

    def test_two_approvals_from_two_other_people_meet_the_table_and_grant_nothing(self):
        code, r = self.run_case("two-approvals.json")
        self.assertEqual(r["verdict"], "met")
        self.assertIn("grants nothing", r["reasons"][-1])

    def test_a_source_that_cannot_be_read_lowers_the_level_and_names_who_carries_on(self):
        code, r = self.run_case("source-unreadable.json")
        self.assertEqual((r["verdict"], r["level"], r["carries_on"], r["work_under_way"]), ("lowered", "prepare", "finance-owner", "hold"))

    def test_a_replacement_model_not_approved_for_the_class_makes_the_work_wait(self):
        code, r = self.run_case("replacement-model-not-approved.json")
        self.assertEqual((r["verdict"], code), ("wait", 0))
        self.assertIn("the provider of the replacement_model is not approved for 'confidential'", r["reasons"][0])

    def decide(self, t=None, **kw):
        c = {"kind": "decision", "decision": "approve-payment", "prepared_by": "p0", "minutes_waited": 1, "content": "c1", "answers": []}
        c.update(kw)
        return DT.judge_decision(t or table(), c)

    def yes(self, person, role="payment-checker", answer="yes", **kw):
        a = {"person": person, "role": role, "answer": answer, "table_revision": 1, "content": "c1", "given_at": "record_owner"}
        a.update(kw)
        return a

    def test_the_same_person_counts_once(self):
        r = self.decide(answers=[self.yes("p1"), self.yes("p1", "payment-maker")])
        self.assertEqual(r["verdict"], "waiting")

    def test_a_person_who_decided_an_earlier_step_is_excluded(self):
        r = self.decide(earlier_deciders=["p1"], answers=[self.yes("p1"), self.yes("p2")])
        self.assertEqual(r["verdict"], "refused")
        self.assertIn("refused answer: 'p1' is excluded as the earlier_decider", r["reasons"])

    def test_the_requester_is_excluded(self):
        r = self.decide(requested_by="p1", answers=[self.yes("p1"), self.yes("p2")])
        self.assertIn("refused answer: 'p1' is excluded as the requester", r["reasons"])

    def test_an_agent_or_a_role_that_may_not_decide_is_refused(self):
        r = self.decide(answers=[self.yes("p1", "operator"), self.yes("p2", "finance-owner")])
        self.assertEqual(r["verdict"], "refused")
        self.assertEqual(sum("may not decide this" in x for x in r["reasons"]), 2)

    def test_a_valid_no_stands(self):
        r = self.decide(answers=[self.yes("p1"), self.yes("p2"), self.yes("p3", "payment-maker", "no")])
        self.assertEqual(r["verdict"], "declined")

    def test_something_other_than_yes_or_no_is_no_answer(self):
        r = self.decide(answers=[self.yes("p1", answer="probably")])
        self.assertEqual(r["verdict"], "refused")

    def deputy_case(self, **kw):
        c = {"kind": "decision", "decision": "review-payee-change", "prepared_by": "p0", "minutes_waited": 240, "content": "c1",
             "answers": [self.yes("p9", "finance-deputy")]}
        c.update(kw)
        return c

    def test_the_deputy_is_asked_only_after_the_time(self):
        early = DT.judge_decision(table(), self.deputy_case(minutes_waited=239))
        self.assertEqual(early["verdict"], "refused")
        self.assertIn("refused answer: the role 'finance-deputy' may not decide this", early["reasons"])
        none = DT.judge_decision(table(), self.deputy_case(answers=[]))
        self.assertEqual((none["verdict"], none["then"]), ("no_answer", "deputy"))
        self.assertIn("still no answer stays open", none["reasons"][-1])

    def test_a_deputy_who_may_only_investigate_never_counts_as_an_approval(self):
        r = DT.judge_decision(table(), self.deputy_case())
        self.assertNotEqual(r["verdict"], "met")
        self.assertIn("not an approval: the deputy role 'finance-deputy' may only investigate", r["reasons"])
        self.assertTrue(any("0 of 1 approvals" in x for x in r["reasons"]))

    def test_a_deputy_who_may_decide_counts_and_passes_every_exclusion_of_a_decider(self):
        def decide_alone(t):
            d = decision(t, "review-payee-change")
            d.update(deputy_may="decide")
            d.pop("then_decides"), d.pop("then_after_minutes")
        t = table(decide_alone)
        self.assertEqual(DT.judge_decision(t, self.deputy_case())["verdict"], "met")
        r = DT.judge_decision(t, self.deputy_case(subject="p9"))
        self.assertEqual(r["verdict"], "refused")
        self.assertIn("refused answer: 'p9' is excluded as the subject", r["reasons"])
        r = DT.judge_decision(t, self.deputy_case(prepared_by="p9"))
        self.assertIn("refused answer: 'p9' is excluded as the preparer", r["reasons"])

    def test_the_subject_never_decides_their_own_matter(self):
        c = self.deputy_case(subject="p1", minutes_waited=1, answers=[self.yes("p1", "finance-owner")])
        self.assertEqual(DT.judge_decision(table(), c)["verdict"], "refused")

    def test_the_one_asked_then_decides_after_the_time_and_without_them_it_stays_open(self):
        c = self.deputy_case(minutes_waited=719, answers=[self.yes("p8", "exception-reviewer")])
        early = DT.judge_decision(table(), c)
        self.assertEqual(early["verdict"], "refused")
        self.assertIn("refused answer: the role 'exception-reviewer' may not decide this", early["reasons"])
        met = DT.judge_decision(table(), dict(c, minutes_waited=720))
        self.assertEqual(met["verdict"], "met")
        none = DT.judge_decision(table(), dict(c, minutes_waited=720, answers=[]))
        self.assertEqual((none["verdict"], none["then"]), ("no_answer", "deputy"))
        self.assertIn("the role 'exception-reviewer' is asked as well; it stays open without their answer; never yes", none["reasons"][-1])

    def test_the_one_asked_then_passes_every_exclusion(self):
        c = self.deputy_case(minutes_waited=720, subject="p8", answers=[self.yes("p8", "exception-reviewer")])
        r = DT.judge_decision(table(), c)
        self.assertEqual(r["verdict"], "refused")
        self.assertIn("refused answer: 'p8' is excluded as the subject", r["reasons"])

    def test_an_answer_counts_only_where_the_record_owner_gives_it(self):
        r = self.decide(answers=[self.yes("p1"), self.yes("p2", role="payment-maker", given_at="anywhere")])
        self.assertEqual(r["verdict"], "refused")
        self.assertIn("refused answer: this decision counts only when answered in the record owner's own record, not in a message", r["reasons"])
        self.assertEqual(self.decide(answers=[self.yes("p1"), self.yes("p2", role="payment-maker")])["verdict"], "met")

    def test_two_approvals_for_one_content_do_not_release_another(self):
        r = self.decide(content="c2", answers=[self.yes("p1"), self.yes("p2", role="payment-maker")])
        self.assertEqual(r["verdict"], "refused")
        self.assertEqual(sum("other content than the one in front of it" in x for x in r["reasons"]), 2)

    def test_each_approval_comes_from_another_person_in_another_role(self):
        maker, checker = "payment-maker", "payment-checker"
        for answers, want in (
            ([self.yes("p1", role=maker), self.yes("p2", role=maker)], "waiting"),       # two people, one role
            ([self.yes("p1", role=maker), self.yes("p1", role=checker)], "waiting"),     # one person, two roles
            ([self.yes("p1", role=maker), self.yes("p2", role=checker)], "met"),
            ([self.yes("p1", role=maker), self.yes("p1", role=checker), self.yes("p2", role=maker)], "met"),   # p2 as maker, p1 as checker
        ):
            with self.subTest(answers=answers):
                self.assertEqual(self.decide(answers=answers)["verdict"], want)

    def test_one_no_closes_the_version_and_changed_content_starts_again(self):
        no = self.yes("p1", role="payment-maker", answer="no")
        both = [self.yes("p2", role="payment-maker"), self.yes("p3", role="payment-checker")]
        self.assertEqual(self.decide(answers=[no] + both)["verdict"], "declined")
        self.assertEqual(self.decide(content="c2", answers=[no] + [dict(a, content="c2") for a in both])["verdict"], "met")

    def test_approvals_given_before_the_table_changed_do_not_count(self):
        r = self.decide(table(lambda t: t.update(revision=2)), answers=[self.yes("p1"), self.yes("p2", role="payment-maker")])
        self.assertEqual(r["verdict"], "refused")
        self.assertIn("refused answer: it was given for revision 1 of the table, which is now revision 2", r["reasons"])
        self.assertEqual(self.decide(table(lambda t: t.update(revision=2)), answers=[self.yes("p1", table_revision=2), self.yes("p2", role="payment-maker", table_revision=2)])["verdict"], "met")

    def test_an_answer_that_names_neither_revision_nor_content_counts_for_nothing(self):
        a = self.yes("p1")
        a.pop("table_revision")
        b = self.yes("p2")
        b.pop("content")
        r = self.decide(answers=[a, b])
        self.assertEqual(sum("names the table revision and the content" in x for x in r["reasons"]), 2)
        self.assertEqual(r["verdict"], "refused")

    def test_the_command_refuses_approvals_for_other_content_and_for_an_older_table(self):
        code, r = self.run_case("approvals-for-other-content.json")
        self.assertEqual((code, r["verdict"]), (1, "refused"))
        with tempfile.TemporaryDirectory() as d:
            f = Path(d) / "t.json"
            f.write_text(json.dumps(table(lambda t: t.update(revision=2))), encoding="utf-8")
            code, r = self.run_case("two-approvals.json", f)
            self.assertEqual((code, r["verdict"]), (1, "refused"))
            self.assertIn("revision 1 of the table, which is now revision 2", " ".join(r["reasons"]))

    def test_an_expired_level_falls_to_prepare_and_is_never_continued(self):
        code, r = self.run_case("level-expired.json")
        self.assertEqual((code, r["verdict"], r["level"], r["carries_on"]), (0, "lowered", "prepare", "finance-owner"))
        self.assertIn("never continued silently", r["reasons"][0])

    def judge_level(self, **kw):
        c = {"kind": "level", "level": "ask", "level_until": "2030-06-30", "today": "2030-06-30"}
        c.update(kw)
        return DT.judge_level(table(), c)

    def test_a_level_lasts_to_its_end_date_and_not_a_day_longer(self):
        self.assertEqual(self.judge_level()["level"], "ask")
        self.assertEqual(self.judge_level(today="2030-06-29")["level"], "ask")
        self.assertEqual(self.judge_level(today="2030-07-01")["level"], "prepare")

    def test_an_unreadable_end_date_or_today_falls_to_prepare(self):
        for kw in ({"level_until": "soon"}, {"level_until": None}, {"today": "yesterday"}, {"today": None}, {"level_until": "2030-02-30"}):
            with self.subTest(kw=kw):
                r = self.judge_level(**kw)
                self.assertEqual((r["verdict"], r["level"]), ("lowered", "prepare"))
                self.assertIn("cannot be read", r["reasons"][0])

    def test_a_level_at_or_below_prepare_needs_no_date(self):
        for level in ("off", "prepare"):
            self.assertEqual(self.judge_level(level=level, level_until=None)["level"], level)

    def test_the_open_questions_are_sorted_by_what_happens_if_nobody_acts(self):
        r = subprocess.run([sys.executable, "-I", "-B", str(TOOL), "show", str(EXAMPLE)], capture_output=True, text=True)
        self.assertLess(r.stdout.index("if nobody acts: harm"), r.stdout.index("if nobody acts: money"))
        t = table(lambda t: (decision(t, "approve-payment").update(if_nobody_acts="none"), decision(t, "review-payee-change").update(if_nobody_acts="delay")))
        order = [d["id"] for d in sorted(t["decisions"], key=lambda x: DT.NOBODY_ACTS.index(x["if_nobody_acts"]))]
        self.assertEqual(order, ["review-payee-change", "approve-payment"])

    def test_not_known_lowers_or_keeps_and_shows_never_passes_quietly(self):
        r = DT.judge_lowering(table(), {"condition": "source_unreadable", "current_level": "ask", "state": "not_known"})
        self.assertEqual((r["verdict"], r["level"]), ("lowered", "prepare"))
        r = DT.judge_lowering(table(), {"condition": "evidence_too_old", "current_level": "ask", "state": "not_known"})
        self.assertEqual((r["verdict"], r["level"]), ("keeps_and_shows", "ask"))
        self.assertIn("shown to 'finance-owner'", r["reasons"][0])

    def test_a_condition_that_did_not_happen_keeps_the_level(self):
        r = DT.judge_lowering(table(), {"condition": "source_unreadable", "current_level": "ask", "state": "not_happened"})
        self.assertEqual((r["verdict"], r["level"]), ("keeps", "ask"))

    def use(self, **kw):
        c = {"kind": "use", "use": "main_model", "agent_access": True, "record": {"classes": ["confidential"], "place": "region", "region": "UK"}}
        c.update(kw)
        return DT.judge_use(kw.pop("_table", None) or table(), c)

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
        for rec in ({"classes": ["confidential"], "place": "anywhere"}, {"classes": ["confidential"], "place": "region", "region": "EU"},
                    {"classes": ["confidential"]}):
            with self.subTest(rec=rec):
                self.assertEqual(self.use(record=rec)["verdict"], "wait")
        self.assertEqual(self.use(record={"classes": ["confidential"], "place": "own_machine"})["verdict"], "met")

    def test_the_shown_table_says_what_people_need_to_know(self):
        r = subprocess.run([sys.executable, "-I", "-B", str(TOOL), "show", str(EXAMPLE)], capture_output=True, text=True)
        self.assertEqual(r.returncode, 0)
        out = r.stdout
        for text in ("Starts at: off.", "grants nothing", "the tool says which", "A person's approval of a case does not count as a checked case",
                     "only a recommendation to the owner", "(never yes)", "if the source gives no answer: lower it", "keep it and show it",
                     "carries on by hand; work under way: hold", "who may only investigate; after 720 min ask exception-reviewer", "answered in the record owner's own record", "and not beyond 2031-12-31", "need both: the agent's access and the provider's approval", "never in this file"):
            self.assertIn(text, out)
        self.assertLessEqual(len(out.splitlines()), 60, "the table should read as one page")

    def test_a_refused_file_is_not_shown_or_judged(self):
        with tempfile.TemporaryDirectory() as d:
            f = Path(d) / "t.json"
            f.write_text(json.dumps(table(lambda t: t.update(level="act"))), encoding="utf-8")
            for cmd in (["show", str(f)], ["case", str(f), str(CASES / "one-of-two.json")]):
                r = subprocess.run([sys.executable, "-I", "-B", str(TOOL)] + cmd, capture_output=True, text=True)
                self.assertEqual(r.returncode, 1)
                self.assertIn("REFUSED: level is 'act'", r.stdout)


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
