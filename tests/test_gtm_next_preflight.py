"""The GTM 2.0 preflight: each case is a plan with one thing left out, and must be refused.

Run: python3 -I -m unittest discover -s tests -p 'test_gtm_next_preflight.py'
"""
from __future__ import annotations

import copy
import datetime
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
TODAY = datetime.date(2030, 3, 10)      # one fixed day for the plans and for the tool, so a change of date mid-run cannot matter
# The tool reads the clock itself and has no date option, so each run gets this day through a small launcher.
LAUNCHER = ("import datetime, runpy, sys\n"
            "class D(datetime.date):\n"
            "    @classmethod\n"
            "    def today(cls):\n"
            "        return cls(%d, %d, %d)\n"
            "datetime.date = D\n"
            "sys.argv = sys.argv[1:]\n"
            "runpy.run_path(sys.argv[0], run_name='__main__')\n") % (TODAY.year, TODAY.month, TODAY.day)
COSTS = [{"cost": c, "amount": a, "source": "closed month"} for c, a in (("goods or service", 9000), ("delivery", 2000), ("payment fees", 600), ("returns", 400))]
ago = lambda n: (TODAY - datetime.timedelta(days=n)).isoformat()
LIMITS = [{"control": c, "limit": l, "now": n} for c, l, n in (
    ("new prospects per day", "20", "20"), ("messages in the batch", "200", "140"), ("touches per prospect", "3", "3"), ("days between touches", "5", "5"),
    ("bounce percent", "3", "2.9"), ("spam report percent", "0.1", "0.09"), ("complaints", "1", "0"))]
DEAL = {"deal": "Example Ltd", "stage_days": "18", "usual_days": "9", "last_contact": ago(14), "next_step": TODAY.isoformat(), "moved": "1", "people": "2", "reported": []}
EVENT = {"event": "booking", "arrived": 12, "matched": 9, "reported": 9, "test_sent_on": ago(3), "test_found": True, "test_removed": True}
CAMPAIGN = {"campaign": "spring", "over_ceiling": False, "tracking_proven": True, "page_works": True, "frozen": False, "results": 20, "days": 7, "moved_percent": 30,
            "cause_known": False, "result": "test", "changes": 1, "raises_spend": False}
