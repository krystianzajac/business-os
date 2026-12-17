"""Positive and negative controls for the Blueprint contract (blueprint-contract/).

Each negative test copies the examples into a temporary directory, makes one
change and proves the tool rejects it, with the reason it gives. The baseline
test proves the unchanged copy passes, so a rejection is caused by the change.

Run: python3 -I -m unittest discover -s tests -v   (from the repository root)
"""
from __future__ import annotations

import hashlib
import io
import json
import shutil
import sys
import tempfile
import unittest
from contextlib import redirect_stderr, redirect_stdout
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
EXAMPLES = ROOT / "blueprint-contract" / "examples"
sys.path.insert(0, str(ROOT / "blueprint-contract" / "tools"))
import blueprint  # noqa: E402

BASE, BP, OV, IB = "base.json", "finance-operations.blueprint.json", "example-ltd.overlay.json", "example-ltd-finance.binding.json"
TEST_BP, TEST_OV, TEST_IB = "checked-actions-test.blueprint.json", "example-ltd-test.overlay.json", "example-ltd-test.binding.json"


def fake(prefix: str) -> str:
    """A secret-shaped value, assembled at run time so this file holds no secret-shaped text."""
    return prefix + "A1b2C3d4" * 5


class Examples(unittest.TestCase):
    def setUp(self):
        self.tmp = Path(tempfile.mkdtemp(prefix="blueprints-"))
        for f in EXAMPLES.glob("*.json"):
            shutil.copy2(f, self.tmp / f.name)

    def tearDown(self):
        shutil.rmtree(self.tmp, ignore_errors=True)

    def files(self):
        return sorted(self.tmp.glob("*.json"))

    def doc(self, name):
        return json.loads((self.tmp / name).read_text(encoding="utf-8"))

    def put(self, name, doc):
        (self.tmp / name).write_text(json.dumps(doc, indent=2), encoding="utf-8")

    def edit(self, name, fn):
        d = self.doc(name)
        fn(d)
        self.put(name, d)

    def errors(self):
        return blueprint.validate_files(self.files())[1]

    def assertRejected(self, prefix, needle=""):
        errs = self.errors()
        self.assertTrue(any(e.startswith(prefix) and needle in e for e in errs), errs)

    def rebind(self):
        """Point the binding at the current Blueprint's digest, so only the intended change is tested."""
        self.edit(IB, lambda d: d["spec"].__setitem__("blueprintRef", "finance-operations@" + blueprint.digest(self.doc(BP))))


class Positive(Examples):
    def test_the_examples_pass(self):
        self.assertEqual(self.errors(), [])

    def test_the_examples_in_the_repository_pass_on_the_command_line(self):
        buf = io.StringIO()
        with redirect_stdout(buf):
            code = blueprint.main(["validate", str(EXAMPLES)])
        self.assertEqual(code, 0, buf.getvalue())
        self.assertIn("RESULT PASS (4 document(s)", buf.getvalue())

    def test_a_release_set_without_private_documents_passes(self):
        self.assertEqual(blueprint.validate_files([self.tmp / BASE, self.tmp / BP])[1], [])

    def test_render_is_byte_identical_and_has_one_hash(self):
        first = blueprint.render(self.files())
        for f in self.files():  # reformat every input: other indentation and key order
            d = json.loads(f.read_text(encoding="utf-8"))
            f.write_text(json.dumps(d, indent=7), encoding="utf-8")
        again = blueprint.render(list(reversed(self.files())))
        self.assertEqual(first, again)
        self.assertEqual(hashlib.sha256(first).hexdigest(), hashlib.sha256(again).hexdigest())
        same, a, b = blueprint.render_check(self.files())
        self.assertTrue(same)
        self.assertTrue(first.endswith(b"\n") and first.count(b"\n") == 1)

    def test_list_order_in_the_inputs_changes_only_the_lock(self):
        first = json.loads(blueprint.render(self.files()))
        self.edit(OV, lambda d: d["spec"]["permissions"]["allow"].reverse())
        self.edit(OV, lambda d: d["spec"]["systems"].reverse())
        again = json.loads(blueprint.render(self.files()))
        # The lock pins the exact overlay document, so its digest changes; the effect does not.
        self.assertNotEqual(first.pop("lock")["overlay"], again.pop("lock")["overlay"])
        self.assertEqual(first, again)

    def test_render_applies_the_stricter_rule_and_shadow_mode(self):
        out = json.loads(blueprint.render(self.files()))
        self.assertEqual(out["limits"], {"concurrency": 1, "runMinutes": 20, "runsPerDay": 40})
        self.assertEqual(out["permissions"], {"default": "deny", "allow": ["crm.read", "documents.draft", "documents.read"], "externalWrite": False})
        self.assertEqual(out["instance"]["mode"], "shadow")
        self.assertNotIn("ledger.read", out["permissions"]["allow"])

    def test_a_recorded_resolution_settles_a_retention_conflict(self):
        self.edit(OV, lambda d: d["spec"].update(memory={"retentionDays": 30}, resolutions=[{"field": "memory.retentionDays", "decisionRef": "decision://example-ltd/retention-0001"}]))
        self.assertEqual(self.errors(), [])
        self.assertEqual(json.loads(blueprint.render(self.files()))["memory"]["retentionDays"], 30)

    def test_live_with_a_mandate_passes(self):
        self.edit(IB, lambda d: d["spec"].update(mode="live", mandateRef="mandate://example-ltd/finance-0001"))
        self.assertEqual(self.errors(), [])

    def test_manifest_is_deterministic_and_pins_the_release_digest(self):
        files = [ROOT / "blueprint-contract/examples" / BASE, ROOT / "blueprint-contract/examples" / BP, *sorted((ROOT / "blueprint-contract/schema").glob("*.json"))]
        one = blueprint.manifest(files, ROOT)
        self.assertEqual(one, blueprint.manifest(list(reversed(files)), ROOT))
        m = json.loads(one)
        self.assertEqual(m["signature"]["status"], "unsigned")
        self.assertEqual(m["signature"]["detachedFile"], "manifest.json.sig")
        digests = {d["name"]: d["digest"] for d in m["documents"]}
        self.assertEqual("finance-operations@" + digests["finance-operations"], json.loads((EXAMPLES / IB).read_text())["spec"]["blueprintRef"])
        self.assertEqual(len(m["files"]), len(files))


