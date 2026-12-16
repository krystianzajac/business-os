"""v6.6 wording contracts; no claim of live external enforcement."""
import unittest
from pathlib import Path
R=Path(__file__).resolve().parents[2]

class V66ContractTests(unittest.TestCase):
    def test_token_scrub_precedes_pr_object_inspection(self):
        s=(R/'CONTROL/examples/risk-tier-base-only.yml').read_text()
        self.assertLess(s.index('git config --local --unset-all'),s.index('head_sha="$(git rev-parse'))
        self.assertIn("trap 'git config --local --unset-all",s)
        self.assertIn('Checkout token header still present',s)

    def test_owner_decision_examples_are_outside_lead_control(self):
        s=(R/'OPERATIONS/ELEVATED_MODE.md').read_text()
        for phrase in ('authenticated mailbox','Git identity','cannot edit','Confirm effective access'):
            self.assertIn(phrase,s)

    def test_named_data_exception_is_narrow_and_requires_restore(self):
        s=(R/'OPERATIONS/ELEVATED_MODE.md').read_text()
        for phrase in ('specifically named class','read-only production data access',
                       'named protected customers','restore drill','contracts'):
            self.assertIn(phrase,s)
