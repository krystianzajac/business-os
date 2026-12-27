"""A person's part names the record that the person looks at, and the confirmation is that record's revision, from the real sheets to the approval and the act.

Three teams, each with a part that the sheet leaves to a person and where the person looks at something other than the source itself, or at a set that must
move when a member changes: People R07 (`request-receipt`: the person sees the case), Project PM07 (`contract-clauses`: the person sees the contract) and
Quality R07 (`cases`: the person sees any single case, and the set's revision is formed by the program from its members). The route, its sources, the part, the
record and the approving duties all come from the sheet by programs; the draft and review are saved by hand in the connector's record form (stand-ins, no model), and the
real carrier program, approval form and service do the rest. The act is a recorded test write: nothing more is claimed.
"""
from __future__ import annotations

import hashlib
import json
import os
import subprocess
import shutil
import sys
import tempfile
import unittest
from pathlib import Path
from unittest import mock

sys.path.insert(0, str(Path(__file__).resolve().parent))
import test_finance_rehearsal as fr  # noqa: E402
import test_department_readable_sources as readable  # noqa: E402

CONTRACT = fr.CONTRACT
CA, run, write_json, EXPIRY, ITEM = fr.CA, fr.run, fr.write_json, fr.EXPIRY, fr.ITEM
CITED = fr.TOOLS / "cited_sources.py"
CAPABILITY, TARGET = "case.write", "case-0001"