class Widening(Examples):
    def test_an_overlay_cannot_allow_what_the_blueprint_does_not(self):
        self.edit(OV, lambda d: d["spec"]["permissions"]["allow"].append("crm.write"))
        self.assertRejected("widens:", "crm.write")

    def test_an_overlay_cannot_switch_on_external_writes(self):
        self.edit(OV, lambda d: d["spec"]["permissions"].__setitem__("externalWrite", True))
        self.assertRejected("widens:", "externalWrite")

    def test_an_overlay_cannot_widen_memory_scopes(self):
        self.edit(OV, lambda d: d["spec"].__setitem__("memory", {"write": ["finance.records"]}))
        self.assertRejected("widens:", "memory write")

    def test_an_overlay_cannot_change_the_default_deny(self):
        self.edit(OV, lambda d: d["spec"]["permissions"].__setitem__("default", "allow"))
        self.assertRejected("schema:", "unexpected property 'default'")

    def test_a_blueprint_cannot_default_to_allow(self):
        self.edit(BP, lambda d: d["spec"]["permissions"].__setitem__("default", "allow"))
        self.assertRejected("schema:", "permissions.default")


class Conflicts(Examples):
    def test_retention_is_not_comparable_so_a_difference_needs_a_resolution(self):
        self.edit(OV, lambda d: d["spec"].__setitem__("memory", {"retentionDays": 30}))
        self.assertRejected("conflict:", "retentionDays")

    def test_a_resolution_with_nothing_to_resolve_is_refused(self):
        self.edit(OV, lambda d: d["spec"].__setitem__("resolutions", [{"field": "memory.retentionDays", "decisionRef": "decision://example-ltd/x"}]))
        self.assertRejected("conflict:", "resolves nothing")

    def test_a_write_capability_needs_external_write(self):
        self.edit(BP, lambda d: d["spec"]["permissions"]["allow"].append("crm.write"))
        self.rebind()
        self.assertRejected("conflict:", "externalWrite is false")


class Secrets(Examples):
    def test_a_token_in_a_harmless_field_is_refused(self):
        self.edit(OV, lambda d: d["spec"]["entity"].__setitem__("legalName", fake("gh" + "p_")))
        self.assertRejected("secret:", "code host token")

    def test_a_payment_key_as_a_secret_ref_is_refused(self):
        self.edit(IB, lambda d: d["spec"].__setitem__("secretRefs", [fake("sk" + "_live_")]))
        errs = self.errors()
        self.assertTrue(any(e.startswith("secret:") and "payment provider key" in e for e in errs), errs)

    def test_a_secret_cannot_hide_inside_a_reference(self):
        self.edit(OV, lambda d: d["spec"]["credentialRefs"][0].__setitem__("ref", "secretref://" + fake("x")))
        self.assertRejected("schema:", "does not match")

    def test_a_random_looking_value_is_refused(self):
        self.edit(BP, lambda d: d["metadata"].__setitem__("description", fake("Q")))
        self.rebind()
        self.assertRejected("secret:", "random token")

    def test_a_key_named_like_a_secret_is_refused(self):
        self.edit(OV, lambda d: d["spec"].__setitem__("api" + "Key", "redacted"))
        self.assertRejected("secret:", "key named like a secret")

    def test_credentials_in_a_url_are_refused(self):
        self.edit(OV, lambda d: d["spec"]["entity"].__setitem__("legalName", "https://user:" + "hunter" + "@example.com"))
        self.assertRejected("secret:", "credentials in a URL")


class Mandate(Examples):
    def test_live_without_a_mandate_is_refused(self):
        self.edit(IB, lambda d: d["spec"].__setitem__("mode", "live"))
        self.assertRejected("mandate:", "mode live")

    def test_read_only_without_a_mandate_is_refused(self):
        self.edit(IB, lambda d: d["spec"].__setitem__("mode", "read-only"))
        self.assertRejected("mandate:", "mode read-only")

    def test_render_refuses_live_without_a_mandate(self):
        self.edit(IB, lambda d: d["spec"].__setitem__("mode", "live"))
        with self.assertRaises(ValueError):
            blueprint.render(self.files())


class Unresolved(Examples):
    def test_a_changed_blueprint_no_longer_matches_the_pinned_digest(self):
        self.edit(BP, lambda d: d["spec"]["limits"].__setitem__("concurrency", 3))
        self.assertRejected("unresolved:", "release digest")

    def test_a_missing_overlay_fails_closed(self):
        (self.tmp / OV).unlink()
        self.assertRejected("unresolved:", "has no CompanyOverlay")

    def test_a_missing_base_fails_closed(self):
        (self.tmp / BASE).unlink()
        self.assertRejected("unresolved:", "baseRef")

    def test_an_adapter_the_base_does_not_provide_fails_closed(self):
        self.edit(BP, lambda d: d["spec"]["runtime"].__setitem__("version", "0.2.0"))
        self.rebind()
        self.assertRejected("unresolved:", "not provided by base")

    def test_a_secret_ref_the_overlay_does_not_declare_fails_closed(self):
        self.edit(IB, lambda d: d["spec"]["secretRefs"].append("secretref://example-ltd/finance/ledger-read"))
        self.assertRejected("unresolved:", "not declared by the overlay")

    def test_a_missing_budget_fails_closed(self):
        self.edit(OV, lambda d: d["spec"]["budgets"][0].__setitem__("ref", "budget://other"))
        self.assertRejected("unresolved:", "no budget")

    def test_an_obligation_owner_must_be_a_role(self):
        self.edit(BP, lambda d: d["spec"]["obligations"][0].__setitem__("ownerRole", "nobody"))
        self.rebind()
        self.assertRejected("unresolved:", "is not a role")

    def test_an_unknown_timezone_fails_closed(self):
        self.edit(BP, lambda d: d["spec"]["obligations"][0].__setitem__("timezone", "Europe/Nowhere"))
        self.rebind()
        self.assertRejected("unresolved:", "timezone")

    def test_an_overlay_for_another_release_fails_closed(self):
        self.edit(OV, lambda d: d["spec"].__setitem__("blueprintRef", "finance-operations@0.2.0"))
        self.assertRejected("unresolved:", "blueprintRef")