PLANS = {
    "outbound_send": {"spf": True, "dkim": True, "dmarc": True, "sender_matches": True, "opt_out_works": True, "reply_reaches_person": True, "tested_on": ago(1),
                      "last_change": ago(1), "limits_confirmed_by": "owner", "limits": LIMITS,
                      "replies": [{"type": t, "person": "Dana"} for t in ("interested", "not now", "wrong person", "complaint", "data rights")],
                      "companies": [{"company": "Example Ltd", "sender": "Dana", "sequence": "A"}, {"company": "Sample Ltd", "sender": "Sam", "sequence": "B"}]},
    "deal_watch": {"limits_confirmed_by": "owner", "times_usual": 2, "contact_days": 14, "close_moves": 2, "contacts": 2, "deals_expected": 1, "deals": [DEAL]},
    "tracking": {"last_change": ago(3), "events_expected": 1, "events": [EVENT]},
    "paid_weekly": {"limits_confirmed_by": "owner", "fewest_results": 20, "fewest_days": 7, "big_move_percent": 30, "campaigns_expected": 1, "campaigns": [CAMPAIGN]},
    "claim": {"text": "Every user sees the report.", "absolute_words_checked": [{"word": "every", "plans": ["all"], "settings": ["all"], "holds": True}]},
    "outbound_test": {"explanations": [REACH, VALUE], "commitment": "order"},
    "paid": {"spend": 100, "condition": "10 paying customers", "condition_met": True, "freeze_limit_days": "7"},
    "ad_brake": {"finance_sales": 20000, "costs": COSTS, "good_until": (TODAY + datetime.timedelta(days=20)).isoformat(), "profit_floor_percent": "10",
                 "freeze_limit_days": "7", "frozen_since": "", "automatic_pause_approved_by": "",
                 "net_sales": 20000, "ad_spend": 4000, "previous_net_sales": 15000, "previous_ad_spend": 3000},
    "money_screen": {"action": "activate", "approval": "AP-2", "created_paused": True, "read_back_matches": True, "create_approval": "AP-1"},
    "published": {"address": "https://example.com/news", "published_at": "2026-03-02T09:00:00+00:00", "checked_at": "2026-03-02T11:00:00+00:00",
                  "signed_out": True, "right_version_seen": True, "extras_left_on": []},
    "prospects": {"criteria": [{"prospect": "Example Ltd", "criterion": "has field crews", "met": True, "quote": "our 12 field crews", "source": "https://example.com/about",
                                "read_on": "2026-03-02", "saved_text": "We run\n our 12  field crews across the county.", "sentence": "We run our 12 field crews across the county."}]},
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
            r = subprocess.run([sys.executable, "-I", "-B", "-c", LAUNCHER, str(SCRIPT), kind, str(p)], capture_output=True, text=True, timeout=30)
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

    def test_nothing_is_sent_before_the_domain_passed_a_real_test(self):
        for field in ("spf", "dkim", "dmarc", "sender_matches", "opt_out_works", "reply_reaches_person"):
            self.refused("did not pass in a real test message", "outbound_send", **{field: False})
        for when in ("", ago(2), ago(-1)):
            self.refused("no test since the last change", "outbound_send", tested_on=when)
        self.refused("no test since the last change", "outbound_send", last_change="")

    def test_outbound_limits_are_confirmed_and_stop_the_batch(self):
        def limits(control, **change):
            return [{**r, **change} if r["control"] == control else r for r in LIMITS]
        self.refused("has not confirmed the limits", "outbound_send", limits_confirmed_by=" ")
        for control, now in (("bounce percent", "3"), ("spam report percent", "0.1"), ("complaints", "1")):
            self.refused(control + " reached its limit", "outbound_send", limits=limits(control, now=now))
        for control, now in (("new prospects per day", "21"), ("messages in the batch", "201"), ("touches per prospect", "4"), ("days between touches", "4")):
            self.refused(control + " is outside its limit", "outbound_send", limits=limits(control, now=now))
        for row in LIMITS:
            self.refused(row["control"] + ": the limit or the present figure is missing", "outbound_send", limits=[r for r in LIMITS if r != row])
            self.refused(row["control"] + ": the limit or", "outbound_send", limits=limits(row["control"], limit=""))

    def test_every_reply_has_a_person_and_every_company_one_sender(self):
        replies = PLANS["outbound_send"]["replies"]
        for row in replies:
            self.refused("answer this reply: " + row["type"], "outbound_send", replies=[r for r in replies if r != row])
            self.refused("answer this reply: " + row["type"], "outbound_send", replies=[{**r, "person": ""} if r == row else r for r in replies])
        self.refused("one sender and one sequence", "outbound_send", companies=[{"company": "Example Ltd", "sender": " ", "sequence": "A"}])
        for change in ({"sender": "Sam"}, {"sequence": "B"}, {"sender": ""}):
            first = {"company": "Example Ltd", "sender": "Dana", "sequence": "A"}
            self.refused("one sender and one sequence", "outbound_send", companies=[first, {**first, "company": "example ltd ", **change}])

    def test_the_deal_report_shows_what_fired_and_nothing_else(self):
        def deals(**change):
            return {"deals": [{**DEAL, **change}]}
        for name, change in (("stage", {"stage_days": "19"}), ("contact", {"last_contact": ago(15)}), ("next step", {"next_step": ago(1)}), ("next step", {"next_step": ""}),
                             ("close date", {"moved": "2"}), ("one contact", {"people": "1"})):
            self.refused("fired and is not in the report: " + name, "deal_watch", **deals(**change))
            self.passes("deal_watch", **deals(**change, reported=[name]))
            self.refused("did not fire: " + name, "deal_watch", **deals(reported=[name]))
        for field in ("stage_days", "usual_days", "last_contact", "moved", "people"):
            self.refused("not in the report: unknown: " + field, "deal_watch", **deals(**{field: ""}))      # unknown is never fine
        self.refused("has not confirmed", "deal_watch", limits_confirmed_by="")

    def test_an_event_that_fired_is_not_a_result(self):
        for change in ({"reported": 12}, {"matched": 13, "reported": 13}):
            self.refused("report only what matches", "tracking", events=[{**EVENT, **change}])
        for change in ({"test_found": False}, {"test_sent_on": ago(4)}, {"test_sent_on": ""}):
            self.refused("no marked test came through", "tracking", events=[{**EVENT, **change}])
        self.refused("still in the figures", "tracking", events=[{**EVENT, "test_removed": False}])

    def test_the_weekly_paid_check_takes_the_first_result_that_fits(self):
        def one(**change):
            return {"campaigns": [{**CAMPAIGN, **change}]}
        for right, change in (("fix", {"tracking_proven": False}), ("fix", {"page_works": False}), ("fix", {"tracking_proven": False, "frozen": True}),
                              ("hold", {"frozen": True}), ("hold", {"results": 19}), ("hold", {"days": 6}), ("hold", {"results": 19, "moved_percent": 31}),
                              ("investigate", {"moved_percent": 31})):
            self.refused("the result is %s, not test" % right, "paid_weekly", **one(**change))
            self.passes("paid_weekly", **one(**change, result=right, changes=0))
        self.passes("paid_weekly", **one(moved_percent=31, cause_known=True))
        self.passes("paid_weekly", **one(page_works=False, result="fix", changes=2))      # a repair may take more than one change
        self.refused("test means one change", "paid_weekly", **one(changes=2))
        self.refused("hold means no change", "paid_weekly", **one(frozen=True, result="hold"))
        self.refused("never raises spending", "paid_weekly", **one(raises_spend=True))
        self.refused("has not confirmed", "paid_weekly", limits_confirmed_by="")

    def test_an_empty_or_short_list_never_passes(self):
        for kind, rows, count in (("deal_watch", "deals", "deals_expected"), ("tracking", "events", "events_expected"), ("paid_weekly", "campaigns", "campaigns_expected")):
            self.refused("an empty or short list proves nothing", kind, **{rows: []})
            self.refused("an empty or short list proves nothing", kind, **{rows: [], count: 0})
            self.refused("an empty or short list proves nothing", kind, **{count: 2})
        self.refused("nothing to send", "outbound_send", companies=[])
        self.refused("an empty list proves nothing", "prospects", criteria=[])

    def test_an_agent_answers_no_reply_and_the_spam_limit_has_a_top(self):
        replies = PLANS["outbound_send"]["replies"]
        for name in ("the agent", "AI assistant", "support bot"):
            self.refused("answer this reply: complaint", "outbound_send", replies=[{**r, "person": name} if r["type"] == "complaint" else r for r in replies])
        for limit in ("0.3", "0.5"):
            self.refused("must stay below 0.3", "outbound_send", limits=[{**r, "limit": limit} if r["control"] == "spam report percent" else r for r in LIMITS])

    def test_a_campaign_over_its_ceiling_is_paused_first(self):
        over = {**CAMPAIGN, "over_ceiling": True, "tracking_proven": False, "changes": 0}
        self.refused("the result is pause, not fix", "paid_weekly", campaigns=[{**over, "result": "fix"}])
        self.passes("paid_weekly", campaigns=[{**over, "result": "pause"}])

    def test_an_agent_without_approval_only_reads_a_money_screen(self):
        for action in ("create", "edit", "activate"):
            self.refused("do not open this screen", "money_screen", action=action, approval=" ")
        self.passes("money_screen", action="read", approval="", created_paused=False, read_back_matches=False, create_approval="")
        self.passes("money_screen", action="edit", created_paused=False, read_back_matches=False, create_approval="")
        self.refused("the action is", "money_screen", action="look around")

    def test_a_campaign_is_created_paused_and_switched_on_separately(self):
        for action in ("create", "activate"):
            self.refused("created paused", "money_screen", action=action, created_paused=False)
        self.refused("read the paused campaign back", "money_screen", read_back_matches=False)
        for earlier in ("", "AP-2", " AP-2 "):
            self.refused("its own approval", "money_screen", create_approval=earlier)
        self.passes("money_screen", action="create", read_back_matches=False, create_approval="")

    def test_a_published_page_is_looked_at_later(self):
        for when in ("2026-03-02T09:00:00+00:00", "2026-03-02T08:00:00+00:00", "2026-03-02T11:00:00", "", "2999-01-01T00:00:00+00:00"):
            self.refused("later, as a separate step", "published", checked_at=when)
        for field, value in (("signed_out", False), ("right_version_seen", False), ("address", "the news page")):
            self.refused("signed out and see the right version", "published", **{field: value})
        self.refused("an extra was left on, and it needs its own approval: email subscribers", "published", extras_left_on=["email subscribers"])

    def test_no_exact_words_means_the_criterion_is_not_met(self):
        row = PLANS["prospects"]["criteria"][0]
        for field, value in (("quote", ""), ("quote", " "), ("quote", "about 12 field crews"), ("quote", "crews"), ("read_on", "2999-01-01"), ("saved_text", ""), ("source", ""), ("read_on", "last week")):
            self.refused("'has field crews' is not met", "prospects", criteria=[{**row, field: value}])
        self.passes("prospects", criteria=[{**row, "met": False, "quote": "", "source": "", "saved_text": "", "sentence": ""}])

    def test_a_quote_matches_whole_words_and_shows_its_sentence(self):
        row = PLANS["prospects"]["criteria"][0]
        hit = {"criterion": "uses licensed installers", "quote": "licensed installers", "saved_text": "We use unlicensed installers.", "sentence": "We use unlicensed installers."}
        self.refused("no exact words from a named, dated source", "prospects", criteria=[{**row, **hit}])
        self.refused("give the whole sentence", "prospects", criteria=[{**row, "sentence": ""}])
        self.refused("give the whole sentence", "prospects", criteria=[{**row, "sentence": "Other words entirely."}])
        self.refused("give the whole sentence", "prospects", criteria=[{**row, "sentence": "Not in the text, our 12 field crews."}])

    def test_a_quote_needs_the_whole_sentence_of_the_source(self):
        row = PLANS["prospects"]["criteria"][0]
        negated = {"criterion": "operates field crews", "quote": "operate field crews", "sentence": "operate field crews", "saved_text": "We do not operate field crews."}
        self.refused("give the whole sentence of the source", "prospects", criteria=[{**row, **negated}])
        self.refused("give the whole sentence of the source", "prospects", criteria=[{**row, **negated, "sentence": "do not operate field crews"}])
        self.passes("prospects", criteria=[{**row, **negated, "quote": "not operate", "sentence": "We do not operate field crews."}])
        two = {"saved_text": "First we hire. We run our 12 field crews!\n\nThen we grow."}
        self.passes("prospects", criteria=[{**row, **two, "sentence": "We run our 12 field crews!"}])
        self.refused("give the whole sentence of the source", "prospects", criteria=[{**row, **two, "sentence": "First we hire. We run our 12 field crews!"}])

    def test_the_template_says_a_person_reads_each_sentence(self):
        text = (FOLDER / "FORMS" / "OUTBOUND_SEQUENCES.md").read_text(encoding="utf-8")
        self.assertIn("cannot tell whether the sentence says the opposite", text)
        self.assertIn("a person reads each sentence before a prospect counts as met", text)

    def test_a_repeated_or_unnamed_row_does_not_count_as_a_second_one(self):
        for kind, rows, count, key in (("deal_watch", "deals", "deals_expected", "deal"), ("tracking", "events", "events_expected", "event"), ("paid_weekly", "campaigns", "campaigns_expected", "campaign")):
            row = PLANS[kind][rows][0]
            self.refused("share an identifier", kind, **{rows: [row, dict(row)], count: 2})
            self.refused("share an identifier", kind, **{rows: [row, {**row, key: " " + row[key].upper()}], count: 2})
            self.refused("needs its own identifier", kind, **{rows: [{**row, key: ""}]})

    def test_a_control_named_twice_is_refused(self):
        stop = [r for r in LIMITS if r["control"] == "complaints"][0]
        self.refused("complaints is listed more than once", "outbound_send", limits=[{**stop, "now": "1"}, *LIMITS])
        self.refused("complaints is listed more than once", "outbound_send", limits=[*LIMITS, {**stop, "now": "1"}])
        self.refused("complaints is listed more than once", "outbound_send", limits=[*LIMITS, dict(stop)])
        for label in ("complaints ", "Complaints", " COMPLAINTS", "complaints\u00a0"):
            self.refused("complaints is listed more than once", "outbound_send", limits=[*LIMITS, {**stop, "control": label}])
            self.refused("reached its limit", "outbound_send", limits=[*[r for r in LIMITS if r["control"] != "complaints"], {**stop, "control": label, "now": "1"}])
        self.refused("is not one of the supported controls", "outbound_send", limits=[*LIMITS, {**stop, "control": "complaint count"}])
        self.refused("is not one of the supported controls", "outbound_send", limits=[*LIMITS, {"control": "", "limit": "1", "now": "0"}])
        self.passes("outbound_send", limits=[{**r, "control": r["control"].title() + " "} for r in LIMITS])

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

    def frozen(self, why, **fields):
        code, out = self.run_it("ad_brake", {**copy.deepcopy(PLANS["ad_brake"]), **fields})
        self.assertEqual(code, 1, out)
        self.assertIn("freeze: ", out)
        self.assertIn(why, out)
        self.assertNotRegex(out, r"\d")                         # a freeze shows no figure

    def test_the_brake_freezes_on_margins_that_are_out_of_date(self):
        for day in ((TODAY - datetime.timedelta(days=2)).isoformat(), "", "soon"):
            self.frozen("out of date", good_until=day)
        self.frozen("profit floor", profit_floor_percent="")
        self.frozen("record today as the first day", good_until="")
        for field in ("finance_sales", "ad_spend"):
            self.frozen("to measure", **{field: 0})

    def test_no_paid_launch_or_increase_without_a_freeze_limit(self):
        for missing in ("", "0", "soon"):
            self.refused("has not set the freeze limit, so spend nothing", "paid", freeze_limit_days=missing)
            self.frozen("has not set the freeze limit", freeze_limit_days=missing)
        self.passes("paid", spend=0, freeze_limit_days="")

    def test_a_freeze_that_reaches_its_limit_goes_to_the_owner(self):
        ago = lambda n: (TODAY - datetime.timedelta(days=n)).isoformat()
        for began in (ago(8), ago(7)):
            self.frozen("tell the owner and propose to pause", good_until="", frozen_since=began)
            self.frozen("pause the running advertising now, as the owner approved in advance", good_until="", frozen_since=began, automatic_pause_approved_by="owner")
        self.frozen("cannot be checked: tell the owner", freeze_limit_days="", frozen_since=ago(1))
        for began in (ago(-2), "last week"):                    # a future or unreadable start date never triggers the automatic pause
            for approved in ("", "owner"):
                self.frozen("cannot be checked: tell the owner, and keep every increase frozen", good_until="", frozen_since=began, automatic_pause_approved_by=approved)
                code, out = self.run_it("ad_brake", {**PLANS["ad_brake"], "good_until": "", "frozen_since": began, "automatic_pause_approved_by": approved})
                self.assertNotIn("pause the running advertising now", out)
        code, out = self.run_it("ad_brake", {**PLANS["ad_brake"], "good_until": "", "frozen_since": ago(5)})
        self.assertEqual(code, 1)
        self.assertNotIn("pause", out)
        self.passes("ad_brake", frozen_since=ago(8))            # current figures end the freeze

    def test_the_brake_freezes_when_a_cost_is_missing(self):
        for i, row in enumerate(COSTS):
            others = COSTS[:i] + COSTS[i + 1:]
            self.frozen(row["cost"], costs=others)
            self.frozen(row["cost"], costs=[*others, {**row, "source": " "}])
            self.frozen(row["cost"], costs=[*COSTS, row])
        self.frozen("packing", costs=[*COSTS, {"cost": "packing", "amount": 0, "source": ""}])
        self.passes("ad_brake", costs=[*COSTS[:3], {"cost": "returns", "amount": 0, "source": "Finance: no returns on this service"}])

    def test_the_brake_compares_the_total_and_the_last_extra_spend(self):
        """The worked example in MEASUREMENT.md: 4.40 in total is enough, and 2.00 for the last 1,000 is not."""
        example = {"net_sales": 22000, "ad_spend": 5000, "previous_net_sales": 20000, "previous_ad_spend": 4000}
        self.refused("the last extra spend brought 2.00 in sales for each 1 spent, and 3.33 is needed", "ad_brake", **example)
        self.assertNotIn("the total", self.run_it("ad_brake", {**PLANS["ad_brake"], **example})[1])
        self.refused("the total brought 3.00", "ad_brake", net_sales=12000, previous_net_sales=12000, previous_ad_spend=4000)
        self.passes("ad_brake", net_sales=10000, ad_spend=3000, previous_net_sales=10000, previous_ad_spend=3000)     # exactly 3.33
        self.refused("the total", "ad_brake", net_sales=9999, ad_spend=3000, previous_net_sales=9999, previous_ad_spend=3000)
        for before in (4000, 5000):                             # spend did not rise, and sales fell: only the total counts
            self.passes("ad_brake", previous_net_sales=24000, previous_ad_spend=before)
        self.refused("does not cover the profit floor", "ad_brake", profit_floor_percent="40")
        text = (FOLDER / "OPERATIONS" / "MEASUREMENT.md").read_text(encoding="utf-8")
        for words in ("8,000 / 20,000 = 40%", "1 / 0.30 = 3.33", "| Sales per 1 spent | 5.00 | 4.40 | 2.00 |", "| Left after advertising, at 40% | 4,000 | 3,800 | -200 |"):
            self.assertIn(words, text)
        margin = 1 - sum(c["amount"] for c in COSTS) / 20000
        self.assertEqual([round(s * margin - a) for s, a in ((20000, 4000), (22000, 5000), (2000, 1000))], [4000, 3800, -200])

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
        routes = {"outbound_test": "outbound", "public_action": "organic-social", "comments": "organic-social", "paid": "paid-campaign", "ad_brake": "paid-campaign",
                  "replace_copy": "website-search", "video": "creative-video"}
        for kind, route in routes.items():
            self.assertIn("`%s`: " % kind, text)
            self.assertIn("`%s`" % kind, (FOLDER / "ROUTES" / (route + ".md")).read_text(encoding="utf-8"))
        self.assertIn("`claim`: ", text)
        for needed in ("It grants no authority.", "check_preflight.py", "never replaces the budget caps", "*owner decides*"):
            self.assertIn(needed, text)


if __name__ == "__main__":
    unittest.main()
