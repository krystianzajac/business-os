"""Each check of the figures program is a safeguard that a named test needs: take the check out of a copy of the program, and that test must fail.

A test that still passes with its check removed tests nothing. Each row below is one check, the exact text that is changed in a copy of `figures.py` (it must occur once), and the
test of `test_figures.py` (or `test_figures_rehearsal.py`) that has to fail. The real program is never touched.
"""
from __future__ import annotations

import os
import shutil
import subprocess
import sys
import tempfile
import unittest
from concurrent.futures import ThreadPoolExecutor
from pathlib import Path

from caught import does_not_start, not_proved

ROOT = Path(__file__).resolve().parent.parent
TOOLS = ROOT / "blueprint-contract" / "tools"
TESTS = ROOT / "tests"
F = "test_figures.py"
R = "test_figures_rehearsal.py"
CAF, PAF, CON = "checked_actions.py", "prepare_approval.py", "test_connector.py"
FR = "test_finance_rehearsal.py"
CH = "test_checked_actions.py"
# Every run below is a process of its own with its own folders, so they run side by side. Few at a time, so that a shared machine is not overloaded.
WORKERS = min(4, os.cpu_count() or 1)

SAFEGUARDS = [  # (the check, text in figures.py, what it becomes with the check taken out, the test file, the test that must fail)
    ("a row with no id is an error", 'if not CA.line_text(ident):', "if False:", F, "test_a_row_without_an_id_is_an_error_naming_its_place"),
    ("a doubled row is an error", "elif ident in seen:", "elif False:", F, "test_a_doubled_row_is_an_error_naming_it"),
    ("a row without the field is an error", "    if field not in row:\n        raise Refused(f\"{source}", "    if False:\n        raise Refused(f\"{source}", F,
     "test_a_row_that_leaves_out_the_field_is_an_error_naming_it"),
    ("only a plain decimal is a number", 'DECIMAL = re.compile(r"-?(0|[1-9][0-9]*)(\\.[0-9]+)?", re.ASCII)', 'DECIMAL = re.compile(r".*", re.ASCII)', F,
     "test_a_value_that_is_not_a_plain_decimal_is_an_error_naming_the_row"),
    ("a mixed currency is an error", "    if row[field] != unit:", "    if False:", F, "test_mixed_currency_is_an_error_naming_the_row"),
    ("a row that must be there", 'for m in fig.get("must_include", []) if m not in ids]', 'for m in fig.get("must_include", []) if False]', F,
     "test_a_row_that_must_be_there_and_is_not_is_an_error_naming_it"),
    ("a row that cannot be decided by the filter", "            if have is None:\n                problems.append", "            if False:\n                problems.append", F,
     "test_a_row_without_the_field_of_the_filter_cannot_be_decided_and_is_named"),
    ("the half goes away from zero", "rounding=ROUND_HALF_UP)", "rounding='ROUND_HALF_EVEN')", F, "test_the_half_goes_away_from_zero_not_to_the_even_neighbour"),
    ("a sheet is never overwritten", 'CA.create(control / "sources" / f"{args.id}.json", doc)', '(control / "sources" / f"{args.id}.json").write_text(CA.canon(doc))', F,
     "test_a_sheet_is_never_overwritten"),
    ("the ID is figures or figures and a name", "if not SHEET_ID.fullmatch(args.id) or not CA.line_text(args.item)", "if not CA.line_text(args.item)", F,
     "test_the_id_is_figures_or_figures_and_a_name"),
    ("an hour that does not exist", "if utc.astimezone(zone).replace(tzinfo=None) != naive:", "if False:", F, "test_an_hour_that_does_not_exist_or_happens_twice_is_refused"),
    ("an hour that happens twice", "if first.utcoffset() != naive.replace(tzinfo=zone, fold=1).utcoffset():", "if False:", F,
     "test_an_hour_that_does_not_exist_or_happens_twice_is_refused"),
    ("an age before the instant", "    if now < stamp:", "    if False:", F, "test_an_age_taken_before_the_instant_is_refused"),
    ("one row where one is expected", "    if len(used) != 1:", "    if False:", F, "test_two_rows_where_one_is_expected_are_refused"),
    ("no minimum or maximum of nothing", 'if op != "sum" and not used:', "if False:", F, "test_min_max_score_age_and_deadline_refuse_an_empty_set"),
    ("an unknown input gives no score", "if field not in row or exact(row[field]) is None:", "if field not in row:", F, "test_an_unknown_input_gives_no_score_and_is_not_zero"),
    ("bands rise strictly", "all(exact(a) < exact(b) for a, b in zip(limits, limits[1:]))", "True", F, "test_bands_must_rise_and_end_with_one_that_has_no_limit"),
    ("two figures in one unit", 'or parts[0]["unit"] != parts[1]["unit"]:', ":", F, "test_a_difference_of_two_figures_in_different_units_is_refused"),
    ("no share of zero", "            if b == 0:", "            if False:", F, "test_share_of_thirds_and_a_share_of_nothing"),
    ("the operations are a closed list", "if not (isinstance(op, str) and op in OPS):", "if False:", F, "test_the_operations_are_a_closed_list"),
    ("a key that the operation does not know", 'for key in sorted(set(fig) - need - may - {"name", "op"}):', "for key in []:", F, "test_a_key_that_the_operation_does_not_know_is_refused_and_not_ignored"),
    ("the left-out rows are named", '"left_out": [r["id"] for r in left]', '"left_out": []', F, "test_rows_used_and_rows_left_out_are_both_in_the_sheet_with_the_ids_left_out"),
    ("the draft states exactly the plan's figures", "                raise Refused(*problems)\n        if args.config:", "                pass\n        if args.config:", F,
     "test_a_figure_named_in_the_draft_and_not_in_the_plan_is_refused"),
    ("the draft's lines are well formed", 'if len(found) != 1:\n        raise Refused("the draft has not exactly one line', 'if False:\n        raise Refused("the draft has not exactly one line', F,
     "test_a_draft_without_the_line_or_with_two_is_refused"),
    ("a changed figure is found by working it out again", 'for key in sorted(old.keys() - {"time", "sources"}):', "for key in ():", F,
     "test_a_row_that_changed_under_the_same_revision_is_found_by_working_the_figure_out_again"),
    ("a group figure keeps the rows behind it", 'covers[name] = covers.get(fig["of"], [])', "pass", F, "test_a_group_figure_that_is_an_operand_keeps_the_rows_behind_it"),
    ("a source with no selected row stays in the sheet", "parts = covers.get(target, [])", "parts = [p for p in covers.get(target, []) if p[1]]", F,
     "test_a_source_of_which_no_row_was_selected_stays_with_its_revision_and_its_rows_left_out"),
    ("a sheet edited by hand is damaged", 'ok = doc["revision"] == sheet_revision(body)', "ok = True", F, "test_a_sheet_edited_by_hand_is_damaged"),
    ("a draft that is not the one the sheet was made for", 'if found[1] != doc["draft_sha256"]:', "if False:", F, "test_the_check_refuses_another_draft_and_a_wrong_unit"),
    ("a figure that the draft states differently", "elif lines[e[\"name\"]] != (e[\"value\"], e[\"unit\"]):", "elif False:", F,
     "test_a_wrong_figure_in_the_draft_still_gets_a_sheet_so_the_reviewer_can_say_so_and_the_check_names_it"),
    ("a date's end-of-month rule must be stated", 'if unit in ("months", "years") and fig.get("end_of_month") not in ("clamp", "refuse"):', "if False:", F, "test_the_rule_is_stated_where_months_and_years_are_added_and_nowhere_else"),
    ("a day that does not exist is refused when the plan says so", 'if start.day > last and fig["end_of_month"] == "refuse":', "if False:", F, "test_a_day_that_does_not_exist_is_refused_when_the_plan_says_refuse"),
    ("exactly one unit is added", 'len(add) == 1 and next(iter(add)) in ADD_UNITS', "next(iter(add)) in ADD_UNITS", F, "test_the_rule_is_stated_where_months_and_years_are_added_and_nowhere_else"),
    ("working days need a calendar from the business", '        if "policy" not in fig:', "        if False:", F, "test_working_days_need_a_calendar_of_the_business_with_the_weekend_and_the_list_of_non_working_days"),
    ("the working week stays non-empty", "and len(week) < 7", "and True", F, "test_working_days_need_a_calendar_of_the_business_with_the_weekend_and_the_list_of_non_working_days"),
    ("a calendar is for working days only", '    elif "policy" in fig:', "    elif False:", F, "test_the_rule_is_stated_where_months_and_years_are_added_and_nowhere_else"),
    ("a start date is a plain date", "if not (isinstance(have, str) and PLAIN_DATE.fullmatch(have) and valid_date(have)):", "if False:", F, "test_the_start_date_is_a_plain_date_and_the_sheet_shows_the_rule"),
    ("the payload carries the records that the approval names", 'and isinstance(payload, dict) and payload.get("records") == named):', "):", R, "test_an_approval_edited_by_hand_to_name_the_other_sheet_is_refused_even_with_a_matching_action_hash", CAF),
    ("a record that stands in a slot was made for this draft (service)", 'if doc.get("draft_sha256") != draft_sha256:', "if False:", R, "test_an_approval_edited_by_hand_to_name_the_other_sheet_is_refused_even_with_a_matching_action_hash", CAF),
    ("the form refuses a record that is for another draft or route", "it is not what the program made.\")\n        if problem:\n            problems.append(safe(problem))", "it is not what the program made.\")\n        if False:\n            problems.append(safe(problem))", R, "test_the_approval_of_one_item_with_the_sheet_of_the_other_is_refused_at_the_form_and_at_the_act", PAF),
    ("an approval names exactly the route's slots", 'if not (isinstance(named, dict) and set(named) == set(route["records"])', "if not (isinstance(named, dict)", R, "test_an_approval_without_the_record_or_with_a_name_that_is_not_a_sheet_is_refused", CAF),
    ("the tax is rounded on each line when the rate row says so", 'if rounding == "per-line" else [rounded(t', 'if False else [rounded(t', F, "test_the_tax_rounded_per_line_and_on_the_total_differ_by_a_penny"),
    ("a rate in each row needs a rounding row named", 'if taxed and "rate_field" in fig and "rounding_policy" not in fig:', "if False:", F, "test_the_rounding_of_a_rate_in_each_row_is_a_confirmed_row_of_the_business_and_not_the_plan"),
    ("a line in another currency is named", "    if row[field] != unit:", "    if False:", F, "test_a_line_that_is_not_a_number_or_in_another_currency_is_named"),
    ("a row in another unit or currency is named", "    if row[field] != unit:", "    if False:", F, "test_a_euro_row_in_a_pound_figure_is_refused_by_name"),
    ("a derived date names its start field, date and row", "f\"date: {src.name}.{fig['field']} = {have} ({start_at}), {sign}", "f\"date: start of {what}, {sign}", F, "test_the_start_date_is_a_plain_date_and_the_sheet_shows_the_rule"),
    ("the sheet is for one route's act", '"draft_sha256": fingerprint, "capability": args.capability, "zone":', '"draft_sha256": fingerprint, "zone":', F, "test_the_capability_is_in_the_sheet_and_in_its_revision"),
    ("the service reads the sheet through the one check", "            figures.check_sheet(doc, record_id)", "            pass", R, "test_a_sheet_edited_by_hand_after_the_approval_stops_the_act_as_unreadable", CAF),
    ("a sheet is for this route (service and form)", 'if doc["capability"] != capability:', "if False:", R, "test_an_approval_that_names_another_routes_sheet_is_refused_at_the_act_even_with_a_matching_hash", CAF),
    ("the form reads the sheet through the one check", "problem = CA.item_record_problem(slot, record_id, docs[slot], args.capability, fingerprint)", "problem = None", R, "test_a_hand_edited_sheet_is_refused_at_the_form", PAF),
    ("a row ID is one plain line", "if not CA.line_text(ident):", "if not isinstance(ident, str) or not ident:", F, "test_a_row_id_cannot_forge_a_line_of_the_sheet_that_goes_into_a_task"),
    ("a date out of range is refused", "        except OverflowError:", "        except ZeroDivisionError:", F, "test_a_date_at_the_end_of_time_is_refused_and_does_not_crash"),
    ("the exact sum and the sum in whole numbers must agree", "    if Fraction(sum(integers), 10 ** scale) != value:", "    if False:", F, "test_the_exact_sum_and_the_sum_in_whole_numbers_of_the_smallest_unit_must_agree_or_the_program_stops"),
    ("a derived figure works from the exact operand", "    exacts[name] = value\n    shown =", "    exacts[name] = rounded(value, places)\n    shown =", F, "test_exactly_equal_to_the_threshold_one_unit_below_and_one_above"),
    ("a figure that is not a finite decimal is compared as it is", "    exacts[name] = value\n    shown =", "    exacts[name] = rounded(value, places)\n    shown =", F, "test_a_figure_that_is_not_a_finite_decimal_is_compared_as_it_is"),
    ("a group is different people, not rows", "groups[key].add(who)", 'groups[key].add(row["id"])', F, "test_three_posted_entries_by_one_customer_are_one_person_whatever_the_open_entries_say"),
    ("a row that names no person makes the group unknown", 'if who is None or not who.strip() or who.strip().lower() == "unknown":', "if False:", F, "test_a_row_that_names_no_person_makes_the_group_unknown_and_so_suppressed"),
    ("a count of different things counts different things", "                seen.add(value)", '                seen.add(row["id"])', F, "test_a_count_says_whether_it_counts_rows_or_different_things"),
    ("a row without the thing that is counted is named", "                if value is None or not value.strip():", "                if False:", F, "test_a_row_without_the_thing_that_is_counted_is_named"),
    ("an unknown group is not a number for another figure", "        numbers = [exacts.get(n) for n in fig[\"of\"]]", "        numbers = [exacts.get(n, Fraction(0)) for n in fig[\"of\"]]", F, "test_an_unknown_group_is_not_a_number_for_any_other_figure"),
    ("a source's time zone must agree with the plan", 'and src.doc["zone"] != zone.key:\n        raise Refused', "and False:\n        raise Refused", F, "test_a_source_that_states_its_time_zone_must_agree_with_the_plan"),
    ("a plain unit needs no evidence, and no other unit does without it", "    if unit in PLAIN_UNITS:\n        return None", "    if True:\n        return None", F, "test_a_unit_that_is_not_plain_from_a_source_that_states_neither_column_is_refused"),
    ("a three-letter code is a currency and needs the source's currency_field", "        if not src.currency_field:", "        if False:", F, "test_a_unit_that_is_not_plain_from_a_source_that_states_neither_column_is_refused"),
    ("a source that states a currency column has money amounts", "    if src.currency_field and not src.unit_field:", "    if False:", F, "test_a_unit_that_is_plain_over_a_money_source_is_refused"),
    ("another unit is checked against the source's unit_field", "    if src.unit_field:\n        return src.unit_field", "    if src.unit_field:\n        return None", F, "test_another_unit_that_the_source_states_is_checked_on_every_row"),
    ("a column is never both the currency and the unit", "if self.currency_field is not None and self.currency_field == self.unit_field:", "if False:", F, "test_one_column_cannot_be_both_the_currency_and_the_unit"),
    ("a count or a score has a plain unit", 'if op in ("count", "score") and isinstance(fig.get("unit"), str) and fig["unit"] not in PLAIN_UNITS:', "if False:", F, "test_a_count_or_a_score_has_a_plain_unit_whatever_the_source_states"),
    ("the plan cannot name the currency column", '"sum": ({"source", "field", "unit"}, {"where", "must_include", "places"}),', '"sum": ({"source", "field", "unit"}, {"where", "must_include", "places", "currency_field", "unit_field"}),', F, "test_the_plan_cannot_name_the_currency_or_the_unit_column"),
    ("the group figure has no source and no filter of its own", 'GROUPS = {"smallest-group": ({"of"}, {"group_by"})}', 'GROUPS = {"smallest-group": ({"of"}, {"group_by", "source", "where"})}', F, "test_the_old_spelling_with_a_source_and_a_filter_of_its_own_is_refused"),
    ("the group figure covers exactly the rows of its total", "    for src, used, _ in parts:\n        field = src.person_field", "    for src, _, used in parts:\n        field = src.person_field", F, "test_three_posted_entries_by_one_customer_are_one_person_whatever_the_open_entries_say"),
    ("a figure made from others covers the rows of all of them", 'covers[name] = merged([covers.get(n, []) for n in fig["of"]])', "covers[name] = []", F, "test_a_figure_made_from_others_covers_the_rows_of_all_its_operands"),
    ("a total without rows is not protected", "    if not any(used for _, used, _ in parts):\n        raise Refused", "    if False:\n        raise Refused", F, "test_the_figure_it_protects_must_come_before_it_and_must_rest_on_rows"),
    ("a source that moved is named, for a derived figure too", "            for source in dict.fromkeys([*was, *now_]):", "            for source in []:", F, "test_a_source_that_moved_is_found_for_a_derived_figure_too"),
    ("what is left out is the rest after the union of all operands", 'return [(src, used, [r for r in src.rows if (src.name, r.get("id")) not in seen]) for src, used in out.values()]', "return [(src, used, []) for src, used in out.values()]", F, "test_a_row_that_one_operand_uses_is_not_left_out_of_the_difference"),
    ("the route check reads the sources as data", '{s["name"] for e in entries for s in e["sources"]} | {"figures"}', '{e["operation"] for e in entries} | {"figures"}', F, "test_the_route_must_rely_on_every_source_by_name"),
    ("a figure made from others carries the sources of its operands", '        for s in e["sources"]:\n            out.setdefault(s["name"], s)', '        for s in e["sources"][:0]:\n            out.setdefault(s["name"], s)', F, "test_a_figure_from_two_sources_names_both_as_data"),
    ("a value that the business decides cannot be stated in the plan", "if key in MOVED else", "if False else", F, "test_the_old_spellings_are_refused_and_say_where_the_value_belongs"),
    ("an age is always taken at the time of the sheet", 'if key == "at" and op == "age"', "if False", F, "test_an_age_is_always_taken_at_the_time_of_the_sheet"),
    ("the plan names a row and nothing else", 'if key in fig and not (isinstance(ref, dict)', 'if False and not (isinstance(ref, dict)', F, "test_the_plan_names_a_row_and_nothing_else"),
    ("tax needs exactly one of a rate from the business and a rate per row", 'if taxed and (("policy" in fig) == ("rate_field" in fig)):', "if False:", F, "test_the_plan_states_the_part_the_rounding_and_one_rate"),
    ("the row must be there", "    if row is None:", "    if False:", F, "test_a_row_of_the_wrong_type_or_without_a_confirmation_or_with_a_value_that_is_not_that_type_is_refused"),
    ("the row must be of the type that the operation needs", '    elif row.get("type") != kind:', "    elif False:", F, "test_a_row_of_the_wrong_type_or_without_a_confirmation_or_with_a_value_that_is_not_that_type_is_refused"),
    ("the row must say who confirmed it", '    elif not CA.line_text(row.get("confirmed_by")):', "    elif False:", F, "test_a_row_of_the_wrong_type_or_without_a_confirmation_or_with_a_value_that_is_not_that_type_is_refused"),
    ("the value must be of its type", '    elif not VALUE_OK[kind](row.get("value")):', "    elif False:", F, "test_a_row_of_the_wrong_type_or_without_a_confirmation_or_with_a_value_that_is_not_that_type_is_refused"),
    ("the record of the business values has unique rows", "    problems = list(src.problems)\n    if \"zone\" in src.doc", "    problems = []\n    if \"zone\" in src.doc", F, "test_a_record_with_a_doubled_row_cannot_hold_the_business_values"),
    ("the sheet names the record of the business's value", '+ ([held] if held else [])', "+ []", F, "test_the_policy_record_is_a_source_of_the_route_like_any_other"),
    ("a colour names the record of its bands", "[*sources_of(parts), held]", "sources_of(parts)", F, "test_a_colour_names_its_bands_row_and_record"),
    ("a record that states another zone than the plan is refused", 'if "zone" in src.doc and src.doc["zone"] != zone.key:\n        problems.append', 'if False:\n        problems.append', F, "test_a_record_that_states_another_zone_than_the_plan_is_refused_for_every_value_it_holds"),
    ("a deadline without an offset needs the zone from the business", 'row["value"]).group(7) or "zone" in src.doc)', 'row["value"]).group(7) or True)', F, "test_a_deadline_without_an_offset_needs_the_zone_from_the_business_and_not_from_the_plan"),
    ("bands are in the unit of every figure they band", '    elif kind == "bands" and {row.get("unit")} != set(units):', "    elif False:", F, "test_bands_state_their_unit_and_it_is_the_unit_of_every_figure_they_band"),
    ("a plan cannot state the tax date field", 'MOVED = {"rate": "rate", "date_field": "rate", ', 'MOVED = {"rate": "rate", ', F, "test_the_tax_date_field_and_the_rounding_are_in_the_rate_row_and_a_plan_cannot_state_them"),
    ('a validity is a plain date and a rate states where it begins', 'elif any(k in row and day_of(row[k]) is None for k in ("valid_from", "valid_to")) or (kind == "rate" and "valid_from" not in row):', 'elif False:', F, 'test_a_validity_that_is_null_or_not_a_date_is_a_refusal_and_not_for_ever'),
    ('a validity does not end before it begins', 'elif span_of(row)[0] and span_of(row)[1] and span_of(row)[0] > span_of(row)[1]:', 'elif False:', F, 'test_the_date_of_a_line_is_a_plain_date_and_the_rate_row_has_valid_dates'),
    ('bands and weights are valid on the day of the sheet', 'elif kind in ("bands", "weights", "rounding") and not inside(span_of(row), now.astimezone(zone).date()):', 'elif False:', F, 'test_bands_and_weights_must_be_valid_on_the_day_of_the_sheet_and_a_calendar_on_every_day_it_passes_through'),
    ('the tax date of a line is a plain date', '                    if taxed_on is None:', '                    if False:', F, 'test_the_date_of_a_line_is_a_plain_date_and_the_rate_row_has_valid_dates'),
    ('the rate is valid on the tax date of every line', '                    if not inside(span, taxed_on):', '                    if False:', F, 'test_an_invoice_across_a_change_of_rate_is_two_figures_with_filters_or_one_with_a_rate_per_row'),
    ('a calendar is valid on every day the calculation passes through', 'if held and not (inside(span, min(start, end))', 'if False and not (inside(span, min(start, end))', F, 'test_bands_and_weights_must_be_valid_on_the_day_of_the_sheet_and_a_calendar_on_every_day_it_passes_through'),
    ("the business's rate is checked when it is read", 'elif kind == "rate" and not rate_in_bounds(exact(row["value"])):', "elif False:", F, "test_the_business_rate_is_checked_when_it_is_read_even_if_no_line_is_selected"),
    ("a field that the type does not use", "elif set(row) - ROW_KEYS - TYPE_KEYS[kind]:", "elif False:", F, "test_a_row_of_the_business_with_a_field_that_its_type_does_not_use_is_refused_and_not_ignored"),
    ("a rate in each row follows the same bounds", "                if not rate_in_bounds(rate):", "                if False:", F, "test_a_rate_in_each_row_follows_the_same_bounds_as_a_rate_of_the_business"),
    ("a changed deadline or confirmer is found by the check", 'for key in sorted(old.keys() - {"time", "sources"}):', "for key in ():", F, "test_a_changed_deadline_or_confirmer_under_the_same_revision_is_found_although_the_verdict_stays"),
    ("the unit of a policy row is one plain line", '    elif "unit" in row and not CA.line_text(row["unit"]):', "    elif False:", F, "test_a_unit_of_the_bands_that_is_not_text_is_a_refusal_naming_the_record_and_the_row"),
    ("an instant in a row needs an offset or the zone of the record", 'and not (INSTANT.fullmatch(have).group(7) or "zone" in src.doc):', "and False:", F, "test_an_instant_in_a_row_without_an_offset_needs_the_zone_from_the_record_and_not_from_the_plan"),
    ("a row id that is not text cannot stop the program", 'ids = {r["id"] for r in src.rows if isinstance(r.get("id"), str)}', 'ids = {r.get("id") for r in src.rows}', F, "test_no_type_in_any_field_makes_the_program_stop_with_a_traceback"),
    ("the unit of an age is text", 'if op == "age" and not (isinstance(fig.get("in"), str) and fig["in"] in AGE_UNITS):', 'if op == "age" and fig.get("in") not in AGE_UNITS:', F, "test_no_type_in_any_field_makes_the_program_stop_with_a_traceback"),
    ("the sheet says which date chose the rate", '", rate validity checked against the date in {date_field}" if "policy" in fig else ""', '"" if "policy" in fig else ""', F, "test_a_tax_rate_from_a_row_is_used_and_the_sheet_names_the_row_who_confirmed_it_and_the_revision"),
    ('an amount has one strict spelling', 'AMOUNT = re.compile(r"-?(0|[1-9][0-9]{0,15})(\\.[0-9]{1,12})?", re.ASCII)', 'AMOUNT = re.compile(r".*", re.ASCII)', FR, 'test_the_one_rule_for_every_spelling_of_an_amount', CAF),
    ('minus zero is no amount', 'return None if x.startswith("-") and Fraction(x) == 0 else Fraction(x)', 'return Fraction(x)', FR, 'test_the_one_rule_for_every_spelling_of_an_amount', CAF),
    ('a limit counts the size of an amount without its sign', 'return (abs(v) if v is not None else None), cap, decimals, problems', 'return v, cap, decimals, problems', FR, 'test_a_credit_is_shown_with_its_sign_and_counted_by_its_size_and_frees_no_room', CAF),
    ('more places than the limits record allows is refused, never rounded', 'places(value) > decimals or', 'False or', FR, 'test_more_places_than_the_limits_record_allows_is_refused_and_never_rounded', CAF),
    ('without decimals no amount has a sign', '(v < 0 and "decimals" not in caps)', 'False', FR, 'test_a_limits_record_without_decimals_takes_whole_amounts_of_zero_or_more_as_before', CAF),
    ('a cap has at most the decimals', 'places(caps.get("max_amount")) > decimals', 'False', FR, 'test_more_places_than_the_limits_record_allows_is_refused_and_never_rounded', CAF),
    ('decimals is a whole number from 0 to 12', 'and 0 <= decimals <= 12)', ')', FR, 'test_more_places_than_the_limits_record_allows_is_refused_and_never_rounded', CAF),
    ('the service compares the size with the cap', 'if rev != rec["limits_revision"] or size > cap:', 'if rev != rec["limits_revision"] or False:', FR, 'test_the_service_counts_a_credit_by_its_size_too_and_refuses_a_spelling_that_differs_from_the_approved_one', CAF),
    ('the claim holds the amount as approved', '(amount_of(req["payload"].get(k)) is not None if k == "amount" else whole(req["payload"].get(k)))', 'False', FR, 'test_a_payment_with_pence_is_shown_beside_its_cap_to_the_penny_and_the_act_goes_through', CAF),
    ('the form compares the size with the cap', '        if kind in named and not bad and size > cap:', '        if False:', FR, 'test_a_credit_is_shown_with_its_sign_and_counted_by_its_size_and_frees_no_room', PAF),
    ('the form shows a credit as a credit', 'credit = "credit of " if kind == "amount" and CA.amount_of(named[kind]) < 0 else ""', 'credit = ""', FR, 'test_a_credit_is_shown_with_its_sign_and_counted_by_its_size_and_frees_no_room', PAF),
    ("the reviewer confirms the amount in the draft's own spelling", 'if kind in named and said != [str(named[kind])]:', 'if False:', FR, 'test_the_reviewer_must_confirm_the_amount_in_exactly_the_draft_spelling', PAF),
    ('the draft tool takes one spelling of an amount', 'CA.amount_of(args[k]) is not None if k == "amount"', 'True if k == "amount"', FR, 'test_the_draft_tool_takes_one_spelling_of_an_amount_and_nothing_else', CON),
    ('the rounding comes from one place only', 'if "policy" in fig and "rounding_policy" in fig:', 'if False:', F, 'test_the_rounding_of_a_rate_in_each_row_is_a_confirmed_row_of_the_business_and_not_the_plan'),
    ('a plan that states tax_rounding is told what to write instead', 'if key == "tax_rounding" and op == "lines"', 'if False', F, 'test_the_rounding_of_a_rate_in_each_row_is_a_confirmed_row_of_the_business_and_not_the_plan'),
    ('the rounding row is per-line or total', '"rounding": lambda v: v in ("per-line", "total")}', '"rounding": lambda v: True}', F, 'test_the_rounding_of_a_rate_in_each_row_is_a_confirmed_row_of_the_business_and_not_the_plan'),
    ('the rounding row is valid on the day of the sheet', 'kind in ("bands", "weights", "rounding") and not inside', 'kind in ("bands", "weights") and not inside', F, 'test_the_rounding_of_a_rate_in_each_row_is_a_confirmed_row_of_the_business_and_not_the_plan'),
    ('the rounding is the business row, not a default', '        rounding = rvalue\n', '        rounding = "per-line"\n', F, 'test_the_rounding_of_a_rate_in_each_row_is_a_confirmed_row_of_the_business_and_not_the_plan'),
    ('the sheet rests on the rounding row record', 'if op == "lines" and "rounding_policy" in fig and rheld not in refs:', 'if False:', F, 'test_the_rounding_of_a_rate_in_each_row_is_a_confirmed_row_of_the_business_and_not_the_plan'),
    ('lines at one rate rounded on the total stand in one tax figure', 'if shared and "total" in (meta[a]["rounding"], meta[b]["rounding"]):', 'if False:', F, 'test_lines_at_one_rate_rounded_on_the_total_stand_in_one_tax_figure_of_a_gross'),
    ('lines at one rate rounded on the total stand in one tax figure, also when the plan mixes rates', 'if shared and "total" in (meta[a]["rounding"], meta[b]["rounding"]):', 'if False:', F, 'test_a_split_that_mixes_rates_or_roundings_for_one_rate_is_refused'),
    ('a finished sheet is checked for a split too', 'if shared and "total" in (meta[a]["rounding"], meta[b]["rounding"]):', 'if False:', F, 'test_a_finished_sheet_is_refused_when_its_rounding_row_changes_into_a_split'),
    ('a split is refused only where a rate is shared', 'if shared and "total" in (meta[a]["rounding"], meta[b]["rounding"]):', 'if "total" in (meta[a]["rounding"], meta[b]["rounding"]):', F, 'test_what_stays_allowed_when_lines_are_split'),
    ('a split is refused only where a rounding is on the total', 'if shared and "total" in (meta[a]["rounding"], meta[b]["rounding"]):', 'if shared:', F, 'test_what_stays_allowed_when_lines_are_split'),
    ('the rates compared are the exact rates of the lines used', '"rates": {rate for _, _, rate in rows_}', '"rates": {id(rate) for _, _, rate in rows_}', F, 'test_lines_at_one_rate_rounded_on_the_total_stand_in_one_tax_figure_of_a_gross'),
    ('one rounding for the lines of one gross', '(" (and one rounding is for the lines of one gross)" if meta[a]["rounding"] != meta[b]["rounding"] else "")', '""', F, 'test_a_split_that_mixes_rates_or_roundings_for_one_rate_is_refused'),
    ('the rounding row is for tax only', 'if not taxed and ("rounding_policy" in fig or', 'if False and ("rounding_policy" in fig or', F, 'test_the_rounding_of_a_rate_in_each_row_is_a_confirmed_row_of_the_business_and_not_the_plan'),
    ('a rate row states the date field and the rounding', 'elif kind == "rate" and not (CA.line_text(row.get("date_field")) and row.get("rounding") in ("per-line", "total")):', 'elif False:', F, 'test_the_tax_date_field_and_the_rounding_are_in_the_rate_row_and_a_plan_cannot_state_them'),
    ('each line is rounded as it stands on the invoice', 'shown = [rounded(q * price, places) for q, price, _ in rows_]', 'shown = [q * price for q, price, _ in rows_]', F, 'test_an_invoice_adds_up_on_paper_each_line_rounded_and_the_net_their_sum_and_the_gross_the_net_and_the_tax'),
    ('the tax is rounded on each line', '[rounded(x * rate, places) for x, (_, _, rate) in zip(shown, rows_)] if', '[x * rate for x, (_, _, rate) in zip(shown, rows_)] if', F, 'test_random_invoices_add_up_lines_to_net_and_net_and_tax_to_gross_credit_notes_included'),
    ('the tax on the net is rounded once', 'else [rounded(t, places) for t in by_rate.values()]', 'else [t for t in by_rate.values()]', F, 'test_an_invoice_adds_up_on_paper_each_line_rounded_and_the_net_their_sum_and_the_gross_the_net_and_the_tax'),
    ('each rate is rounded for itself', 'by_rate[rate] = by_rate.get(rate, Fraction(0)) + x * rate', 'by_rate[None] = by_rate.get(None, Fraction(0)) + x * rate', F, 'test_lines_of_several_rates_give_one_tax_however_the_plan_groups_them'),
    ('the once flag is a boolean', ' and isinstance(r.get("once", False), bool)', '', FR, 'test_the_flag_is_a_boolean_and_nothing_else', CAF),
    ('the service refuses a second action for a target on a once route', 'if route["once"] and (other["capability"], other["target"]) == (c["capability"], c["target"]) and self.stands(other):', 'if False:', FR, 'test_a_second_action_for_the_target_is_refused_by_the_form_and_by_the_service', CAF),
    ('an action proven not to have happened does not block the target', '(other["capability"], other["target"]) == (c["capability"], c["target"]) and self.stands(other):', '(other["capability"], other["target"]) == (c["capability"], c["target"]):', FR, 'test_an_action_proven_not_to_have_happened_does_not_block_the_target', CAF),
    ('one action at a time for a target on a once route', 'if route["once"] else contextlib.nullcontext())', 'if False else contextlib.nullcontext())', FR, 'test_an_action_waits_while_another_holds_the_target', CAF),
    ('the form refuses a second action for a target on a once route', '    if route.get("once"):', '    if False:', FR, 'test_a_second_action_for_the_target_is_refused_by_the_form_and_by_the_service', PAF),
    ('an unknown outcome blocks the target too', 'a["state"] in ("applied", "held") and a not in same:', 'a["state"] == "applied" and a not in same:', FR, 'test_while_the_first_ones_outcome_is_unknown_the_second_is_refused_until_a_person_settles_it', PAF),
    ('a plan cannot state the places of an invoice', 'if key == "places" and op == "lines"', 'if False', F, 'test_one_precision_for_an_invoice_the_source_states_the_places_and_a_plan_cannot'),
    ("the source's places are a whole number from 0 to 12", 'if not (isinstance(self.places, int) and not isinstance(self.places, bool) and 0 <= self.places <= 12):', 'if False:', F, 'test_one_precision_for_an_invoice_the_source_states_the_places_and_a_plan_cannot'),
    ('each line is worked out a second way', 'if shown != [rounded_whole(q, price, places) for q, price, _ in rows_]:', 'if False:', F, 'test_each_line_is_worked_out_a_second_way_and_a_disagreement_stops_the_program'),
    ('without decimals the cap is a JSON integer', '(amount_of(cap_given) if "decimals" in caps else Fraction(cap_given) if whole(cap_given) else None)', 'amount_of(cap_given)', FR, 'test_a_limits_record_without_decimals_gives_the_verdict_it_always_gave', CAF),
    ('a whole amount keeps its sixteen digits', '(0|[1-9][0-9]{0,15})(\\.[0-9]{1,12})?", re.ASCII)', '(0|[1-9][0-9]{0,14})(\\.[0-9]{1,12})?", re.ASCII)', FR, 'test_the_draft_tool_keeps_sixteen_digit_whole_amounts_and_counts_and_refuses_the_seventeenth', CAF),
    ("a stored claim's amount is read by the one rule", 'if name == "claim" and "amount" in doc and amount_of(doc["amount"]) is None:', 'if False:', FR, 'test_a_stored_claim_is_read_by_the_one_rule_for_amounts_and_a_damaged_amount_stops_the_history', CAF),
    ('every net has exactly one tax over the same lines and the other way round', 'if len(parts.get(part, [])) != 1 or len(parts.get(other, [])) != 1:', 'if False:', F, 'test_a_gross_that_leaves_out_a_tax_or_counts_one_twice_or_pairs_different_lines_is_refused'),
    ('a gross is in one unit', 'if len(units) != 1:', 'if False:', F, 'test_a_gross_over_two_currencies_is_refused_in_either_order_and_two_pairs_in_one_are_added'),
    ('a row in two pairs is refused', 'if taken.setdefault(row, (number, first))[0] != number:', 'if False:', F, 'test_a_row_in_two_pairs_is_refused_because_the_gross_would_count_it_twice'),
    ('a gross names only nets and taxes of lines', 'problems = [f"{n} is not a net or a tax figure of `lines`" for n in names if n not in meta]', 'problems = []', F, 'test_a_gross_that_leaves_out_a_tax_or_counts_one_twice_or_pairs_different_lines_is_refused'),
    ('the old spelling of a gross is refused', 'if fig.get("part") == "gross":', 'if False:', F, 'test_the_old_spelling_of_a_gross_as_a_part_of_lines_is_refused_with_how_it_is_done_now'),
    ('a gross names two or more figures, each once', 'if op == "gross" and not (isinstance(fig.get("of"), list) and len(fig["of"]) >= 2 and all(isinstance(x, str) for x in fig["of"]) and len(set(fig["of"])) == len(fig["of"])):', 'if False:', F, 'test_a_gross_that_leaves_out_a_tax_or_counts_one_twice_or_pairs_different_lines_is_refused'),
    ("a running total has a lock of its own", '(self.lock("m-" + sha(route["route"])) if total else contextlib.nullcontext())', 'contextlib.nullcontext()', CH, 'test_a_request_waits_while_another_holds_the_totals_lock', CAF),
    ("the locks have one order, the total's after the target's", '(self.lock("t-" + sha(canon([c["capability"], c["target"]]))) if route["once"] else contextlib.nullcontext()),\n              (self.lock("m-" + sha(route["route"])) if total else contextlib.nullcontext())', '(self.lock("m-" + sha(route["route"])) if total else contextlib.nullcontext()),\n              (self.lock("t-" + sha(canon([c["capability"], c["target"]]))) if route["once"] else contextlib.nullcontext())', CH, 'test_the_locks_are_taken_in_one_order_and_a_total_lock_comes_after_the_target_lock_and_before_the_key_lock', CAF),
    ("the service refuses what takes a period over its total", 'if used + size > total["cap"]:', 'if False:', CH, 'test_a_total_refuses_what_would_take_the_period_over_its_cap_and_the_cap_itself_is_allowed', CAF),
    ("the total is decided again when the action runs", 'if used + size > total["cap"]:', 'if False:', CH, 'test_the_limit_is_decided_again_at_the_moment_of_acting_not_when_it_was_approved', CAF),
    ("a total counts sizes, so a credit frees no room", 'used += abs(size)', 'used += size', CH, 'test_a_credit_counts_by_its_size_and_frees_no_room', CAF),
    ("only a claim proven not applied is left out of a total", 'lambda other=other: self.state_of(other)))', 'lambda other=other: "held"))', CH, 'test_a_held_claim_counts_and_a_claim_proven_not_applied_does_not', CAF),
    ("a held claim counts in a total", 'lambda other=other: self.state_of(other)))', 'lambda other=other: "applied" if (self.outcome(other["key"]) or {}).get("outcome") == "applied" else "not_applied"))', CH, 'test_a_held_claim_counts_and_a_claim_proven_not_applied_does_not', CAF),
    ("a total counts the claims of its own route only", '        if route not in (own, mapped) and not (own not in known and mapped is None):\n            continue', '        if False:\n            continue', CH, 'test_each_route_has_its_own_total', CAF),
    ("a total adds only one currency", 'elif claim.get("currency") != spec["currency"]:', 'elif False:', CH, 'test_another_currency_than_an_earlier_claim_was_counted_in_is_refused_and_not_added', CAF),
    ("a claim of the period without an amount stops the total", '                if size is None:\n                    bad.append(f"{label} holds no amount")', '                if False:\n                    bad.append(f"{label} holds no amount")', CH, 'test_an_earlier_claim_without_an_amount_or_a_currency_stops_the_total_and_is_named', CAF),
    ("a claim is counted in its own period only", 'elif period_of(at, spec) == here:', 'elif True:', CH, 'test_the_time_that_decides_is_the_claims_own_and_a_new_period_starts_empty', CAF),
    ("a claim from the future of the clock stops the total", 'elif at > now:', 'elif False:', CH, 'test_a_clock_that_went_backwards_before_a_claim_stops_the_total_too', CAF),
    ("the period is the calendar of the stated zone", '.astimezone(spec["zone"])', '.astimezone(datetime.timezone.utc)', CH, 'test_the_month_changes_at_midnight_of_the_stated_zone_and_not_of_utc', CAF),
    ("the period is the calendar of the stated zone, in a day of 25 hours", '.astimezone(spec["zone"])', '.astimezone(datetime.timezone(datetime.timedelta(hours=1)))', CH, 'test_a_day_in_a_zone_that_changes_its_clock_has_the_hours_it_has', CAF),
    ("a claim holds the currency it was counted in", '{"currency": c["caps"]["currency"]} if has_amount', '{} if True or has_amount', CH, 'test_a_total_refuses_what_would_take_the_period_over_its_cap_and_the_cap_itself_is_allowed', CAF),
    ("a claim may hold a currency", 'OPTIONAL = {"claim": {"amount", "count", "currency", "route"},', 'OPTIONAL = {"claim": {"amount", "count", "route"},', CH, 'test_a_route_with_no_limits_record_or_no_total_in_it_is_exactly_as_before', CAF),
    ("a total that cannot be used refuses", 'if bad or (isinstance(caps, dict) and "total" in caps and route["limits"] != "amount"):', 'if False:', CH, 'test_a_total_that_cannot_be_used_refuses_and_is_never_taken_as_no_total', CAF),
    ("a total has exactly a cap, a period and a timezone", 'if not (isinstance(total, dict) and set(total) == {"cap", "period", "timezone"}):', 'if False:', CH, 'test_a_total_that_cannot_be_used_refuses_and_is_never_taken_as_no_total', CAF),
    ("a total's period is a day or a month", 'if total["period"] not in PERIODS:', 'if False:', CH, 'test_a_total_that_cannot_be_used_refuses_and_is_never_taken_as_no_total', CAF),
    ("a total's timezone must be known", 'bad.append("the total\'s timezone is not known on this host")', 'pass', CH, 'test_a_total_that_cannot_be_used_refuses_and_is_never_taken_as_no_total', CAF),
    ("a total needs the currency", 'bad.append("a total needs the limits record\'s currency, as text")', 'pass', CH, 'test_a_total_that_cannot_be_used_refuses_and_is_never_taken_as_no_total', CAF),
    ("a total's cap is read like any cap", 'if wrong else []', 'if False else []', CH, 'test_a_total_that_cannot_be_used_refuses_and_is_never_taken_as_no_total', CAF),
    ("a route without a total changes nothing", 'total = c.get("total")', 'total = c.get("total") or {"cap": Fraction(10 ** 18), "period": "month", "zone": ZoneInfo("UTC"), "currency": "GBP", "decimals": 2}', CH, 'test_a_route_without_a_total_behaves_exactly_as_before', CAF),
    ("the form refuses what takes a period over its total", 'if used + size > spec["cap"]:', 'if False:', FR, 'test_the_form_gives_no_record_for_an_action_that_would_take_the_period_over_its_cap_and_counts_a_credit_by_its_size', PAF),
    ("the form says that the figure can change", 'This figure can change until the action runs: the service works the total out again when it acts, and decides then.', '', FR, 'test_the_form_shows_used_this_action_and_what_is_left_and_that_it_can_change', PAF),
    ("a history that gives no total stops the form", 'for b in bad_used[:3]]', 'for b in []]', FR, 'test_a_history_that_does_not_give_a_total_stops_the_form', PAF),
    ("a claim counts unless it was recorded as not applied", 'if state() == "not_applied":', 'if state() != "applied":', FR, 'test_the_form_counts_a_held_attempt_and_not_one_proven_not_to_have_happened', CAF),
    ("the form stops at a total that cannot be used", 'problems += bad_total', 'problems += []', FR, 'test_a_total_that_cannot_be_used_stops_the_form', PAF),
    ("the form reads the currency of each earlier attempt", '("amount", "count", "currency", "route") if k in claim', '("amount", "count") if k in claim', FR, 'test_the_form_shows_used_this_action_and_what_is_left_and_that_it_can_change', CAF),
    ("a claim counts for the route it was written with", 'if route in (own, mapped):', 'if mapped == route:', CH, 'test_a_change_of_configuration_does_not_free_room', CAF),
    ("a route renamed frees no room", 'if route in (own, mapped):', 'if own == route:', CH, 'test_a_route_renamed_still_counts_the_claims_of_its_capability', CAF),
    ("an older claim of no known route is refused and named", '            elif size is not None:\n                bad.append(f"{label} is of a route', '            elif False:\n                bad.append(f"{label} is of a route', CH, 'test_a_claim_of_a_route_the_configuration_does_not_know_and_a_capability_mapped_nowhere_is_refused_and_named', CAF),
    ("an older claim is read by the configuration", '(cfg_routes.get(claim["capability"]) or {}).get("route")', 'None', CH, 'test_a_claim_from_before_the_route_was_stored_is_read_by_the_configuration_or_refused_and_named', CAF),
    ("a new claim holds its route", '"route": route["route"], **({"currency"', '**({"currency"', CH, 'test_a_claim_holds_its_route_and_its_currency_with_or_without_a_total', CAF),
    ("a new claim holds its currency without a total too", 'if has_amount and isinstance((c.get("caps") or {}).get("currency"), str)', 'if total and has_amount and isinstance((c.get("caps") or {}).get("currency"), str)', CH, 'test_a_claim_holds_its_route_and_its_currency_with_or_without_a_total', CAF),
    ("a total needs a route that says limits amount", 'and route["limits"] != "amount"):\n                raise Stop("refused", "not_allowed", why="; ".join(bad)', 'and False):\n                raise Stop("refused", "not_allowed", why="; ".join(bad)', CH, 'test_a_total_needs_an_action_that_names_an_amount', CAF),
    ("a route that reads no limits still may not skip a total", '        elif os.path.lexists(self.control / "limits.json"):', '        elif False:', CH, 'test_a_total_on_a_route_that_does_not_limit_the_amount_is_refused_also_when_nothing_would_read_the_limits', CAF),
    ("a damaged limits record stops a route that reads none", 'raise Stop("refused", "source_unreadable", unreadable="limits") from None\n            if isinstance(caps, dict)', 'caps = None\n            if isinstance(caps, dict)', CH, 'test_a_total_on_a_route_that_does_not_limit_the_amount_is_refused_also_when_nothing_would_read_the_limits', CAF),
    ("the form refuses a total on a route that does not say limits amount", 'if "total" in caps and route["limits"] != "amount":', 'if False:', FR, 'test_a_total_on_a_route_whose_configuration_does_not_say_limits_amount_stops_the_form', PAF),
    ("an amount that does not fit the places is an error, never another number", 'if n.denominator != 1:\n        raise ValueError', 'if False:\n        raise ValueError', CH, 'test_an_amount_that_does_not_fit_the_places_is_an_error_and_the_figures_shown_add_up', CAF),
    ("every figure of a total has the places it needs", 'places = max(spec["decimals"], *(places_of(v) for v in (used, size, spec["cap"], left)))', 'places = spec["decimals"]', CH, 'test_an_amount_that_does_not_fit_the_places_is_an_error_and_the_figures_shown_add_up', CAF),
    ("the form shows every figure with the places it needs", 'places = max(spec["decimals"], *(places_of(v) for v in (used, size, spec["cap"], left)))', 'places = spec["decimals"]', FR, 'test_the_decimals_of_the_record_changed_since_an_earlier_claim_the_form_shows_every_figure_with_the_places_it_needs', CAF),
    ("an impossible time for the form is refused readably", 'datetime.datetime.strptime(args.now, "%Y-%m-%dT%H:%M:%SZ")', 'pass', FR, 'test_an_impossible_time_for_the_form_is_a_readable_refusal', PAF),
    ("the clock is read after the claim's lock, once", '                self.late = True\n                at = self.now()', '                at = self.now()\n                self.late = True', CH, 'test_the_clock_is_read_after_the_claims_lock_and_once_for_the_period_the_sum_and_the_claim', CAF),
    ("the service refuses an incomplete history", 'if total and named - {claim["key"] for _, claim, _ in items}:', 'if False:', CH, 'test_a_history_with_a_claim_missing_gives_no_total_and_nothing_is_added_up', CAF),
    ("the form refuses an incomplete history", 'if attempt_names(entries, folders["outcomes"]) - claimed:', 'if False:', FR, 'test_a_history_with_a_claim_missing_gives_no_total_in_the_form_too', CAF),
    ("a route renamed gives the form the same balance", 'if route in (own, mapped):', 'if own == route:', FR, 'test_the_form_and_the_service_give_the_same_balance_after_the_route_is_renamed', CAF),
    ("a receipt that says the opposite is a disagreement", 'contrary = closed is not None and any(', 'contrary = False and any(', CH, 'test_form_and_service_give_the_same_verdict_for_every_combination_of_outcome_and_receipts', CAF),
    ("a proven outcome needs a receipt that bears it out", 'if contrary or (proven and settled is None):', 'if contrary:', CH, 'test_form_and_service_give_the_same_verdict_for_every_combination_of_outcome_and_receipts', CAF),
    ("a repeated answer is no evidence of an outcome", 'evidence = [e for e in said if e["call"] == claim["call"] or e["reason"] == "recorded"]', 'evidence = said', CH, 'test_reading_a_stored_outcome_again_never_changes_whether_the_claim_is_settled', CAF),
    ("a retry or a second action is freed only by records that agree", 'return self.state_of(claim) != "not_applied"', 'return not ((self.outcome(claim["key"]) or {}).get("outcome") == "not_applied")', CH, 'test_an_outcome_typed_by_hand_without_its_receipt_frees_nothing', CAF),
    ("a total refuses records that disagree", 'bad.append(f"the records of {label} do not agree")\n            continue', 'continue', CH, 'test_a_total_whose_records_disagree_is_refused_naming_the_claim', CAF),
    ("the form reads the state of a claim by the one rule", 'state, settled = claim_state(claim, closed,', 'state, settled = ("held", None) if True else claim_state(claim, closed,', FR, 'test_the_form_counts_a_held_attempt_and_not_one_proven_not_to_have_happened', CAF),
    ("a source of the figures must be a source of the route", "            if missing:\n                raise Refused", "            if False:\n                raise Refused", R,
     "test_a_figure_from_a_source_the_route_does_not_rely_on_is_refused"),
]