class Determinism(Examples):
    def test_a_non_deterministic_render_is_caught(self):
        calls = []

        def leaky(files):  # what a render that embeds time or set order would do
            calls.append(1)
            return blueprint.render(files)[:-1] + f',"renderedAt":{len(calls)}'.encode() + b"\n"

        same, a, b = blueprint.render_check(self.files(), leaky)
        self.assertFalse(same)
        self.assertNotEqual(hashlib.sha256(a).hexdigest(), hashlib.sha256(b).hexdigest())

    def test_the_command_line_check_fails_on_a_non_deterministic_render(self):
        real = blueprint.render
        counter = iter(range(100))
        blueprint.render = lambda files: real(files) + str(next(counter)).encode()
        try:
            buf = io.StringIO()
            with redirect_stdout(buf):
                code = blueprint.main(["render", "--check", str(self.tmp)])
        finally:
            blueprint.render = real
        self.assertEqual(code, 1)
        self.assertIn("not deterministic", buf.getvalue())


class Loading(Examples):
    def test_duplicate_keys_are_refused(self):
        (self.tmp / IB).write_text('{"kind": "InstanceBinding", "kind": "Base"}', encoding="utf-8")
        self.assertRejected("unreadable:", "duplicate key")

    def test_an_unknown_property_is_refused(self):
        self.edit(IB, lambda d: d["spec"].__setitem__("note", "x"))
        self.assertRejected("schema:", "unexpected property 'note'")

    def test_a_duplicate_document_is_refused(self):
        shutil.copy2(self.tmp / BASE, self.tmp / "base-copy.json")
        self.assertRejected("duplicate:", "worker-base")

    def test_manifest_refuses_private_documents(self):
        with self.assertRaises(ValueError) as cm:
            blueprint.manifest(self.files(), self.tmp)
        self.assertIn("private:", str(cm.exception))

    def test_an_empty_set_is_refused(self):
        self.assertEqual(blueprint.validate_files([])[1], ["empty: no documents given"])


class ReviewFindings(Examples):
    """Codex review of the contract (findings a to d). Each test failed before the fix."""

    def live_with_writes(self):
        self.edit(BP, lambda d: (d["spec"]["permissions"]["allow"].append("crm.write"), d["spec"]["permissions"].__setitem__("externalWrite", True)))
        self.rebind()
        self.edit(IB, lambda d: d["spec"].update(mode="live", mandateRef="mandate://example-ltd/finance-0001"))

    # (a) secrets: no claim of impossibility
    def test_a_no_document_claims_a_secret_is_impossible_to_express(self):
        for f in [ROOT / "blueprint-contract/README.md", *sorted((ROOT / "blueprint-contract/schema").glob("*.json"))]:
            text = f.read_text(encoding="utf-8").lower()
            self.assertNotIn("impossible", text, f.name)
            self.assertNotIn("cannot be written", text, f.name)

    # (b) narrowing, modes and mandates
    def test_b_live_overlay_with_external_write_off_drops_write_capabilities(self):
        self.live_with_writes()
        self.edit(OV, lambda d: (d["spec"]["permissions"]["allow"].append("crm.write"), d["spec"]["permissions"].__setitem__("externalWrite", False)))
        out = json.loads(blueprint.render(self.files()))
        self.assertFalse(out["permissions"]["externalWrite"])
        self.assertNotIn("crm.write", out["permissions"]["allow"])

    def test_b_live_overlay_with_external_write_on_keeps_write_capabilities(self):
        self.live_with_writes()
        self.edit(OV, lambda d: (d["spec"]["permissions"]["allow"].append("crm.write"), d["spec"]["permissions"].__setitem__("externalWrite", True)))
        out = json.loads(blueprint.render(self.files()))
        self.assertIn("crm.write", out["permissions"]["allow"])

    def test_b_a_capability_with_an_unknown_effect_is_refused(self):
        self.edit(BP, lambda d: d["spec"]["permissions"]["allow"].append("crm.frobnicate"))
        self.rebind()
        self.assertRejected("schema:", "permissions.allow[")
        with self.assertRaises(ValueError):
            blueprint.effect("crm.frobnicate")
        self.assertEqual([blueprint.effect(c) for c in ("crm.read", "documents.draft", "crm.create")], ["read", "draft", "write"])

    def test_b_shadow_memory_writes_go_to_a_shadow_scope_never_a_live_one(self):
        out = json.loads(blueprint.render(self.files()))
        self.assertEqual(out["memory"]["write"], [])
        self.assertEqual(out["memory"]["shadowWrite"], ["finance.briefings.drafts"])
        self.edit(IB, lambda d: d["spec"].update(mode="read-only", mandateRef="mandate://example-ltd/finance-0001"))
        out = json.loads(blueprint.render(self.files()))
        self.assertEqual(out["memory"]["write"], ["finance.briefings.drafts"])
        self.assertEqual(out["memory"]["shadowWrite"], [])

    def test_b_two_resolutions_for_one_field_are_refused(self):
        self.edit(OV, lambda d: d["spec"].update(memory={"retentionDays": 30}, resolutions=[
            {"field": "memory.retentionDays", "decisionRef": "decision://example-ltd/a"},
            {"field": "memory.retentionDays", "decisionRef": "decision://example-ltd/b"}]))
        self.assertRejected("conflict:", "more than one resolution")

    def test_b_a_mandate_must_be_a_mandate_reference(self):
        self.edit(IB, lambda d: d["spec"].update(mode="live", mandateRef="system://example-ltd/crm"))
        self.assertRejected("schema:", "mandateRef")

    def test_b_conflicting_rows_for_one_budget_are_refused(self):
        self.edit(OV, lambda d: d["spec"]["budgets"].append({"ref": "budget://finance-operations", "cap": 999, "currency": "GBP", "period": "month"}))
        self.assertRejected("conflict:", "budget://finance-operations")

    def test_b_the_readme_states_what_is_not_checked(self):
        text = " ".join((ROOT / "blueprint-contract/README.md").read_text(encoding="utf-8").split())
        self.assertIn("proves presence only", text)
        self.assertIn("authority is not checked", text)

    # (c) unused documents
    def test_c_render_refuses_an_unused_base(self):
        self.edit(BASE, lambda d: None)
        extra = self.doc(BASE)
        extra["metadata"]["name"] = "unused-base"
        self.put("unused-base.json", extra)
        self.assertEqual(self.errors(), [])  # a valid set ...
        with self.assertRaises(ValueError) as cm:  # ... but render uses one Base, so the extra one is refused
            blueprint.render(self.files())
        self.assertIn("unused", str(cm.exception))
        self.assertIn("unused-base", str(cm.exception))

    # (d) schema agreement and the manifest
    def test_d_an_integer_written_as_1_point_0_is_an_integer(self):
        v = blueprint.SchemaValidator()
        self.assertEqual(list(v.errors(1.0, {"type": "integer"}, "x")), [])
        self.assertTrue(list(v.errors(1.5, {"type": "integer"}, "x")))
        first = blueprint.render(self.files())
        (self.tmp / OV).write_text((self.tmp / OV).read_text(encoding="utf-8").replace('"concurrency": 1,', '"concurrency": 1.0,'), encoding="utf-8")
        self.assertIn("1.0", (self.tmp / OV).read_text(encoding="utf-8"))
        self.assertEqual(self.errors(), [])
        self.assertEqual(json.loads(blueprint.render(self.files()))["limits"], json.loads(first)["limits"])

    def test_d_manifest_refuses_a_release_with_no_release_document(self):
        with self.assertRaises(ValueError) as cm:
            blueprint.manifest(sorted((ROOT / "blueprint-contract/schema").glob("*.json")), ROOT)
        self.assertIn("no Base or Blueprint", str(cm.exception))

    def test_d_manifest_records_the_schemas_it_validated_with(self):
        m = json.loads(blueprint.manifest([EXAMPLES / BASE, EXAMPLES / BP], ROOT))
        recorded = {s["file"]: s["sha256"] for s in m["validatedWith"]["schemas"]}
        self.assertEqual(set(recorded), {"base.schema.json", "blueprint.schema.json", "common.schema.json"})
        for name, h in recorded.items():
            self.assertEqual(h, hashlib.sha256((ROOT / "blueprint-contract/schema" / name).read_bytes()).hexdigest())

    def test_d_the_readme_lists_local_and_provisioning_references(self):
        text = (ROOT / "blueprint-contract/README.md").read_text(encoding="utf-8")
        self.assertIn("Resolved here", text)
        self.assertIn("Resolved at provisioning", text)


