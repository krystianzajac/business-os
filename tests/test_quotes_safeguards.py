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

from caught import does_not_start, not_proved

ROOT = Path(__file__).resolve().parent.parent
TOOLS = ROOT / "blueprint-contract" / "tools"
TESTS = ROOT / "tests"
FILE = "test_quotes.py"
CITED, HEADER, FORM = ("test_a_draft_without_one_well_formed_sources_cited_line_has_nothing_to_check", "test_the_quotes_line_and_the_quote_lines_must_name_the_same_quotes",
                       "test_a_name_twice_or_a_line_that_is_not_in_the_form_is_refused_by_its_place")
PART = "test_a_part_of_a_sentence_is_not_found_whatever_the_edge_looks_like"
LINEBREAK = "test_a_single_line_break_is_no_boundary_and_a_blank_line_is"
ABBREVIATION = "test_an_abbreviation_or_a_number_before_a_point_does_not_end_a_sentence_when_a_digit_or_lower_case_follows"
POINT = "test_a_point_that_is_part_of_a_number_or_follows_an_abbreviation_does_not_end_a_quote_and_an_opening_mark_does_not_hide_a_continuation"
CLOSING = "test_closing_marks_belong_to_the_sentence_and_a_question_or_exclamation_ends_it"
SCRIPTS = "test_sentences_of_other_scripts_end_at_their_own_marks"
TWOSPELLINGS = "test_two_spellings_of_one_statement_are_one_statement_for_the_count_and_for_the_numbers"
OWN = "test_a_sentence_that_starts_with_the_letters_quote_is_the_drafts_own_text_and_a_line_that_is_a_quote_line_must_be_in_the_form"
CAP = "test_a_draft_with_a_huge_number_of_names_and_quote_lines_is_refused_while_it_is_read_and_within_the_time_limit"
ROWPART = "test_a_part_of_a_table_row_is_never_found_even_when_a_cell_holds_whole_sentences"
MARKS = "test_a_closing_or_opening_mark_belongs_to_the_sentence_in_every_script"
NORMALISED = "test_numbers_are_taken_from_the_statement_as_it_is_normalised_so_a_double_space_changes_nothing"
LONG = "test_a_long_quote_of_few_words_is_enough_and_a_single_long_word_with_a_case_is_not"
NUMBERS = "test_a_sign_a_decimal_point_and_a_comma_make_another_number"
DAMAGED = "test_a_sheet_with_a_result_or_a_key_that_the_program_never_writes_is_damaged_although_its_revision_fits"
HAND = "test_a_sheet_edited_by_hand_is_damaged"
NOT_CITED = "test_a_quote_from_a_source_that_is_not_cited_is_refused_and_one_from_another_cited_source_is_not_found"
SHORT = "test_a_quote_that_is_too_short_is_refused_and_one_that_is_too_long_is_not_a_quote"
INVISIBLE = "test_a_quote_with_an_invisible_or_control_character_is_refused"
SPACES = "test_line_breaks_runs_of_spaces_tabs_and_unusual_spaces_do_not_matter_on_either_side"
LOOK = "test_look_alike_letters_from_another_alphabet_do_not_match_in_either_direction"
CANNOT = "test_a_source_whose_text_the_program_does_not_hold_is_cannot_check_and_never_a_pass"
PERCENT = "test_a_percent_sign_and_a_currency_sign_are_part_of_the_number"
SPACED = "test_the_same_number_in_another_spacing_is_the_same_number"
HELD = "test_numbers_that_the_quote_holds_raise_nothing_even_in_another_spelling_of_the_line"

