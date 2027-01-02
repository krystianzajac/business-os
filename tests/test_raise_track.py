"""The Raise track: every rule, what counts as money, who may be approached, and the example round.

Run: python3 -I -m unittest discover -s tests -p test_raise_track.py
"""
import copy
import json
import os
import shlex
import shutil
import sys
import unicodedata
import unittest
from unittest import mock
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
from test_growth_track import DAY, TRACK, Case, load, rules, runs, track  # noqa: E402
import records  # noqa: E402

OWNER = "Robin Vale"
HUGE = {"amount": 10 ** 12, "currency": "GBP"}
NONE = {"amount": 0, "currency": "GBP"}


def broken(rule, answers):
    """The smallest change to the example round that the rule exists to catch."""
    answers = copy.deepcopy(answers)
    rule = rules.in_range(rule)
    kind, q, column = rule["kind"], rule["q"], rule.get("column")
    value = answers[q]["value"]
    rows = [r["cells"] for r in value if all(r["cells"].get(c) in v for c, v in rule.get("where", {}).items())] if isinstance(value, list) else []
    if q in ("@records", "@business_records") and kind == "filled" and not rows:
        value.append({"id": "in", "cells": {c: v[0] for c, v in rule["where"].items()}})
        rows = [value[-1]["cells"]]
        rows[0].update({c: "x" for c in rule["columns"]})
    if q in ("@records", "@business_records") and kind == "sum_max":
        value.append({"id": "extra", "cells": {"stage": rule["where"]["stage"][0], "amount": HUGE}})
    elif q in ("@records", "@business_records") and kind == "sum_min":
        answers[rule["min_q"]]["value"] = HUGE
    elif kind == "sum_max":
        answers[q]["value"] = HUGE
    elif kind == "sum_min":
        answers[q]["value"] = value[:1] if column else NONE
    elif kind == "present":
        del answers[q]
    elif kind == "at_least":
        answers[q]["value"] = [r for r in value if r["cells"] not in rows]
    elif kind == "filled":
        rows[0].pop(rule["columns"][0])
    elif kind == "one_of" and column:
        rows[0][column] = "draft"
    elif kind == "one_of":
        answers[q]["value"] = "not_checked"
    elif kind == "not_older":
        answers[q]["value"] = "2020-01-01"
    elif kind == "in_order":
        value.reverse()
    elif kind == "once":
        rows[1][column] = rows[0][column]
    elif kind == "same_by":
        rows[1][column] = HUGE
    elif kind == "refers":
        rows[0][column] = "nowhere"
    else:
        raise AssertionError("no broken case for " + kind)
    return answers


