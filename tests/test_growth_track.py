"""The growth track: its rules, its commands, its receipts, and a second track on the same engine.

Run: python3 -I -m unittest discover -s tests -p test_growth_track.py
"""
import contextlib
import copy
import datetime
import io
import hashlib
import json
import os
import shlex
import shlex
import re
import shutil
import subprocess
import sys
import tempfile
import unittest
import zipfile
from pathlib import Path
from unittest import mock

ROOT = Path(__file__).resolve().parents[1]
TRACK = ROOT / "playbooks/gtm/TRACK"
sys.dont_write_bytecode = True
sys.path.insert(0, str(TRACK))
import rules  # noqa: E402
import runs  # noqa: E402
import track  # noqa: E402

DAY = datetime.date(2027, 1, 2)


def load(path):
    return json.loads(Path(path).read_text(encoding="utf-8"))


class Case(unittest.TestCase):
    def setUp(self):
        temporary = tempfile.TemporaryDirectory()
        self.addCleanup(temporary.cleanup)
        self.tmp = Path(temporary.name).resolve()
        self.track = track.load_track()
        # who types is kept on the computer: each test has its own, and nobody is named until it says so
        local = mock.patch.dict(os.environ, {"TRACK_LOCAL": str(self.tmp / "typing.json")})
        local.start()
        self.addCleanup(local.stop)
        # these tests may themselves be run by an agent: its markers are not part of any of them
        for name in [k for k in os.environ if k == "CLAUDECODE" or k.startswith("CODEX_")]:
            del os.environ[name]

    def keyboard(self):
        """From here on a person is typing at a terminal."""
        terminal = mock.patch.object(track, "at_terminal", return_value=True)
        terminal.start()
        self.addCleanup(terminal.stop)

    def business(self, example="path-a"):
        folder = self.tmp / example
        shutil.copytree(TRACK / "examples" / example, folder)
        return folder / "answers.json"

    def last_number(self):
        """The number an owner reads in the line status prints for what waits."""
        return str(max(p["id"] for p in json.loads((self.tmp / "answers.json").read_text(encoding="utf-8"))["proposals"]))

    reads_first = True  # a test's owner has read what waits before confirming it

    def run_cli(self, *args, today="2027-01-02"):
        if self.reads_first and args and args[0] == "confirm" and "--seen" not in args:
            numbers = [p["id"] for p in json.loads(Path(args[2]).read_text(encoding="utf-8")).get("proposals", [])]
            if numbers:
                args += ("--seen", max(numbers))
        out = io.StringIO()
        with contextlib.redirect_stdout(out):
            code = track.main([str(a) for a in args] + ["--today", today])
        return code, out.getvalue()

    def ok(self, *args, **kw):
        code, text = self.run_cli(*args, **kw)
        self.assertEqual(code, 0, text)
        return text

    def refused(self, part, *args, **kw):
        code, text = self.run_cli(*args, **kw)
        self.assertEqual(code, 1, text)
        self.assertIn(part, text)

    def start(self, file, step="tactics"):
        return json.loads(self.ok("start", step, file, "--agent", "helper", "--model", "m", "--json"))

    def same_output(self, file, step="tactics"):
        data = load(file)
        buyer = next(iter(data["audiences"].values()))
        qid = "tactics.pieces"
        a = buyer["answers"][qid]
        rows = [{"id": r["id"], "cells": r["cells"]} for r in a["value"]]
        return {"answers": {qid: {"value": rows, "evidence": a["evidence"]}}}

    def states(self, file, **kw):
        buyers = json.loads(self.ok("status", file, "--json", **kw))["audiences"]
        return {row["step"]: row["state"] for row in next(iter(buyers.values()))}

    def json_file(self, value, name="in.json"):
        path = self.tmp / name
        path.write_text(json.dumps(value), encoding="utf-8")
        return path


REMAKE = "python3 -B tests/test_growth_track.py --remake-hashes"


def made_hashes(held):
    """vectors/hashes.json made again from the files as they are; the sample answers it hashes are kept."""
    files = [TRACK / "track.json"] + sorted(TRACK.glob("tracks/*.json")) + sorted(TRACK.glob("schemas/*.json")) + sorted(TRACK.glob("skills/*.json"))
    tracks = [track.load_track()] + [track.load_track(load(p)["id"]) for p in sorted(TRACK.glob("tracks/*.json"))]
    # the whole of each skill file too: a bundle holds only the part an agent is handed
    files += sorted({ROOT / part.partition("#")[0] for t in tracks for step in t["steps"] for part in runs.parts(step)})
    return {
        "answers": [dict(a, answer_sha256=rules.answer_hash(a["answer"]), content_sha256=rules.value_hash(a["answer"])) for a in held["answers"]],
        "files": [{"path": p.relative_to(ROOT).as_posix(), "sha256": rules.sha(p.read_bytes())} for p in files],
        "skill_bundles": [{"track": t["id"], "step": s["id"], "sha256": runs.skill_bundle(t, s)["sha256"]} for t in tracks for s in t["steps"]],
        "refused_too_large": [{"what": name, "limit": tracks[0]["limits"][name]} for name in ("answer", "pack", "result")],
    }


def broken(rule, seen):
    """The smallest change to a good set of answers that the rule exists to catch."""
    answers = copy.deepcopy(seen["answers"])
    rule = rules.in_range(rule)
    kind, q = rule["kind"], rule["q"]
    value = answers[q]["value"]
    rows = [r for r in value if isinstance(r, dict) and all(r["cells"].get(c) in v for c, v in rule.get("where", {}).items())] if isinstance(value, list) else []
    if kind == "present":
        del answers[q]
    elif kind == "at_least":
        answers[q]["value"] = [r for r in value if r not in rows][: rule["n"] - 1] if "where" in rule else value[: rule["n"] - 1]
    elif kind == "filled":
        rows[0]["cells"].pop(rule["columns"][0])
    elif kind == "rows_are":
        value.reverse()
    elif kind == "sum_max":
        huge = {"amount": 10 ** 9, "currency": "GBP"}
        if "column" in rule:
            rows[0]["cells"][rule["column"]] = huge
        else:
            answers[q]["value"] = huge
    elif kind == "refers":
        rows[0]["cells"][rule["column"]] = "nowhere"
    elif kind == "blank":
        for row in rows:
            if all(row["cells"].get(c) in v for c, v in rule["where"].items()):
                row["cells"].update({c: "x" for c in rule["columns"]})
    elif kind == "has_entry":
        answers[rule["to"]["q"]]["value"] = []
    elif kind == "not_older":
        answers[q]["value"] = "2020-01-01"
    elif kind == "evidence":
        answers[q]["evidence"] = []
    else:
        raise AssertionError("no broken case for " + kind)
    return answers


