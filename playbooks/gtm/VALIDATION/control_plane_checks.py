"""Synthetic, in-memory reference model. No production security or provider integration.
Run with Python standard library. Locks simulate a single authoritative writer only.
"""
from dataclasses import dataclass, replace, asdict
from threading import Lock, Thread, Barrier
from hashlib import sha256
import json
import unittest

@dataclass(frozen=True)
class Envelope:
    action: str = 'a1'
    business: str = 'demo'
    actor: str = 'sender'
    route: str = 'email'
    destination: str = 'account'
    recipient: str = 'customer-a'
    content: str = 'hash-copy'
    offer: str = 'offer-a'
    schedule: str = 'window-a'
    currency: str = 'GBP'
    exposure: int = 20
    epoch: int = 1
    tier: int = 2
    use: str = 'row-1'
    fence: int = 1

    def digest(self):
        return sha256(json.dumps(asdict(self), sort_keys=True, separators=(',', ':'), allow_nan=False).encode()).hexdigest()

@dataclass(frozen=True)
class Approval:
    digest: str
    mode: str = 'EXACT'
    level: int = 1
    use: str = 'row-1'
    active: bool = True
    epoch: int = 1
    max_exposure: int = 60
    max_uses: int = 1
    permitted_route: str = 'email'
    permitted_actor: str = 'sender'
    permitted_destination: str = 'account'
    permitted_offer: str = 'offer-a'
    permitted_schedule: str = 'window-a'
    approved_content: str = 'hash-copy'
    permitted_recipients: tuple = ('customer-a', 'other')

@dataclass(frozen=True)
class Review:
    digest: str
    author: str = 'author'
    da: str = 'da'
    verifier: str = 'verifier'
    passed: bool = True

class Gateway:
    def __init__(self):
        self.lock = Lock(); self.epoch = 1; self.fence = 1; self.stop = False
        self.global_cap = 100; self.route_caps = {'email': 80, 'ads': 80}
        self.records = {}; self.uses = set(); self.contacts = set(); self.suppressed = set()
        self.realised = 0; self.route_realised = {}; self.approval_spent = {}; self.restored = True; self.provider_bound = True
        self.revoked = set(); self.time_trusted = True

    def eligible(self, e, a, r):
        if self.stop or not self.restored or not self.time_trusted or not a.active or a in self.revoked: return False
        if e.business != 'demo' or e.currency != 'GBP' or e.route not in self.route_caps: return False
        if (e.actor,e.route,e.destination,e.offer,e.schedule) != (a.permitted_actor,a.permitted_route,a.permitted_destination,a.permitted_offer,a.permitted_schedule): return False
        if type(e.exposure) is not int or e.exposure < 0 or e.exposure > a.max_exposure: return False
        if type(e.tier) is not int or e.tier not in (1,2,3) or e.epoch != self.epoch or a.epoch != self.epoch or e.fence != self.fence: return False
        if e.recipient in self.suppressed or not self.provider_bound: return False
        if not r.passed or len({r.author,r.da,r.verifier}) != 3 or r.digest != e.digest(): return False
        if a.level not in (1,2,3) or a.mode not in ('EXACT','STANDING'): return False
        if e.tier == 3 and not (a.mode == 'EXACT' and a.level == 1): return False
        if a.mode == 'EXACT': return a.digest == e.digest() and a.use == e.use
        return a.level in (2,3) and e.tier <= 2 and e.recipient in a.permitted_recipients and (a.level == 3 or e.content == a.approved_content)

    def reserve(self,e,a,r):
        with self.lock:
            if e.action in self.records: return False # caller must read existing record
            if not self.eligible(e,a,r): return False
            if (a,e.use) in self.uses or e.recipient in self.contacts: return False
            if sum(x[0]==a for x in self.uses) >= a.max_uses: return False
            opened = [x[0] for x in self.records.values() if x[1] in ('RESERVED','DISPATCHING','UNKNOWN')]
            committed_for_approval = sum(x[0].exposure for x in self.records.values() if x[2]==a and x[1] in ('RESERVED','DISPATCHING','UNKNOWN'))
            if self.approval_spent.get(a,0)+committed_for_approval+e.exposure > a.max_exposure: return False
            if self.realised+sum(x.exposure for x in opened)+e.exposure > self.global_cap: return False
            if self.route_realised.get(e.route,0)+sum(x.exposure for x in opened if x.route==e.route)+e.exposure > self.route_caps[e.route]: return False
            self.records[e.action]=(e,'RESERVED',a,r); self.uses.add((a,e.use)); self.contacts.add(e.recipient); return True

    def dispatch(self,action):
        with self.lock:
            e,status,a,r=self.records[action]
            if status!='RESERVED' or not self.eligible(e,a,r): return False
            self.records[action]=(e,'DISPATCHING',a,r); return True

    def unknown(self,action):
        with self.lock:
            e,status,a,r=self.records[action]; assert status=='DISPATCHING'; self.records[action]=(e,'UNKNOWN',a,r)

    def confirm(self,action,actual):
        with self.lock:
            e,status,a,r=self.records[action]; assert status in ('DISPATCHING','UNKNOWN'); assert type(actual) is int and 0<=actual<=e.exposure
            self.realised+=actual; self.route_realised[e.route]=self.route_realised.get(e.route,0)+actual; self.approval_spent[a]=self.approval_spent.get(a,0)+actual
            self.records[action]=(e,'CONFIRMED',a,r)

