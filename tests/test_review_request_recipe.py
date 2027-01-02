"""The ask-for-public-reviews recipe: everyone is asked alike, unknown means hold, and nothing is offered.

Run: python3 -I -m unittest discover -s tests -p 'test_review_request_recipe.py'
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
FOLDER = ROOT / "recipes" / "ask-for-public-reviews"
DATA = json.loads((FOLDER / "examples" / "REQUESTS.json").read_text(encoding="utf-8"))
ASK, WAIT, HOLD, OPTED_OUT, STAFF, DONE = range(6)


class Requests(unittest.TestCase):
    def run_it(self, data, today="2027-01-10"):
        with tempfile.TemporaryDirectory() as folder:
            path = Path(folder) / "file.json"
            path.write_text(json.dumps(data), encoding="utf-8")
            r = subprocess.run([sys.executable, "-I", "-B", str(FOLDER / "check_review_requests.py"), str(path), *(["--today", today] if today else [])], capture_output=True, text=True)
        return r.returncode, r.stdout + r.stderr

    def row(self, place, **fields):
        data = copy.deepcopy(DATA)
        data["customers"][place].update(fields)
        return self.run_it(data)

    def refused(self, words, result):
        self.assertEqual(result[0], 1, result)
        self.assertIn(words, result[1])

    def test_the_example_passes(self):
        code, out = self.run_it(DATA)
        self.assertEqual(code, 0, out)
        self.assertIn("Finished 6: ask 1, wait 1, hold 1, done 1, never 2", out)

    def test_everyone_is_listed_once(self):
        self.refused("everyone is listed", self.run_it({**DATA, "customers": DATA["customers"][:5]}))
        self.refused("listed twice", self.run_it({**DATA, "finished_total": 7, "customers": DATA["customers"] + [{**DATA["customers"][0], "order": "1007"}]}))      # a second order is no second request
        self.refused("an empty list proves nothing", self.run_it({**DATA, "finished_total": 0, "customers": []}))

    def test_nobody_is_left_out_or_chosen_without_a_reason_in_the_records(self):
        for decision in ("never", "wait", "hold", "done"):
            self.refused("the records say 'ask'", self.row(ASK, decision=decision))
        self.assertEqual(self.row(ASK, mood="unhappy")[0], 2)       # there is no place for a mood

    def test_unknown_means_hold(self):
        for field in ("contact_allowed", "opted_out", "open_problem", "asked_before", "staff", "friend_or_family"):
            self.refused("the records say 'hold'", self.row(ASK, **{field: "unknown"}))

    def test_an_opt_out_or_a_left_out_person_is_never_asked(self):
        for place in (OPTED_OUT, STAFF):
            self.refused("the records say 'never'", self.row(place, decision="ask"))
        self.refused("the records say 'never'", self.row(ASK, contact_allowed="no"))
        self.refused("the records say 'never'", self.row(HOLD, opted_out="yes"))      # a clear no wins over an unknown

    def test_the_owner_chooses_whether_friends_and_family_are_asked(self):
        data = copy.deepcopy(DATA)
        data["ask_friends_and_family"] = "yes"
        self.refused("the records say 'ask'", self.run_it(data))                    # Customer E is a friend
        data["customers"][STAFF]["decision"] = "ask"
        self.assertEqual(self.run_it(data)[0], 0)
        data["customers"][ASK]["friend_or_family"] = "unknown"                      # no need to know
        self.assertEqual(self.run_it(data)[0], 0)
        data["customers"][ASK]["staff"] = "yes"
        self.refused("the records say 'never'", self.run_it(data))
        for setting in ("", "maybe", None):
            self.refused("yes or no", self.run_it({**DATA, "ask_friends_and_family": setting}))
        self.assertEqual(self.run_it({k: v for k, v in DATA.items() if k != "ask_friends_and_family"})[0], 2)

    def test_an_open_problem_delays_and_the_delay_ends(self):
        self.refused("the records say 'wait'", self.row(WAIT, decision="ask"))
        self.refused("the records say 'ask'", self.row(WAIT, open_problem="no"))      # closed: asked like everyone else
        for place in (WAIT, HOLD):
            self.refused("the delay never ends", self.row(place, look_again=""))
            self.refused("the date to look again has come", self.row(place, look_again="2027-01-10"))

    def test_the_wait_has_a_longest_length(self):
        self.refused("the records say 'ask'", self.row(WAIT, waiting_since="2026-12-11"))      # 30 days: asked, though the problem is open
        self.assertEqual(self.row(WAIT, waiting_since="2026-12-12", look_again="2027-01-11")[0], 0)
        for since in ("", "2027-01-11"):
            self.assertEqual(self.row(WAIT, waiting_since=since)[0], 2)
        for change in ({"longest_wait_days": 0}, {"longest_wait_days": "30"}, {"waiting_rule_confirmed_by": " "}):
            self.refused("the owner sets the longest wait", self.run_it({**DATA, **change}))

    def test_the_next_check_falls_no_later_than_the_end_of_the_wait(self):
        for later in ("2099-01-01", "2027-02-04"):                      # the wait began 2027-01-04 and ends 30 days on
            self.refused("look again on or before the day the wait ends", self.row(WAIT, look_again=later))
        self.assertEqual(self.row(WAIT, look_again="2027-02-03")[0], 0)

    def test_the_person_check_says_how_to_check_a_small_list(self):
        t = (FOLDER / "RECIPE.md").read_text(encoding="utf-8")
        for words in ("fewer than five customers, check every row", "our suggestion, not a measured size", "where it has neither, say so"):
            self.assertIn(words, t)

    def test_the_computer_date_is_used_unless_one_is_given(self):
        old = {**DATA, "customers": [{**DATA["customers"][WAIT], "waiting_since": "2020-01-01", "look_again": "2099-01-01"}], "finished_total": 1}
        self.refused("the records say 'ask'", self.run_it(old, today=None))

    def test_nobody_is_asked_twice(self):
        self.refused("the records say 'done'", self.row(DONE, decision="ask"))

    def test_the_message_offers_nothing_and_leads_nobody(self):
        text = DATA["message"]["text"]
        for extra in ("Give us 5 stars.", "Were you HAPPY?", "Get a voucher.", "Take 10% off.", "If unhappy, write to us instead."):
            self.refused("ask for an honest review, and nothing else", self.run_it({**DATA, "message": {**DATA["message"], "text": text + " " + extra}}))
        self.refused("one link", self.run_it({**DATA, "message": {**DATA["message"], "text": text + " Or https://example.com/tell-us"}}))
        self.refused("how to stop", self.run_it({**DATA, "message": {**DATA["message"], "says_how_to_stop": False}}))

    def test_an_unusable_file_never_passes(self):
        for data in ({}, [], {**DATA, "message": None}):
            self.assertEqual(self.run_it(data)[0], 2)
        for field, value in (("open_problem", "maybe"), ("open_problem", ""), ("look_again", "soon")):
            self.assertEqual(self.row(WAIT, **{field: value})[0], 2)

    def test_the_recipe_and_its_registry(self):
        text = (FOLDER / "RECIPE.md").read_text(encoding="utf-8")
        for words in ("| Status | draft-only |", "**Authority, here:** none from this recipe.", "**whatever the outcome**", "Read on 13 December 2026"):
            self.assertIn(words, text)
        found = [p for p in json.loads((ROOT / "packages.json").read_text(encoding="utf-8"))["packages"] if p["id"] == FOLDER.name]
        self.assertEqual([p["requires"] for p in found], [["recipe-contract"]])


if __name__ == "__main__":
    unittest.main()