SAFEGUARDS = [  # (the check, text in quotes.py, what it becomes with the check taken out, the test that must fail)
    ("a draft needs one well formed line of sources cited", "    if cited is None:", "    if False:", CITED),
    ("a draft has exactly one line of quotes", "    if len(found) != 1:", "    if False:", HEADER),
    ("the names of the quotes line are each once", "if len(set(names)) != len(names):", "if False:", HEADER),
    ("a quote line is in the form, and its words and statement do not hold the divider", "if head is None or rest.count(END) != 1:", "if head is None:", FORM),
    ("a quote's source must be cited", "    if source not in cited:", "    if False:", NOT_CITED),
    ("a quote that stands in several places is refused", "    if several:", "    if False:", "test_a_quote_that_stands_in_several_places_is_refused"),
    ("a quote that is not in the text is not found", "    if start is None:", "    if False:", "test_a_quote_that_is_not_in_the_text_is_not_found_and_stops_the_item"),
    ("runs of white space are one space", 'return WHITE.sub(" ", unicodedata.normalize("NFC", text).translate(MARKS))', 'return unicodedata.normalize("NFC", text).translate(MARKS)', SPACES),
    ("a source without a record gives no text", "except (OSError, CA.Unreadable):", "except ZeroDivisionError:", CANNOT),
    ("a record is not read when it is larger than the limit", "if path.lstat().st_size > 4 * MAX_TEXT:", "if False:", "test_a_record_far_larger_than_the_limit_is_cannot_check_and_is_not_read"),
    ("a record has a revision", "not CA.revision_value(revision) or ", "", CANNOT),
    ("a revision is one plain line", " or not CA.line_text(str(revision))", "", "test_a_revision_that_is_not_one_plain_line_is_cannot_check_so_it_cannot_close_the_block"),
    ("a text must be text", 'not isinstance(doc.get("text"), str) or ', "", CANNOT),
    ("a text is not empty", ' or not doc["text"].strip()', "", CANNOT),
    ("a text is not larger than the limit", 'if len(doc["text"]) > MAX_TEXT:', "if False:", "test_a_text_larger_than_the_limit_is_cannot_check_and_not_read"),
    ("a quote that was refused or not found stops the item", 'return 1 if results & {"NOT FOUND", "REFUSED"}', 'return 1 if results & {"NOT FOUND"}', NOT_CITED),
    ("a quote that cannot be checked is never a pass", 'else 3 if "CANNOT CHECK" in results else 0', "else 0", "test_exit_codes_one_for_a_quote_that_stops_the_item_three_for_one_that_cannot_be_checked_and_zero_only_when_all_are_found"),
    ("a figure of the figures program is not named", " and n not in figures", "", "test_a_figure_that_the_figures_program_states_in_the_draft_is_not_named"),
    ("a number that the source has elsewhere is said to be there", '"elsewhere": n in elsewhere', '"elsewhere": False', "test_a_number_that_is_in_the_source_elsewhere_is_said_to_be_there"),
    ("only a quote that was found has numbers named", '        if e["result"] == "FOUND":\n            elsewhere =', '        if True:\n            elsewhere =', "test_a_quote_that_stops_the_item_has_no_numbers_warned"),
    ("a number does not begin inside another", r"(?<![\w.,])[-+]?", "[-+]?", "test_a_date_is_a_set_of_numbers_that_the_quote_must_hold_too"),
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
    ("a text that changed under one revision is found", "for k in sorted(ENTRY_FIELDS - {\"source_revision\"}) if old[k] != new[k]]", "for k in () if old[k] != new[k]]", "test_check_finds_a_text_that_changed_under_the_same_revision"),
    ("another draft is found", 'if found is None or found[1] != doc["draft_sha256"]:', "if False:", "test_check_with_another_draft_or_a_changed_quote_line_says_so"),
    ("a sign is part of a number", 'rf"(?<![\\w.,])[-+]?(?:{SIGN}\\s?)?[-+]?\\d+', 'rf"(?<![\\w.,])(?:{SIGN}\\s?)?\\d+', NUMBERS),
    ("a minus sign is a minus sign", 'for m in NUMBER.finditer(text.replace("\\u2212", "-"))', "for m in NUMBER.finditer(text)", NUMBERS),
    ("a list mark is not part of a line", 'LIST_MARK.sub("", line.strip(" \\t\\r"))', 'line.strip(" \\t\\r")', "test_a_statement_is_accepted_as_a_list_item_in_any_of_the_usual_marks_and_in_the_one_form"),
    ("a statement that was refused stays refused when a sheet is checked", 'if e["reason"] != NOT_WHOLE}', "if True}", "test_the_check_of_a_sheet_keeps_a_refusal_of_a_statement"),
    ("a percent sign is part of a number", r"(?:\s?%|\s?{SIGN})?", r"(?:\s?{SIGN})?", PERCENT),
    ("a space before a percent sign does not make another number", r"(?:\s?%|", r"(?:%|", SPACED),
    ("a currency sign before a number is part of it", r"(?:{SIGN}\s?)?[-+]?\d+", r"[-+]?\d+", PERCENT),
    ("a space after a currency sign does not make another number", r"(?:{SIGN}\s?)?[-+]?\d+", r"(?:{SIGN})?[-+]?\d+", SPACED),
    ("a currency sign after a number is part of it", r'|\s?{SIGN})?")', r')?")', PERCENT),
    ("a space before a currency sign after a number does not make another number", r'|\s?{SIGN})?")', r'|{SIGN})?")', SPACED),
    ("a code of three capital letters is a currency", 'SIGN = f"(?:[{CURRENCY}]|{CODE})"', 'SIGN = f"(?:[{CURRENCY}])"', PERCENT),
    ("the near misses of a search are limited", "        if budget.left < 0:", "        if False:", "test_a_hostile_text_of_near_misses_uses_up_the_budget_and_is_cannot_check_within_the_time_limit_and_not_found_hides_nothing"),
    ("a quote that is not found is never hidden by one that cannot be checked", 'return 1 if results & {"NOT FOUND", "REFUSED"} else 3 if "CANNOT CHECK" in results else 0',
     'return 3 if "CANNOT CHECK" in results else 1 if results & {"NOT FOUND", "REFUSED"} else 0', "test_a_quote_that_is_not_found_is_never_hidden_by_one_that_cannot_be_checked"),
    ("a quote is given once", "        elif head[1] in seen:", "        elif False:", FORM),
    ("every name on the quotes line has a line", "for n in names if n not in seen]", "for n in names if False]", HEADER),
    ("every quote line is named on the quotes line", 'for q in quotes if q["name"] not in wanted]', "for q in quotes if False]", HEADER),
    ("there are at most so many quotes, counted as the lines are read", "        elif len(quotes) >= MAX_QUOTES:", "        elif False:", CAP),
    ("the names of the quotes line are counted before they are listed", "    if found[0].count(\", \") >= MAX_QUOTES:", "    if False:", CAP),
    ("the wrong lines that are named are few", "        if len(problems) > 20:", "        if False:", "test_a_draft_with_a_huge_number_of_wrong_lines_names_the_first_ones_and_stops"),
    ("one key for a statement", "    return normal(statement).strip()", "    return statement", TWOSPELLINGS),
    ("the count of statements uses the key", "len({key(e['statement']) for e in doc['quotes']})", "len({e['statement'] for e in doc['quotes']})", TWOSPELLINGS),
    ("the line of a place is the line of its unit", "return lines[bisect_right(starts, start) - 1]", "return lines[0]", "test_a_quote_that_is_in_the_text_is_found_with_the_line_it_starts_on"),
    ("a line of the draft is read in the one form", 'own.add(key(LIST_MARK.sub("", line.strip(" \\t\\r"))))', 'own.add(LIST_MARK.sub("", line.strip(" \\t\\r")))', "test_a_statement_is_accepted_as_a_list_item_in_any_of_the_usual_marks_and_in_the_one_form"),
    ("only a quote line in the form is no line of the draft's own text", "        if not QUOTE_LINE.match(line):", '        if not line.startswith("Quote"):', OWN),
    ("the line that names the quotes is no line of the draft's own text", "            if not QUOTES_LINE.match(line):", "            if True:", "test_a_statement_that_is_only_in_the_quote_lines_or_nowhere_is_refused"),
    ("a quote has the words of a sentence or twenty characters at least", "(len(quote.split(\" \")) >= MIN_WORDS and len(quote) >= MIN_CHARS)", "(len(quote) >= MIN_CHARS)", LONG),
    ("a quote has at least so many words", "(len(quote.split(\" \")) >= MIN_WORDS and len(quote) >= MIN_CHARS)", "(len(quote.split(\" \")) >= MIN_WORDS)", SHORT),
    ("a long quote of few words is enough", "len(quote) >= MIN_ANY or ", "", LONG),
    ("a script without spaces and letter case has a shorter minimum", "(unspaced and len(quote) >= MIN_UNSPACED)", "(False and len(quote) >= MIN_UNSPACED)", SCRIPTS),
    ("a word with a letter case is not a script without spaces", " and not any(c.isupper() or c.islower() for c in quote)", "", LONG),
    ("a paragraph is the lines up to a blank line", "        if not line.strip():", "        if False:", LINEBREAK),
    ("a single line break is no boundary", "            held.append(line)\n    flush()\n    return", "            held.append(line)\n            flush()\n    flush()\n    return", LINEBREAK),
    ("a paragraph separator is a blank line", '.replace("\\u2029", "\\n\\n")', "", LINEBREAK),
    ("a table row is a unit of its own", '        elif " | " in line:', "        elif False:", "test_a_quote_of_a_table_row_must_hold_the_whole_row"),
    ("the start of the text is a sentence start", '    if p == 0 or text[p - 1] == "\\n":', "    if False:", "test_the_whole_sentence_is_found_and_the_reason_for_a_part_is_said"),
    ("a space before a sentence is passed over", "    q -= spaced", "    q -= 0", CLOSING),
    ("closing marks before a sentence start are passed over", "    q -= spaced\n    while q >= 0 and text[q] in CLOSERS:", "    q -= spaced\n    while False:", "test_closing_marks_before_a_sentence_start_are_skipped_too"),
    ("closing marks after a sentence end belong to it", "    q = end - 1\n    while q >= 0 and text[q] in CLOSERS:", "    q = end - 1\n    while False:", CLOSING),
    ("a mark of another script ends a sentence at the start", "    return text[q] in UNSPACED_ENDS or (spaced and", "    return (spaced and", SCRIPTS),
    ("a mark of another script ends a sentence at the end", "    return text[q] in UNSPACED_ENDS or (text[q] in SPACED_ENDS and", "    return (text[q] in SPACED_ENDS and", SCRIPTS),
    ("a lower-case letter after a point is no new sentence at the start", "and opens(text, p))", ")", ABBREVIATION),
    ("a lower-case letter after a point is no new sentence at the end", ' and text[end] == " " and opens(text, end + 1))', ' and text[end] == " ")', POINT),
    ("a point must be followed by a space to end a sentence", ' and text[end] == " " and opens(text, end + 1))', " and opens(text, end + 1))", POINT),
    ("a lower-case letter continues a sentence", "text[p].islower() or ", "", ABBREVIATION),
    ("a digit continues a sentence", " or text[p].isdigit()", "", ABBREVIATION),
    ("an opening mark does not hide a continuation", "    while p < len(text) and text[p] in OPENERS:", "    while False:", POINT),
    ("the reason says that the words are there but not whole sentences", "        near = True", "        near = False", "test_the_whole_sentence_is_found_and_the_reason_for_a_part_is_said"),
    ("whole sentences that overlap are several places", "        start = p + 1", "        start = p + len(quote)", "test_whole_sentences_that_overlap_are_several_places"),
    ("the SHA-256 of a text is kept", '        self.sha[name] = hashlib.sha256(doc["text"].encode("utf-8")).hexdigest()', "        pass", "test_check_names_a_text_that_changed_under_one_revision_even_when_every_quote_still_stands"),
    ("letter case is kept", '.translate(MARKS).replace("\\r\\n", "\\n")', '.translate(MARKS).lower().replace("\\r\\n", "\\n")', "test_a_difference_in_letter_case_is_a_difference"),
    ("letters that can be written two ways are one letter (composition)", 'unicodedata.normalize("NFC", raw).translate(MARKS)', "raw.translate(MARKS)", "test_letters_that_can_be_written_in_two_ways_are_the_same_letter"),
    ("compatibility forms (full width digits) are other characters", 'unicodedata.normalize("NFC", raw).translate(MARKS)', 'unicodedata.normalize("NFKC", raw).translate(MARKS)', LOOK),
    ("typographic quotation marks of the text are made straight", '.translate(MARKS).replace("\\r\\n", "\\n")', '.replace("\\r\\n", "\\n")', "test_typographic_quotation_marks_and_apostrophes_do_not_matter_on_either_side"),
    ("typographic quotation marks of the quote are made straight", "text).translate(MARKS))", "text))", "test_typographic_quotation_marks_and_apostrophes_do_not_matter_on_either_side"),
    ("a paragraph that goes on where an unfinished one broke off is cut off from it", 'if not row and kinds and kinds[-1] == "p" and broken_off(out[-1]) and goes_on(unit):', "if False:", "test_a_blank_line_in_the_middle_of_a_sentence_is_no_boundary_so_neither_half_nor_the_whole_is_found_and_the_reason_says_what_to_do"),
    ("a table row is never joined", 'if not row and kinds and', "if kinds and", "test_a_heading_a_numbered_paragraph_and_a_table_row_stay_whole_after_a_paragraph_without_a_mark"),
    ("a paragraph after a table row is never joined", 'kinds[-1] == "p" and broken_off', "broken_off", "test_a_heading_a_numbered_paragraph_and_a_table_row_stay_whole_after_a_paragraph_without_a_mark"),
    ("a colon ends a paragraph", 'SPACED_ENDS + UNSPACED_ENDS + ":;"', 'SPACED_ENDS + UNSPACED_ENDS + ";"', "test_a_blank_line_after_a_sentence_end_a_colon_or_a_semicolon_is_a_boundary_whatever_follows"),
    ("a semicolon ends a paragraph", 'SPACED_ENDS + UNSPACED_ENDS + ":;"', 'SPACED_ENDS + UNSPACED_ENDS + ":"', "test_a_blank_line_after_a_sentence_end_a_colon_or_a_semicolon_is_a_boundary_whatever_follows"),
    ("a sentence end is a boundary", 'SPACED_ENDS + UNSPACED_ENDS + ":;"', '":;"', "test_a_blank_line_after_a_sentence_end_a_colon_or_a_semicolon_is_a_boundary_whatever_follows"),
    ("closing marks after a sentence end do not make a paragraph broken off", "    q = len(unit) - 1\n    while q >= 0 and unit[q] in CLOSERS:", "    q = len(unit) - 1\n    while False:", "test_closing_marks_after_a_sentence_end_do_not_make_a_paragraph_a_broken_off_one"),
    ("a lower-case letter makes a paragraph go on", "    return m is not None and m[1].islower()", "    return False", "test_a_blank_line_in_the_middle_of_a_sentence_is_no_boundary_so_neither_half_nor_the_whole_is_found_and_the_reason_says_what_to_do"),
    ("a number and a lower-case word make a paragraph go on", r'GOES_ON = re.compile(r"(?:\d+(?:[.,]\d+)*\s+)?(\S)")', r'GOES_ON = re.compile(r"(\S)")', "test_a_blank_line_before_a_digit_and_a_lower_case_word_is_no_boundary_either"),
    ("the reason says that the carrier joins a split sentence", "        if text[3]:", "        if False:", "test_a_blank_line_in_the_middle_of_a_sentence_is_no_boundary_so_neither_half_nor_the_whole_is_found_and_the_reason_says_what_to_do"),
    ("a place is the words as whole sentences or a whole row", "        if sentence_start(doc, p) and sentence_end(doc, p + len(quote)):", "        if True:", PART),
    ("a place must start at a sentence start", "if sentence_start(doc, p) and sentence_end(", "if sentence_end(", PART),
    ("a place must end at a sentence end", "and sentence_end(doc, p + len(quote)):", ":", PART),
    ("a quote is not longer than the limit", "    if len(quote) > MAX_QUOTE:", "    if False:", SHORT),
    ("a quote has no invisible, control or unassigned character", 'if any(unicodedata.category(c)[0] == "C" for c in quote):', "if False:", INVISIBLE),
    ("a source that moved is named", '            if was["revision"] != is_["revision"]:', "            if False:", "test_check_says_unchanged_and_then_names_a_source_that_moved"),
    ("a text that changed under one revision is named", '            elif was["sha256"] != is_["sha256"]:', "            elif False:", "test_a_refused_quote_cannot_cover_up_a_change_in_a_source_whatever_the_order_of_the_quotes"),
    ("a number of the statement is named", 'n not in held[item["s"]] and ', "", HELD),
    ("the numbers of several quotes for one statement are held together", 'n not in held[item["s"]]', 'n not in numbers(item["q"])', TWOSPELLINGS),
    ("the numbers of the statement are taken from its normalised form", 'for n in numbers(item["s"])', 'for n in numbers(item["statement"])', NORMALISED),
    ("the numbers of the quote are taken from its normalised form", 'update(numbers(item["q"]))', 'update(numbers(item["quote"]))', NORMALISED),
    ("the statement is a whole line or list item of the draft", 'if item["s"] not in whole:', "if False:", "test_a_statement_that_is_only_part_of_a_sentence_of_the_draft_and_leaves_the_number_out_is_refused"),
    ("a sheet's sources have exactly a revision and a fingerprint", 'set(v) == {"revision", "sha256"} and ', "", DAMAGED),
    ("the revision of a source in a sheet is a revision", '(v["revision"] is None or CA.revision_value(v["revision"]))', "True", DAMAGED),
    ("the fingerprint of a source in a sheet is a SHA-256", 're.fullmatch(r"[0-9a-f]{64}", v["sha256"]) is not None', "True", DAMAGED),
    ("a paragraph that goes on does not start a sentence", "        return i not in joined", "        return True", "test_a_blank_line_in_the_middle_of_a_sentence_is_no_boundary_so_neither_half_nor_the_whole_is_found_and_the_reason_says_what_to_do"),
    ("a paragraph that is gone on with does not end a sentence", '        return end >= unit_end and (kinds[i] == "r" or i + 1 not in joined)', "        return end >= unit_end", "test_a_blank_line_in_the_middle_of_a_sentence_is_no_boundary_so_neither_half_nor_the_whole_is_found_and_the_reason_says_what_to_do"),
    ("in a table row only the whole row counts at the start", "        return p == starts[i]", "        return True", ROWPART),
    ("in a table row only the whole row counts at the end", '    if kinds[i] == "r" or end >= unit_end:', "    if end >= unit_end:", ROWPART),
    ("a mark that closes the sentence before starts no quote", "    if text[p] in CLOSERS and not (spaced and text[p] in OPENERS):", "    if False:", MARKS),
    ("a guillemet can open a sentence", r"([{\u00ab\u00bb\u2039", r"([{\u00ab\u2039", "test_a_mark_that_opens_in_one_language_and_closes_in_another_is_read_by_the_space_before_it"),
    ("a guillemet can close a sentence", r")]}\u00bb\u00ab\u203a", r")]}\u00bb\u203a", "test_a_mark_that_opens_in_one_language_and_closes_in_another_is_read_by_the_space_before_it"),
    ("a closing mark belongs to the sentence that it closes", "    if text[end] in CLOSERS:  # the closing mark belongs to the sentence\n        return False", "    if False:\n        return False", MARKS),
    ("a closing mark of the corner brackets belongs to the sentence", r'\u300d\u300f\uff09\uff3d\uff5d\u3009\u300b\u3011"  # a closing mark', '"  # a closing mark', MARKS),
]


# These checks refuse an input on which the program would crash. The crash is what they prevent, so it is the proof, but only this one (see caught.py).
CRASH = {
    'a damaged draft is refused': 'TypeError',
    'a draft has exactly one line of quotes': 'IndexError',
    'a draft needs one well formed line of sources cited': 'TypeError',
    'a quote line is in the form, and its words and statement do not hold the divider': 'IndexError',
}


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
            self.assertIn("Ran 1 test", done.stdout + done.stderr)

    def test_every_named_crash_belongs_to_a_row(self):
        self.assertEqual(set(CRASH) - {row[0] for row in SAFEGUARDS}, set())

    def test_taking_out_each_check_fails_its_test(self):
        for n, (check, old, new, name) in enumerate(SAFEGUARDS):
            with self.subTest(check=check):
                copy = self.copy_with(old, new, n)
                self.assertEqual(does_not_start(copy / "quotes.py"), "", check)
                done = run_test(copy, name)
                said = done.stdout + done.stderr
                self.assertEqual(not_proved(done.returncode, said, CRASH.get(check)), "", f"with the check '{check}' taken out, {name}:\n{said}")


if __name__ == "__main__":
    unittest.main()