class TestMode(Examples):
    """Test mode reaches the test connector and nothing else; every other mode never reaches it."""

    def setUp(self):
        self.tmp = Path(tempfile.mkdtemp(prefix="blueprints-test-mode-"))
        shutil.copy2(EXAMPLES / BASE, self.tmp / BASE)
        for f in (EXAMPLES / "test-mode").glob("*.json"):
            shutil.copy2(f, self.tmp / f.name)

    def rebind(self):
        self.edit(TEST_IB, lambda d: d["spec"].__setitem__("blueprintRef", "checked-actions-test@" + blueprint.digest(self.doc(TEST_BP))))

    def allow(self, name, capability):
        self.edit(name, lambda d: d["spec"]["permissions"]["allow"].append(capability))

    def test_the_example_passes_and_needs_no_mandate(self):
        self.assertEqual(self.errors(), [])
        self.assertNotIn("mandateRef", self.doc(TEST_IB)["spec"])

    def test_render_may_write_to_the_test_connector_only(self):
        out = json.loads(blueprint.render(self.files()))
        self.assertEqual(out["instance"]["mode"], "test")
        self.assertEqual(out["permissions"], {"default": "deny", "allow": ["test-connector.read", "test-connector.write"], "externalWrite": True})
        self.assertEqual([s["id"] for s in out["company"]["systems"]], ["test-connector"])
        self.assertEqual((out["instance"]["secretRefs"], out["company"]["credentialRefs"]), ([], []))

    def test_no_live_memory_scope_is_read_or_written(self):
        memory = json.loads(blueprint.render(self.files()))["memory"]
        self.assertEqual((memory["read"], memory["write"]), ([], []))
        self.assertEqual(memory["shadowWrite"], ["checked-actions.notes"])

    def test_external_write_off_still_removes_the_write(self):
        self.edit(TEST_OV, lambda d: d["spec"]["permissions"].__setitem__("externalWrite", False))
        self.assertEqual(json.loads(blueprint.render(self.files()))["permissions"], {"default": "deny", "allow": ["test-connector.read"], "externalWrite": False})

    def test_a_blueprint_never_mixes_the_test_connector_with_a_real_system(self):
        self.allow(TEST_BP, "crm.read")
        self.rebind()
        self.assertRejected("test-mode:", "crm.read")

    def test_a_lookalike_system_is_not_the_test_connector(self):
        for capability in ("test-connector-2.read", "crm.test-connector.read"):
            with self.subTest(capability=capability):
                self.tearDown()
                self.setUp()
                self.allow(TEST_BP, capability)
                self.rebind()
                self.assertRejected("test-mode:", capability)

    def test_every_other_mode_refuses_a_test_blueprint(self):
        for mode in ("shadow", "read-only", "live"):
            with self.subTest(mode=mode):
                self.edit(TEST_IB, lambda d: d["spec"].update(mode=mode, mandateRef="mandate://example-ltd/finance-0001"))
                self.assertRejected("test-mode:", f"mode {mode}")

    def test_a_real_system_or_endpoint_is_refused(self):
        real = {"id": "crm", "kind": "crm", "endpointRef": "system://example-ltd/crm"}
        test = self.doc(TEST_OV)["spec"]["systems"][0]
        for systems in ([test, real], [real], [], [dict(test, endpointRef=real["endpointRef"])], [dict(test, kind="crm")]):
            with self.subTest(systems=systems):
                self.edit(TEST_OV, lambda d: d["spec"].__setitem__("systems", systems))
                self.assertRejected("test-mode:", "systems")

    def test_a_credential_is_refused(self):
        self.edit(TEST_OV, lambda d: d["spec"]["credentialRefs"].append({"system": "test-connector", "ref": "secretref://example-ltd/finance/crm-read"}))
        self.assertRejected("test-mode:", "credential")


