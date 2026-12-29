"""Each check of the decision table program is a safeguard that a named test needs: take it out of a copy, and that test must fail.

Each row is one check, the exact text changed in a copy of the program's folder (it must occur once in all its files together), what it becomes, and the test that has to fail.
A changed copy that is not valid Python proves nothing, so every copy is compiled first. The real program is never touched.
"""
from __future__ import annotations

import os
import shutil
import subprocess
import sys
import tempfile
import unittest
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
FOLDER = ROOT / "blueprint-contract" / "tools" / "decision_table"
TOOL = FOLDER / "decision_table.py"
TESTS = ROOT / "tests"
T = "test_decision_table.py"

SAFEGUARDS = [  # (the check, text in the program, what it becomes, the test that must fail)
    ('unknown fields are refused', 'if k not in required and k not in optional:', 'if False:', 'test_an_unknown_field_is_refused_at_the_top'),
    ('a missing field is refused', '            if k not in v:\n', '            if False:\n', 'test_a_missing_field_is_refused'),
    ('a key given twice is refused', 'if k in out:', 'if False:', 'test_a_key_given_twice_is_refused'),
    ('the schema version', 'if t["schema_version"] != SCHEMA:', 'if False:', 'test_another_schema_version_is_refused'),
    ('a revision is a whole number, no boolean', 'isinstance(v, int) and not isinstance(v, bool) and', 'isinstance(v, int) and', 'test_a_revision_must_be_a_whole_number'),
    ('every workflow starts at off', 'if t["level"] != "off":', 'if False:', 'test_a_workflow_never_starts_above_off'),
    ('a role is a name, never a reference', 'if not isinstance(v, str) or not NAME.fullmatch(v) or len(v) > 40:', 'if False:', 'test_roles_are_never_names_or_references'),
    ('an agent never decides', 'elif roles[role] != "person":', 'elif False:', 'test_an_agent_never_decides'),
    ('the level is owned by a person', 'person(t["level_owner"], "level_owner")', 'pass', 'test_the_level_is_owned_by_a_declared_person'),
    ('the one who carries on is a person', 'person(on["role"], "on_lowered.role")', 'pass', 'test_the_one_who_carries_on_is_a_person_and_the_work_under_way_has_a_fate'),
    ('the number of approvals is bounded', 'if not is_int(x["approvals_required"], 1, 5):', 'if False:', 'test_the_number_of_approvals_is_a_small_whole_number'),
    ('an approval is another person in another role', '    count = approvals(yes)\n', '    count = len(yes)\n', 'test_each_approval_comes_from_another_person_in_another_role'),
    ('one no closes the version', '    if no:\n', '    if False:\n', 'test_one_no_closes_the_version_and_changed_content_starts_again'),
    ('no answer never means yes', 'if isinstance(v, str) and v.lower() in YES_WORDS and path.endswith("on_no_answer"):', 'if False:', 'test_no_answer_never_means_yes'),
    ('a deputy exactly when the deputy is the answer', 'if (x["on_no_answer"] == "deputy") != ("deputy_role" in x):', 'if False:', 'test_a_deputy_role_is_given_exactly_when_the_deputy_is_the_answer'),
    ('prohibited is decided by nobody', 'if x["risk"] == "PROHIBITED":', 'if False:', 'test_risk_is_from_the_shared_classes_and_prohibited_is_decided_by_nobody'),
    ('the preparer is excluded for money, access or two approvals', 'if (any(w in ("money", "access") for w in about) or (is_int(x["approvals_required"]) and x["approvals_required"] >= 2)) and "preparer" not in ex:', 'if False:', 'test_the_preparer_is_excluded_for_money_or_access_or_two_approvals'),
    ('an irreversible decision caps the level', 'if x["reversible"] is False and top_rank > rank("ask"):', 'if False:', 'test_a_decision_that_cannot_be_undone_caps_the_level_at_ask'),
    ('an amount is exact decimal text', 'ok = is_int(x["number"]) if x["unit"] == "count" else isinstance(x["number"], str) and DECIMAL.fullmatch(x["number"])', 'ok = True', 'test_an_amount_is_exact_decimal_text_with_a_currency'),
    ('a situation is given once', 'if s["when"] in seen:', 'if False:', 'test_a_situation_is_given_once_and_the_four_basic_ones_are_there'),
    ('the basic situations are there', 'if need not in seen:', 'if False:', 'test_a_situation_is_given_once_and_the_four_basic_ones_are_there'),
    ('missing, contradictory or old evidence is recover first', 'if s["when"] in RECOVER and s["outcome"] != "recover_first":', 'if False:', 'test_each_evidence_problem_means_recover_first'),
    ('a new or changed party is asked about', 'if s["when"] == "first_time_or_changed" and OUT_RANK[s["outcome"]] > 1:', 'if False:', 'test_a_new_or_changed_party_is_never_acted_on_alone'),
    ('an outcome needs its level', 'if rank(OUT_MIN[s["outcome"]]) > top_rank:', 'if False:', 'test_an_outcome_above_max_level_is_refused'),
    ('ask names a decision', 'if (s["outcome"] == "ask") != ("decision" in s):', 'if False:', 'test_ask_names_a_decision_and_nothing_else_does'),
    ('the decision exists', 'elif "decision" in s and s["decision"] not in decisions:', 'elif False:', 'test_a_decision_that_does_not_exist_is_refused'),
    ('a counted condition has a number and a period', 'if counted != ("number" in x and "period" in x) or (not counted and ("number" in x or "period" in x)):', 'if False:', 'test_a_counted_condition_has_a_number_and_a_period_and_others_have_none'),
    ('a limit condition needs a limit', 'if x["condition"] == "limit_passed" and not lim:', 'if False:', 'test_a_limit_condition_needs_a_limit'),
    ('lowering never leads up', 'and rank(x["falls_to"]) >= top_rank:', 'and False:', 'test_lowering_never_leads_up'),
    ('not known is said', 'if x["if_not_known"] not in NOT_KNOWN:', 'if False:', 'test_not_known_is_never_fine'),
    ('a workflow that works can be lowered', 'if top_rank > 0 and not lw:', 'if False:', 'test_a_workflow_that_can_work_needs_conditions_that_lower_it'),
    ('no serious error open', 'if r["no_serious_error_open"] is not True:', 'if False:', 'test_no_serious_error_may_be_open'),
    ('an approval is not a checked case', 'if r["approval_counts_as_checked"] is not False:', 'if False:', 'test_a_persons_approval_is_not_a_checked_case'),
    ('the result is a recommendation', 'if r["result"] != "recommendation_to_owner":', 'if False:', 'test_the_result_is_only_a_recommendation'),
    ('difficult cases are included', 'if not is_int(r["difficult_cases_at_least"], 1):', 'if False:', 'test_evidence_is_counted_and_difficult_cases_are_included'),
    ('a combination takes the most sensitive class', 'if ranks and CLASSES.index(d["class"]) != max(ranks):', 'if False:', 'test_a_combination_has_the_class_of_its_most_sensitive_part'),
    ('a place is not wider than its class allows', 'PLACES.index(mp["place"]) > PLACES.index(CEILING[d["class"]])', 'False', 'test_a_place_is_not_wider_than_its_class_allows'),
    ('a region has a code', 'if (mp["place"] == "region") != ("region" in mp) or', 'if False or', 'test_a_region_has_a_code_and_nothing_else_does'),
    ('a title is plain words', 'elif CODE_CHARS.search(v):', 'elif False:', 'test_every_language_obeys_the_plain_word_rules'),
    ('no word raises a level', 'elif LEVEL_WORDS.search(v):', 'elif False:', 'test_no_text_in_any_language_can_carry_a_word_that_raises_a_level'),
    ('a revision never raises max_level', 'if rank(new["max_level"]) > rank(old["max_level"]):', 'if False:', 'test_a_new_revision_cannot_raise_a_level'),
    ('a revision never makes an outcome more autonomous', 'if s["when"] in olds and OUT_RANK[s["outcome"]] > OUT_RANK[olds[s["when"]]["outcome"]]:', 'if False:', 'test_a_new_revision_cannot_raise_a_level'),
    ('a revision keeps the id', 'if new.get("workflow_id") != old.get("workflow_id"):', 'if False:', 'test_a_revision_keeps_its_id_and_goes_up'),
    ('a revision goes up', 'and new["revision"] > old["revision"]):', 'and True):', 'test_a_revision_keeps_its_id_and_goes_up'),
    ('the excluded relation', 'for r in d["excluded"] if who in rel[r] and who is not None]', 'for r in d["excluded"] if False]', 'test_the_preparer_who_tries_to_release_is_refused'),
    ('the approvals needed', 'if count >= d["approvals_required"]:', 'if len(yes) >= 1:', 'test_one_of_two_approvals_is_waiting_and_not_enough'),
    ('no answer by the time', '    if waited >= d["no_answer_after_minutes"]:\n        step', '    if False:\n        step', 'test_no_answer_by_the_time_keeps_the_money_on_hold_and_is_never_yes'),
    ('a valid no stands', '    if no:\n', '    if False:\n', 'test_a_valid_no_stands'),
    ('a lowering never goes up', 'new = x["falls_to"] if rank(x["falls_to"]) < rank(cur) else cur', 'new = x["falls_to"]', 'test_a_judged_lowering_never_goes_up'),
    ('not known is shown, never passed quietly', 'if x["if_not_known"] == "keep_and_show":', 'if False:', 'test_not_known_lowers_or_keeps_and_shows_never_passes_quietly'),
    ('the agent needs access', 'if c.get("agent_access") is not True:', 'if False:', 'test_both_permissions_for_each_kind_of_use'),
    ('the provider needs approval for the class', 'if not approved or max(approved) < CLASSES.index(cls):', 'if False:', 'test_both_permissions_for_each_kind_of_use'),
    ('a use is on the list', 'if c.get("use") not in USES:', 'if False:', 'test_a_use_that_is_not_listed_waits'),
    ('restricted needs the record to name it', 'max(approved) < CLASSES.index(cls)', 'max(approved) < 0', 'test_restricted_data_goes_only_where_the_record_names_restricted'),
    ("the provider's place fits", 'or PLACES.index(place) > PLACES.index(mp["place"])', '', 'test_the_providers_place_must_fit_the_places_the_file_allows'),
    ('what happens if nobody acts is said', 'c.one_of(x["if_nobody_acts"], NOBODY_ACTS, f"{p}.if_nobody_acts")', 'pass', 'test_what_happens_if_nobody_acts_is_said_from_the_closed_list'),
    ('what a decision is about is a list', 'if not isinstance(about, list) or not about or len(set(map(str, about))) != len(about):', 'if False:', 'test_what_a_decision_is_about_is_a_list_from_the_closed_list'),
    ('what a decision is about is from the closed list', 'c.one_of(w, ABOUT, f"{p}.decision_about")', 'pass', 'test_what_a_decision_is_about_is_a_list_from_the_closed_list'),
    ('ordinary stands alone', 'if "ordinary" in about and len(about) > 1:', 'if False:', 'test_ordinary_stands_alone'),
    ('irreversible agrees with reversible', 'x["reversible"] == ("irreversible" in about):', 'False:', 'test_irreversible_is_in_decision_about_exactly_when_the_decision_cannot_be_undone'),
    ('a deputy may decide or investigate, exactly when there is a deputy', 'if ("deputy_may" in x) != ("deputy_role" in x):', 'if False:', 'test_a_deputy_may_decide_or_investigate_exactly_when_there_is_a_deputy'),
    ('an investigating deputy names who decides then', 'if "then_decides" not in x or "then_after_minutes" not in x:', 'if False:', 'test_a_deputy_who_may_only_investigate_names_who_decides_then_and_when'),
    ('then comes after the first time', 'x["then_after_minutes"] <= x["no_answer_after_minutes"]', 'False', 'test_a_deputy_who_may_only_investigate_names_who_decides_then_and_when'),
    ('who decides then is not the deputy', 'if x["then_decides"] == x.get("deputy_role"):', 'if False:', 'test_who_decides_then_is_a_declared_person_who_is_neither_the_deputy_nor_a_decider'),
    ('who decides then is not a decider already', 'elif isinstance(x["deciders"], list) and x["then_decides"] in x["deciders"]:', 'elif False:', 'test_who_decides_then_is_a_declared_person_who_is_neither_the_deputy_nor_a_decider'),
    ('then_decides only for an investigating deputy', 'elif "then_decides" in x or "then_after_minutes" in x:', 'elif False:', 'test_then_decides_is_given_only_for_a_deputy_who_may_only_investigate'),
    ('an answer names the revision and the content', 'if blank(a.get("table_revision")) or blank(a.get("content")):', 'if False:', 'test_an_answer_that_names_neither_revision_nor_content_counts_for_nothing'),
    ("an approval is for the table's revision", 'elif a["table_revision"] != t["revision"]:', 'elif False:', 'test_approvals_given_before_the_table_changed_do_not_count'),
    ('an approval is for the content in front of it', 'elif a["content"] != c.get("content"):', 'elif False:', 'test_two_approvals_for_one_content_do_not_release_another'),
    ('a deputy who may only investigate is no approval', 'if not why and role == d.get("deputy_role") and d.get("deputy_may") == "investigate":', 'if False:', 'test_a_deputy_who_may_only_investigate_never_counts_as_an_approval'),
    ('the open questions are sorted by what happens if nobody acts', 'key=lambda x: NOBODY_ACTS.index(x["if_nobody_acts"])', 'key=lambda x: 0', 'test_the_shown_table_says_what_people_need_to_know_and_fits_one_page'),
    ('a title is an object of languages with english', 'if not isinstance(v, dict) or "en" not in v:', 'if False:', 'test_a_title_has_english_and_other_languages_by_code'),
    ('a language is a two-letter code', 'if not LANG.fullmatch(k):', 'if False:', 'test_a_title_has_english_and_other_languages_by_code'),
    ('the first part of the id is a department', 'elif t["workflow_id"].split(".")[0] not in DEPARTMENTS:', 'elif False:', 'test_the_first_part_of_the_id_is_a_department_of_the_playbooks'),
    ('a level above prepare has a longest time', 'if top_rank > rank("prepare") and "level_days_max" not in t:', 'if False:', 'test_a_level_above_prepare_has_a_longest_time_in_days'),
    ('the longest time is 1 to 366 days', 'if "level_days_max" in t and not is_int(t["level_days_max"], 1, 366):', 'if False:', 'test_a_level_above_prepare_has_a_longest_time_in_days'),
    ('an amount needs a currency', 'if x["unit"] == "amount" and not (isinstance(x.get("currency"), str) and CURRENCY.fullmatch(x["currency"])):', 'if False:', 'test_an_amount_without_a_currency_is_refused'),
    ('a count has no currency', 'elif x["unit"] == "count" and "currency" in x:', 'elif False:', 'test_a_count_has_no_currency'),
    ('two approvals need exactly as many deciders', 'elif isinstance(x["deciders"], list) and x["approvals_required"] > 1 and x["approvals_required"] != len(x["deciders"]):', 'elif False:', 'test_two_approvals_need_exactly_two_deciders_one_approval_from_each_role'),
    ('a deputy who may decide is refused with two approvals', 'if x.get("deputy_may") == "decide" and is_int(x["approvals_required"]) and x["approvals_required"] >= 2:', 'if False:', 'test_a_deputy_who_may_decide_is_refused_where_two_approvals_are_needed'),
    ('the agent side is excluded with two approvals', 'if is_int(x["approvals_required"]) and x["approvals_required"] >= 2 and "agent_side" not in ex:', 'if False:', 'test_the_agent_side_is_excluded_where_two_approvals_are_needed_and_allowed_with_one'),
    ('a decision names its record', 'if not isinstance(x["record_kind"], str) or not RECORD_KIND.fullmatch(x["record_kind"]):', 'if False:', 'test_a_decision_names_its_record_in_two_plain_parts'),
    ('a decision has a clock', 'c.one_of(x["clock"], CLOCKS, f"{p}.clock")', 'pass', 'test_both_waiting_times_run_on_a_working_or_a_calendar_clock'),
    ('what is not known holds', '    if unknown:\n        return {"verdict": "waiting"', '    if False:\n        return {"verdict": "waiting"', 'test_two_approvals_without_prepared_by_wait'),
    ('who prepared it must be known', 'if not people(by) or (not by and not agent):', 'if False:', 'test_two_approvals_without_prepared_by_wait'),
    ('an empty prepared_by needs prepared_by_agent', 'if not people(by) or (not by and not agent):', 'if not people(by):', 'test_an_empty_prepared_by_is_valid_only_when_an_agent_prepared_it'),
    ('the agent side must be known when an agent prepared it', 'if c.get("prepared_by_agent") is True and (not people(side) or not side):', 'if False:', 'test_when_an_agent_prepared_it_the_agent_side_must_be_named'),
    ('who asked for it must be known', 'if not person(c.get("requested_by")):', 'if False:', 'test_two_approvals_without_requested_by_wait'),
    ('who the matter is about must be known', 'if not person(sub):', 'if False:', 'test_a_missing_null_or_empty_relation_is_not_known'),
    ('who decided earlier must be known', 'if not people(ed):', 'if False:', 'test_a_missing_null_or_empty_relation_is_not_known'),
    ("an agent's id is not a person", 'return person_state(v, roles)[0] == "ok"', 'return not blank(v)', 'test_a_relation_that_names_an_agent_is_not_known'),
    ('the working clock', 'waited = c.get("working_minutes_waited") if d["clock"] == "working" and c.get("working_minutes_waited") is not None else c.get("minutes_waited", 0)', 'waited = c.get("minutes_waited", 0)', 'test_a_working_clock_counts_working_minutes_where_they_are_known_and_calendar_ones_where_not'),
    ('every decision is answered in one place', 'if blank(a.get("given_at")) or a.get("given_at") != "record_owner":', 'if False:', 'test_every_decision_is_answered_in_the_one_place_of_the_record_owner'),
    ('an end date is not before the day it was set', 'elif end < start:', 'elif False:', 'test_an_end_date_before_the_day_it_was_set_falls_to_prepare'),
    ('an unreadable date falls to prepare', 'if start is None or end is None or today is None:', 'if False:', 'test_a_missing_or_unreadable_date_falls_to_prepare'),
    ('a case states what it expects', 'if not isinstance(e, dict) or "verdict" not in e or any(k not in EXPECT_KEYS for k in e):', 'if False:', 'test_a_case_without_expect_is_refused'),
    ('a difference is found', 'for k in e if r.get(k) != e[k]]', 'for k in e if False]', 'test_a_difference_from_what_the_case_expects_exits_one_and_says_which'),
    ('one difference fails the folder', 'worst = worst or int(bool(diff))', 'worst = worst', 'test_the_folder_command_fails_when_one_case_differs_and_when_the_folder_is_empty'),
    ('an empty folder is refused', '        if not files:', '        if False:', 'test_the_folder_command_fails_when_one_case_differs_and_when_the_folder_is_empty'),
    ('a person role has somebody', 'if k == "person" and not roles.get(r):', 'if False:', 'test_a_person_role_with_nobody_is_refused'),
    ('an id is not mapped to an agent', 'elif kinds[r] == "agent" and ids:', 'elif False:', 'test_an_id_mapped_to_an_agent_role_is_refused'),
    ('a mapped role is in the table', 'if r not in kinds:', 'if False:', 'test_a_role_that_is_not_in_the_table_is_refused'),
    ('the agent side is taken out', 'certain = set(side) if "agent_side" in d["excluded"] else set()', 'certain = set()', 'test_the_agent_side_is_taken_out_where_it_is_excluded'),
    ('one person is one approval', 'for x in pools[i] if x not in used)', 'for x in pools[i])', 'test_the_same_person_in_two_roles_cannot_give_two_approvals'),
    ('a lower falls_to is listed', 'if rank(n["falls_to"]) > rank(x["falls_to"]):', 'if False:', 'test_falls_to'),
    ('a looser if_not_known is listed', 'if x["if_not_known"] == "lower" and n["if_not_known"] != "lower":', 'if False:', 'test_if_not_known'),
    ('a looser number of a condition is listed', 'looser(f"{p}.number", x["number"], n["number"], False)', 'pass', 'test_the_number_of_a_condition'),
    ('another period of a condition is listed', 'if x["period"] != n["period"]:', 'if False:', 'test_the_period_of_a_condition_cannot_be_ordered_either_way'),
    ('a looser limit is listed', 'looser(f"{p}.number", num(x["number"]), num(same[0]["number"]), False)', 'pass', 'test_the_number_of_a_limit'),
    ('a limit of another kind is listed', '        if not same:', '        if False:', 'test_a_limit_of_another_unit_currency_or_period_or_none_cannot_be_ordered'),
    ('fewer approvals are listed', 'looser(f"{p}.approvals_required", x["approvals_required"], n["approvals_required"], True)', 'pass', 'test_approvals_required'),
    ('a lost exclusion is listed', '            if gone:', '            if False:', 'test_excluded'),
    ('more deciders are listed', '        if more:', '        if False:', 'test_deciders'),
    ('another deputy role is listed', 'if x.get("deputy_role") != n.get("deputy_role") and "deputy_role" in x:', 'if False:', 'test_deputy_may_and_the_deputy_role'),
    ('a deputy who may decide is listed', 'if (x.get("deputy_may") == "investigate" and n.get("deputy_may") == "decide") or ("deputy_may" not in x and n.get("deputy_may") == "decide"):', 'if False:', 'test_deputy_may_and_the_deputy_role'),
    ('a change that cannot be ordered is listed', 'for field in ("no_answer_after_minutes", "then_after_minutes", "then_decides", "clock", "on_no_answer", "record_kind"):', 'for field in ():', 'test_waiting_times_cannot_be_ordered_either_way'),
    ('a decision that becomes reversible is listed', 'if x["reversible"] is False and n["reversible"] is True:', 'if False:', 'test_reversible_and_risk'),
    ('a lower risk is listed', 'if RISKS.index(n["risk"]) < RISKS.index(x["risk"]):', 'if False:', 'test_reversible_and_risk'),
    ('a decision that is gone is listed', 'note(p, "present", "gone")', 'pass', 'test_a_decision_that_is_gone_is_listed_and_a_new_one_is_not'),
    ('fewer cases checked are listed', 'looser("raise_needs.cases_checked", a["cases_checked"], b["cases_checked"], True)', 'pass', 'test_the_numbers_of_the_evidence'),
    ('fewer difficult cases are listed', 'looser("raise_needs.difficult_cases_at_least", a["difficult_cases_at_least"], b["difficult_cases_at_least"], True)', 'pass', 'test_the_numbers_of_the_evidence'),
    ('more corrections are listed', 'looser("raise_needs.corrections_at_most", a["corrections_at_most"], b["corrections_at_most"], False)', 'pass', 'test_the_numbers_of_the_evidence'),
    ('a shorter evidence period is listed', 'looser("raise_needs.over.number", a["over"]["number"], b["over"]["number"], True)', 'pass', 'test_the_period_of_the_evidence'),
    ('a lower data class is listed', 'if CLASSES.index(new["data"]["class"]) < CLASSES.index(old["data"]["class"]):', 'if False:', 'test_data_class_and_place'),
    ('a wider place is listed', 'if PLACES.index(np["place"]) > PLACES.index(op["place"]):', 'if False:', 'test_data_class_and_place'),
    ('another region is listed', 'changed("data.max_place.region", op.get("region"), np.get("region"))', 'pass', 'test_data_class_and_place'),
    ('another one who carries on is listed', 'changed(f"on_lowered.{field}", old["on_lowered"][field], new["on_lowered"][field])', 'pass', 'test_on_lowered'),
    ('a longer level is listed', 'looser("level_days_max", old["level_days_max"], new["level_days_max"], False)', 'pass', 'test_level_days_max'),
    ('another level owner is listed', 'changed("level_owner", old["level_owner"], new["level_owner"])', 'pass', 'test_level_owner_cannot_be_ordered'),
    ('another decision of a situation is listed', 'changed(f"situations[{x[\'when\']}].decision", before, after)', 'pass', 'test_a_situation_that_asks_another_decision_cannot_be_ordered'),
    ('the command exits three for a review', '        if reviews:', '        if False:', 'test_the_command_exits_three_and_never_says_a_review_took_place'),
    ('the older file is checked too', 'out = [f"previous file: {p}" for p in problems_of(o)] or revision_problems(o, t)', 'out = revision_problems(o, t)', 'test_the_older_file_is_checked_too'),
    ('a level ends on the earlier of its end date and the longest time', 'last = min(end, start + datetime.timedelta(days=most)) if most is not None else end', 'last = end', 'test_a_level_ends_on_the_earlier_of_its_end_date_and_the_longest_time'),
    ('a level ends after its last day', '        if today <= last:', '        if False:', 'test_a_level_lasts_to_its_end_date_and_that_day_still_counts'),
    ('a warning only where an exclusion could take a person out', '        if not [r for r in d["excluded"] if r != "agent_side" or not side]:', '        if False:', 'test_a_warning_names_only_a_person_that_a_relation_of_the_decisions_own_exclusions_could_take_out'),
    ('a decision with risk CONSEQUENTIAL is never ordinary', 'if "ordinary" in about and x["risk"] == "CONSEQUENTIAL":', 'if False:', 'test_an_ordinary_decision_is_never_consequential'),
    ('an id has one form', 'wrong = [person_state(v, kinds)[1] for v in named if person_state(v, kinds)[0] == "form"]', 'wrong = []', 'test_an_id_has_exactly_one_form_and_is_never_tidied_up'),
    ('an id form is a pattern', 'PERSON_ID = re.compile(r"[a-z][a-z0-9-]{0,39}")', 'PERSON_ID = re.compile(r".*")', 'test_a_cyrillic_letter_in_an_id_is_refused'),
    ('an id in the people file has one form', 'for i in ids if person_state(i, kinds)[0] != "ok"]', 'for i in ids if False]', 'test_an_id_of_another_form_in_the_people_file_is_refused_and_not_tidied_up'),
    ('an id in the agent side has one form', 'for i in side if person_state(i, kinds)[0] != "ok"]', 'for i in side if False]', 'test_an_id_of_another_form_in_the_people_file_is_refused_and_not_tidied_up'),
    ('blank is not known', 'return v is None or (isinstance(v, str) and v.strip() == "")', 'return v is None', 'test_blank_text_in_a_case_is_not_known_and_never_met'),
    ('a blank case content is not known', 'elif blank(c.get("content")):', 'elif False:', 'test_blank_text_in_a_case_is_not_known_and_never_met'),
    ('a situation uses the level in force, with the dates of the level', '    level, cut, lowered, why = level_in_force(t, level, c)\n    if level == "off":', '    level, cut, lowered, why = level, False, False, []\n    if level == "off":', 'test_a_situation_uses_the_same_effective_level_as_a_level_case'),
    ('a situation is capped by the level', 'if rank(OUT_MIN[s["outcome"]]) > rank(level):', 'if False:', 'test_a_situation_is_capped_by_the_level'),
    ('one approval is said as one by any one of them', "'1 approval, by any one of them' if d['approvals_required'] == 1 else", "'1 approval, by any one of them' if False else", 'test_the_page_says_one_approval_by_any_one_of_them_and_several_from_other_roles'),
    ('a blank answerer is not known', '        if state == "blank":', '        if False:', 'test_a_blank_field_of_an_answer_is_refused_whichever_it_is'),
    ('a blank relation is not known', 'return person_state(v, roles)[0] == "ok"', 'return v is not None and v != ""', 'test_a_blank_relation_is_not_known_and_waits'),
    ('the id of a role is no person', '    if v in roles:\n        return "role"', '    if False:\n        return "role"', 'test_the_id_of_a_role_is_no_person_in_an_answer_and_not_known_in_a_relation'),
    ('an answerer that is a role id is refused', '        elif state == "role":', '        elif False:', 'test_the_id_of_a_role_is_no_person_in_an_answer_and_not_known_in_a_relation'),
    ('a level counts only from the day it was set', '    elif today < start:', '    elif False:', 'test_a_level_counts_only_from_the_day_it_was_set'),
    ('the id of a role is no person in the people file', 'for i in ids if person_state(i, kinds)[0] != "ok"]', 'for i in ids if bad_id(i, True)]', 'test_the_id_of_a_role_is_no_person_in_the_people_file'),
    ('a lower ceiling is stricter', '    "max_level",   # higher', '    # higher', 'test_a_lower_ceiling_and_asking_instead_of_acting_pass'),
    ('a level is cut to the ceiling', '    if rank(cur) > rank(t["max_level"]):', '    if False:', 'test_a_level_above_the_ceiling_is_cut_to_it_and_says_so'),
    ('a lowered part class is listed', 'elif CLASSES.index(npart[x["part"]]) < CLASSES.index(x["class"]):', 'elif False:', 'test_a_changed_class_of_one_data_part_and_a_changed_if_nobody_acts_are_listed'),
    ('a looser if_nobody_acts is listed', 'if n is not None and NOBODY_ACTS.index(n["if_nobody_acts"]) > NOBODY_ACTS.index(x["if_nobody_acts"]):', 'if False:', 'test_a_changed_class_of_one_data_part_and_a_changed_if_nobody_acts_are_listed'),
    ('a field nobody thought of is listed', 'if a_new.get(path, "gone") != value:', 'if False:', 'test_a_field_nobody_thought_of_is_listed_when_it_changes'),
    ('a changed role kind is listed', 'changed(f"roles[{x[\'id\']}].kind", x["kind"], nr.get(x["id"], "gone"))', 'pass', 'test_a_looser_value_of_every_field_is_refused_or_listed'),
    ('the deputy is asked after the time', 'if d["on_no_answer"] == "deputy" and minutes >= d["no_answer_after_minutes"]:', 'if False:', 'test_the_people_check_follows_the_path_the_case_judge_accepts'),
    ('the one asked then is asked after the time', 'if "then_decides" in d and minutes >= d["then_after_minutes"]:', 'if False:', 'test_the_people_check_follows_the_path_the_case_judge_accepts'),
    ('a deputy who may only investigate does not decide', 'return [r for r in asked_roles(d, minutes) if not (r == d.get("deputy_role") and d.get("deputy_may") == "investigate")]', 'return asked_roles(d, minutes)', 'test_the_people_check_follows_the_path_the_case_judge_accepts'),
    ('nobody can ever decide is a refusal', '        if when is None:\n            bad.append', '        if False:\n            bad.append', 'test_nobody_can_ever_decide_is_a_warning_when_one_person_is_out_and_a_refusal_when_the_mapping_itself_has_nobody'),
    ('a first decider that is not available is a warning that names who is next', '            elif m > when:', '            elif False:', 'test_the_first_decider_who_is_not_available_names_who_is_asked_next_and_when'),
    ('a mapping whose first deciders cannot decide is a warning', '        if when > 0:', '        if False:', 'test_when_the_agent_side_leaves_the_first_deciders_nobody_the_next_one_asked_is_named_with_its_time'),
    ('a person out who leaves nobody is a warning', '            if m is None:\n                warn.append', '            if False:\n                warn.append', 'test_nobody_can_ever_decide_is_a_warning_when_one_person_is_out_and_a_refusal_when_the_mapping_itself_has_nobody'),
]


