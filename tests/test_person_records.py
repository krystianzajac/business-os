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

    def test_a_route_that_forgot_the_record_still_has_the_sheets_own(self):
        """The configuration above comes from the sheet; the record is the sheet's, never one that the approver or the caller picks."""
        config = json.loads((self.tmp / "actions.json").read_text())
        self.assertEqual(config["routes"][CAPABILITY]["person_records"], {self.source: self.record})


class OtherRecord:
    """Where the person looks at a record other than the reviewed source: that source's own revision is not what the approver confirms."""

    def test_the_review_sources_own_revision_is_not_what_the_person_confirms(self):
        draft, review = self.reviewed()
        own = str(json.loads((self.control / "sources" / f"{self.source}.json").read_text()).get("revision", "none"))
        self.assertNotEqual(own, self.record_revision())
        code, text = self.prepare(draft, review, self.duties[0], [f"{self.source}={own}"])
        self.assertEqual(code, 1, text)
        self.assertIn(f"the approver saw {self.source} at revision {own}", text)


class PeopleReceipt(OtherRecord, Case, unittest.TestCase):
    team, worker, reviewer, route, label, source, expected_record = "people-culture", "people-specialist", "people-reviewer", "R07", "R07, handing over a request", "request-receipt", "case-record"

    def change_record(self):
        self.set_source("case-record", "k2")  # the case changed: the receipt is the same


class ProjectContract(OtherRecord, Case, unittest.TestCase):
    team, worker, reviewer, route, label, source, expected_record = "project-management", "project-planner", "project-reviewer", "PM07", "PM07, customer report", "contract-clauses", "contract"

    def change_record(self):
        self.set_source("contract", "k2")  # the contract's value changed: Legal's confirmation of the clauses is the same


class QualityCases(Case, unittest.TestCase):
    team, worker, reviewer, route, label, source, expected_record = "quality-management", "quality-operator", "quality-reviewer", "R07", "R07", "cases", "cases"

    def setUp(self):
        super().setUp()
        self.members({"c1": "1", "c2": "1"})
        self.relies_cases = True

    def members(self, cases):
        """The set of cases in scope: the control record holds the members, and the program forms the set's revision from them (no revision is typed)."""
        write_json(self.control / "sources" / "cases.json", {"members": [{"id": k, "revision": v} for k, v in sorted(cases.items())]})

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

    def test_the_set_revision_is_formed_from_the_members_and_a_typed_one_is_not_believed(self):
        a = CA.revision_of({"members": [{"id": "c1", "revision": "1"}, {"id": "c2", "revision": "1"}]})
        self.assertEqual(a, CA.revision_of({"members": [{"id": "c2", "revision": "1"}, {"id": "c1", "revision": "1"}]}))  # the order of members is not a change
        self.assertNotEqual(a, CA.revision_of({"members": [{"id": "c1", "revision": "2"}, {"id": "c2", "revision": "1"}]}))
        self.assertNotEqual(a, CA.revision_of({"members": [{"id": "c1", "revision": "1"}]}))
        self.assertEqual(CA.revision_of({"members": [{"id": "c1", "revision": "1"}, {"id": "c2", "revision": "1"}], "revision": "typed"}), a)  # a typed revision beside members counts for nothing
        for damaged in ({"members": [{"id": "c1"}]}, {"members": [{"id": "c1", "revision": "1"}, {"id": "c1", "revision": "2"}]}, {"members": "x"}):
            with self.assertRaises(CA.Unreadable):
                CA.revision_of(damaged)
        self.assertEqual(CA.revision_of({"revision": "r7"}), "r7")


if __name__ == "__main__":
    unittest.main()