class Case:
    """One real route with a part that a person checks. Subclasses name the team, its two files, the route and the part."""
    team = worker = reviewer = route = source = None
    label = None  # the sheet's row label (the route, or the route and its activity)
    other_sources = {}  # the other sources of the route's row: name -> revision

    @classmethod
    def setUpClass(cls):
        cls.dir = CONTRACT / "departments" / cls.team
        cls.sheet = (cls.dir / "README.md").read_text(encoding="utf-8")
        cls.shared = Path(tempfile.mkdtemp(prefix="person-records-")).resolve()
        cls.addClassCleanup(shutil.rmtree, cls.shared, True)
        cls.duties = readable.approving_duties(cls.sheet, cls.route)
        base = CONTRACT / "examples" / "base.json"
        paths = {r: cls.dir / f"{n}.blueprint.json" for r, n in (("worker", cls.worker), ("reviewer", cls.reviewer))}
        allow = {r: json.loads(p.read_text())["spec"]["permissions"]["allow"] for r, p in paths.items()}

        def systems(caps):
            return [{"id": s, "kind": "records", "endpointRef": f"system://example-ltd/{s}"} for s in sorted({c.rsplit('.', 1)[0] for c in caps})]
        with mock.patch.object(fr, "DUTIES", sorted(set(cls.duties) | {"carrier"})):
            cls.rendered = {r: fr.build_and_render(cls.shared / r, f"{n}", paths[r], base, systems(allow[r]), allow[r]) for r, n in (("worker", cls.worker), ("reviewer", cls.reviewer))}
            poster = json.loads((CONTRACT / "examples" / "test-mode" / "checked-actions-test.blueprint.json").read_text())
            poster["metadata"]["name"], poster["spec"]["budgetRef"], poster["spec"]["roles"] = "case-poster-test", "budget://case-poster-test", ["poster"]
            poster["spec"]["permissions"]["allow"] = [f"test-connector.{CAPABILITY}"]
            write_json(cls.shared / "poster.blueprint.json", poster)
            cls.rendered["poster"] = fr.build_and_render(cls.shared / "poster", "case-poster-test", cls.shared / "poster.blueprint.json", base,
                                                         [{"id": "test-connector", "kind": "test-connector", "endpointRef": "test://example-ltd/connector"}], poster["spec"]["permissions"]["allow"], writes=True)
        cls.role = {r: json.loads(p.read_text())["roles"][0] for r, p in cls.rendered.items()}

    # ---------------------------------------------------------------- what the sheet says, by programs
    def sheet_row(self):
        return {lab: (dr, ac) for lab, dr, ac in readable.parse(self.sheet)["rows"]}[self.label or self.route][0]

    def setUp(self):
        self.tmp = Path(tempfile.mkdtemp(prefix="person-records-case-")).resolve()
        self.addCleanup(shutil.rmtree, self.tmp, True)
        self.control, self.state, self.records = self.tmp / "control", self.tmp / "state", self.tmp / "records"
        for d in ("approvals", "sources"):
            (self.control / d).mkdir(parents=True)
        self.records.mkdir()
        shutil.copytree(CONTRACT / "examples" / "test-fixtures", self.tmp / "fx")
        for name, doc in (("stop", {"revision": 1, "stopped": []}), ("revocations", {"revision": 1, "revoked": []}), ("policy-epoch", {"epoch": 1}), ("limits", {"revision": 1, "caps": {}})):
            write_json(self.control / f"{name}.json", doc)
        self.relies = self.sheet_row()
        self.parts, self.where = readable.person_checks(self.sheet), readable.person_records(self.sheet)
        self.record = self.where[self.source]  # the record that the person looks at, from the sheet
        self.cited = "sources" if "sources" in self.relies else None
        for name in self.relies:
            if name != self.cited:
                self.set_source(name, self.other_sources.get(name, "r1"))
        self.set_source(self.record, "k1")
        CA.open_state(self.state)
        write_json(self.tmp / "actions.json", {
            "instance": fr.COMPANY, "mode": "test", "department": self.team, "control": str(self.control),
            "connector": {"config": str(self.rendered["poster"]), "fixtures": str(self.tmp / "fx"), "out": str(self.tmp / "out"), "faults": [], "operations": True, "compare": str(self.control)},
            "renders": [str(self.rendered["worker"]), str(self.rendered["reviewer"])],
            "routes": {CAPABILITY: {"route": self.route, "relies_on": self.relies, "limits": None, "draft": True, **({"cited": self.cited} if self.cited else {}),
                                    "duty": self.duties[0] if len(self.duties) == 1 else self.duties,
                                    "person_checks": {n: w for n, w in self.parts.items() if n in self.relies},
                                    "person_records": {n: r for n, r in self.where.items() if n in self.relies}}}})

    def set_source(self, name, revision):
        write_json(self.control / "sources" / f"{name}.json", {"revision": revision})

    def save(self, name, role, number, content):
        record = {"id": f"D-{number}", "instance": f"identity://example-ltd/{role}/instance-0001", "role": self.role["worker" if number == 1 else "reviewer"], "system": "documents",
                  "action": "draft", "content": content, "sha256": hashlib.sha256(content.encode()).hexdigest()}
        write_json(self.records / f"{name}.json", record)
        return self.records / f"{name}.json"

    def reviewed(self):
        """The saved draft, the review that agrees with every source as it is now, and the list (if the route has one)."""
        draft = self.save("draft", self.worker, 1, f"For approval. {ITEM}, route {self.route}.\nFound: nothing to fix.\n" + ("Sources cited (0): none\n" if self.cited else ""))
        fingerprint = hashlib.sha256(draft.read_bytes()).hexdigest()
        lines = [f"D-1 {fingerprint} PASS"]
        for name in self.relies:
            if name == self.cited:
                done = run([CITED, "make", "--control", self.control, "--id", "cited-0001", "--item", ITEM, "--draft", draft, "--reviewer-render", self.rendered["reviewer"],
                            "--sheet", self.dir / "README.md", "--route", self.route.split(",")[0]])
                self.assertEqual(done.returncode, 0, done.stdout)
                lines.append(f"Source {name}: revision {json.loads((self.control / 'sources' / 'cited-0001.json').read_text())['revision']}")
            else:
                lines.append(f"Source {name}: revision {CA.revision_of(json.loads((self.control / 'sources' / f'{name}.json').read_text()))}")
        lines += [f"Person checks: {n}: {w}" for n, w in self.parts.items() if n in self.relies] + ["Does not block: none."]
        return draft, self.save("review", self.reviewer, 2, "\n".join(lines) + "\n")

    def prepare(self, draft, review, duty, confirmed):
        approver = f"person://example-ltd/{duty}"
        done = run([fr.PREPARE, "--config", self.tmp / "actions.json", "--capability", CAPABILITY, "--target", TARGET, "--draft", draft, "--review", review, "--approver", approver,
                    "--id", f"ap-{duty}", "--expiry", EXPIRY, "--state", self.state, *(["--duty", duty] if len(self.duties) > 1 else []),
                    *(["--cited-list", "cited-0001"] if self.cited else []), *(x for c in confirmed for x in ("--person-checked", c))])
        self.assertEqual(done.stderr, "")
        return done.returncode, done.stdout

    def approve_all(self, draft, review, confirmed):
        texts = {}
        for duty in self.duties:
            code, text = self.prepare(draft, review, duty, confirmed)
            self.assertEqual(code, 0, text)
            write_json(self.control / "approvals" / f"ap-{duty}.json", json.loads(text.split("RECORD (save as", 1)[1].split("\n", 1)[1]))
            texts[duty] = text
        return texts

    def act(self, text):
        payload = json.loads(next(x for x in text.splitlines() if x.startswith("Payload the caller must send, exactly: "))[len("Payload the caller must send, exactly: "):])
        request = {"call": "request_action", "run": "run-1", "approval": [f"ap-{d}" for d in self.duties], "capability": CAPABILITY, "target": TARGET, "payload": payload}
        done = run([fr.ACTIONS, "role", "--config", self.tmp / "actions.json", "--state", self.state, "--as", "poster", "--now", fr.NOW], input=json.dumps(request))
        self.assertEqual(done.returncode, 0, done.stderr)
        return json.loads(done.stdout)

    def act_paused(self, text, change, point="before-send", seconds=3):
        """The act, with a pause just before the send (after the last look): `change` is made meanwhile, and the connector compares what the decision rests on."""
        payload = json.loads(next(x for x in text.splitlines() if x.startswith("Payload the caller must send, exactly: "))[len("Payload the caller must send, exactly: "):])
        request = {"call": "request_action", "run": "run-1", "approval": [f"ap-{d}" for d in self.duties], "capability": CAPABILITY, "target": TARGET, "payload": payload}
        proc = subprocess.Popen([*fr.PY, str(fr.ACTIONS), "role", "--config", str(self.tmp / "actions.json"), "--state", str(self.state), "--as", "poster", "--now", fr.NOW],
                                stdin=subprocess.PIPE, stdout=subprocess.PIPE, stderr=subprocess.PIPE, env={**os.environ, "CHECKED_ACTIONS_AT": f"{point}:{seconds}"})
        proc.stdin.write(json.dumps(request).encode() + b"\n")
        proc.stdin.close()
        for _ in range(600):
            if (self.state / f"reached-{point}").exists():
                break
            self.assertIsNone(proc.poll())
            __import__("time").sleep(0.05)
        change()
        out = json.loads(proc.stdout.read())
        proc.wait()
        for pipe in (proc.stdout, proc.stderr):
            pipe.close()
        return out

    def truth(self):
        path = self.tmp / "out" / "truth.jsonl"
        return [json.loads(x) for x in path.read_text().splitlines()] if path.exists() else []

    def test_exactly_these_records_reach_the_connector_on_a_successful_act(self):
        draft, review = self.reviewed()
        texts = self.approve_all(draft, review, [f"{self.source}={self.record_revision()}"])
        self.assertEqual(self.act(texts[self.duties[0]])["status"], "applied")
        reached = set(CA.Chain(self.state).entries()[-1]["sources"])
        self.assertEqual(reached, self.expected_reach)  # a complete list: nothing more, and the person's record among them
        # What the connector itself received: the fingerprint in its own log is that of this map, worked out here from the files and not from the service's receipt.
        expected = {}
        for name in reached:
            kind, _, rest = name.partition(":")
            raw = (self.control / {"source": "sources", "approval": "approvals"}.get(kind, "") / f"{rest or name}.json").read_bytes()
            doc = json.loads(raw)
            revision = doc["expiry"] if kind == "approval" else doc["epoch"] if name == "policy-epoch" else CA.revision_of(doc) if rest else doc["revision"]
            expected[name] = {"revision": revision, "digest": hashlib.sha256(raw).hexdigest()}
        call = [json.loads(x) for x in (self.tmp / "out" / "audit.jsonl").read_text().splitlines()][-1]
        self.assertEqual(call["tool"], "act")
        wanted = hashlib.sha256(json.dumps(expected, sort_keys=True, separators=(",", ":")).encode()).hexdigest()
        self.assertIn(wanted, json.dumps(call["args"]["revisions"]))

    def test_a_record_damaged_between_the_last_look_and_the_effect_is_a_definite_refusal(self):
        """Whatever the person's record turns into meanwhile, the connector says no and does nothing: never an unknown outcome."""
        path = self.control / "sources" / f"{self.record}.json"
        whole = path.read_bytes()
        for n, damage in enumerate(('{"kind": "set", "revision": "typed", "members": []}', '{"kind": "set"}', '{"kind": "set", "members": [{"id": "a"}]}', "[]", "{", "")):
            path.write_bytes(whole)
            shutil.rmtree(self.state)
            shutil.rmtree(self.tmp / "out", ignore_errors=True)
            CA.open_state(self.state)
            for old in list((self.control / "approvals").iterdir()) + list((self.control / "sources").glob("cited-*.json")):
                old.unlink()
            draft, review = self.reviewed()
            texts = self.approve_all(draft, review, [f"{self.source}={self.record_revision()}"])
            answer = self.act_paused(texts[self.duties[0]], lambda: path.write_text(damage, encoding="utf-8"), seconds=1)
            self.assertEqual((answer["status"], answer["reason"]), ("not_applied", "source_changed"), (damage, answer))
            self.assertIsNotNone(answer["receipt"], damage)
            self.assertEqual([(t["event"], t.get("moved")) for t in self.truth() if t["event"] in ("effect", "refused-moved")], [("refused-moved", f"source:{self.record}")], damage)

    def test_a_change_of_the_persons_record_between_the_last_look_and_the_effect_is_refused_by_the_connector(self):
        draft, review = self.reviewed()
        texts = self.approve_all(draft, review, [f"{self.source}={self.record_revision()}"])
        answer = self.act_paused(texts[self.duties[0]], self.change_record)
        self.assertEqual((answer["status"], answer["reason"]), ("not_applied", "source_changed"), answer)
        self.assertEqual([x["moved"] for x in self.truth() if x["event"] == "refused-moved"], [f"source:{self.record}"])

    def record_revision(self):
        return str(CA.revision_of(json.loads((self.control / "sources" / f"{self.record}.json").read_text())))

    # ---------------------------------------------------------------- the cases
    def test_the_sheet_names_the_record_and_it_is_not_the_reviewed_source_where_the_person_sees_more(self):
        self.assertEqual(self.where[self.source], self.record)
        self.assertEqual(self.record, self.expected_record)

    def test_the_confirmation_is_the_records_revision_and_the_item_goes_through(self):
        draft, review = self.reviewed()
        self.assertEqual(self.prepare(draft, review, self.duties[0], [])[0], 1)  # nothing confirmed
        texts = self.approve_all(draft, review, [f"{self.source}={self.record_revision()}"])
        self.assertIn(f"{self.source}:", texts[self.duties[0]])
        saved = json.loads((self.control / "approvals" / f"ap-{self.duties[0]}.json").read_text())
        self.assertEqual(saved["person_checked"], {self.source: self.record_revision()})
        self.assertEqual(self.act(texts[self.duties[0]])["status"], "applied")

    def test_a_record_that_changed_after_the_confirmation_voids_it_at_the_form_and_at_the_act(self):
        draft, review = self.reviewed()
        seen = self.record_revision()
        texts = self.approve_all(draft, review, [f"{self.source}={seen}"])
        self.change_record()
        self.assertNotEqual(self.record_revision(), seen)
        code, again = self.prepare(draft, review, self.duties[0], [f"{self.source}={seen}"])
        self.assertEqual(code, 1, again)  # at the form
        self.assertIn(f"the approver saw {self.source} at revision {seen}, now it is {self.record_revision()}", again)
        answer = self.act(texts[self.duties[0]])  # and at the act
        self.assertEqual((answer["status"], answer["reason"]), ("refused", "source_changed"), answer)

    def test_a_control_record_is_never_a_set(self):
        draft, review = self.reviewed()
        texts = self.approve_all(draft, review, [f"{self.source}={self.record_revision()}"])
        write_json(self.control / "stop.json", {"kind": "set", "members": [{"id": "x", "revision": "1"}]})
        answer = self.act(texts[self.duties[0]])
        self.assertEqual((answer["status"], answer["reason"]), ("refused", "stopped"), answer)  # unreadable as a stop: stopped

    def test_a_route_that_forgot_the_record_still_has_the_sheets_own(self):
        """The configuration above comes from the sheet; the record is the sheet's, never one that the approver or the caller picks."""
        config = json.loads((self.tmp / "actions.json").read_text())
        self.assertEqual(config["routes"][CAPABILITY]["person_records"], {self.source: self.record})