class Rules(Case):
    def test_every_rule_of_the_sales_track_passes_the_examples_and_catches_its_broken_case(self):
        tried = set()
        for example in ("path-a", "path-c"):
            data = load(TRACK / "examples" / example / "answers.json")
            seen = track.view(data, next(iter(data["audiences"])), self.track)
            for step in self.track["steps"]:
                for rule in step["rules"]:
                    if not track.applies(rule, seen["path"]) or (rule["q"] == "@records" and example == "path-c"):
                        continue
                    with self.subTest(example=example, rule=rule["id"]):
                        self.assertEqual(rules.decide(rule, seen["answers"], DAY)[0], "passed")
                        self.assertEqual(rules.decide(rule, broken(rule, seen), DAY)[0], "failed")
                        tried.add(rule["id"])
        self.assertEqual(tried, {r["id"] for s in self.track["steps"] for r in s["rules"]})

    def test_rule_vectors(self):
        for vector in load(TRACK / "vectors/rules.json"):
            with self.subTest(vector["name"]):
                self.assertEqual(rules.decide(vector["rule"], vector["answers"], rules.as_date(vector["today"]))[0], vector["expected"])

    def test_state_vectors(self):
        file = load(TRACK / "vectors/states.json")
        buyer = file["audience"]
        for vector in file["vectors"]:
            data, day = copy.deepcopy(file["before"][vector["before"]]), rules.as_date(vector["today"])
            made = copy.deepcopy(self.track)
            for q in (q for step in made["steps"] for q in step["questions"]):
                if q["id"] == vector.get("evidence_required"):
                    q["evidence"] = True
            # a list the sales track does not hold to kinds of people, made to for one vector
            for q in (q for step in made["steps"] for q in step["questions"]):
                q.update(vector.get("set_question", {}).get(q["id"], {}))
            engine = made if "set_question" in vector else self.track
            track.check_answers(engine, data)
            for extra in vector.get("add_rules", []):
                next(s for s in made["steps"] if s["id"] == extra["step"])["rules"].append(extra["rule"])
            for a in vector["do"]:
                if a["do"] == "left_out":
                    aside = track.sort_out(engine, track.view(data, buyer, engine), day)[1]
                    self.assertEqual(sorted(x["line"] for x in aside if x["rule"] == "kind:" + a["question"]), a["lines"], vector["name"])
                elif a["do"] == "cell":
                    rows = data["audiences"][buyer]["answers"][a["question"]]["value"]
                    self.assertEqual(next(r for r in rows if r["id"] == a["line"])["cells"][a["column"]], a["want"], vector["name"])
                elif a["do"] == "answer":
                    track.do_answer(engine, data, buyer, {a["question"]: {"value": a["value"]}}, a["by"], "owner", day)
                elif a["do"] == "agent_answer":
                    item = {"value": a["value"], "evidence": [{"kind": "record", "source": "inbox", "date": "2027-01-02", "quote": "", "checked_by": None}]}
                    track.put(engine, data, buyer, a["question"], item, "agent", "example agent", day)
                elif a["do"] == "agent_guess":
                    item = {"value": a["value"], "guess": a["guess"]}
                    track.put(engine, data, buyer, a["question"], item, "agent", "example agent", day)
                elif a["do"] == "agent_hand":
                    track.put(engine, data, buyer, a["question"], copy.deepcopy(a["item"]), "agent", a.get("by", "example agent"), day)
                elif a["do"] == "confirm" and "refused" in a:
                    with self.assertRaisesRegex(track.Refused, a["refused"]):
                        track.do_confirm(engine, data, buyer, a["what"], a["by"], day, a.get("seen"))
                elif a["do"] == "confirm":
                    said = track.confirm_said(engine, data, buyer, a["what"], a["by"], day, a.get("seen"))
                    if "says" in a:
                        self.assertEqual(said, a["says"], "%s %d" % (vector["name"], vector["do"].index(a)))
                elif a["do"] == "event":
                    track.do_event(engine, data, [buyer], a["name"], day)
                elif a["do"] == "old_mark":
                    # a mark as 6.2.0 wrote it: the whole line's fingerprint, and nothing about what it waited on
                    data["audiences"][buyer]["confirmations"][a["step"]].setdefault("stale", {})[a["key"]] = dict(a["mark"])
                elif a["do"] == "old_line":
                    # a line as 6.2.0 could leave it: "confirmed", written in since, nobody's confirmation on it
                    row = next(r for r in data["audiences"][buyer]["answers"][a["question"]]["value"] if r["id"] == a["line"])
                    row.pop("confirmed_by", None)
                    row.update(status="confirmed", wrote={"by": "example agent", "role": "agent", "date": "2027-01-02"})
                elif a["do"] == "copy_audience":
                    data["audiences"][a["name"]] = dict(copy.deepcopy(data["audiences"][buyer]), records=[])
                elif a["do"] == "marks":
                    records = data["audiences"][a.get("audience", buyer)]["confirmations"]
                    held = {key: mark for record in records.values() for key, mark in record.get("stale", {}).items()}
                    self.assertEqual({"waiting": sorted(k for k in held if not held[k].get("kept_by")), "kept": sorted(k for k in held if held[k].get("kept_by"))},
                                     {"waiting": a["waiting"], "kept": a["kept"]}, "%s %d" % (vector["name"], vector["do"].index(a)))
                    for key, places in a.get("waited_on", {}).items():
                        self.assertEqual(held[key].get("waited_on"), places, vector["name"])
                elif a["do"] == "state":
                    states = {r["step"]: r["state"] for r in track.status(made, data, a["audience"], day)}
                    self.assertEqual(states[a["step"]], a["want"], vector["name"])
                    if "why" in a:
                        why = next(r["why"] for r in track.status(made, data, a["audience"], day) if r["step"] == a["step"])
                        self.assertIn(a["why"], why, vector["name"])
                elif a["do"] == "records":
                    data["audiences"][buyer]["records"] = a["records"]
                else:
                    track.do_waive(self.track, data, buyer, a["rule"], a["by"], a["reason"], day)
                # as every write and read of the file does
                track.as_read(self.track, data)
            with self.subTest(vector["name"]):
                rows = track.status(made, data, buyer, day)
                if "after" in vector:
                    self.assertEqual({r["step"]: r["state"] for r in rows}, vector["after"])
                for row in rows:
                    wanted = vector.get("next_question", {}).get(row["step"])
                    if wanted:
                        self.assertEqual({k: (row["next_question"] or {}).get(k) for k in wanted}, wanted)
                for qid, ids in vector.get("order", {}).items():
                    self.assertEqual([r["id"] for r in data["audiences"][buyer]["answers"][qid]["value"]], ids)
                answered = dict(data["answers"], **data["audiences"][buyer]["answers"])
                for qid, value in vector.get("values", {}).items():
                    self.assertEqual(answered[qid]["value"], value)
                for qid, sources in vector.get("evidence", {}).items():
                    self.assertEqual([e["source"] for e in answered[qid]["evidence"]], sources)
                for qid, date in vector.get("stamps", {}).items():
                    self.assertEqual(answered[qid]["confirmed_by"]["date"], date)
                for step, date in vector.get("confirmed_on", {}).items():
                    self.assertEqual(dict(data["confirmations"], **data["audiences"][buyer]["confirmations"])[step]["date"], date)
                if "declined" in vector:
                    self.assertEqual(len(data.get("declined", [])), vector["declined"])
                for key, approved in vector.get("approved", {}).items():
                    qid, _, line = key.partition("#")
                    self.assertEqual(next(r for r in answered[qid]["value"] if r["id"] == line)["added"]["approved"], approved)
                for qid, ids in vector.get("no_status", {}).items():
                    for row in answered[qid]["value"]:
                        if row["id"] in ids:
                            self.assertNotIn("status", row)
                            self.assertNotIn("confirmed_by", row)
                for key, sources in vector.get("row_evidence", {}).items():
                    qid, _, line = key.partition("#")
                    answers = dict(data["answers"], **data["audiences"][buyer]["answers"])
                    row = next(r for r in answers[qid]["value"] if r["id"] == line)
                    self.assertEqual([e["source"] for e in row.get("evidence", [])], sources)
                for step, waived in vector.get("waived", {}).items():
                    self.assertEqual({r["step"]: r["waived"] for r in rows}[step], waived)
                for step, state in vector.get("states", {}).items():
                    self.assertEqual({r["step"]: r["state"] for r in rows}[step], state)
                if "notices" in vector:
                    said = [x["say"] for x in track.notices(made, data, [buyer], day)]
                    for words in vector["notices"]:
                        self.assertIn(words, said)
                if "out_of_date" in vector:
                    self.assertEqual([[p["q"], p["line"], p["field"]] for p in data.get("proposals", []) if p.get("out_of_date")], vector["out_of_date"])
                if "proposals" in vector:
                    self.assertEqual([[p["q"], p["line"], p["field"]] for p in data.get("proposals", [])], vector["proposals"])
                if "needs_open" in vector:
                    self.assertEqual({r["step"]: r["needs_open"] for r in rows if r["needs_open"]}, vector["needs_open"])

    def test_effect_vectors(self):
        held = load(TRACK / "vectors/effects.json")
        self.assertEqual(held["format"], 4)
        for n, vector in enumerate(held["vectors"]):
            with self.subTest(vector["name"]):
                made = track.load_track(None if vector["track"] == "gtm-growth" else vector["track"])
                today = rules.as_date(vector["today"])
                data = track.new_business(made, "X", "Sam Okafor", "Europe/London", "main", made["paths"][0]["id"], today)
                data["sheet"] = vector["sheet"]
                if vector["end_date_now"]:
                    data["answers"]["strategy.end_date"] = {"value": vector["end_date_now"]}
                file = self.tmp / str(n) / "answers.json"
                (file.parent / "receipts").mkdir(parents=True)
                for k, receipt in enumerate(vector["earlier"]):
                    (file.parent / "receipts" / ("earlier-%d.json" % k)).write_text(json.dumps(receipt), encoding="utf-8")
                step = track.step_of(made, vector["step"])
                receipt = dict({"run": "now", "audience": "main", "limits": vector["frozen"]}, **{k: vector[k] for k in ("may_act",) if k in vector})
                sent = json.loads(vector["sent"], parse_float=runs.Sent) if "sent" in vector else vector["effects"]
                _, effects, checks = runs.try_output(made, data, receipt, step, {} if sent is None else {"effects": sent}, today)
                checks += runs.effect_checks(file, data, step, receipt, effects, today, made["limits"]["file"])
                self.assertEqual([{"rule": c["rule"], "outcome": c["outcome"]} for c in checks], vector["checks"])
                outcomes = {c["outcome"] for c in checks}
                self.assertEqual("failed" if "failed" in outcomes else "not_proven" if "not_run" in outcomes else "passed", vector["verdict"])
                self.assertEqual(runs.withdrawn_authority(vector["frozen"], runs.limits_of(data, "main", step), data["sheet"], step), vector["withdrawn"])
                self.assertEqual(effects, vector.get("kept", vector["effects"]))
                self.assertEqual(any(map(runs.fault, effects)), vector["unsettled"])

    def test_second_report_vectors(self):
        for n, vector in enumerate(load(TRACK / "vectors/effects.json")["second_reports"]):
            with self.subTest(vector["name"]):
                shutil.copytree(TRACK / "examples/path-a", self.tmp / str(n))
                file = self.tmp / str(n) / "answers.json"
                run = json.loads(self.ok("start", "tactics", file, "--agent", "helper", "--model", "m", "--json"))["run"]
                def report(which):
                    if which + "_sent" not in vector:
                        return self.json_file({"effects": vector[which]})
                    (self.tmp / "in.json").write_text('{"effects": %s}' % vector[which + "_sent"], encoding="utf-8")
                    return self.tmp / "in.json"
                if vector["first"] is None:
                    self.ok("end", run, file, "--reason", "time was up")
                else:
                    self.run_cli("finish", run, report("first"), file)
                if "kept" in vector:
                    self.assertEqual(load(file.parent / "receipts" / (run + ".json"))["effects"], vector["kept"])
                if vector["settled"] is not None:
                    self.ok("settle", run, self.json_file(vector["settled"], "settled.json"), file, "--by", "Sam Okafor")
                code, text = self.run_cli("finish", run, report("second"), file)
                self.assertEqual((code, "have somebody look" in text), (1, vector["look"]), text)

    def test_settle_and_end_vectors(self):
        made = track.load_track()
        for n, vector in enumerate(load(TRACK / "vectors/effects.json")["closings"]):
            with self.subTest(vector["name"]):
                data = track.new_business(made, "X", vector["owner"], "Europe/London", "main", made["paths"][0]["id"], rules.as_date(vector["today"]))
                data["sheet"] = vector["sheet"]
                file = self.tmp / str(n) / "answers.json"
                (file.parent / "receipts").mkdir(parents=True)
                track.save(made, file, data)
                path = file.parent / "receipts" / "run-1.json"
                path.write_text(json.dumps(vector["receipt"]), encoding="utf-8")
                if vector["command"] == "end":
                    args = ("end", "run-1", file, "--reason", vector["reason"])
                else:
                    args = ("settle", "run-1", self.json_file(vector["effects"]), file, "--by", vector["by"])
                code, text = self.run_cli(*args, today=vector["today"])
                after = load(path)
                if "refusal" in vector:
                    self.assertEqual((code, text.strip(), after), (1, "Refused: " + vector["refusal"], vector["receipt"]))
                    continue
                self.assertEqual(code, 0, text)
                expected = vector["expected"]
                if expected["end"] == "NOW":
                    self.assertRegex(after["end"], r"^\d{4}-\d\d-\d\dT\d\d:\d\d:\d\dZ$")
                    expected = dict(expected, end=after["end"])
                for check in after.get("settled", {}).get("checks", []) + [c for c in after["checks"] if c["rule"] != "run:ended"]:
                    check.pop("why")
                self.assertEqual(after, expected)

    def test_hash_and_record_vectors(self):
        hashes = load(TRACK / "vectors/hashes.json")
        for item in hashes["answers"]:
            self.assertEqual(rules.answer_hash(item["answer"]), item["answer_sha256"])
            self.assertEqual(rules.value_hash(item["answer"]), item["content_sha256"])
        records = load(TRACK / "vectors/records.json")
        track.check_records(self.track, records["records"])
        self.assertEqual(track.counted(self.track, records["records"]), records["counted"])
        self.assertEqual(track.record_rows(self.track, records["records"]), records["rows"])

    def test_a_person_is_forgotten_and_the_sums_stay(self):
        vector = load(TRACK / "vectors/records.json")["erased"]
        schema = track.schema("record")
        for side in ("before", "after"):
            for record in vector[side]:
                rules.shape(record, schema, side)
            track.check_records(self.track, vector[side])
            self.assertEqual(track.counted(self.track, vector[side]), vector["counted"], side)
            self.assertEqual(track.by_stage(self.track, vector[side]), vector["by_stage"], side)
        self.assertEqual(track.in_force(vector["after"]), vector["as_read"])
        self.assertNotIn("Invented Person", json.dumps(vector["after"]))
        gone = vector["after"][0]
        half = dict(gone, versions=vector["before"][0]["versions"])
        with self.assertRaisesRegex(rules.Refused, "every version or in none|differs from its newest"):
            track.check_records(self.track, [half])
        # what is incomplete is allowed only where erased says so
        for broken in ({k: x for k, x in gone.items() if k != "erased"}, dict(vector["before"][1], erased=gone["erased"]),
                       {k: x for k, x in vector["before"][1].items() if k != "who"}):
            with self.assertRaises(rules.Refused):
                rules.shape(broken, schema, "record")
        answers = track.schema("answers")["$defs"]["record"]
        self.assertEqual({k: x for k, x in schema.items() if k not in ("$schema", "title")}, answers)

    def test_the_fingerprints_match_the_files(self):
        hashes = load(TRACK / "vectors/hashes.json")
        now, remake = made_hashes(hashes), "Remake vectors/hashes.json: " + REMAKE
        self.assertTrue(hashes["files"] and hashes["skill_bundles"])
        self.assertEqual([item["path"] for item in hashes["files"]], [item["path"] for item in now["files"]], remake)
        for item in hashes["files"]:
            with self.subTest(item["path"]):
                self.assertEqual(rules.sha((ROOT / item["path"]).read_bytes()), item["sha256"], remake)
        # every step of both tracks has its skill here
        self.assertEqual([(item["track"], item["step"]) for item in hashes["skill_bundles"]], [(item["track"], item["step"]) for item in now["skill_bundles"]], remake)
        self.assertEqual({item["track"] for item in hashes["skill_bundles"]}, {"gtm-growth", "raise"})
        for item, made in zip(hashes["skill_bundles"], now["skill_bundles"]):
            with self.subTest(track=item["track"], step=item["step"]):
                self.assertEqual(made["sha256"], item["sha256"], remake)
        self.assertEqual(hashes, now, remake)

    def test_each_broken_example_is_refused_for_its_own_reason(self):
        expected = load(TRACK / "examples/broken/expected.json")
        self.assertEqual(len(set(expected.values())), len(expected))
        for name, why in expected.items():
            with self.subTest(name):
                folder = self.tmp / name[:-5]
                folder.mkdir()
                shutil.copy(TRACK / "examples/broken" / name, folder / "answers.json")
                self.refused(why, "status", folder / "answers.json")


class Commands(Case):
    def test_init_status_and_blocked_steps_wait_for_nobody(self):
        file = self.tmp / "answers.json"
        self.ok("init", file, "--business", "X", "--owner", "Sam", "--path", "C")
        out = json.loads(self.ok("status", file, "--json"))
        self.assertEqual(out["motto"], "Time kills deals!")
        self.assertEqual([w["step"] for w in out["waiting"]], ["buyer"])
        self.assertEqual({r["waiting_for"] for r in out["audiences"]["main"][1:]}, {None})
        self.refused("needs buyer", "start", "journey", file, "--agent", "helper", "--model", "m")
        self.refused("is not ready", "confirm", "journey", file, "--by", "Sam")

    def test_the_walk_through_in_the_readme_runs(self):
        text = (TRACK / "README.md").read_text(encoding="utf-8").split("\n## A run\n", 1)[1]
        lines = text.split("\n```\n", 2)[1].splitlines()
        self.assertTrue(lines[0].startswith("TRACK="))
        run = None
        for line in lines[1:]:
            with self.subTest(line):
                words = [word.replace("$TRACK", str(TRACK)) for word in shlex.split(line)]
                if words[0] == "cp":
                    shutil.copy(words[1], self.tmp / words[2])
                elif words[0] == "echo":
                    (self.tmp / words[3]).write_text(words[1], encoding="utf-8")
                else:
                    self.assertEqual(words[:2], ["python3", "-I"])
                    words = [run if word == "RUN" else self.last_number() if word == "N" else word for word in words[2:]]
                    done = subprocess.run([sys.executable, "-I", "-B", *words, "--today", DAY.isoformat()],
                                          cwd=self.tmp, capture_output=True, text=True)
                    self.assertEqual(done.returncode, 0, done.stdout + done.stderr)
                    if "start" in words:
                        run = done.stdout.split()[1]

    def test_the_examples_are_confirmed_and_their_receipts_passed(self):
        for example in ("path-a", "path-c"):
            file = self.business(example)
            self.assertEqual(set(self.states(file).values()), {"confirmed"})
            receipts = [load(p) for p in (file.parent / "receipts").glob("*.json") if not p.name.endswith(".output.json")]
            self.assertEqual(len(receipts), 7)
            self.assertEqual({r["verdict"] for r in receipts}, {"passed"})

    def test_an_agent_cannot_confirm_waive_or_approve(self):
        file = self.business()
        self.refused("only Sam Okafor confirms a step", "confirm", "buyer", file, "--by", "helper")
        self.refused("only Sam Okafor", "confirm", "buyer.worth", file, "--by", "helper")
        self.refused("only Sam Okafor", "waive", "buyer.r1", file, "--by", "helper", "--reason", "x")
        self.refused("only Sam Okafor", "sheet", file, "--by", "helper", "--expires", "2027-04-02", "--skill", "copywriting")
        self.refused("limit you set", "waive", "strategy.r5", file, "--by", "Sam Okafor", "--reason", "x")

    def test_start_needs_a_sheet_that_names_the_skill_and_has_not_expired(self):
        file = self.business()
        self.refused("expired", "start", "tactics", file, "--agent", "helper", "--model", "m", today="2027-04-03")
        self.ok("sheet", file, "--by", "Sam Okafor", "--expires", "2027-04-02", "--skill", "brief-and-scope")
        self.refused("does not name", "start", "tactics", file, "--agent", "helper", "--model", "m")

    def test_finish_passes_once_and_a_failure_stays_a_failure(self):
        file = self.business()
        run = self.start(file)["run"]
        bad = self.same_output(file)
        bad["answers"]["tactics.pieces"]["value"][0]["cells"]["claim"] = "nowhere"
        before = file.read_bytes()
        self.assertEqual(self.run_cli("finish", run, self.json_file(bad), file)[0], 1)
        self.assertEqual(file.read_bytes(), before)
        self.refused("is closed as failed", "finish", run, self.json_file(self.same_output(file)), file)

    def test_effects_are_held_to_the_sheet_and_need_a_record(self):
        file = self.business()
        cases = [({"kind": "run_ads", "what": "ad", "record": "account"}, "failed"),
                 ({"kind": "send", "what": "mail", "count": 21, "record": "log"}, "failed"),
                 ({"kind": "publish", "what": "page", "record": "log", "amount": {"amount": 30001, "currency": "GBP"}}, "failed"),
                 ({"kind": "publish", "what": "page", "record": "log", "amount": {"amount": 1, "currency": "EUR"}}, "not_proven"),
                 ({"kind": "send", "what": "mail", "count": 1, "record": ""}, "failed")]
        for effect, verdict in cases:
            with self.subTest(effect=effect):
                run = self.start(file)["run"]
                output = self.same_output(file)
                output["effects"] = [effect]
                _, text = self.run_cli("finish", run, self.json_file(output), file, "--json")
                self.assertEqual(json.loads(text)["verdict"], verdict)
                shutil.rmtree(file.parent)
                file = self.business()

    def test_an_agent_cannot_answer_an_owner_question_and_the_owner_can_answer_any(self):
        file = self.business()
        run = self.start(file, "price")["run"]
        output = {"answers": {"price.amount": {"value": {"amount": 1, "currency": "GBP"}, "guess": {"test": "ask", "by": "2027-01-09"}}}}
        self.refused("an agent cannot answer it", "finish", run, self.json_file(output), file)
        self.ok("answer", self.json_file({"buyer.segment": {"value": "Practice managers"}}), file, "--by", "Sam Okafor")

    def test_verify_says_what_was_altered(self):
        file = self.business()
        (file.parent / "facts.txt").write_text("one", encoding="utf-8")
        run = json.loads(self.ok("start", "tactics", file, "--agent", "helper", "--model", "m", "--use", "facts.txt", "--json"))["run"]
        self.ok("verify", run, file)
        (file.parent / "facts.txt").write_text("two", encoding="utf-8")
        self.refused("business:facts.txt", "verify", run, file)

    def test_a_link_out_of_the_business_folder_is_refused(self):
        file = self.business()
        (self.tmp / "secret.txt").write_text("x", encoding="utf-8")
        (file.parent / "link").symlink_to(self.tmp / "secret.txt")
        self.refused("leads out", "start", "tactics", file, "--agent", "helper", "--model", "m", "--use", "link")

    def test_an_event_twice_is_once_and_a_waiting_buyer_comes_first(self):
        file = self.business()
        self.ok("event", "price_changed", file)
        once = file.read_bytes()
        self.ok("event", "price_changed", file, today="2027-01-03")
        self.assertEqual(file.read_bytes(), once)
        self.assertEqual(self.states(file)["price"], "out_of_date")
        due = json.loads(self.ok("event", "buyer_waiting", file, "--json"))["due"]
        self.assertEqual((due[0]["step"], file.read_bytes()), (None, once))

    def test_a_changed_row_loses_only_its_own_confirmation(self):
        file = self.business()
        data = load(file)
        value = next(iter(data["audiences"].values()))["answers"]["buyer.approach"]["value"]
        value[0]["cells"]["why"] = "A second site"
        self.ok("answer", self.json_file({"buyer.approach": {"value": value}}), file, "--by", "Sam Okafor")
        rows = next(iter(load(file)["audiences"].values()))["answers"]["buyer.approach"]["value"]
        self.assertEqual([r.get("status") for r in rows[:2]], [None, "confirmed"])
        # the list of whom to approach is progress: it changes with no new confirmation
        self.assertEqual((self.states(file)["buyer"], self.states(file)["journey"]), ("confirmed", "confirmed"))

    def test_a_second_kind_of_buyer_has_its_own_steps_and_shares_the_business_answers(self):
        file = self.business()
        self.ok("audience", "landlords", file, "--path", "B")
        self.refused("--audience", "check", "buyer", file)
        out = json.loads(self.ok("status", file, "--audience", "landlords", "--json"))["audiences"]["landlords"]
        self.assertEqual([r["state"] for r in out][:2], ["empty", "blocked"])

    def test_a_second_writer_waits_for_the_first(self):
        file = self.business()
        given = self.json_file({"buyer.segment": {"value": "Practice managers"}})
        with track.locked(file):
            other = subprocess.Popen([sys.executable, "-I", "-B", str(TRACK / "track.py"), "answer", str(given), str(file), "--by", "Sam Okafor"],
                                     stdout=subprocess.DEVNULL)
            with self.assertRaises(subprocess.TimeoutExpired):
                other.wait(timeout=1)
        self.assertEqual(other.wait(timeout=30), 0)

    def test_too_large_is_refused(self):
        file = self.business()
        huge = {"tactics.pieces": {"value": [{"id": "m%d" % n, "cells": {"text": "a" * 1000}} for n in range(200)]}}
        self.ok("answer", self.json_file(huge), file, "--by", "Sam Okafor")
        self.refused("the limit is 65536", "pack", "tactics", file)
        run_file = self.business("path-c")
        run = self.start(run_file)["run"]
        self.refused("the limit is 65536", "finish", run, self.json_file({"effects": [], "answers": {"x": {"value": "a" * 70000}}}), run_file)
        answer = next(iter(load(file)["audiences"].values()))["answers"]["buyer.segment"]
        answer["source"] = "a" * self.track["limits"]["answer"]
        with self.assertRaisesRegex(rules.Refused, "1 MB"):
            track.check_answer(self.track, load(file), track.questions(self.track)["buyer.segment"], answer)

    def test_a_pack_is_small_and_has_no_link_to_open(self):
        file = self.business()
        for step in self.track["steps"]:
            self.ok("check", step["id"], file)
            pack = json.loads(self.ok("pack", step["id"], file, "--json"))
            self.assertLess(len(json.dumps(pack["skill"])), 20000, step["id"])
            self.assertNotIn("](", pack["skill"]["text"])
        self.assertIn(runs.skill_bundle(self.track, self.track["steps"][0])["sha256"], self.ok("skill", "buyer", "--json"))
        self.assertIn(self.track["track_version"], self.ok("version"))


