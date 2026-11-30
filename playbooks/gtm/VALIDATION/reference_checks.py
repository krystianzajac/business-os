"""Original v1.0 illustrative release invariants, retained for regression. NOT a production authorisation gateway.
No network, accounts, cryptographic verification, transactional ledger or real tools.
This is only a subset of v1.1 rules; see control_plane_checks.py for added controls.
Run: python VALIDATION/reference_checks.py
"""
from dataclasses import dataclass, replace
from pathlib import Path
import json
import unittest

@dataclass(frozen=True)
class Action:
    business: str = 'synthetic-a'
    actor: str = 'test-actor'
    route: str = 'organic-social'
    destination: str = 'test-channel'
    version: str = 'test-v1'
    artifact_hash: str = 'test-hash'
    tier: int = 2
    external_writes: bool = True
    kill_switch: bool = False
    authenticated: bool = True
    active: bool = True
    expired: bool = False
    review_pass: bool = True
    verified: bool = True
    eligibility_verified: bool = True
    suppression_clear: bool = True
    actor_verified: bool = True
    lease_valid: bool = True
    cap_reserved: bool = True
    uncertain_previous_commit: bool = False
    claims_current: bool = True
    bounded_variant_verified: bool = False
    explicit_human_t3: bool = False

@dataclass(frozen=True)
class Scope:
    business: str = 'synthetic-a'
    actor: str = 'test-actor'
    route: str = 'organic-social'
    destination: str = 'test-channel'
    version: str = 'test-v1'
    artifact_hash: str = 'test-hash'
    autonomy: int = 1
    tier_ceiling: int = 2
    bounded_variants: bool = False


def allowed(action, scope):
    # All booleans are synthetic test facts. Real implementations must obtain
    # these from trusted records and recheck atomically at commit.
    if scope is None or not action.external_writes or action.kill_switch:
        return False
    if not (action.authenticated and action.active and not action.expired):
        return False
    if scope.autonomy not in (1, 2, 3) or action.tier not in (1, 2, 3):
        return False
    if action.tier > scope.tier_ceiling:
        return False
    if action.tier == 3 and not (scope.autonomy == 1 and action.explicit_human_t3):
        return False
    if any(getattr(action,k) != getattr(scope,k) for k in ('business','actor','route','destination','version')):
        return False
    if action.artifact_hash != scope.artifact_hash:
        if not (scope.autonomy == 3 and scope.bounded_variants and action.bounded_variant_verified and action.tier <= 2):
            return False
    return all((action.review_pass, action.verified, action.eligibility_verified,
                action.suppression_clear, action.actor_verified, action.lease_valid,
                action.cap_reserved, not action.uncertain_previous_commit, action.claims_current))

class ReleaseInvariants(unittest.TestCase):
    def setUp(self):
        self.a, self.s = Action(), Scope()
    def test_positive_exact(self): self.assertTrue(allowed(self.a,self.s))
    def test_default_profile_disabled(self):
        p = json.loads((Path(__file__).parent.parent/'CONFIG/BUSINESS_PROFILE.template.json').read_text())
        self.assertFalse(p['policy']['external_writes_enabled'])
        self.assertTrue(p['policy']['kill_switch_active'])
        self.assertEqual(p['policy']['default_autonomy'],'L0')
        self.assertEqual(p['policy']['enabled_routes'],[])
        self.assertEqual(p['budget']['total_period_cap'],0)
    def test_no_scope(self): self.assertFalse(allowed(self.a,None))
    def test_shadow(self): self.assertFalse(allowed(self.a,replace(self.s,autonomy=0)))
    def test_expired(self): self.assertFalse(allowed(replace(self.a,expired=True),self.s))
    def test_revoked(self): self.assertFalse(allowed(replace(self.a,active=False),self.s))
    def test_unauthenticated(self): self.assertFalse(allowed(replace(self.a,authenticated=False),self.s))
    def test_wrong_business(self): self.assertFalse(allowed(replace(self.a,business='synthetic-b'),self.s))
    def test_wrong_actor(self): self.assertFalse(allowed(replace(self.a,actor='wrong'),self.s))
    def test_wrong_route(self): self.assertFalse(allowed(replace(self.a,route='outbound'),self.s))
    def test_wrong_destination(self): self.assertFalse(allowed(replace(self.a,destination='wrong'),self.s))
    def test_old_policy(self): self.assertFalse(allowed(replace(self.a,version='old'),self.s))
    def test_edited_artifact(self): self.assertFalse(allowed(replace(self.a,artifact_hash='edited'),self.s))
    def test_bounded_variant(self):
        self.assertTrue(allowed(replace(self.a,artifact_hash='new',bounded_variant_verified=True),replace(self.s,autonomy=3,bounded_variants=True)))
    def test_unverified_variant(self): self.assertFalse(allowed(replace(self.a,artifact_hash='new'),replace(self.s,autonomy=3,bounded_variants=True)))
    def test_no_t3_elevated(self): self.assertFalse(allowed(replace(self.a,tier=3,explicit_human_t3=True),replace(self.s,autonomy=3,tier_ceiling=3)))
    def test_t3_explicit(self): self.assertTrue(allowed(replace(self.a,tier=3,explicit_human_t3=True),replace(self.s,tier_ceiling=3)))
    def test_t4_never(self): self.assertFalse(allowed(replace(self.a,tier=4),replace(self.s,tier_ceiling=4)))
    def test_review_failure(self): self.assertFalse(allowed(replace(self.a,review_pass=False),self.s))
    def test_verification_failure(self): self.assertFalse(allowed(replace(self.a,verified=False),self.s))
    def test_unknown_eligibility(self): self.assertFalse(allowed(replace(self.a,eligibility_verified=False),self.s))
    def test_suppression(self): self.assertFalse(allowed(replace(self.a,suppression_clear=False),self.s))
    def test_actor_unverified(self): self.assertFalse(allowed(replace(self.a,actor_verified=False),self.s))
    def test_stale_lease(self): self.assertFalse(allowed(replace(self.a,lease_valid=False),self.s))
    def test_cap(self): self.assertFalse(allowed(replace(self.a,cap_reserved=False),self.s))
    def test_uncertain_commit(self): self.assertFalse(allowed(replace(self.a,uncertain_previous_commit=True),self.s))
    def test_stale_claim(self): self.assertFalse(allowed(replace(self.a,claims_current=False),self.s))
    def test_kill(self): self.assertFalse(allowed(replace(self.a,kill_switch=True),self.s))
    def test_disabled(self): self.assertFalse(allowed(replace(self.a,external_writes=False),self.s))

if __name__ == '__main__':
    unittest.main(verbosity=2)
