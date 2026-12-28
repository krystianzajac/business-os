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
        self.assertIn("1 of 2 approvals; one alone is not enough", r["reasons"])

    def test_no_answer_by_the_time_declines_and_is_never_yes(self):
        code, r = self.run_case("no-answer.json")
        self.assertEqual((r["verdict"], r["then"]), ("no_answer", "decline"))
        self.assertNotEqual(r["verdict"], "met")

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

    def decide(self, **kw):
        c = {"kind": "decision", "decision": "approve-payment", "prepared_by": "p0", "minutes_waited": 1, "answers": []}
        c.update(kw)
        return DT.judge_decision(table(), c)

    def yes(self, person, role="payment-checker"):
        return {"person": person, "role": role, "answer": "yes"}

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
        r = self.decide(answers=[self.yes("p1"), self.yes("p2"), {"person": "p3", "role": "payment-maker", "answer": "no"}])
        self.assertEqual(r["verdict"], "declined")

    def test_something_other_than_yes_or_no_is_no_answer(self):
        r = self.decide(answers=[{"person": "p1", "role": "payment-checker", "answer": "probably"}])
        self.assertEqual(r["verdict"], "refused")

    def test_the_deputy_is_asked_only_after_the_time(self):
        c = {"kind": "decision", "decision": "review-payee-change", "prepared_by": "p0", "answers": [{"person": "p9", "role": "finance-deputy", "answer": "yes"}]}
        early = DT.judge_decision(table(), dict(c, minutes_waited=239))
        late = DT.judge_decision(table(), dict(c, minutes_waited=240))
        self.assertEqual(early["verdict"], "refused")
        self.assertEqual(late["verdict"], "met")
        none = DT.judge_decision(table(), dict(c, minutes_waited=240, answers=[]))
        self.assertEqual((none["verdict"], none["then"]), ("no_answer", "deputy"))
        self.assertIn("still no answer stays open", none["reasons"][-1])

    def test_the_subject_never_decides_their_own_matter(self):
        c = {"kind": "decision", "decision": "review-payee-change", "prepared_by": "p0", "subject": "p1", "minutes_waited": 1,
             "answers": [{"person": "p1", "role": "finance-owner", "answer": "yes"}]}
        self.assertEqual(DT.judge_decision(table(), c)["verdict"], "refused")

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
                     "carries on by hand; work under way: hold", "need both: the agent's access and the provider's approval", "never in this file"):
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
