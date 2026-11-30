import copy
from datetime import datetime, timezone
import importlib.util
import json
from pathlib import Path
import tempfile
import unittest

ROOT = Path(__file__).resolve().parents[1]
MODULE = ROOT / 'scripts' / 'cost_probe.py'
spec = importlib.util.spec_from_file_location('cost_probe', MODULE)
mod = importlib.util.module_from_spec(spec)
spec.loader.exec_module(mod)
NOW = datetime(2026, 11, 20, 12, 0, tzinfo=timezone.utc)


class CostProbeTests(unittest.TestCase):
    def setUp(self):
        self.policy = json.loads((ROOT / 'examples' / 'cost_policy.json').read_text())
        self.snapshot = json.loads((ROOT / 'examples' / 'cost_snapshot.json').read_text())

    def check(self):
        return mod.evaluate(self.policy, self.snapshot, NOW)[0]

    def kinds(self):
        return {a['kind'] for a in self.check()}

    def test_cli_clear_is_explicitly_self_attested(self):
        import subprocess
        import sys
        with tempfile.TemporaryDirectory() as folder:
            a = Path(folder) / "policy.json"
            b = Path(folder) / "snapshot.json"
            a.write_text(json.dumps(self.policy))
            b.write_text(json.dumps(self.snapshot))
            result = subprocess.run([sys.executable, str(MODULE), "--policy", str(a),
                                     "--snapshot", str(b), "--now", "2026-11-20T12:00:00Z"],
                                    text=True, capture_output=True)
            self.assertEqual(result.returncode, 0, result.stderr)
            report = json.loads(result.stdout)
            self.assertEqual(report["result"], "CLEAR")
            self.assertIs(report["self_attested_only"], True)

    def test_valid_sample_clear(self):
        alerts, forecasts = mod.evaluate(self.policy, self.snapshot, NOW)
        self.assertEqual(alerts, [])
        self.assertTrue(20 < forecasts['github-actions-hosted'] < 45)

    def test_actual_spend_exceeded(self):
        self.snapshot['services'][0]['billed_spend_to_date'] = 130
        self.assertIn('SPEND_CAP_EXCEEDED', self.kinds())

    def test_forecast_escalates_before_actual_cap(self):
        self.snapshot['services'][0]['runs_last_7d'] = 80
        self.assertIn('FORECAST_CAP_EXCEEDED', self.kinds())

    def test_high_cost_per_run(self):
        self.snapshot['services'][0]['estimated_gross_cost_per_run'] = 3
        self.assertIn('COST_PER_RUN_LIMIT', self.kinds())

    def test_weekly_run_ceiling(self):
        self.snapshot['services'][0]['runs_last_7d'] = 100
        self.assertIn('WEEKLY_RUN_LIMIT', self.kinds())

    def test_run_rate_spike(self):
        self.snapshot['services'][0]['runs_last_7d'] = 20
        self.snapshot['services'][0]['runs_previous_7d'] = 5
        self.assertIn('RUN_RATE_SPIKE', self.kinds())

    def test_unverified_hard_cap(self):
        self.snapshot['services'][0]['hard_stop_verified'] = False
        self.assertIn('HARD_CAP_UNVERIFIED', self.kinds())

    def test_missing_service_not_silent_clear(self):
        self.snapshot['services'] = []
        with self.assertRaisesRegex(ValueError, 'missing or unexpected'):
            self.check()

    def test_unknown_service_not_silent_clear(self):
        self.snapshot['services'].append({'id': 'unapproved-runner'})
        with self.assertRaisesRegex(ValueError, 'missing or unexpected'):
            self.check()

    def test_duplicate_service_rejected(self):
        self.snapshot['services'].append(copy.deepcopy(self.snapshot['services'][0]))
        with self.assertRaisesRegex(ValueError, 'duplicate'):
            self.check()

    def test_missing_data_rejected(self):
        del self.snapshot['services'][0]['billed_spend_to_date']
        with self.assertRaises(ValueError):
            self.check()

    def test_boolean_as_money_rejected(self):
        self.snapshot['services'][0]['billed_spend_to_date'] = True
        with self.assertRaises(ValueError):
            self.check()

    def test_nan_money_rejected(self):
        self.snapshot['services'][0]['billed_spend_to_date'] = float('nan')
        with self.assertRaises(ValueError):
            self.check()

    def test_negative_money_rejected(self):
        self.snapshot['services'][0]['billed_spend_to_date'] = -1
        with self.assertRaises(ValueError):
            self.check()

    def test_bad_run_count_rejected(self):
        self.snapshot['services'][0]['runs_last_7d'] = '11'
        with self.assertRaises(ValueError):
            self.check()

    def test_snapshot_stale(self):
        self.snapshot['captured_at'] = '2026-11-18T10:00:00Z'
        self.snapshot['services'][0]['billing_observed_at'] = '2026-11-18T10:00:00Z'
        self.assertIn('SPEND_SNAPSHOT_STALE', self.kinds())

    def test_billing_data_stale(self):
        self.snapshot['services'][0]['billing_observed_at'] = '2026-11-17T10:00:00Z'
        self.assertIn('BILLING_DATA_STALE', self.kinds())

    def test_future_snapshot_rejected(self):
        self.snapshot['captured_at'] = '2026-11-21T12:00:00Z'
        with self.assertRaises(ValueError):
            self.check()

    def test_invalid_cycle_rejected(self):
        self.snapshot['cycle_end'] = '2026-11-19T12:00:00Z'
        with self.assertRaises(ValueError):
            self.check()

    def test_wrong_project_rejected(self):
        self.snapshot['project'] = 'not-our-project'
        with self.assertRaises(ValueError):
            self.check()

    def test_missing_hard_cap_status_rejected(self):
        del self.snapshot['services'][0]['hard_stop_verified']
        with self.assertRaises(ValueError):
            self.check()

    def test_currency_can_be_gbp_without_fx_conversion(self):
        self.policy['currency'] = 'GBP'
        self.snapshot['currency'] = 'GBP'
        self.assertEqual(self.check(), [])

    def test_unpriced_usage_not_silent_clear(self):
        self.snapshot['services'][0]['estimated_gross_cost_per_run'] = 0
        with self.assertRaisesRegex(ValueError, 'no positive gross'):
            self.check()

    def test_zero_budget_prohibits_spend(self):
        self.policy['services'][0]['approved_cycle_cap'] = 0
        self.assertIn('SPEND_CAP_EXCEEDED', self.kinds())

    def test_missing_inventory_attestation_is_error(self):
        self.policy['inventory_attested'] = False
        with self.assertRaisesRegex(ValueError, 'not been explicitly attested'):
            self.check()

    def test_empty_attested_inventory_is_valid_but_requires_external_identity(self):
        self.policy['services'] = []
        self.snapshot['services'] = []
        self.assertEqual([], self.check())

    def test_no_own_approval_from_snapshot(self):
        self.snapshot['services'][0]['approved_cycle_cap'] = 100000
        self.snapshot['services'][0]['billed_spend_to_date'] = 110
        self.assertIn('SPEND_CAP_EXCEEDED', self.kinds())

    def test_cli_returns_error_when_snapshot_missing(self):
        with tempfile.TemporaryDirectory() as temp:
            p = Path(temp) / 'p.json'
            p.write_text(json.dumps(self.policy))
            rc = mod.main(['--policy', str(p), '--snapshot', str(Path(temp) / 'missing.json'), '--now', NOW.isoformat()])
        self.assertEqual(rc, 2)

    def test_cli_returns_alert_on_anomaly(self):
        with tempfile.TemporaryDirectory() as temp:
            p = Path(temp) / 'p.json'
            s = Path(temp) / 's.json'
            self.snapshot['services'][0]['runs_last_7d'] = 200
            p.write_text(json.dumps(self.policy))
            s.write_text(json.dumps(self.snapshot))
            rc = mod.main(['--policy', str(p), '--snapshot', str(s), '--now', NOW.isoformat()])
        self.assertEqual(rc, 1)


if __name__ == '__main__':
    unittest.main()
