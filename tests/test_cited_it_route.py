"""The alerts that a draft cites (IT sheet, route IT06), from the sheet to the approval record, in test mode.

The IT sheet's source `alerts` is "the alert records that the draft cites": a cited list, with a person's part on the whole list (any alert that the draft does not
cite). The route, its sources, the person's part and the reviewer's access come from the real sheet and Blueprints; the draft and the review are saved by hand in the
connector's record form (stand-ins, no model), and the real carrier program, approval form and tools do the rest. It ends at the approval record: the sheet's act
(a person fixes or sets a cap) is not something the test connector performs.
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
IT = CONTRACT / "departments" / "it-cybersecurity"
CITED = fr.TOOLS / "cited_sources.py"
CA, run, write_json, EXPIRY, ITEM = fr.CA, fr.run, fr.write_json, fr.EXPIRY, fr.ITEM
ROUTE, CAPABILITY, TARGET = "IT06", "caps.write", "cap-0007"
OWNER = "person://example-ltd/it-owner"
DUTIES = ["it-owner", "security-owner", "credential-owner", "incident-commander", "carrier", "business-owner", "finance-owner", "independent-person"]
ALERTS = {"alert-0412": "2030-01-01T07:55:00Z", "alert-0415": "2030-01-01T08:10:00Z"}


def sheet_text():
    return (IT / "README.md").read_text(encoding="utf-8")


class ItToApproval(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.shared = Path(tempfile.mkdtemp(prefix="cited-it-")).resolve()
        cls.addClassCleanup(shutil.rmtree, cls.shared, True)
        base = CONTRACT / "examples" / "base.json"
        checked = run([fr.BLUEPRINT, "validate", base, IT])
        assert checked.returncode == 0, checked.stdout
        paths = {r: IT / f"it-{r}.blueprint.json" for r in ("operator", "reviewer")}
        allow = {r: json.loads(p.read_text())["spec"]["permissions"]["allow"] for r, p in paths.items()}

        def systems(caps):
            return [{"id": s, "kind": "records", "endpointRef": f"system://example-ltd/{s}"} for s in sorted({c.rsplit('.', 1)[0] for c in caps})]
        with mock.patch.object(fr, "DUTIES", DUTIES):
            cls.rendered = {r: fr.build_and_render(cls.shared / r, f"it-{r}", paths[r], base, systems(allow[r]), allow[r]) for r in paths}
            poster = json.loads((CONTRACT / "examples" / "test-mode" / "checked-actions-test.blueprint.json").read_text())
            poster["metadata"]["name"], poster["spec"]["budgetRef"], poster["spec"]["roles"] = "it-poster-test", "budget://it-poster-test", ["poster"]
            poster["spec"]["permissions"]["allow"] = ["test-connector.caps.write"]
            write_json(cls.shared / "poster.blueprint.json", poster)
            cls.rendered["poster"] = fr.build_and_render(cls.shared / "poster", "it-poster-test", cls.shared / "poster.blueprint.json", base,
                                                         [{"id": "test-connector", "kind": "test-connector", "endpointRef": "test://example-ltd/connector"}],
                                                         poster["spec"]["permissions"]["allow"], writes=True)
        cls.role = {r: json.loads(p.read_text())["roles"][0] for r, p in cls.rendered.items()}

    def setUp(self):
        self.tmp = Path(tempfile.mkdtemp(prefix="cited-it-case-")).resolve()
        self.addCleanup(shutil.rmtree, self.tmp, True)
        self.control, self.state, self.records = self.tmp / "control", self.tmp / "state", self.tmp / "records"
        for d in ("approvals", "sources"):
            (self.control / d).mkdir(parents=True)
        self.records.mkdir()
        for name, doc in (("stop", {"revision": 1, "stopped": []}), ("revocations", {"revision": 1, "revoked": []}), ("policy-epoch", {"epoch": 1}), ("limits", {"revision": 1, "caps": {}})):
            write_json(self.control / f"{name}.json", doc)
        for name, rev in {"policy-epoch": "e5", "revocations": "v2", **ALERTS}.items():
            write_json(self.control / "sources" / f"{name}.json", {"revision": rev})
        CA.open_state(self.state)
        draft_names, _ = {lab: (d, a) for lab, d, a in readable.parse(sheet_text())["rows"]}[ROUTE]
        parts = readable.person_checks(sheet_text())
        write_json(self.tmp / "actions.json", {
            "instance": fr.COMPANY, "mode": "test", "department": "it-cybersecurity", "control": str(self.control),
            "connector": {"config": str(self.rendered["poster"]), "fixtures": str(self.tmp), "out": str(self.tmp / "out"), "faults": [], "operations": True, "compare": str(self.control)},
            "renders": [str(self.rendered["operator"]), str(self.rendered["reviewer"])],
            "routes": {CAPABILITY: {"route": ROUTE, "relies_on": draft_names, "cited": "alerts", "limits": None, "duty": "it-owner", "draft": True,
                                    "person_checks": {n: parts[n] for n in draft_names if n in parts and not getattr(self, "forgetful", False)}}}})
        self.draft_names, self.parts = draft_names, parts

    def save(self, name, role, instance, content, number):
        record = {"id": f"D-{number}", "instance": instance, "role": role, "system": "documents", "action": "draft", "content": content, "sha256": hashlib.sha256(content.encode()).hexdigest()}
        write_json(self.records / f"{name}.json", record)
        return self.records / f"{name}.json"

    def draft(self, cited=("alert-0412", "alert-0415")):
        facts = " ".join(f"[source {n}]" for n in cited)
        text = (f"For approval. {ITEM}, route {ROUTE}.\nFound: two missed runs {facts}.\nSources cited ({len(cited)}): {', '.join(cited) or 'none'}\nNot done: nothing fixed or set.\n")
        path = self.save("draft", self.role["operator"], "identity://example-ltd/it-operator/instance-0001", text, 1)
        return path, hashlib.sha256(path.read_bytes()).hexdigest()

    def make(self, path, own=(), exhibits=("alert-0412", "alert-0415")):
        args = ["make", "--control", self.control, "--id", "cited-0001", "--item", ITEM, "--draft", path, "--reviewer-render", self.rendered["reviewer"], "--sheet", IT / "README.md"]
        args += [x for n in own for x in ("--entry", f"{n}=alerts/{n}.txt")] + [x for n in exhibits for x in ("--exhibit", f"{n}=control record sources/{n}")]
        done = run([CITED, *args])
        return done.returncode, done.stdout + done.stderr

    def review(self, path, fingerprint, list_revision, extra=()):
        lines = [f"D-1 {fingerprint} PASS", "Source policy-epoch: revision e5", "Source revocations: revision v2", f"Source alerts: revision {list_revision}",
                 *(f"Source {n}: revision {r}" for n, r in ALERTS.items()), *extra, "Does not block: none."]
        return self.save("review", self.role["reviewer"], "identity://example-ltd/it-reviewer/instance-0001", "\n".join(lines) + "\n", 2)

    def prepare(self, draft, review, person_checked=()):
        done = run([fr.PREPARE, "--config", self.tmp / "actions.json", "--capability", CAPABILITY, "--target", TARGET, "--draft", draft, "--review", review, "--approver", OWNER,
                    "--id", "ap-0001", "--expiry", EXPIRY, "--state", self.state, "--cited-list", "cited-0001", *(x for c in person_checked for x in ("--person-checked", c))])
        self.assertEqual(done.stderr, "")
        return done.returncode, done.stdout

    def test_the_sheet_gives_the_route_the_list_and_the_persons_part(self):
        self.assertEqual(self.draft_names, ["policy-epoch", "revocations", "alerts"])
        self.assertEqual(self.parts["alerts"], "any alert that the draft does not cite")
        self.assertIn("`cited list`", sheet_text())

    def test_a_correct_item_goes_from_the_sheet_to_the_approval_record(self):
        path, fingerprint = self.draft()
        code, text = self.make(path)
        self.assertEqual(code, 0, text)
        revision = json.loads((self.control / "sources" / "cited-0001.json").read_text())["revision"]
        review = self.review(path, fingerprint, revision, extra=[f"Person checks: alerts: {self.parts['alerts']}"])
        code, form = self.prepare(path, review)
        self.assertEqual(code, 1, form)  # the approver has not named the person's part
        self.assertIn("has not named alerts as checked by a person", form)
        code, form = self.prepare(path, review, [f"alerts={revision}"])
        self.assertEqual(code, 0, form)
        record = json.loads(form.split("RECORD (save as", 1)[1].split("\n", 1)[1])
        self.assertEqual((record["cited_list"], record["baselines"]["alerts"], record["person_checked"]), ("cited-0001", revision, {"alerts": revision}))
        self.assertIn("alert-0412 | control record sources/alert-0412 |", form)

    def test_the_list_says_the_whole_list_part_itself_and_the_route_need_not(self):
        self.forgetful = True
        self.setUp()  # the route's configuration now names no person's part
        path, fingerprint = self.draft()
        self.assertEqual(self.make(path)[0], 0)
        doc = json.loads((self.control / "sources" / "cited-0001.json").read_text())
        self.assertEqual(doc["person_checks"], self.parts["alerts"])  # written by the program from the sheet
        review = self.review(path, fingerprint, doc["revision"], extra=[f"Person checks: alerts: {self.parts['alerts']}"])
        code, form = self.prepare(path, review)
        self.assertEqual(code, 1, form)
        self.assertIn("has not named alerts as checked by a person", form)
        self.assertEqual(self.prepare(path, review, [f"alerts={doc['revision']}"])[0], 0)

    def test_a_list_whose_whole_list_part_was_taken_out_by_hand_is_damaged(self):
        path, fingerprint = self.draft()
        self.assertEqual(self.make(path)[0], 0)
        listing = self.control / "sources" / "cited-0001.json"
        doc = json.loads(listing.read_text())
        revision = doc["revision"]
        write_json(listing, {**doc, "person_checks": None})  # the revision stays
        code, form = self.prepare(path, self.review(path, fingerprint, revision), [])
        self.assertEqual(code, 2, form)

    def test_a_review_without_the_persons_line_is_void(self):
        path, fingerprint = self.draft()
        self.assertEqual(self.make(path)[0], 0)
        revision = json.loads((self.control / "sources" / "cited-0001.json").read_text())["revision"]
        code, form = self.prepare(path, self.review(path, fingerprint, revision), [f"alerts={revision}"])
        self.assertEqual(code, 1, form)
        self.assertNotIn("RECORD (save as", form)

    def test_the_reviewer_holds_no_alerts_read_so_no_alert_is_own_access(self):
        path, _ = self.draft()
        code, text = self.make(path, own=("alert-0412", "alert-0415"), exhibits=())
        self.assertEqual(code, 1, text)
        self.assertIn("no read capability for its origin", text)


if __name__ == "__main__":
    unittest.main()