class TestModeOnARealBlueprint(Examples):
    """Test mode takes a real Blueprint and overlay unchanged, and swaps every system for the test connector itself."""

    def setUp(self):
        super().setUp()
        self.edit(IB, lambda d: d["spec"].update(mode="test", secretRefs=[]))

    def out(self):
        return json.loads(blueprint.render(self.files()))

    def test_the_real_documents_pass_unchanged(self):
        self.assertEqual(self.errors(), [])
        self.assertEqual(self.doc(IB)["spec"]["blueprintRef"], json.loads((EXAMPLES / IB).read_text())["spec"]["blueprintRef"])
        for name in (BP, OV):
            self.assertEqual((self.tmp / name).read_bytes(), (EXAMPLES / name).read_bytes())

    def test_the_access_list_per_system_survives(self):
        live = json.loads(blueprint.render([EXAMPLES / n for n in (BASE, BP, OV, IB)]))["permissions"]["allow"]
        self.assertEqual(live, ["crm.read", "documents.draft", "documents.read"])
        self.assertEqual(self.out()["permissions"]["allow"], ["test-connector." + c for c in live])

    def test_no_real_system_endpoint_or_credential_is_left(self):
        out = self.out()
        self.assertEqual(out["company"]["systems"], [{"id": "test-connector", "kind": "test-connector", "endpointRef": "test://example-ltd/connector"}])
        self.assertEqual((out["company"]["credentialRefs"], out["instance"]["secretRefs"]), ([], []))
        text = json.dumps(out)
        for real in ("system://", "secretref://"):
            self.assertNotIn(real, text)

    def test_no_live_memory_scope_is_read_or_written(self):
        memory = self.out()["memory"]
        self.assertEqual((memory["read"], memory["write"]), ([], []))
        self.assertEqual(memory["shadowWrite"], ["finance.briefings.drafts"])

    def test_a_write_is_kept_only_where_every_layer_allows_it(self):
        def writes(d):
            d["spec"]["permissions"]["allow"].append("crm.update")
            d["spec"]["permissions"]["externalWrite"] = True
        self.edit(BP, writes)
        self.rebind()
        self.assertNotIn("test-connector.crm.update", self.out()["permissions"]["allow"])
        self.edit(OV, writes)
        self.assertIn("test-connector.crm.update", self.out()["permissions"]["allow"])
        self.assertNotIn("crm.update", self.out()["permissions"]["allow"])

    def test_a_secret_in_the_binding_is_refused(self):
        self.edit(IB, lambda d: d["spec"].__setitem__("secretRefs", ["secretref://example-ltd/finance/crm-read"]))
        self.assertRejected("test-mode:", "secretRefs")

    def test_every_other_mode_still_names_the_real_systems(self):
        self.edit(IB, lambda d: d["spec"].__setitem__("mode", "shadow"))
        out = self.out()
        self.assertEqual([s["id"] for s in out["company"]["systems"]], ["crm", "documents"])
        self.assertNotIn("test-connector", json.dumps(out))

    def test_the_overlay_cannot_name_the_test_connector(self):
        for system in ({"id": "test-connector", "kind": "crm", "endpointRef": "system://example-ltd/crm"},
                       {"id": "crm-2", "kind": "test-connector", "endpointRef": "system://example-ltd/crm"},
                       {"id": "crm-2", "kind": "crm", "endpointRef": "test://example-ltd/connector"}):
            with self.subTest(system=system):
                self.tearDown()
                self.setUp()
                self.edit(OV, lambda d: d["spec"]["systems"].append(system))
                self.assertRejected("test-mode:", "systems")


class StartTextAndModel(Examples):
    """What the agent is told, and the model it was tested with."""
    TEXT = ["You are the operator. You prepare; people decide.", "Read CORE_RULES.md first.", "A second line with a \u00a3 sign."]
    MODEL = {"provider": "example-provider", "id": "example-model-1.2"}

    def blueprint_with(self, **fields):
        self.edit(BP, lambda d: d["spec"].update(fields))
        self.rebind()

    def out(self):
        return json.loads(blueprint.render(self.files()))

    def test_both_reach_the_rendered_file_in_the_order_written(self):
        self.blueprint_with(startText=self.TEXT, model=self.MODEL)
        self.assertEqual(self.errors(), [])
        self.assertEqual((self.out()["startText"], self.out()["model"]), (self.TEXT, self.MODEL))

    def test_both_reach_it_in_test_mode_too(self):
        self.blueprint_with(startText=self.TEXT, model=self.MODEL)
        self.edit(IB, lambda d: d["spec"].update(mode="test", secretRefs=[]))
        self.assertEqual((self.out()["startText"], self.out()["model"]), (self.TEXT, self.MODEL))

    def test_a_blueprint_without_them_is_valid_noted_and_renders_without_the_keys(self):
        self.assertEqual(self.errors(), [])
        self.assertFalse({"startText", "model"} & set(self.out()))
        buf = io.StringIO()
        with redirect_stdout(buf):
            self.assertEqual(blueprint.main(["validate", str(self.tmp)]), 0)
        self.assertIn("NOTE Blueprint finance-operations: names no startText", buf.getvalue())
        self.assertIn("NOTE Blueprint finance-operations: names no model", buf.getvalue())

    def test_bad_values_are_refused(self):
        for field, value in (("startText", []), ("startText", [""]), ("startText", ["two\nlines"]), ("startText", ["x" * 1001]), ("startText", "text"),
                             ("model", {"provider": "example-provider"}), ("model", {"provider": "example-provider", "id": "latest"}),
                             ("model", {"provider": "example-provider", "id": "example-model-latest"}), ("model", dict(self.MODEL, key="x"))):
            with self.subTest(field=field, value=str(value)[:40]):
                self.tearDown()
                self.setUp()
                self.blueprint_with(**{field: value})
                self.assertRejected("schema:" if "latest" not in str(value) else "unresolved:", field)

    def test_a_secret_in_the_start_text_is_refused(self):
        self.blueprint_with(startText=["Use " + fake("gh" + "p_")])
        self.assertRejected("secret:", "startText")

    def test_another_model_in_the_overlay_needs_a_recorded_decision(self):
        other = {"provider": "example-provider", "id": "example-model-2.0"}
        self.blueprint_with(model=self.MODEL)
        self.edit(OV, lambda d: d["spec"].__setitem__("model", other))
        self.assertRejected("conflict:", "model")
        self.edit(OV, lambda d: d["spec"].__setitem__("resolutions", [{"field": "model", "decisionRef": "decision://example-ltd/model-0001"}]))
        self.assertEqual(self.errors(), [])
        self.assertEqual(self.out()["model"], other)

    def test_the_same_model_needs_no_decision_and_a_needless_one_is_refused(self):
        self.blueprint_with(model=self.MODEL)
        self.edit(OV, lambda d: d["spec"].__setitem__("model", self.MODEL))
        self.assertEqual(self.errors(), [])
        self.edit(OV, lambda d: d["spec"].__setitem__("resolutions", [{"field": "model", "decisionRef": "decision://example-ltd/model-0001"}]))
        self.assertRejected("conflict:", "model")

    def test_the_overlay_may_name_the_model_when_the_blueprint_names_none(self):
        self.edit(OV, lambda d: d["spec"].__setitem__("model", self.MODEL))
        self.assertEqual(self.errors(), [])
        self.assertEqual(self.out()["model"], self.MODEL)