# These checks refuse an input on which the program would crash. The crash is what they prevent, so it is the proof, but only this one (see caught.py).
CRASH = {
    'a date out of range is refused': 'OverflowError',
    'a rate row states the date field and the rounding': 'TypeError',
    'a row id that is not text cannot stop the program': 'TypeError',
    'a start date is a plain date': 'TypeError',
    'an unknown input gives no score': 'TypeError',
    'every figure of a total has the places it needs': 'ValueError',
    'no share of zero': 'ZeroDivisionError',
    'only a plain decimal is a number': 'InvalidOperation',
    "the draft's lines are well formed": 'IndexError',
    'the plan names a row and nothing else': 'TypeError',
    'the row must be there': 'AttributeError',
    "the source's places are a whole number from 0 to 12": 'TypeError',
    'the tax date of a line is a plain date': 'TypeError',
    'the unit of a policy row is one plain line': 'TypeError',
    'the unit of an age is text': 'TypeError',
    'the value must be of its type': 'TypeError',
    'working days need a calendar from the business': 'TypeError',
}


def run_test(copy: Path, file: str, name: str) -> subprocess.CompletedProcess:
    env = {"PATH": "/usr/bin:/bin", "FIGURES_TOOL": str(copy / "figures.py"), "CHECKED_ACTIONS_TOOL": str(copy / "checked_actions.py"), "TMPDIR": os.environ.get("TMPDIR", tempfile.gettempdir())}
    return subprocess.run([sys.executable, "-I", "-B", "-m", "unittest", "discover", "-s", str(TESTS), "-p", file, "-k", name], capture_output=True, text=True, env=env, timeout=600,
                          cwd=str(TESTS))


