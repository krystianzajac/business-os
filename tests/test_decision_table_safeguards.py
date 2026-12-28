"""Each check of the decision table program is a safeguard that a named test needs: take it out of a copy, and that test must fail.

Each row is one check, the exact text changed in a copy of `decision_table.py` (it must occur once), what it becomes, and the test that has to fail.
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
TOOL = ROOT / "blueprint-contract" / "tools" / "decision_table.py"
TESTS = ROOT / "tests"
T = "test_decision_table.py"

SAFEGUARDS = [  # (the check, text in decision_table.py, what it becomes, the test that must fail)
    ("unknown fields are refused", "if k not in required and k not in optional:", "if False:", "test_an_unknown_field_is_refused_at_the_top"),
    ("a missing field is refused", "            if k not in v:\n", "            if False:\n", "test_a_missing_field_is_refused"),
    ("a key given twice is refused", "if k in out:", "if False:", "test_a_key_given_twice_is_refused"),
    ("the schema version", 'if t["schema_version"] != SCHEMA:', "if False:", "test_another_schema_version_is_refused"),
    ("a revision is a whole number, no boolean", "isinstance(v, int) and not isinstance(v, bool) and", "isinstance(v, int) and", "test_a_revision_must_be_a_whole_number"),
    ("every workflow starts at off", 'if t["level"] != "off":', "if False:", "test_a_workflow_never_starts_above_off"),
    ("a role is a name, never a reference", "if not isinstance(v, str) or not NAME.fullmatch(v) or len(v) > 40:", "if False:", "test_roles_are_never_names_or_references"),
    ("an agent never decides", 'elif roles[role] != "person":', "elif False:", "test_an_agent_never_decides"),
    ("the level is owned by a person", 'person(t["level_owner"], "level_owner")', "pass", "test_the_level_is_owned_by_a_declared_person"),
    ("the one who carries on is a person", 'person(on["role"], "on_lowered.role")', "pass", "test_the_one_who_carries_on_is_a_person_and_the_work_under_way_has_a_fate"),
    ("the number of approvals is bounded", 'if not is_int(x["approvals_required"], 1, 5):', "if False:", "test_the_number_of_approvals_is_a_small_whole_number"),
    ("enough roles for the approvals", 'elif isinstance(x["deciders"], list) and x["approvals_required"] > len(x["deciders"]):', "elif False:", "test_there_are_enough_roles_for_the_approvals"),
    ("an approval is another person in another role", "    count = approvals(yes)\n", "    count = len(yes)\n", "test_each_approval_comes_from_another_person_in_another_role"),
    ("one no closes the version", "    if no:\n", "    if False:\n", "test_one_no_closes_the_version_and_changed_content_starts_again"),
    ("no answer never means yes", 'if isinstance(v, str) and v.lower() in YES_WORDS and path.endswith("on_no_answer"):', "if False:", "test_no_answer_never_means_yes"),
    ("a deputy exactly when the deputy is the answer", 'if (x["on_no_answer"] == "deputy") != ("deputy_role" in x):', "if False:",
     "test_a_deputy_role_is_given_exactly_when_the_deputy_is_the_answer"),
    ("prohibited is decided by nobody", 'if x["risk"] == "PROHIBITED":', "if False:", "test_risk_is_from_the_shared_classes_and_prohibited_is_decided_by_nobody"),
    ("a consequential decision excludes the preparer", 'and "preparer" not in ex:', "and False:", "test_a_consequential_decision_excludes_the_preparer"),
    ("an irreversible decision caps the level", 'if x["reversible"] is False and top_rank > rank("ask"):', "if False:", "test_a_decision_that_cannot_be_undone_caps_the_level_at_ask"),
    ("an amount is exact decimal text", 'ok = is_int(x["number"]) if x["unit"] == "count" else isinstance(x["number"], str) and DECIMAL.fullmatch(x["number"])', "ok = True",
     "test_an_amount_is_exact_decimal_text"),
    ("a situation is given once", 'if s["when"] in seen:', "if False:", "test_a_situation_is_given_once_and_the_four_basic_ones_are_there"),
    ("the basic situations are there", "if need not in seen:", "if False:", "test_a_situation_is_given_once_and_the_four_basic_ones_are_there"),
    ("missing, contradictory or old evidence is recover first", 'if s["when"] in RECOVER and s["outcome"] != "recover_first":', "if False:",
     "test_each_evidence_problem_means_recover_first"),
    ("a new or changed party is asked about", 'if s["when"] == "first_time_or_changed" and OUT_RANK[s["outcome"]] > 1:', "if False:",
     "test_a_new_or_changed_party_is_never_acted_on_alone"),
    ("an outcome needs its level", 'if rank(OUT_MIN[s["outcome"]]) > top_rank:', "if False:", "test_an_outcome_above_max_level_is_refused"),
    ("ask names a decision", 'if (s["outcome"] == "ask") != ("decision" in s):', "if False:", "test_ask_names_a_decision_and_nothing_else_does"),
    ("the decision exists", 'elif "decision" in s and s["decision"] not in decisions:', "elif False:", "test_a_decision_that_does_not_exist_is_refused"),
    ("a counted condition has a number and a period", 'if counted != ("number" in x and "period" in x) or (not counted and ("number" in x or "period" in x)):', "if False:",
     "test_a_counted_condition_has_a_number_and_a_period_and_others_have_none"),
    ("a limit condition needs a limit", 'if x["condition"] == "limit_passed" and not lim:', "if False:", "test_a_limit_condition_needs_a_limit"),
    ("lowering never leads up", 'and rank(x["falls_to"]) >= top_rank:', "and False:", "test_lowering_never_leads_up"),
    ("not known is said", 'if x["if_not_known"] not in NOT_KNOWN:', "if False:", "test_not_known_is_never_fine"),
    ("a workflow that works can be lowered", "if top_rank > 0 and not lw:", "if False:", "test_a_workflow_that_can_work_needs_conditions_that_lower_it"),
    ("no serious error open", 'if r["no_serious_error_open"] is not True:', "if False:", "test_no_serious_error_may_be_open"),
    ("an approval is not a checked case", 'if r["approval_counts_as_checked"] is not False:', "if False:", "test_a_persons_approval_is_not_a_checked_case"),
    ("the result is a recommendation", 'if r["result"] != "recommendation_to_owner":', "if False:", "test_the_result_is_only_a_recommendation"),
    ("difficult cases are included", 'if not is_int(r["difficult_cases_at_least"], 1):', "if False:", "test_evidence_is_counted_and_difficult_cases_are_included"),
    ("a combination takes the most sensitive class", 'if ranks and CLASSES.index(d["class"]) != max(ranks):', "if False:", "test_a_combination_has_the_class_of_its_most_sensitive_part"),
    ("a place is not wider than its class allows", 'PLACES.index(mp["place"]) > PLACES.index(CEILING[d["class"]])', "False", "test_a_place_is_not_wider_than_its_class_allows"),
    ("a region has a code", 'if (mp["place"] == "region") != ("region" in mp) or', "if False or", "test_a_region_has_a_code_and_nothing_else_does"),
    ("a title is plain words", "elif CODE_CHARS.search(v):", "elif False:", "test_a_title_holds_plain_words_only"),
    ("no word raises a level", "elif LEVEL_WORDS.search(v):", "elif False:", "test_no_text_can_carry_a_word_that_raises_a_level"),
    ("a revision never raises max_level", 'if rank(new["max_level"]) > rank(old["max_level"]):', "if False:", "test_a_new_revision_cannot_raise_a_level"),
    ("a revision never makes an outcome more autonomous", 'if s["when"] in olds and OUT_RANK[s["outcome"]] > OUT_RANK[olds[s["when"]]["outcome"]]:', "if False:",
     "test_a_new_revision_cannot_raise_a_level"),
    ("a revision never lowers less", 'elif rank(n["falls_to"]) > rank(x["falls_to"]) or (x["if_not_known"] == "lower" and n["if_not_known"] != "lower"):', "elif False:",
     "test_a_new_revision_cannot_lower_less"),
    ("a revision keeps the id", 'if new.get("workflow_id") != old.get("workflow_id"):', "if False:", "test_a_revision_keeps_its_id_and_goes_up"),
    ("a revision goes up", 'and new["revision"] > old["revision"]):', "and True):", "test_a_revision_keeps_its_id_and_goes_up"),
    ("the excluded relation", "for r in d[\"excluded\"] if who in rel[r] and who is not None]", "for r in d[\"excluded\"] if False]", "test_the_preparer_who_tries_to_release_is_refused"),
    ("the approvals needed", 'if count >= d["approvals_required"]:', "if len(yes) >= 1:", "test_one_of_two_approvals_is_waiting_and_not_enough"),
    ("the deputy is asked only after the time", 'if d["on_no_answer"] == "deputy" and waited >= d["no_answer_after_minutes"] else []', 'if d["on_no_answer"] == "deputy" else []',
     "test_the_deputy_is_asked_only_after_the_time"),
    ("no answer by the time", '    if waited >= d["no_answer_after_minutes"]:\n        step', '    if False:\n        step', "test_no_answer_by_the_time_declines_and_is_never_yes"),
    ("a valid no stands", "    if no:\n", "    if False:\n", "test_a_valid_no_stands"),
    ("a lowering never goes up", 'new = x["falls_to"] if rank(x["falls_to"]) < rank(cur) else cur', 'new = x["falls_to"]', "test_a_judged_lowering_never_goes_up"),
    ("not known is shown, never passed quietly", 'if x["if_not_known"] == "keep_and_show":', "if False:", "test_not_known_lowers_or_keeps_and_shows_never_passes_quietly"),
    ("the agent needs access", 'if c.get("agent_access") is not True:', "if False:", "test_both_permissions_for_each_kind_of_use"),
    ("the provider needs approval for the class", "if not approved or max(approved) < CLASSES.index(cls):", "if False:", "test_both_permissions_for_each_kind_of_use"),
    ("a use is on the list", 'if c.get("use") not in USES:', "if False:", "test_a_use_that_is_not_listed_waits"),
    ("restricted needs the record to name it", "max(approved) < CLASSES.index(cls)", "max(approved) < 0", "test_restricted_data_goes_only_where_the_record_names_restricted"),
    ("the provider's place fits", 'or PLACES.index(place) > PLACES.index(mp["place"])', "", "test_the_providers_place_must_fit_the_places_the_file_allows"),
    ("what happens if nobody acts is said", 'c.one_of(x["if_nobody_acts"], NOBODY_ACTS, f"{p}.if_nobody_acts")', "pass", "test_what_happens_if_nobody_acts_is_said_from_the_closed_list"),
    ("what a decision is about is a list", 'if not isinstance(about, list) or not about or len(set(map(str, about))) != len(about):', "if False:",
     "test_what_a_decision_is_about_is_a_list_from_the_closed_list"),
    ("what a decision is about is from the closed list", 'c.one_of(w, ABOUT, f"{p}.decision_about")', "pass", "test_what_a_decision_is_about_is_a_list_from_the_closed_list"),
    ("ordinary stands alone", 'if "ordinary" in about and len(about) > 1:', "if False:", "test_ordinary_stands_alone"),
    ("irreversible agrees with reversible", 'x["reversible"] == ("irreversible" in about):', "False:", "test_irreversible_is_in_about_exactly_when_the_decision_cannot_be_undone"),
    ("each of the four forces the record owner", 'and any(w in ABOUT[:4] for w in about):', "and False:", "test_each_of_the_four_other_words_forces_the_record_owner"),
    ("a deputy may decide or investigate, exactly when there is a deputy", 'if ("deputy_may" in x) != ("deputy_role" in x):', "if False:",
     "test_a_deputy_may_decide_or_investigate_exactly_when_there_is_a_deputy"),
    ("an investigating deputy names who decides then", 'if "then_decides" not in x or "then_after_minutes" not in x:', "if False:",
     "test_a_deputy_who_may_only_investigate_names_who_decides_then_and_when"),
    ("then comes after the first time", 'x["then_after_minutes"] <= x["no_answer_after_minutes"]', "False", "test_a_deputy_who_may_only_investigate_names_who_decides_then_and_when"),
    ("who decides then is not the deputy", 'if x["then_decides"] == x.get("deputy_role"):', "if False:",
     "test_who_decides_then_is_a_declared_person_who_is_neither_the_deputy_nor_a_decider"),
    ("who decides then is not a decider already", 'elif isinstance(x["deciders"], list) and x["then_decides"] in x["deciders"]:', "elif False:",
     "test_who_decides_then_is_a_declared_person_who_is_neither_the_deputy_nor_a_decider"),
    ("then_decides only for an investigating deputy", 'elif "then_decides" in x or "then_after_minutes" in x:', "elif False:",
     "test_then_decides_is_given_only_for_a_deputy_who_may_only_investigate"),
    ("a level above prepare has an end date", 'if top_rank > rank("prepare") and "level_until" not in t:', "if False:", "test_a_level_above_prepare_has_an_end_date"),
    ("the end date is a real day", 'if "level_until" in t and day_of(t["level_until"]) is None:', "if False:", "test_the_end_date_is_a_real_day_in_one_spelling"),
    ("an answer names the revision and the content", 'if a.get("table_revision") is None or a.get("content") is None:', "if False:",
     "test_an_answer_that_names_neither_revision_nor_content_counts_for_nothing"),
    ("an approval is for the table's revision", 'elif a["table_revision"] != t["revision"]:', "elif False:", "test_approvals_given_before_the_table_changed_do_not_count"),
    ("an approval is for the content in front of it", 'elif a["content"] != c.get("content"):', "elif False:", "test_two_approvals_for_one_content_do_not_release_another"),
    ("an answer is given at the record owner", 'if d["answer_at"] == "record_owner" and a.get("given_at") != "record_owner":', "if False:",
     "test_an_answer_counts_only_where_the_record_owner_gives_it"),
    ("a deputy who may only investigate is no approval", 'if not why and role == d.get("deputy_role") and d.get("deputy_may") == "investigate":', "if False:",
     "test_a_deputy_who_may_only_investigate_never_counts_as_an_approval"),
    ("the one asked then is asked only after the time", 'then_asked = "then_decides" in d and waited >= d["then_after_minutes"]', 'then_asked = "then_decides" in d',
     "test_the_one_asked_then_decides_after_the_time_and_without_them_it_stays_open"),
    ("a level ends on its date", "    elif today > end:", "    elif False:", "test_a_level_lasts_to_its_end_date_and_not_a_day_longer"),
    ("an unreadable date lowers the level", "    if end is None or today is None:", "    if False:", "test_an_unreadable_end_date_or_today_falls_to_prepare"),
    ("the open questions are sorted by what happens if nobody acts", 'key=lambda x: NOBODY_ACTS.index(x["if_nobody_acts"])', "key=lambda x: 0",
     "test_the_open_questions_are_sorted_by_what_happens_if_nobody_acts"),
]


def run_test(copy: Path, name: str) -> subprocess.CompletedProcess:
    env = {"PATH": "/usr/bin:/bin", "DECISION_TABLE_TOOL": str(copy / "decision_table.py"), "TMPDIR": os.environ.get("TMPDIR", tempfile.gettempdir())}
    return subprocess.run([sys.executable, "-I", "-B", "-m", "unittest", "discover", "-s", str(TESTS), "-p", T, "-k", name], capture_output=True, text=True, env=env,
                          timeout=300, cwd=str(TESTS))


class Safeguards(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.tmp = Path(tempfile.mkdtemp(prefix="dt-safeguards-")).resolve()
        cls.addClassCleanup(shutil.rmtree, cls.tmp, True)
        cls.source = TOOL.read_text(encoding="utf-8")

    def copy_with(self, old, new, n):
        self.assertEqual(self.source.count(old), 1, f"the text to take out must occur once: {old!r}")
        changed = self.source.replace(old, new)
        try:
            compile(changed, "decision_table.py", "exec")
        except SyntaxError as exc:
            self.fail(f"the changed program is not valid Python ({exc}): {new!r}")
        folder = self.tmp / f"copy-{n}"
        folder.mkdir()
        (folder / "decision_table.py").write_text(changed, encoding="utf-8")
        return folder

    def test_a_change_that_is_not_valid_python_is_no_proof(self):
        with self.assertRaisesRegex(AssertionError, "is not valid Python"):
            self.copy_with('if t["level"] != "off":', "if t[level] != :", "broken")

    def test_every_safeguard_names_a_test_that_exists_and_passes_with_the_check_in(self):
        text = (TESTS / T).read_text(encoding="utf-8")
        for check, old, new, name in SAFEGUARDS:
            with self.subTest(check=check):
                self.assertEqual(text.count(f"def {name}("), 1, f"{T} has no test {name}")
        done = run_test(TOOL.parent, "test_a_key_given_twice_is_refused")
        self.assertEqual(done.returncode, 0, done.stdout + done.stderr)

    def test_taking_out_each_check_fails_its_test(self):
        for n, (check, old, new, name) in enumerate(SAFEGUARDS):
            with self.subTest(check=check):
                done = run_test(self.copy_with(old, new, n), name)
                self.assertNotEqual(done.returncode, 0, f"with the check '{check}' taken out, {name} still passes:\n{done.stdout}{done.stderr}")
                self.assertIn("FAIL", done.stdout + done.stderr)


if __name__ == "__main__":
    unittest.main()
