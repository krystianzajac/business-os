"""Each check of the quotes program is a safeguard that a named test needs: take the check out of a copy of the program, and that test must fail.

A test that still passes with its check removed tests nothing. Each row below is one check, the exact text that is changed in a copy of `quotes.py` (it must occur once), what
it becomes, and the test of `test_quotes.py` that has to fail. The real program is never touched.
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
TOOLS = ROOT / "blueprint-contract" / "tools"
TESTS = ROOT / "tests"
FILE = "test_quotes.py"
CITED, HEADER, FORM = ("test_a_draft_without_one_well_formed_sources_cited_line_has_nothing_to_check", "test_the_quotes_line_and_the_quote_lines_must_name_the_same_quotes",
                       "test_a_name_twice_or_a_line_that_is_not_in_the_form_is_refused_by_its_place")
EDGES = "test_a_quote_cannot_begin_or_end_inside_a_number_or_a_word"
NUMBERS = "test_a_sign_a_decimal_point_and_a_comma_make_another_number"
DAMAGED = "test_a_sheet_with_a_result_or_a_key_that_the_program_never_writes_is_damaged_although_its_revision_fits"
HAND = "test_a_sheet_edited_by_hand_is_damaged"
NOT_CITED = "test_a_quote_from_a_source_that_is_not_cited_is_refused_and_one_from_another_cited_source_is_not_found"
SHORT = "test_a_quote_that_is_too_short_is_refused_and_a_long_one_is_not_a_quote"
INVISIBLE = "test_a_quote_with_an_invisible_or_control_character_is_refused"
SPACES = "test_line_breaks_runs_of_spaces_tabs_and_unusual_spaces_do_not_matter_on_either_side"
LOOK = "test_look_alike_letters_from_another_alphabet_do_not_match_in_either_direction"
CANNOT = "test_a_source_whose_text_the_program_does_not_hold_is_cannot_check_and_never_a_pass"
HELD = "test_numbers_that_the_quote_holds_raise_nothing_even_in_another_spelling_of_the_line"

SAFEGUARDS = [  # (the check, text in quotes.py, what it becomes with the check taken out, the test that must fail)
    ("a draft needs one well formed line of sources cited", "    if cited is None:", "    if False:", CITED),
    ("a draft has exactly one line of quotes", "    if len(found) != 1:", "    if False:", HEADER),
    ("the names of the quotes line are each once", "if len(set(names)) != len(names):", "if False:", HEADER),
    ("a quote line is in the form, and its words and statement do not hold the divider", "if head is None or rest.count(END) != 1:", "if head is None:", FORM),
    ("a quote is given once", '        elif head[1] in {q["name"] for q in quotes}:', "        elif False:", FORM),
    ("every name on the quotes line has a line", 'for n in names if n not in {q["name"] for q in quotes}]', "for n in names if False]", HEADER),
    ("every quote line is named on the quotes line", 'for q in quotes if q["name"] not in names]', "for q in quotes if False]", HEADER),
    ("there are at most so many quotes", "    if len(quotes) > MAX_QUOTES:", "    if False:", "test_more_quotes_than_the_limit_is_refused"),
    ("a quote's source must be cited", "    if source not in cited:", "    if False:", NOT_CITED),
    ("a quote is not longer than the limit", "    if len(raw) > MAX_QUOTE:", "    if False:", SHORT),
    ("a quote has no invisible, control or unassigned character", 'if any(unicodedata.category(c)[0] == "C" and not c.isspace() for c in raw):', "if False:", INVISIBLE),
    ("white space in a quote is not a control character", 'unicodedata.category(c)[0] == "C" and not c.isspace() for c in raw', 'unicodedata.category(c)[0] == "C" for c in raw', SPACES),
    ("a quote has at least so many words", "len(quote.split(\" \")) < MIN_WORDS", "False", SHORT),
    ("a quote has at least so many characters", "len(quote) < MIN_CHARS", "False", SHORT),
    ("a quote that stands in several places is refused", "    if several:", "    if False:", "test_a_quote_that_stands_in_several_places_is_refused_even_when_they_overlap"),
    ("places that overlap are several places", 'return re.compile("(?=" + before', 'return re.compile("(" + before', "test_a_quote_that_stands_in_several_places_is_refused_even_when_they_overlap"),
    ("a place that a word edge rejects is no place", "    found = [m.start() for _, m in zip(range(2), edges(quote).finditer(norm, first))]", "    found = [first, first + 1]", "test_a_place_that_a_boundary_rule_rejects_does_not_count_as_a_second_place"),
    ("a quote that is not in the text is not found", "    if start is None:", "    if False:", "test_a_quote_that_is_not_in_the_text_is_not_found_and_stops_the_item"),
    ("letter case is kept", ".translate(MARKS))", ".translate(MARKS).lower())", "test_a_difference_in_letter_case_is_a_difference"),
    ("letters that can be written two ways are one letter (composition)", 'unicodedata.normalize("NFC", text)', "text", "test_letters_that_can_be_written_in_two_ways_are_the_same_letter"),
    ("compatibility forms (full width digits) are other characters", 'unicodedata.normalize("NFC", text)', 'unicodedata.normalize("NFKC", text)', LOOK),
    ("typographic quotation marks are made straight", "text).translate(MARKS))", "text))", "test_typographic_quotation_marks_and_apostrophes_do_not_matter_on_either_side"),
    ("runs of white space are one space", 'return WHITE.sub(" ", unicodedata.normalize("NFC", text).translate(MARKS))', 'return unicodedata.normalize("NFC", text).translate(MARKS)', SPACES),
    ("a quote does not begin inside a word", r"(?<![\w\-])(?<!\w')", r"(?<![\-])(?<!\w')", EDGES),
    ("a quote does not begin after a hyphen", r"(?<![\w\-])(?<!\w')", r"(?<![\w])(?<!\w')", EDGES),
    ("a quote does not begin after an apostrophe inside a word", r"(?<![\w\-])(?<!\w')", r"(?<![\w\-])", EDGES),
    ("a number does not begin after a point, a comma, a slash, a plus or a currency sign", 'rf"(?<![.,/+{CURRENCY}])" if first.isdigit() else ""', '"" if first.isdigit() else ""', EDGES),
    ("a number does not begin after a currency sign", "(?<![.,/+{CURRENCY}])", "(?<![.,/+])", EDGES),
    ("a quote that begins with a sign does not begin inside a number", 'elif first in "-+.,":', "elif False:", EDGES),
    ("a quote does not end inside a word", r"(?![\w\-])(?!'\w)", r"(?![\-])(?!'\w)", EDGES),
    ("a quote does not end before a hyphen", r"(?![\w\-])(?!'\w)", r"(?![\w])(?!'\w)", EDGES),
    ("a quote does not end before an apostrophe inside a word", r"(?![\w\-])(?!'\w)", r"(?![\w\-])", EDGES),
    ("a number does not end before a percent sign or a slash", r"(?![%/])", "", EDGES),
    ("a number does not end before a decimal part", r"(?![.,]\d)", "", EDGES),
    ("a source without a record gives no text", "except (OSError, CA.Unreadable):", "except ZeroDivisionError:", CANNOT),
    ("a record is not read when it is larger than the limit", "if path.lstat().st_size > 4 * MAX_TEXT:", "if False:", "test_a_record_far_larger_than_the_limit_is_cannot_check_and_is_not_read"),
    ("a record has a revision", "not CA.revision_value(revision) or ", "", CANNOT),
    ("a revision is one plain line", " or not CA.line_text(str(revision))", "", "test_a_revision_that_is_not_one_plain_line_is_cannot_check_so_it_cannot_close_the_block"),
    ("a text must be text", 'not isinstance(doc.get("text"), str) or ', "", CANNOT),
    ("a text is not empty", ' or not doc["text"].strip()', "", CANNOT),
    ("a text is not larger than the limit", 'if len(doc["text"]) > MAX_TEXT:', "if False:", "test_a_text_larger_than_the_limit_is_cannot_check_and_not_read"),
    ("a quote that was refused or not found stops the item", 'return 1 if results & {"NOT FOUND", "REFUSED"}', 'return 1 if results & {"NOT FOUND"}', NOT_CITED),
    ("a quote that cannot be checked is never a pass", 'else 3 if "CANNOT CHECK" in results else 0', "else 0", "test_exit_codes_one_for_a_quote_that_stops_the_item_three_for_one_that_cannot_be_checked_and_zero_only_when_all_are_found"),
    ("a number of the statement is named", 'n not in held[e["statement"]] and ', "", HELD),
    ("the numbers of several quotes for one statement are held together", 'n not in held[e["statement"]]', 'n not in numbers(normal(e["quote"]))', "test_two_quotes_for_one_statement_hold_its_numbers_together"),
    ("a figure of the figures program is not named", " and n not in figures", "", "test_a_figure_that_the_figures_program_states_in_the_draft_is_not_named"),
    ("a number that the source has elsewhere is said to be there", '"elsewhere": n in elsewhere', '"elsewhere": False', "test_a_number_that_is_in_the_source_elsewhere_is_said_to_be_there"),
    ("only a quote that was found has numbers named", '        if e["result"] == "FOUND":\n            elsewhere =', '        if True:\n            elsewhere =', "test_a_quote_that_stops_the_item_has_no_numbers_warned"),
    ("a sign is part of a number", r"(?<![\w.,])[-+]?\d+", r"(?<![\w.,])\d+", NUMBERS),
    ("a number does not begin inside another", r"(?<![\w.,])[-+]?", "[-+]?", "test_a_date_is_a_set_of_numbers_that_the_quote_must_hold_too"),
    ("a minus sign is a minus sign", 'NUMBER.findall(text.replace("\\u2212", "-"))', "NUMBER.findall(text)", NUMBERS),
    ("the line of a place is counted", 'lines += run.group().count("\\n")', "lines += 0", "test_a_quote_that_is_in_the_text_is_found_with_the_line_it_starts_on"),
    ("the item is one plain line", " or not CA.line_text(args.item)", "", "test_the_item_and_the_time_must_be_plain"),
    ("the time is a time", " or not CA.TIME.fullmatch(args.now)", "", "test_the_item_and_the_time_must_be_plain"),
    ("the ID of a sheet is its own kind", "if not SHEET_ID.fullmatch(args.id) or not CA.line_text(args.item)", "if not CA.line_text(args.item)", "test_the_id_is_quotes_or_quotes_and_a_name"),
    ("the ID of a sheet that is checked is its own kind", '    if not SHEET_ID.fullmatch(args.id):\n            raise Refused("the ID is `quotes` or `quotes-` and a name")', "    if False:\n            raise Refused(\"x\")", "test_check_takes_only_an_id_of_a_sheet"),
    ("a damaged draft is refused", "        if found is None:\n            raise Refused(\"the draft is damaged", "        if False:\n            raise Refused(\"the draft is damaged", "test_a_draft_that_is_damaged_cannot_be_read_or_is_refused"),
    ("a cited source without a quote is listed", '"without_quote": [n for n in cited if n not in quoted]', '"without_quote": []', "test_a_cited_source_that_has_no_quote_is_listed_and_is_not_refused"),
    ("the time is not part of the revision", 'SHEET_FIELDS - {"time", "revision"}', 'SHEET_FIELDS - {"revision"}', "test_the_sheet_has_a_revision_the_program_forms_from_what_it_says_and_never_from_the_time"),
    ("a sheet's content must give its revision", ' and doc["revision"] == revision_of(body_of(doc))', "", HAND),
    ("a sheet has exactly its fields", "set(doc) == SHEET_FIELDS and ", "", DAMAGED),
    ("a sheet is of its kind", 'doc["kind"] == "quotes" and ', "", DAMAGED),
    ("an entry has exactly its fields", "set(e) == ENTRY_FIELDS and ", "", DAMAGED),
    ("an entry has a result of the four", 'e["result"] in RESULTS and ', "", DAMAGED),
    ("the lists of a sheet are lists of text", 'ok = ok and all(isinstance(doc[k], list) and all(isinstance(x, str) for x in doc[k]) for k in ("cited", "figures", "without_quote"))', "ok = ok", DAMAGED),
    ("a source that moved is named", '        if old["source_revision"] != new["source_revision"]:', "        if False:", "test_check_says_unchanged_and_then_names_a_source_that_moved"),
    ("a text that changed under one revision is found", "for k in sorted(ENTRY_FIELDS - {\"source_revision\"}) if old[k] != new[k]]", "for k in () if old[k] != new[k]]", "test_check_finds_a_text_that_changed_under_the_same_revision"),
    ("another draft is found", 'if found is None or found[1] != doc["draft_sha256"]:', "if False:", "test_check_with_another_draft_or_a_changed_quote_line_says_so"),
]


def run_test(copy: Path, name: str) -> subprocess.CompletedProcess:
    env = {"PATH": "/usr/bin:/bin", "QUOTES_TOOL": str(copy / "quotes.py"), "TMPDIR": os.environ.get("TMPDIR", tempfile.gettempdir())}
    return subprocess.run([sys.executable, "-I", "-B", "-m", "unittest", "discover", "-s", str(TESTS), "-p", FILE, "-k", name], capture_output=True, text=True, env=env, timeout=600, cwd=str(TESTS))


class Safeguards(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.tmp = Path(tempfile.mkdtemp(prefix="quotes-safeguards-")).resolve()
        cls.addClassCleanup(shutil.rmtree, cls.tmp, True)
        cls.source = (TOOLS / "quotes.py").read_text(encoding="utf-8")

    def copy_with(self, old, new, n):
        self.assertEqual(self.source.count(old), 1, f"the text to take out must occur once in quotes.py: {old!r}")
        folder = self.tmp / f"copy-{n}"
        folder.mkdir()
        for p in TOOLS.glob("*.py"):
            shutil.copy(p, folder / p.name)
        (folder / "quotes.py").write_text(self.source.replace(old, new), encoding="utf-8")
        return folder

    def test_every_safeguard_names_a_test_that_exists_and_passes_with_the_check_in(self):
        names = {name for *_, name in SAFEGUARDS}
        text = (TESTS / FILE).read_text(encoding="utf-8")
        for name in sorted(names):
            self.assertEqual(text.count(f"def {name}("), 1, f"{FILE} has no test {name}")
        for name in sorted(names):
            done = run_test(TOOLS, name)
            self.assertEqual(done.returncode, 0, f"{name} fails with the real program:\n{done.stdout}{done.stderr}")

    def test_taking_out_each_check_fails_its_test(self):
        for n, (check, old, new, name) in enumerate(SAFEGUARDS):
            with self.subTest(check=check):
                done = run_test(self.copy_with(old, new, n), name)
                self.assertNotEqual(done.returncode, 0, f"with the check '{check}' taken out, {name} still passes:\n{done.stdout}{done.stderr}")
                self.assertIn("FAIL", done.stdout + done.stderr)


if __name__ == "__main__":
    unittest.main()