class Acting(Case):
    MAIL = {"kind": "send", "what": "mail", "count": 1, "record": "log"}

    def sheet(self, file, *may, per_day=20, cap=30000, expires="2027-04-02", skill="copywriting", today="2027-01-02"):
        args = ["sheet", file, "--by", "Sam Okafor", "--expires", expires, "--skill", skill, "--money-cap", cap] + ([] if per_day is None else ["--per-day", per_day])
        self.ok(*args, *[x for kind in may for x in ("--may", kind)], today=today)

    def finish(self, file, run, effects, today="2027-01-02"):
        output = dict(self.same_output(file), effects=effects)
        _, text = self.run_cli("finish", run, self.json_file(output), file, "--json", today=today)
        receipt = json.loads(text)
        return receipt, {c["rule"] for c in receipt["checks"] if c["outcome"] != "passed"}

    def one(self, effects, may=("send", "publish", "spend", "follow_up", "answer"), **sheet):
        shutil.rmtree(self.tmp / "path-a", True)
        file = self.business()
        self.sheet(file, *may, **sheet)
        return self.finish(file, self.start(file)["run"], effects)

class Authority(Acting):
    """What a run may do: the sheet in force when it finishes and the limits frozen when it started, both."""

    def test_the_sheet_in_force_at_finish_holds_as_well_as_the_one_at_the_start(self):
        spend = {"kind": "spend", "what": "ads", "amount": {"amount": 500, "currency": "GBP"}, "record": "account"}
        for name, later, effect, rule in (
                ("action", {"may": ("publish",)}, self.MAIL, "effect:allowed"),
                ("daily maximum", {"may": ("send",), "per_day": 0}, self.MAIL, "effect:per_day"),
                ("money cap", {"may": ("send", "spend"), "cap": 1}, spend, "effect:money_cap"),
                ("end date", {"may": ("send",), "expires": "2027-01-01"}, self.MAIL, "effect:in_time"),
                ("skill", {"may": ("send",), "skill": "brief-and-scope"}, self.MAIL, "effect:skill")):
            with self.subTest(name):
                shutil.rmtree(self.tmp / "path-a", True)
                file = self.business()
                self.sheet(file, "send", "publish", "spend")
                run = self.start(file)["run"]
                self.sheet(file, *later.pop("may"), **later)
                receipt, bad = self.finish(file, run, [effect])
                self.assertEqual(receipt["verdict"], "failed")
                self.assertIn(rule, bad)
                self.assertTrue(receipt["withdrawn"], "the receipt says that authority was withdrawn")

    def test_a_sheet_made_wider_during_a_run_gives_that_run_nothing_more(self):
        file = self.business()
        self.sheet(file, "publish")
        run = self.start(file)["run"]
        self.sheet(file, "publish", "send")
        receipt, bad = self.finish(file, run, [self.MAIL])
        self.assertIn("effect:allowed", bad)
        self.assertNotIn("withdrawn", receipt)

    def test_a_spend_needs_money_and_a_send_a_whole_number(self):
        spend = {"kind": "spend", "what": "ads", "record": "account"}
        money = lambda amount, currency="GBP": dict(spend, amount={"amount": amount, "currency": currency})
        send = lambda count: dict(self.MAIL, count=count)
        cases = [spend, money(0), money(-1), money(1.5), money("1"), money(True), money(10 ** 30), money(1, "pounds"),
                 send(0), send(-1), send(1.5), send("1"), send(True), send(10 ** 30),
                 {k: v for k, v in self.MAIL.items() if k != "count"},
                 {"kind": "follow_up", "what": "mail", "record": "log"}, dict(self.MAIL, kind="answer", count=-5)]
        for effect in cases:
            with self.subTest(effect=effect):
                self.assertEqual(self.one([effect])[0]["verdict"], "failed")
        self.assertEqual(self.one([money(1, "EUR")])[0]["verdict"], "not_proven")
        self.assertEqual(self.one([dict(money(1), record=" ")])[0]["verdict"], "failed")
        self.assertEqual(self.one([money(1), send(1)])[0]["verdict"], "passed")

    def test_follow_ups_count_towards_the_daily_maximum(self):
        _, bad = self.one([{"kind": "follow_up", "what": "mail", "count": 2, "record": "log"}, self.MAIL], per_day=2)
        self.assertIn("effect:per_day", bad)

    def test_the_same_effect_said_twice_is_not_proof(self):
        receipt, bad = self.one([self.MAIL, self.MAIL])
        self.assertEqual((receipt["verdict"], bad), ("not_proven", {"effect:once"}))

    def test_runs_of_one_day_add_up_on_the_business_day(self):
        file = self.business()
        self.sheet(file, "send", per_day=20)
        first = self.start(file)["run"]
        day = "2027-02-01"
        self.assertEqual(self.finish(file, first, [dict(self.MAIL, count=15, what="a")], today=day)[0]["verdict"], "passed")
        second = self.start(file)["run"]
        _, bad = self.finish(file, second, [dict(self.MAIL, count=6, what="b")], today=day)
        self.assertIn("effect:per_day", bad)

    def test_a_sheet_cannot_set_a_limit_below_nothing(self):
        file = self.business()
        for option, value in (("--per-day", "-1"), ("--money-cap", "-1"), ("--currency", "pounds")):
            with self.subTest(option):
                self.refused(option, "sheet", file, "--by", "Sam Okafor", "--expires", "2027-04-02", "--skill", "copywriting",
                             "--money-cap", "1", option, value)

    def test_the_pack_says_what_this_run_may_do(self):
        file = self.business()
        self.sheet(file, "send", "publish", per_day=7)
        said = self.start(file)["authority"]
        for words in ("send, publish", "Everything else", "draft only", "7 a day", "search-ads-that-bring-buyers"):
            self.assertIn(words, said)
        may = said.split("draft only")[0]
        self.assertNotIn("run_ads", may)
        for step in self.track["steps"]:
            pack = json.loads(self.ok("pack", step["id"], file, "--json"))
            if not step["needs_sheet"]:
                self.assertTrue(pack["authority"].startswith("Draft only"), step["id"])
        for options in ({"skill": "brief-and-scope"}, {"expires": "2027-01-01"}):
            self.sheet(file, "send", **options)
            self.assertTrue(json.loads(self.ok("pack", "tactics", file, "--json"))["authority"].startswith("Draft only"), options)

    def test_the_pack_ends_on_the_earlier_of_the_sheet_and_the_strategy(self):
        file = self.business()
        self.sheet(file, "send", expires="2099-01-01")
        pack = json.loads(self.ok("pack", "tactics", file, "--json"))
        self.assertIn("Until %s." % pack["limits"]["end_date"], pack["authority"])
        late = json.loads(self.ok("pack", "tactics", file, "--json", today="2098-01-01"))
        self.assertTrue(late["authority"].startswith("Draft only"))

    def two_runs(self, first, second, days=("2027-01-02", "2027-01-02"), **sheet):
        shutil.rmtree(self.tmp / "path-a", True)
        file = self.business()
        self.sheet(file, "send", "publish", "spend", "follow_up", **sheet)
        before = self.finish(file, self.start(file)["run"], [first], today=days[0])[0]
        return (before,) + self.finish(file, self.start(file)["run"], [second], today=days[1])

    def test_one_record_of_money_is_paid_once_whatever_the_day_and_the_text(self):
        pay = lambda what, record, kind="spend": {"kind": kind, "what": what, "amount": {"amount": 10, "currency": "GBP"}, "record": record}
        days = ("2027-01-02", "2027-01-03")
        for name, second in (("same", pay("ads", "INV-7")), ("other words", pay("search", " inv-7 ", "publish"))):
            with self.subTest(name):
                _, receipt, bad = self.two_runs(pay("ads", "INV-7"), second, days)
                self.assertEqual((receipt["verdict"], bad), ("not_proven", {"effect:once"}))
        self.assertEqual(self.two_runs(pay("ads", "INV-7 payment 1"), pay("ads", "INV-7 payment 2"), days)[1]["verdict"], "passed")
        self.assertEqual(self.two_runs(self.MAIL, self.MAIL, days)[1]["verdict"], "passed")
        self.assertIn("their own reference", self.start(self.business_again())["how"])

    def business_again(self):
        shutil.rmtree(self.tmp / "path-a", True)
        file = self.business()
        self.sheet(file, "send")
        return file

    def test_a_blank_record_fails_whatever_the_kind(self):
        for kind in ("publish", "send", "answer", "follow_up", "run_ads", "spend"):
            with self.subTest(kind):
                effect = {"kind": kind, "what": "x", "record": "  ", "count": 1}
                if kind == "spend":
                    effect["amount"] = {"amount": 1, "currency": "GBP"}
                receipt, bad = self.one([effect], may=("publish", "send", "answer", "follow_up", "run_ads", "spend"))
                self.assertEqual((receipt["verdict"], bad), ("failed", {"effect:valid"}))

    def test_writing_and_sending_are_two_jobs_everywhere(self):
        file = self.business()
        self.sheet(file, "send")
        self.assertIn("send what you write yourself", self.start(file)["authority"])
        self.sheet(file, "publish")
        self.assertIn("to the message owner", self.start(file)["authority"])
        read = lambda path: (ROOT / path).read_text(encoding="utf-8")
        recipe = read("recipes/copywriting/RECIPE.md")
        for story in (recipe, read("playbooks/gtm/START_HERE.md")):
            for words in ("Writing and sending are two jobs", "names `copywriting` and allows sending", "the message owner"):
                self.assertIn(words, story)
        for words in ("It never sends", "The agent does not send it", "It does not send"):
            self.assertNotIn(words, recipe)
        for name in ("gtm", "code-health", "customer-experience", "hardware-firmware", "product-management", "quality-management"):
            row, = [l for l in read("playbooks/%s/COOKBOOK.md" % name).splitlines() if l.startswith("| [copywriting]")]
            self.assertNotIn("never sends", row, name)
            self.assertIn("Writing and sending are two jobs", row, name)
            for story in (row, read("playbooks/%s/START_HERE.md" % name)):
                self.assertIn("the verifier checks each message against it", story, name)
                self.assertIn("the message owner approves and sends", story, name)
        touch = recipe.split("\n## Human touchpoints\n")[1].split("\n## ")[0]
        self.assertIn("the verifier checks each message against it", touch)
        self.assertIn("the message owner approves and sends", touch)
        for words in ("Approve the draft before anyone outside the team reads it", "Hands to: the person who owns the message",
                      "the person who owns the message has seen it", "the person who owns the message approves it before"):
            self.assertNotIn(words, recipe)