class AdversarialTests(unittest.TestCase):
    def setUp(self): self.g=Gateway(); self.e=Envelope(); self.a=Approval(self.e.digest()); self.r=Review(self.e.digest())
    def reserve(self,e=None,a=None,r=None):
        e=e or self.e; return self.g.reserve(e,a or Approval(e.digest(),use=e.use,permitted_route=e.route),r or Review(e.digest()))
    def test_positive(self): self.assertTrue(self.reserve()); self.assertTrue(self.g.dispatch('a1'))
    def test_replayed_action(self): self.assertTrue(self.reserve()); self.assertFalse(self.reserve())
    def test_exact_different_action(self): self.assertTrue(self.reserve()); self.assertFalse(self.reserve(replace(self.e,action='a2'),self.a))
    def test_exact_modified_recipient(self): self.assertFalse(self.reserve(replace(self.e,recipient='other'),self.a))
    def test_exact_modified_offer(self): self.assertFalse(self.reserve(replace(self.e,offer='other'),self.a))
    def test_exact_modified_schedule(self): self.assertFalse(self.reserve(replace(self.e,schedule='other'),self.a))
    def test_stale_review(self): self.assertFalse(self.reserve(replace(self.e,content='new'),r=self.r))
    def test_l1_standing(self): self.assertFalse(self.reserve(a=replace(self.a,mode='STANDING')))
    def test_l2_approved_repeat(self): self.assertTrue(self.reserve(a=replace(self.a,mode='STANDING',level=2)))
    def test_l2_novel(self): self.assertFalse(self.reserve(replace(self.e,content='new'),replace(self.a,mode='STANDING',level=2)))
    def test_l3_reviewed_variant(self): self.assertTrue(self.reserve(replace(self.e,content='new'),replace(self.a,mode='STANDING',level=3)))
    def test_standing_unapproved_audience(self): self.assertFalse(self.reserve(replace(self.e,recipient='outside'),replace(self.a,mode='STANDING',level=3)))
    def test_l3_high_risk(self): self.assertFalse(self.reserve(replace(self.e,tier=3),replace(self.a,mode='STANDING',level=3)))
    def test_same_context_review(self): self.assertFalse(self.reserve(r=replace(self.r,da='author')))
    def test_negative_cost(self): self.assertFalse(self.reserve(replace(self.e,exposure=-1)))
    def test_float_cost(self): self.assertFalse(self.reserve(replace(self.e,exposure=1.2)))
    def test_bool_cost(self): self.assertFalse(self.reserve(replace(self.e,exposure=True)))
    def test_wrong_currency(self): self.assertFalse(self.reserve(replace(self.e,currency='USD')))
    def test_outside_route(self): self.assertFalse(self.reserve(replace(self.e,route='ads'),replace(self.a,mode='STANDING',level=3)))
    def test_unknown_provider_bound(self): self.g.provider_bound=False; self.assertFalse(self.reserve())
    def test_stale_epoch(self): self.g.epoch=2; self.assertFalse(self.reserve())
    def test_untrusted_time(self): self.g.time_trusted=False; self.assertFalse(self.reserve())
    def test_restore_fence(self): self.g.restored=False; self.assertFalse(self.reserve())
    def test_revoked_before_dispatch(self): self.assertTrue(self.reserve(a=self.a)); self.g.revoked.add(self.a); self.assertFalse(self.g.dispatch('a1'))
    def test_optout_after_reserve(self): self.assertTrue(self.reserve()); self.g.suppressed.add(self.e.recipient); self.assertFalse(self.g.dispatch('a1'))
    def test_stop_after_reserve(self): self.assertTrue(self.reserve()); self.g.stop=True; self.assertFalse(self.g.dispatch('a1'))
    def test_old_worker_after_reserve(self): self.assertTrue(self.reserve()); self.g.fence=2; self.assertFalse(self.g.dispatch('a1'))
    def test_cross_channel_contact(self): self.assertTrue(self.reserve()); self.assertFalse(self.reserve(replace(self.e,action='a2',route='ads')))
    def test_unknown_retains_exposure(self):
        self.g.global_cap=30; self.assertTrue(self.reserve()); self.g.dispatch('a1'); self.g.unknown('a1'); self.assertFalse(self.reserve(replace(self.e,action='a2',recipient='other'))); self.assertFalse(self.g.dispatch('a1'))
    def test_confirmed_cost_retained(self):
        self.g.global_cap=30; self.assertTrue(self.reserve()); self.g.dispatch('a1'); self.g.confirm('a1',15); self.assertFalse(self.reserve(replace(self.e,action='a2',recipient='other')))
    def test_standing_use_cap(self):
        a=replace(self.a,mode='STANDING',level=2); self.assertTrue(self.reserve(a=a)); self.assertFalse(self.reserve(replace(self.e,action='a2',recipient='other',use='row-2'),a))
    def test_standing_aggregate_cap(self):
        a=replace(self.a,mode='STANDING',level=2,max_uses=3,max_exposure=30); self.assertTrue(self.reserve(a=a)); self.assertFalse(self.reserve(replace(self.e,action='a2',recipient='other',use='row-2'),a))
    def test_concurrent_global_cap(self):
        barrier=Barrier(2); results=[]
        def worker(i,route):
            e=replace(self.e,action=str(i),recipient=str(i),exposure=60,route=route); barrier.wait(); results.append(self.reserve(e))
        ts=[Thread(target=worker,args=(0,'email')),Thread(target=worker,args=(1,'ads'))]
        for t in ts:t.start()
        for t in ts:t.join()
        self.assertEqual(sorted(results),[False,True])
    def test_subordinate_cap(self): self.g.route_caps['email']=10; self.assertFalse(self.reserve())

if __name__=='__main__': unittest.main(verbosity=2)
