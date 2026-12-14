import copy
from datetime import datetime, timezone, timedelta
import importlib.util
import json
from pathlib import Path
import tempfile
import unittest

ROOT=Path(__file__).resolve().parents[1]
SPEC=importlib.util.spec_from_file_location('security_probe',ROOT/'scripts/security_probe.py')
MOD=importlib.util.module_from_spec(SPEC)
SPEC.loader.exec_module(MOD)
REV='a'*40
NOW=datetime(2026,11,21,13,0,tzinfo=timezone.utc)

class SecurityProbeTests(unittest.TestCase):
    def setUp(self):
        self.policy=json.loads((ROOT/'examples/security_policy.json').read_text())
        self.snapshot=json.loads((ROOT/'examples/security_snapshot.json').read_text())
    def runpr(self):
        return MOD.evaluate(self.policy,self.snapshot,'pr',expected_revision=REV,now=NOW)
    def runscheduled(self):
        return MOD.evaluate(self.policy,self.snapshot,'scheduled',now=NOW)
    def causes(self,result):
        return [x['reason'] for x in result['alerts']]
    def test_pr_baseline_is_explicitly_untrusted(self):
        x=self.runpr(); self.assertEqual(x['status'],'CLEAR_SELF_ATTESTED');self.assertTrue(x['self_attested_only'])
    def test_scheduled_baseline(self):
        self.assertEqual(self.runscheduled()['status'],'CLEAR_SELF_ATTESTED')
    def test_missing_required_check_alerts(self):
        del self.snapshot['checks']['pr-secrets']; self.assertIn('MISSING_SCAN',self.causes(self.runpr()))
    def test_missing_feed_not_zero_findings(self):
        del self.snapshot['checks']['daily-deployed-advisories'];self.assertIn('MISSING_SCAN',self.causes(self.runscheduled()))
    def test_failed_scan_alerts(self):
        self.snapshot['checks']['pr-secrets']['status']='error';self.assertIn('SCAN_NOT_PASSING',self.causes(self.runpr()))
    def test_skipped_scan_alerts(self):
        self.snapshot['checks']['pr-secrets']['status']='skipped';self.assertIn('SCAN_NOT_PASSING',self.causes(self.runpr()))
    def test_unknown_status_cannot_be_green(self):
        self.snapshot['checks']['pr-secrets']['status']='whatever';self.assertIn('INVALID_STATUS',self.causes(self.runpr()))
    def test_stale_scheduled_scan_alerts(self):
        self.snapshot['checks']['daily-deployed-advisories']['completed_at']='2026-11-18T12:00:00Z';self.assertIn('STALE_SCAN',self.causes(self.runscheduled()))
    def test_future_timestamp_alerts(self):
        self.snapshot['checks']['pr-secrets']['completed_at']='2026-11-22T12:00:00Z';self.assertIn('FUTURE_TIMESTAMP',self.causes(self.runpr()))
    def test_no_timezone_alerts(self):
        self.snapshot['checks']['pr-secrets']['completed_at']='2026-11-21T12:00:00';self.assertIn('INVALID_TIMESTAMP',self.causes(self.runpr()))
    def test_wrong_revision_alerts(self):
        self.snapshot['checks']['pr-secrets']['revision']='b'*40;self.assertIn('WRONG_REVISION',self.causes(self.runpr()))
    def test_no_revision_refuses_evaluation(self):
        with self.assertRaises(ValueError): MOD.evaluate(self.policy,self.snapshot,'pr',now=NOW)
    def test_missing_report_reference_alerts(self):
        self.snapshot['checks']['pr-secrets']['report_ref']='';self.assertIn('NO_REPORT_EVIDENCE',self.causes(self.runpr()))
    def test_missing_finding_count_alerts(self):
        del self.snapshot['checks']['pr-secrets']['blocking_findings'];self.assertIn('MISSING_FINDING_COUNT',self.causes(self.runpr()))
    def test_findings_alert_even_if_status_says_pass(self):
        self.snapshot['checks']['pr-secrets']['blocking_findings']=2;self.assertIn('UNRESOLVED_BLOCKING_FINDINGS',self.causes(self.runpr()))
    def test_boolean_finding_count_invalid(self):
        self.snapshot['checks']['pr-secrets']['blocking_findings']=False;self.assertIn('MISSING_FINDING_COUNT',self.causes(self.runpr()))
    def test_duplicate_policy_check_rejected(self):
        self.policy['checks'].append(copy.deepcopy(self.policy['checks'][0]));
        with self.assertRaises(ValueError): self.runpr()
    def test_empty_policy_rejected(self):
        self.policy['checks']=[]
        with self.assertRaises(ValueError): self.runpr()
    def test_policy_without_post_deploy_checks_is_invalid(self):
        self.policy['checks']=[x for x in self.policy['checks'] if x['mode']=='pr']
        with self.assertRaises(ValueError): self.runpr()
    def test_policy_without_pr_checks_is_invalid(self):
        self.policy['checks']=[x for x in self.policy['checks'] if x['mode']=='scheduled']
        with self.assertRaises(ValueError): self.runscheduled()
    def test_missing_deployed_inventory_reference_not_clean(self):
        self.snapshot['checks']['daily-deployed-advisories']['revision']=''
        self.assertIn('MISSING_REVISION_OR_INVENTORY',self.causes(self.runscheduled()))

    def test_no_matching_mode_rejected(self):
        self.policy['checks']=[x for x in self.policy['checks'] if x['mode']=='scheduled']
        with self.assertRaises(ValueError): self.runpr()
    def test_policy_mismatch_rejected(self):
        self.policy['project_id']='other'
        with self.assertRaises(ValueError): self.runpr()
    def test_bad_policy_age_rejected(self):
        self.policy['checks'][0]['max_age_hours']=0
        with self.assertRaises(ValueError): self.runpr()
    def test_missing_snapshot_status_alerts(self):
        del self.snapshot['checks']['pr-secrets']['status']
        self.assertIn('SCAN_NOT_PASSING',self.causes(self.runpr()))
    def test_cli_error_missing_revision(self):
        with tempfile.TemporaryDirectory() as d:
            a=Path(d)/'policy.json';b=Path(d)/'snapshot.json'
            a.write_text(json.dumps(self.policy));b.write_text(json.dumps(self.snapshot))
            self.assertEqual(MOD.main([str(a),str(b),'--mode','pr']),2)
    def test_cli_alert_nonzero(self):
        with tempfile.TemporaryDirectory() as d:
            a=Path(d)/'policy.json';b=Path(d)/'snapshot.json'
            a.write_text(json.dumps(self.policy))
            self.snapshot['checks']['pr-secrets']['status']='error'
            b.write_text(json.dumps(self.snapshot))
            self.assertEqual(MOD.main([str(a),str(b),'--mode','pr','--revision',REV]),1)
    def test_negative_age_bool_rejected(self):
        self.policy['checks'][0]['max_age_hours']=True
        with self.assertRaises(ValueError): self.runpr()

if __name__=='__main__':unittest.main()