class SecondReview(Examples):
    """The second cross-vendor review: a rendered configuration in a release, and inexact integers."""

    def run_cli(self, *args):
        buf = io.StringIO()
        with redirect_stdout(buf), redirect_stderr(io.StringIO()):
            code = blueprint.main([str(a) for a in args])
        return code, buf.getvalue()

    def release_dir_with(self, rendered_name):
        """The review's path: render the examples, then put the output beside base.json in a release folder."""
        rendered = blueprint.render(self.files())
        rel = self.tmp / "release"
        rel.mkdir()
        shutil.copy2(self.tmp / BASE, rel / BASE)
        shutil.copy2(self.tmp / BP, rel / BP)
        (rel / rendered_name).write_bytes(rendered)
        return rel

    def test_e1_manifest_refuses_the_rendered_configuration(self):
        rel = self.release_dir_with("effective.json")
        out = self.tmp / "manifest.json"
        code, text = self.run_cli("manifest", "--root", self.tmp, "--out", out, rel)
        self.assertEqual(code, 1, text)
        self.assertIn("private:", text)
        self.assertIn("EffectiveConfiguration", text)
        self.assertFalse(out.exists())

    def test_e1_manifest_refuses_the_rendered_configuration_under_any_name(self):
        for name in ("effective.out", "effective"):
            with self.subTest(name=name):
                rel = self.release_dir_with(name)
                code, text = self.run_cli("manifest", "--root", self.tmp, "--out", self.tmp / "m.json", rel)
                self.assertEqual(code, 1, text)
                self.assertIn(f"not releasable: release/{name}", text)
                self.assertFalse((self.tmp / "m.json").exists())
                with self.assertRaises(ValueError) as cm:
                    blueprint.manifest([rel / BASE, rel / BP, rel / name], self.tmp)
                self.assertIn(f"release/{name}", str(cm.exception))
                shutil.rmtree(rel)

    def test_f_manifest_refuses_an_explicit_plain_text_note(self):
        rel = self.release_dir_with("effective.json")
        (rel / "effective.json").unlink()
        (rel / "NOTES.txt").write_text("a note for the release\n", encoding="utf-8")
        code, text = self.run_cli("manifest", "--root", self.tmp, rel / BASE, rel / BP, rel / "NOTES.txt")
        self.assertEqual(code, 1, text)
        self.assertIn("not releasable: release/NOTES.txt", text)
        (rel / "NOTES.txt").rename(rel / "notes.json")
        code, text = self.run_cli("manifest", "--root", self.tmp, rel / BASE, rel / BP, rel / "notes.json")
        self.assertEqual(code, 1, text)
        self.assertIn("unreadable: release/notes.json", text)

    def test_f_manifest_refuses_an_unknown_extension_in_a_folder(self):
        rel = self.release_dir_with("effective.json")
        (rel / "effective.json").unlink()
        (rel / "extra.yaml").write_text("kind: Base\n", encoding="utf-8")
        code, text = self.run_cli("manifest", "--root", self.tmp, rel)
        self.assertEqual(code, 1, text)
        self.assertIn("not releasable: release/extra.yaml is not on the release allow list", text)
        (rel / "extra.yaml").unlink()
        (rel / "nested").mkdir()
        code, text = self.run_cli("manifest", "--root", self.tmp, rel)
        self.assertEqual(code, 1, text)
        self.assertIn("nested is not a regular file", text)
        (rel / "nested").rmdir()
        code, text = self.run_cli("manifest", "--root", self.tmp, rel)
        self.assertEqual(code, 0, text)

    def test_e1_manifest_refuses_any_kind_but_base_and_blueprint(self):
        rel = self.release_dir_with("effective.json")
        (rel / "effective.json").unlink()
        (rel / "other.json").write_text(json.dumps({"apiVersion": blueprint.API_VERSION, "kind": "Something"}), encoding="utf-8")
        with self.assertRaises(ValueError) as cm:
            blueprint.manifest(sorted(rel.iterdir()), self.tmp)
        self.assertIn("not a release document:", str(cm.exception))
        (rel / "other.json").write_text('{"note": "plain JSON, not a schema"}', encoding="utf-8")
        with self.assertRaises(ValueError) as cm:
            blueprint.manifest(sorted(rel.iterdir()), self.tmp)
        self.assertIn("not a release document:", str(cm.exception))

    def test_e1_manifest_still_accepts_base_blueprint_and_schemas(self):
        rel = self.release_dir_with("effective.json")
        (rel / "effective.json").unlink()
        shutil.copytree(ROOT / "blueprint-contract/schema", rel / "schema")
        m = json.loads(blueprint.manifest([*sorted(rel.glob("*.json")), *sorted((rel / "schema").glob("*.json"))], self.tmp))
        self.assertEqual({d["kind"] for d in m["documents"]}, {"Base", "Blueprint"})

    def test_g_the_contracts_own_schemas_are_admitted(self):
        m = json.loads(blueprint.manifest(sorted((ROOT / "blueprint-contract/schema").glob("*.json")) + [EXAMPLES / BASE, EXAMPLES / BP], ROOT))
        listed = {e["path"] for e in m["files"]}
        self.assertEqual({n for n in listed if "/schema/" in n}, {f"blueprint-contract/schema/{n}" for n in blueprint.SCHEMA_FILES})
        self.assertEqual(set(blueprint.SCHEMA_FILES), {f.name for f in (ROOT / "blueprint-contract/schema").glob("*.json")})

    def test_g_an_instance_declaring_schema_is_not_a_release_document(self):
        rel = self.release_dir_with("effective.json")
        (rel / "effective.json").unlink()
        (rel / "data.json").write_text(json.dumps({"$schema": "https://json-schema.org/draft/2020-12/schema", "note": "ordinary data"}), encoding="utf-8")
        code, text = self.run_cli("manifest", "--root", self.tmp, rel)
        self.assertEqual(code, 1, text)
        self.assertIn("not a release document: release/data.json", text)

    def test_g_a_schema_file_must_match_the_pinned_copy_byte_for_byte(self):
        rel = self.release_dir_with("effective.json")
        (rel / "effective.json").unlink()
        shutil.copytree(ROOT / "blueprint-contract/schema", rel / "schema")
        good = (rel / "schema" / "common.schema.json").read_text(encoding="utf-8")
        (rel / "schema" / "common.schema.json").write_text(good.replace("shared definitions", "shared definition"), encoding="utf-8")
        files = [*sorted(rel.glob("*.json")), *sorted((rel / "schema").glob("*.json"))]
        with self.assertRaises(ValueError) as cm:
            blueprint.manifest(files, self.tmp)
        self.assertIn("not a release document: release/schema/common.schema.json", str(cm.exception))
        (rel / "schema" / "common.schema.json").write_text(good, encoding="utf-8")
        (rel / "common.schema.json").write_text(good, encoding="utf-8")  # right bytes, wrong place
        with self.assertRaises(ValueError) as cm:
            blueprint.manifest([*files, rel / "common.schema.json"], self.tmp)
        self.assertIn("not a release document: release/common.schema.json", str(cm.exception))
        (rel / "common.schema.json").unlink()
        blueprint.manifest(files, self.tmp)  # the exact copies are admitted

    def set_concurrency(self, literal, rebind=True):
        text = (self.tmp / BP).read_text(encoding="utf-8")
        self.assertIn('"concurrency": 2,', text)
        (self.tmp / BP).write_text(text.replace('"concurrency": 2,', f'"concurrency": {literal},'), encoding="utf-8")
        if rebind:
            self.rebind()

    def test_e2_a_fraction_that_rounds_to_an_integer_is_refused(self):
        self.set_concurrency("2.0000000000000001")
        self.assertRejected("unreadable:", "2.0000000000000001")
        code, text = self.run_cli("validate", self.tmp)
        self.assertNotEqual(code, 0, text)

    def test_e2_two_and_a_half_is_not_an_integer(self):
        self.set_concurrency("2.5")
        self.assertRejected("schema:", "concurrency")

    def test_e2_one_point_0000000000000002_is_not_an_integer(self):
        self.set_concurrency("1.0000000000000002")
        self.assertRejected("schema:", "concurrency")

    def test_e2_2_point_0_is_still_the_integer_2_with_the_same_digest(self):
        before = blueprint.digest(self.doc(BP))
        self.set_concurrency("2.0", rebind=False)  # the binding keeps the digest of the Blueprint written with 2
        self.assertIn('"concurrency": 2.0,', (self.tmp / BP).read_text(encoding="utf-8"))
        self.assertEqual(self.errors(), [])
        self.assertEqual(blueprint.digest(blueprint.load_json(self.tmp / BP)), before)

    def test_e2_integrality_is_decided_on_the_exact_text(self):
        self.assertEqual(blueprint.parse_json(b"[2.0, 2e0, 20E-1]", "x"), [2, 2, 2])
        self.assertTrue(all(type(v) is int for v in blueprint.parse_json(b"[2.0, 2e0, 20E-1]", "x")))
        self.assertEqual(blueprint.parse_json(b"2.5", "x"), 2.5)
        for bad in (b"2.0000000000000001", b"1e400", b"1e-400"):
            with self.subTest(bad=bad), self.assertRaises(blueprint.LoadError):
                blueprint.parse_json(bad, "x")