class Raise(Case):
    def setUp(self):
        super().setUp()
        self.track = track.load_track("raise")

    def records(self, file, change):
        data = load(file)
        change(data["audiences"]["main"]["records"])
        file.write_text(json.dumps(data), encoding="utf-8")

    def test_every_rule_passes_the_example_round_and_catches_its_broken_case(self):
        data = load(TRACK / "examples/raise/answers.json")
        answers = track.view(data, "main", self.track)["answers"]
        for step in self.track["steps"]:
            for rule in step["rules"]:
                with self.subTest(rule["id"]):
                    self.assertEqual(rules.decide(rule, answers, DAY)[0], "passed")
                    self.assertEqual(rules.decide(rule, broken(rule, answers), DAY)[0], "failed")

    def test_the_rules_are_the_ones_meant(self):
        self.assertEqual([r["id"] for s in self.track["steps"] for r in s["rules"]], [
            "round.r1", "round.r2", "round.r4",
            "story.r1", "story.r2", "story.r3", "story.r4", "story.r5",
            "investors.r1", "investors.r2", "investors.r3", "investors.r4", "investors.r5",
            "chain.r1", "chain.r2", "chain.r3", "chain.r4",
            "waiting.r1", "waiting.r2", "waiting.r3", "waiting.r4",
            "ask.r1", "ask.r2", "ask.r3", "ask.r4", "ask.r5", "ask.r6", "ask.r7",
            "scoreboard.r3", "scoreboard.r6", "scoreboard.r7"])

    def test_the_example_round_is_confirmed_and_its_receipts_passed_and_still_hold(self):
        file = self.business("raise")
        self.assertEqual(set(self.states(file).values()), {"confirmed"})
        receipts = [load(p) for p in (file.parent / "receipts").glob("*.json") if not p.name.endswith(".output.json")]
        self.assertEqual({r["step"]["id"] for r in receipts}, {s["id"] for s in self.track["steps"]})
        self.assertEqual({r["verdict"] for r in receipts}, {"passed"})
        for receipt in receipts:
            self.ok("verify", receipt["run"], file)

    def test_the_closing_has_a_link_it_waits_for_and_the_figures_are_a_month_old_at_most(self):
        answers = track.view(load(TRACK / "examples/raise/answers.json"), "main", self.track)["answers"]
        found = {r["id"]: r for s in self.track["steps"] for r in s["rules"]}
        links = copy.deepcopy(answers)
        for row in links["chain.links"]["value"]:
            row["cells"]["waits"] = "no"
        self.assertEqual(rules.decide(found["chain.r4"], links, DAY)[0], "failed")
        for day, outcome in (("2026-12-03", "passed"), ("2026-12-02", "failed")):
            old = dict(answers, **{"story.as_of": {"value": day}})
            self.assertEqual(rules.decide(found["story.r1"], old, DAY)[0], outcome)

    def test_what_reopens_a_step(self):
        self.assertEqual({e["id"]: e.get("every") for e in self.track["events"] if len(e) > 1}, {"new_day": "day"})
        for event, step in (("new_day", "scoreboard"), ("figures_changed", "story"), ("figures_changed", "ask")):
            file = self.business("raise")
            self.ok("event", event, file)
            self.assertEqual(self.states(file)[step], "out_of_date", event)
            shutil.rmtree(file.parent)

    def test_only_signed_and_received_money_counts(self):
        self.assertEqual([s["id"] for s in self.track["stages"] if s["counts"]], ["signed", "received"])

    def figures(self, file):
        line = json.loads(self.ok("status", file, "--json"))["round"]
        return {k: v["amount"] // 100 if isinstance(v, dict) else v for k, v in line.items()}

    def sign(self, file, who, amount):
        self.records(file, lambda rows: next(r for r in rows if r["who"] == who).update(stage="signed", amount=amount * 100, currency="GBP"))

    def test_nobody_types_a_sum(self):
        asked = [q["id"] for s in self.track["steps"] for q in s["questions"]]
        for gone in ("round.signed", "round.open", "scoreboard.signed", "scoreboard.received", "scoreboard.yes_words", "scoreboard.talks", "scoreboard.open", "scoreboard.longest"):
            self.assertNotIn(gone, asked)
        self.assertEqual([len(s["questions"]) for s in self.track["steps"]], [5, 3, 3, 2, 1, 1, 2])
        self.assertEqual(self.figures(self.business("raise")), {"target": 420000, "signed": 60000, "received": 0, "open": 360000, "yes_in_words": 80000,
                                                               "oversubscribed_by": 0, "oversubscription_allowed": None, "other_currencies": [],
                                                               "not_on_the_list": [{"id": "d1", "who": "Tobias Fenn"}]})

    def test_signatures_in_a_row_change_the_figures_and_reopen_nothing(self):
        file = self.business("raise")
        answers = load(file)["answers"]
        for who, amount, signed, still_open, over, allowed in (("Ines Marr", 80000, 140000, 280000, 0, None), ("Cobb Lane Angels", 150000, 290000, 130000, 0, None),
                                                               ("Oren Pike", 50000, 340000, 80000, 0, None), ("Quill Street Fund", 150000, 490000, 0, 70000, True),
                                                               ("Quill Street Fund", 200000, 540000, 0, 120000, False)):
            with self.subTest(who=who, signed=signed):
                self.sign(file, who, amount)
                line = self.figures(file)
                self.assertEqual((line["signed"], line["open"], line["oversubscribed_by"], line["oversubscription_allowed"]), (signed, still_open, over, allowed))
                self.assertEqual(set(self.states(file).values()), {"confirmed"})
        self.assertEqual(load(file)["answers"], answers)
        self.assertIn("Oversubscribed by GBP 120,000.00: the maximum or your documents do not allow it.", self.ok("status", file))

    def test_received_is_part_of_signed_and_documents_can_stop_at_the_target(self):
        file = self.business("raise")
        self.records(file, lambda rows: rows[0].update(stage="received"))
        self.assertEqual((self.figures(file)["signed"], self.figures(file)["received"]), (60000, 60000))
        self.sign(file, "Quill Street Fund", 400000)
        self.assertEqual(self.figures(file)["oversubscription_allowed"], True)
        self.ok("answer", self.json_file({"round.documents": {"value": "target_only"}}), file, "--by", OWNER)
        self.assertEqual(self.figures(file)["oversubscription_allowed"], False)
        self.assertNotEqual(self.states(file)["story"], "confirmed")
        self.records(file, lambda rows: rows[-1].update(currency="EUR"))
        self.assertEqual((self.figures(file)["signed"], self.figures(file)["other_currencies"]), (60000, ["EUR"]))

    def test_the_longest_wait_is_worked_out_and_nobody_waiting_fails_nothing(self):
        file = self.business("raise")
        self.records(file, lambda rows: rows[3].update(since="2026-12-23", next_move="us"))
        out = json.loads(self.ok("status", file, "--json"))
        self.assertEqual((out["longest_wait"]["who"], out["longest_wait"]["days"]), ("Oren Pike", 10))
        self.assertEqual((out["open_records"][0]["who"], len(out["open_records"])), ("Oren Pike", 5))
        self.records(file, lambda rows: [r.update(next_move="them") for r in rows])
        self.assertIsNone(json.loads(self.ok("status", file, "--json"))["longest_wait"])
        self.assertIn("Nobody is waiting for us.", self.ok("status", file))
        self.assertEqual(set(self.states(file).values()), {"confirmed"})

    def test_the_list_and_the_records_are_matched_by_id_never_by_name(self):
        answers = track.view(load(TRACK / "examples/raise/answers.json"), "main", self.track)["answers"]
        rule = next(r for s in self.track["steps"] for r in s["rules"] if r["id"] == "investors.r5")
        pounds = lambda n: {"value": {"amount": n * 100, "currency": "GBP"}}
        # 480,000 listed; 60,000 signed by somebody on no row of it
        self.assertEqual(rules.decide(rule, dict(answers, **{"round.target": pounds(540000)}), DAY)[0], "passed")
        file = self.business("raise")
        self.records(file, lambda rows: rows[1].update(stage="signed", who="I. Marr"))
        seen = track.view(load(file), "main", self.track)["answers"]
        self.assertEqual(rules.short_by(rule, dict(seen, **{"round.target": pounds(540001)})), {"amount": 100, "currency": "GBP"})
        out = json.loads(self.ok("status", file, "--json"))
        self.assertEqual([r["who"] for r in out["round"]["not_on_the_list"]], ["Tobias Fenn"])
        self.records(file, lambda rows: rows[2].update(row="nowhere"))
        self.assertIn("Not on the list: Tobias Fenn, Cobb Lane Angels.", self.ok("status", file))

    def unconfirmed(self, file):
        """The same round before the investors step was ever confirmed."""
        data = load(file)
        for name in ("confirmations", "confirmed_once"):
            data[name].pop("investors", None)
        file.write_text(json.dumps(data), encoding="utf-8")

    def message(self, file, row_id, who):
        value = load(file)["answers"]["ask.messages"]["value"]
        rows = [{"id": r["id"], "cells": r["cells"]} for r in value]
        rows.append({"id": row_id, "cells": {"who": who, "message": "GBP 350,000 is still open. Will you take part?", "question": "Will you take part?",
                                             "reply_by": "2027-01-12", "open_told": {"amount": 35000000, "currency": "GBP"}, "status": "sent", "sent_on": "2027-01-06"}})
        self.ok("answer", self.json_file({"ask.messages": {"value": rows}}), file, "--by", OWNER)

    def test_in_a_live_round_a_smaller_signature_or_a_no_stops_nothing(self):
        file = self.business("raise")
        self.sign(file, "Ines Marr", 10000)
        self.records(file, lambda rows: rows[2].update(stage="no"))
        out = json.loads(self.ok("status", file, "--json"))
        self.assertEqual(out["notices"], [{"step": "investors", "rule": "investors.r5", "say": "The list is short by GBP 100,000.00",
                                           "short_by": {"amount": 10000000, "currency": "GBP"}}])
        self.assertIn("  investors: The list is short by GBP 100,000.00", self.ok("status", file))
        self.assertEqual(set(self.states(file).values()), {"confirmed"})
        self.assertIn("notice   investors.r5", self.ok("check", "investors", file))
        self.message(file, "m4", "i4")
        self.ok("confirm", "ask", file, "--by", OWNER)
        for step in ("waiting", "scoreboard"):
            self.ok("confirm", step, file, "--by", OWNER)
        self.ok("start", "ask", file, "--agent", "helper", "--model", "m")
        # the list itself changed: it is confirmed again, short as it is
        self.ok("answer", self.json_file({"investors.if_no": {"value": "Two more introductions"}}), file, "--by", OWNER)
        self.ok("confirm", "investors", file, "--by", OWNER)
        # money in another currency cannot be added: told, not stopped
        self.records(file, lambda rows: rows[0].update(currency="EUR"))
        self.assertEqual(json.loads(self.ok("status", file, "--json"))["notices"][0]["short_by"], None)
        self.ok("check", "investors", file)

    def test_before_the_first_confirmation_a_short_list_is_told_and_goes_on(self):
        file = self.business("raise")
        self.unconfirmed(file)
        self.sign(file, "Ines Marr", 10000)
        self.records(file, lambda rows: rows[2].update(stage="no"))
        self.assertIn("notice   investors.r5", self.ok("check", "investors", file))
        self.ok("confirm", "investors", file, "--by", OWNER)
        self.assertIn("investors: The list is short by GBP", self.ok("status", file))

    def test_a_step_that_sends_says_when_it_may_and_who_sends_otherwise(self):
        for step in self.track["steps"]:
            text = self.ok("skill", step["id"], "--track", "raise")
            with self.subTest(step["id"]):
                same = "under an approved start sheet that names `copywriting` and allows sending, the sheet is the approval, the verifier checks each message against it and the run sends; otherwise the message owner approves and sends."
                self.assertIn(same, (TRACK.parent / "START_HERE.md").read_text(encoding="utf-8"))
                self.assertEqual("Writing and sending are two jobs: " + same in text, step["needs_sheet"])

    def test_a_round_block_must_read_money_and_count_only_signed_money(self):
        for change in ({"target": "round.valuation"}, {"maximum": "nothing"}, {"documents": {"q": "nothing", "allow_over": []}}, {"signed": ["signed", "received", "talking"]},
                       {"received": ["talking"]}, {"words": ["signed"]},
                       {"list": "round.target"}, {"gone": ["nowhere"]}):
            with self.subTest(change=change), self.assertRaisesRegex(rules.Refused, "round:"):
                track.check_round(dict(self.track, round=dict(self.track["round"], **change)))

    def test_round_vectors(self):
        for vector in load(TRACK / "vectors/round.json"):
            with self.subTest(vector["name"]):
                self.assertEqual(rules.round_line(vector["block"], vector["answers"], vector["records"]), vector["line"])

    def test_only_steps_that_send_need_the_sheet(self):
        self.assertEqual([s["id"] for s in self.track["steps"] if s["needs_sheet"]], ["waiting", "ask"])
        file = self.tmp / "answers.json"
        self.ok("init", file, "--track", "raise", "--business", "X", "--owner", OWNER, "--path", "raise")
        self.ok("start", "round", file, "--agent", "helper", "--model", "m")
        example = self.business("raise")
        data = load(example)
        data["sheet"] = None
        example.write_text(json.dumps(data), encoding="utf-8")
        for step in ("waiting", "ask"):
            self.refused("no start sheet", "start", step, example, "--agent", "helper", "--model", "m")

    def asked(self, file, **cells):
        value = load(file)["answers"]["waiting.questions"]["value"]
        rows = [{"id": r["id"], "cells": r["cells"]} for r in value if r["id"] != "w3"]
        rows.append({"id": "w3", "cells": dict({"asked_on": "2027-01-05", "who": "Ines Marr", "question": "Can we meet at ten?",
                                                "status": "waiting"}, **cells)})
        return self.ok("answer", self.json_file({"waiting.questions": {"value": rows}}), file, "--by", OWNER)

    def test_a_question_that_changes_nothing_holds_nobody_and_is_listed_first(self):
        file = self.business("raise")
        due = json.loads(self.ok("event", "investor_asked", file, "--json"))["due"]
        self.assertEqual((due[0]["step"], due[1]["step"]), (None, "waiting"))
        for cells in ({"changes": "no"}, {}):
            with self.subTest(cells):
                self.asked(file, **cells)
                self.assertEqual(self.states(file)["ask"], "confirmed")
                out = self.ok("status", file)
                self.assertIn("since 2027-01-05  Ines Marr: Can we meet at ten? (new approaches go on)", out)
                self.assertLess(out.index("Questions waiting for our answer"), out.index("To contact next"))
                pack = json.loads(self.ok("start", "ask", file, "--agent", "helper", "--model", "m", "--json"))
                self.assertNotIn("Draft only:", pack["authority"])

    def start_ask(self, file):
        return json.loads(self.ok("start", "ask", file, "--agent", "helper", "--model", "m", "--json"))

    def finish_ask(self, file, run, kind):
        output = {"answers": {}, "effects": [{"kind": kind, "what": "message", "record": "sent folder, " + kind, "count": 1, "amount": None}]}
        self.run_cli("finish", run, self.json_file(output, "out.json"), file)
        return load(file.parent / "receipts" / (run + ".json"))

    def failed(self, receipt):
        return [c["rule"] for c in receipt["checks"] if c["outcome"] == "failed"]

    def may_follow_up(self, file):
        self.ok("sheet", file, "--by", OWNER, "--expires", "2027-03-31", "--skill", "copywriting", "--may", "send", "--may", "follow_up", "--per-day", "10")

    def test_an_open_question_that_changes_terms_leaves_only_follow_ups(self):
        file = self.business("raise")
        self.may_follow_up(file)
        self.asked(file, changes="yes")
        self.assertEqual(self.states(file)["ask"], "out_of_date")
        self.assertEqual(self.states(file)["scoreboard"], "confirmed")
        self.assertIn("new approaches wait for this answer", self.ok("status", file))
        self.refused("No open question changes", "confirm", "ask", file, "--by", OWNER)
        pack = self.start_ask(file)
        self.assertEqual(pack["limits"]["may"], ["follow_up"])
        self.assertIn("Only follow-ups to people already approached, until the question from Ines Marr (Can we meet at ten?) is answered.", pack["authority"])
        self.assertNotIn("effect:allowed", self.failed(self.finish_ask(file, pack["run"], "follow_up")))
        self.assertIn("effect:allowed", self.failed(self.finish_ask(file, self.start_ask(file)["run"], "send")))

    def test_with_no_follow_ups_on_the_sheet_an_open_question_leaves_drafts(self):
        file = self.business("raise")
        self.asked(file, changes="yes")  # the example's sheet allows send and answer
        pack = self.start_ask(file)
        self.assertIn("Draft only: an open question holds new approaches", pack["authority"])

    def test_a_question_that_comes_up_during_a_run_is_noted_and_the_run_is_not_failed_for_it(self):
        file = self.business("raise")
        pack = self.start_ask(file)
        self.asked(file, changes="yes")
        receipt = self.finish_ask(file, pack["run"], "send")
        self.assertEqual(receipt["question_meanwhile"], ["Ines Marr (Can we meet at ten?)"])
        self.assertNotIn("ask.r7", self.failed(receipt))
        self.assertNotIn("effect:allowed", self.failed(receipt))
        self.assertEqual(receipt["effects"][0]["kind"], "send")

    def test_the_round_is_the_business_s_whichever_audience_is_asked(self):
        file = self.business("raise")
        data = load(file)
        data["audiences"]["second"] = track.new_audience("raise")
        records = data["audiences"]["main"]["records"]
        data["audiences"]["second"]["records"] = [records.pop(0)]  # the signed 60,000
        data["answers"]["round.target"]["value"] = {"amount": 50000000, "currency": "GBP"}
        rows = data["answers"]["investors.list"]["value"]
        self.assertEqual(sum(r["cells"]["amount"]["amount"] for r in rows), 48000000)
        for name in ("main", "second"):
            with self.subTest(name):
                seen = track.view(data, name, self.track)
                failed = [c["rule"] for c in track.check_step(self.track, seen, "investors", DAY) if c["outcome"] not in track.FINE]
                self.assertEqual(failed, [])
                ids = [r["id"] for r in runs.build_pack(self.track, data, name, track.step_of(self.track, "ask"), DAY)["records"]]
                self.assertEqual(sorted(ids), ["d1", "d2", "d3", "d4", "d5"])

    def test_every_rule_that_means_the_round_says_so(self):
        for made in (self.track, track.load_track()):
            for step in made["steps"]:
                for rule in step["rules"]:
                    if track.of_business(step) and "@records" in (rule["q"], rule.get("plus", {}).get("q")):
                        with self.subTest(rule["id"]):
                            self.assertEqual(rule.get("range"), "business")


class OneFault(Case):
    """A fault holds only the thing it is in, and progress asks for no new confirmation. Each case is a day an owner would lose."""

    def setUp(self):
        super().setUp()
        self.track = track.load_track("raise")

    def table(self, file, qid):
        value = load(file)["answers"][qid]["value"]
        return [{"id": r["id"], "cells": dict(r["cells"])} for r in value]

    def answer(self, file, qid, value):
        return self.ok("answer", self.json_file({qid: {"value": value}}), file, "--by", OWNER)

    def agent(self, file, qid, value, name="helper"):
        # a proposal for one of the owner's own questions is only in a file written earlier, by somebody not named: it is
        # made here with a track that lets an agent answer that question
        made = self.track
        if "agent" not in track.questions(made)[qid]["who"]:
            name, made = track.NOT_NAMED, copy.deepcopy(made)
            track.questions(made)[qid]["who"].append("agent")
        data = load(file)
        item = {"value": value, "evidence": [{"kind": "record", "source": "inbox", "date": "2027-01-05", "quote": "", "checked_by": None}]}
        track.put(made, data, "main", qid, item, "agent", name, DAY)
        file.write_text(json.dumps(data), encoding="utf-8")

    def pack(self, file, step):
        return runs.build_pack(self.track, load(file), "main", track.step_of(self.track, step), DAY)

    def all_confirmed(self, file):
        self.assertEqual(set(self.states(file).values()), {"confirmed"}, self.ok("status", file))

    def test_one_figure_without_a_source_is_left_out_and_everything_else_goes_on(self):
        file = self.business("raise")
        rows = self.table(file, "story.facts")
        rows.append({"id": "x", "cells": {"figure": "Waiting list", "value": "300 sites", "kind": "forecast"}})
        self.answer(file, "story.facts", rows)
        self.assertIn("story: Waiting list is left out. Each figure says what sort it is, where it comes from and its date. (needs: ", self.ok("status", file))
        self.ok("confirm", "story", file, "--by", OWNER)
        self.all_confirmed(file)
        self.assertNotIn("Waiting list", json.dumps(self.pack(file, "ask")["answers"]))
        self.assertIn("Waiting list", json.dumps(self.pack(file, "story")["answers"]))  # whoever puts it right sees it

    def test_a_duplicate_or_a_missing_amount_holds_that_line_only(self):
        file = self.business("raise")
        rows = self.table(file, "investors.list")
        rows.append({"id": "x", "cells": dict(rows[0]["cells"])})
        rows.append({"id": "y", "cells": {"name": "Moor Gate", "kind": "new", "basis": "our_guess"}})
        self.answer(file, "investors.list", rows)
        self.all_confirmed(file)
        out = self.ok("status", file)
        self.assertIn("is left out. Each person is listed once.", out)
        self.assertIn("investors: Moor Gate is left out.", out)
        sent = [r["id"] for r in self.pack(file, "ask")["answers"]["investors.list"]]
        self.assertNotIn("x", sent)
        self.assertNotIn("y", sent)
        self.assertIn(rows[0]["id"], sent)

    def test_a_link_done_a_person_added_and_a_day_moved_are_progress(self):
        file = self.business("raise")
        links = self.table(file, "chain.links")
        for link in links:
            link["cells"].update(state="done", by="2027-02-01")
        self.answer(file, "chain.links", links)
        self.answer(file, "chain.date", "2027-03-01")
        rows = self.table(file, "investors.list")
        rows.append({"id": "x", "cells": {"name": "Moor Gate", "kind": "new", "basis": "our_guess", "amount": {"amount": 100, "currency": "GBP"}}})
        self.answer(file, "investors.list", rows)
        self.ok("event", "link_moved", file)
        self.all_confirmed(file)

    def test_an_agent_adds_somebody_of_a_kind_nobody_approved_yet(self):
        file = self.business("raise")
        rows = self.table(file, "investors.list")
        rows = [r for r in rows if r["cells"]["kind"] != "new"]
        self.answer(file, "investors.list", rows)
        self.ok("confirm", "investors", file, "--by", OWNER)
        more = {"name": "Known Friend", "kind": "warm", "basis": "our_guess", "amount": {"amount": 100, "currency": "GBP"}}
        self.agent(file, "investors.list", rows + [{"id": "w", "cells": more}, {"id": "n", "cells": dict(more, name="Cold Fund", kind="new")}])
        out = self.ok("status", file)
        self.assertIn("investors: Cold Fund is left out. Nobody of this kind has been approved yet", out)
        self.assertNotIn("Known Friend is left out", out)
        sent = [r["id"] for r in self.pack(file, "ask")["answers"]["investors.list"]]
        self.assertIn("w", sent)
        self.assertNotIn("n", sent)
        self.assertEqual(self.states(file)["investors"], "confirmed")
        self.ok("confirm", "investors", file, "--by", OWNER)
        self.assertNotIn("Cold Fund is left out", self.ok("status", file))

    def test_a_claim_an_agent_changes_waits_while_the_confirmed_claim_goes_on(self):
        file = self.business("raise")
        rows = self.table(file, "story.facts")
        old = rows[0]["cells"]["value"]
        rows[0]["cells"]["value"] = "a bigger figure"
        self.agent(file, "story.facts", rows)
        self.all_confirmed(file)
        out = self.ok("status", file)
        self.assertIn("Waits for your yes or no", out)
        self.assertIn("confirm story", out)
        self.assertEqual(self.pack(file, "ask")["answers"]["story.facts"][0]["cells"]["value"], old)
        self.ok("start", "ask", file, "--agent", "helper", "--model", "m")
        self.ok("confirm", "story", file, "--by", OWNER)
        self.assertEqual(load(file)["answers"]["story.facts"]["value"][0]["cells"]["value"], "a bigger figure")
        self.assertEqual(self.states(file)["investors"], "out_of_date")

    figures, records = Raise.figures, Raise.records

    def rows_of(self, file):
        return load(file)["audiences"]["main"]["records"]

    def held(self, file, qid):
        data = load(file)
        return data["answers"].get(qid) or data["audiences"]["main"]["answers"][qid]

    def waiting(self, file):
        return [(p["q"], p["line"], p["field"]) for p in load(file)["proposals"]]

    def numbers(self, file):
        return [p["id"] for p in load(file)["proposals"]]

    def gbp(self, amount):
        return {"amount": amount * 100, "currency": "GBP"}

    def test_the_owner_repeats_a_proposed_value_and_it_counts_at_once(self):
        file = self.business("raise")
        self.agent(file, "round.target", self.gbp(450000))
        self.assertEqual(self.held(file, "round.target")["value"], self.gbp(420000))
        self.answer(file, "round.target", self.gbp(450000))
        self.assertEqual((self.held(file, "round.target")["value"], self.waiting(file)), (self.gbp(450000), []))

    def test_saving_an_unchanged_confirmed_value_keeps_it_confirmed_and_an_agents_change_still_waits(self):
        file = self.business("raise")
        self.answer(file, "round.target", self.gbp(420000))
        self.assertEqual(self.held(file, "round.target")["status"], "confirmed")
        self.agent(file, "round.target", self.gbp(900000))
        self.assertEqual(self.held(file, "round.target")["value"], self.gbp(420000))
        self.assertEqual(self.waiting(file), [("round.target", None, None)])

    def test_an_unconfirmed_target_flows_into_no_total_and_no_message(self):
        file = self.business("raise")
        before = self.figures(file)
        self.agent(file, "round.target", self.gbp(900000))
        self.assertEqual(self.figures(file), before)
        self.assertEqual(self.pack(file, "ask")["answers"]["round.target"], self.gbp(420000))
        self.assertNotIn(str(self.gbp(900000)["amount"]), json.dumps(self.pack(file, "ask")))

    def test_confirming_one_line_takes_that_line_and_not_its_neighbour(self):
        file = self.business("raise")
        rows = self.table(file, "story.facts")
        more = [{"id": i, "cells": dict(rows[0]["cells"], figure="Figure " + i)} for i in ("n1", "n2")]
        self.agent(file, "story.facts", rows + more)
        self.ok("confirm", "story.facts#n1", file, "--by", OWNER, "--seen", "99")
        ids = [r["id"] for r in self.held(file, "story.facts")["value"]]
        self.assertIn("n1", ids)
        self.assertNotIn("n2", ids)
        self.assertEqual(self.waiting(file), [("story.facts", "n2", None)])

    def test_an_unapproved_kind_of_investor_stays_out_whoever_wrote_the_list_last(self):
        file = self.business("raise")
        rows = [r for r in self.table(file, "investors.list") if r["cells"]["kind"] != "new"]
        self.answer(file, "investors.list", rows)
        self.ok("confirm", "investors", file, "--by", OWNER)
        more = {"name": "Cold Fund", "kind": "new", "basis": "our_guess", "amount": self.gbp(1)}
        with_cold = rows + [{"id": "n", "cells": more}]
        self.agent(file, "investors.list", with_cold)
        self.answer(file, "investors.list", with_cold + [{"id": "w", "cells": dict(more, name="Known Friend", kind="warm")}])
        self.assertIn("investors: Cold Fund is left out.", self.ok("status", file))
        self.agent(file, "investors.list", self.table(file, "investors.list"))
        self.assertIn("investors: Cold Fund is left out.", self.ok("status", file))
        self.assertNotIn("Known Friend is left out", self.ok("status", file))

    def test_an_agent_filling_an_empty_field_of_a_confirmed_step_is_a_proposal_and_the_confirmation_stays(self):
        file = self.business("raise")
        rows = self.table(file, "story.hard")
        rows.append({"id": "q2", "cells": {"question": "How long does delivery take?"}})
        self.answer(file, "story.hard", rows)
        self.ok("confirm", "story", file, "--by", OWNER)
        before = self.states(file)
        rows[-1]["cells"]["answer"] = "About two weeks."
        self.agent(file, "story.hard", rows)
        self.assertNotIn("answer", self.held(file, "story.hard")["value"][-1]["cells"])
        self.assertEqual(self.waiting(file), [("story.hard", "q2", "answer")])
        self.assertEqual(self.states(file), before)

    def test_sent_rewrites_no_message_to_somebody_else_and_an_older_one_keeps_what_it_quoted(self):
        file = self.business("raise")
        self.refused("is to somebody else", "record", "change", "d4", file, "--sent", "m1", "--by", OWNER)
        self.answer(file, "round.target", self.gbp(450000))
        self.ok("record", "change", "d2", file, "--stage", "asked", "--sent", "m1", "--by", OWNER)
        sent = next(r for r in self.rows_of(file) if r["id"] == "d2")["sent"]
        self.assertEqual((sent["quoted"], sent["day"]), (self.gbp(360000), "2027-01-04"))

    def test_an_agent_takes_back_no_money_with_proof_and_withdraws_none(self):
        file = self.business("raise")
        self.ok("record", "add", file, "--who", "Nell Ford", "--stage", "received", "--amount", "GBP 10000",
                "--proof", "bank", "statement line 7", "2027-01-04", "--by", "helper")
        made = next(r["id"] for r in self.rows_of(file) if r.get("who") == "Nell Ford")
        before = file.read_text(encoding="utf-8")
        self.refused("ask " + OWNER, "record", "change", made, file, "--stage", "signed", "--why", "x", "--by", "helper")
        self.refused("Ask " + OWNER, "record", "withdraw", made, file, "--why", "x", "--by", "helper")
        self.assertEqual(file.read_text(encoding="utf-8"), before)
        self.refused("say why", "record", "change", made, file, "--stage", "signed", "--by", OWNER)
        self.ok("record", "change", made, file, "--stage", "signed", "--why", "sent back", "--by", OWNER)

    def test_a_signature_an_agent_reports_with_no_document_counts_nowhere(self):
        file = self.business("raise")
        before = self.figures(file)["signed"]
        self.ok("record", "change", "d3", file, "--stage", "signed", "--by", "helper")
        record = next(r for r in self.rows_of(file) if r["id"] == "d3")
        self.assertEqual((record["stage"], record["says"]["by"], self.figures(file)["signed"]), ("talking", "helper", before))
        self.assertIn("Cobb Lane Angels: signed, says helper, no document yet.", self.ok("status", file))
        self.ok("record", "change", "d3", file, "--stage", "signed", "--by", OWNER)
        self.assertEqual(self.figures(file)["signed"], before + 150000)
        self.assertNotIn("says", next(r for r in self.rows_of(file) if r["id"] == "d3"))
        self.assertNotIn("no document yet", self.ok("status", file))

    def test_the_vectors_for_signing_and_lowering(self):
        file = self.business("raise")
        for case in load(TRACK / "vectors/records.json")["moves"]["cases"]:
            with self.subTest(case["name"]):
                args = ["record", "change", case["record"], file] + [OWNER if x == "OWNER" else x for x in case["args"]]
                if "refused" in case:
                    self.refused(case["refused"], *args)
                else:
                    self.ok(*args)
                record = next(r for r in self.rows_of(file) if r["id"] == case["record"])
                self.assertEqual((record["stage"], record.get("says", {}).get("stage")), (case["stage"], case["says"]))

    def test_the_owner_still_moves_the_deal_of_a_forgotten_person_and_nobody_else_does(self):
        file = self.business("raise")
        held = load(TRACK / "vectors/records.json")["forgotten"]
        signed = self.figures(file)["signed"]
        for who in held["erase"]:
            self.ok("record", "erase", who, file, "--by", OWNER)
        for case in held["cases"]:
            with self.subTest(case["name"]):
                args = ["record", "change", case["record"], file] + [OWNER if x == "OWNER" else x for x in case["args"]]
                if "refused" in case:
                    self.refused(case["refused"], *args)
                else:
                    self.ok(*args)
                record = next(r for r in self.rows_of(file) if r["id"] == case["record"])
                self.assertEqual((record["stage"], record["amount"], "who" in record), (case["stage"], case["amount"], False))
                if "proof" in case:
                    self.assertEqual(record["proof"], case["proof"])
        self.assertEqual((self.figures(file)["signed"], self.figures(file)["received"]), (signed - 5000, 55000))
        self.assertNotIn("Tobias Fenn", file.read_text(encoding="utf-8"))
        self.refused("only %s withdraws" % OWNER, "record", "withdraw", "d1", file, "--why", "x", "--by", "helper")
        self.ok("record", "withdraw", "d1", file, "--why", "never came", "--by", OWNER)
        self.assertEqual(self.figures(file)["signed"], signed - 60000)
        self.assertNotIn("never came", file.read_text(encoding="utf-8"))

    def test_erasing_drops_what_waited_about_the_person_and_an_agent_proposes_nothing_new(self):
        file = self.business("raise")
        rows = self.table(file, "story.hard")
        rows[0]["cells"]["answer"] = "Oren Pike asked the same and was content."
        self.agent(file, "story.hard", rows)
        rows = self.table(file, "investors.list")
        rows[2]["cells"]["kind"] = "inside"  # on their line, without their name in it
        self.agent(file, "investors.list", rows)
        numbers = self.numbers(file)
        self.assertEqual(len(numbers), 2)
        out = self.ok("record", "erase", "Oren Pike", file, "--by", OWNER)
        self.assertIn("Dropped, as they were about this person: p%d, p%d." % tuple(numbers), out)
        self.assertEqual(load(file)["proposals"], [])
        rows = self.table(file, "investors.list")
        rows[2]["cells"]["why"] = "Try once more."
        with self.assertRaisesRegex(track.Refused, "forgotten person"):
            self.agent(file, "investors.list", rows)
        self.agent(file, "investors.list", self.table(file, "investors.list")[:2] + self.table(file, "investors.list")[3:])
        self.assertEqual([r["id"] for r in self.table(file, "investors.list")], ["i1", "i2", "i3", "i4"])

    def forget_ines(self):
        shutil.rmtree(self.tmp / "raise", ignore_errors=True)
        file = self.business("raise")
        rows = self.table(file, "ask.messages")
        rows[0]["cells"]["status"] = "draft"
        del rows[0]["cells"]["sent_on"]
        self.answer(file, "ask.messages", rows)
        self.ok("record", "erase", "Ines Marr", file, "--by", OWNER)
        return file

    def test_the_vectors_for_writing_a_forgotten_persons_lines(self):
        for case in load(TRACK / "vectors/records.json")["lines"]["cases"]:
            with self.subTest(case["name"]):
                file = self.forget_ines()
                before = {r["id"]: r for r in self.table(file, case["question"])}
                rows = [r for r in self.table(file, case["question"]) if not (case.get("drop") and r["id"] == case["line"])]
                for row in rows:
                    if row["id"] == case["line"]:
                        row["cells"].update(case.get("cells", {}))
                        if "evidence" in case:
                            row["evidence"] = [{"kind": "record", "source": "inbox", "date": "2027-01-05", "quote": case["evidence"], "checked_by": None}]
                text = file.read_text(encoding="utf-8")
                if "refused" in case:
                    with self.assertRaisesRegex(track.Refused, case["refused"]):
                        self.write(file, case, rows)
                    self.assertEqual(file.read_text(encoding="utf-8"), text)
                    continue
                self.write(file, case, rows)
                after = {r["id"]: r for r in self.table(file, case["question"])}
                if "kept" in case:
                    self.assertEqual(after.get(case["line"]), before[case["line"]] if case["kept"] else None)
                else:
                    self.assertEqual(after[case["line"]]["cells"], dict(before[case["line"]]["cells"], **case["cells"]))
                self.assertEqual([p for p in load(file)["proposals"] if p["line"] is not None], [])

    def write(self, file, case, rows):
        shutil.copy(file, file.with_suffix(".kept"))
        if case["by"] == "OWNER":
            code, said = self.run_cli("answer", self.json_file({case["question"]: {"value": rows}}), file, "--by", OWNER)
            if code:
                raise track.Refused(said)
        else:
            self.agent(file, case["question"], rows)

    def test_the_vectors_for_linking_to_a_forgotten_persons_line(self):
        file = self.forget_ines()
        text = file.read_text(encoding="utf-8")
        for case in load(TRACK / "vectors/records.json")["links"]["cases"]:
            with self.subTest(case["name"]):
                args = [OWNER if x == "OWNER" else x for x in case["args"]]
                self.refused(case["refused"], "record", *args, "--file", file)
                self.assertEqual(file.read_text(encoding="utf-8"), text)
        # the same name entered anew with no link is somebody new, on a line of their own
        self.ok("record", "add", "--who", "Ines Marr", "--stage", "asked", "--amount", "GBP 5", "--by", OWNER, "--file", file)
        self.assertEqual(self.rows_of(file)[-1]["row"], "i5")
        self.assertIn("Ines Marr", json.dumps(self.pack(file, "investors")["answers"]))

    def nothing_of_ines(self, file):
        """Nothing handed out holds a line or a deal of hers."""
        for step in self.track["steps"]:
            pack = self.pack(file, step["id"])
            for qid, line in (("investors.list", "i1"), ("ask.messages", "m1"), ("waiting.questions", "w2")):
                self.assertNotIn(line, [r["id"] for r in pack["answers"].get(qid, [])], step["id"])
            self.assertNotIn("d2", [r["id"] for r in pack["records"]])
            self.assertNotIn("Ines,", json.dumps(pack))
        said = self.ok("status", file) + self.ok("status", file, "--json")
        self.assertNotIn("Ines,", said)

    def test_nothing_of_a_forgotten_person_is_handed_out(self):
        file = self.forget_ines()
        rows = self.table(file, "waiting.questions")
        rows[1]["cells"]["status"] = "waiting"
        self.answer(file, "waiting.questions", rows)
        self.assertEqual(track.questions_to_us(self.track, load(file)), [])
        # a question and a draft nobody can put right hold nothing and are not asked after
        self.answer(file, "round.target", self.gbp(430000))
        self.assertNotIn("Left out or short", self.ok("status", file))
        self.assertEqual(set(self.states(file).values()), {"confirmed"}, self.ok("status", file))
        self.nothing_of_ines(file)
        self.assertNotIn("Draft only:", self.pack(file, "ask")["authority"])

    def test_a_run_hands_back_the_list_it_was_shown_without_the_forgotten_line(self):
        file = self.forget_ines()
        run = json.loads(self.ok("start", "ask", file, "--agent", "helper", "--model", "m", "--json"))
        before = self.table(file, "ask.messages")
        output = {"answers": {"ask.messages": {"value": run["answers"]["ask.messages"]}}, "effects": []}
        self.run_cli("finish", run["run"], self.json_file(output, "out.json"), file)
        receipt = load(file.parent / "receipts" / (run["run"] + ".json"))
        self.assertEqual([c for c in receipt["checks"] if c["rule"] == "output:ask.messages" and c["outcome"] != "passed"], [])
        self.assertEqual(self.table(file, "ask.messages"), before)

    def test_a_new_line_under_a_forgotten_lines_id_gets_another_and_the_run_is_told(self):
        for case in load(TRACK / "vectors/records.json")["fresh"]["cases"]:
            with self.subTest(case["name"]):
                file = self.forget_ines()
                hers = next(r for r in self.table(file, case["question"]) if r["id"] == case["line"])
                run = json.loads(self.ok("start", case["step"], file, "--agent", "helper", "--model", "m", "--json"))
                rows = run["answers"][case["question"]]
                self.assertNotIn(case["line"], [r["id"] for r in rows])
                cells = dict(next(r["cells"] for r in rows if r["id"] == case["like"]), **case["cells"])
                for column in case["drop"]:
                    del cells[column]
                item = {"value": rows + [{"id": case["line"], "cells": cells}], "evidence": [{"kind": "record", "source": "inbox", "date": "2027-01-05", "quote": "", "checked_by": None}]}
                _, said = self.run_cli("finish", run["run"], self.json_file({"answers": {case["question"]: item}, "effects": []}, "out.json"), file)
                self.assertIn("%s was taken, so your new line is %s" % (case["line"], case["want"]), said)
                after = {r["id"]: r["cells"] for r in self.table(file, case["question"])}
                self.assertEqual((after[case["line"]], after[case["want"]]), (hers["cells"], cells))

    def test_an_agents_own_answer_is_renumbered_and_what_points_to_the_new_line_follows(self):
        case = load(TRACK / "vectors/records.json")["fresh"]["answer"]
        file = self.forget_ines()
        given, hers = {}, {}
        for qid, new in case["lists"].items():
            rows = [r for r in self.table(file, qid) if r["id"] != new["line"]]
            hers[qid] = next(r["cells"] for r in self.table(file, qid) if r["id"] == new["line"])
            cells = dict(next(r["cells"] for r in rows if r["id"] == new["like"]), **new["cells"])
            for column in new["drop"]:
                del cells[column]
            given[qid] = {"value": rows + [{"id": new["line"], "cells": cells}]}
        # the message is handed in first: the order of the hand-in makes no difference
        said = self.ok("answer", self.json_file(dict(reversed(list(given.items())))), file, "--by", "not named")
        for qid, new in case["lists"].items():
            self.assertIn("%s: %s was taken, so your new line is %s." % (qid, new["line"], new["want"]), said)
            after = {r["id"]: r["cells"] for r in self.table(file, qid)}
            self.assertEqual(after[new["line"]], hers[qid])
            self.assertIn(new["want"], after)
        self.assertEqual(next(r["cells"] for r in self.table(file, "ask.messages") if r["id"] == case["lists"]["ask.messages"]["want"])["who"], case["points"])

    def test_a_number_that_anything_still_names_is_not_given_again(self):
        file = self.forget_ines()
        left = [r for r in self.table(file, "investors.list") if r["id"] not in ("i1", "i3")]
        self.answer(file, "investors.list", left)
        cells = dict(left[0]["cells"], name="Vera Holt")
        self.ok("answer", self.json_file({"investors.list": {"value": left + [{"id": "i1", "cells": cells}]}}), file, "--by", "not named")
        # i3 is free on the list, and his message and record still name it
        self.assertEqual([r["cells"]["name"] for r in self.table(file, "investors.list") if r["id"] in ("i1", "i3")], [])
        self.assertEqual([r["cells"]["name"] for r in self.table(file, "investors.list") if r["id"] == "i5"], ["Vera Holt"])

    def test_the_owner_too_gets_another_id_than_one_somebody_elses_record_names(self):
        file = self.business("raise")
        left = [r for r in self.table(file, "investors.list") if r["id"] != "i3"]
        self.answer(file, "investors.list", left)
        said = self.answer(file, "investors.list", left + [{"id": "i3", "cells": dict(left[0]["cells"], name="Wim Dane")}])
        self.assertIn("i3 was taken, so your new line is i5", said)
        # the same person written again after their line was removed is a new line too
        left = self.table(file, "investors.list")
        said = self.answer(file, "investors.list", left + [{"id": "i3", "cells": dict(left[0]["cells"], name="Oren Pike")}])
        self.assertIn("i3 was taken, so your new line is i6", said)
        # a line only changed keeps its id
        left = self.table(file, "investors.list")
        left[0]["cells"]["why"] = "said so again"
        self.assertNotIn("was taken", self.answer(file, "investors.list", left))

    def test_a_record_of_another_audience_keeps_its_number(self):
        file = self.business("raise")
        self.ok("audience", "angels", file)
        left = self.table(file, "investors.list")
        def write(*more):
            return self.ok("answer", self.json_file({"investors.list": {"value": left + list(more)}}), file, "--by", OWNER, "--audience", "main")
        write({"id": "i5", "cells": dict(left[0]["cells"], name="Zed Marsh")})
        self.ok("record", "add", file, "--who", "Zed Marsh", "--row", "i5", "--audience", "angels", "--by", OWNER)
        write()
        said = write({"id": "i5", "cells": dict(left[0]["cells"], name="Vera Holt")})
        self.assertIn("i5 was taken, so your new line is i6", said)

    def test_a_second_audience_starts_its_own_numbers_and_pointers_follow_in_any_order(self):
        made, vector = track.load_track("gtm-growth"), load(TRACK / "vectors/records.json")["second_audience"]
        named = {"confirmations": {"offer": {"used": dict.fromkeys(vector["named_in_main"], "")}}}
        for role, order in [(r, o) for r in ("owner", "agent") for o in (1, -1)]:
            held = {qid: {"value": rows} for qid, rows in vector["lists"].items()}
            audiences = {"main": dict(named, answers=held, records=[]), "second": {"answers": {}, "records": []}}
            data = {"answers": {}, "audiences": audiences, "proposals": []}
            given = {qid: {"value": rows} for qid, rows in list(vector["lists"].items())[::order]}
            self.assertEqual(track.renumber(made, data, "second", given, role, role == "owner"), {})
            self.assertEqual({qid: item["value"] for qid, item in given.items()}, vector["lists"])
            # in the audience that named them, with its lists emptied, both lines move and the row_of pointer follows
            audiences["main"]["answers"] = {}
            track.renumber(made, data, "main", given, role, role == "owner")
            self.assertEqual({qid: item["value"] for qid, item in given.items()}, vector["want_in_main"])

    def test_another_lists_line_under_the_same_letter_is_another_number(self):
        made, v = track.load_track("gtm-growth"), load(TRACK / "vectors/records.json")["same_letter"]
        main = {"answers": {qid: {"value": rows} for qid, rows in v["other"].items()}, "records": [{"id": "w1"}]}
        given = {v["question"]: {"value": v["lines"]}}
        track.renumber(made, {"answers": {}, "audiences": {"main": main}}, "main", given, "helper")
        self.assertEqual([r["id"] for r in given[v["question"]]["value"]], v["want"])

    def test_the_same_new_line_handed_in_again_is_that_line(self):
        made, v = track.load_track("gtm-growth"), load(TRACK / "vectors/records.json")["handed_in_again"]
        main = {"answers": {}, "records": [], "confirmations": {"offer": {"used": dict.fromkeys(v["named"], "")}}}
        for order in (1, -1):
            for _ in range(2):
                given = {qid: {"value": rows} for qid, rows in list(v["lines"].items())[::order]}
                track.renumber(made, {"answers": {}, "audiences": {"main": main}}, "main", given, "helper")
                self.assertEqual({qid: item["value"] for qid, item in given.items()}, v["want"])
                main["answers"] = {qid: {"value": rows} for qid, rows in v["want"].items()}

    def test_a_draft_alone_keeps_its_number(self):
        file = self.business("raise")
        left = self.table(file, "investors.list")
        self.answer(file, "investors.list", left + [{"id": "i9", "cells": dict(left[0]["cells"], name="Zed Marsh")}])
        draft = {"id": "m9", "cells": {"who": "i9", "message": "Zed, will you meet?", "status": "draft"}}
        self.answer(file, "ask.messages", self.table(file, "ask.messages") + [draft])
        self.answer(file, "investors.list", left)
        said = self.answer(file, "investors.list", left + [{"id": "i9", "cells": dict(left[0]["cells"], name="Pia Lunn")}])
        self.assertIn("i9 was taken, so your new line is i10", said)
        asked = {m["id"]: m["cells"].get("who") for m in self.pack(file, "ask")["answers"]["ask.messages"]}
        self.assertNotIn("i10", asked.values())

    def test_the_vector_for_a_number_that_was_used_walks_every_list_of_every_track(self):
        vector = load(TRACK / "vectors/records.json")["every_list"]
        for name in vector["tracks"]:
            made = track.load_track(name)
            for qid, q in track.questions(made).items():
                if q["type"] != "table":
                    continue
                with self.subTest(track=name, question=qid):
                    lines = [{"id": i, "cells": {}} for i in vector["held"]]
                    mark = {"confirmations": {"a step": {"used": {"%s#%s" % (qid, i): "" for i in vector["named"]}}}}
                    audience = {"answers": {qid: {"value": lines}}, "records": [], "proposals": []}
                    data = {"answers": {qid: {"value": lines}}, "audiences": {"main": dict(audience, **mark)}}
                    data["audiences"]["second"] = {"answers": {qid: {"value": lines}}, "records": []}
                    for role in ("owner", "agent"):
                        for audience in ("main", "second"):
                            given = {qid: {"value": lines + [{"id": vector["given"], "cells": {}}]}}
                            track.renumber(made, data, audience, given, role, role == "owner")
                            want = vector["want"] if audience == "main" or q["scope"] == "business" else vector["given"]
                            self.assertEqual([r["id"] for r in given[qid]["value"]], vector["held"] + [want])

    def test_forgotten_means_the_words_go_too_and_the_numbers_stay(self):
        file = self.business("raise")
        before = next(r["cells"] for r in self.table(file, "investors.list") if r["id"] == "i2")
        said = self.ok("record", "erase", "Cobb Lane Angels", file, "--by", OWNER)
        rows = {(qid, r["id"]): r for qid in ("investors.list", "ask.messages") for r in load(file)["answers"][qid]["value"]}
        self.assertEqual(rows["investors.list", "i2"]["cells"], dict({k: v for k, v in before.items() if k != "why"}, name="forgotten person 1"))
        self.assertEqual([c for c in ("message", "question") if c in rows["ask.messages", "m2"]["cells"]], [])
        self.assertIn("message", rows["ask.messages", "m1"]["cells"])
        # a part of the name elsewhere is the owner's to judge
        self.assertIn("Please read these yourself: investors.if_no, d5.", said)
        self.ok("status", file)

    def finish(self, file, run, answers, effects=()):
        out = {"answers": {qid: {"value": rows, "evidence": [{"kind": "record", "source": "inbox", "date": "2027-01-05", "quote": "", "checked_by": None}]} for qid, rows in answers.items()},
               "effects": list(effects)}
        said = self.run_cli("finish", run["run"], self.json_file(out, "out.json"), file)[1]
        return said, load(file.parent / "receipts" / (run["run"] + ".json"))

    def started(self, file, step):
        return json.loads(self.ok("start", step, file, "--agent", "helper", "--model", "m", "--json"))

    def with_draft(self):
        file = self.business("raise")
        draft = {"id": "m4", "cells": {"who": "i4", "message": "Will you meet us?", "question": "Will you meet us?", "status": "draft"}}
        self.answer(file, "ask.messages", self.table(file, "ask.messages") + [draft])
        return file

    def test_a_finish_writes_only_what_the_run_changed_where_the_file_still_holds_what_it_was_given(self):
        def cells(file, qid, line, **change):
            rows = self.table(file, qid)
            next(r for r in rows if r["id"] == line)["cells"].update(change)
            self.answer(file, qid, rows)

        def removed(qid, line):
            return lambda file: self.answer(file, qid, [r for r in self.table(file, qid) if r["id"] != line])

        erased = lambda who: lambda file: self.ok("record", "erase", who, file, "--by", OWNER)
        sent = lambda file: cells(file, "ask.messages", "m4", status="sent", sent_on="2027-01-05", reply_by="2027-01-08")
        # what the owner does while the run is open x the kind of line; the run hands back what it was given
        table = [("message marked sent", "ask", "ask.messages", sent),
                 ("draft removed", "ask", "ask.messages", removed("ask.messages", "m4")),
                 ("investor removed", "investors", "investors.list", removed("investors.list", "i4")),
                 ("investor changed", "investors", "investors.list", lambda file: cells(file, "investors.list", "i4", why="rang today")),
                 ("investor erased", "investors", "investors.list", erased("Ines Marr")),
                 ("their message erased", "ask", "ask.messages", erased("Ines Marr")),
                 ("a text answer changed", "investors", "investors.if_no", lambda file: self.answer(file, "investors.if_no", "Close smaller."))]
        for label, step, qid, action in table:
            for altered in (False, True):
                with self.subTest(label, altered=altered):
                    shutil.rmtree(self.tmp / "raise", ignore_errors=True)
                    file = self.with_draft()
                    run = self.started(file, step)
                    action(file)
                    held = load(file)["answers"][qid]["value"]
                    handed = run["answers"][qid]
                    if altered and qid == "investors.if_no":
                        handed = "Ask two more."
                    elif altered:
                        handed = [{"id": r["id"], "cells": dict(r["cells"], **({"message": "New words."} if qid == "ask.messages" else {"why": "new words"}))} for r in handed]
                    waits = lambda: [p for p in load(file)["proposals"] if p["q"] == qid]
                    said, receipt = self.finish(file, run, {qid: handed}, [])
                    now = load(file)["answers"][qid]["value"]
                    if qid == "investors.if_no":
                        self.assertEqual(now, held)
                    else:
                        now, before = {r["id"]: r["cells"] for r in now}, {r["id"]: r["cells"] for r in held}
                        self.assertEqual(sorted(now), sorted(before))
                        for line in ("m4" if qid == "ask.messages" else "i4",):
                            if line in before and label in ("message marked sent", "investor changed"):
                                self.assertEqual(now[line], before[line])
                    self.assertFalse([p for p in waits() if p["line"] not in {r["id"] for r in held if isinstance(r, dict)} and p["line"] is not None])
                    self.assertNotIn("given", receipt)
                    if "erased" in label:
                        for text in (file.read_text(encoding="utf-8"), json.dumps(receipt), (file.parent / receipt["result"]["path"]).read_text(encoding="utf-8")):
                            self.assertNotIn("Ines", text)

    def test_a_line_the_owner_added_meanwhile_stays_beside_the_runs_own_under_the_same_id(self):
        file = self.business("raise")
        run = self.started(file, "ask")
        line = lambda words: {"id": "m4", "cells": {"who": "i4", "message": words, "status": "draft"}}
        self.answer(file, "ask.messages", self.table(file, "ask.messages") + [line("From the owner.")])
        self.finish(file, run, {"ask.messages": run["answers"]["ask.messages"] + [line("From the run.")]})
        self.assertEqual([(r["id"], r["cells"]["message"]) for r in self.table(file, "ask.messages")[3:]], [("m4", "From the owner."), ("m5", "From the run.")])

    def test_a_run_of_an_earlier_version_writes_nothing_over_what_the_file_holds(self):
        file = self.with_draft()
        run = self.started(file, "ask")
        path = file.parent / "receipts" / (run["run"] + ".json")
        receipt = load(path)
        del receipt["given"]
        path.write_text(json.dumps(receipt), encoding="utf-8")
        self.answer(file, "ask.messages", self.table(file, "ask.messages")[:-1])
        before = load(file)
        said, receipt = self.finish(file, run, {"ask.messages": run["answers"]["ask.messages"]}, [])
        self.assertEqual(load(file)["answers"], before["answers"])
        self.assertEqual(load(file)["proposals"], before["proposals"])
        self.assertIn("changed or removed since this run started", said)

    def test_the_vectors_for_what_a_finish_writes(self):
        for case in load(TRACK / "vectors/records.json")["finish"]["cases"]:
            with self.subTest(case["name"]):
                data = {"answers": {case["question"]: {"value": case["held"]}}, "audiences": {"main": {"answers": {}, "records": []}}}
                salt, q = case["salt"], track.questions(self.track)[case["question"]]
                receipt = {"audience": "main", "answers": [], "given": {"salt": salt, "answers": {case["question"]: runs.fingerprint(salt, q, case["given"])}}}
                handed = {case["question"]: {"value": case["handed_back"]}}
                left = runs.since_start(self.track, data, receipt, {}, handed)
                self.assertEqual((handed.get(case["question"], {}).get("value"), left.get(case["question"])), (case["written"], case["left_out"]))

    def test_a_run_open_while_somebody_is_forgotten_leaves_none_of_their_words_anywhere(self):
        said_of = lambda quote: [{"kind": "record", "source": "inbox", "date": "2027-01-05", "quote": quote, "checked_by": None}]
        for bad in (False, True):  # a run that proves nothing, and one that fails
            with self.subTest(bad=bad):
                shutil.rmtree(self.tmp / "raise", ignore_errors=True)
                file = self.business("raise")
                run = self.started(file, "ask")
                self.ok("record", "erase", "Ines Marr", file, "--by", OWNER)
                rows = run["answers"]["ask.messages"]
                rows[-1]["cells"]["message"] = "Ines said so"
                rows[0] = dict(rows[0], evidence=said_of("Ines Marr told me"))
                out = {"answers": {"ask.messages": {"value": rows, "evidence": said_of("Ines Marr told me"), "source": "Ines Marr"},
                                   "investors.if_no": {"value": "Ask Ines.", "guess": {"test": "ring Ines", "by": "2027-02-01"}}},
                       "notes": "Ines",
                       "effects": [{"kind": "send", "what": "to Ines Marr", "record": "mail to ines", "count": -1 if bad else 2, "amount": None}]}
                if bad:
                    del out["notes"]
                path = self.json_file(out, "out.json")
                said = self.run_cli("finish", run["run"], path, file)[1]
                receipt = load(file.parent / "receipts" / (run["run"] + ".json"))
                self.assertIn("start the step again", said)
                self.assertEqual(receipt["verdict"], "failed" if bad else "not_proven")
                for text in (file.read_text(encoding="utf-8"), json.dumps(receipt), (file.parent / receipt["result"]["path"]).read_text(encoding="utf-8"), said):
                    self.assertNotRegex(text, r"(?i)\bines\b")
                self.assertEqual([(e.get("kind"), e.get("count")) for e in receipt["effects"]], [(None, None) if bad else ("send", 2)])
                self.assertNotEqual(self.states(file)["ask"], "in_progress")
                self.assertNotIn("other effects", self.run_cli("finish", run["run"], path, file)[1])

    def open_then_forgotten(self):
        shutil.rmtree(self.tmp / "raise", ignore_errors=True)
        file = self.business("raise")
        run = self.started(file, "ask")
        self.ok("record", "erase", "Ines Marr", file, "--by", OWNER)
        return file, run, file.parent / "receipts" / (run["run"] + ".json")

    def test_nothing_of_a_report_that_did_not_pass_is_kept_and_the_owner_can_settle_it(self):
        whole = {"kind": "send", "what": "to Ines Marr", "record": "mail to Ines", "count": 1, "amount": None}
        reports = {"no " + key: [{k: v for k, v in whole.items() if k != key}] for key in ("record", "what", "count", "kind")}
        reports.update({"a string holding a whole effect": [json.dumps(whole)], "a count too big": [dict(whole, count=2 ** 53 + 1)],
                        "a negative number": [dict(whole, count=-3)], "a fraction": [dict(whole, count=1.5)], "a list": [["Ines", whole]],
                        "null": [None], "a nested object": [dict(whole, count={"of": "Ines"})], "a sum too big": [dict(whole, amount={"amount": 2 ** 53 + 1, "currency": "GBP"})],
                        "effects is an object": {"Ines": whole}, "effects is one effect": whole, "effects is words": "told Ines", "effects is null": None})
        for label, effects in reports.items():
            with self.subTest(label):
                file, run, path = self.open_then_forgotten()
                out = self.json_file({"answers": {}, "effects": effects}, "out.json")
                said = self.run_cli("finish", run["run"], out, file)[1]
                self.assertIn("could not be read, please say what happened", said)
                receipt = load(path)  # reopened
                self.assertEqual((receipt["effects"], receipt["verdict"] == "open", runs.unsettled(receipt, DAY)), ([{"unreadable": True}], False, True))
                for text in (path.read_text(encoding="utf-8"), (file.parent / receipt["result"]["path"]).read_text(encoding="utf-8")):
                    self.assertNotIn("Ines", text)
                self.assertNotIn("other effects", self.run_cli("finish", run["run"], out, file)[1])
                self.ok("settle", run["run"], self.json_file([whole], "effects.json"), file, "--by", OWNER)
                self.assertEqual([(e["kind"], e["count"]) for e in load(path)["settled"]["effects"]], [("send", 1)])

    def test_nothing_is_written_where_the_receipt_could_not_be(self):
        file, run, path = self.open_then_forgotten()
        before = file.read_bytes(), path.read_bytes()
        with mock.patch.object(runs, "sealed", side_effect=runs.Refused("receipt: no")):
            self.refused("receipt: no", "finish", run["run"], self.json_file({"answers": {}, "effects": []}, "out.json"), file)
        self.assertEqual((file.read_bytes(), path.read_bytes()), before)
        self.assertFalse((path.parent / (run["run"] + ".output.json")).exists())

    def test_however_an_erased_run_is_closed_no_words_are_kept(self):
        effect = {"kind": "send", "what": "to Ines Marr", "record": "mail to Ines", "count": 3, "amount": None}
        spend = {"kind": "spend", "what": "lunch with Ines Marr", "record": "card slip Ines", "amount": {"amount": 4200, "currency": "GBP"}}
        for ended in (False, True):
            with self.subTest(ended=ended):
                file, run, path = self.open_then_forgotten()
                if ended:
                    self.ok("end", run["run"], file, "--reason", "Ines Marr rang and it stopped")
                    self.assertNotIn("Ines", path.read_text(encoding="utf-8"))
                self.ok("settle", run["run"], self.json_file([effect, spend], "effects.json"), file, "--by", OWNER)
                self.assertNotIn("Ines", path.read_text(encoding="utf-8"))
                self.assertEqual([(e["kind"], e.get("count"), e.get("amount")) for e in load(path)["settled"]["effects"]],
                                 [("send", 3, None), ("spend", None, {"amount": 4200, "currency": "GBP"})])

    def test_a_run_closed_and_still_waiting_for_the_owner_when_somebody_is_forgotten_keeps_no_words_either(self):
        shutil.rmtree(self.tmp / "raise", ignore_errors=True)
        file = self.business("raise")
        run = self.started(file, "ask")
        path = file.parent / "receipts" / (run["run"] + ".json")
        self.ok("end", run["run"], file, "--reason", "Ines Marr rang and it stopped")
        self.ok("record", "erase", "Ines Marr", file, "--by", OWNER)
        self.assertNotIn("Ines", path.read_text(encoding="utf-8"))
        self.ok("settle", run["run"], self.json_file([{"kind": "send", "what": "to Ines", "record": "Ines thread", "count": 1}], "effects.json"), file, "--by", OWNER)
        self.assertNotIn("Ines", path.read_text(encoding="utf-8"))

    def test_a_forgotten_persons_question_is_marked_answered_without_words(self):
        file = self.business("raise")
        self.ok("question", "add", file, "--who", "Dana Quorn", "--asks", "Dana Quorn asks when", "--changes", "no", "--by", OWNER)
        self.ok("record", "erase", "Dana Quorn", file, "--by", OWNER)
        said = self.ok("question", "answer", file, "--who", "forgotten person 1", "--answer", "Told Dana on Friday", "--by", OWNER)
        self.assertIn("is not kept", said)
        self.assertNotIn("Dana", file.read_text(encoding="utf-8"))
        cells = next(r["cells"] for r in load(file)["answers"]["waiting.questions"]["value"] if r["cells"]["who"].startswith("forgotten"))
        self.assertEqual((cells["status"], "answer" in cells), ("answered", False))

    def test_evidence_for_a_change_the_owner_overtook_is_not_kept(self):
        file = self.with_draft()
        run = self.started(file, "ask")
        rows = self.table(file, "ask.messages")
        rows[-1]["cells"]["message"] = "Changed by the owner."
        self.answer(file, "ask.messages", rows)
        handed = [dict(r, cells=dict(r["cells"])) for r in run["answers"]["ask.messages"]]
        handed[-1]["cells"]["message"] = "Changed by the run."
        out = {"answers": {"ask.messages": {"value": handed, "evidence": [{"kind": "record", "source": "inbox", "date": "2027-01-05", "quote": "OVERTAKEN", "checked_by": None}]}}, "effects": []}
        self.run_cli("finish", run["run"], self.json_file(out, "out.json"), file)
        receipt = load(file.parent / "receipts" / (run["run"] + ".json"))
        self.assertNotIn("OVERTAKEN", file.read_text(encoding="utf-8") + (file.parent / receipt["result"]["path"]).read_text(encoding="utf-8"))

    def test_finishing_one_draft_keeps_what_is_held_about_every_other_line(self):
        file = self.with_draft()
        data = load(file)
        box = data["answers"] if "ask.messages" in data["answers"] else data["audiences"]["main"]["answers"]
        proof = [{"kind": "record", "source": "sent folder", "date": "2027-01-04", "quote": "kept", "checked_by": None}]
        for row in box["ask.messages"]["value"]:
            row["evidence"] = proof
        file.write_text(json.dumps(data), encoding="utf-8")
        run = self.started(file, "ask")
        rows = self.table(file, "ask.messages")
        rows[0]["cells"]["status"] = "answered"
        rows[0]["evidence"] = proof
        self.answer(file, "ask.messages", rows)  # the owner's line, changed meanwhile, with what it rests on
        before = {r["id"]: r for r in load(file)["answers"]["ask.messages"]["value"]}
        self.assertEqual([before[i].get("evidence") for i in ("m1", "m2", "m3")], [proof] * 3)
        handed = [dict(r, cells=dict(r["cells"])) for r in run["answers"]["ask.messages"]]
        handed[-1]["cells"]["message"] = "A better one."
        self.finish(file, run, {"ask.messages": handed})
        after = {r["id"]: r for r in load(file)["answers"]["ask.messages"]["value"]}
        self.assertEqual([after[i] for i in ("m1", "m2", "m3")], [before[i] for i in ("m1", "m2", "m3")])
        self.assertNotIn("evidence", after["m4"])  # its words changed, and nothing came for the new ones

    def test_an_empty_list_for_a_question_that_is_a_list_of_words_is_taken_like_any_answer(self):
        made = track.load_track()
        for step in made["steps"]:
            for q in (q for q in step["questions"] if q["type"] == "list" and "agent" in q["who"]):
                for value in ([], ["One"]):
                    with self.subTest(q["id"], value=value):
                        shutil.rmtree(self.tmp / "path-a", ignore_errors=True)
                        file = self.business("path-a")
                        run = self.started(file, step["id"])
                        said, receipt = self.finish(file, run, {q["id"]: value})
                        self.assertIn(receipt["verdict"], ("passed", "failed", "not_proven", "passed_with_waivers"))

    def test_a_yes_to_two_things_is_judged_on_what_is_there_after_both(self):
        file = self.business("path-a")
        data = load(file)
        audience = next(iter(data["audiences"]))
        made = track.load_track()
        proposal = lambda n, q, line, value: {"id": n, "audience": audience if next(x for s in made["steps"] for x in s["questions"] if x["id"] == q)["scope"] != "business" else None,
                                              "q": q, "line": line, "field": None, "value": value, "by": "helper", "role": "agent", "when": "2027-01-02",
                                              "evidence": [], "guess": None, "source": "inbox"}
        claim = proposal(2, "offer.claims", "c2", {"claim": "We answer in a day", "proof": "p1"})
        for items, what in (([proposal(1, "offer.proof", "p1", None), claim], "offer"), ([proposal(1, "offer.proof", "p1", None)], "p1")):
            with self.subTest(what=what):
                held = copy.deepcopy(data)
                held["proposals"] = items
                with self.assertRaisesRegex(track.Refused, "there would be no such line"):
                    track.do_confirm(made, held, audience, what, held["owner"], DAY, seen=9)

    def test_a_yes_to_a_pointer_to_a_line_that_is_gone_is_refused(self):
        file = self.business("path-a")
        data = load(file)
        buyer = next(iter(data["audiences"].values()))["answers"]["tactics.pieces"]
        rows = [{"id": r["id"], "cells": r["cells"]} for r in buyer["value"]]
        rows[0] = {"id": rows[0]["id"], "cells": dict(rows[0]["cells"], channel="h77")}
        given = {"tactics.pieces": {"value": rows, "evidence": buyer["evidence"]}}
        self.ok("answer", self.json_file(given), file, "--by", "not named")
        number = load(file)["proposals"][0]["id"]
        self.refused("there would be no such line", "confirm", "p%d" % number, file, "--by", load(file)["owner"])
        self.refused("there would be no such line", "confirm", "tactics", file, "--by", load(file)["owner"])

    def test_erasing_somebody_whose_message_waits_on_a_mark_keeps_the_other_marks(self):
        # a mark is only on what an owner decides: here is a track whose messages are decisions
        made = copy.deepcopy(self.track)
        next(q for step in made["steps"] for q in step["questions"] if q["id"] == "ask.messages")["progress"] = False
        file = self.business("raise")
        data = load(file)
        seen = track.view(data, "main", made)
        box = data if "ask" in data["confirmations"] else data["audiences"]["main"]
        box["confirmations"]["ask"]["stale"] = {key: {"was": track.mark_now(made, seen["answers"], key)[1], "why": "x", "kept_by": None}
                                                for key in ("ask.messages#m1", "ask.messages#m2")}
        file.write_text(json.dumps(data), encoding="utf-8")
        with mock.patch.object(track, "load_track", return_value=made):
            self.ok("record", "erase", "Ines Marr", file, "--by", OWNER)
        data = load(file)
        box = data if "ask" in data["confirmations"] else data["audiences"]["main"]
        self.assertEqual(list(box["confirmations"]["ask"]["stale"]), ["ask.messages#m2"])

    def test_the_words_an_older_version_left_go_when_the_file_is_saved(self):
        shutil.copytree(Path(__file__).parent / "fixtures/forgotten-6.2.0", self.tmp / "raise")
        file = self.tmp / "raise/answers.json"
        states = self.states(file)
        self.assertNotIn("Ines, GBP", json.dumps(self.pack(file, "ask")))
        self.answer(file, "investors.if_over", "In the order they sign.")
        saved = file.read_text(encoding="utf-8")
        self.assertNotIn("Ines, GBP", saved)
        self.assertNotIn("keep her share", saved)
        # clearing them is no change for the owner to confirm again
        self.assertEqual({k: v for k, v in self.states(file).items() if k != "investors"}, {k: v for k, v in states.items() if k != "investors"})

    def test_the_number_of_a_message_a_deal_still_names_is_not_given_again(self):
        file = self.with_draft()
        self.ok("sheet", file, "--by", OWNER, "--expires", "2027-03-31", "--skill", "copywriting", "--may", "send", "--may", "answer", "--per-day", "10")
        self.ok("record", "change", "d5", file, "--stage", "asked", "--by", OWNER)
        self.assertEqual(next(r for r in load(file)["audiences"]["main"]["records"] if r["id"] == "d5")["sent"]["message"], "m4")
        self.ok("record", "change", "d5", file, "--stage", "talking", "--by", OWNER)
        rows = self.table(file, "ask.messages")[:-1]
        self.answer(file, "ask.messages", rows)
        said = self.answer(file, "ask.messages", rows + [{"id": "m4", "cells": {"who": "i4", "message": "Another one.", "status": "draft"}}])
        self.assertIn("m4 was taken, so your new line is m5", said)

    def test_a_forgotten_persons_number_is_not_given_to_the_next_one(self):
        file = self.business("raise")
        self.ok("record", "erase", "Ines Marr", file, "--by", OWNER)
        data = load(file)
        data["audiences"]["main"]["records"][0]["next_step"] = "ask forgotten person 3"
        file.write_text(json.dumps(data), encoding="utf-8")
        self.ok("record", "erase", "Oren Pike", file, "--by", OWNER)
        self.assertIn("forgotten person 4", file.read_text(encoding="utf-8"))

    def test_another_guess_for_what_has_nothing_behind_it_waits_on_when_one_is_taken(self):
        # only a file written by hand or by an old version holds an answer with neither evidence nor guess
        guess = lambda n: {"test": "Test %d." % n, "by": "2027-03-0%d" % n}
        proposal = lambda n: {"id": n, "audience": None, "q": "investors.if_no", "line": None, "field": track.EVIDENCE, "value": [], "guess": guess(n),
                              "by": "helper %d" % n, "role": "agent", "when": "2027-01-02", "evidence": [], "source": "inbox"}
        data = load(self.business("raise"))
        data["answers"]["investors.if_no"].update(evidence=[], guess=None)
        data["proposals"] = [proposal(1), proposal(2)]
        track.do_confirm(self.track, data, "main", "p1", OWNER, DAY)
        self.assertEqual([(p["id"], p.get("out_of_date")) for p in data["proposals"]], [(2, True)])

    def test_a_file_6_2_0_erased_somebody_in_is_read_the_same_way(self):
        shutil.copytree(Path(__file__).parent / "fixtures/forgotten-6.2.0", self.tmp / "raise")
        file = self.tmp / "raise/answers.json"
        # 6.2.0 left what waited on her line where it was
        data = load(file)
        data["numbered"] = data.get("numbered", 0) + 1
        data["proposals"].append({"id": data["numbered"], "audience": None, "q": "investors.list", "line": "i1", "field": "kind", "value": "inside",
                                  "by": "helper", "role": "agent", "when": "2027-01-02", "evidence": [], "guess": None, "source": "said by helper"})
        file.write_text(json.dumps(data), encoding="utf-8")
        self.assertNotIn("confirm p%d" % data["numbered"], self.ok("status", file))
        self.refused("p%d" % data["numbered"], "confirm", "p%d" % data["numbered"], file, "--by", OWNER)
        self.nothing_of_ines(file)
        with self.assertRaisesRegex(track.Refused, "forgotten person"):
            self.agent(file, "ask.messages", [dict(r, cells=dict(r["cells"], message="x")) for r in self.table(file, "ask.messages")])
        self.ok("record", "change", "d2", file, "--stage", "signed", "--by", OWNER)

    def test_a_file_upgraded_from_6_1_0_takes_an_erasure_like_any_other(self):
        shutil.copytree(Path(__file__).parent / "fixtures/track-6.1.0/raise", self.tmp / "raise")
        old, file = self.tmp / "raise/answers.json", self.tmp / "raise/new.json"
        self.ok("upgrade", old, file)
        self.ok("record", "erase", "Ines Marr", file, "--by", OWNER)
        self.nothing_of_ines(file)
        self.ok("record", "change", "d2", file, "--stage", "signed", "--by", OWNER)

    def test_a_yes_to_a_business_step_says_what_it_kept_and_names_only_what_a_cell_holds(self):
        for targets, words in ((["430000"], "Kept as they stand: f1, still GBP 420,000.00 in \"what it says\"."),
                               (["430000", "440000"], 'Kept as they stand: f1, still GBP 420,000.00 in "what it says".')):
            with self.subTest(targets):
                file = self.business("raise")
                rows = self.table(file, "story.facts")
                rows[0]["cells"]["value"] = "GBP 420,000"
                self.answer(file, "story.facts", rows)
                self.ok("confirm", "story", file, "--by", OWNER)
                for target in targets:
                    self.answer(file, "round.target", self.gbp(int(target)))
                self.assertIn(words, self.ok("confirm", "story", file, "--by", OWNER))
                shutil.rmtree(file.parent)

    def test_a_named_document_counts_and_is_not_proof_of_payment(self):
        file = self.business("raise")
        before = self.figures(file)["signed"]
        self.ok("record", "change", "d3", file, "--proof", "document", "subscription form 3", "2027-01-04", "--by", "helper")
        self.assertEqual(self.figures(file)["signed"], before + 150000)
        self.refused("--proof is where it was seen", "record", "change", "d3", file, "--stage", "received",
                     "--proof", "document", "subscription form 3", "2027-01-04", "--by", OWNER)
        self.ok("record", "change", "d3", file, "--proof", "bank", "statement line 2", "2027-01-04", "--by", "helper")
        self.assertEqual(self.figures(file)["received"], 150000)

    def test_an_agent_does_not_lower_or_take_back_signed_money(self):
        file = self.business("raise")
        before = file.read_text(encoding="utf-8")
        self.refused("ask " + OWNER, "record", "change", "d1", file, "--amount", "GBP 1", "--by", "helper")
        self.refused("ask " + OWNER, "record", "change", "d1", file, "--stage", "talking", "--why", "x", "--by", "helper")
        self.refused("Ask " + OWNER, "record", "withdraw", "d1", file, "--why", "x", "--by", "helper")
        self.assertEqual(file.read_text(encoding="utf-8"), before)

    def test_an_expected_amount_an_agent_moves_by_more_than_a_tenth_is_said_and_the_old_value_kept(self):
        file = self.business("raise")
        rows = self.table(file, "investors.list")
        rows[0]["cells"]["amount"] = self.gbp(84000)
        self.agent(file, "investors.list", rows)
        self.assertNotIn("changed by helper", self.ok("status", file, today="2027-01-05"))
        rows[0]["cells"]["amount"] = self.gbp(200000)
        self.agent(file, "investors.list", rows)
        line = "Ines Marr: expected amount GBP 80,000.00 -> GBP 200,000.00, changed by helper."
        self.assertIn(line, self.ok("status", file, today="2027-01-05"))
        past = self.held(file, "investors.list")["value"][0]["past"]
        self.assertEqual([p["from"] for p in past], [self.gbp(80000), self.gbp(84000)])

    def test_proof_at_a_stage_that_does_not_count_is_refused_so_no_agent_signs_on_it(self):
        file = self.business("raise")
        before = self.figures(file)["signed"]
        self.refused("proof belongs to money that is signed or received", "record", "change", "d3", file, "--stage", "friendly_yes",
                     "--proof", "bank", "x", "2027-01-04", "--by", "helper")
        self.records_with_proof(file, "d3")
        self.ok("record", "change", "d3", file, "--stage", "signed", "--by", "helper")
        self.assertEqual(self.figures(file)["signed"], before)

    def records_with_proof(self, file, record):
        """A file an earlier version wrote: proof on a record that does not count."""
        data = load(file)
        held = next(r for r in data["audiences"]["main"]["records"] if r["id"] == record)
        held["proof"] = {"seen_in": "bank", "reference": "x", "day": "2027-01-04"}
        file.write_text(json.dumps(data), encoding="utf-8")

    def test_the_owner_says_no_and_status_says_not_to_propose_it_again(self):
        file = self.business("raise")
        self.agent(file, "round.target", self.gbp(900000))
        proposal = "p%d" % self.numbers(file)[0]
        self.refused("says no to a proposal", "reject", proposal, file, "--by", "helper")
        self.ok("reject", proposal, file, "--by", OWNER, "--reason", "too high")
        self.assertEqual((self.held(file, "round.target")["value"], self.waiting(file)), (self.gbp(420000), []))
        out = self.ok("status", file)
        self.assertIn("Said no, do not propose again:", out)
        self.assertIn("GBP 900,000.00 (from not named; no by %s: too high)" % OWNER, out)

    def test_the_owner_saves_the_value_in_force_unchanged_and_the_proposal_waits(self):
        file = self.business("raise")
        self.agent(file, "round.target", self.gbp(900000))
        self.answer(file, "round.target", self.gbp(420000))
        self.assertEqual(self.waiting(file), [("round.target", None, None)])
        self.assertNotIn("Said no, do not propose again:", self.ok("status", file))

    def test_confirm_takes_only_what_was_shown(self):
        self.reads_first = False
        file = self.business("raise")
        self.agent(file, "round.target", self.gbp(450000))
        shown = self.ok("status", file)
        read = self.numbers(file)[0]
        self.assertIn("p%d How much do you want to raise: GBP 420,000.00 -> GBP 450,000.00 (not named, " % read, shown)
        self.assertIn("confirm round --seen %d" % read, shown)
        self.refused("read it first", "confirm", "round", file, "--by", OWNER)
        self.agent(file, "round.maximum", self.gbp(900000))
        out = self.ok("confirm", "round", file, "--by", OWNER, "--seen", read)
        self.assertIn("Still waiting, added since you looked:", out)
        self.assertEqual(self.held(file, "round.target")["value"], self.gbp(450000))
        self.assertEqual(self.held(file, "round.maximum")["value"], self.gbp(500000))

    def test_a_step_not_yet_confirmed_shows_its_proposals(self):
        file = self.tmp / "empty.json"
        self.ok("init", file, "--track", "raise", "--business", "Hartwell (invented)", "--owner", OWNER)
        self.agent(file, "round.target", self.gbp(420000))
        self.assertIn("nothing -> GBP 420,000.00 (not named, ", self.ok("status", file))

    def test_one_investor_the_owner_adds_does_not_approve_the_whole_kind(self):
        file = self.business("raise")
        rows = [r for r in self.table(file, "investors.list") if r["cells"]["kind"] != "new"]
        self.answer(file, "investors.list", rows)
        self.ok("confirm", "investors", file, "--by", OWNER)
        more = {"name": "Moor Gate", "kind": "new", "basis": "our_guess", "amount": self.gbp(1)}
        self.answer(file, "investors.list", rows + [{"id": "m", "cells": more}])
        self.agent(file, "investors.list", self.table(file, "investors.list") + [{"id": "n", "cells": dict(more, name="Cold Fund")}])
        out = self.ok("status", file)
        self.assertIn("investors: Cold Fund is left out.", out)
        self.assertNotIn("Moor Gate is left out", out)

    def test_two_proposals_by_two_authors_for_one_place_both_stay(self):
        file = self.business("raise")
        before = self.held(file, "investors.if_no")["value"]
        self.agent(file, "investors.if_no", "Ask two more.")
        self.agent(file, "investors.if_no", "Close smaller.", "another")
        self.agent(file, "investors.if_no", "Ask three more.")
        self.assertEqual([(p["by"], p["value"]) for p in load(file)["proposals"]], [("another", "Close smaller."), ("helper", "Ask three more.")])
        first, second = self.numbers(file)
        self.refused("confirm the one you mean, p%d or p%d" % (first, second), "confirm", "investors", file, "--by", OWNER)
        self.assertEqual(self.held(file, "investors.if_no")["value"], before)
        self.ok("confirm", "p%d" % second, file, "--by", OWNER)
        self.assertEqual(self.held(file, "investors.if_no")["value"], "Ask three more.")
        # the other one was not said no to: it waits, out of date, for its own number
        self.assertEqual([(p["id"], p.get("out_of_date")) for p in load(file)["proposals"]], [(first, True)])
        self.assertEqual(load(file).get("declined", []), [])

    def test_erase_takes_the_name_out_of_what_was_turned_down_too(self):
        file = self.business("raise")
        self.agent(file, "investors.if_no", "Ask Oren Pike for more.")
        self.ok("reject", "p%d" % self.numbers(file)[0], file, "--by", OWNER, "--reason", "Oren Pike has said all he will")
        self.ok("record", "erase", "Oren Pike", file, "--by", OWNER)
        self.assertNotIn("Oren Pike", file.read_text(encoding="utf-8"))
        self.assertNotIn("Oren Pike", json.dumps(self.pack(file, "investors")))

    def test_two_agents_new_lines_with_one_id_are_two_lines(self):
        file = self.business("raise")
        rows = self.table(file, "story.hard")
        one = {"id": "new", "cells": {"question": "How long does delivery take?", "answer": "About two weeks."}}
        two = {"id": "new", "cells": {"question": "Who fits the lockers?", "answer": "Our own two fitters."}}
        self.agent(file, "story.hard", rows + [one])
        self.agent(file, "story.hard", rows + [two], "another")
        self.agent(file, "story.hard", rows + [two], "another")
        self.assertEqual([p["line"] for p in load(file)["proposals"]], ["new", "new-2"])
        self.ok("confirm", "p%d" % self.numbers(file)[0], file, "--by", OWNER)
        self.assertEqual([p["line"] for p in load(file)["proposals"]], ["new-2"])
        self.assertNotIn("declined", load(file))

    def test_an_agent_that_hands_back_the_value_in_force_withdraws_its_own_proposal(self):
        file = self.business("raise")
        before, rows = self.held(file, "investors.if_no")["value"], self.table(file, "story.facts")
        changed = [dict(rows[0], cells=dict(rows[0]["cells"], value="a bigger figure"))] + rows[1:]
        self.agent(file, "investors.if_no", "Ask two more.")
        self.agent(file, "investors.if_no", "Close smaller.", "another")
        self.agent(file, "story.facts", changed)
        self.agent(file, "investors.if_no", before)
        self.agent(file, "story.facts", rows)
        self.assertEqual([(p["by"], p["value"]) for p in load(file)["proposals"] if p["field"] != "@evidence"], [("another", "Close smaller.")])

    def test_a_command_printed_for_the_business_works_with_two_audiences_as_pasted(self):
        self.reads_first = False
        file = self.business("raise")
        self.ok("audience", "second", file)
        self.agent(file, "round.target", self.gbp(450000))
        shown = self.run_cli("status", file, "--audience", "main")[1]
        line = next(x for x in shown.splitlines() if "-> GBP 450,000.00" in x)
        command = shlex.split(line.split("Yes: ", 1)[1].split("  No: ", 1)[0])
        words = [OWNER if w == "your name" else w for w in command[command.index("confirm"):]]
        self.ok(*words, "--file", file)
        self.assertEqual(self.held(file, "round.target")["value"], self.gbp(450000))

    def test_the_pack_carries_the_last_20_turned_down_in_30_days(self):
        file = self.business("raise")
        data = load(file)
        entry = {"audience": None, "q": "investors.if_no", "line": None, "field": None, "from": "helper", "by": OWNER, "reason": "", "when": "2027-01-02"}
        data["declined"] = [dict(entry, value="old", when="2026-11-01")] + [dict(entry, value="v%d" % n) for n in range(25)]
        file.write_text(json.dumps(data), encoding="utf-8")
        held = [d["value"] for d in self.pack(file, "investors")["declined"]]
        self.assertEqual(held, ["v%d" % n for n in range(24, 4, -1)])
        self.assertEqual(len(load(file)["declined"]), 26)

    def test_the_reply_says_what_was_turned_down_as_the_readme_does(self):
        file = self.business("raise")
        rows = self.table(file, "story.facts")
        changed = [dict(rows[0], cells=dict(rows[0]["cells"], value="a bigger figure"))] + rows[1:]
        self.agent(file, "story.facts", changed)
        self.assertNotIn("Turned down: ", self.answer(file, "story.facts", rows))
        self.ok("reject", "p%d" % self.numbers(file)[0], file, "--by", OWNER)
        self.agent(file, "investors.if_no", "Ask two more.")
        self.agent(file, "investors.if_no", "Close smaller.", "another")
        first, second = self.numbers(file)
        out = self.ok("confirm", "p%d" % first, file, "--by", OWNER)
        self.assertIn("p%d is out of date. confirm p%d takes it, reject p%d clears it." % (second, second, second), out)
        self.assertNotIn("Turned down: ", out)

    def test_what_an_earlier_version_wrote_as_the_other_one_is_no_refusal(self):
        file = self.business("raise")
        data = load(file)
        entry = {"audience": None, "q": "investors.if_no", "line": None, "field": None, "from": "helper", "by": OWNER, "when": "2027-01-02"}
        data["declined"] = [dict(entry, value="Lost to another.", reason="the other one was taken"), dict(entry, value="Said no.", reason="")]
        file.write_text(json.dumps(data), encoding="utf-8")
        self.assertEqual([d["value"] for d in self.pack(file, "investors")["declined"]], ["Said no."])
        self.assertNotIn("Lost to another.", self.ok("status", file))
        self.assertEqual(len(load(file)["declined"]), 2)

    def test_a_run_is_judged_on_its_own_proposal(self):
        file = self.business("raise")
        self.agent(file, "investors.if_no", "Ask two more.", "another")
        run = json.loads(self.ok("start", "investors", file, "--agent", "helper", "--model", "m", "--json"))
        self.agent(file, "investors.if_no", "Close smaller.", "a third")
        data, step = load(file), track.step_of(self.track, "investors")
        seen = lambda by: track.view(data, "main", self.track, proposed="investors", by=by)["answers"]["investors.if_no"]["value"]
        before = self.held(file, "investors.if_no")["value"]
        self.assertEqual((seen("another"), seen("a third"), seen(None)), ("Ask two more.", "Close smaller.", before))

    def test_a_yes_to_more_than_one_proposal_says_what_is_out_of_date_and_does_not_count_it(self):
        file = self.business("raise")
        rows = self.table(file, "story.facts")
        changed = lambda words: [dict(rows[0], cells=dict(rows[0]["cells"], value=words))] + rows[1:]
        self.agent(file, "story.facts", changed("a bigger figure"))
        self.answer(file, "story.facts", changed("my own figure"))
        number = self.numbers(file)[0]
        self.assertNotIn("as shown", self.ok("status", file))
        before = file.read_text(encoding="utf-8")
        for what in ("story", "story.facts", "story.facts#" + rows[0]["id"]):
            with self.subTest(what):
                file.write_text(before, encoding="utf-8")
                out = self.ok("confirm", what, file, "--by", OWNER)
                self.assertIn("p%d is out of date. confirm p%d takes it, reject p%d clears it." % ((number,) * 3), out)
                self.assertNotIn("a bigger figure", out)
                self.assertNotIn("added since you looked", out)
                self.assertEqual(self.numbers(file), [number])

    def test_a_save_says_which_proposals_it_left_with_nothing_to_be_about(self):
        file = self.business("raise")
        rows = self.table(file, "story.hard")
        more = rows + [{"id": "q9", "cells": {"question": "How long does delivery take?"}}]
        self.answer(file, "story.hard", more)
        self.agent(file, "story.hard", rows + [{"id": "q9", "cells": dict(more[-1]["cells"], answer="About two weeks.")}])
        number = self.numbers(file)[0]
        out = self.answer(file, "story.hard", rows)
        self.assertIn("Dropped, as what they were about has changed or gone: p%d." % number, out)
        self.assertEqual(self.numbers(file), [])

    def test_an_agent_touches_nothing_that_belongs_to_a_confirmed_answer(self):
        file = self.business("raise")
        before = self.held(file, "story.facts")
        self.agent(file, "story.facts", self.table(file, "story.facts"))
        self.assertEqual(self.held(file, "story.facts"), before)
        links, rows = self.held(file, "chain.links"), self.table(file, "chain.links")
        rows[1]["cells"]["state"] = "done"
        self.agent(file, "chain.links", rows)
        after = self.held(file, "chain.links")
        self.assertEqual(after["value"][1]["cells"]["state"], "done")
        self.assertEqual([after[k] for k in ("evidence", "guess", "source")], [links[k] for k in ("evidence", "guess", "source")])

    def test_a_person_called_will_is_erased_and_the_word_will_stays(self):
        file = self.business("raise")
        self.ok("record", "add", file, "--who", "Will", "--stage", "listed", "--by", OWNER)
        rows = self.table(file, "story.hard")
        rows[0]["cells"]["answer"] = "We will ship in May, says Will."
        self.answer(file, "story.hard", rows)
        before = file.read_text(encoding="utf-8")
        self.refused("These places change:", "record", "erase", "Will", file, "--by", OWNER)
        self.assertEqual(file.read_text(encoding="utf-8"), before)
        self.ok("record", "erase", "Will", file, "--by", OWNER, "--yes")
        self.assertEqual(self.held(file, "story.hard")["value"][0]["cells"]["answer"], "We will ship in May, says forgotten person 1.")

    def test_filling_an_empty_field_as_the_only_change_says_what_was_added(self):
        file = self.business("raise")
        rows = self.table(file, "investors.list")
        why = rows[0]["cells"].pop("why")
        self.answer(file, "investors.list", rows)
        rows[0]["cells"]["why"] = why
        self.assertIn("Added: Ines Marr, what that rests on: ", self.answer(file, "investors.list", rows))

    def test_one_person_is_one_line_however_they_are_added(self):
        file = self.business("raise")
        before = self.figures(file)
        self.refused("is already record d2", "record", "add", file, "--who", "ines marr", "--stage", "signed", "--amount", "GBP 80000", "--by", OWNER)
        self.assertEqual(self.figures(file), before)
        rows = self.table(file, "investors.list")
        rows.append({"id": "x", "cells": {"name": "Moor Gate", "kind": "warm", "basis": "our_guess", "amount": self.gbp(100)}})
        self.answer(file, "investors.list", rows)
        self.ok("record", "add", file, "--who", "Moor Gate", "--stage", "asked", "--by", OWNER)
        self.assertEqual(next(r for r in self.rows_of(file) if r.get("who") == "Moor Gate")["row"], "x")
        self.assertEqual([r["id"] for r in self.held(file, "investors.list")["value"]].count("x"), 1)

    def test_signed_without_an_amount_asks_how_much(self):
        file = self.business("raise")
        before = file.read_text(encoding="utf-8")
        self.refused("say how much", "record", "add", file, "--who", "Moor Gate", "--stage", "signed", "--by", OWNER)
        self.assertEqual(file.read_text(encoding="utf-8"), before)

    def test_no_message_to_an_agent_prints_a_command_in_the_owners_name(self):
        file = self.business("raise")
        said = [self.run_cli("record", "withdraw", "d2", file, "--why", "x")[1],
                self.run_cli("record", "withdraw", "d2", file, "--why", "x", "--by", "helper")[1],
                self.run_cli("record", "erase", "Oren Pike", file, "--by", "helper")[1],
                self.run_cli("status", file)[1]]
        empty = self.tmp / "empty.json"
        self.ok("init", empty, "--track", "raise", "--business", "Hartwell (invented)", "--owner", OWNER)
        said.append(self.run_cli("status", empty)[1])
        self.assertIn("nobody yet", said[-1])
        for text in said:
            self.assertNotRegex(text, "--by .?" + OWNER.split()[0])

    def test_a_person_is_erased_the_sums_stay_and_the_name_goes(self):
        file = self.business("raise")
        before, states = self.figures(file), self.states(file)
        self.refused("only %s has a person forgotten" % OWNER, "record", "erase", "Oren Pike", file, "--by", "helper")
        self.refused("say the whole name", "record", "erase", "Oren", file, "--by", OWNER)
        self.ok("record", "erase", "Oren Pike", file, "--by", OWNER)
        self.assertNotIn("Oren Pike", file.read_text(encoding="utf-8"))
        self.assertEqual(self.states(file), states, self.ok("status", file))
        after = self.figures(file)
        self.assertEqual([after[k] for k in ("signed", "open", "yes_in_words")], [before[k] for k in ("signed", "open", "yes_in_words")])

    def test_terms_the_owner_changes_count_at_once_and_the_command_says_what_they_affect(self):
        file = self.business("raise")
        out = self.answer(file, "round.target", {"amount": 45000000, "currency": "GBP"})
        self.assertIn("Changed, and it counts from now:", out)
        self.assertIn("Affects: ", out)
        self.assertEqual(self.states(file)["round"], "confirmed")

    def test_status_tells_a_no_a_step_to_closing_and_the_sheet_running_out_in_a_line_each(self):
        file = self.business("raise")
        rows = self.table(file, "chain.links")
        rows[0]["cells"]["by"] = "2027-02-01"
        self.answer(file, "chain.links", rows)
        self.records(file, lambda rows: rows[2].update(stage="no", since="2027-01-02"))
        out = self.ok("status", file)
        self.assertIn(" said no on 2027-01-02.", out)
        self.assertIn("The steps to closing changed on 2027-01-02: ", out)
        self.assertIn("The start sheet runs out on ", self.ok("status", file, today="2027-03-28"))

    def test_one_normal_day_in_raising_is_eight_lines_and_no_confirmation(self):
        file = self.business("raise")
        confirmed = self.states(file)
        self.keyboard()
        self.ok("me", OWNER, file)  # said once, not every day
        record = lambda *a: self.ok("record", *a, "--file", file)
        record("add", "--who", "Lena Ash", "--amount", "GBP 30000")
        record("change", "Lena Ash", "--stage", "talking")
        record("change", "Lena Ash", "--stage", "asked")
        record("change", "Lena Ash", "--stage", "friendly_yes")
        record("change", "Lena Ash", "--proof", "bank", "line 14")
        record("change", "Lena Ash", "--amount", "GBP 3000")
        out = self.ok("question", "add", file, "--who", "Lena Ash", "--asks", "Who owns the designs?", "--changes", "no")
        self.assertIn("Contact next: Lena Ash, answer their question: Who owns the designs?", out)
        self.ok("question", "answer", file, "--who", "lena ash", "--answer", "The company does.")
        self.assertEqual(self.states(file), confirmed)
        self.assertNotIn("Who owns the designs", self.ok("status", file))

    def test_asking_an_investor_records_the_message_and_the_open_amount(self):
        file = self.business("raise")
        self.records(file, lambda rows: rows[3].update(stage="listed"))
        out = self.ok("record", "change", "Oren Pike", "--stage", "asked", "--file", file)
        record = load(file)["audiences"]["main"]["records"][3]
        self.assertEqual(record["sent"]["message"], "m3")
        self.assertEqual(record["sent"]["quoted"]["amount"], self.figures(file)["open"] * 100)
        self.assertIn("Sent: message m3, quoting the open amount ", out)
        self.assertEqual((record["next_step"], record["next_step_by"]), ("their reply", "2027-01-07"))

    def test_somebody_not_on_the_list_who_is_asked_joins_it_with_their_message(self):
        file = self.business("raise")
        rows = self.table(file, "ask.messages")
        rows.append({"id": "m9", "cells": dict(rows[0]["cells"], who="Lena Ash", status="draft", sent_on="")})
        self.answer(file, "ask.messages", rows)
        out = self.ok("record", "add", "--who", "Lena Ash", "--stage", "asked", "--amount", "GBP 30000", "--by", OWNER, "--file", file)
        self.assertIn("Added Lena Ash to the list.", out)
        self.assertIn("Sent: message m9, quoting the open amount ", out)
        record = load(file)["audiences"]["main"]["records"][-1]
        line = next(r for r in self.table(file, "investors.list") if r["id"] == record["row"])
        self.assertEqual((line["cells"]["name"], line["cells"]["kind"], record["sent"]["message"]), ("Lena Ash", "new", "m9"))
        message = next(r for r in self.table(file, "ask.messages") if r["id"] == "m9")
        self.assertEqual((message["cells"]["who"], message["cells"]["status"]), (record["row"], "sent"))

    def test_old_figures_are_asked_for_and_stop_nothing(self):
        file = self.business("raise")
        self.assertEqual(set(self.states(file, today="2027-03-01").values()), {"confirmed"})
        self.assertIn("story: The figures were checked in the last 30 days", self.ok("status", file, today="2027-03-01"))
        self.assertIn("story.as_of", self.pack(file, "story")["answers"])

    def test_one_draft_does_not_hold_the_messages_that_went_out(self):
        file = self.business("raise")
        rows = self.table(file, "ask.messages")
        rows.append({"id": "x", "cells": dict(rows[0]["cells"], who="i4", status="draft", sent_on="")})
        self.answer(file, "ask.messages", rows)
        self.ok("confirm", "ask", file, "--by", OWNER)
        self.assertIn("ask: ", self.ok("status", file))

    def test_after_every_kind_of_no_status_start_and_confirm_still_work(self):
        file = self.business("raise")
        pristine = self.tmp / "pristine"
        shutil.copytree(file.parent, pristine)

        def first():
            return "p%d" % self.numbers(file)[0]

        def no():
            self.ok("reject", first(), file, "--by", OWNER)

        def value():
            self.agent(file, "investors.if_no", "Ask two more.")
            no()

        def line():
            rows = self.table(file, "story.facts")
            self.agent(file, "story.facts", rows + [{"id": "n1", "cells": dict(rows[0]["cells"], figure="Another figure")}])
            no()

        def field():
            rows = self.table(file, "story.hard")
            rows[0]["cells"]["answer"] = "Another answer."
            self.agent(file, "story.hard", rows)
            no()

        # no case for a guess proposed where there is nothing: every answer in force has evidence or a guess, as the
        # answers schema says, so no file can be in that state
        def evidence():
            self.agent(file, "investors.if_no", self.held(file, "investors.if_no")["value"])
            no()
            # a file written before a no kept the guess
            data = load(file)
            self.assertIn("guess", data["declined"][-1])
            self.ok("status", file)
            del data["declined"][-1]["guess"]
            file.write_text(json.dumps(data), encoding="utf-8")

        def competing():
            self.agent(file, "investors.if_no", "Ask two more.")
            self.agent(file, "investors.if_no", "Close smaller.", "another")
            self.ok("confirm", first(), file, "--by", OWNER)
            self.ok("reject", "p%d" % self.numbers(file)[-1], file, "--by", OWNER)

        for kind in (value, line, field, evidence, competing):
            with self.subTest(kind.__name__):
                shutil.rmtree(file.parent)
                shutil.copytree(pristine, file.parent)
                kind()
                self.assertTrue(load(file)["declined"])
                self.ok("status", file)
                self.ok("start", "ask", file, "--agent", "helper", "--model", "m")
                self.agent(file, "investors.if_no", "Ask five more.")
                self.ok("confirm", "p%d" % self.numbers(file)[-1], file, "--by", OWNER)

    def test_a_record_write_keeps_what_waits_and_does_not_bring_back_outdated_evidence(self):
        file = self.business("raise")
        rows = self.table(file, "ask.messages")
        rows.append({"id": "m9", "cells": dict(rows[0]["cells"], who="Lena Ash", status="draft", sent_on="")})
        self.answer(file, "ask.messages", rows)
        seen = {"kind": "record", "source": "sent folder", "date": "2027-01-05", "quote": "", "checked_by": None}
        rows = self.table(file, "ask.messages")
        # evidence for the whole list, for the draft that will go out and for a message that will not change
        mark = ("m9", rows[0]["id"])
        self.agent(file, "ask.messages", [dict(r, evidence=[seen]) if r["id"] in mark else r for r in rows])
        left = lambda: sorted(str(p["line"]) for p in load(file)["proposals"] if p["q"] == "ask.messages")
        self.assertEqual(left(), sorted(["None", *mark]))
        self.ok("record", "add", "--who", "Lena Ash", "--stage", "asked", "--amount", "GBP 30000", "--by", "helper", "--file", file)
        self.assertEqual(left(), [rows[0]["id"]])

    def unconfirmed_list(self, version, giver, added):
        """The published example of a version, its investor list as it was before the owner's first yes."""
        folder = self.tmp / ("%s-%s-%s" % (version, giver, added))
        shutil.copytree(Path(__file__).parent / "fixtures" / ("track-" + version) / "raise", folder)
        file = folder / "answers.json"
        data = load(file)
        box = next(b for b in [data] + list(data["audiences"].values()) if "investors.list" in b["answers"])
        for b in [data] + list(data["audiences"].values()):
            b["confirmations"].pop("investors", None)
        answer = box["answers"]["investors.list"]
        answer.update(status="proposed", confirmed_by=None, given_by={"role": giver, "name": OWNER if giver == "owner" else "helper"})
        answer.pop("approved_kinds", None)
        for row in answer["value"]:
            for key in ("status", "confirmed_by", "added"):
                row.pop(key, None)
            if added:
                row["added"] = {"by": answer["given_by"]["name"], "role": giver, "approved": True}
        file.write_text(json.dumps(data), encoding="utf-8")
        if version != "6.2.0":
            self.ok("upgrade", file, folder / "new.json")
            file = folder / "new.json"
        return file

    def left_out(self, file):
        made, data = track.load(file)
        aside = track.sort_out(made, track.view(data, "main", made), DAY)[1]
        return sorted(x["line"] for x in aside if x["rule"] == "kind:investors.list")

    def test_an_agents_list_of_an_earlier_version_waits_for_the_kind_to_be_approved(self):
        # 6.2.0 marked each line approved, or, in a file it had upgraded itself, none at all; 6.1.0 marked none
        for version, added in (("6.2.0", True), ("6.2.0", False), ("6.1.0", False)):
            with self.subTest(version=version, added=added):
                file = self.unconfirmed_list(version, "agent", added)
                self.assertEqual(self.left_out(file), ["i1", "i2", "i3", "i4"])
                self.ok("confirm", "investors.list#i1", file, "--by", OWNER)
                self.assertEqual(self.left_out(file), ["i2", "i3", "i4"])

    def test_the_owners_own_list_of_an_earlier_version_goes_on_counting(self):
        for version, added in (("6.2.0", True), ("6.2.0", False), ("6.1.0", False), ("6.1.0", True)):
            with self.subTest(version=version, added=added):
                self.assertEqual(self.left_out(self.unconfirmed_list(version, "owner", added)), [])

    def test_a_record_command_of_the_owner_says_which_proposals_it_dropped(self):
        file = self.business("raise")
        rows = self.table(file, "ask.messages")
        rows.append({"id": "m9", "cells": dict(rows[0]["cells"], who="Lena Ash", status="draft", sent_on="")})
        self.answer(file, "ask.messages", rows)
        seen = {"kind": "record", "source": "sent folder", "date": "2027-01-05", "quote": "", "checked_by": None}
        # evidence for the whole list and for the draft that the record command will mark as sent
        self.agent(file, "ask.messages", [dict(r, evidence=[seen]) if r["id"] == "m9" else r for r in self.table(file, "ask.messages")])
        numbers = self.numbers(file)
        out = self.ok("record", "add", "--who", "Lena Ash", "--stage", "asked", "--amount", "GBP 30000", "--by", OWNER, "--file", file)
        self.assertIn("Dropped, as what they were about has changed or gone: %s." % ", ".join("p%d" % n for n in numbers), out)
        self.assertEqual(self.numbers(file), [])

    def test_a_yes_to_one_line_leaves_the_evidence_of_the_answer_unless_it_brings_its_own(self):
        file = self.business("raise")
        held = {"kind": "record", "source": "signed sheet", "date": "2027-01-02", "quote": "", "checked_by": None}
        for own in (False, True):
            with self.subTest(own=own):
                data = load(file)
                data["answers"]["story.hard"].update(evidence=[held], guess=None)
                rows = [{"id": r["id"], "cells": dict(r["cells"])} for r in data["answers"]["story.hard"]["value"]]
                rows[0]["cells"]["answer"] = "Another answer %s." % own
                item = {"value": rows, "guess": {"test": "ask two of them", "by": "2027-01-09"}}
                if own:
                    item = {"value": rows, "evidence": [dict(held, source="inbox")]}
                track.put(self.track, data, "main", "story.hard", item, "agent", "helper", DAY)
                file.write_text(json.dumps(data), encoding="utf-8")
                shown = self.ok("status", file)
                self.assertEqual("lost: record: signed sheet" in shown, own, shown)
                self.ok("confirm", "p%d" % self.numbers(file)[-1], file, "--by", OWNER)
                self.assertEqual([e["source"] for e in self.held(file, "story.hard")["evidence"]], ["inbox" if own else "signed sheet"])

    def test_a_name_of_several_words_is_erased_in_any_spelling(self):
        file = self.business("raise")
        self.ok("record", "add", file, "--who", "Lena Ash", "--stage", "listed", "--by", OWNER)
        self.agent(file, "investors.if_no", "Ask lena ash, then LENA ASH again.")
        self.ok("record", "erase", "Lena Ash", file, "--by", OWNER)
        self.assertNotIn("lena ash", file.read_text(encoding="utf-8").casefold())

    def test_somebody_not_named_is_refused_where_a_named_agent_is(self):
        file = self.business("raise")
        before = file.read_text(encoding="utf-8")
        given = self.json_file({"chain.date": {"value": "2027-03-01"}})
        self.refused("Say who you are", "answer", given, file)
        self.assertEqual(file.read_text(encoding="utf-8"), before)
        self.ok("answer", given, file, "--by", OWNER)

    def test_an_order_is_the_owners_and_a_new_one_keeps_what_was_confirmed_and_what_waits(self):
        file = self.business("raise")
        rows = self.table(file, "investors.list")
        ids = [r["id"] for r in rows]
        before = self.held(file, "investors.list")
        # an agent's order is not taken, and a line it leaves out keeps its place
        self.agent(file, "investors.list", list(reversed(rows))[1:])
        self.assertEqual([r["id"] for r in self.held(file, "investors.list")["value"]], ids)
        facts = self.table(file, "story.facts")
        changed = [dict(facts[0], cells=dict(facts[0]["cells"], value="a bigger figure"))] + facts[1:]
        self.agent(file, "story.facts", changed)
        waiting = [p for p in self.waiting(file) if p[0] == "story.facts"]
        for qid, lines in (("story.facts", facts), ("investors.list", rows)):
            self.answer(file, qid, list(reversed(lines)))
        self.assertEqual([p for p in self.waiting(file) if p[0] == "story.facts"], waiting)
        after = self.held(file, "investors.list")
        # reversed by the owner: within a group that order stays, across groups the rule decides
        self.assertEqual([r["id"] for r in after["value"]], ["i1", "i3", "i2", "i4"])
        self.assertEqual((after["status"], after["confirmed_by"]), (before["status"], before["confirmed_by"]))

    def test_where_a_line_goes_in_a_list_with_an_order(self):
        for case in load(TRACK / "vectors/order.json")["cases"]:
            with self.subTest(case["name"]):
                rows = [{"id": i, "cells": {case["column"]: held}} for i, held in case["held"]]
                self.assertEqual([r["id"] for r in track.arranged(self.track, case["q"], rows)], case["want"])
                rule = next(r for s in self.track["steps"] for r in s["rules"] if r["kind"] == "in_order" and r["q"] == case["q"])
                self.assertEqual((rule["column"], rule.get("values")), (case["column"], case["values"]))

    def test_a_warm_investor_an_agent_adds_after_the_new_ones_goes_to_the_warm_ones(self):
        file = self.business("raise")
        before = self.held(file, "investors.list")
        more = {"name": "Known Friend", "kind": "warm", "basis": "our_guess", "amount": self.gbp(1)}
        self.agent(file, "investors.list", self.table(file, "investors.list") + [{"id": "w", "cells": more}])
        after = self.held(file, "investors.list")
        self.assertEqual([r["id"] for r in after["value"]], ["i1", "i2", "i3", "w", "i4"])
        self.assertEqual((after["status"], after["confirmed_by"]), (before["status"], before["confirmed_by"]))
        self.assertEqual(self.states(file)["investors"], "confirmed", self.ok("status", file))

    def lines(self, file, qid):
        return {r["id"]: r for r in self.held(file, qid)["value"]}

    def test_a_list_an_agent_writes_in_says_whose_each_line_is_and_stays_confirmed(self):
        file = self.business("raise")
        before, was = self.held(file, "investors.list"), self.lines(file, "investors.list")
        rows = self.table(file, "investors.list")
        rows[1]["cells"]["amount"] = self.gbp(151000)
        more = {"name": "Known Friend", "kind": "warm", "basis": "our_guess", "amount": self.gbp(1)}
        self.agent(file, "investors.list", rows + [{"id": "w", "cells": more}])
        after, now = self.held(file, "investors.list"), self.lines(file, "investors.list")
        self.assertEqual((after["status"], after["confirmed_by"]), (before["status"], before["confirmed_by"]))
        self.assertEqual(now["i1"], was["i1"])
        for line in ("i2", "w"):
            self.assertNotIn("confirmed_by", now[line])
            self.assertNotIn("status", now[line])
            # i2 had the owner's yes before the agent wrote in it, and says so; w never had one
            self.assertEqual(now[line]["wrote"], dict({"by": "helper", "role": "agent", "date": DAY.isoformat()}, **({"over_yes": True} if line == "i2" else {})))
        shown = self.ok("status", file, today=DAY.isoformat())
        self.assertIn("2 lines by helper, %s." % DAY.isoformat(), shown)
        self.assertEqual(self.states(file, today=DAY.isoformat())["investors"], "confirmed", shown)
        self.assertIn("w", [r["id"] for r in self.pack(file, "investors")["answers"]["investors.list"]])
        # the owner's confirmation takes each line as it stands
        self.ok("confirm", "investors", file, "--by", OWNER, today=DAY.isoformat())
        for line in self.lines(file, "investors.list").values():
            self.assertEqual((line["confirmed_by"]["name"], "wrote" in line), (OWNER, False))

    def test_a_line_takes_one_change_after_another_and_then_the_owners_yes(self):
        for who in (("agent", "agent", "agent"), ("agent", "owner"), ("owner", "agent")):
            with self.subTest(who=who):
                file = self.business("raise")
                for n, by in enumerate(who, 1):
                    rows = self.table(file, "investors.list")
                    rows[1]["cells"]["amount"] = self.gbp(150000 + n * 1000)
                    (self.agent if by == "agent" else self.answer)(file, "investors.list", rows)
                    line = self.lines(file, "investors.list")["i2"]
                    self.assertEqual((line["cells"]["amount"], line["wrote"]["role"], "confirmed_by" in line), (self.gbp(150000 + n * 1000), by, False))
                self.ok("confirm", "investors", file, "--by", OWNER)
                line = self.lines(file, "investors.list")["i2"]
                self.assertEqual((line["status"], line["confirmed_by"]["name"], "wrote" in line), ("confirmed", OWNER, False))
                shutil.rmtree(file.parent)

    def test_a_single_progress_answer_an_agent_changes_is_the_agents_and_its_step_stays_ready(self):
        file = self.business("raise")
        self.agent(file, "scoreboard.waits_for", "The bank letter.")
        held = self.held(file, "scoreboard.waits_for")
        self.assertEqual((held["value"], held["status"], held["confirmed_by"], held["given_by"]["name"], held["date"]),
                         ("The bank letter.", "proposed", None, "helper", DAY.isoformat()))
        self.assertEqual([e["source"] for e in held["evidence"]], ["inbox"])
        shown = self.ok("status", file, today=DAY.isoformat())
        self.assertIn(" by helper, %s." % DAY.isoformat(), shown)
        self.assertNotIn("Waits for your yes or no", shown)
        self.assertEqual(self.states(file, today=DAY.isoformat())["scoreboard"], "confirmed", shown)
        self.assertEqual(self.pack(file, "scoreboard")["answers"]["scoreboard.waits_for"], "The bank letter.")

    def test_a_line_the_owner_adds_leaves_the_list_confirmed(self):
        file = self.business("raise")
        before = self.held(file, "investors.list")
        more = {"name": "Known Friend", "kind": "warm", "basis": "our_guess", "amount": self.gbp(1)}
        self.answer(file, "investors.list", self.table(file, "investors.list") + [{"id": "w", "cells": more}])
        after = self.held(file, "investors.list")
        self.assertEqual((after["status"], after["confirmed_by"]), (before["status"], before["confirmed_by"]))
        self.assertEqual(self.lines(file, "investors.list")["w"]["wrote"]["by"], OWNER)
        shown = self.ok("status", file)
        self.assertNotIn(" line by ", shown)
        self.assertEqual(self.states(file)["investors"], "confirmed", shown)
        self.assertIn("w", [r["id"] for r in self.pack(file, "investors")["answers"]["investors.list"]])

    def test_every_rule_of_both_tracks_says_whether_it_holds_a_line_or_its_step(self):
        for made in (self.track, track.load_track()):
            for step in made["steps"]:
                for rule in step["rules"]:
                    self.assertIn(rule.get("fault"), ("line", "step"), rule["id"])
                for q in step["questions"]:
                    if q["required"]:
                        self.assertIn(q.get("fault"), ("line", "step"), q["id"])


def nfd(name):
    return unicodedata.normalize("NFD", name)


def escaped(name):
    return json.dumps(name)[1:-1].replace("/", "\\/")


# the ways one name gets written, by people and by programs
NAMES = ("Zo\u00eb Vantorix", 'Ann "Bo" Quell', "Jo/Sam Trell", "Mirel Quorvane", "Nia O'Brelt", "\uc774\ubbfc \uc218")
WAYS = {
    "as typed": str, "capitals": str.upper, "across a line break": lambda n: n.replace(" ", "\n", 1), "two spaces": lambda n: n.replace(" ", "  ", 1),
    "no-break space": lambda n: n.replace(" ", "\u00a0", 1), "decomposed": nfd, "escaped": escaped, "escaped twice": lambda n: escaped(escaped(n)),
    "invisible characters": lambda n: n[:2] + "\u200b" + n[2:].replace(" ", "\u00ad ", 1),
    "typographic marks": lambda n: n.replace("'", "\u2019").replace('"', "\u201c", 1).replace('"', "\u201d", 1),
}


class Names(Case):
    """A name is the same name however it is written; somebody else's is not."""

    def test_every_way_of_writing_a_name_is_found_and_replaced_where_it_stands(self):
        for name in NAMES:
            for way, write in WAYS.items():
                for stored, typed in ((write(name), name), (name, write(name))):
                    with self.subTest(name, way=way, stored=stored):
                        found = rules.Named([typed])
                        self.assertEqual(found.sub("X", "Ring %s, today." % stored), "Ring X, today.")
                        self.assertEqual(found.sub("X", " %s\n" % stored), "X")  # a field that holds nothing but the name
                        self.assertEqual(rules.name_key(stored), rules.name_key(typed))
        self.assertEqual(rules.Named(["Mirel Quorvane"]).sub("X", "\u0041\\u00e9 \u00e9 Mirel\\nQuorvane\\tat 5"), "A\\u00e9 \u00e9 X\\tat 5")

    def test_nobody_elses_name_is_taken_for_it(self):
        for name, other in (("Ann", "Annual report, Joann, Anne and Ann_x"), ("Ann Bo", "Joann Bo, Ann Boyd, Ann and Bo"),
                            ("Zo\u00eb Vantorix", "Zoe Vantorix, Zo\u00eb Vantorixson"), ("Jo Trell", "Jo/Trell, Jo. Trell"),
                            ("\u0930\u093e\u092e", "\u0930\u093e\u092e\u093e")):
            with self.subTest(name):
                self.assertEqual((rules.Named([name]).spans(other), rules.Named([name]).sub("X", other)), ([], other))
        self.assertEqual(rules.Named(["Will"], cased=True).sub("X", "Will will call"), "X will call")

    def planted(self, name, write):
        """A business with this person on a line, written one way, and their name everywhere a name gets typed."""
        shutil.rmtree(self.tmp / "raise", ignore_errors=True)
        file = self.business("raise")
        text, say = write(name), lambda *a: self.run_cli(*a, "--by", OWNER)
        rows = [{"id": r["id"], "cells": r["cells"]} for r in load(file)["answers"]["investors.list"]["value"]]
        rows[1]["cells"]["why"] = "introduced by " + text
        rows.append({"id": "i9", "cells": {"name": text, "kind": "warm", "amount": {"amount": 100, "currency": "GBP"}, "basis": "our_guess", "why": "a fair"}})
        evidence = [{"kind": "record", "source": "inbox", "date": "2027-01-02", "quote": text + " said so", "checked_by": None}]
        self.ok("answer", self.json_file({"investors.list": {"value": rows, "evidence": evidence}, "investors.if_no": {"value": "Ring %s first." % text}}), file, "--by", OWNER)
        say("record", "add", file, "--who", "Other Quibble", "--stage", "talking", "--amount", "GBP 5", "--next", "ring " + text)
        say("question", "add", file, "--who", "Other Quibble", "--asks", "what did %s say" % text, "--changes", "no")
        say("waive", "ask.r2", file, "--reason", text + " agreed")
        say("reject", "investors.if_no", file, "--seen", "999", "--reason", text + " said no")
        effect = {"kind": "send", "what": "told " + text, "record": "x " + text, "count": 1}
        for ascii_file in (False, True):
            for effects in ([effect], [dict(effect, count=1.5)], ["told " + text]):
                run = json.loads(self.ok("start", "scoreboard", file, "--agent", "h", "--model", "m", "--json"))["run"]
                out = self.tmp / "out.json"
                out.write_text(json.dumps({"answers": {}, "effects": effects, "notes": text}, ensure_ascii=ascii_file), encoding="utf-8")
                self.run_cli("finish", run, out, file)
        run = json.loads(self.ok("start", "ask", file, "--agent", "h", "--model", "m", "--json"))["run"]
        self.run_cli("end", run, file, "--reason", text + " rang")
        self.run_cli("settle", run, self.json_file([effect], "fx.json"), file, "--by", OWNER)
        return file

    def test_erasing_leaves_no_way_of_writing_the_name_in_the_file_and_lists_every_other_file(self):
        for name, way in zip(NAMES + NAMES, WAYS):
            with self.subTest(name, way=way):
                file = self.planted(name, WAYS[way])
                said = self.ok("record", "erase", name, file, "--by", OWNER)
                found = rules.Named([name])
                for path in file.parent.rglob("*.json"):
                    rel = path.relative_to(file.parent).as_posix()
                    if records.names_them(found, path):
                        self.assertTrue(path != file and rel in said, "%s still names them: %s" % (rel, said))
                self.assertNotIn("still stands", said)

    def test_a_name_that_matches_nothing_forgets_nobody_and_shows_the_closest(self):
        file = self.business("raise")
        before = {p: p.read_bytes() for p in file.parent.rglob("*.json")}
        for typed, close in (("Ines Mar", "Ines Marr"), ("In\u00e9s Marr", "Ines Marr"), ("Marr Ines", "Ines Marr"), ("Zebedee Quux", None)):
            with self.subTest(typed):
                code, said = self.run_cli("record", "erase", typed, file, "--by", OWNER)
                self.assertEqual((code, "nothing is forgotten" in said, "closest names here" in said), (1, True, close is not None), said)
                self.assertIn(close or "nothing here", said)
                self.assertEqual({p: p.read_bytes() for p in file.parent.rglob("*.json")}, before)
        self.refused("say the whole name", "record", "erase", "Marr", file, "--by", OWNER)
        self.assertRegex(self.ok("record", "erase", "ines  marr", file, "--by", OWNER), r"\(\d+ places\)")
        self.assertNotIn("Ines", file.read_text(encoding="utf-8"))

    def test_a_letter_written_as_two_escapes_is_one_letter_and_half_a_letter_is_not_nothing(self):
        named = rules.Named(["Ana \U00020bb7"])
        self.assertEqual(named.sub("X", r"Call Ana \ud842\udfb7."), "Call X.")
        self.assertEqual(named.sub("X", r"Call Ana \\ud842\\udfb7."), "Call X.")
        self.assertNotEqual(rules.name_key("Ana \\ud842"), rules.name_key("Ana"))
        file = self.business("raise")
        self.ok("question", "add", file, "--who", "Ana \U00020bb7", "--asks", "when", "--changes", "no", "--by", OWNER)
        note = file.parent / "note.json"
        note.write_text(json.dumps({"call": "Ana \U00020bb7"}), encoding="ascii")
        said = self.ok("record", "erase", "Ana \U00020bb7", file, "--by", OWNER)
        self.assertIn("note.json", said)
        self.assertEqual(json.loads(note.read_text(encoding="ascii")), {"call": "Ana \U00020bb7"})
        self.assertNotIn("\U00020bb7", json.dumps(load(file), ensure_ascii=False))

    def open_run(self):
        file = self.business("raise")
        run = json.loads(self.ok("start", "ask", file, "--agent", "h", "--model", "m", "--json"))["run"]
        return file, file.parent / "receipts" / (run + ".json")

    def test_a_neighbour_that_cannot_be_read_stops_nothing_and_is_named(self):
        file, receipt = self.open_run()
        (file.parent / "archive.json").mkdir()
        (file.parent / "receipts" / "old.json").mkdir()
        locked = file.parent / "locked.json"
        locked.write_text("{}", encoding="utf-8")
        locked.chmod(0)
        self.addCleanup(locked.chmod, 0o600)
        said = self.ok("record", "erase", "Ines Marr", file, "--by", OWNER)
        looked = said.split("could not be read, please look yourself: ")[1].split("\n")[0]
        for name in ("archive.json", "receipts/old.json") + (() if os.access(str(locked), os.R_OK) else ("locked.json",)):
            self.assertIn(name, looked)
        self.assertNotIn("Ines Marr", file.read_text(encoding="utf-8"))
        self.assertTrue(load(receipt)["erased_meanwhile"])

    def test_where_any_write_fails_the_same_command_finishes_the_job(self):
        for failing in (1, 2):  # the receipt, then the answers file, which is the last
            with self.subTest(failing):
                shutil.rmtree(self.tmp / "raise", ignore_errors=True)
                file, receipt = self.open_run()
                before, written, count = file.read_bytes(), track.write, []

                def write(*a, **k):
                    count.append(a[0])
                    if len(count) == failing:
                        raise OSError("disk full")
                    return written(*a, **k)

                with mock.patch.object(track, "write", write):
                    code, said = self.run_cli("record", "erase", "Ines Marr", file, "--by", OWNER)
                self.assertEqual((code, "disk full" in said, file.read_bytes()), (1, True, before), said)
                self.ok("record", "erase", "Ines Marr", file, "--by", OWNER)
                self.assertNotIn("Ines Marr", file.read_text(encoding="utf-8"))
                self.assertEqual((load(receipt)["erased_meanwhile"], "given" in load(receipt)), (True, False))

    def test_a_write_that_fails_leaves_no_copy_behind_and_an_old_one_is_listed(self):
        file = self.business("raise")
        before = set(file.parent.rglob("*"))
        with mock.patch.object(os, "fsync", side_effect=OSError("disk full")):
            code, said = self.run_cli("record", "erase", "Ines Marr", file, "--by", OWNER)
        self.assertEqual((code, set(file.parent.rglob("*")) - before - {file.parent / ".track.lock"}), (1, set()), said)
        (file.parent / ".track-left").write_text('{"who": "Ines Marr"}', encoding="utf-8")
        said = self.ok("record", "erase", "Ines Marr", file, "--by", OWNER)
        self.assertIn(".track-left", said.split("These files still name them")[1])

    def test_what_cannot_be_read_is_said_from_the_last_look(self):
        file = self.business("raise")
        (file.parent / "note.json").write_text("{}", encoding="utf-8")
        looked, real = [], records.names_them

        def fails_the_second_time(named, path):
            if path.name == "note.json":
                looked.append(path)
                if len(looked) == 2:
                    raise OSError("gone")
            return real(named, path)

        with mock.patch.object(records, "names_them", fails_the_second_time):
            said = self.ok("record", "erase", "Ines Marr", file, "--by", OWNER)
        self.assertIn("These could not be read, please look yourself: note.json.", said.split("\n"))

    def test_a_name_only_in_an_open_runs_receipt_is_not_called_unchanged(self):
        file = self.business("raise")
        run = json.loads(self.ok("start", "ask", file, "--agent", "Nobody Quell", "--model", "m", "--json"))["run"]
        receipt = file.parent / "receipts" / (run + ".json")
        before, answers = receipt.read_bytes(), file.read_bytes()
        result = json.loads(self.ok("record", "erase", "Nobody Quell", file, "--by", OWNER, "--yes", "--json"))
        self.assertNotEqual(receipt.read_bytes(), before)
        self.assertEqual((file.read_bytes(), load(receipt)["erased_meanwhile"], result["files"]), (answers, True, ["receipts/%s.json" % run]))
        shutil.rmtree(self.tmp / "raise")
        file = self.business("raise")
        run = json.loads(self.ok("start", "ask", file, "--agent", "Nobody Quell", "--model", "m", "--json"))["run"]
        said = self.ok("record", "erase", "Nobody Quell", file, "--by", OWNER, "--yes")
        self.assertIn("Rewritten, so that a run keeps nothing of what it was given: receipts/%s.json." % run, said)
        self.assertNotIn("not changed", said)

    def test_nothing_found_anywhere_is_never_called_forgotten(self):
        file, receipt = self.open_run()
        self.ok("record", "erase", "Ines Marr", file, "--by", OWNER)
        before = {p: p.read_bytes() for p in file.parent.rglob("*.json")}
        for name, close in (("Ines Marr", False), ("Tobias Fen", True)):
            for p in list(before):
                if p.name.endswith(".output.json") and b"Ines Marr" in before[p]:
                    p.unlink(missing_ok=True)
                    del before[p]
            with self.subTest(name):
                said = self.ok("record", "erase", name, file, "--by", OWNER, "--yes")
                self.assertTrue(said.startswith("Found nowhere") and "nothing is changed" in said and "is forgotten" not in said, said)
                self.assertEqual("Tobias Fenn" in said, close, said)
                self.assertEqual({p: p.read_bytes() for p in file.parent.rglob("*.json")}, before)
        (file.parent / "note.json").write_text('{"call": "Ines Marr"}', encoding="utf-8")
        said = self.ok("record", "erase", "Ines Marr", file, "--by", OWNER, "--yes")
        self.assertTrue("note.json" in said and "is forgotten" not in said, said)

    def test_what_erase_cannot_replace_it_says(self):
        file = self.business("raise")
        self.ok("question", "add", file, "--who", "Will", "--asks", "when", "--changes", "no", "--by", OWNER)
        self.ok("question", "add", file, "--who", "Other Quibble", "--asks", "WILL they come", "--changes", "no", "--by", OWNER)
        said = self.ok("record", "erase", "Will", file, "--by", OWNER, "--yes")
        self.assertIn("still stands in this file at: answers.waiting.questions", said)


if __name__ == "__main__":
    unittest.main()