class Settling(Acting):
    """One rule says whether an effect is valid; an unclear one waits for the owner."""
    MONEY = {"amount": 1, "currency": "GBP"}
    GONE = object()

    def fresh(self, **sheet):
        shutil.rmtree(self.tmp / "path-a", True)
        self.file, self.paid = self.business(), 0
        self.sheet(self.file, "send", "publish", "spend", "follow_up", "answer", "run_ads", **sheet)
        return self.file

    def effect(self, kind="send"):
        self.paid += 1
        e = {"kind": kind, "what": "%s %d" % (kind, self.paid), "record": "ref %d" % self.paid}
        if kind == "spend":
            e["amount"] = dict(self.MONEY)
        if kind in ("send", "follow_up"):
            e["count"] = 1
        return e

    def report(self, *effects, **kw):
        run = self.start(self.file)["run"]
        return self.finish(self.file, run, list(effects), **kw)

    def settle(self, run, effects, by="Sam Okafor"):
        return self.run_cli("settle", run, self.json_file(effects, "effects.json"), self.file, "--by", by, "--json")

    def settled(self, run, effects):
        code, text = self.settle(run, effects)
        self.assertEqual(code, 0, text)
        return json.loads(text)

    def clean_is(self, verdict, why):
        for kind in ("send", "spend"):
            self.assertEqual(self.report(self.effect(kind))[0]["verdict"], verdict, (why, kind))

    def test_every_unclear_effect_stops_later_proof_until_the_owner_settles_it(self):
        values = {"missing": self.GONE, "null": None, "zero": 0, "negative": -1, "fraction": 1.5, "true": True, "text": "text",
                  "huge": 10 ** 30, "blank": " "}
        unclear = 0
        # one real receipt, in a business of its own, that the direct rows are written over
        shutil.copytree(self.fresh().parent, self.tmp / "planted")
        self.file = self.tmp / "planted" / self.file.name
        receipt, _ = self.report({"kind": "send", "what": "mail", "record": "log"})
        self.planted = (self.file, {k: v for k, v in receipt.items() if k != "settled"})
        for kind in ("publish", "send", "answer", "follow_up", "run_ads", "spend"):
            for field in ("amount", "currency", "count", "record"):
                for name, value in values.items():
                    self.fresh()
                    e = self.effect(kind)
                    target, key = e, field
                    if field in ("amount", "currency"):
                        e["amount"] = dict(self.MONEY)
                        target, key = (e, "amount") if field == "amount" and value in (self.GONE, None) else (e["amount"], field)
                    if value is self.GONE:
                        target.pop(key, None)
                    else:
                        target[key] = value
                    absent = value is self.GONE or value is None
                    allowed = (field == "amount" and absent and kind != "spend"
                               or field == "count" and absent and kind not in ("send", "follow_up")
                               or field == "record" and value == "text")
                    with self.subTest(kind=kind, field=field, value=name):
                        kept = runs.reported({"effects": [e]})
                        bad = any(map(runs.fault, kept))
                        self.assertEqual(bad, not allowed)
                        unclear += bad
                        if not allowed and name != "negative":
                            self.assertEqual(self.later(kept, bad), ["not_proven", "not_proven"])
                            self.assertEqual(self.later(kept, bad, settled=True), ["passed", "passed"])
                            continue
                        self.fresh()
                        receipt, _ = self.report(e)
                        self.assertEqual(receipt.get("unsettled", False), not allowed)
                        if allowed:
                            continue
                        self.assertEqual(receipt["verdict"], "failed")
                        self.clean_is("not_proven", name)
                        self.settled(receipt["run"], [])
                        self.clean_is("passed", name)
        self.assertGreater(unclear, 150)

    def later(self, effects, bad, settled=False):
        """The verdicts on a clean send and a clean spend after a run that reported these effects, without the commands."""
        tr, data = track.load(self.planted[0])
        step, file = track.step_of(tr, "tactics"), self.planted[0]
        other = dict(self.planted[1], effects=effects, unsettled=bad)
        if settled:
            other["settled"] = {"by": "Sam Okafor", "day": "2027-01-02", "effects": [], "checks": []}
        (file.parent / "receipts" / (other["run"] + ".json")).write_text(json.dumps(other), encoding="utf-8")
        verdicts = []
        for kind in ("send", "spend"):
            current = dict(self.planted[1], run="current", unsettled=False, effects=[])
            checks = runs.effect_checks(file, data, step, current, [self.effect(kind)], datetime.date(2027, 1, 2), tr["limits"]["file"])
            outcomes = {c["outcome"] for c in checks}
            verdicts.append("failed" if "failed" in outcomes else "not_proven" if "not_run" in outcomes else "passed")
        return verdicts

    def unsettled_one(self, effect, **sheet):
        self.fresh(**sheet)
        receipt, _ = self.report(effect)
        self.assertEqual((receipt["verdict"], receipt["unsettled"]), ("failed", True))
        self.assertEqual(receipt["effects"], [effect])
        self.clean_is("not_proven", effect)

    def test_a_publication_with_count_0(self):
        self.unsettled_one({"kind": "publish", "what": "page", "count": 0, "record": "log"})

    def test_a_negative_publication_cost(self):
        self.unsettled_one({"kind": "publish", "what": "paid post", "amount": {"amount": -80, "currency": "GBP"}, "record": "inv"})

    def test_an_unresolved_count_with_no_daily_maximum(self):
        self.unsettled_one({"kind": "send", "what": "mail", "count": "80", "record": "log"}, per_day=None)

    def test_four_sends_and_one_unclear_effect_settled_then_three_more_fail_under_five(self):
        self.fresh(per_day=5)
        sends = [self.effect() for _ in range(4)]
        receipt, _ = self.report(*sends, {"kind": "publish", "what": "page", "count": 0, "record": "log"})
        after = self.settled(receipt["run"], sends)
        self.assertEqual((after["verdict"], after["effects"], after["settled"]["effects"]), ("failed", receipt["effects"], sends))
        self.assertEqual((after["settled"]["by"], after["settled"]["day"]), ("Sam Okafor", "2027-01-02"))
        three, bad = self.report(dict(self.effect(), count=3))
        self.assertEqual((three["verdict"], bad), ("failed", {"effect:per_day"}))

    def test_only_the_owner_settles_once_what_is_unsettled_with_valid_effects(self):
        self.fresh()
        good, _ = self.report(self.effect())
        bad, _ = self.report({"kind": "send", "what": "mail", "record": "log"})
        for run, effects, by, why in ((bad["run"], [], "helper", "only Sam Okafor"), (good["run"], [], "Sam Okafor", "nothing to settle"),
                                      (bad["run"], [{"kind": "send", "what": "mail", "record": "log"}], "Sam Okafor", "effect 1"),
                                      (bad["run"], {"effects": []}, "Sam Okafor", "a list")):
            with self.subTest(why):
                code, text = self.settle(run, effects, by)
                self.assertEqual(code, 1)
                self.assertIn(why, text)
        after = self.settled(bad["run"], [dict(self.effect(), count=99)])
        self.assertIn(("effect:per_day", "failed"), {(c["rule"], c["outcome"]) for c in after["settled"]["checks"]})
        self.assertEqual((after["verdict"], after["checks"]), ("failed", bad["checks"]))
        self.assertIn("already settled", self.settle(bad["run"], [])[1])

    def test_a_run_never_finished_counts_only_if_it_was_allowed_to_act(self):
        self.fresh()
        self.start(self.file, "price")
        self.assertEqual(self.report(self.effect())[0]["verdict"], "passed")
        cut_off = self.start_on("2027-01-01")
        self.assertIn("never finished", self.ok("status", self.file))
        self.assertIn(cut_off, self.ok("status", self.file))
        self.clean_is("not_proven", "open")
        self.assertEqual(self.settled(cut_off, [])["verdict"], "not_proven")
        self.clean_is("passed", "settled")
        self.assertNotIn("never finished", self.ok("status", self.file))
        self.assertEqual(self.run_cli("finish", cut_off, self.json_file(self.same_output(self.file)), self.file)[0], 1)

    def start_on(self, day):
        return json.loads(self.ok("start", "tactics", self.file, "--agent", "helper", "--model", "m", "--json", today=day))["run"]

    def effects_only(self, run, effect):
        """What two runs open at once can both report: effects, and no answer the other one was handed."""
        _, text = self.run_cli("finish", run, self.json_file({"effects": [effect]}), self.file, "--json")
        receipt = json.loads(text)
        return receipt["verdict"], {c["rule"] for c in receipt["checks"] if c["outcome"] != "passed"}

    def test_two_runs_open_on_one_day_both_pass_inside_the_limits_and_are_added_up(self):
        spend = lambda amount, ref: {"kind": "spend", "what": "ads", "amount": {"amount": amount, "currency": "GBP"}, "record": ref}
        send = lambda count, ref: {"kind": "send", "what": ref, "count": count, "record": ref}
        for name, one, two, over in (("inside, sends", send(2, "a"), send(3, "b"), None), ("inside, money", spend(40, "a"), spend(60, "b"), None),
                                     ("daily maximum", send(3, "a"), send(3, "b"), "effect:per_day"),
                                     ("money cap", spend(60, "a"), spend(60, "b"), "effect:money_cap")):
            with self.subTest(name):
                self.fresh(per_day=5, cap=100)
                first, second = self.start_on("2027-01-02"), self.start_on("2027-01-02")
                status = self.ok("status", self.file)
                self.assertIn("in progress", status)
                self.assertNotIn("never finished", status)
                self.assertEqual(self.effects_only(first, one), ("passed", set()))
                self.assertEqual(self.effects_only(second, two), ("failed", {over}) if over else ("passed", set()))

    def test_a_run_left_open_since_yesterday_stops_proof_until_it_is_finished_or_settled(self):
        for name in ("finished", "settled"):
            with self.subTest(name):
                self.fresh()
                old = self.start_on("2027-01-01")
                self.clean_is("not_proven", name)
                if name == "finished":
                    # only the answers it was handed have moved on since, as the owner saved them again; its effects are counted
                    rows = self.same_output(self.file)["answers"]["tactics.pieces"]["value"]
                    self.ok("answer", self.json_file({"tactics.pieces": {"value": rows}}), self.file, "--by", load(self.file)["owner"])
                    self.assertEqual(self.effects_only(old, self.effect())[1], {"inputs:unchanged"})
                else:
                    self.settled(old, [])
                self.clean_is("passed", name)
        self.fresh()
        dead = self.start_on("2027-01-02")
        self.assertEqual(self.settled(dead, [])["verdict"], "not_proven")

    def end(self, run):
        return json.loads(self.ok("end", run, self.file, "--reason", "time was up", "--json"))

    def test_an_acting_run_that_is_ended_is_unsettled_at_once(self):
        self.fresh()
        run = self.start_on("2027-01-02")
        receipt = self.end(run)
        self.assertEqual((receipt["verdict"], receipt["unsettled"], receipt["checks"][0]["why"]), ("not_proven", True, "time was up"))
        self.clean_is("not_proven", "ended")
        code, text = self.run_cli("finish", run, self.json_file({"effects": [self.effect()]}), self.file)
        self.assertEqual((code, "closed as not proven" in text, "other effects" in text), (1, True, True))
        self.assertIn("ended without a result", self.ok("status", self.file))
        self.assertEqual(self.settled(run, [])["verdict"], "not_proven")
        self.clean_is("passed", "settled")

    def test_a_draft_run_that_is_ended_is_simply_closed(self):
        self.fresh()
        run = json.loads(self.ok("start", "price", self.file, "--agent", "helper", "--model", "m", "--json"))["run"]
        receipt = self.end(run)
        self.assertEqual((receipt["verdict"], receipt.get("unsettled", False)), ("not_proven", False))
        self.clean_is("passed", "draft")
        self.assertEqual(self.run_cli("finish", run, self.json_file({}), self.file)[0], 1)
        self.refused("closed as not proven", "end", run, self.file, "--reason", "again")

    def waiting(self, today="2027-01-02"):
        return json.loads(self.ok("status", self.file, "--json", today=today))["unsettled"]

    def test_a_receipt_with_an_old_marker_is_unclear_by_what_it_holds(self):
        self.fresh(per_day=5)
        receipt, _ = self.report(self.effect())
        path = self.file.parent / "receipts" / (receipt["run"] + ".json")
        receipt["effects"] = [{"kind": "send", "what": "mail", "record": "log", "unresolved": ["count"]}]
        receipt["verdict"] = "failed"
        receipt.pop("unsettled", None)
        path.write_text(json.dumps(receipt), encoding="utf-8")
        self.assertEqual(self.waiting(), [receipt["run"]])
        five, bad = self.report(dict(self.effect(), count=5))
        self.assertEqual((five["verdict"], bad), ("not_proven", {"effect:settled"}))
        shutil.rmtree(path.parent)
        path.parent.mkdir()
        path.write_text(json.dumps(receipt), encoding="utf-8")
        self.settled(receipt["run"], [dict(self.effect(), count=2)])
        self.assertEqual(self.report(dict(self.effect(), count=3))[0]["verdict"], "passed")
        self.assertEqual(self.report(self.effect())[1], {"effect:per_day"})

    def draft_only(self, reason):
        """A business and a day on which authority() says draft only, for this reason."""
        self.fresh()
        step, day = "tactics", "2027-01-02"
        if reason == "no sheet needed":
            step = "price"
        elif reason == "no action allowed":
            self.sheet(self.file)
        elif reason == "skill not named":
            self.sheet(self.file, "send", skill="brief-and-scope")
        elif reason == "time ended by the sheet":
            day = "2027-05-01"
        elif reason == "time ended by the strategy":
            day = "2027-03-15"
        else:
            data = load(self.file)
            data["sheet"] = None
            self.file.write_text(json.dumps(data), encoding="utf-8")
        said = json.loads(self.ok("pack", step, self.file, "--json", today=day))["authority"]
        self.assertTrue(said.startswith("Draft only"), (reason, said))
        return step, day

    def test_a_run_that_was_draft_only_at_its_start_never_waits_for_the_owner(self):
        start = ("--agent", "helper", "--model", "m", "--json")
        for reason in ("no sheet", "time ended by the sheet", "skill not named"):  # these do not start at all
            with self.subTest(reason):
                step, day = self.draft_only(reason)
                self.assertEqual(self.run_cli("start", step, self.file, *start, today=day)[0], 1)
                self.assertEqual(self.waiting("2027-06-01"), [])
        for reason in ("no sheet needed", "time ended by the strategy", "no action allowed"):
            for ended in (True, False):
                with self.subTest(reason, ended=ended):
                    step, day = self.draft_only(reason)
                    receipt = json.loads(self.ok("start", step, self.file, *start, today=day))
                    if ended:
                        closed = json.loads(self.ok("end", receipt["run"], self.file, "--reason", "stopped", "--json", today=day))
                        self.assertNotIn("unsettled", closed)
                    self.assertEqual(self.waiting("2027-06-01"), [])
                    self.assertNotIn("in progress", self.ok("status", self.file, today=day))

    def test_a_run_that_was_draft_only_at_its_start_may_not_act_at_its_finish(self):
        for reason in ("time ended by the strategy", "no action allowed"):
            with self.subTest(reason):
                step, day = self.draft_only(reason)
                run = self.start_on(day)
                self.sheet(self.file, "send")
                _, text = self.run_cli("finish", run, self.json_file({"effects": [self.effect()]}), self.file, "--json", today="2027-01-02")
                checks = {(c["rule"], c["outcome"]) for c in json.loads(text)["checks"]}
                self.assertIn(("effect:may_act", "failed"), checks)

    def test_a_run_that_may_act_and_leaves_effects_out_is_unclear(self):
        self.fresh()
        self.assertIn("Always give effects", json.loads(self.ok("pack", "tactics", self.file, "--json"))["how"])
        run = self.start_on("2027-01-02")
        code, text = self.run_cli("finish", run, self.json_file({}), self.file)
        self.assertEqual(code, 1, text)
        self.assertIn("it has no effects field. Always give it; an empty list means nothing was done", text)
        held = load(self.file.parent / "receipts" / (run + ".json"))
        self.assertEqual((held["verdict"], held["effects"], self.waiting()), ("failed", [{}], [run]))
        self.settled(run, [])
        self.assertEqual(self.waiting(), [])

    def test_a_draft_only_run_may_leave_effects_out(self):
        step, day = self.draft_only("no action allowed")
        self.assertNotIn("Always give effects", json.loads(self.ok("pack", step, self.file, "--json", today=day))["how"])
        run = self.start_on(day)
        _, text = self.run_cli("finish", run, self.json_file({}), self.file, "--json", today=day)
        held = json.loads(text)
        self.assertEqual((held["effects"], [c for c in held["checks"] if c["rule"].startswith("effect:")]), ([], []))
        self.assertEqual(self.waiting("2027-06-01"), [])

    def test_a_second_report_for_one_run_is_refused_and_changes_nothing(self):
        self.fresh()
        receipt, _ = self.report(self.effect())
        path = self.file.parent / "receipts" / (receipt["run"] + ".json")
        before = path.read_bytes()
        for effects, other in ((receipt["effects"], False), ([self.effect()], True)):
            output = dict(self.same_output(self.file), effects=effects)
            code, text = self.run_cli("finish", receipt["run"], self.json_file(output), self.file)
            self.assertEqual((code, "other effects" in text, path.read_bytes()), (1, other, before))

    def test_settling_with_nothing_counts_everything_again_from_there(self):
        self.fresh(per_day=2)
        receipt, _ = self.report({"kind": "send", "what": "mail", "count": 2, "record": " "})
        self.assertEqual(self.settled(receipt["run"], [])["settled"]["effects"], [])
        self.assertEqual(self.report(dict(self.effect(), count=2))[0]["verdict"], "passed")