class SecurityFloor(Examples):
    """A Blueprint may tighten the contract's minimum controls, never loosen one. Each case weakens one control."""

    def weaken(self, fn):
        self.edit(BP, fn)
        self.rebind()

    def test_dropping_any_required_safety_test_is_refused(self):
        self.assertEqual(self.errors(), [])
        good = self.doc(BP)
        self.assertGreaterEqual(len(blueprint.FLOOR_TESTS), 7)
        for name in sorted(blueprint.FLOOR_TESTS):
            with self.subTest(test=name):
                self.put(BP, good)
                self.weaken(lambda d: d["spec"]["tests"].remove(name))
                self.assertRejected("floor:", name)

    def test_a_limit_above_the_floor_or_not_stated_is_refused(self):
        good = self.doc(BP)
        for key, highest in blueprint.FLOOR_LIMITS.items():
            with self.subTest(limit=key):
                self.put(BP, good)
                self.weaken(lambda d: d["spec"]["limits"].pop(key))
                self.assertTrue(any(key in e for e in self.errors()), self.errors())
                if highest is not None:
                    top = highest * len(good["spec"]["roles"]) if key in blueprint.PER_ROLE else highest
                    self.put(BP, good)
                    self.weaken(lambda d: d["spec"]["limits"].__setitem__(key, top + 1))
                    self.assertRejected("floor:", key)
                    self.put(BP, good)
                    self.weaken(lambda d: d["spec"]["limits"].__setitem__(key, top))
                    self.assertEqual(self.errors(), [])

    @property
    def good(self):
        return self.__dict__.setdefault("_good", self.doc(BP))

    def team_file(self, roles, concurrency, name="finance-operations"):
        """A copy of the example Blueprint with the given roles, obligations owned by the first role, and one limit changed."""
        d = json.loads(json.dumps(self.good))
        d["metadata"]["name"] = name
        d["spec"]["roles"] = roles
        for o in d["spec"]["obligations"]:
            o["ownerRole"] = roles[0]
        d["spec"]["limits"]["concurrency"] = concurrency
        return d

    def errors_for(self, *docs):
        paths = []
        for d in docs:
            fn = f"{d['metadata']['name']}.blueprint.json"
            self.put(fn, d)
            paths.append(self.tmp / fn)
        return blueprint.validate_files([self.tmp / BASE, *paths])[1]

    def test_concurrency_is_per_agent_so_a_team_file_scales_with_its_roles(self):
        self.assertEqual(blueprint.FLOOR_LIMITS["concurrency"], 2)
        three = ["lead", "analyst", "reviewer"]
        # passes: the complete error list is empty
        singles = [self.team_file([n], 1, f"finance-{n}") for n in ("one", "two", "three")]
        self.assertEqual(self.errors_for(*singles), [])
        self.assertEqual(self.errors_for(self.team_file(three, 3)), [])
        self.assertEqual(self.errors_for(self.team_file(three, 6)), [])
        self.assertEqual(self.errors_for(self.team_file(["lead"], 2)), [])
        # refused: only concurrency differs, and the one error is the limit
        self.assertEqual(self.errors_for(self.team_file(["lead"], 3)),
                         ["floor: Blueprint finance-operations: concurrency 3 is above the floor's 2 (2 for each of its 1 roles)"])
        self.assertEqual(self.errors_for(self.team_file(three, 7)),
                         ["floor: Blueprint finance-operations: concurrency 7 is above the floor's 6 (2 for each of its 3 roles)"])

    def test_reading_protected_findings_is_refused(self):
        good = self.doc(BP)
        for scope in ("finance.protected-reviews", "finance.protected-reviews.open"):
            with self.subTest(scope=scope):
                self.put(BP, good)
                self.weaken(lambda d: d["spec"]["memory"]["read"].append(scope))
                self.assertRejected("floor:", scope)

    def test_a_whole_team_read_is_refused_for_one_agent_checked_alone(self):
        """No reviewer is in the set: validate, render and manifest must refuse it without knowing who writes findings."""
        self.weaken(lambda d: d["spec"]["memory"]["read"].append("finance"))
        self.assertRejected("floor: Blueprint finance-operations", "'finance'")
        for fn in (lambda: blueprint.render(self.files()), lambda: blueprint.manifest([self.tmp / BASE, self.tmp / BP], self.tmp)):
            with self.assertRaises(ValueError) as cm:
                fn()
            self.assertIn("floor:", str(cm.exception))

    def test_protected_findings_have_one_place_so_no_wider_named_scope_can_reach_them(self):
        good = self.doc(BP)
        for scope in ("protected-reviews", "finance.audit.protected-reviews", "finance.protected-reviews.open", "protected-reviews.finance"):
            with self.subTest(scope=scope):
                self.put(BP, good)
                self.weaken(lambda d: d["spec"]["memory"]["write"].append(scope))
                self.assertRejected("floor:", scope)

    def test_writing_protected_findings_is_allowed(self):
        self.weaken(lambda d: d["spec"]["memory"]["write"].append("finance.protected-reviews"))
        self.assertEqual(self.errors(), [])

    def test_the_controls_fixed_by_the_schema_cannot_be_weakened(self):
        good = self.doc(BP)
        for path, value in ((("permissions", "default"), "allow"), (("state", "journal"), "optional"), (("state", "memory"), "everything"),
                            (("state", "liveStateInImage"), True), (("floor",), "none"), (("securityFloor",), {"tests": []})):
            with self.subTest(path=path):
                self.put(BP, good)

                def change(d):
                    node = d["spec"]
                    for k in path[:-1]:
                        node = node[k]
                    node[path[-1]] = value
                self.weaken(change)
                self.assertRejected("schema:", path[-1])

    def test_tighter_than_the_floor_passes(self):
        self.weaken(lambda d: (d["spec"]["tests"].append("extra-check"), d["spec"]["limits"].update(concurrency=1, runMinutes=5, runsPerDay=1)))
        self.assertEqual(self.errors(), [])

    def test_an_overlay_cannot_lift_a_limit(self):
        self.edit(OV, lambda d: d["spec"].__setitem__("limits", {"concurrency": 64, "runMinutes": 1440, "runsPerDay": 10000}))
        got = json.loads(blueprint.render(self.files()))["limits"]
        self.assertEqual(got, self.doc(BP)["spec"]["limits"])

    def test_a_weakened_blueprint_is_neither_rendered_nor_released(self):
        self.weaken(lambda d: d["spec"]["tests"].remove("policy-deny"))
        for fn in (lambda: blueprint.render(self.files()), lambda: blueprint.manifest([self.tmp / BASE, self.tmp / BP], self.tmp)):
            with self.assertRaises(ValueError) as cm:
                fn()
            self.assertIn("floor:", str(cm.exception))

    def test_the_manifest_records_the_floor_it_was_checked_against(self):
        got = json.loads(blueprint.manifest([self.tmp / BASE, self.tmp / BP], self.tmp))
        floor = got["validatedWith"]["securityFloor"]
        self.assertEqual(floor, blueprint.security_floor())
        self.assertEqual(floor["limits"]["concurrency"]["max"], 2)
        self.assertEqual(floor["limits"]["concurrency"]["per"], "role")
        self.assertEqual(floor["limits"]["runMinutes"], 60)

    def test_the_readme_states_the_floor_in_full(self):
        text = (ROOT / "blueprint-contract/README.md").read_text(encoding="utf-8").split("## The security floor", 1)[1].split("\n## ", 1)[0]
        for name in blueprint.FLOOR_TESTS:
            self.assertIn(f"`{name}`", text)
        for key, highest in blueprint.FLOOR_LIMITS.items():
            self.assertIn(f"`{key}`" + (f" at most {highest}" if highest is not None else " stated"), text)


