import copy
import importlib.util
import json
from pathlib import Path
import unittest

ROOT=Path(__file__).resolve().parents[1]
SPEC=importlib.util.spec_from_file_location("operational_assurance_probe", ROOT / "scripts/operational_assurance_probe.py")
MOD=importlib.util.module_from_spec(SPEC)
SPEC.loader.exec_module(MOD)

class OperationalAssuranceTests(unittest.TestCase):
    def good(self, personal=True):
        return {"schema_version":1,"project_id":"example-service-prod", "release_sha":"abc123def456789", "personal_data":personal,
                "controls":{n:{"status":"verified","proof_ref":"provider://independent-evidence/2026-11-22"}
                            for n in MOD.BASE+MOD.PRIVACY}}
    def test_template_pending(self):
        d=json.loads((ROOT.parent/"TEMPLATES/OPERATIONAL_ASSURANCE_RECORD.json").read_text())
        self.assertRaises(ValueError, MOD.evaluate, d)
    def test_complete_is_never_enforcement(self):
        r=MOD.evaluate(self.good());self.assertEqual(r["status"],"READY_SELF_ATTESTED")
        self.assertFalse(r["externally_enforced"])
    def test_missing_independent_audit_custody_blocks(self):
        d=self.good(); del d["controls"]["independent_audit_custody"]
        self.assertEqual(MOD.evaluate(d)["status"],"INCOMPLETE")
    def test_missing_collector_failure_alert_blocks(self):
        d=self.good();d["controls"]["log_collection_failure_alert"]["status"]="pending"
        self.assertEqual(MOD.evaluate(d)["status"],"INCOMPLETE")
    def test_missing_error_owner_blocks(self):
        d=self.good();d["controls"]["error_event_and_owner"]["proof_ref"]=""
        self.assertEqual(MOD.evaluate(d)["status"],"INCOMPLETE")
    def test_missing_restore_proof_blocks(self):
        d=self.good();del d["controls"]["isolated_restore_proof"]
        self.assertEqual(MOD.evaluate(d)["status"],"INCOMPLETE")
    def test_missing_privacy_checks_block(self):
        for name in MOD.PRIVACY:
            d=self.good();del d["controls"][name]
            with self.subTest(name=name):self.assertEqual(MOD.evaluate(d)["status"],"INCOMPLETE")
    def test_no_personal_data_omits_privacy_specific_not_recovery(self):
        d=self.good(False)
        for x in MOD.PRIVACY: del d["controls"][x]
        self.assertEqual(MOD.evaluate(d)["status"],"READY_SELF_ATTESTED")
        del d["controls"]["offsite_backup_isolation"]
        self.assertEqual(MOD.evaluate(d)["status"],"INCOMPLETE")
    def test_unknown_personal_data_rejected(self):
        d=self.good();d["personal_data"]="unknown"
        self.assertRaises(ValueError,MOD.evaluate,d)
    def test_placeholder_evidence_rejected(self):
        d=self.good();d["controls"]["audit_events"]["proof_ref"]="TODO get evidence"
        self.assertEqual(MOD.evaluate(d)["status"],"INCOMPLETE")
    def test_wrong_schema_rejected(self):
        d=self.good();d["schema_version"]=True
        self.assertRaises(ValueError,MOD.evaluate,d)
    def test_not_applicable_cannot_disarm_privacy(self):
        d=self.good();d["controls"]["vendor_ai_transfer_review"]={"status":"not_applicable","reason":"No vendors"}
        self.assertEqual(MOD.evaluate(d)["status"],"INCOMPLETE")

if __name__ == "__main__":
    unittest.main()
