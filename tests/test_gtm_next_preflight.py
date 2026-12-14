"""The GTM 2.0 preflight: each case is a plan with one thing left out, and must be refused.

Run: python3 -I -m unittest discover -s tests -p 'test_gtm_next_preflight.py'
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
SCRIPT = FOLDER / "VALIDATION" / "check_preflight.py"
REACH = {"explains": "not reached", "stop_test": "No reply from 100 verified buyers", "smallest_activity": 100, "counts": "verified contacts", "review": "2030-04-01"}
VALUE = {"explains": "not valued", "stop_test": "No order after 10 conversations", "smallest_activity": 10, "counts": "conversations", "review": "2030-04-01"}
PLANS = {
    "claim": {"text": "Every user sees the report.", "absolute_words_checked": [{"word": "every", "plans": ["all"], "settings": ["all"], "holds": True}]},
    "outbound_test": {"explanations": [REACH, VALUE], "commitment": "order"},
    "paid": {"spend": 100, "condition": "10 paying customers", "condition_met": True},
    "replace_copy": {"stage": "close", "preview_approved_by": "owner", "waived_in_writing_by": "", "approved_copy": "page-v3.html", "saved_copy": "page-v2.html", "live_matches_approved_copy": True},
    "public_action": {"action": "comment", "expected_account": "Example Ltd", "account_on_screen": "Example Ltd", "seconds_before": 5},
    "comments": {"comments": [{"theme": "pricing", "at": "2030-03-15T09:00"}, {"theme": "pricing", "at": "2030-03-15T12:00"}, {"theme": "hiring", "at": "2030-03-15T09:10"}]},
    "video": {"surfaces": [{"surface": "label on the box", "made_by": "rendered text", "tool_tested": ""}], "footage": [{"clip": "a.mp4", "licence": "own footage", "dated": "2030-03-01"}],
              "unintended_text_scan": "none found", "unexplained_changes": 0},
}


class Preflight(unittest.TestCase):
    def run_it(self, kind, plan):
        with tempfile.TemporaryDirectory() as d:
            p = Path(d) / "p.json"
            p.write_text(json.dumps(plan), encoding="utf-8")
            r = subprocess.run([sys.executable, "-I", "-B", str(SCRIPT), kind, str(p)], capture_output=True, text=True, timeout=30)
        return r.returncode, r.stdout + r.stderr

    def refused(self, why, kind, **fields):
        code, out = self.run_it(kind, {**copy.deepcopy(PLANS[kind]), **fields})
        self.assertEqual(code, 1, (kind, fields, out))
        self.assertIn(why, out)

    def passes(self, kind, **fields):
        code, out = self.run_it(kind, {**copy.deepcopy(PLANS[kind]), **fields})
        self.assertEqual(code, 0, (kind, fields, out))

    def test_a_complete_plan_passes(self):
        for kind in PLANS:
            self.passes(kind)

    def test_absolute_words_are_tested_against_every_plan_and_setting(self):
        row = PLANS["claim"]["absolute_words_checked"][0]
        self.refused("'every' was not checked", "claim", absolute_words_checked=[])
        self.refused("does not hold", "claim", absolute_words_checked=[{**row, "holds": False}])
        for gap in ("plans", "settings"):
            for names in ([], [""], ["all", " "], [None]):
                self.refused("plans and settings", "claim", absolute_words_checked=[{**row, gap: names}])
        for text in ("It NEVER fails.", "Only admins can, if they ask.", "All reports are free."):
            self.refused("was not checked", "claim", text=text, absolute_words_checked=[])
        for text in ("Most users see the report.", "We call it Allied.", "Reports are ready by noon."):
            self.passes("claim", text=text, absolute_words_checked=[])

    def test_an_outbound_test_names_both_explanations_for_silence(self):
        self.refused("not valued", "outbound_test", explanations=[REACH])
        self.refused("not reached", "outbound_test", explanations=[VALUE])
        for field, value, why in (("stop_test", "", "stopping test"), ("smallest_activity", 0, "smallest activity"),
                                  ("counts", "messages sent", "messages sent"), ("review", "", "review date")):
            self.refused(why, "outbound_test", explanations=[{**REACH, field: value}, VALUE])
        self.refused("an order or a deposit", "outbound_test", commitment="interest")
        self.passes("outbound_test", commitment="deposit")

    def test_nothing_is_spent_before_the_owners_condition_is_met(self):
        self.refused("spend nothing", "paid", condition_met=False)
        self.passes("paid", spend=0, condition_met=False)
        self.passes("paid", condition="", condition_met=False)

    def test_replaced_copy_needs_an_owner_preview_and_a_way_back(self):
        self.refused("preview", "replace_copy", preview_approved_by="")
        self.passes("replace_copy", preview_approved_by="", waived_in_writing_by="owner")
        self.refused("saved copy", "replace_copy", saved_copy="")
        self.refused("compare the live page", "replace_copy", live_matches_approved_copy=False)
        self.passes("replace_copy", stage="publish", live_matches_approved_copy=False)
        self.refused("preview", "replace_copy", stage="publish", preview_approved_by="")
        self.refused("the stage is", "replace_copy", stage="done", live_matches_approved_copy=False)

    def test_a_waiver_names_the_exact_copy_it_covers(self):
        waived = {"preview_approved_by": "", "waived_in_writing_by": "owner"}
        for stage in ("publish", "close"):
            for copy_name in ("", " "):
                self.refused("exact approved copy", "replace_copy", stage=stage, approved_copy=copy_name, **waived)
                self.refused("exact approved copy", "replace_copy", stage=stage, approved_copy=copy_name)
        self.refused("compare the live page", "replace_copy", live_matches_approved_copy=False, **waived)

    def test_a_row_that_names_nothing_is_refused(self):
        self.refused("has no name", "video", surfaces=[{**PLANS["video"]["surfaces"][0], "surface": " "}])
        self.refused("has no name", "video", footage=[{**PLANS["video"]["footage"][0], "clip": ""}])
        self.refused("has no theme", "comments", comments=[{"theme": " ", "at": "2030-03-15T09:00"}])

    def test_the_account_is_read_just_before_each_public_action(self):
        for action in ("comment", "like"):
            self.refused("another account", "public_action", action=action, account_on_screen="A Person")
            self.refused("no account was read", "public_action", action=action, account_on_screen="")
            self.refused("read it again", "public_action", action=action, seconds_before=600)

    def test_comments_on_one_theme_are_spaced_out(self):
        self.refused("within the hour", "comments", comments=[{"theme": "pricing", "at": "2030-03-15T09:30"}, {"theme": "Pricing", "at": "2030-03-15T09:00"}])
        self.passes("comments", comments=[{"theme": "pricing", "at": "2030-03-15T09:00"}, {"theme": "pricing", "at": "2030-03-15T10:00"}])

    def test_video(self):
        surface = PLANS["video"]["surfaces"][0]
        self.refused("says how it is made", "video", surfaces=[{**surface, "made_by": ""}])
        self.refused("generated text", "video", surfaces=[{**surface, "made_by": "generated"}])
        self.passes("video", surfaces=[{**surface, "made_by": "generated", "tool_tested": "legible in every frame, v3, 2030-03-01"}])
        for gap in ("licence", "dated"):
            self.refused("licence record", "video", footage=[{**PLANS["video"]["footage"][0], gap: ""}])
        self.refused("scan", "video", unintended_text_scan="")
        self.refused("nobody asked for", "video", unexplained_changes=1)

    def test_an_unusable_plan_never_passes(self):
        for kind in PLANS:
            for broken in ([], {}, {**PLANS[kind], "extra": 1}):
                code, out = self.run_it(kind, broken)
                self.assertEqual(code, 2, out)
                self.assertNotIn("Traceback", out)
        for kind, fields in (("comments", {"comments": [{"theme": "x", "at": "noon"}]}), ("paid", {"spend": "100"}), ("paid", {"spend": -1}),
                             ("public_action", {"seconds_before": -5}), ("outbound_test", {"explanations": [None]})):
            self.assertEqual(self.run_it(kind, {**PLANS[kind], **fields})[0], 2, (kind, fields))
        self.assertEqual(self.run_it("other", {})[0], 2)


class Page(unittest.TestCase):
    def test_the_page_covers_the_items_and_states_the_limits(self):
        text = (FOLDER / "OPERATIONS" / "ROUTE_ADDITIONS.md").read_text(encoding="utf-8")
        routes = {"outbound_test": "outbound", "public_action": "organic-social", "comments": "organic-social", "paid": "paid-campaign",
                  "replace_copy": "website-search", "video": "creative-video"}
        for kind, route in routes.items():
            self.assertIn("`%s`: " % kind, text)
            self.assertIn("`%s`" % kind, (FOLDER / "ROUTES" / (route + ".md")).read_text(encoding="utf-8"))
        self.assertIn("`claim`: ", text)
        for needed in ("It grants no authority.", "check_preflight.py", "never replaces the budget caps", "*owner decides*"):
            self.assertIn(needed, text)


if __name__ == "__main__":
    unittest.main()