class Safeguards(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.tmp = Path(tempfile.mkdtemp(prefix="safeguards-")).resolve()
        cls.addClassCleanup(shutil.rmtree, cls.tmp, True)
        shutil.copytree(TOOLS.parent / "schema", cls.tmp / "schema")  # the tools read ../schema: a copy without it makes the rehearsal fail before any test ran
        cls.sources = {m: (TOOLS / m).read_text(encoding="utf-8") for m in ("figures.py", CAF, PAF, CON)}

    def copy_with(self, old, new, n, module="figures.py"):
        source = self.sources[module]
        self.assertEqual(source.count(old), 1, f"the text to take out must occur once in {module}: {old!r}")
        changed = source.replace(old, new)
        try:
            compile(changed, module, "exec")  # a copy that does not even parse fails every test and proves nothing
        except SyntaxError as exc:
            self.fail(f"the changed {module} is not valid Python ({exc}): {new!r}")
        folder = self.tmp / f"copy-{n}"
        folder.mkdir()
        for p in TOOLS.glob("*.py"):
            shutil.copy(p, folder / p.name)
        (folder / module).write_text(changed, encoding="utf-8")
        return folder

    def prove(self, n, row):
        """One weakened copy and the run of its named test: (why the copy does not start, the finished run or None)."""
        check, old, new, file, name, *module = row
        copy = self.copy_with(old, new, n, *module)
        broken = does_not_start(copy / "figures.py")
        return broken, None if broken else run_test(copy, file, name)

    def test_a_change_that_is_not_valid_python_is_no_proof(self):
        with self.assertRaisesRegex(AssertionError, "is not valid Python"):
            self.copy_with('if rounding == "per-line" else [rounded(t', "if False else rounded(sum(", "broken")

    def test_every_safeguard_names_a_test_that_exists_and_passes_with_the_check_in(self):
        for check, old, new, file, name, *module in SAFEGUARDS:
            with self.subTest(check=check):
                found = [x for x in (TESTS / file).read_text(encoding="utf-8").splitlines() if f"def {name}(" in x]
                self.assertEqual(len(found), 1, f"{file} has no test {name}")
        named = sorted({(row[3], row[4]) for row in SAFEGUARDS})  # the real program passes every named test, so a failure below is the missing check
        with ThreadPoolExecutor(WORKERS) as pool:
            runs = [pool.submit(run_test, TOOLS, *x) for x in named]
        for (file, name), run in zip(named, runs):
            with self.subTest(test=name):
                done = run.result()
                self.assertEqual(done.returncode, 0, done.stdout + done.stderr)
                self.assertIn("Ran 1 test", done.stdout + done.stderr)

    def test_every_named_crash_belongs_to_a_row(self):
        self.assertEqual(set(CRASH) - {row[0] for row in SAFEGUARDS}, set())

    def test_taking_out_each_check_fails_its_test(self):
        with ThreadPoolExecutor(WORKERS) as pool:
            proofs = [pool.submit(self.prove, n, row) for n, row in enumerate(SAFEGUARDS)]
        for (check, old, new, file, name, *module), proof in zip(SAFEGUARDS, proofs):
            with self.subTest(check=check):
                broken, done = proof.result()  # what went wrong in the worker is raised here, in the subtest of its check
                self.assertEqual(broken, "", check)
                said = done.stdout + done.stderr
                self.assertEqual(not_proved(done.returncode, said, CRASH.get(check)), "", f"with the check '{check}' taken out, {name}:\n{said}")


if __name__ == "__main__":
    unittest.main()