def run_test(copy: Path, name: str) -> subprocess.CompletedProcess:
    """One test by its whole name (a shorter name would run a second test too), against the given copy of the program."""
    env = {"PATH": "/usr/bin:/bin", "DECISION_TABLE_TOOL": str(copy / "decision_table.py"), "TMPDIR": os.environ.get("TMPDIR", tempfile.gettempdir())}
    return subprocess.run([sys.executable, "-I", "-B", "-m", "unittest", "discover", "-s", str(TESTS), "-p", T, "-k", "*." + name], capture_output=True, text=True, env=env,
                          timeout=300, cwd=str(TESTS))


class Safeguards(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.tmp = Path(tempfile.mkdtemp(prefix="dt-safeguards-")).resolve()
        cls.addClassCleanup(shutil.rmtree, cls.tmp, True)
        cls.sources = {p.name: p.read_text(encoding="utf-8") for p in sorted(FOLDER.glob("*.py"))}

    def copy_with(self, old, new, n):
        holders = [name for name, text in self.sources.items() if old in text]
        self.assertEqual(sum(text.count(old) for text in self.sources.values()), 1, f"the text to take out must occur once: {old!r}")
        changed = self.sources[holders[0]].replace(old, new)
        try:
            compile(changed, holders[0], "exec")
        except SyntaxError as exc:
            self.fail(f"the changed program is not valid Python ({exc}): {new!r}")
        folder = self.tmp / f"copy-{n}"
        shutil.copytree(FOLDER, folder, ignore=shutil.ignore_patterns("__pycache__"))
        (folder / holders[0]).write_text(changed, encoding="utf-8")
        return folder

    def test_a_change_that_is_not_valid_python_is_no_proof(self):
        with self.assertRaisesRegex(AssertionError, "is not valid Python"):
            self.copy_with('if t["level"] != "off":', "if t[level] != :", "broken")

    def test_every_safeguard_names_a_test_that_exists_and_passes_with_the_check_in(self):
        text = (TESTS / T).read_text(encoding="utf-8")
        for check, old, new, name in SAFEGUARDS:
            with self.subTest(check=check):
                self.assertEqual(text.count(f"def {name}("), 1, f"{T} has no test {name}")
        for name in sorted({row[3] for row in SAFEGUARDS}):
            with self.subTest(test=name):
                done = run_test(FOLDER, name)
                self.assertEqual(done.returncode, 0, done.stdout + done.stderr)
                self.assertIn("Ran 1 test", done.stdout + done.stderr)

    def test_taking_out_each_check_fails_its_test(self):
        for n, (check, old, new, name) in enumerate(SAFEGUARDS):
            with self.subTest(check=check):
                done = run_test(self.copy_with(old, new, n), name)
                self.assertNotEqual(done.returncode, 0, f"with the check '{check}' taken out, {name} still passes:\n{done.stdout}{done.stderr}")
                said = done.stdout + done.stderr
                self.assertIn("Ran 1 test", said, f"{name} did not run")
                self.assertRegex(said, r"FAILED \(failures=[0-9]+\)", f"{name} must fail by its own assertion, not by an error:\n{said}")


if __name__ == "__main__":
    unittest.main()