class OtherRecord:
    """Where the person looks at a record other than the reviewed source: that source's own revision is not what the approver confirms."""

    def test_an_ordinary_record_with_a_members_field_goes_through_the_act_as_before(self):
        draft, review = self.reviewed()
        write_json(self.control / "sources" / f"{self.record}.json", {"revision": "k1", "members": [{"anything": True}]})  # a field of that name, and its own revision
        texts = self.approve_all(draft, review, [f"{self.source}=k1"])
        self.assertEqual(self.act(texts[self.duties[0]])["status"], "applied")

    def test_the_review_sources_own_revision_is_not_what_the_person_confirms(self):
        draft, review = self.reviewed()
        own = str(json.loads((self.control / "sources" / f"{self.source}.json").read_text()).get("revision", "none"))
        self.assertNotEqual(own, self.record_revision())
        code, text = self.prepare(draft, review, self.duties[0], [f"{self.source}={own}"])
        self.assertEqual(code, 1, text)
        self.assertIn(f"the approver saw {self.source} at revision {own}", text)


class PeopleReceipt(OtherRecord, Case, unittest.TestCase):
    expected_reach = {"stop", "revocations", "policy-epoch", "source:request-receipt", "source:case-record", "approval:ap-people-owner"}
    team, worker, reviewer, route, label, source, expected_record = "people-culture", "people-specialist", "people-reviewer", "R07", "R07, handing over a request", "request-receipt", "case-record"

    def change_record(self):
        self.set_source("case-record", "k2")  # the case changed: the receipt is the same