class Format4(Case):
    def empty(self):
        file = self.tmp / "answers.json"
        self.ok("init", file, "--business", "X", "--owner", "Sam", "--path", "A")
        return file

    def test_a_step_that_needs_no_sheet_starts_without_one_and_the_others_do_not(self):
        file = self.empty()
        self.assertEqual({s["id"] for s in self.track["steps"] if s["needs_sheet"]}, {"tactics"})
        pack = json.loads(self.ok("start", "buyer", file, "--agent", "helper", "--model", "m", "--json"))
        self.assertEqual(pack["limits"], {})
        self.assertNotIn("may", json.loads(self.ok("pack", "price", self.business("path-c"), "--json"))["limits"])
        sheetless = self.business()
        data = load(sheetless)
        data["sheet"] = None
        sheetless.write_text(json.dumps(data), encoding="utf-8")
        self.refused("no start sheet", "start", "tactics", sheetless, "--agent", "helper", "--model", "m")

    def test_a_step_that_needs_no_sheet_may_send_publish_and_spend_nothing(self):
        for kind in ("send", "publish", "spend"):
            with self.subTest(kind):
                file = self.business()
                run = json.loads(self.ok("start", "price", file, "--agent", "helper", "--model", "m", "--json"))["run"]
                output = {"effects": [{"kind": kind, "what": "x", "record": "log"}]}
                code, text = self.run_cli("finish", run, self.json_file(output), file, "--json")
                checks = {c["rule"]: c["outcome"] for c in json.loads(text)["checks"]}
                self.assertEqual((code, checks["effect:allowed"]), (1, "failed"))
                shutil.rmtree(file.parent)

    def test_a_limit_on_money_is_money_and_only_on_money(self):
        def changed(step, rule=None, question=None):
            other = copy.deepcopy(self.track)
            found = next(s for s in other["steps"] if s["id"] == step)
            if rule:
                found["rules"].append(dict(rule, id="x", say="s"))
            if question:
                next(q for q in found["questions"] if q["id"] == question[0])["limits"] = {"min": question[1]}
            return other

        gbp = {"amount": 1, "currency": "GBP"}
        track.check_bounds(changed("strategy", {"kind": "sum_min", "q": "strategy.channels", "column": "cap", "min": gbp}))
        track.check_bounds(changed("price", question=("price.amount", gbp)))
        for bad, why in (
                (changed("strategy", {"kind": "sum_min", "q": "strategy.channels", "column": "cap", "min": 1}), "bare number"),
                (changed("scoreboard", {"kind": "sum_max", "q": "@records", "column": "amount", "max": 1}), "bare number"),
                (changed("price", question=("price.amount", 0)), "bare number"),
                (changed("strategy", question=("strategy.capacity", gbp)), "not money"),
                (changed("strategy", {"kind": "sum_max", "q": "strategy.capacity", "max": gbp}), "not money"),
                (changed("strategy", {"kind": "sum_max", "q": "strategy.channels", "column": "cap", "max_q": "strategy.capacity"}), "only against money"),
                (changed("strategy", {"kind": "sum_max", "q": "strategy.capacity"}), "give one of")):
            with self.subTest(why), self.assertRaisesRegex(rules.Refused, why):
                track.check_bounds(bad)
        question = {"type": "money", "limits": {"min": {"amount": 100, "currency": "GBP"}}}
        rules.check_value(question, {"amount": 100, "currency": "GBP"}, self.track["limits"], "q")
        for value in ({"amount": 99, "currency": "GBP"}, {"amount": 500, "currency": "EUR"}):
            with self.assertRaisesRegex(rules.Refused, "lowest value"):
                rules.check_value(question, value, self.track["limits"], "q")

    def test_the_track_says_which_events_come_from_the_clock(self):
        clock = {e["id"]: {k: v for k, v in e.items() if k != "id"} for e in self.track["events"] if len(e) > 1}
        self.assertEqual(clock, {"new_day": {"every": "day"}, "new_week": {"every": "week"}, "sheet_expires_7d": {"days_before_sheet_ends": 7}})
        for events, why in (([{"id": "a", "every": "day", "days_before_sheet_ends": 1}], "not both"), ([{"id": "a", "days_before_sheet_ends": -1}], "0 or more"),
                            ([], "unknown event")):
            with self.assertRaisesRegex(rules.Refused, why):
                track.check_events(dict(self.track, events=events))

    def test_money_received_on_the_sales_track_has_its_payment_record(self):
        file = self.business()
        self.ok("check", "scoreboard", file)
        data = load(file)
        for record in next(iter(data["audiences"].values()))["records"]:
            record.pop("proof", None)
        file.write_text(json.dumps(data), encoding="utf-8")
        self.refused("failed   scoreboard.r9", "check", "scoreboard", file)
        proof = {"seen_in": "bank", "reference": "statement line 4", "day": "2027-01-02"}
        paid = next(r for r in next(iter(data["audiences"].values()))["records"] if r["stage"] == "paid")
        for bad, why in (("the bank shows it", "expected object"), (dict(proof, seen_in="a friend"), "is not one of"), (dict(proof, reference=" "), "names its reference"),
                         (dict(proof, day="last week"), "is not a day"), ({"seen_in": "bank", "reference": "x"}, "day is missing")):
            with self.subTest(why):
                paid["proof"] = bad
                file.write_text(json.dumps(data), encoding="utf-8")
                self.refused(why, "status", file)
        for place in ("bank", "payment_provider", "accounts"):
            paid["proof"] = dict(proof, seen_in=place)
            file.write_text(json.dumps(data), encoding="utf-8")
            self.ok("check", "scoreboard", file)

    def test_status_gives_open_records_longest_wait_first_and_money_by_stage(self):
        file = self.business()
        data = load(file)
        record = {"amount": 100, "currency": "GBP", "stage": "talking", "next_move": "them", "next_step": "call", "next_step_by": "2027-01-09"}
        next(iter(data["audiences"].values()))["records"] = [
            dict(record, id="new", who="New", since="2027-01-02"), dict(record, id="old", who="Old", since="2026-12-01", next_move="us"),
            dict(record, id="done", who="Done", since="2026-12-30", stage="paid", amount=250)]
        file.write_text(json.dumps(data), encoding="utf-8")
        out = json.loads(self.ok("status", file, "--json"))
        self.assertEqual([r["who"] for r in out["open_records"]], ["Old", "New"])
        stages = next(iter(out["by_stage"].values()))
        self.assertEqual((stages["talking"], stages["paid"], stages["no"]), ({"GBP": 200}, {"GBP": 250}, {}))
        text = self.ok("status", file)
        self.assertIn("To contact next, waiting longest first:\n  since 2026-12-01  Old", text)
        self.assertNotIn("New: call", text)
        self.assertEqual((out["longest_wait"]["who"], out["longest_wait"]["days"], out["round"]), ("Old", 32, None))
        self.assertEqual(next(iter(out["counted_7_days"].values())), {"GBP": 250})
        later = json.loads(self.ok("status", file, "--json", today="2027-01-09"))
        self.assertEqual(next(iter(later["counted_7_days"].values())), {})


class Needs(Case):
    def test_an_out_of_date_step_is_not_started_or_confirmed_while_a_step_it_needs_is_not(self):
        # scoreboard is all business answers, tactics is the buyer's own: the rule is the same
        for step, need, events in (("scoreboard", "tactics", ("price_changed", "new_week")), ("tactics", "strategy", ("sheet_expires_7d", "complaint"))):
            with self.subTest(step):
                shutil.rmtree(self.tmp / "path-a", ignore_errors=True)
                file = self.business()
                for event in events:
                    self.ok("event", event, file)
                self.assertEqual(self.states(file)[step], "out_of_date")
                self.assertNotEqual(self.states(file)[need], "confirmed")
                self.refused("%s needs %s" % (step, need), "start", step, file, "--agent", "helper", "--model", "m")
                self.refused("confirm %s first" % need, "confirm", step, file, "--by", "Sam Okafor")


class SkillFiles(Case):
    """The whole text of each step's skill in one file per track, for where recipes/ is not there."""

    def copy(self, *folders):
        for folder in folders:
            shutil.copytree(ROOT / folder, self.tmp / "repo" / folder)
        return self.tmp / "repo/playbooks/gtm/TRACK/track.py"

    def command(self, script, *args):
        done = subprocess.run([sys.executable, "-I", "-B", str(script), *[str(a) for a in args], "--today", DAY.isoformat()], cwd=self.tmp, capture_output=True, text=True)
        return done.returncode, done.stdout + done.stderr

    def test_the_skill_files_are_what_the_recipes_and_forms_give_today(self):
        self.ok("skill-files", "--check")
        for name, holds in (("sales", "gtm-growth"), ("raise", "raise")):
            held = load(TRACK / ("skills/%s.json" % name))
            steps = track.load_track(None if name == "sales" else name)["steps"]
            self.assertEqual((held["track"], [x["id"] for x in held["steps"]]), (holds, [s["id"] for s in steps]))
        script = self.copy("playbooks/gtm", "recipes")
        self.assertEqual(self.command(script, "skill-files", "--check")[0], 0)
        for changed in ("recipes/copywriting/RECIPE.md", "playbooks/gtm/FORMS/CUSTOMER_JOURNEY_MAP.md"):
            with self.subTest(changed):
                file = self.tmp / "repo" / changed
                was = file.read_bytes()
                at = was.index(b"e", was.index(b"## Steps" if "RECIPE" in changed else b"## Quick version") + 200)
                file.write_bytes(was[:at] + b"E" + was[at + 1:])
                code, text = self.command(script, "skill-files", "--check")
                self.assertEqual(code, 1, text)
                self.assertIn("out of date: skills/", text)
                file.write_bytes(was)
        self.assertEqual(self.command(script, "skill-files", "--check")[0], 0)

    def test_the_release_zip_alone_runs_both_tracks(self):
        sys.path.insert(0, str(ROOT / "scripts"))
        import package_release
        inventory = load(ROOT / "releases.json")
        pkg = next(p for p in inventory["packages"] if p["id"] == "gtm")
        registered = next(p for p in load(ROOT / "packages.json")["packages"] if p["id"] == "gtm")
        recipes, errors = package_release.package_recipes(ROOT, pkg, registered)
        self.assertEqual(errors, [])
        added = package_release.release_files(ROOT, pkg, inventory["repository"], "0" * 40, recipes=recipes)
        with zipfile.ZipFile(package_release.build(ROOT, pkg, self.tmp / "dist", added)) as built:
            built.extractall(self.tmp / "unpacked")
        unpacked = next(p.parent for p in (self.tmp / "unpacked").rglob("TRACK/track.py"))
        self.assertFalse((unpacked.parents[2] / "recipes").exists())
        script = unpacked / "track.py"

        # the README's walk-through, from the unpacked files only
        run = None
        lines = (unpacked / "README.md").read_text(encoding="utf-8").split("\n## A run\n", 1)[1].split("\n```\n", 2)[1].splitlines()
        for line in lines[1:]:
            with self.subTest(line):
                words = [word.replace("$TRACK", str(unpacked)) for word in shlex.split(line)]
                if words[0] == "cp":
                    shutil.copy(words[1], self.tmp / words[2])
                elif words[0] == "echo":
                    (self.tmp / words[3]).write_text(words[1], encoding="utf-8")
                else:
                    code, text = self.command(*[run if word == "RUN" else self.last_number() if word == "N" else word for word in words[2:]])
                    self.assertEqual(code, 0, text)
                    if "start" in words:
                        run = text.split()[1]
        receipt = load(self.tmp / "receipts" / (run + ".json"))
        self.assertEqual(receipt["files"], [])
        self.assertEqual(receipt["skill"]["sha256"], runs.skill_bundle(self.track, self.track["steps"][0])["sha256"])

        # the Raise track: start, finish and verify its first step
        example = unpacked / "examples/raise"
        old = next(load(p) for p in sorted((example / "receipts").glob("*.json")) if not p.name.endswith(".output.json") and load(p)["step"]["id"] == "round")
        code, text = self.command(script, "init", "round.json", "--track", "raise", "--business", "Harbour Loaf", "--owner", "Ada")
        self.assertEqual(code, 0, text)
        code, text = self.command(script, "start", "round", "round.json", "--agent", "helper", "--model", "m", "--json")
        self.assertEqual(code, 0, text)
        run = json.loads(text)["run"]
        shutil.copy(example / old["result"]["path"], self.tmp / "output.json")
        self.command(script, "finish", run, "output.json", "round.json")
        code, text = self.command(script, "verify", run, "round.json")
        self.assertEqual(code, 0, text)

        # a text that does not match its fingerprint is not handed over
        held = unpacked / "skills/sales.json"
        held.write_bytes(held.read_bytes().replace(b"Time kills deals", b"Time kills dealz", 1))
        code, text = self.command(script, "skill", "buyer")
        self.assertEqual(code, 1, text)
        self.assertIn("does not match its fingerprint", text)
        held.unlink()
        self.assertIn("no text for the step buyer", self.command(script, "skill", "buyer")[1])

    def test_the_pack_of_every_step_is_under_the_limit(self):
        for example, name in (("path-a", None), ("path-c", None), ("raise", "raise")):
            file = self.business(example)
            held, data = track.load(file)
            self.assertEqual(held["limits"]["pack"], 65536)
            for audience in data["audiences"]:
                for step in held["steps"]:
                    with self.subTest(example=example, step=step["id"]):
                        self.assertLess(runs.build_pack(held, data, audience, step, DAY)["bytes"], 65536)
                        tight = dict(held, limits=dict(held["limits"], pack=1000))
                        with self.assertRaisesRegex(rules.Refused, "the limit is 1000"):
                            runs.build_pack(tight, data, audience, step, DAY)


