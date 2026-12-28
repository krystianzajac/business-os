"""Quotes for a cited statement, one invented item of the Legal team's route L04 (a tool or supplier's terms), in test mode.

REAL: the Legal team's sheet (the route and what its reviewer checks come from it, never from this file), `quotes.py` and `figures.py` (the carrier's programs), each through its
own command line against invented records. STAND-INS: the operator and the reviewer are short scripted code with fixed answers; no model is called. The carrier's other steps are
helpers, named `HELPER_...`. Like the other rehearsals this proves that the parts fit, not that an agent works well, and it makes no route mandatory: the sheet does not list `quotes`.

What the case shows: the operator's draft cites one source and gives each statement with its exact words and one number from the figures program; the carrier makes the sheet of quotes;
the reviewer stand-in takes its facts from the sheet's block and from its own task, and its result is PASS only when every quote is FOUND. A quote that is not there, a source whose
text the program does not hold, a sheet for another item or draft, a source that moved and a sheet that was edited each stop it.
"""
from __future__ import annotations

import hashlib
import json
import re
import shutil
import sys
import tempfile
import unittest
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
import test_quotes as tq  # noqa: E402  the same tool, started the same way

ROOT = tq.ROOT
LEGAL = ROOT / "blueprint-contract" / "departments" / "legal-compliance" / "README.md"
FIGURES = ROOT / "blueprint-contract" / "tools" / "figures.py"
ITEM, OTHER_ITEM, NOW = "ITEM-0042", "ITEM-0043", tq.NOW
TERMS = ("INVENTED supplier terms, version 7.\n\n9.1 The supplier may change these terms by giving 60 days written notice.\n\n"
         "9.2 The customer may end the contract by giving 30 days written notice\nat any time before the renewal date.\n\n9.3 Fees are shown in the price table.\n")
BLOCK = re.compile(r"<<quotes (\S+)>>\n(.*?)\n<<end quotes>>", re.S)


def route_row(route):
    """(what the reviewer checks, the data the operator reads) of a route, from the Legal sheet's own "Routes" table."""
    part = LEGAL.read_text(encoding="utf-8").split("\n## Routes\n", 1)[1].split("\n## ", 1)[0]
    for line in part.splitlines():
        cells = [c.strip() for c in line.strip().strip("|").split("|")]
        if cells and cells[0] == route:
            return cells[3], cells[-1]
    raise AssertionError(f"the sheet has no route {route}")