class SchemaSubset(unittest.TestCase):
    def setUp(self):
        self.tmp = Path(tempfile.mkdtemp(prefix="blueprint-schema-"))

    def tearDown(self):
        shutil.rmtree(self.tmp, ignore_errors=True)

    def test_an_unsupported_keyword_is_refused_not_ignored(self):
        (self.tmp / "x.schema.json").write_text(json.dumps({"oneOf": [{"type": "string"}]}), encoding="utf-8")
        v = blueprint.SchemaValidator(self.tmp)
        with self.assertRaises(blueprint.SchemaError):
            list(v.errors("a", v.load("x.schema.json"), "x.schema.json"))

    def test_a_final_dollar_means_end_of_input(self):
        v = blueprint.SchemaValidator(self.tmp)
        schema = {"type": "string", "pattern": "^secretref://[a-z]+$"}
        self.assertEqual(list(v.errors("secretref://abc", schema, "x")), [])
        self.assertTrue(list(v.errors("secretref://abc\n", schema, "x")))

    def test_booleans_are_not_integers(self):
        v = blueprint.SchemaValidator(self.tmp)
        self.assertTrue(list(v.errors(True, {"type": "integer"}, "x")))

    def test_every_schema_uses_only_supported_keywords_and_draft_2020_12(self):
        def walk(node):
            if isinstance(node, dict):
                yield node
                for k, v in node.items():
                    if k not in ("properties", "$defs"):
                        yield from walk(v)
                    else:
                        for sub in v.values():
                            yield from walk(sub)
            elif isinstance(node, list):
                for v in node:
                    yield from walk(v)

        for f in sorted((ROOT / "blueprint-contract/schema").glob("*.schema.json")):
            doc = json.loads(f.read_text(encoding="utf-8"))
            self.assertEqual(doc["$schema"], "https://json-schema.org/draft/2020-12/schema", f.name)
            for node in walk(doc):
                self.assertLessEqual(set(node), blueprint.SUPPORTED_KEYWORDS, f.name)


if __name__ == "__main__":
    unittest.main()
