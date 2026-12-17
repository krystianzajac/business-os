import copy
import importlib.util
import json
from pathlib import Path
import tempfile
import unittest

ROOT = Path(__file__).resolve().parents[1]
SPEC = importlib.util.spec_from_file_location("bootstrap_probe", ROOT / "scripts/bootstrap_probe.py")
MOD = importlib.util.module_from_spec(SPEC)
SPEC.loader.exec_module(MOD)


class BootstrapProbeTests(unittest.TestCase):
    def make_record(self, platforms=None):
        platforms = platforms or ["web"]
        return {
            "schema_version": 1, "project_id": "widget", "company_legal_entity": "Example Holdings Ltd",
            "repository": "example/widget", "authority_ref": "protected-policy:approved-revision-7",
            "platforms": platforms, "temp_space_budget_gb": 20,
            "controls": {x: {"status": "verified", "proof_ref": "trusted-externally-verified-evidence:run-123"}
                         for x in MOD.COMMON + MOD.STAGING + MOD.PRODUCTION + MOD.IOS + MOD.ANDROID}
        }

    def test_template_is_valid_but_unready(self):
        x = json.loads((ROOT.parent / "FORMS/PROJECT_SETUP_RECORD.json").read_text())
        with self.assertRaises(ValueError):
            MOD.evaluate(x, "develop")

    def test_ready_develop_is_explicitly_self_attested(self):
        x = self.make_record()
        r = MOD.evaluate(x, "develop")
        self.assertEqual(r["status"], "READY_SELF_ATTESTED")
        self.assertTrue(r["self_attested_only"])

    def test_missing_company_boundary_is_not_ready(self):
        x = self.make_record()
        del x["controls"]["company_boundary"]
        self.assertEqual(MOD.evaluate(x, "develop")["status"], "INCOMPLETE")

    def test_missing_budget_is_not_ready(self):
        x = self.make_record()
        x["controls"]["spend_envelope"]["status"] = "pending"
        self.assertEqual(MOD.evaluate(x, "develop")["status"], "INCOMPLETE")

    def test_disk_budget_is_required_for_develop(self):
        for value in (None, 0, -1, "20", True, float("nan"), float("inf")):
            x = self.make_record()
            x["temp_space_budget_gb"] = value
            self.assertEqual(MOD.evaluate(x, "develop")["status"], "INCOMPLETE", value)
        for change in ("pending", "not_applicable"):
            x = self.make_record()
            x["controls"]["disk_budget"] = {"status": change, "reason": "there is plenty of space here"}
            self.assertEqual(MOD.evaluate(x, "develop")["status"], "INCOMPLETE")
        x = self.make_record()
        del x["temp_space_budget_gb"], x["controls"]["disk_budget"]
        self.assertEqual(MOD.evaluate(x, "develop")["status"], "INCOMPLETE")

    def test_verified_without_proof_is_not_ready(self):
        x = self.make_record()
        x["controls"]["agent_isolation"]["proof_ref"] = ""
        self.assertIn("agent_isolation", [y["control"] for y in MOD.evaluate(x, "develop")["issues"]])

    def test_not_applicable_cannot_excuse_protected_ci(self):
        x = self.make_record()
        x["controls"]["required_ci"] = {"status": "not_applicable", "reason": "No infrastructure was provisioned"}
        self.assertEqual(MOD.evaluate(x, "staging")["status"], "INCOMPLETE")

    def test_ios_build_required_only_if_ios_targeted(self):
        x = self.make_record(["ios", "android"])
        del x["controls"]["ios_headless_signed_upload"]
        self.assertEqual(MOD.evaluate(x, "staging")["status"], "INCOMPLETE")
        self.assertEqual(MOD.evaluate(x, "develop")["status"], "READY_SELF_ATTESTED")

    def test_missing_protected_da_finding_gate_cannot_ship(self):
        x = self.make_record()
        del x["controls"]["protected_critical_da_findings_gate"]
        self.assertEqual(MOD.evaluate(x,"production")["status"],"INCOMPLETE")

    def test_missing_independent_review_attestation_cannot_ship(self):
        x = self.make_record()
        x["controls"]["independent_review_evidence_gate"]["status"]="blocked"
        self.assertEqual(MOD.evaluate(x,"production")["status"],"INCOMPLETE")

    def test_missing_required_security_scan_is_not_ready_to_stage(self):
        x = self.make_record()
        del x["controls"]["required_security_scans"]
        self.assertEqual(MOD.evaluate(x, "staging")["status"], "INCOMPLETE")

    def test_missing_post_release_vulnerability_monitor_is_not_ready(self):
        x = self.make_record()
        x["controls"]["scheduled_vulnerability_monitor"]["status"] = "pending"
        self.assertEqual(MOD.evaluate(x, "production")["status"], "INCOMPLETE")

    def test_alert_delivery_cannot_be_not_applicable(self):
        x = self.make_record()
        x["controls"]["security_alert_delivery"] = {"status":"not_applicable", "reason":"Nobody is currently monitoring alerts"}
        self.assertEqual(MOD.evaluate(x, "production")["status"], "INCOMPLETE")

    def test_android_signed_upload_required_if_android_targeted(self):
        x = self.make_record(["android"])
        x["controls"]["android_headless_internal_upload"]["status"] = "blocked"
        self.assertEqual(MOD.evaluate(x, "production")["status"], "INCOMPLETE")

    def test_restoration_required_unless_explained_stateless(self):
        x = self.make_record()
        x["controls"]["restore_drill"] = {"status": "not_applicable", "reason": "Static content only; no state or customer files"}
        self.assertEqual(MOD.evaluate(x, "production")["status"], "READY_SELF_ATTESTED")
        x["controls"]["restore_drill"]["reason"] = "none"
        self.assertEqual(MOD.evaluate(x, "production")["status"], "INCOMPLETE")

    def test_cannot_self_declared_na_company_boundary(self):
        x = self.make_record()
        x["controls"]["company_boundary"] = {"status": "not_applicable", "reason": "Personal sandbox without a company entity"}
        self.assertEqual(MOD.evaluate(x, "develop")["status"], "INCOMPLETE")

    def test_duplicate_platforms_are_invalid(self):
        x = self.make_record(["ios", "ios"])
        with self.assertRaises(ValueError):
            MOD.evaluate(x, "staging")

    def test_unknown_platform_invalid(self):
        x = self.make_record(["quantum"])
        with self.assertRaises(ValueError):
            MOD.evaluate(x, "develop")

    def test_placeholder_owner_authority_invalid(self):
        x = self.make_record()
        x["authority_ref"] = "CHANGE_ME"
        with self.assertRaises(ValueError):
            MOD.evaluate(x, "develop")

    def test_invalid_status_fails_closed(self):
        x = self.make_record()
        x["controls"]["company_boundary"]["status"] = "in_progress"
        with self.assertRaises(ValueError):
            MOD.evaluate(x, "develop")

    def test_unknown_release_mode_fails_closed(self):
        x = self.make_record()
        x["release_mode"] = "skip_checks"
        with self.assertRaises(ValueError):
            MOD.evaluate(x, "production")

    def test_elevated_without_external_owner_decision_is_incomplete(self):
        x = self.make_record()
        x["release_mode"] = "lead_held_keys_accepted"
        x["elevated_data_class"] = "low_sensitivity"
        self.assertIn("elevated_owner_decision", [r["control"] for r in MOD.evaluate(x, "production")["issues"]])

    def test_elevated_github_issue_url_is_accepted_as_the_decision_reference(self):
        x = self.make_record()
        x["release_mode"] = "lead_held_keys_accepted"
        x["elevated_decision_ref"] = "https://github.com/example/project/issues/12"
        x["elevated_data_class"] = "low_sensitivity"
        self.assertNotIn("elevated_owner_decision", [r["control"] for r in MOD.evaluate(x, "production")["issues"]])

    def test_elevated_decision_reference_placeholder_is_refused(self):
        x = self.make_record()
        x["release_mode"] = "lead_held_keys_accepted"
        x["elevated_decision_ref"] = "https://github.com/example/project/issues/TODO"
        x["elevated_data_class"] = "low_sensitivity"
        self.assertIn("elevated_owner_decision", [r["control"] for r in MOD.evaluate(x, "production")["issues"]])

    def test_elevated_unsupported_data_class_is_incomplete(self):
        x = self.make_record()
        x["release_mode"] = "lead_held_keys_accepted"
        x["elevated_decision_ref"] = "owner-controlled-decision:123456"
        x["elevated_data_class"] = "regulated_data"
        self.assertIn("elevated_data_class", [r["control"] for r in MOD.evaluate(x, "production")["issues"]])

    def test_named_customer_data_requires_each_independent_evidence_reference(self):
        x = self.make_record()
        x["release_mode"] = "lead_held_keys_accepted"
        x["elevated_decision_ref"] = "owner-controlled-decision:123456"
        x["elevated_data_class"] = "named_production_customer_data"
        fields = (
            "elevated_named_data_class", "elevated_allowed_customers_ref",
            "elevated_excluded_customers_ref", "elevated_exclusion_enforcement_ref",
            "elevated_read_only_access_proof_ref", "elevated_offsite_backup_ref",
            "elevated_restore_proof_ref",
        )
        for field in fields:
            with self.subTest(field=field):
                self.assertIn(field, [r["control"] for r in MOD.evaluate(x, "production")["issues"]])
            x[field] = "owner-controlled-evidence:123456"
        x["elevated_named_data_class"] = "standard customer contacts"
        result = MOD.evaluate(x, "production")
        self.assertEqual(result["status"], "READY_SELF_ATTESTED")
        self.assertEqual(result["release_assurance"], "RELEASE_NOT_ENFORCED")
        self.assertTrue(result["self_attested_only"])
        del x["elevated_restore_proof_ref"]
        self.assertIn("elevated_restore_proof_ref", [r["control"] for r in MOD.evaluate(x, "production")["issues"]])

    def test_named_customer_data_cannot_include_excluded_classes(self):
        x = self.make_record()
        x["release_mode"] = "lead_held_keys_accepted"
        x["elevated_data_class"] = "named_production_customer_data"
        x["elevated_named_data_class"] = "regulated health records"
        self.assertIn("elevated_data_class", [r["control"] for r in MOD.evaluate(x, "production")["issues"]])

    def test_elevated_with_attested_fields_still_not_release_enforced(self):
        x = self.make_record()
        x["release_mode"] = "lead_held_keys_accepted"
        x["elevated_decision_ref"] = "owner-controlled-decision:123456"
        x["elevated_data_class"] = "low_sensitivity"
        r = MOD.evaluate(x, "production")
        self.assertEqual(r["status"], "READY_SELF_ATTESTED")
        self.assertEqual(r["release_assurance"], "RELEASE_NOT_ENFORCED")
        self.assertTrue(r["self_attested_only"])

    def test_cli_exit_codes(self):
        x = self.make_record(["ios"])
        with tempfile.TemporaryDirectory() as tmp:
            p = Path(tmp) / "setup.json"
            p.write_text(json.dumps(x))
            self.assertEqual(MOD.main([str(p), "--phase", "production"]), 0)
            del x["controls"]["ios_testflight_install"]
            p.write_text(json.dumps(x))
            self.assertEqual(MOD.main([str(p), "--phase", "production"]), 1)
            p.write_text("{invalid json")
            self.assertEqual(MOD.main([str(p), "--phase", "production"]), 2)


if __name__ == "__main__":
    unittest.main()