class OneLine(Case):
    """One incomplete channel, ad, journey stage or name is left out and named; the rest goes on."""

    def change(self, file, qid, edit):
        data = load(file)
        box = data["answers"] if qid in data["answers"] else next(iter(data["audiences"].values()))["answers"]
        value = [{"id": r["id"], "cells": dict(r["cells"])} for r in box[qid]["value"]]
        edit(value)
        self.ok("answer", self.json_file({qid: {"value": value}}), file, "--by", "Sam Okafor")

    def test_one_channel_ad_stage_or_name_holds_itself_only(self):
        for qid, drop, step in (("strategy.channels", "stop", "strategy"), ("tactics.pieces", "claim", "tactics"),
                                ("journey.map", "feel", "journey"), ("buyer.approach", "known", "buyer")):
            with self.subTest(qid):
                shutil.rmtree(self.tmp / "path-a", True)
                file = self.business()

                def copy_without(rows):
                    cells = {k: v for k, v in rows[-1]["cells"].items() if k != drop}
                    for name in ("channel", "name", "stage"):
                        if name in cells and qid != "journey.map":
                            cells[name] = "the new one" if qid != "strategy.channels" else cells[name]
                    if qid == "journey.map":
                        rows[-1]["cells"].pop(drop)
                    else:
                        rows.append({"id": "extra", "cells": cells})

                self.change(file, qid, copy_without)
                out = self.ok("status", file)
                self.assertIn("  %s: " % step, out)
                self.assertIn("is left out.", out)
                self.ok("confirm", step, file, "--by", "Sam Okafor")
                for each in self.track["steps"]:
                    if self.states(file)[each["id"]] != "confirmed":
                        self.ok("confirm", each["id"], file, "--by", "Sam Okafor")
                self.assertEqual(set(self.states(file).values()), {"confirmed"})

    def test_the_lines_each_rule_names(self):
        for vector in load(TRACK / "vectors/lines.json"):
            with self.subTest(vector["name"]):
                self.assertEqual(rules.faulty(vector["rule"], vector["answers"]), vector["lines"])


class Records(Case):
    """Records by command. Nobody edits the file."""

    def sales(self):
        file = self.tmp / "answers.json"
        self.ok("init", file, "--business", "X", "--owner", "Sam", "--path", "A")
        return file

    def record(self, *args):
        return self.ok("record", *args)

    def held(self, file):
        return next(iter(load(file)["audiences"].values()))["records"]

    def test_add_change_withdraw_and_who_is_next(self):
        file = self.sales()
        self.assertIn("Contact next: nobody yet; add the first deal: python3 -I TRACK/track.py record add", self.ok("status", file))
        out = self.record("add", file, "--who", "Acme", "--stage", "offered", "--amount", "GBP 1,200.50", "--next", "call", "--by", "helper")
        self.assertIn("Added Acme: Offer sent, GBP 1,200.50.", out)
        self.assertEqual(out.strip().splitlines()[-1], "Contact next: Acme, call (waiting for us since 2027-01-02).")
        out = self.record("add", file, "--who", "Birch", "--stage", "asked", "--move", "them", "--on", "2027-01-09", "--by", "Sam")
        self.assertIn("Contact next: Acme", out)
        out = self.ok("record", "change", "acme", file, "--move", "them", "--why", "sent", "--by", "Sam", today="2027-01-03")
        self.assertEqual(out.strip().splitlines()[-1], "Contact next: nobody is waiting for us; the next move is Birch's, due 2027-01-09.")
        first, second = self.held(file)[0]["versions"]
        self.assertEqual((first["by"], first["why"], first["value"]["next_move"], second["by"], second["why"], second["value"]["next_move"]),
                         ("helper", "added", "us", "Sam", "sent", "them"))
        self.assertEqual(self.held(file)[0]["since"], "2027-01-02")  # the stage did not change
        self.record("change", "r1", file, "--stage", "paid", "--proof", "bank", "line 3", "2027-01-02", "--why", "arrived", "--by", "Sam")
        paid = self.held(file)[0]
        self.assertEqual((paid["next_step"], paid["next_step_by"], paid["proof"]["reference"]), ("", None, "line 3"))
        self.assertEqual(json.loads(self.ok("status", file, "--json"))["counted"]["main"], {"GBP": 120050})
        out = self.record("withdraw", "r1", file, "--why", "entered twice", "--by", "Sam")
        self.assertIn("withdrawn. It counts nowhere", out)
        status = json.loads(self.ok("status", file, "--json"))
        self.assertEqual((status["counted"]["main"], status["by_stage"]["main"]["paid"], status["by_stage"]["main"]["no"]), ({}, {}, {}))
        self.assertNotIn("Acme", self.record("list", file))
        self.assertIn("(withdrawn)", self.record("list", file, "--all"))
        self.assertEqual(len(self.held(file)[0]["versions"]), 4)

    def test_only_the_owner_or_whoever_added_it_withdraws(self):
        file = self.sales()
        self.record("add", file, "--who", "Acme", "--stage", "asked", "--by", "Sam")
        self.record("add", file, "--who", "Birch", "--stage", "asked", "--by", "helper")
        self.record("change", "Acme", file, "--next", "call", "--why", "x", "--by", "helper")
        self.refused("only Sam, or whoever added it", "record", "withdraw", "Acme", file, "--why", "x", "--by", "helper")
        self.refused("only Sam, or whoever added it", "record", "withdraw", "Birch", file, "--why", "x", "--by", "other")
        self.record("withdraw", "Birch", file, "--why", "x", "--by", "helper")
        self.refused("is withdrawn and is not changed", "record", "change", "r2", file, "--next", "n", "--why", "x", "--by", "Sam")

    def test_a_refusal_says_what_is_missing_and_shows_the_command(self):
        file = self.sales()
        self.record("add", file, "--who", "Acme", "--stage", "asked", "--by", "Sam")
        was = file.read_bytes()
        add = ("record", "add", file, "--who", "B", "--stage", "asked", "--by", "Sam")
        for part, args in (("say who it is", ("record", "add", file, "--stage", "asked", "--by", "Sam")),
                           ('as in "GBP 80000"', add + ("--amount", "80000")),
                           ("--on is a day as YYYY-MM-DD", add + ("--on", "Friday")),
                           ("--move is us or them", add + ("--move", "me")),
                           ("Money received needs proof", ("record", "change", "Acme", file, "--stage", "paid", "--why", "x", "--by", "Sam")),
                           ("say why", ("record", "withdraw", "Acme", file)),
                           ("say what changes", ("record", "change", "Acme", file, "--stage", "asked", "--why", "x", "--by", "Sam")),
                           ("no record is called Nobody", ("record", "change", "Nobody", file, "--why", "x", "--by", "Sam"))):
            with self.subTest(part):
                code, text = self.run_cli(*args)
                self.assertEqual(code, 1, text)
                self.assertIn(part, text)
                self.assertIn("python3 -I TRACK/track.py record ", text)
                self.assertEqual(file.read_bytes(), was)

    def test_one_normal_day_in_selling_is_six_lines_and_no_confirmation(self):
        file = self.business()
        confirmed = self.states(file)
        self.keyboard()
        self.ok("me", "Sam Okafor", file)  # said once, not every day
        day = [("add", "--who", "Ferry Lodge"),
               ("change", "Ferry Lodge", "--stage", "talking"),
               ("change", "Ferry Lodge", "--stage", "offered", "--amount", "GBP 1800"),
               ("change", "Ferry Lodge", "--stage", "friendly_yes"),
               ("change", "Ferry Lodge", "--proof", "bank", "line 7"),
               ("change", "Ferry Lodge", "--amount", "GBP 180")]
        for verb, *rest in day:
            out = self.record(verb, *rest, "--file", file)
            self.assertIn("Contact next:", out)
        record = self.held(file)[-1]
        self.assertEqual((record["stage"], record["amount"], record["proof"]["day"]), ("paid", 18000, "2027-01-02"))
        self.assertEqual(self.states(file), confirmed)

    def test_a_saved_name_is_not_taken_without_a_terminal_or_in_an_agents_session(self):
        file = self.business()
        self.ok("me", "Sam Okafor", file)
        out = self.record("add", "--who", "Ferry Lodge", "--file", file)
        self.assertIn("The saved name Sam Okafor was not taken: nobody is typing at a terminal.", out)
        self.assertEqual(self.held(file)[-1]["versions"][0]["by"], "not named")
        self.keyboard()
        for marker in ("CLAUDECODE", "CODEX_SANDBOX"):
            with self.subTest(marker), mock.patch.dict(os.environ, {marker: "1"}):
                self.refused("was not taken: %s is set" % marker, "answer", self.json_file({"price.amount": {"value": {"amount": 1, "currency": "GBP"}}}), file)

    def test_at_a_real_terminal_the_saved_name_is_taken(self):
        file = self.business()
        self.ok("me", "Sam Okafor", file)
        master, slave = os.openpty()
        self.addCleanup(os.close, master)
        done = subprocess.Popen([sys.executable, "-I", "-B", str(TRACK / "track.py"), "record", "add", "--who", "Ferry Lodge", "--file", str(file),
                                 "--today", "2027-01-02"], stdin=slave, stdout=slave, stderr=slave, env=dict(os.environ))
        os.close(slave)
        # read as it writes: a terminal holds little
        with contextlib.suppress(OSError):
            while os.read(master, 4096):
                pass
        self.assertEqual(done.wait(timeout=60), 0)
        self.assertEqual(self.held(file)[-1]["versions"][0]["by"], "Sam Okafor")

    def test_the_owner_says_once_who_types(self):
        file = self.business()
        self.keyboard()
        self.ok("me", "Sam Okafor", file)
        self.record("add", "--who", "Ferry Lodge", "--file", file)
        self.assertEqual(self.held(file)[-1]["versions"][0]["by"], "Sam Okafor")
        out = self.ok("answer", self.json_file({"price.amount": {"value": {"amount": 19000, "currency": "GBP"}}}), file)
        self.assertIn("Changed, and it counts from now:", out)
        self.assertIn("Other wordings of the price aren't found.", out)
        self.assertEqual(self.states(file)["price"], "confirmed")

    def test_progress_by_somebody_not_named_is_kept_as_not_named(self):
        file = self.business()
        out = self.record("add", "--who", "Ferry Lodge", "--file", file)
        self.assertIn("Kept as not named.", out)
        self.assertEqual(self.held(file)[-1]["versions"][0]["by"], "not named")
        self.refused("say who is doing this", "record", "withdraw", "Ferry Lodge", file, "--why", "x")

    def test_a_decision_by_somebody_not_named_waits_for_the_owner(self):
        file = self.business()
        before = file.read_text(encoding="utf-8")
        # the owner's alone: as a named agent, so somebody not named
        self.refused("Say who you are", "answer", self.json_file({"price.amount": {"value": {"amount": 1, "currency": "GBP"}}}), file)
        self.assertEqual(file.read_text(encoding="utf-8"), before)
        out = self.ok("answer", self.json_file({"buyer.problem": {"value": "It jams every Monday"}}), file)
        self.assertIn("waits for the owner", out)
        self.assertIn("Waits for your yes or no", self.ok("status", file))
        self.assertEqual(self.states(file)["buyer"], "confirmed")
        self.assertEqual([(p["q"], p["value"], p["by"]) for p in load(file)["proposals"]], [("buyer.problem", "It jams every Monday", "not named")])

    def test_rows_in_another_order_leave_a_confirmed_step_confirmed(self):
        file = self.business()
        owner = load(file)["owner"]
        held = lambda: next(iter(load(file)["audiences"].values()))["answers"]["journey.map"]
        before = held()
        turned = [{"id": r["id"], "cells": r["cells"]} for r in reversed(before["value"])]
        run = json.loads(self.ok("start", "journey", file, "--agent", "helper", "--model", "m", "--json"))["run"]
        output = {"answers": {"journey.map": {"value": turned, "evidence": before["evidence"]}}, "effects": []}
        self.ok("finish", run, self.json_file(output), file)
        self.assertEqual(held(), before)
        self.assertEqual(load(file).get("proposals", []), [])
        self.assertEqual(self.states(file)["journey"], "confirmed")
        # the owner's order counts, and stays confirmed
        self.ok("answer", self.json_file({"journey.map": {"value": turned}}), file, "--by", owner)
        after = held()
        self.assertEqual([r["id"] for r in after["value"]], [r["id"] for r in turned])
        self.assertEqual((after["status"], after["confirmed_by"]), (before["status"], before["confirmed_by"]))
        self.assertEqual(self.states(file)["journey"], "confirmed")

    def test_a_price_sent_records_the_message_and_the_price_and_proposes_the_next_step(self):
        file = self.business()
        self.record("add", "--who", "Ferry Lodge", "--file", file)
        out = self.record("change", "Ferry Lodge", "--stage", "offered", "--file", file)
        record = self.held(file)[-1]
        self.assertEqual((record["sent"]["message"], record["sent"]["quoted"]), ("m1", {"amount": 18000, "currency": "GBP"}))
        self.assertEqual((record["amount"], record["next_move"], record["next_step_by"]), (18000, "them", "2027-01-05"))
        self.assertTrue(record["next_step"])
        self.assertIn("Sent: message m1, quoting the price GBP 180.00.", out)
        self.assertIn("(the usual; --next changes it)", out)

    def test_the_short_command_and_the_line_to_paste(self):
        file = self.business()
        short = lambda *a: self.ok(*track.short(list(a) + ["--file", str(file)], file.parent))
        short("new", "Ferry Lodge")
        short("talking", "Ferry Lodge")
        self.assertEqual(self.held(file)[-1]["stage"], "talking")
        self.assertEqual(track.short(["fix", "Ferry Lodge", "--amount", "GBP 1"], file.parent), ["record", "change", "Ferry Lodge", "--amount", "GBP 1"])
        self.assertIn("Next line to paste: ", self.ok("status", file))
        self.assertTrue(os.access(TRACK / "track", os.X_OK))

    def test_the_command_a_refusal_shows_works(self):
        file = self.sales()
        _, text = self.run_cli("record", "add", file, "--who", "Acme Ltd", "--stage", "paid", "--amount", "GBP 5", "--by", "Sam")
        shown = shlex.split(text[text.index("python3"):])
        self.assertEqual(shown[:3], ["python3", "-I", "TRACK/track.py"])
        self.ok(*shown[3:])
        self.assertEqual(self.held(file)[0]["stage"], "paid")

    def test_a_record_edited_by_hand_is_refused(self):
        file = self.sales()
        self.record("add", file, "--who", "Acme", "--stage", "asked", "--by", "Sam")
        data = load(file)
        next(iter(data["audiences"].values()))["records"][0]["stage"] = "paid"
        file.write_text(json.dumps(data), encoding="utf-8")
        self.refused("differs from its newest version", "status", file)

    def test_a_no_from_one_investor_is_told_and_holds_nobody(self):
        shutil.copytree(TRACK / "examples/raise", self.tmp / "round")
        file = self.tmp / "round/answers.json"
        out = self.ok("record", "change", "Oren Pike", file, "--stage", "no", "--why", "they pass", "--by", "Robin Vale", today="2027-01-05")
        self.assertNotIn("is due again", out)
        self.assertEqual(set(self.states(file).values()), {"confirmed"})

    def test_the_pack_holds_only_what_is_in_force(self):
        file = self.tmp / "round"
        shutil.copytree(TRACK / "examples/raise", file)
        file = file / "answers.json"
        self.ok("record", "change", "Oren Pike", file, "--who", "Oren Pike-Lane", "--why", "name", "--by", "Robin Vale")
        self.ok("record", "withdraw", "Quill Street Fund", file, "--why", "mistake", "--by", "Robin Vale")
        pack = json.loads(self.ok("pack", "round", file, "--json"))
        self.assertEqual([r["who"] for r in pack["records"]], ["Tobias Fenn", "Ines Marr", "Cobb Lane Angels", "Oren Pike-Lane"])
        self.assertFalse([r for r in pack["records"] if {"versions", "erased", "withdrawn"} & set(r)])
        self.assertNotIn('"Oren Pike"', json.dumps(pack["records"]))


