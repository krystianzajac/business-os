"""The GTM 1.4 board check: each case is a duty or a decision that quietly lapsed, and must be refused.

Run: python3 -I -m unittest discover -s tests -p 'test_gtm_next_board.py'
"""
from __future__ import annotations

import copy
import json
import subprocess
import sys
import tempfile
import unittest
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
FOLDER = ROOT / "playbooks" / "gtm"
SCRIPT = FOLDER / "VALIDATION" / "check_board.py"
DAY = "2030-03-15"
BOARD = {
    "people": ["owner", "deputy"],
    "queue": [{"task": "Spring page", "owner": "owner", "period": "2030-04"}],
    "waiting": [{"ask": "Approve the price line", "on": "owner", "chase_by": "2030-03-18", "chased": "", "stop": False, "stopped": False, "acted": False, "answer": ""}],
    "duties": [{"rule": "Record lessons the same day", "mechanism": "routine", "every_days": 1, "last_trace": "2030-03-14"}],
    "conflicts": [{"question": "Formal or informal tone?", "interim": "formal", "asked": "2030-03-14", "settled": False, "answer": ""}],
    "live": [{"asset": "Price page", "surface": "website", "version": "v3", "link": "https://example.com/price", "owner": "owner",
              "changed": "2030-03-10", "recorded": "2030-03-10", "criticism": "", "decision": ""}],
}


class Board(unittest.TestCase):
    def run_it(self, board, day=DAY):
        with tempfile.TemporaryDirectory() as d:
            p = Path(d) / "b.json"
            p.write_text(json.dumps(board), encoding="utf-8")
            r = subprocess.run([sys.executable, "-I", "-B", str(SCRIPT), str(p), day], capture_output=True, text=True, timeout=30)
        return r.returncode, r.stdout + r.stderr

    def board(self, part, **fields):
        b = copy.deepcopy(BOARD)
        b[part][0].update(fields)
        return b

    def refused(self, why, part, **fields):
        code, out = self.run_it(self.board(part, **fields))
        self.assertEqual(code, 1, (part, fields, out))
        self.assertIn(why, out)

    def passes(self, part, **fields):
        code, out = self.run_it(self.board(part, **fields))
        self.assertEqual(code, 0, (part, fields, out))

    def test_a_board_in_order_passes(self):
        self.assertEqual(self.run_it(BOARD)[0], 0)

    def test_everything_that_waits_for_a_person_has_a_date_and_one_chase(self):
        for date in ("", "soon", "2030-02-30"):
            self.refused("chase-by date", "waiting", chase_by=date)
        self.refused("chase is due", "waiting", chase_by=DAY)
        self.passes("waiting", chase_by=DAY, chased=DAY)
        self.refused("waits for nobody", "waiting", on="some agent")

    def test_a_chase_counts_only_once_it_has_happened(self):
        for chased in ("2030-03-16", "soon", "2030-02-30"):
            self.refused("chase is due", "waiting", chase_by="2030-03-14", chased=chased)
            self.refused("is not a past date", "waiting", chased=chased)
        self.passes("waiting", chase_by="2030-03-14", chased="2030-03-14")

    def test_silence_is_never_approval_and_a_stop_never_waits(self):
        self.refused("without an answer", "waiting", acted=True)
        self.passes("waiting", acted=True, answer="yes")
        self.refused("a stop never waits", "waiting", stop=True)
        self.passes("waiting", stop=True, stopped=True)

    def test_a_stop_excuses_only_the_stop(self):
        stopped = {"stop": True, "stopped": True}
        self.refused("without an answer", "waiting", acted=True, **stopped)
        self.refused("waits for nobody", "waiting", on="some agent", **stopped)
        self.refused("chase-by date", "waiting", chase_by="", **stopped)
        self.refused("chase is due", "waiting", chase_by=DAY, **stopped)
        self.passes("waiting", acted=True, answer="restart it", **stopped)

    def test_an_answered_item_is_not_chased(self):
        self.passes("waiting", chase_by="2030-03-01", answer="no")

    def test_a_rule_has_a_mechanism_and_leaves_a_trace(self):
        self.refused("mechanism", "duties", mechanism="everyone remembers")
        self.refused("no trace since", "duties", last_trace="2030-03-13")
        self.refused("no trace", "duties", last_trace="")
        self.passes("duties", every_days=7, last_trace="2030-03-08")
        self.refused("no trace since", "duties", every_days=7, last_trace="2030-03-07")
        self.refused("in the future", "duties", last_trace="2030-03-16")

    def test_a_conflict_is_asked_and_never_settled_silently(self):
        self.refused("interim reading", "conflicts", interim=" ")
        for asked in ("", "2030-03-16"):
            self.refused("was not asked", "conflicts", asked=asked)
        self.refused("settled without an answer", "conflicts", settled=True)
        self.passes("conflicts", settled=True, answer="informal")

    def test_the_queue_needs_a_record_a_person_and_a_period(self):
        for field, value in (("task", ""), ("owner", ""), ("owner", "some agent"), ("period", " ")):
            self.refused("ideas list", "queue", **{field: value})

    def test_live_assets_are_listed_the_same_day(self):
        self.refused("same day", "live", recorded="2030-03-11")
        self.refused("same day", "live", recorded="")
        self.refused("in the future", "live", changed="2030-03-16", recorded="2030-03-16")
        for field in ("surface", "version", "link"):
            self.refused("is blank", "live", **{field: ""})
        self.refused("is not a person", "live", owner="some agent")

    def test_criticism_of_something_live_needs_an_answer_at_once(self):
        self.refused("take it down, or leave it", "live", criticism="The figure is wrong")
        self.refused("take it down, or leave it", "live", criticism="The figure is wrong", decision="fixing it")
        for decision in ("take down", "leave while fixing"):
            self.passes("live", criticism="The figure is wrong", decision=decision)

    def test_an_unusable_board_never_passes(self):
        missing = copy.deepcopy(BOARD)
        del missing["duties"]
        for broken in ([], missing, self.board("waiting", acted="no"), self.board("duties", every_days=0),
                       self.board("duties", every_days=True), {**BOARD, "people": []}, {**BOARD, "queue": [None]}):
            code, out = self.run_it(broken)
            self.assertEqual(code, 2, out)
            self.assertNotIn("Traceback", out)
        self.assertEqual(self.run_it(BOARD, "today")[0], 2)


class Page(unittest.TestCase):
    def test_the_page_links_the_shared_rules_and_states_the_limits(self):
        text = (FOLDER / "OPERATIONS" / "LIVE_TEAM.md").read_text(encoding="utf-8")
        for needed in ("core/STOPS_AND_GATES.md", "register-recurring-responsibility", "check_board.py", "It grants no authority.",
                       "cannot see work that is missing from the board"):
            self.assertIn(needed, text)


if __name__ == "__main__":
    unittest.main()
