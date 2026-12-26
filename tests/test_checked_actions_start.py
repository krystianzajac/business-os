"""The checked-actions service starts on a real render, and refuses to start for the one right reason.

Every Blueprint in the contract folder is rendered in test mode with an invented overlay and binding (through `blueprint.py`), then given to the
service as its connector configuration. The contract's own reference forms (`budget://`, `identity://`, `person://`) are not real systems. A route
whose capability is not on the rendered access list, or whose duty nobody holds, stops the service before anything is claimed.
"""
from __future__ import annotations

import json
import shutil
import subprocess
import sys
import tempfile
import unittest
from pathlib import Path

import test_finance_rehearsal as R

ROOT = Path(__file__).resolve().parent.parent
CONTRACT = ROOT / "blueprint-contract"
BASE = CONTRACT / "examples" / "base.json"
BLUEPRINTS = sorted([*CONTRACT.glob("departments/*/*.blueprint.json"), *CONTRACT.glob("examples/*.blueprint.json"), *CONTRACT.glob("examples/test-mode/*.blueprint.json")])


class Start(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.shared = Path(tempfile.mkdtemp(prefix="start-")).resolve()
        cls.addClassCleanup(shutil.rmtree, cls.shared, True)
        cls.renders = {}
        for n, path in enumerate(BLUEPRINTS):
            spec = json.loads(path.read_text())["spec"]
            allow = spec["permissions"]["allow"]
            test_system = any(c.startswith("test-connector.") for c in allow)
            systems = ([{"id": "test-connector", "kind": "test-connector", "endpointRef": "test://example-ltd/connector"}] if test_system else
                       [{"id": s, "kind": "records", "endpointRef": f"system://example-ltd/{s}"} for s in sorted({c.rsplit(".", 1)[0] for c in allow})])
            name = json.loads(path.read_text())["metadata"]["name"]
            cls.renders[path.name] = (R.build_and_render(cls.shared / f"b{n}", name, path, BASE, systems, allow, writes=test_system), spec["roles"][0], allow)

    def setUp(self):
        self.tmp = Path(tempfile.mkdtemp(prefix="start-case-")).resolve()
        self.addCleanup(shutil.rmtree, self.tmp, True)
        shutil.copytree(CONTRACT / "examples" / "test-fixtures", self.tmp / "fixtures")
        (self.tmp / "control").mkdir()

    def config(self, rendered, capability, duty="finance-owner", **more):
        cfg = {"instance": R.COMPANY, "mode": "test", "department": "finance", "control": str(self.tmp / "control"),
               "connector": {"config": str(rendered), "fixtures": str(self.tmp / "fixtures"), "out": str(self.tmp / "out"), "faults": [], "operations": True},
               "routes": {capability: {"route": "R01", "relies_on": [], "limits": None, "duty": duty}}, **more}
        R.write_json(self.tmp / "actions.json", cfg)

    def start(self, role, request=None):
        return subprocess.run([*R.PY, str(R.ACTIONS), "role", "--config", str(self.tmp / "actions.json"), "--state", str(self.tmp / "state"), "--as", role,
                               "--now", R.NOW], input=json.dumps(request or {"call": "request_action"}) + "\n", capture_output=True, text=True, timeout=120)

    def test_every_blueprint_with_a_test_binding_is_accepted_or_refused_for_its_one_reason(self):
        self.assertGreaterEqual(len(self.renders), 20)
        for name, (rendered, role, allow) in self.renders.items():
            with self.subTest(blueprint=name):
                # A capability on its list: the service starts and answers (a draft is saved; anything else is refused for want of an approval).
                capability = next((c for c in allow if c.endswith(".draft")), allow[0])
                self.config(rendered, capability)
                done = self.start(role, {"call": "request_action", "run": "run-1", "approval": "none", "capability": capability, "target": "T-1", "payload": {}})
                self.assertEqual(done.returncode, 0, done.stderr)
                self.assertIn(json.loads(done.stdout)["status"], ("applied", "refused"))
                # A capability that is not on it: no start, and the reason is the access list.
                self.config(rendered, "nothing.write")
                refused = self.start(role)
                self.assertEqual(refused.returncode, 2, refused.stdout)
                self.assertIn("access list does not hold nothing.write", refused.stderr)

    def test_one_spelling_of_a_capability(self):
        rendered, role, allow = self.renders["finance-poster-test.blueprint.json"] if "finance-poster-test.blueprint.json" in self.renders else self.renders["checked-actions-test.blueprint.json"]
        self.config(rendered, "test-connector.ledger.write")  # three parts, as copied from a rendered access list
        refused = self.start(role)
        self.assertEqual(refused.returncode, 2)
        self.assertIn("not spelled system.action", refused.stderr)
        # The first request, too: a capability that is no route gets an answer, never a Python error.
        rendered, role, allow = self.renders["finance-operator.blueprint.json"]
        self.config(rendered, "documents.draft")
        done = self.start(role, {"call": "request_action", "run": "r", "approval": "x", "capability": "test-connector.documents.draft", "target": "T", "payload": {}})
        self.assertEqual((done.returncode, json.loads(done.stdout)["reason"]), (0, "not_allowed"), done.stderr)

    def test_a_route_without_a_holder_of_its_duty_does_not_start(self):
        rendered, role, allow = self.renders["finance-operator.blueprint.json"]
        self.config(rendered, "documents.draft", duty="nobody-holds-this")
        refused = self.start(role)
        self.assertEqual(refused.returncode, 2)
        self.assertIn("assigned to nobody", refused.stderr)
        self.assertFalse((self.tmp / "state").exists())  # nothing was opened, so nothing could be claimed

    def test_roles_and_people_in_the_service_file_are_refused(self):
        rendered, role, allow = self.renders["finance-operator.blueprint.json"]
        for extra in ({"roles": {"x": {"allow": []}}}, {"people": ["person://ann"]}):
            self.config(rendered, "documents.draft", **extra)
            refused = self.start(role)
            self.assertEqual(refused.returncode, 2)
            self.assertIn("come from the rendered configuration", refused.stderr)

    def test_a_real_system_is_still_refused(self):
        rendered, role, allow = self.renders["finance-operator.blueprint.json"]
        self.config(rendered, "documents.draft", instance="https://bank.example/api")
        self.assertIn("real system", self.start(role).stderr)
        doc = json.loads(Path(rendered).read_text())
        doc["company"]["systems"][0]["endpointRef"] = "https://bank.example/api"
        R.write_json(self.tmp / "real.json", doc)
        self.config(self.tmp / "real.json", "documents.draft")
        refused = self.start(role)
        self.assertEqual(refused.returncode, 2)
        self.assertIn("real system", refused.stderr)

    FIELDS = (("budget", "ref"), ("instance", "identityRef"), ("instance", "mandateRef"), ("company", "entity", "registrationRef"),
              ("company", "systems", 0, "endpointRef"), ("company", "accountable", 0, "personRef"), ("memory", "resolutions", 0, "decisionRef"))

    def with_value(self, rendered, path, value):
        doc = json.loads(Path(rendered).read_text())
        node = doc
        for key in path[:-1]:
            if key == 0 and not node:
                node.append({})
            node = node[key] if isinstance(node, list) else node.setdefault(key, [] if path[path.index(key) + 1] == 0 else {})
        node[path[-1]] = value
        out = self.tmp / "variant.json"
        R.write_json(out, doc)
        return out

    def test_an_address_hidden_in_a_reference_field_is_refused_in_every_field(self):
        rendered, role, allow = self.renders["finance-operator.blueprint.json"]
        for scheme in ("https", "http", "ssh", "ftp", "ws", "wss", "zzz"):
            for path in self.FIELDS:
                with self.subTest(scheme=scheme, field=path[-1]):
                    self.config(self.with_value(rendered, path, f"{scheme}://bank.example/x"), "documents.draft")
                    refused = self.start(role)
                    self.assertEqual(refused.returncode, 2, (refused.stdout, refused.stderr))
                    self.assertRegex(refused.stderr, "real system|test-mode one")
                    self.assertFalse((self.tmp / "state").exists())

    def test_the_contracts_own_schemes_are_accepted_in_their_fields(self):
        rendered, role, allow = self.renders["finance-operator.blueprint.json"]
        for path, value in ((("instance", "mandateRef"), "mandate://example-ltd/m1"), (("company", "entity", "registrationRef"), "registry://example/00000000"),
                            (("budget", "ref"), "budget://finance-operator"), (("company", "accountable", 0, "personRef"), "person://example-ltd/x")):
            with self.subTest(field=path[-1]):
                self.config(self.with_value(rendered, path, value), "documents.draft")
                self.assertEqual(self.start(role).returncode, 0)

    def test_a_role_that_is_not_in_the_render_has_no_credential(self):
        rendered, role, allow = self.renders["finance-operator.blueprint.json"]
        self.config(rendered, "documents.draft")
        done = self.start("ghost", {"call": "request_action", "run": "r", "approval": "x", "capability": "documents.draft", "target": "T", "payload": {}})
        self.assertEqual((done.returncode, json.loads(done.stdout)["reason"]), (0, "no_credential"))


if __name__ == "__main__":
    unittest.main()