class Upgrade(Case):
    """A file made by the growth track of GTM 6.0.0, kept as it was in tests/fixtures/track-6.0.0, is taken over."""

    def old(self, example="path-a"):
        folder = self.tmp / example
        shutil.copytree(ROOT / "tests/fixtures/track-6.0.0" / example, folder)
        return folder / "answers.json", folder / "new.json"

    def test_both_6_0_0_examples_are_taken_over_and_brought_back_to_confirmed(self):
        for example in ("path-a", "path-c"):
            with self.subTest(example):
                old, new = self.old(example)
                was = old.read_bytes()
                self.refused("track.py upgrade answers.json NEW-FILE", "status", old)
                out = json.loads(self.ok("upgrade", old, new, "--json"))
                self.assertEqual(old.read_bytes(), was)
                self.assertEqual(out["dropped"], ["scoreboard.longest_wait", "scoreboard.money_received"])
                self.assertTrue(out["needs_proof"])
                # only money without proof holds anything; the words still missing on the journey map are told
                self.assertEqual([(r["step"], r["state"]) for r in out["open"]], [("scoreboard", "out_of_date")])
                self.assertIn("is left out. Each satisfying or weak answer has the words we give the buyer.", self.ok("status", new))
                before, data = json.loads(was.decode()), load(new)
                (name, box), = data["audiences"].items()
                kept = before["audiences"][name]
                self.assertEqual(set(box["confirmations"]), set(kept["confirmations"]))
                self.assertEqual(set(box["answers"]) | set(data["answers"]), (set(kept["answers"]) | set(before["answers"])) - set(out["dropped"]))
                self.assertEqual(self.states(new)["buyer"], "confirmed")

                rows = [{"id": r["id"], "cells": dict(r["cells"], **({} if r["cells"]["answer"] == "none" else {"we_say": "Yes, we can."}))}
                        for r in box["answers"]["journey.map"]["value"]]
                self.ok("answer", self.json_file({"journey.map": {"value": rows}}), new, "--by", data["owner"])
                for rid in out["needs_proof"]:
                    self.ok("record", "change", rid, new, "--proof", "bank", "line " + rid, "2027-01-02", "--why", "proof", "--by", data["owner"])
                for step in self.track["steps"]:
                    self.ok("confirm", step["id"], new, "--by", data["owner"])
                self.assertEqual(set(self.states(new).values()), {"confirmed"})

                receipts = [p for p in (new.parent / "receipts").glob("*.json") if not p.name.endswith(".output.json")]
                self.assertTrue(receipts)
                for receipt in receipts:
                    code, text = self.run_cli("verify", receipt.stem, new)
                    self.assertIn("since run", text, code)

    def test_what_an_agent_decided_and_nobody_confirmed_waits_after_the_upgrade(self):
        held = load(TRACK / "vectors/upgrade.json")
        for case in held["cases"]:
            with self.subTest(case["name"]):
                kept, waits = track.left_waiting(track.questions(self.track)[case["question"]], case["answer"], case["covered"], held["owner"])
                self.assertEqual(kept and kept["value"], case["stays"])
                self.assertEqual([[line, value, stale] for line, value, _, stale in waits], case["waits"])
        for case in held["covered_by"]:
            with self.subTest(case["name"]):
                self.assertEqual(sorted(map(list, track.covered_by_owner(case["data"]))), case["covered"])

    def test_an_old_file_with_unconfirmed_decisions_by_an_agent(self):
        for version in ("6.0.0", "6.1.0"):
            with self.subTest(version):
                self.unconfirmed_decisions_wait(version)

    def unconfirmed_decisions_wait(self, version):
        folder = self.tmp / version
        shutil.copytree(ROOT / "tests/fixtures" / ("track-" + version) / "path-a", folder)
        old, new = folder / "answers.json", folder / "new.json"
        data = load(old)
        (name, box), = data["audiences"].items()
        agent = {"status": "proposed", "confirmed_by": None, "given_by": {"role": "agent", "name": "helper"}}
        price = box["answers"]["strategy.max_per_order"]
        price.update(agent, value={"amount": 25000, "currency": "GBP"})
        claims = box["answers"]["offer.claims"]
        changed = dict(claims["value"][0], cells=dict(claims["value"][0]["cells"], claim="We repair within the hour"))
        added = dict(changed, id="c9", cells=dict(changed["cells"], claim="We never miss"))
        for line in (changed, added):
            line.pop("status"), line.pop("confirmed_by")
        claims.update(agent, value=[changed, added])
        # an event of the earlier track called it out of date; it waits all the same
        price["status"] = "out_of_date"
        for step in ("offer", "strategy"):
            box["confirmations"].pop(step)
        old.write_text(json.dumps(data), encoding="utf-8")
        out = self.ok("upgrade", old, new)
        self.assertIn("now wait for your yes or no", out)
        self.assertIn(", out of date)", out)
        now = load(new)
        answers = now["audiences"][name]["answers"]
        self.assertNotIn("strategy.max_per_order", answers)
        self.assertNotIn("offer.claims", answers)
        self.assertEqual(sorted((p["q"], p["line"] or "") for p in now["proposals"]), [("offer.claims", "c1"), ("offer.claims", "c9"), ("strategy.max_per_order", "")])
        for number in [p["id"] for p in now["proposals"]]:
            self.ok("confirm", "p%d" % number, new, "--by", now["owner"])
        answers = load(new)["audiences"][name]["answers"]
        self.assertEqual(answers["strategy.max_per_order"]["value"]["amount"], 25000)
        self.assertEqual([r["id"] for r in answers["offer.claims"]["value"]], ["c1", "c9"])

    def test_one_audiences_confirmation_holds_nothing_of_anothers_identical_answer(self):
        folder = self.tmp / "two"
        shutil.copytree(ROOT / "tests/fixtures/track-6.1.0/path-a", folder)
        old, new = folder / "answers.json", folder / "new.json"
        data = load(old)
        (name, box), = data["audiences"].items()
        box["answers"]["strategy.max_per_order"].update(status="proposed", confirmed_by=None)
        other = data["audiences"]["second"] = copy.deepcopy(box)
        other["records"] = []
        # both steps that hold this answer: a later step confirmed on it is a yes to it too
        for step in ("strategy", "tactics"):
            other["confirmations"].pop(step)
        old.write_text(json.dumps(data), encoding="utf-8")
        self.ok("upgrade", old, new)
        now = load(new)
        self.assertIn("strategy.max_per_order", now["audiences"][name]["answers"])
        self.assertNotIn("strategy.max_per_order", now["audiences"]["second"]["answers"])
        self.assertIn(("second", "strategy.max_per_order"), [(p["audience"], p["q"]) for p in now["proposals"]])

    def test_somebody_not_named_is_never_the_owner(self):
        self.refused("give the owner's own name", "init", self.tmp / "x.json", "--business", "X", "--owner", "Not Named", "--path", "A")
        file = self.business()
        file.write_text(file.read_text(encoding="utf-8").replace("Sam Okafor", "not named"), encoding="utf-8")
        before = file.read_text(encoding="utf-8")
        self.assertIn("Nobody counts as the owner", self.ok("status", file))
        self.refused("only not named", "confirm", "buyer", file, "--by", "not named")
        self.refused("Say who you are", "answer", self.json_file({"price.amount": {"value": {"amount": 1, "currency": "GBP"}}}), file)
        self.refused("a person types this", "owner", "Sam Okafor", file)
        self.assertEqual(file.read_text(encoding="utf-8"), before)
        self.keyboard()
        self.ok("owner", "Sam Okafor", file)
        self.ok("confirm", "buyer", file, "--by", "Sam Okafor")

    def test_unclear_settled_and_open_runs_of_6_0_0_keep_counting(self):
        old, new = self.old()
        folder = old.parent / "receipts"
        held = load(next(p for p in sorted(folder.glob("*.json")) if not p.name.endswith(".output.json") and load(p)["step"]["id"] == "tactics"))
        may = {"may": ["send"], "money_cap": None, "per_day": 20, "expires": "2027-04-02"}
        mail = {"kind": "send", "what": "mail", "count": 15, "record": "log"}
        for run, change in (("unclear", {"effects": [{"kind": "send"}], "unsettled": True, "verdict": "failed"}),
                            ("settled", {"effects": [{"kind": "send"}], "unsettled": True, "verdict": "failed",
                                         "settled": {"by": "Sam Okafor", "day": "2027-01-02", "effects": [mail], "checks": []}}),
                            ("open", {"effects": [], "verdict": "open", "result": None, "end": None})):
            (folder / (run + ".json")).write_text(json.dumps(dict(held, run=run, day="2027-01-02", limits=may, may_act=True, **change)), encoding="utf-8")
        self.ok("upgrade", old, new)
        out = json.loads(self.ok("status", new, "--json"))
        self.assertEqual(out["unsettled"], ["unclear"])
        self.assertIn("Run open (tactics) is in progress.", self.ok("status", new))
        self.assertEqual(json.loads(self.ok("status", new, "--json", today="2027-01-03"))["unsettled"], ["open", "unclear"])
        for run in ("unclear", "settled", "open"):
            self.assertIn("since run", self.run_cli("verify", run, new)[1], run)
        data, (track_now, _) = load(new), track.load(new)
        receipt = dict(held, run="now", limits=may, may_act=True, audience=next(iter(data["audiences"])))
        checks = {c["rule"]: c["outcome"] for c in runs.effect_checks(new, dict(data, sheet=dict(data["sheet"], may=["send"], per_day=20)),
                  track.step_of(track_now, "tactics"), receipt, [dict(mail, count=6, what="more")], DAY, track_now["limits"]["file"])}
        self.assertEqual((checks["effect:settled"], checks["effect:per_day"]), ("not_run", "failed"))

    def test_a_damaged_or_unfit_old_file_is_refused_and_nothing_is_written(self):
        old, new = self.old()
        good = old.read_bytes()
        data = json.loads(good.decode())
        broken_answer = copy.deepcopy(data)
        next(iter(broken_answer["audiences"].values()))["answers"]["journey.map"]["value"] = "gone"
        for name, raw, why in (("cut short", good[:len(good) // 2], "cannot read"),
                               ("no audiences", json.dumps({k: v for k, v in data.items() if k != "audiences"}).encode(), "is damaged"),
                               ("an answer of the wrong shape", json.dumps(broken_answer).encode(), "is damaged"),
                               ("another track", json.dumps(dict(data, track={"id": "x", "version": "1"})).encode(), "not an answers file of the 6.0.0")):
            with self.subTest(name):
                old.write_bytes(raw)
                self.refused(why, "upgrade", old, new)
                self.assertEqual(old.read_bytes(), raw)
                self.assertFalse(new.exists())
        old.write_bytes(good)
        self.refused("same folder", "upgrade", old, self.tmp / "elsewhere.json")
        self.refused("exists already", "upgrade", old, old)

    def published(self, *command):
        return subprocess.run(["git", "-C", str(ROOT)] + list(command), check=True, capture_output=True).stdout

    def example_files(self):
        """(version, example, bytes) of every published answers file: from the release tags, so that a new release cannot be
        forgotten, and where there is no git history from the copies kept in tests/fixtures."""
        if not (ROOT / ".git").exists():
            return [(p.parent.parent.name, p.parent.name, p.read_bytes()) for p in sorted((ROOT / "tests/fixtures").glob("track-6.[01].*/*/answers.json"))]
        tags = [t for t in self.published("tag", "-l", "gtm-v6.*").decode().split() if re.fullmatch(r"gtm-v6\.[01]\.\d+", t)]
        self.assertTrue({"gtm-v6.0.0", "gtm-v6.1.0"} <= set(tags), tags)
        return [(tag, Path(name).parent.name, self.published("show", "%s:%s" % (tag, name))) for tag in tags
                for name in self.published("ls-tree", "-r", "--name-only", tag, "playbooks/gtm/TRACK/examples").decode().split()
                if name.endswith("/answers.json")]

    def test_a_person_with_two_deals_is_forgotten_in_both_and_both_are_still_the_owners(self):
        file = self.business()
        owner = load(file)["owner"]
        for stage in ("talking", "talking"):
            self.ok("record", "add", "--who", "Lena Ash", "--stage", stage, "--amount", "GBP 100", "--by", owner, "--file", file)
        numbers = [r["id"] for r in next(iter(load(file)["audiences"].values()))["records"] if r.get("who") == "Lena Ash"]
        self.assertEqual(len(numbers), 2)
        self.ok("record", "erase", "Lena Ash", file, "--by", owner)
        for number in numbers:
            self.ok("record", "change", number, file, "--amount", "GBP 90", "--by", owner)
        held = [r for r in next(iter(load(file)["audiences"].values()))["records"] if r["id"] in numbers]
        self.assertEqual([(r["amount"], "who" in r) for r in held], [(9000, False), (9000, False)])
        self.assertNotIn("Lena Ash", file.read_text(encoding="utf-8"))

    def test_erasing_takes_what_a_mark_kept_of_the_persons_words(self):
        case = load(TRACK / "vectors/records.json")["kept_of_a_person"]
        file = self.business()
        owner = load(file)["owner"]
        buyer = lambda: next(iter(load(file)["audiences"].values()))

        def write(qid, line, column, words):
            data = load(file)
            box = data if qid in data["answers"] else buyer()
            rows = [{"id": r["id"], "cells": dict(r["cells"])} for r in box["answers"][qid]["value"]]
            next(r for r in rows if r["id"] == line)["cells"][column] = words
            self.ok("answer", self.json_file({qid: {"value": rows}}), file, "--by", owner)

        write("strategy.channels", case["channel"], "stop", case["words"])
        write("tactics.pieces", "m1", "text", case["words"])
        write("strategy.channels", case["channel"], "stop", case["new"])
        mark = lambda: buyer()["confirmations"]["tactics"]["stale"][case["mark"]]
        self.assertIn(case["words"], mark()["replaced"])
        self.ok("record", "erase", case["erase"], file, "--by", owner)
        self.assertNotIn("replaced", mark())
        self.assertNotIn(case["after"], json.dumps(mark()))
        write("tactics.pieces", "m1", "text", "Same day repairs. Shall I book a first visit?")
        self.assertIsNone(mark()["kept_by"])  # it waits for the owner's yes, as a mark that kept nothing does

    def test_the_example_files_of_every_published_version_are_taken_over(self):
        held = self.example_files()
        self.assertGreaterEqual(len(held), 5)
        for version, example, raw in held:
            with self.subTest(version=version, example=example):
                folder = self.tmp / version / example
                folder.mkdir(parents=True)
                (folder / "answers.json").write_bytes(raw)
                self.ok("upgrade", folder / "answers.json", folder / "new.json")
                self.ok("status", folder / "new.json")
                self.nothing_is_lost(load(folder / "answers.json"), load(folder / "new.json"))

    def test_the_6_2_0_examples_open_as_they_are_and_nothing_is_lost(self):
        held = sorted((ROOT / "tests/fixtures/track-6.2.0").glob("*/answers.json"))
        self.assertEqual([p.parent.name for p in held], ["path-a", "path-c", "raise"])
        for published in held:
            with self.subTest(published.parent.name):
                folder = self.tmp / "6.2.0" / published.parent.name
                shutil.copytree(published.parent, folder)
                file, was = folder / "answers.json", load(published)
                self.ok("status", file)
                with track.changing(file):
                    pass
                self.assertEqual(load(file), was)
                if published.parent.name != "raise":
                    self.refused("needs no upgrade", "upgrade", file, folder / "new.json")

    def test_a_file_from_a_newer_version_says_what_to_do(self):
        file = self.business()
        whole = load(file)
        for change in ({"a_later_field": 1}, {"format": 6}):
            with self.subTest(change):
                file.write_text(json.dumps(dict(whole, **change)), encoding="utf-8")
                self.refused("newer version of the growth track", "status", file)

    def nothing_is_lost(self, old, new):
        made = track.load_track(new["track"]["id"])
        self.assertEqual(sorted(old["audiences"]), sorted(new["audiences"]))
        for before, after in [(old, new)] + [(old["audiences"][n], new["audiences"][n]) for n in old["audiences"]]:
            def values(box):
                return {q: track.content(track.questions(made).get(q, {"type": ""}), a["value"]) for q, a in box["answers"].items() if q not in track.DROPPED}

            def signed(box):
                return {step: (c["by"], c["date"]) for step, c in box["confirmations"].items()}

            self.assertEqual(values(before), values(after))
            self.assertEqual(signed(before), signed(after))
            if "records" in before:
                held = [{k: v for k, v in r.items() if k != "versions"} for r in after["records"]]
                self.assertEqual(before["records"], held)
                self.assertEqual(track.by_stage(made, before["records"]), track.by_stage(made, after["records"]))
                self.assertEqual(track.counted(made, before["records"]), track.counted(made, after["records"]))

    def test_money_received_without_an_amount_takes_the_quoted_price_and_says_so(self):
        file = self.business()
        out = self.ok("record", "add", file, "--who", "New Buyer Ltd", "--stage", "paid",
                      "--proof", "bank", "statement line 9", "2027-01-02", "--by", load(file)["owner"])
        self.assertIn("No amount given: taken the quoted price", out)

    def test_a_value_handed_back_unchanged_is_nothing_new_unless_its_evidence_is(self):
        held = load(TRACK / "vectors/states.json")["hand_back"]
        qid = held["question"]
        for vector in held["vectors"]:
            with self.subTest(vector["name"]):
                file = self.business()
                data = load(file)
                audience, own = next(iter(data["audiences"].items()))
                answer = own["answers"][qid]
                answer.update(vector["held"])
                before = copy.deepcopy(answer)
                item = dict(vector["handed"], value=answer["value"])
                track.put(self.track, data, audience, qid, item, "agent", "example agent", DAY)
                self.assertEqual(own["answers"][qid], before)
                want = vector["proposal"]
                made = data.get("proposals", [])
                self.assertEqual([(p["field"], p["value"], p["guess"]) for p in made], [("@evidence", want["evidence"], want["guess"])] if want else [])
                if want:
                    new = track.change_in_words(self.track, data, made[0])[2]
                    for source in want["lost"]:
                        self.assertIn("lost: record: %s" % source, new)
                    self.assertEqual("lost:" in new, bool(want["lost"]))
                shutil.rmtree(file.parent)

    def test_a_run_may_hand_back_a_value_in_force_and_the_owner_takes_new_evidence_or_not(self):
        pack_line = load(TRACK / "vectors/states.json")["hand_back"]["pack"]
        file = self.business()
        owner = load(file)["owner"]
        before = next(iter(load(file)["audiences"].values()))["answers"]["tactics.pieces"]
        other = [{"kind": "record", "source": "another place", "date": "2027-01-02", "quote": "", "checked_by": None}]

        def run(evidence):
            pack = json.loads(self.ok("start", "tactics", file, "--agent", "helper", "--model", "m", "--json"))
            self.assertIn(pack_line, pack["how"])
            output = self.same_output(file)
            output["answers"]["tactics.pieces"].pop("evidence")
            if evidence:
                output["answers"]["tactics.pieces"]["evidence"] = evidence
            self.ok("finish", pack["run"], self.json_file(dict(output, effects=[])), file)
            self.assertEqual(next(iter(load(file)["audiences"].values()))["answers"]["tactics.pieces"], before)
            return load(file)["proposals"]

        self.assertEqual(run(None), [])
        number = run(other)[0]["id"]
        self.assertIn(", evidence: ", self.ok("status", file))
        self.ok("reject", "p%d" % number, file, "--by", owner)
        self.assertEqual(next(iter(load(file)["audiences"].values()))["answers"]["tactics.pieces"], before)
        self.ok("confirm", "p%d" % run(other)[0]["id"], file, "--by", owner)
        after = next(iter(load(file)["audiences"].values()))["answers"]["tactics.pieces"]
        self.assertEqual((after["evidence"], after["value"], after["status"], after["confirmed_by"]), (other, before["value"], before["status"], before["confirmed_by"]))

    def test_a_longer_title_is_not_another_person_and_the_name_in_it_goes(self):
        file = self.business()
        owner = load(file)["owner"]
        self.ok("record", "add", file, "--who", "Lena Ash", "--stage", "asked", "--by", owner)
        rows = self.same_output(file)["answers"]["tactics.pieces"]["value"]
        rows[0]["cells"]["name"] = "Follow-up to Lena Ash"
        self.ok("answer", self.json_file({"tactics.pieces": {"value": rows}}), file, "--by", owner)
        self.ok("record", "erase", "Lena Ash", file, "--by", owner)
        self.assertNotIn("Lena Ash", file.read_text(encoding="utf-8"))
        self.assertIn("Follow-up to forgotten person 1", file.read_text(encoding="utf-8"))

    def test_draft_only_leaves_the_business_keeping_its_own_records(self):
        file = self.business("path-c")
        for step in ("price", "tactics"):
            self.assertIn("own lists and records is always allowed", json.loads(self.ok("pack", step, file, "--json"))["authority"])


class SecondTrack(Case):
    """Other step ids, audience and paths on the same engine."""

    def setUp(self):
        super().setUp()
        shutil.copytree(TRACK, self.tmp / "playbooks/gtm/TRACK")
        shutil.copytree(ROOT / "recipes/ideal-customer-profile", self.tmp / "recipes/ideal-customer-profile")
        question = {"scope": "audience", "why": "w", "who": ["agent"], "required": True, "evidence": False, "confirm": ["owner"], "needs": [], "paste": "p", "good": "g", "weak": "w"}
        skill = {"name": "ideal-customer-profile", "path": "recipes/ideal-customer-profile/SKILL.md", "with": []}
        step = {"name": "n", "version": 1, "needs_sheet": False, "purpose": "p", "skill": skill, "number": {"what": "w", "rule": "r"}}
        tiny = dict(self.track, id="tiny", audience={"id": "investor", "one": "Investor", "many": "Investors"}, paths=[{"id": "seed", "name": "Seed"}],
                    stages=[{"id": "met", "name": "Met", "counts": False, "open": True}, {"id": "friendly_yes", "name": "Friendly yes", "counts": False, "open": True},
                            {"id": "received", "name": "Money received", "counts": True, "open": False}],
                    steps=[dict(step, id="who", needs=[], reopened_by=[], questions=[dict(question, id="who.is", ask="Who invests?", type="text")], rules=[]),
                           dict(step, id="daily", needs=["who"], reopened_by=["new_day"], questions=[dict(question, id="daily.target", ask="Target?", type="money")],
                                rules=[{"id": "daily.r1", "kind": "sum_min", "q": "@records", "column": "amount", "min_q": "daily.target", "where": {"counts": ["yes"]}, "say": "The money received reaches the target."}])])
        (self.tmp / "playbooks/gtm/TRACK/tracks").mkdir(exist_ok=True)
        (self.tmp / "playbooks/gtm/TRACK/tracks/tiny.json").write_text(json.dumps(tiny), encoding="utf-8")
        self.script = str(self.tmp / "playbooks/gtm/TRACK/track.py")

    def run_cli(self, *args, today="2027-01-02"):
        done = subprocess.run([sys.executable, "-I", "-B", self.script] + [str(a) for a in args] + ["--today", today], capture_output=True, text=True)
        return done.returncode, done.stdout + done.stderr

    def test_it_runs_end_to_end(self):
        file = self.tmp / "raise.json"
        self.refused("no path", "init", file, "--track", "tiny", "--business", "X", "--owner", "Sam", "--path", "A")
        self.ok("init", file, "--track", "tiny", "--business", "X", "--owner", "Sam", "--path", "seed", "--audience", "angels")
        self.ok("answer", self.json_file({"who.is": {"value": "Former founders"}, "daily.target": {"value": {"amount": 100, "currency": "GBP"}}}), file, "--by", "Sam")
        self.ok("confirm", "who", file, "--by", "Sam")
        data = load(file)
        record = {"id": "i1", "who": "Invented Angel", "amount": 500, "currency": "GBP", "stage": "friendly_yes", "since": "2027-01-02", "next_move": "us", "next_step": "call", "next_step_by": "2027-01-03"}
        data["audiences"]["angels"]["records"] = [record]
        file.write_text(json.dumps(data), encoding="utf-8")
        self.refused("failed   daily.r1", "check", "daily", file)
        record["stage"] = "received"
        file.write_text(json.dumps(data), encoding="utf-8")
        self.ok("confirm", "daily", file, "--by", "Sam")
        self.ok("event", "new_day", file, today="2027-01-03")
        self.assertEqual(self.states(file)["daily"], "out_of_date")

    def test_a_track_with_a_bare_limit_on_money_or_an_unknown_event_is_refused(self):
        path = self.tmp / "playbooks/gtm/TRACK/tracks/tiny.json"
        good = load(path)
        init = ["init", self.tmp / "x.json", "--track", "tiny", "--business", "X", "--owner", "Sam", "--path", "seed"]
        bare, unknown = copy.deepcopy(good), copy.deepcopy(good)
        bare["steps"][1]["rules"][0] = {"id": "daily.r1", "kind": "sum_min", "q": "daily.target", "min": 1, "say": "s"}
        unknown["steps"][1]["reopened_by"] = ["full_moon"]
        rounded = copy.deepcopy(good)
        rounded["round"] = {"target": "who.is", "maximum": "daily.target", "documents": {"q": "who.is", "allow_over": []}, "signed": [], "received": [], "words": [], "list": "who.is", "gone": []}
        for bad, why in ((bare, "bare number"), (unknown, "unknown event"), (rounded, "not a money question")):
            path.write_text(json.dumps(bad), encoding="utf-8")
            self.refused(why, *init)

    def test_a_friendly_yes_can_never_count(self):
        path = self.tmp / "playbooks/gtm/TRACK/tracks/tiny.json"
        tiny = load(path)
        tiny["stages"][1]["counts"] = True
        path.write_text(json.dumps(tiny), encoding="utf-8")
        self.refused("friendly yes", "init", self.tmp / "x.json", "--track", "tiny", "--business", "X", "--owner", "Sam", "--path", "seed")


if __name__ == "__main__":
    if sys.argv[1:] == ["--remake-hashes"]:
        path = TRACK / "vectors/hashes.json"
        path.write_text(json.dumps(made_hashes(load(path)), indent=1, ensure_ascii=False) + "\n", encoding="utf-8")
    else:
        unittest.main()