class ProjectContract(OtherRecord, Case, unittest.TestCase):
    expected_reach = {"stop", "revocations", "policy-epoch", "source:hold", "source:recipients", "source:contract-clauses", "source:contract", "source:cited-0001", "approval:ap-pm-owner"}
    team, worker, reviewer, route, label, source, expected_record = "project-management", "project-planner", "project-reviewer", "PM07", "PM07, customer report", "contract-clauses", "contract"

    def change_record(self):
        self.set_source("contract", "k2")  # the contract's value changed: Legal's confirmation of the clauses is the same


class QualityCases(Case, unittest.TestCase):
    expected_reach = {"stop", "revocations", "policy-epoch", "source:hold", "source:revocations", "source:limits", "source:revision", "source:cases", "source:figures", "approval:ap-quality-owner", "approval:ap-legal-owner", "approval:ap-cx-owner"}
    team, worker, reviewer, route, label, source, expected_record = "quality-management", "quality-operator", "quality-reviewer", "R07", "R07", "cases", "cases"

    def setUp(self):
        super().setUp()
        self.members({"c1": "1", "c2": "1"})
        self.relies_cases = True

    def members(self, cases):
        """The set of cases in scope: the control record holds the members, and the program forms the set's revision from them (no revision is typed)."""
        write_json(self.control / "sources" / "cases.json", {"kind": "set", "members": [{"id": k, "revision": v} for k, v in sorted(cases.items())]})

    def change_record(self):
        self.members({"c1": "2", "c2": "1"})  # a single case changed

    def test_an_added_case_moves_the_sets_revision_and_voids_the_confirmation(self):
        draft, review = self.reviewed()
        seen = self.record_revision()
        texts = self.approve_all(draft, review, [f"cases={seen}"])
        self.members({"c1": "1", "c2": "1", "c3": "1"})
        self.assertNotEqual(self.record_revision(), seen)
        answer = self.act(texts[self.duties[0]])
        self.assertEqual((answer["status"], answer["reason"]), ("refused", "source_changed"), answer)

    def test_a_set_has_a_fixed_revision_worked_out_outside_the_function(self):
        # printf '%s' '[{"id":"c1","revision":"1"},{"id":"c2","revision":"1"}]' | shasum -a 256
        fixed = "5edd5240bf7c08e86bfc1b84d3313cff24587544cb51bcf251457c4fc33eca39"
        members = [{"id": "c1", "revision": "1"}, {"id": "c2", "revision": "1"}]
        self.assertEqual(CA.revision_of({"kind": "set", "members": members}), fixed)
        self.assertEqual(CA.revision_of({"kind": "set", "members": list(reversed(members))}), fixed)  # another order of the members is the same revision
        # printf '%s' '[{"id":"a","revision":2},{"id":"b","revision":"x"}]' | shasum -a 256  (a whole-number revision stays a number)
        self.assertEqual(CA.revision_of({"kind": "set", "members": [{"id": "b", "revision": "x"}, {"id": "a", "revision": 2}]}), "f338dd8757e41495059acbdfb8f6e002f95267f7adb403aa4d86d0210fab824d")

    def test_a_change_an_addition_or_a_removal_of_a_member_moves_the_revision(self):
        a = CA.revision_of({"kind": "set", "members": [{"id": "c1", "revision": "1"}, {"id": "c2", "revision": "1"}]})
        for other in ([{"id": "c1", "revision": "2"}, {"id": "c2", "revision": "1"}], [{"id": "c1", "revision": "1"}], [{"id": "c1", "revision": "1"}, {"id": "c2", "revision": "1"}, {"id": "c3", "revision": "1"}]):
            self.assertNotEqual(a, CA.revision_of({"kind": "set", "members": other}))

    def test_a_set_has_no_typed_revision_and_a_damaged_one_is_refused(self):
        members = [{"id": "c1", "revision": "1"}]
        for damaged in ({"kind": "set", "members": members, "revision": "typed"}, {"kind": "set"}, {"kind": "set", "members": [{"id": "c1"}]},
                        {"kind": "set", "members": [{"id": "c1", "revision": "1"}, {"id": "c1", "revision": "2"}]}, {"kind": "set", "members": "x"}):
            with self.assertRaises(CA.Unreadable):  # the program forms a set's revision; one typed beside the members is a mixed form
                CA.revision_of(damaged)
        self.assertEqual(CA.revision_of({"kind": "set", "members": []}), CA.revision_of({"kind": "set", "members": []}))  # a set of no members is a set

    def test_an_ordinary_record_with_a_members_field_stays_ordinary(self):
        self.assertEqual(CA.revision_of({"revision": "r7", "members": [{"id": "a"}]}), "r7")
        self.assertEqual(CA.revision_of({"revision": 12, "members": "anything"}), 12)
        self.assertEqual(CA.revision_of({"revision": "r7", "kind": "ledger", "members": []}), "r7")  # another kind is another record


if __name__ == "__main__":
    unittest.main()
