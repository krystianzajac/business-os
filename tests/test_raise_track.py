"""The Raise track: every rule, what counts as money, who may be approached, and the example round.

Run: python3 -I -m unittest discover -s tests -p test_raise_track.py
"""
import copy
import json
import shutil
import sys
import unittest
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
from test_growth_track import DAY, TRACK, Case, load, rules, runs, track  # noqa: E402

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

    def test_a_change_to_the_terms_reopens_later_steps(self):
        for question, value in (("round.target", {"amount": 41000000, "currency": "GBP"}), ("round.maximum", {"amount": 60000000, "currency": "GBP"}),
                                ("round.minimum", {"amount": 20000000, "currency": "GBP"}), ("round.valuation", "GBP 2,000,000"), ("round.documents", "target_only")):
            with self.subTest(question):
                shutil.rmtree(self.tmp / "raise", ignore_errors=True)
                file = self.business("raise")
                self.ok("answer", self.json_file({question: {"value": value}}), file, "--by", OWNER)
                self.assertNotIn("confirmed", {v for k, v in self.states(file).items() if k != "round"})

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
        self.assertIn("Notice: The list is short by GBP 100,000.00.", self.ok("status", file))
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

    def test_before_the_first_confirmation_a_short_list_fails(self):
        file = self.business("raise")
        self.unconfirmed(file)
        self.sign(file, "Ines Marr", 10000)
        self.records(file, lambda rows: rows[2].update(stage="no"))
        self.refused("failed   investors.r5", "check", "investors", file)
        self.refused("is not ready", "confirm", "investors", file, "--by", OWNER)
        self.assertEqual(json.loads(self.ok("status", file, "--json"))["notices"], [])
        self.ok("waive", "investors.r5", file, "--by", OWNER, "--reason", "more names next week")
        self.ok("check", "investors", file)
        self.records(file, lambda rows: rows[3].update(stage="no"))
        self.refused("failed   investors.r5", "check", "investors", file)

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

    def test_a_question_that_changes_what_others_may_be_told_holds_new_approaches(self):
        file = self.business("raise")
        self.asked(file, changes="yes")
        self.assertEqual(self.states(file)["ask"], "out_of_date")
        self.assertEqual(self.states(file)["scoreboard"], "confirmed")
        self.assertIn("new approaches wait for this answer", self.ok("status", file))
        self.refused("No open question changes", "confirm", "ask", file, "--by", OWNER)
        pack = json.loads(self.ok("start", "ask", file, "--agent", "helper", "--model", "m", "--json"))
        self.assertIn("Draft only: an open question holds it", pack["authority"])
        self.ok("waive", "ask.r7", file, "--by", OWNER, "--reason", "it changes nothing they were told")
        pack = json.loads(self.ok("start", "ask", file, "--agent", "helper", "--model", "m", "--json"))
        self.assertNotIn("Draft only:", pack["authority"])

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


if __name__ == "__main__":
    unittest.main()