class Rehearsal(tq.Base):
    def setUp(self):
        super().setUp()
        self.source("vendor-terms", TERMS, revision="v7")
        (self.control / "sources" / "clause-register.json").write_text(json.dumps({"revision": "c1", "rows": [{"id": "9.1"}, {"id": "9.2"}, {"id": "9.3"}]}))

    # ---------------------------------------------------------------- the operator stand-in
    def HELPER_operator_draft(self, quotes=None, cited=("vendor-terms",), name="D-1.json", claims=()):
        quotes = quotes or [("q1", "vendor-terms", "9.2 The customer may end the contract by giving 30 days written notice at any time before the renewal date.",
                             "The customer can leave on 30 days notice; 3 clauses are open.")]
        lines = (["For approval. " + ITEM + ", route L04, terms of a supplier.", f"Sources cited ({len(cited)}): " + ", ".join(cited)] + [f"Quotes: " + ", ".join(x[0] for x in quotes)]
                 + [tq.q(*x) for x in quotes] + list(dict.fromkeys(x[3] for x in quotes)) + list(claims) + ["Figures: open-clauses", "Figure open-clauses: 3 entries", "Not done: nothing accepted, signed or sent."])
        return self.draft(lines, name=name)

    # ---------------------------------------------------------------- the carrier's helpers
    def HELPER_figures(self, draft):
        spec = self.tmp / "spec.json"
        spec.write_text(json.dumps({"zone": "Europe/London", "figures": [{"name": "open-clauses", "op": "count", "source": "clause-register", "unit": "entries"}]}))
        done = tq.subprocess.run([sys.executable, "-I", "-B", str(FIGURES), "make", "--control", str(self.control), "--id", "figures-0042", "--item", ITEM, "--spec", str(spec),
                                  "--now", NOW, "--capability", "documents.write", "--draft", str(draft)], capture_output=True, text=True)
        self.assertEqual(done.returncode, 0, done.stdout + done.stderr)

    def HELPER_carrier(self, draft, item=ITEM, id="quotes-0042"):
        code, out = self.make(draft, id=id, item=item)
        found = BLOCK.search(out)
        return code, (found[2] if found else None), out

    # ---------------------------------------------------------------- the reviewer stand-in
    def HELPER_reviewer(self, block, task_item, task_draft_sha, quotes_in_draft, claims_in_draft=None):
        """What the reviewer's rule gives, from the block and from its own task alone: PASS, FAIL or CANNOT VERIFY, and the structured line it records."""
        if block is None:
            return "CANNOT VERIFY", None
        header = dict(line.split(" ", 1) for line in block.split("\n")[:4])
        if header["item"] != task_item or header["draft"] != task_draft_sha:
            return "CANNOT VERIFY", None
        rows = [line.split(" | ") for line in block.split("\n")[4:] if " | " in line and not line.split(" | ")[1].startswith("warning")]
        if len(rows) != quotes_in_draft:
            return "CANNOT VERIFY", None
        said = re.search(r"^quoted statements (\d+), quotes (\d+)$", block, re.M)
        if said is None or int(said[2]) != quotes_in_draft or (claims_in_draft is not None and int(said[1]) < claims_in_draft):
            return "CANNOT VERIFY", None  # a statement of the draft with no quote is the reviewer's to read in the source itself
        results = {r[3] for r in rows}
        record = f"Source quotes: revision {header['revision']}"
        return ("FAIL" if results & {"NOT FOUND", "REFUSED"} else "CANNOT VERIFY" if "CANNOT CHECK" in results else "PASS"), record

    # ---------------------------------------------------------------- the cases
    def test_the_route_is_in_the_sheet_and_the_sheet_does_not_ask_for_quotes_yet(self):
        checks, data = route_row("L04")
        self.assertIn("Quoted clause at its source", checks)
        self.assertIn("public-sources", data)
        self.assertNotIn("`quotes`", LEGAL.read_text(encoding="utf-8"))  # not mandatory for any route: listing it in a sheet is a decision that this change does not take

    def test_the_good_path_passes_with_one_structured_line_and_the_figure_of_the_program_is_not_named(self):
        draft = self.HELPER_operator_draft()
        self.HELPER_figures(draft)
        code, block, out = self.HELPER_carrier(draft)
        self.assertEqual(code, 0, out)
        self.assertIn("q1 | vendor-terms | revision v7 | FOUND | line 5", block)
        self.assertNotIn("warning", block)  # 30 is in the quote, and 3 is the figure that the figures program made
        verdict, record = self.HELPER_reviewer(block, ITEM, hashlib.sha256(draft.read_bytes()).hexdigest(), 1)
        self.assertEqual((verdict, record), ("PASS", f"Source quotes: revision {self.sheet('quotes-0042')['revision']}"))
        self.assertEqual(self.check(id="quotes-0042", draft=draft)[0], 0)

    def test_a_quote_that_the_source_does_not_hold_is_a_fail(self):
        draft = self.HELPER_operator_draft([("q1", "vendor-terms", "The customer may end the contract by giving 14 days written notice at any time.", "The customer can leave on 14 days notice.")])
        code, block, out = self.HELPER_carrier(draft)
        self.assertEqual(code, 1)
        self.assertEqual(self.HELPER_reviewer(block, ITEM, hashlib.sha256(draft.read_bytes()).hexdigest(), 1)[0], "FAIL")

    def test_a_quote_that_is_only_part_of_a_sentence_of_the_source_is_a_fail(self):
        draft = self.HELPER_operator_draft([("q1", "vendor-terms", "The customer may end the contract by giving 30 days written notice at any time before the renewal date.",
                                             "The customer can leave on 30 days notice; 3 clauses are open.")])
        code, block, out = self.HELPER_carrier(draft)
        self.assertEqual(code, 1)
        self.assertIn("NOT FOUND | the words are in the text but not as whole sentences", block)
        self.assertEqual(self.HELPER_reviewer(block, ITEM, hashlib.sha256(draft.read_bytes()).hexdigest(), 1)[0], "FAIL")

    def test_a_statement_with_a_figure_the_quote_does_not_hold_is_found_and_warned_by_name_for_the_reviewer(self):
        draft = self.HELPER_operator_draft([("q1", "vendor-terms", "9.1 The supplier may change these terms by giving 60 days written notice.", "The supplier may change the terms on 60 days notice, and fees rise 4 percent.")])
        code, block, out = self.HELPER_carrier(draft)
        self.assertEqual(code, 0)
        self.assertIn("q1 | warning: the statement has 4, which the quote does not hold, and no text of the source has it", block)

    def test_a_statement_that_the_draft_makes_with_no_quote_is_seen_by_the_count_in_the_block(self):
        draft = self.HELPER_operator_draft(claims=["The supplier must refund all fees on exit."])
        code, block, out = self.HELPER_carrier(draft)
        self.assertEqual(code, 0)  # the program cannot know which sentences are claims
        self.assertIn("quoted statements 1, quotes 1", block)
        sha = hashlib.sha256(draft.read_bytes()).hexdigest()
        self.assertEqual(self.HELPER_reviewer(block, ITEM, sha, 1, claims_in_draft=1)[0], "PASS")
        self.assertEqual(self.HELPER_reviewer(block, ITEM, sha, 1, claims_in_draft=2)[0], "CANNOT VERIFY")

    def test_a_statement_that_is_only_part_of_a_line_of_the_draft_is_refused_and_the_reviewer_fails_it(self):
        quote = "9.2 The customer may end the contract by giving 30 days written notice at any time before the renewal date."
        draft = self.draft(["For approval. " + ITEM, "Sources cited (1): vendor-terms", "Quotes: q1", tq.q("q1", "vendor-terms", quote, "The customer can leave on 30 days notice"),
                            "The customer can leave on 30 days notice, and the fees are capped at 30%.", "Not done: nothing signed."])
        code, block, out = self.HELPER_carrier(draft)
        self.assertEqual(code, 1)
        self.assertIn("q1 | vendor-terms | revision v7 | REFUSED | the statement is not, word for word, a whole line", block)
        self.assertEqual(self.HELPER_reviewer(block, ITEM, hashlib.sha256(draft.read_bytes()).hexdigest(), 1)[0], "FAIL")

    def test_a_source_that_is_a_scan_has_no_text_for_the_program_and_the_result_is_cannot_verify_and_never_pass(self):
        (self.control / "sources" / "vendor-terms.json").write_text(json.dumps({"revision": "v7", "rows": []}))  # the carrier could not take text out of the scan
        draft = self.HELPER_operator_draft()
        code, block, out = self.HELPER_carrier(draft)
        self.assertEqual(code, 3)
        self.assertEqual(self.HELPER_reviewer(block, ITEM, hashlib.sha256(draft.read_bytes()).hexdigest(), 1)[0], "CANNOT VERIFY")
        self.assertIn("only the reviewer can read it", block)

    def test_a_sheet_made_for_another_item_or_draft_or_a_block_with_a_line_missing_cannot_verify(self):
        draft = self.HELPER_operator_draft()
        _, block, _ = self.HELPER_carrier(draft, item=OTHER_ITEM)
        self.assertEqual(self.HELPER_reviewer(block, ITEM, hashlib.sha256(draft.read_bytes()).hexdigest(), 1)[0], "CANNOT VERIFY")
        _, block, _ = self.HELPER_carrier(draft, id="quotes-b")
        self.assertEqual(self.HELPER_reviewer(block, ITEM, "0" * 64, 1)[0], "CANNOT VERIFY")
        self.assertEqual(self.HELPER_reviewer("\n".join(block.split("\n")[:4]), ITEM, hashlib.sha256(draft.read_bytes()).hexdigest(), 1)[0], "CANNOT VERIFY")
        self.assertEqual(self.HELPER_reviewer(None, ITEM, "x", 1)[0], "CANNOT VERIFY")

    def test_a_source_that_moves_after_the_sheet_is_found_by_the_check_and_a_sheet_edited_by_hand_is_damaged(self):
        draft = self.HELPER_operator_draft()
        self.HELPER_carrier(draft)
        self.source("vendor-terms", TERMS.replace("30 days", "10 days"), revision="v8")
        code, out = self.check(id="quotes-0042")
        self.assertEqual(code, 1)
        self.assertIn("the source vendor-terms was at revision v7 and is now at v8", out)
        self.assertIn("quote q1: result was FOUND and is now NOT FOUND", out)
        path = self.control / "sources" / "quotes-0042.json"
        doc = json.loads(path.read_text())
        doc["quotes"][0]["source_revision"] = "v8"
        path.write_text(json.dumps(doc))
        self.assertEqual(self.check(id="quotes-0042")[0], 2)

    def test_a_source_that_the_drafter_summarises_as_a_whole_has_no_quote_and_is_listed_for_the_reviewer(self):
        (self.control / "sources" / "handbook.json").write_text(json.dumps({"revision": "h1", "text": "A long handbook.\n"}))
        draft = self.HELPER_operator_draft(cited=("vendor-terms", "handbook"))
        code, block, out = self.HELPER_carrier(draft)
        self.assertEqual(code, 0)
        self.assertIn("cited and not quoted: handbook (the reviewer reads it)", block)


if __name__ == "__main__":
    unittest.main()
