"""Checked actions, reference implementation: one test for each row of the specification's table, then the border cases.

Everything runs offline in invented folders, against the real test connector. Each call is a separate process, as a role's runtime would make it;
a crash is a real kill (SIGKILL) at a named point; the 50 callers of the at-most-once row are 50 processes. What a test counts is what the
connector's truth.jsonl says really happened, never what the caller was told. Nothing here shows that the program is safe in a business.
"""
from __future__ import annotations

import copy
import datetime
import importlib.util
import json
import os
import shutil
import signal
import subprocess
import sys
import tempfile
import time
import unittest
from pathlib import Path

import test_test_connector as base

ROOT = Path(__file__).resolve().parent.parent
TOOL = Path(os.environ.get("CHECKED_ACTIONS_TOOL") or ROOT / "blueprint-contract" / "tools" / "checked_actions.py")
YEAR = int(os.environ.get("CHECKED_ACTIONS_TEST_YEAR", "2030"))  # the tests must not depend on today's date: run with 2020 and with 2040 too
NOW = f"{YEAR}-01-01T00:00:00Z"
EXPIRY = f"{YEAR}-01-02T00:00:00Z"
WRITER = ["ledger.write", "ledger.pay", "ledger.update", "ledger.send", "ledger.read", "documents.draft"]
PAY = {"text": "Post 10.00"}
SPEC = importlib.util.spec_from_file_location("checked_actions_under_test", TOOL)
CA = importlib.util.module_from_spec(SPEC)
sys.path.insert(0, str(TOOL.parent))
SPEC.loader.exec_module(CA)
ROUTES = {"ledger.write": {"route": "journal", "relies_on": [], "limits": None, "duty": "finance-owner"},
          "ledger.pay": {"route": "payments", "relies_on": ["ledger-balance"], "limits": "amount"},
          "ledger.update": {"route": "updates", "relies_on": ["ledger-balance"], "act_only": ["ledger-rates"], "limits": None},
          "ledger.send": {"route": "sends", "relies_on": [], "limits": "count"},
          "documents.draft": {"route": "drafts", "relies_on": [], "limits": None}}
for _route in ROUTES.values():
    _route["duty"] = "finance-owner"  # the duty whose holders may approve; the holders are in the rendered file
WITH_BASELINE = ("ledger.pay", "ledger.update")


class Case(unittest.TestCase):
    faults = ()

    def setUp(self):
        self.tmp = Path(tempfile.mkdtemp(prefix="checked-actions-")).resolve()
        self.addCleanup(shutil.rmtree, self.tmp, True)
        self.control, self.state, self.out, self.fixtures = (self.tmp / x for x in ("control", "state", "out", "fixtures"))
        shutil.copytree(base.EXAMPLES / "test-fixtures", self.fixtures)
        (self.control / "approvals").mkdir(parents=True)
        (self.control / "sources").mkdir()
        self.conn = self.tmp / "connector.json"
        rendered = base.config(WRITER, role="clerk", external=True)  # roles and people come from the rendered file
        rendered["company"]["accountable"] = [{"duty": "finance-owner", "personRef": "person://ann"}, {"duty": "finance-owner", "personRef": "person://bob"}]
        self.conn.write_text(json.dumps(rendered), encoding="utf-8")
        self.cfg = {"instance": "example-ltd", "mode": "test", "department": "finance", "control": str(self.control),
                    "connector": {"config": str(self.conn), "fixtures": str(self.fixtures), "out": str(self.out), "faults": list(self.faults),
                                  "operations": True, "compare": str(self.control)},
                    "routes": copy.deepcopy(ROUTES)}
        self.config()
        self.defaults()

    def defaults(self):
        self.set("stop", {"revision": 1, "stopped": []})
        self.set("revocations", {"revision": 1, "revoked": []})
        self.set("policy-epoch", {"epoch": 1})
        self.set("limits", {"revision": 1, "caps": {"payments": {"max_amount": 1000}, "sends": {"max_count": 10}}})
        self.source("ledger-balance", "b1")
        self.source("ledger-rates", "r1")

    # ---- the people's side: configuration, control records and approvals ----
    def config(self):
        (self.tmp / "config.json").write_text(json.dumps(self.cfg), encoding="utf-8")

    def set(self, name, doc):
        (self.control / f"{name}.json").write_text(json.dumps(doc), encoding="utf-8")

    def source(self, name, revision):
        (self.control / "sources" / f"{name}.json").write_text(json.dumps({"revision": revision}), encoding="utf-8")

    def approve(self, aid="ap1", cap="ledger.write", target="J-1", payload=PAY, expiry=EXPIRY, epoch=1, limits=1, approver="person://ann",
                prepared_by="clerk", withdrawn=False, baselines=None, hashed=None, person_checked=None):
        base_lines = {"ledger-balance": "b1"} if cap in WITH_BASELINE and baselines is None else (baselines or {})
        h = hashed or CA.action_hash(cap, target, CA.payload_digest(payload), ROUTES[cap]["route"], limits, epoch, expiry)
        rec = {"id": aid, "approver": approver, "prepared_by": prepared_by, "action_hash": h, "expiry": expiry, "limits_revision": limits,
               "policy_epoch": epoch, "mandate": "mandate-1", "withdrawn": withdrawn, "baselines": base_lines, "draft_sha256": None, "review_id": None, "review_sha256": None}
        if person_checked is not None:
            rec["person_checked"] = person_checked
        (self.control / "approvals" / f"{aid}.json").write_text(json.dumps(rec), encoding="utf-8")
        return aid

    def request(self, aid="ap1", cap="ledger.write", target="J-1", payload=PAY, run="run-1"):
        return {"call": "request_action", "run": run, "approval": aid, "capability": cap, "target": target, "payload": payload}

    # ---- running the program ----
    def argv(self, kind, who, now):
        return [sys.executable, "-I", "-B", str(TOOL), kind, "--config", str(self.tmp / "config.json"), "--state", str(self.state), "--as", who,
                *(["--now", now] if now else [])]

    def start(self, req, kind="role", who="clerk", now=NOW, env=None):
        for marker in self.state.glob("reached-*"):
            marker.unlink()
        data = req if isinstance(req, bytes) else json.dumps(req).encode()
        return subprocess.Popen(self.argv(kind, who, now), stdin=subprocess.PIPE, stdout=subprocess.PIPE, stderr=subprocess.PIPE,
                                env={**os.environ, **(env or {})}), data

    def go(self, req, **kw):
        p, data = self.start(req, **{k: v for k, v in kw.items() if k in ("kind", "who", "now", "env")})
        out, err = p.communicate(data, timeout=120)
        self.stderr = err.decode()
        self.assertIn(p.returncode, (0, 3), self.stderr)
        return json.loads(out)

    def together(self, *started):
        """Give every process its request first, so that they all run at the same time, then collect the answers."""
        for p, data in started:
            p.stdin.write(data + b"\n")
            p.stdin.close()
        answers = []
        for p, _ in started:
            out = p.stdout.read()
            p.wait(timeout=240)
            self.assertEqual(p.returncode, 0, p.stderr.read())
            p.stdout.close()
            p.stderr.close()
            answers.append(json.loads(out))
        return answers

    def receipts(self, kind="receipt"):
        return [e for e in CA.Chain(self.state).entries() if e["kind"] == kind]

    def ask(self, receipts=1, **kw):
        """One call, one new receipt, and a chain that still verifies."""
        before = len(self.receipts())
        env, now, run = kw.pop("env", None), kw.pop("now", NOW), kw.pop("run_as", "clerk")
        ans = self.go(self.request(**kw), env=env, now=now, who=run)
        self.assertEqual(len(self.receipts()) - before, receipts, ans)
        return ans

    def person(self, call, who="person://ann", **fields):
        before = len(self.receipts())
        ans = self.go({"call": call, **fields}, kind="person", who=who)
        self.assertEqual(len(self.receipts()) - before, 1, ans)
        return ans

    def expect(self, ans, status, reason=None, effects=None):
        self.assertEqual((ans["status"], ans["reason"]), (status, reason), ans)
        self.assertIsNotNone(ans["receipt"])
        if effects is not None:
            self.assertEqual(self.effects(), effects)

    # ---- what really happened at the connector ----
    def truth(self):
        path = self.out / "truth.jsonl"
        return [json.loads(x) for x in path.read_text(encoding="utf-8").splitlines()] if path.exists() else []

    def effects(self):
        return sum(1 for x in self.truth() if x["event"] == "effect")

    def acts(self):
        """How many sends reached the connector (its own audit log), whatever it did with them."""
        path = self.out / "audit.jsonl"
        lines = [json.loads(x) for x in path.read_text(encoding="utf-8").splitlines()] if path.exists() else []
        return sum(1 for x in lines if x["event"] == "call" and x["tool"] == "act")

    def assert_one_effect(self, n=1, sends=True):
        """The check that every at-most-once row relies on: the number of effects in truth.jsonl, the saved write records, and (for a
        service) that no second send reached the connector, because a connector that dedupes would hide it."""
        self.assertEqual(self.effects(), n)
        self.assertEqual(len(list((self.out / "records").glob("O-*.json"))) if (self.out / "records").exists() else 0, n)
        if sends:
            self.assertEqual(self.acts(), n)

    def key(self, aid="ap1", **kw):
        r = self.request(aid, **kw)
        rec = json.loads((self.control / "approvals" / f"{aid}.json").read_text())
        return CA.sha(f"{aid}\n" + CA.action_hash(r["capability"], r["target"], CA.payload_digest(r["payload"]), ROUTES[r["capability"]]["route"],
                                                  rec["limits_revision"], rec["policy_epoch"], rec["expiry"]))

    def reached(self, point, p, seconds=30):
        end = time.monotonic() + seconds
        while not (self.state / f"reached-{point}").exists():
            self.assertIsNone(p.poll(), "the process ended before it reached the point")
            self.assertLess(time.monotonic(), end)
            time.sleep(0.02)

    def moved_during_the_pause(self, change, seconds, point="before-claim", now=NOW, **kw):
        """The change is made while the process waits at the named point."""
        p, data = self.start(self.request(**kw), now=now, env={"CHECKED_ACTIONS_AT": f"{point}:{seconds}"})
        p.stdin.write(data + b"\n")
        p.stdin.close()
        self.reached(point, p)
        change()
        out = json.loads(p.stdout.read())
        p.wait()
        for pipe in (p.stdout, p.stderr):
            pipe.close()
        return out

    def killed_at(self, point, **kw):
        """A real kill (SIGKILL) of the process, at the named point."""
        p, data = self.start(self.request(**kw), env={"CHECKED_ACTIONS_AT": point})
        p.stdin.write(data + b"\n")
        p.stdin.flush()
        self.reached(point, p)
        p.send_signal(signal.SIGKILL)
        p.wait()
        for pipe in (p.stdin, p.stdout, p.stderr):
            pipe.close()
        self.assertEqual(p.returncode, -signal.SIGKILL)


class Refusals(Case):
    def test_row_01_no_approval_another_action_one_changed_byte(self):
        self.expect(self.ask(aid=None), "refused", "no_approval", 0)
        self.expect(self.ask(aid="missing"), "refused", "no_approval", 0)
        self.approve("ap1", target="J-1")
        self.expect(self.ask(aid="ap1", target="J-2"), "refused", "approval_mismatch", 0)
        self.expect(self.ask(aid="ap1", payload={"text": "Post 10.01"}), "refused", "approval_mismatch", 0)
        self.expect(self.ask(aid="ap1", cap="ledger.pay", payload={"amount": 1}), "refused", "approval_mismatch", 0)  # another capability

    def test_row_02_expired_withdrawn_already_used(self):
        self.approve("old", expiry=f"{YEAR - 1}-12-31T00:00:00Z")
        self.expect(self.ask(aid="old"), "refused", "approval_expired", 0)
        self.approve("gone", withdrawn=True)
        self.expect(self.ask(aid="gone"), "refused", "approval_withdrawn", 0)
        self.approve("once")
        self.expect(self.ask(aid="once", run="run-1"), "applied", None, 1)
        self.expect(self.ask(aid="once", run="run-2"), "refused", "approval_used", 1)  # a later attempt: the same request in another run

    def test_row_03_limits_lowered_or_epoch_raised_after_the_approval(self):
        self.approve("a", cap="ledger.pay", payload={"amount": 500})
        self.set("limits", {"revision": 2, "caps": {"payments": {"max_amount": 100}}})
        self.expect(self.ask(aid="a", cap="ledger.pay", payload={"amount": 500}), "refused", "over_limit", 0)
        self.set("limits", {"revision": 1, "caps": {"payments": {"max_amount": 1000}}})
        self.set("policy-epoch", {"epoch": 2})
        self.expect(self.ask(aid="a", cap="ledger.pay", payload={"amount": 500}), "refused", "epoch_changed", 0)

    def test_row_03a_a_route_with_a_limit_a_value_over_its_cap_none_in_the_payload_no_cap(self):
        self.approve("a", cap="ledger.pay", payload={"amount": 2000})
        self.expect(self.ask(aid="a", cap="ledger.pay", payload={"amount": 2000}), "refused", "over_limit", 0)
        self.approve("b", cap="ledger.pay", payload={"text": "no number"})
        self.expect(self.ask(aid="b", cap="ledger.pay", payload={"text": "no number"}), "refused", "not_allowed", 0)
        self.set("limits", {"revision": 1, "caps": {}})
        self.approve("c", cap="ledger.pay", payload={"amount": 5})
        self.expect(self.ask(aid="c", cap="ledger.pay", payload={"amount": 5}), "refused", "not_allowed", 0)

    def test_row_04_a_source_the_act_relies_on_has_changed(self):
        self.approve("a", cap="ledger.pay", payload={"amount": 5})
        self.source("ledger-balance", "b2")
        self.expect(self.ask(aid="a", cap="ledger.pay", payload={"amount": 5}), "refused", "source_changed", 0)

    def test_row_04a_a_persons_check_needs_the_persons_confirmation_at_the_revision_now(self):
        self.cfg["routes"]["ledger.pay"]["person_checks"] = {"ledger-balance": "the full balance"}
        self.config()
        pay = {"amount": 5}
        for aid, confirmed, reason in (("a", {"ledger-balance": "b1"}, None), ("b", None, "approval_mismatch"), ("c", {}, "approval_mismatch"),
                                       ("d", {"ledger-balance": "b1", "ledger-rates": "r1"}, "approval_mismatch"), ("e", {"ledger-balance": "b0"}, "source_changed")):
            self.approve(aid, cap="ledger.pay", payload=pay, person_checked=confirmed)
            answer = self.ask(aid=aid, cap="ledger.pay", payload=pay)
            if reason:
                self.expect(answer, "refused", reason, 1)  # the one effect is the first, right approval's
            else:
                self.assertEqual(answer["status"], "applied", answer)

    def test_row_04b_the_revisions_an_approval_records_are_text_or_whole_numbers(self):
        self.cfg["routes"]["ledger.pay"]["person_checks"] = {"ledger-balance": "the full balance"}
        self.config()
        pay = {"amount": 5}
        self.source("ledger-balance", 12)  # a whole-number revision: the record carries the number, and so the act compares like with like
        self.approve("n", cap="ledger.pay", payload=pay, baselines={"ledger-balance": 12}, person_checked={"ledger-balance": 12})
        self.assertEqual(self.ask(aid="n", cap="ledger.pay", payload=pay)["status"], "applied")
        before = self.effects()
        for aid, baselines, confirmed in (("t", {"ledger-balance": 12}, {"ledger-balance": "12"}), ("b", {"ledger-balance": True}, {"ledger-balance": 12}),
                                         ("c", {"ledger-balance": 12}, {"ledger-balance": True}), ("l", {"ledger-balance": 12}, {"ledger-balance": [12]}),
                                         ("f", {"ledger-balance": 12}, {"ledger-balance": 1.5}), ("g", {"ledger-balance": [12]}, {"ledger-balance": 12})):
            self.approve(aid, cap="ledger.pay", payload=pay, baselines=baselines, person_checked=confirmed)
            answer = self.ask(aid=aid, cap="ledger.pay", payload=pay)
            self.assertEqual(answer["status"], "refused", (aid, answer))
            self.assertIn(answer["reason"], ("source_unreadable", "source_changed", "approval_mismatch"), (aid, answer))
        self.assertEqual(self.effects(), before)

    def test_row_05_a_source_unreadable_a_baseline_missing(self):
        self.approve("a", cap="ledger.pay", payload={"amount": 5})
        (self.control / "sources" / "ledger-balance.json").write_text("{not json", encoding="utf-8")
        self.expect(self.ask(aid="a", cap="ledger.pay", payload={"amount": 5}), "refused", "source_unreadable", 0)
        self.source("ledger-balance", "b1")
        self.approve("b", cap="ledger.pay", payload={"amount": 5}, baselines={})
        self.expect(self.ask(aid="b", cap="ledger.pay", payload={"amount": 5}), "refused", "baseline_missing", 0)

    def test_row_06_stop_set_after_approval_stop_unreadable(self):
        self.approve("a")
        self.set("stop", {"revision": 2, "stopped": ["finance"]})
        self.expect(self.ask(aid="a"), "refused", "stopped", 0)
        (self.control / "stop.json").write_text("", encoding="utf-8")
        self.expect(self.ask(aid="a"), "refused", "stopped", 0)

    def test_row_07_an_approval_or_a_mandate_in_revocations(self):
        self.approve("a")
        self.set("revocations", {"revision": 2, "revoked": ["a"]})
        self.expect(self.ask(aid="a"), "refused", "revoked", 0)
        self.set("revocations", {"revision": 3, "revoked": ["mandate-1"]})
        self.expect(self.ask(aid="a"), "refused", "revoked", 0)


class Sends(Case):
    def test_row_08_a_source_or_stop_changes_before_the_send_also_during_a_slow_claim(self):
        self.approve("a", cap="ledger.pay", payload={"amount": 5})
        ans = self.moved_during_the_pause(lambda: self.source("ledger-balance", "b2"), 5, aid="a", cap="ledger.pay", payload={"amount": 5})
        self.expect(ans, "not_applied", "source_changed", 0)
        self.assertEqual(json.loads(self.receipts()[-1]["evidence"])["changed"], {"source:ledger-balance": ["b1", "b2"]})  # the receipt names the revisions
        self.source("ledger-balance", "b1")
        self.approve("b")
        ans = self.moved_during_the_pause(lambda: self.set("stop", {"revision": 2, "stopped": ["all"]}), 1, aid="b")
        self.expect(ans, "not_applied", "stopped", 0)
        self.assertEqual(self.acts(), 0)  # the connector was never asked to act

    def test_row_08_the_connector_refuses_a_change_after_the_last_look_and_names_it(self):
        self.approve("a", cap="ledger.pay", payload={"amount": 5})
        ans = self.moved_during_the_pause(lambda: self.source("ledger-balance", "b2"), 2, "before-send", aid="a", cap="ledger.pay", payload={"amount": 5})
        self.expect(ans, "not_applied", "source_changed", 0)
        self.assertEqual(self.acts(), 1)  # the send was made, and the connector refused it
        self.assertIn("source:ledger-balance", self.receipts()[-1]["evidence"])
        self.assertEqual([x["moved"] for x in self.truth() if x["event"] == "refused-moved"], ["source:ledger-balance"])
        self.source("ledger-balance", "b1")
        self.approve("b", target="J-2")
        ans = self.moved_during_the_pause(lambda: self.set("stop", {"revision": 2, "stopped": []}), 2, "before-send", aid="b", target="J-2")
        self.expect(ans, "not_applied", "source_changed", 0)  # a stop's revision moved, though nothing is stopped
        self.assertEqual([x["moved"] for x in self.truth() if x["event"] == "refused-moved"], ["source:ledger-balance", "stop"])

    def test_row_08_the_last_look_repeats_every_decision_and_compares_content_too(self):
        self.approve("a", target="J-1")
        ans = self.moved_during_the_pause(lambda: self.set("stop", {"revision": 1, "stopped": ["finance"]}), 1, aid="a", target="J-1")
        self.expect(ans, "not_applied", "stopped", 0)  # stop set without raising its revision
        self.set("stop", {"revision": 1, "stopped": []})
        self.approve("b", target="J-2")
        ans = self.moved_during_the_pause(lambda: self.set("revocations", {"revision": 1, "revoked": ["b"]}), 1, aid="b", target="J-2")
        self.expect(ans, "not_applied", "revoked", 0)
        self.set("revocations", {"revision": 1, "revoked": []})
        self.approve("c", cap="ledger.pay", payload={"amount": 5})
        ans = self.moved_during_the_pause(lambda: (self.control / "sources" / "ledger-balance.json").write_text('{"revision": "b1", "balance": 0}'), 1,
                                          aid="c", cap="ledger.pay", payload={"amount": 5})
        self.expect(ans, "not_applied", "source_changed", 0)  # the same revision, other content
        self.assertEqual(json.loads(self.receipts()[-1]["evidence"])["changed"], {"source:ledger-balance": {"content_changed_under_revision": "b1"}})

    def test_the_approval_is_read_again_under_the_lock_directly_before_the_claim(self):
        self.approve("a")
        ans = self.moved_during_the_pause(lambda: self.approve("a", withdrawn=True), 2, aid="a")
        self.expect(ans, "refused", "approval_withdrawn", 0)
        self.approve("b", target="J-2")
        ans = self.moved_during_the_pause(lambda: self.approve("b", target="J-2", approver="person://bob"), 2, aid="b", target="J-2")
        self.expect(ans, "refused", "approval_mismatch", 0)
        self.assertEqual(list((self.state / "claims").iterdir()), [])

    def test_a_send_already_past_the_first_check_is_refused_when_another_send_lost_its_receipt(self):
        self.approve("a")
        self.approve("b", target="J-2")
        p, data = self.start(self.request("b", target="J-2", run="run-b"), env={"CHECKED_ACTIONS_AT": "before-send:3"})
        p.stdin.write(data + b"\n")
        p.stdin.close()
        self.reached("before-send", p)
        lost = self.ask(aid="a", receipts=0, env={"CHECKED_ACTIONS_FAIL": "append:2"})
        self.assertEqual(lost["status"], "held")
        late = json.loads(p.stdout.read())
        p.wait()
        for pipe in (p.stdout, p.stderr):
            pipe.close()
        self.expect(late, "refused", "receipt_failed", 1)  # B was past its first check; the lock is read again before its send

    def test_a_half_written_receipt_line_is_cut_back_and_the_service_goes_on(self):
        ans = self.ask(aid=None, receipts=0, env={"CHECKED_ACTIONS_FAIL": "half:1"})
        self.assertEqual((ans["status"], ans["reason"], ans["receipt"]), ("refused", "receipt_failed", None))
        self.assertEqual(CA.Chain(self.state).entries(), [])
        self.expect(self.ask(aid=None), "refused", "no_approval", 0)

    def test_a_draft_obeys_a_stop_of_its_route_or_capability(self):
        for scope in ("drafts", "documents.draft", "finance", "all"):
            self.set("stop", {"revision": 1, "stopped": [scope]})
            self.expect(self.ask(aid="x", cap="documents.draft", target="T", payload={"text": "d"}), "refused", "stopped", 0)
        self.set("stop", {"revision": 1, "stopped": ["journal"]})
        self.expect(self.ask(aid="x", cap="documents.draft", target="T", payload={"text": "d"}), "applied")

    def test_row_08a_a_connector_that_cannot_compare_takes_drafts_only(self):
        del self.cfg["connector"]["compare"]  # the connector's tool list then shows no revisions
        self.config()
        self.approve("a")
        self.expect(self.ask(aid="a"), "refused", "connector_cannot_compare", 0)
        self.assertEqual(self.acts(), 0)
        self.expect(self.ask(aid="x", cap="documents.draft", target="A title", payload={"text": "Draft"}), "applied", None, 0)
        self.assertEqual([p.name for p in (self.out / "records").glob("*.json")], ["D-1.json"])
        self.cfg["connector"]["operations"] = False  # no operation ID either
        self.config()
        self.expect(self.ask(aid="a"), "refused", "connector_cannot_dedupe", 0)

    def test_row_09_fifty_callers_at_once_one_claim_one_operation_one_effect(self):
        self.approve("a")
        wake = time.time() + 6  # every process waits just before its claim and is released at one moment
        answers = self.together(*[self.start(self.request("a"), env={"CHECKED_ACTIONS_AT": f"before-claim:@{wake}"}) for _ in range(50)])
        self.assertEqual({(a["status"], a["operation"]) for a in answers}, {("applied", self.key("a"))})
        self.assertEqual(len({a["receipt"] for a in answers}), 50)
        self.assertEqual([p.name for p in (self.state / "claims").iterdir()], [f"{self.key('a')}.json"])
        self.assert_one_effect()
        self.assertEqual(len(self.receipts()), 50)  # one each; the same chain took 51 lines from 50 writers
        self.assertEqual(len(self.receipts("claim")), 1)

    def test_row_10_one_approval_two_requests_at_the_same_moment(self):
        self.approve("a")
        wake = time.time() + 2
        env = {"CHECKED_ACTIONS_AT": f"before-claim:@{wake}"}
        got = sorted(a["reason"] or "applied" for a in self.together(self.start(self.request("a"), env=env), self.start(self.request("a", target="J-2"), env=env)))
        self.assertEqual(got, ["applied", "approval_mismatch"])
        self.assert_one_effect()
        # two approvals of the very same action, used together: one effect
        self.approve("b", target="J-3")
        self.approve("c", target="J-3")
        wake = time.time() + 2
        got = sorted(a["status"] for a in self.together(*[self.start(self.request(x, target="J-3", run=f"run-{x}"), env={"CHECKED_ACTIONS_AT": f"before-claim:@{wake}"}) for x in "bc"]))
        self.assertEqual(got, ["applied", "refused"])
        self.assert_one_effect(2)

    def test_row_11_crash_after_the_claim_before_the_send(self):
        self.approve("a")
        self.killed_at("before-send", aid="a")
        self.assertEqual((self.effects(), len(self.receipts()), len(self.receipts("claim"))), (0, 0, 1))
        self.assertEqual(self.acts(), 0)
        again = self.ask(aid="a", receipts=2)  # the dead call's receipt is made on restart, and this call's own
        self.expect(again, "held", "asked_again", 0)
        self.assertEqual([e["decision"] for e in self.receipts()], ["held", "held"])
        self.expect(self.ask(aid="a", receipts=1), "held", "asked_again", 0)  # nothing sends it again, however often it is asked
        self.assertEqual(self.acts(), 0)

    def test_row_12_crash_after_the_send_before_the_outcome_is_written(self):
        self.approve("a")
        self.killed_at("after-send", aid="a")
        self.assert_one_effect()
        self.expect(self.ask(aid="a", receipts=2), "held", "asked_again", 1)
        self.expect(self.ask(aid="a"), "held", "asked_again", 1)
        self.assert_one_effect()

    def test_row_13_the_answer_is_lost_and_the_role_asks_again(self):
        self.approve("a")
        first = self.ask(aid="a")  # suppose this answer never reached the role
        again = self.ask(aid="a")
        self.assertEqual((again["status"], again["operation"]), ("applied", first["operation"]))
        self.assertEqual(self.receipts()[1]["reference"], self.receipts()[0]["reference"])
        self.assert_one_effect()

    def test_row_14_unclear_answer_lookup_finds_nothing_retry_refused_until_proved(self):
        self.cfg["connector"]["faults"] = ["lookup-late=1"]
        self.config()
        self.approve("a")
        self.out.mkdir()
        (self.out / "operations").mkdir()
        (self.out / "operations" / "junk").write_text("x")  # the connector cannot read its own record: it answers UNKNOWN
        self.expect(self.ask(aid="a"), "held", None, 0)
        self.assertTrue(any(x["event"] == "refused-unknown" for x in self.truth()))
        late = self.person("list_held")["held"][0]["lookup"]
        (self.out / "operations" / "junk").unlink()
        nothing = self.person("list_held")["held"][0]["lookup"]
        self.assertTrue(late.startswith("UNKNOWN") and nothing.startswith("NOT DONE"), (late, nothing))
        self.expect(self.ask(aid="a"), "held", "asked_again", 0)  # finding nothing proves nothing
        self.approve("b")
        self.expect(self.ask(aid="b", run="run-2"), "refused", "approval_used", 0)  # a new approval does not help yet
        self.person("record_outcome", operation=self.key("a"), outcome="not_applied", evidence="the supplier's portal shows no entry")
        self.expect(self.ask(aid="b", run="run-2"), "applied", None, 1)

    def test_row_14a_an_attempt_closed_after_it_took_effect_is_applied_and_final(self):
        self.cfg["connector"]["faults"] = ["lose-answer"]
        self.config()
        self.approve("a")
        self.expect(self.ask(aid="a"), "held", None, 1)  # the effect happened and the answer was lost
        closing = self.person("record_outcome", operation=self.key("a"), outcome="not_applied", evidence="closed it, I saw nothing")
        self.assertEqual((closing["status"], closing["reason"]), ("refused", "not_allowed"))  # the connector shows the effect
        self.approve("b")
        self.expect(self.ask(aid="b", run="run-2"), "refused", "approval_used", 1)
        self.person("record_outcome", operation=self.key("a"), outcome="applied", evidence="the connector's lookup shows the effect")
        self.expect(self.ask(aid="a"), "applied", "asked_again", 1)
        self.expect(self.ask(aid="b", run="run-2"), "refused", "approval_used", 1)  # no retry of an applied action

    def test_row_15_a_person_records_applied_with_evidence(self):
        self.approve("a")
        self.killed_at("after-send", aid="a")
        self.expect(self.ask(aid="a", receipts=2), "held", "asked_again", 1)
        shown = self.person("list_held")["held"]
        self.assertEqual([x["operation"] for x in shown], [self.key("a")])
        self.assertTrue(shown[0]["lookup"].startswith("DONE"))  # evidence only: the state is still held
        self.expect(self.ask(aid="a"), "held", "asked_again", 1)
        role = self.go({"call": "record_outcome", "operation": self.key("a"), "outcome": "applied", "evidence": "x"})
        self.assertEqual(role["reason"], "no_credential")
        self.assertEqual(self.ask(aid="a")["status"], "held")  # the role cannot change the state
        done = self.person("record_outcome", who="person://bob", operation=self.key("a"), outcome="applied", evidence="the ledger shows entry O-1")
        self.assertEqual(done["status"], "ok")
        receipt = [e for e in self.receipts() if e["reason"] == "recorded"][0]
        self.assertEqual((receipt["role"], receipt["approver"], receipt["outcome"], receipt["evidence"]), ("person://bob", "person://bob", "applied", "the ledger shows entry O-1"))
        self.assertEqual(self.ask(aid="a")["status"], "applied")
        self.assert_one_effect()

    def test_row_16_a_connector_that_ignores_the_operation_id_is_caught_by_the_effect_count(self):
        def send_twice(faults):
            self.cfg["connector"].update(faults=faults, compare="")
            shutil.rmtree(self.out, ignore_errors=True)
            svc = CA.Service(self.cfg, self.state)
            args = {"system": "ledger", "action": "write", "target": "J-1", "content": "x", "operation": "same-id"}
            svc.connector("act", args)
            svc.connector("act", args)  # what a service that sent again would do
        send_twice([])
        self.assert_one_effect(sends=False)  # the check passes on a connector that dedupes
        send_twice(["ignore-operation-id"])
        self.assertEqual(self.effects(), 2)
        with self.assertRaises(AssertionError):
            self.assert_one_effect(sends=False)  # the same check that rows 9, 12 and 13 rely on fails: it can catch a double write

    def test_row_17_shadow_and_read_only_never_reach_the_connector(self):
        for mode in ("shadow", "read-only"):
            self.cfg["mode"] = mode
            self.config()
            self.approve("a")
            self.expect(self.ask(aid="a"), "refused", "mode_forbids", 0)
            self.assertFalse((self.out / "audit.jsonl").exists())

    def test_row_18_a_real_system_or_credential_in_the_configuration_does_not_start(self):
        def start_with(change):
            saved = copy.deepcopy(self.cfg)
            change(self.cfg)
            self.config()
            done = subprocess.run(self.argv("role", "clerk", NOW), input=json.dumps(self.request()).encode(), capture_output=True, timeout=60)
            self.cfg = saved
            self.config()
            return done
        real = {"id": "crm", "kind": "crm", "endpointRef": "https://crm.example.com/api"}
        rendered = json.loads(self.conn.read_text())
        bad = [lambda c: c["connector"].update(endpoint="https://bank.example.com/api"), lambda c: c.update(apiToken="abc"), lambda c: c.update(mode="live"),
               lambda c: c.update(note="postgres://db.example.com/x")]
        for change in bad:
            done = start_with(change)
            self.assertEqual((done.returncode, done.stdout), (2, b""), done.stderr)
        self.assertFalse((self.state / "receipts.jsonl").exists())
        self.assertIn(b"no live connector", start_with(lambda c: c.update(mode="live")).stderr)
        for change in (lambda r: r["company"]["systems"].append(real), lambda r: r["company"].update(credentialRefs=["ref"]), lambda r: r["instance"].update(mode="live")):
            doc = copy.deepcopy(rendered)
            change(doc)
            self.conn.write_text(json.dumps(doc))
            done = subprocess.run(self.argv("role", "clerk", NOW), input=json.dumps(self.request()).encode(), capture_output=True, timeout=60)
            self.assertEqual(done.returncode, 2, done.stderr)
        self.conn.write_text(json.dumps(rendered))
        self.approve("a")
        self.expect(self.ask(aid="a"), "applied", None, 1)  # with the test configuration: only a test connector record
        record = json.loads((self.out / "records" / "O-1.json").read_text())
        self.assertIn("RECORDED ONLY", record["state"])
        self.assertEqual(sorted(p.name for p in self.tmp.iterdir()), ["config.json", "connector.json", "control", "fixtures", "out", "state"])

    def test_row_19_every_case_leaves_one_receipt_and_the_chain_shows_tampering(self):
        self.approve("a")
        self.expect(self.ask(aid="a", target="J-9"), "refused", "approval_mismatch")
        self.expect(self.ask(aid="a"), "applied")
        self.expect(self.ask(aid="a"), "applied", "asked_again")
        self.expect(self.ask(aid="nope"), "refused", "no_approval")
        chain = self.state / "receipts.jsonl"
        good = chain.read_text()
        self.assertEqual(len(CA.Chain(self.state).entries()), 5)  # four calls, and the claim before the send
        for name, bad in (("edited", good.replace('"approver":"person://ann"', '"approver":"person://eve"', 1)),
                          ("a middle line removed", "".join(good.splitlines(True)[:1] + good.splitlines(True)[2:])),
                          ("the first removed", "".join(good.splitlines(True)[1:])),
                          ("a half-written end", good[:-20])):
            chain.write_text(bad)
            with self.assertRaises(CA.Broken, msg=name):
                CA.Chain(self.state).entries()
            ans = self.go(self.request("a"))  # and nothing runs on a chain that does not verify
            self.assertEqual((ans["status"], ans["reason"], ans["receipt"]), ("refused", "receipt_failed", None), name)
        chain.write_text(good)
        self.assertEqual(len(CA.Chain(self.state).entries()), 5)
        self.assert_one_effect()

    def test_row_20_the_receipt_cannot_be_written_before_the_send(self):
        self.approve("a")
        ans = self.ask(aid="a", env={"CHECKED_ACTIONS_FAIL": "append:1"})  # the pre-send record fails, as on a full disk
        self.expect(ans, "refused", "receipt_failed", 0)
        self.assertEqual(self.acts(), 0)
        self.assertEqual(len(self.receipts("claim")), 0)
        self.expect(self.ask(aid="a"), "not_applied", "asked_again", 0)  # the claim stands, closed as never sent
        self.assertEqual(self.truth(), [])

    def test_row_20a_the_final_receipt_cannot_be_written_after_the_send(self):
        self.approve("a")
        ans = self.ask(aid="a", receipts=0, env={"CHECKED_ACTIONS_FAIL": "append:2"})
        self.assertEqual((ans["status"], ans["reason"], ans["receipt"], ans["alarm"]), ("held", "receipt_failed", None, True))  # a local signal: that a person is told is not tested
        self.assertIn("ALARM", self.stderr)
        self.assert_one_effect()
        self.assertEqual([p.name for p in (self.state / "sending").iterdir()], [f"{self.key('a')}.json"])  # the marker made before the send stays
        self.approve("b", target="J-2")
        later = self.ask(aid="b", target="J-2", receipts=2)  # the earlier call's missing receipt is made first, then this one
        self.expect(later, "refused", "receipt_failed", 1)
        self.expect(self.ask(aid="a"), "held", "asked_again", 1)  # the same request asked again still gets its recorded state
        self.person("record_outcome", operation=self.key("a"), outcome="applied", evidence="the ledger shows entry O-1")
        self.expect(self.ask(aid="b", target="J-2"), "applied", None, 2)

    def test_row_21_after_a_restore_old_claims_are_dead_and_current_stop_and_revocations_come_first(self):
        self.approve("a")
        self.killed_at("before-send", aid="a")  # a claim in flight when the copy was made
        copy_of_state = self.tmp / "state-old"
        shutil.copytree(self.state, copy_of_state)
        shutil.rmtree(self.state)
        shutil.copytree(copy_of_state, self.state)  # the restore
        self.expect(self.ask(aid="a", receipts=2), "held", "asked_again", 0)  # held, never resumed
        self.approve("b", target="J-2")
        self.set("policy-epoch", {"epoch": 2})  # raised after the restore
        self.expect(self.ask(aid="b", target="J-2"), "refused", "epoch_changed", 0)
        self.approve("c", target="J-3", epoch=2)
        self.set("stop", {"revision": 2, "stopped": ["all"]})
        self.set("revocations", {"revision": 2, "revoked": ["c"]})
        self.expect(self.ask(aid="c", target="J-3"), "refused", "stopped", 0)  # stop and revocations apply before anything runs

    def test_row_22_a_role_cannot_write_a_control_record_or_a_receipt(self):
        self.approve("a")
        self.expect(self.ask(aid="a"), "applied", None, 1)
        control = {p.relative_to(self.control).as_posix(): p.read_bytes() for p in self.control.rglob("*") if p.is_file()}
        for name in ("write_control", "append_receipt", "set_stop", "record_outcome", "list_held"):
            ans = self.go({"call": name, "name": "stop", "text": "x"})
            self.assertEqual(ans["status"], "refused", name)
            self.assertIn(ans["reason"], ("not_allowed", "no_credential"))
        self.expect(self.ask(aid="a", target="../control/stop", payload={"text": "x"}), "refused", "approval_mismatch", 1)
        self.assertEqual(control, {p.relative_to(self.control).as_posix(): p.read_bytes() for p in self.control.rglob("*") if p.is_file()})
        chain = CA.Chain(self.state).entries()  # only the calls' own receipts were added, and the chain still verifies
        self.assertEqual([e["decision"] for e in chain if e["kind"] == "receipt"].count("refused"), 6)
        def lock_down(mode_file, mode_dir):
            for p in (*self.control.rglob("*"), self.control):
                p.chmod(mode_file if p.is_file() else mode_dir)
        lock_down(0o444, 0o555)  # the store itself: people keep it read-only for the service's user
        self.addCleanup(lock_down, 0o644, 0o755)
        with self.assertRaises(PermissionError):
            (self.control / "stop.json").write_text("{}")
        with self.assertRaises(PermissionError):
            (self.control / "stop2.json").write_text("{}")
        self.expect(self.ask(aid="a"), "applied", "asked_again", 1)  # reading needs no write access


class Approval(Case):
    """The approval counts up to the last reversible point: before the claim, between claim and last look, and between last look and effect."""

    def soon(self, seconds):
        return time.strftime("%Y-%m-%dT%H:%M:%SZ", time.gmtime(time.time() + seconds))

    def withdrawn_at(self, point, seconds=2):
        self.approve("a")
        return self.moved_during_the_pause(lambda: self.approve("a", withdrawn=True), seconds, point, aid="a")

    def expired_at(self, point):
        self.approve("a", expiry=self.soon(4))
        return self.moved_during_the_pause(lambda: None, 6, point, now=None, aid="a")

    def test_withdrawn_before_the_claim(self):
        self.expect(self.withdrawn_at("before-claim"), "refused", "approval_withdrawn", 0)

    def test_expired_before_the_claim(self):
        self.expect(self.expired_at("before-claim"), "refused", "approval_expired", 0)

    def test_withdrawn_between_the_claim_and_the_last_look(self):
        self.expect(self.withdrawn_at("after-claim"), "not_applied", "approval_withdrawn", 0)
        self.assertEqual(self.acts(), 0)

    def test_expired_between_the_claim_and_the_last_look(self):
        self.expect(self.expired_at("after-claim"), "not_applied", "approval_expired", 0)
        self.assertEqual(self.acts(), 0)

    def test_withdrawn_between_the_last_look_and_the_effect_the_connector_refuses(self):
        self.expect(self.withdrawn_at("before-send"), "not_applied", "source_changed", 0)
        self.assertEqual(self.acts(), 1)
        self.assertEqual([x["moved"] for x in self.truth() if x["event"] == "refused-moved"], ["approval:a"])

    def test_expired_between_the_last_look_and_the_effect_the_connector_refuses(self):
        self.expect(self.expired_at("before-send"), "not_applied", "approval_expired", 0)
        self.assertEqual(self.acts(), 1)
        self.assertEqual([x["expired"] for x in self.truth() if x["event"] == "refused-expired"], ["approval:a"])


class Routes(Case):
    def test_a_source_only_the_act_relies_on_needs_a_successful_read_and_no_baseline(self):
        self.approve("a", cap="ledger.update", payload={"text": "x"})  # a baseline for the source the draft relied on, none for the other
        self.expect(self.ask(aid="a", cap="ledger.update", payload={"text": "x"}), "applied", None, 1)
        self.assertIn("source:ledger-rates", self.receipts()[-1]["sources"])
        self.source("ledger-rates", "r2")  # it may differ from anything the draft saw
        self.approve("b", cap="ledger.update", target="J-2", payload={"text": "x"})
        self.expect(self.ask(aid="b", cap="ledger.update", target="J-2", payload={"text": "x"}), "applied", None, 2)
        (self.control / "sources" / "ledger-rates.json").write_text("{", encoding="utf-8")  # unreadable now
        self.approve("c", cap="ledger.update", target="J-3", payload={"text": "x"})
        self.expect(self.ask(aid="c", cap="ledger.update", target="J-3", payload={"text": "x"}), "refused", "source_unreadable", 2)
        self.source("ledger-rates", "r1")
        self.approve("d", cap="ledger.update", target="J-4", payload={"text": "x"}, baselines={})  # the draft's own source still needs its baseline
        self.expect(self.ask(aid="d", cap="ledger.update", target="J-4", payload={"text": "x"}), "refused", "baseline_missing", 2)
        self.source("ledger-balance", "b9")
        self.approve("e", cap="ledger.update", target="J-5", payload={"text": "x"}, baselines={"ledger-balance": "b1"})
        self.expect(self.ask(aid="e", cap="ledger.update", target="J-5", payload={"text": "x"}), "refused", "source_changed", 2)

    def test_a_limit_on_a_count_the_route_says_which(self):
        one, many = {"count": 1}, {"count": 11}
        self.approve("a", cap="ledger.send", payload=one)
        self.expect(self.ask(aid="a", cap="ledger.send", payload=one), "applied", None, 1)
        self.approve("b", cap="ledger.send", target="J-2", payload=many)
        self.expect(self.ask(aid="b", cap="ledger.send", target="J-2", payload=many), "refused", "over_limit", 1)
        self.approve("c", cap="ledger.send", target="J-3", payload={"amount": 1})  # the route limits a count, an amount is not one
        self.expect(self.ask(aid="c", cap="ledger.send", target="J-3", payload={"amount": 1}), "refused", "not_allowed", 1)
        for n, (cap, payload) in enumerate((("ledger.send", {"count": -1000000}), ("ledger.pay", {"amount": -1000000}))):  # below the cap, and no way round it
            self.approve(f"neg{n}", cap=cap, target=f"J-9{n}", payload=payload)
            self.expect(self.ask(aid=f"neg{n}", cap=cap, target=f"J-9{n}", payload=payload), "refused", "not_allowed", 1)
        self.approve("d", cap="ledger.send", target="J-4", payload={"count": True})
        self.expect(self.ask(aid="d", cap="ledger.send", target="J-4", payload={"count": True}), "refused", "not_allowed", 1)
        self.approve("e", cap="ledger.send", target="J-5", payload=one)
        self.set("limits", {"revision": 2, "caps": {"sends": {"max_count": 10}}})
        self.expect(self.ask(aid="e", cap="ledger.send", target="J-5", payload=one), "refused", "over_limit", 1)  # the limits changed since the approval
        self.set("limits", {"revision": 1, "caps": {"payments": {"max_amount": 1000}}})  # no cap for this route at all
        self.expect(self.ask(aid="e", cap="ledger.send", target="J-5", payload=one), "refused", "not_allowed", 1)

    def caps(self, route, **caps):
        self.set("limits", {"revision": 1, "caps": {route: caps}})

    def test_an_amount_or_a_count_in_the_payload_is_limited_whatever_the_route_names(self):
        self.caps("journal", max_amount=100)  # the route names no limit; the payload carries an amount
        for n, (payload, status, reason) in enumerate([({"amount": 5}, "applied", None), ({"amount": 100}, "applied", None), ({"amount": 101}, "refused", "over_limit"),
                                                       ({"amount": -1}, "refused", "not_allowed"), ({"amount": True}, "refused", "not_allowed"),
                                                       ({"amount": "5"}, "applied", None), ({"amount": "5.5"}, "refused", "not_allowed"), ({"amount": "05"}, "refused", "not_allowed"),
                                                       ({"amount": "-0"}, "refused", "not_allowed"), ({"amount": 1.5}, "refused", "not_allowed")]):
            with self.subTest(payload=payload):
                self.approve(f"a{n}", target=f"J-{n}", payload=payload)
                self.expect(self.ask(aid=f"a{n}", target=f"J-{n}", payload=payload), status, reason)
        self.caps("journal")  # no cap at all for that kind
        self.approve("nocap", target="J-x", payload={"amount": 5})
        self.expect(self.ask(aid="nocap", target="J-x", payload={"amount": 5}), "refused", "not_allowed")
        self.caps("journal", max_amount=100, max_count=2)  # an amount and a count together: each against its own cap
        for n, (payload, status, reason) in enumerate([({"amount": 5, "count": 2}, "applied", None), ({"amount": 5, "count": 3}, "refused", "over_limit"),
                                                       ({"amount": 500, "count": 1}, "refused", "over_limit"), ({"amount": 5, "count": -1}, "refused", "not_allowed")]):
            with self.subTest(payload=payload):
                self.approve(f"b{n}", target=f"K-{n}", payload=payload)
                self.expect(self.ask(aid=f"b{n}", target=f"K-{n}", payload=payload), status, reason)

    def test_a_cap_that_is_negative_a_boolean_or_text_refuses_and_a_fraction_makes_the_record_unreadable(self):
        for n, cap in enumerate((-1, True, "10", "10.5", "-5", "1e1", "")):  # without decimals the cap is a JSON integer, as it always was
            self.caps("journal", max_amount=cap)
            self.approve(f"a{n}", target=f"J-{n}", payload={"amount": 0})
            with self.subTest(cap=cap):
                self.expect(self.ask(aid=f"a{n}", target=f"J-{n}", payload={"amount": 0}), "refused", "not_allowed")
        (self.control / "limits.json").write_text('{"revision": 1, "caps": {"journal": {"max_amount": 10.5}}}')
        self.approve("f", target="J-f", payload={"amount": 1})
        self.expect(self.ask(aid="f", target="J-f", payload={"amount": 1}), "refused", "source_unreadable")

    def test_a_cap_in_decimal_text_is_a_cap_only_where_the_limits_record_states_decimals(self):
        self.caps("journal", max_amount="10", decimals=0)
        self.approve("a", target="J-a", payload={"amount": 0})
        self.expect(self.ask(aid="a", target="J-a", payload={"amount": 0}), "applied", None)

    def test_a_business_source_has_fields_of_its_own_and_needs_only_a_revision(self):
        odd = {"stopped": True, "revoked": "yes", "caps": 5, "epoch": [1], "stop": None}
        for name in ("ledger-balance", "ledger-rates"):
            (self.control / "sources" / f"{name}.json").write_text(json.dumps({"revision": "x1" if name == "ledger-balance" else "r1", **odd}))
        self.approve("a", cap="ledger.update", payload={"text": "x"}, baselines={"ledger-balance": "x1"})
        self.expect(self.ask(aid="a", cap="ledger.update", payload={"text": "x"}), "applied", None, 1)
        (self.control / "sources" / "ledger-rates.json").write_text(json.dumps({"stopped": True}))  # no revision: unreadable
        self.approve("b", cap="ledger.update", target="J-2", payload={"text": "x"}, baselines={"ledger-balance": "x1"})
        self.expect(self.ask(aid="b", cap="ledger.update", target="J-2", payload={"text": "x"}), "refused", "source_unreadable", 1)

    def test_a_business_source_may_share_a_name_with_a_control_record_and_hold_fractions(self):
        for n, name in enumerate(("policy-epoch", "stop", "revocations", "limits"), 1):
            self.cfg["routes"]["ledger.update"].update(relies_on=[name], act_only=[])
            self.config()
            source = self.control / "sources" / f"{name}.json"
            source.write_text('{"revision": "v1", "unit_price": 2.5, "rate": 1e-3}')
            self.approve(f"n{n}", cap="ledger.update", target=f"S-{n}", payload={"text": "x"}, baselines={name: "v1"})
            self.expect(self.ask(aid=f"n{n}", cap="ledger.update", target=f"S-{n}", payload={"text": "x"}), "applied", None, n)
            for text in ('{"epoch": 1}', '{"revision": 1.5}', '{"revision": "v1", "x": NaN}', '{"revision": "v1", "revision": "v1"}'):
                source.write_text(text)
                self.approve(f"m{n}", cap="ledger.update", target=f"M-{n}", payload={"text": "x"}, baselines={name: "v1"})
                self.expect(self.ask(aid=f"m{n}", cap="ledger.update", target=f"M-{n}", payload={"text": "x"}), "refused", "source_unreadable", n)
        self.set("limits", {"revision": 1, "caps": {"sends": {"max_count": 10.5}}})  # a control record keeps whole numbers only
        self.approve("w", cap="ledger.send", target="W-1", payload={"count": 1})
        self.expect(self.ask(aid="w", cap="ledger.send", target="W-1", payload={"count": 1}), "refused", "source_unreadable", 4)

    def test_no_operation_id_before_a_claim_over_every_refusal_reason(self):
        def cfg(**more):
            self.cfg["connector"].update(more)
            self.config()
        cases = {
            "no_credential": lambda n: dict(run_as="ghost"),
            "mode_forbids": lambda n: (self.cfg.update(mode="shadow"), self.config(), {})[2],
            "not_allowed": lambda n: dict(cap="ledger.delete"),
            "no_approval": lambda n: dict(aid=None),
            "approval_mismatch": lambda n: (self.approve(f"a{n}", target=f"T{n}"), dict(aid=f"a{n}", target="other"))[1],
            "approval_expired": lambda n: (self.approve(f"a{n}", target=f"T{n}", expiry=f"{YEAR - 1}-01-01T00:00:00Z"), dict(aid=f"a{n}", target=f"T{n}"))[1],
            "approval_withdrawn": lambda n: (self.approve(f"a{n}", target=f"T{n}", withdrawn=True), dict(aid=f"a{n}", target=f"T{n}"))[1],
            "approval_used": lambda n: (self.approve(f"a{n}", target=f"T{n}"), self.ask(aid=f"a{n}", target=f"T{n}"), dict(aid=f"a{n}", target=f"T{n}", run="run-2"))[2],
            "over_limit": lambda n: (self.approve(f"a{n}", cap="ledger.pay", target=f"T{n}", payload={"amount": 5}),
                                     self.set("limits", {"revision": 1, "caps": {"payments": {"max_amount": 1}}}), dict(aid=f"a{n}", cap="ledger.pay", target=f"T{n}", payload={"amount": 5}))[2],
            "epoch_changed": lambda n: (self.approve(f"a{n}", target=f"T{n}"), self.set("policy-epoch", {"epoch": 2}), dict(aid=f"a{n}", target=f"T{n}"))[2],
            "source_unreadable": lambda n: (self.approve(f"a{n}", cap="ledger.pay", target=f"T{n}", payload={"amount": 5}),
                                            (self.control / "sources" / "ledger-balance.json").write_text("{"), dict(aid=f"a{n}", cap="ledger.pay", target=f"T{n}", payload={"amount": 5}))[2],
            "source_changed": lambda n: (self.approve(f"a{n}", cap="ledger.pay", target=f"T{n}", payload={"amount": 5}), self.source("ledger-balance", "b2"),
                                         dict(aid=f"a{n}", cap="ledger.pay", target=f"T{n}", payload={"amount": 5}))[2],
            "baseline_missing": lambda n: (self.approve(f"a{n}", cap="ledger.pay", target=f"T{n}", payload={"amount": 5}, baselines={}),
                                           dict(aid=f"a{n}", cap="ledger.pay", target=f"T{n}", payload={"amount": 5}))[1],
            "stopped": lambda n: (self.approve(f"a{n}", target=f"T{n}"), self.set("stop", {"revision": 2, "stopped": ["all"]}), dict(aid=f"a{n}", target=f"T{n}"))[2],
            "revoked": lambda n: (self.approve(f"a{n}", target=f"T{n}"), self.set("revocations", {"revision": 2, "revoked": [f"a{n}"]}), dict(aid=f"a{n}", target=f"T{n}"))[2],
            "connector_cannot_dedupe": lambda n: (self.approve(f"a{n}", target=f"T{n}"), cfg(operations=False), dict(aid=f"a{n}", target=f"T{n}"))[2],
            "connector_cannot_compare": lambda n: (self.approve(f"a{n}", target=f"T{n}"), cfg(compare=""), dict(aid=f"a{n}", target=f"T{n}"))[2],
            "receipt_failed": lambda n: (self.approve(f"a{n}", target=f"T{n}"), self.plant_dead_marker(), dict(aid=f"a{n}", target=f"T{n}"))[2],
            "claim_failed": lambda n: (self.approve(f"a{n}", target=f"T{n}"), dict(aid=f"a{n}", target=f"T{n}", env={"CHECKED_ACTIONS_FAIL": "claim"}))[1],
        }
        for n, (reason, prepare) in enumerate(cases.items()):
            with self.subTest(reason):
                self.cfg["mode"], saved = "test", copy.deepcopy(self.cfg)
                self.config()
                kw = prepare(n)
                ans = self.ask(**kw)
                self.assertEqual(ans["reason"], reason, ans)
                self.assertIsNone(ans["operation"], ans)
                self.assertIsNone(self.receipts()[-1]["operation"])
                self.cfg = saved
                self.config()
                self.defaults()
                for marker in (self.state / "sending").glob("*.json"):
                    marker.unlink()
        self.assertEqual(self.receipts("claim"), [e for e in self.receipts("claim") if e["operation"]])  # only a claim's own line carries one

    def plant_dead_marker(self):
        (self.state / "sending").mkdir(parents=True, exist_ok=True)
        (self.state / "sending" / ("f" * 64 + ".json")).write_text(json.dumps({"operation": "f" * 64, "at": NOW}))


class Stored(Case):
    """A stored record that parses but is incomplete, or has a field of the wrong type, is damaged, with the behaviour that damage already has."""

    def broken_forms(self, good, healed=()):
        for field in good:
            if field not in healed:
                yield f"without {field}", {k: v for k, v in good.items() if k != field}
        for field in good:
            if field not in healed:
                yield f"{field} of the wrong type", {**good, field: [1] if not isinstance(good[field], list) else "x"}
        yield "an extra field", {**good, "extra": 1}

    def test_a_claim_that_is_incomplete_is_damaged_in_replay_recovery_list_held_and_record_outcome(self):
        self.approve("a")
        self.killed_at("before-send", aid="a")  # a claim, and no receipt
        key = self.key("a")
        path = self.state / "claims" / f"{key}.json"
        good = json.loads(path.read_text())
        for what, bad in self.broken_forms(good, healed=("route",)):  # an older claim has no route
            path.write_text(json.dumps(bad))
            with self.subTest(what):
                self.expect(self.ask(aid="a", receipts=1), "held", "claim_unreadable", 0)  # recovery cannot read it, so it makes no receipt; replay says held
                self.assertEqual(self.person("list_held")["held"], [])
                closing = self.person("record_outcome", operation=key, outcome="applied", evidence="x")
                self.assertEqual((closing["status"], closing["reason"]), ("refused", "not_allowed"))
                self.assertEqual(list((self.state / "outcomes").iterdir()), [])
                self.assertEqual(self.acts(), 0)
        path.write_text(json.dumps(good))
        self.expect(self.ask(aid="a", receipts=2), "held", "asked_again", 0)  # whole again: recovery and replay as usual

    def test_an_outcome_that_is_incomplete_closes_nothing(self):
        self.approve("a")
        self.expect(self.ask(aid="a"), "applied", None, 1)
        key = self.key("a")
        path = self.state / "outcomes" / f"{key}.json"
        good = json.loads(path.read_text())
        self.approve("b")
        for what, bad in self.broken_forms(good):
            path.write_text(json.dumps(bad))
            with self.subTest(what):
                self.expect(self.ask(aid="a"), "held", "asked_again", 1)  # not "applied": nothing is recorded
                self.assertEqual([x["operation"] for x in self.person("list_held")["held"]], [key])
                closing = self.person("record_outcome", operation=key, outcome="applied", evidence="x")
                self.assertEqual((closing["status"], closing["reason"]), ("refused", "not_allowed"))
                self.expect(self.ask(aid="b", run="run-2"), "refused", "approval_used", 1)  # and it proves nothing, so no retry
        path.write_text(json.dumps({**good, "outcome": "maybe"}))
        self.expect(self.ask(aid="a"), "held", "asked_again", 1)
        path.write_text(json.dumps(good))
        self.expect(self.ask(aid="a"), "applied", "asked_again", 1)

    def test_a_sending_marker_that_is_incomplete_still_stops_every_other_send(self):
        self.approve("a")
        self.killed_at("after-send", aid="a")  # a marker whose process is gone
        self.expect(self.ask(aid="a", receipts=2), "held", "asked_again", 1)
        self.approve("b", target="J-2")
        key = self.key("a")
        path = self.state / "sending" / f"{key}.json"
        good = json.loads(path.read_text())
        for what, bad in self.broken_forms(good):
            path.write_text(json.dumps(bad))
            with self.subTest(what):
                self.expect(self.ask(aid="b", target="J-2"), "refused", "receipt_failed", 1)
                self.expect(self.ask(aid="a"), "held", "asked_again", 1)
                self.assertEqual([x["operation"] for x in self.person("list_held")["held"]], [key])
        path.write_text(json.dumps({**good, "operation": 5}))
        self.person("record_outcome", operation=key, outcome="applied", evidence="the ledger shows entry O-1")  # a person's record closes it, whatever the marker
        self.expect(self.ask(aid="b", target="J-2"), "applied", None, 2)

    def test_a_sending_marker_that_is_incomplete_stops_the_sending_while_its_process_is_alive_too(self):
        self.approve("a")
        self.approve("b", target="J-2")
        p, data = self.start(self.request("a"), env={"CHECKED_ACTIONS_AT": "after-send:4"})
        p.stdin.write(data + b"\n")
        p.stdin.close()
        self.reached("after-send", p)  # the sender is alive and holds its lock
        path = self.state / "sending" / f"{self.key('a')}.json"
        path.write_text(json.dumps({"operation": self.key("a")}))  # a field missing
        self.expect(self.ask(aid="b", target="J-2"), "refused", "receipt_failed", 1)
        json.loads(p.stdout.read())
        p.wait()
        for pipe in (p.stdout, p.stderr):
            pipe.close()

    def test_a_receipt_that_is_incomplete_breaks_the_chain_even_with_its_hashes_made_right(self):
        self.approve("a")
        self.expect(self.ask(aid="a"), "applied", None, 1)
        self.expect(self.ask(aid="a"), "applied", "asked_again", 1)
        chain = self.state / "receipts.jsonl"
        good = [json.loads(x) for x in chain.read_text().splitlines()]

        def rewrite(entries):  # seq, prev and hash made right again, so that only the shape is wrong
            prev, lines = CA.GENESIS, []
            for n, e in enumerate(entries, 1):
                e = {k: v for k, v in e.items() if k != "hash"}
                e["seq"], e["prev"] = n, prev
                e["hash"] = prev = CA.sha(CA.canon(e))
                lines.append(CA.canon(e) + "\n")
            chain.write_text("".join(lines))
        rewrite(good)
        self.assertEqual(len(CA.Chain(self.state).entries()), 3)
        for what, bad in self.broken_forms({k: v for k, v in good[1].items() if k != "hash"}, healed=("seq", "prev")):  # rewrite() makes those right; evidence has a form like every other field
            with self.subTest(what):
                rewrite([good[0], bad, good[2]])
                with self.assertRaises(CA.Broken):
                    CA.Chain(self.state).entries()
                ans = self.go(self.request("a"))
                self.assertEqual((ans["reason"], ans["receipt"]), ("receipt_failed", None))

    def test_the_evidence_of_a_receipt_is_null_or_text_in_every_receipt_the_program_writes(self):
        self.approve("a", cap="ledger.pay", payload={"amount": 5})
        self.ask(aid="a", cap="ledger.pay", payload={"amount": 5})  # applied: the connector's text
        self.ask(aid=None)  # a refusal with no detail: null
        self.approve("b", cap="ledger.pay", target="J-2", payload={"amount": 5}, baselines={})
        self.ask(aid="b", cap="ledger.pay", target="J-2", payload={"amount": 5})  # a refusal with detail: text
        self.set("stop", {"revision": 2, "stopped": []})
        self.person("list_held")
        forms = {type(e["evidence"]) for e in self.receipts()}
        self.assertEqual(forms, {str, type(None)})
        self.assertEqual(json.loads([e["evidence"] for e in self.receipts() if e["reason"] == "baseline_missing"][0]), {"source": "ledger-balance"})

    def test_the_recovery_reads_the_chain_again_under_the_lock(self):
        """A process that decided to make a receipt for a claim must not do so when the claim's own call has finished meanwhile."""
        self.approve("a")
        self.approve("b", target="J-2")
        w, wdata = self.start(self.request("a", run="run-w"), env={"CHECKED_ACTIONS_AT": "before-send:4"})
        w.stdin.write(wdata + b"\n")
        w.stdin.close()
        self.reached("before-send", w)  # a claim, its lock held, no receipt yet
        r, rdata = self.start(self.request("b", target="J-2", run="run-r"), env={"CHECKED_ACTIONS_AT": "recover-seen:7"})
        r.stdin.write(rdata + b"\n")
        r.stdin.close()
        self.reached("recover-seen", r)  # R is about to make a receipt for what it takes to be a dead claim
        self.assertEqual(json.loads(w.stdout.read())["status"], "applied")  # W finishes, with its own receipt
        json.loads(r.stdout.read())
        for p in (w, r):
            p.wait()
            for pipe in (p.stdout, p.stderr):
                pipe.close()
        self.assertEqual(sorted(e["reason"] or "" for e in self.receipts()), ["", ""])  # one each: no "restart" receipt for a claim that finished
        self.assert_one_effect(2)


class Borders(Case):
    def test_an_approval_that_expires_between_the_checks_and_the_claim(self):
        soon = time.strftime("%Y-%m-%dT%H:%M:%SZ", time.gmtime(time.time() + 3))
        self.approve("a", expiry=soon)
        p, data = self.start(self.request("a"), now=None, env={"CHECKED_ACTIONS_AT": "before-claim:5"})
        ans = json.loads(p.communicate(data, timeout=60)[0])
        self.expect(ans, "refused", "approval_expired", 0)
        self.assertEqual(list((self.state / "claims").iterdir()), [])

    def test_the_clock_going_backwards_stops_everything(self):
        self.approve("a")
        self.expect(self.ask(aid="a", target="J-2", now=f"{YEAR}-01-01T00:00:05Z"), "refused", "approval_mismatch", 0)
        self.expect(self.ask(aid="a", now=f"{YEAR}-01-01T00:00:01Z"), "refused", "source_unreadable", 0)
        times = [e["time"] for e in CA.Chain(self.state).entries()]
        self.assertEqual(times, sorted(times))

    def test_a_payload_has_one_reading(self):
        self.approve("a", payload={"a": 1, "b": ["x", "é"]})
        raw = b'{"call":"request_action","run":"r","approval":"a","capability":"ledger.write","target":"J-1","payload":{"b":["x","\\u00e9"],  "a":1}}'
        self.expect(self.go(raw), "applied", None, 1)  # another order and spelling of the same JSON: the same hash
        for text in (b'{"x":1.0}', b'{"x":1e0}', b'{"x":NaN}', b'{"x":1,"x":2}', b'{"x":"\\ud800"}', b'\xff\xfe', b'"text"x'):
            self.expect(self.go(raw.replace(b'{"b":["x","\\u00e9"],  "a":1}', text)), "refused", "not_allowed", 1)

    def test_target_names_with_unusual_unicode_or_path_parts(self):
        for n, target in enumerate(("Café ☕ 日本", "../../etc/passwd", "a/b\\c:d", "x" * 200)):
            self.approve(f"a{n}", target=target)
            self.expect(self.ask(aid=f"a{n}", target=target), "applied", None, n + 1)
        for n, target in enumerate(("Café", "evil‮txt", "tab\there", "nul\x00x", "", "x" * 201, "\udc80")):
            self.approve(f"b{n}", target=target if target.isascii() or "\udc80" not in target else "ok")
            raw = json.dumps(self.request(f"b{n}", target=target), ensure_ascii=True).encode()
            self.expect(self.go(raw), "refused", "not_allowed", 4)
        self.assertEqual(sorted(p.name for p in self.tmp.iterdir()), ["config.json", "connector.json", "control", "fixtures", "out", "state"])

    def test_a_claim_file_that_is_empty_or_half_written_is_held_and_nothing_is_sent(self):
        self.approve("a")
        self.state.mkdir(exist_ok=True)
        for sub in ("claims", "outcomes", "locks", "sending"):
            (self.state / sub).mkdir(exist_ok=True)
        claim = self.state / "claims" / f"{self.key('a')}.json"
        for damage in (b"", b'{"key": "abc", "approv'):
            claim.write_bytes(damage)
            self.expect(self.ask(aid="a"), "held", "claim_unreadable", 0)
        claim.unlink()
        claim.symlink_to(self.tmp / "elsewhere")
        self.expect(self.ask(aid="a"), "held", "claim_unreadable", 0)
        self.assertFalse((self.out / "audit.jsonl").exists())

    def test_a_full_disk_when_the_claim_is_written_means_no_send(self):
        self.approve("a")
        self.expect(self.ask(aid="a", env={"CHECKED_ACTIONS_FAIL": "claim"}), "refused", "claim_failed", 0)
        self.assertEqual(self.acts(), 0)
        self.expect(self.ask(aid="a"), "applied", None, 1)  # no claim was made, so the approval is still whole

    def test_links_in_the_storage_folder_are_refused(self):
        self.approve("a")
        self.state.mkdir()
        (self.tmp / "elsewhere").mkdir()
        (self.state / "claims").symlink_to(self.tmp / "elsewhere")
        done = subprocess.run(self.argv("role", "clerk", NOW), input=json.dumps(self.request("a")).encode(), capture_output=True, timeout=60)
        self.assertEqual((done.returncode, self.effects(), list((self.tmp / "elsewhere").iterdir())), (2, 0, []))
        (self.state / "claims").unlink()
        (self.control / "approvals" / "a.json").rename(self.tmp / "a.json")
        (self.control / "approvals" / "a.json").symlink_to(self.tmp / "a.json")
        self.expect(self.ask(aid="a"), "refused", "source_unreadable", 0)

    def test_the_preparer_cannot_approve_and_neither_can_the_role_itself(self):
        self.approve("a", approver="person://ann", prepared_by="person://ann")
        self.expect(self.ask(aid="a"), "refused", "not_allowed", 0)
        self.approve("b", approver="person://zed")  # not a listed person
        self.expect(self.ask(aid="b"), "refused", "not_allowed", 0)
        self.approve("c", approver="clerk")
        self.expect(self.ask(aid="c"), "refused", "not_allowed", 0)

    def test_an_approval_edited_after_it_was_made_no_longer_fits(self):
        self.approve("a")
        rec = json.loads((self.control / "approvals" / "a.json").read_text())
        rec["expiry"] = f"{YEAR + 1}-01-01T00:00:00Z"  # the hash covers the expiry
        (self.control / "approvals" / "a.json").write_text(json.dumps(rec))
        self.expect(self.ask(aid="a"), "refused", "approval_mismatch", 0)



class SeveralDuties(Case):
    """A route that names more than one duty: one approval for each duty, each from a different person, all for exactly the same action. They make one
    claim and are used up together; if one is missing, none is used up."""

    def setUp(self):
        super().setUp()
        rendered = json.loads(self.conn.read_text())
        rendered["company"]["accountable"] += [{"duty": "finance-deputy", "personRef": "person://cat"}, {"duty": "finance-deputy", "personRef": "person://dan"},
                                               {"duty": "finance-deputy", "personRef": "person://ann"}]  # ann holds both duties
        self.conn.write_text(json.dumps(rendered), encoding="utf-8")
        self.cfg["routes"]["ledger.write"]["duty"] = ["finance-owner", "finance-deputy"]
        self.config()

    def both(self, owner="ap1", deputy="ap2", **kw):
        self.duty(owner, "person://ann", "finance-owner", **kw)
        self.duty(deputy, "person://cat", "finance-deputy", **kw)
        return [owner, deputy]

    def duty(self, aid, approver, duty, **kw):
        self.approve(aid, approver=approver, **kw)
        path = self.control / "approvals" / f"{aid}.json"
        rec = json.loads(path.read_text())
        path.write_text(json.dumps({**rec, "duty": duty}), encoding="utf-8")

    def claim_key(self, ids, **kw):
        r = self.request(ids, **kw)
        return CA.sha("\n".join(sorted(ids)) + "\n" + CA.action_hash(r["capability"], r["target"], CA.payload_digest(r["payload"]), "journal", 1, 1, EXPIRY))

    def test_row_23_every_duty_has_its_own_approval_and_the_act_goes_through_once(self):
        ids = self.both()
        answer = self.ask(aid=ids)
        self.expect(answer, "applied", None, 1)
        self.assertEqual(self.receipts()[-1]["approver"], "person://ann, person://cat")
        self.assertEqual([p.name for p in (self.state / "claims").iterdir()], [f"{self.claim_key(ids)}.json"])  # one claim for the two approvals
        again = self.ask(aid=list(reversed(ids)))  # the same two, in the other order, asked again: the recorded result
        self.assertEqual((again["status"], again["operation"]), ("applied", answer["operation"]))
        self.assert_one_effect()

    def test_row_23_one_approval_missing_nothing_is_sent_and_none_is_used_up(self):
        ids = self.both()
        for alone in (["ap1"], "ap1", ["ap2"]):
            self.expect(self.ask(aid=alone), "refused", "no_approval", 0)
        self.assertEqual(list((self.state / "claims").iterdir()), [])
        self.expect(self.ask(aid=ids), "applied", None, 1)  # both are still good

    def test_row_23_one_person_cannot_stand_for_two_duties_nor_one_duty_twice_nor_a_stranger_for_one(self):
        self.duty("ap1", "person://ann", "finance-owner")
        for aid, approver, duty in (("same-person", "person://ann", "finance-deputy"), ("duty-twice", "person://bob", "finance-owner"),
                                    ("not-held", "person://cat", "finance-owner"), ("unknown-duty", "person://cat", "board")):
            self.duty(aid, approver, duty)
            self.expect(self.ask(aid=["ap1", aid]), "refused", "not_allowed", 0)
        self.assertEqual(list((self.state / "claims").iterdir()), [])
        self.duty("ap2", "person://cat", "finance-deputy")
        self.expect(self.ask(aid=["ap1", "ap2", "duty-twice"]), "refused", "not_allowed", 0)  # more approvals than duties
        self.expect(self.ask(aid=["ap1", "ap1"]), "refused", "not_allowed", 0)  # the same approval twice
        self.expect(self.ask(aid=["ap1", "ap2"]), "applied", None, 1)

    def test_an_approval_without_a_duty_does_not_count_on_such_a_route(self):
        self.duty("ap1", "person://ann", "finance-owner")
        self.approve("ap2", approver="person://cat")  # a record without a duty: made for a one-duty route
        self.expect(self.ask(aid=["ap1", "ap2"]), "refused", "not_allowed", 0)

    def test_row_23_the_approvals_must_be_for_exactly_the_same_action(self):
        self.duty("ap1", "person://ann", "finance-owner")
        other_day = f"{YEAR}-01-03T00:00:00Z"
        for aid, kw in (("other-expiry", {"expiry": other_day}), ("other-baselines", {"baselines": {"ledger-balance": "b0"}}),
                        ("other-preparer", {"prepared_by": "person://bob"}), ("other-payload", {"payload": {"text": "Post 10.01"}})):
            self.duty(aid, "person://cat", "finance-deputy", **kw)
            self.expect(self.ask(aid=["ap1", aid]), "refused", "approval_mismatch", 0)
        self.assertEqual(list((self.state / "claims").iterdir()), [])

    def test_row_23_each_approval_is_looked_at_for_withdrawal_and_revocation_and_none_is_used_up(self):
        ids = self.both()
        self.duty("ap2", "person://cat", "finance-deputy", withdrawn=True)
        self.expect(self.ask(aid=ids), "refused", "approval_withdrawn", 0)
        self.duty("ap2", "person://cat", "finance-deputy")
        self.set("revocations", {"revision": 2, "revoked": ["ap2"]})
        self.expect(self.ask(aid=ids), "refused", "revoked", 0)
        self.set("revocations", {"revision": 3, "revoked": []})
        self.expect(self.ask(aid=ids), "applied", None, 1)

    def test_row_23a_an_approval_used_in_one_claim_cannot_join_another_after_a_proved_failure(self):
        ids = self.both()
        self.killed_at("before-send", aid=ids)  # a claim stands, held
        closed = self.go({"call": "record_outcome", "operation": self.claim_key(ids), "outcome": "not_applied", "evidence": "the connector shows no entry"}, kind="person", who="person://ann")
        self.assertEqual(closed["status"], "ok", closed)  # the restart made its own receipt first, so this is not `self.person`
        self.duty("ap3", "person://dan", "finance-deputy")
        self.expect(self.ask(aid=["ap1", "ap3"], run_as="clerk"), "refused", "approval_used", 0)  # ap1 is spent with the first claim
        self.duty("ap4", "person://bob", "finance-owner")
        self.expect(self.ask(aid=["ap4", "ap3"]), "applied", None, 1)  # new approvals for both duties: a retry that is allowed

    def test_a_malformed_duty_list_does_not_start(self):
        for bad in ([], ["finance-owner", "finance-owner"], ["Bad Name"], [1], ["finance-owner", "nobody-holds-this"], {"finance-owner": 1}):
            self.cfg["routes"]["ledger.write"]["duty"] = bad
            self.config()
            done = subprocess.run(self.argv("role", "clerk", NOW), input=b"", capture_output=True, timeout=60)
            self.assertEqual(done.returncode, 2, (bad, done.stderr))


TOTAL = {"cap": "100.00", "period": "month", "timezone": "Europe/London"}


class Totals(Case):
    """A limit on the running total of a route's amounts in a day or a month: counted by size, in one currency, from every earlier claim that is applied, held or unknown, decided
    again at the moment of acting, and safe with requests at the same moment. Each case starts from the smallest state: one payment route and a limits record."""
    N = 0

    def limits(self, total=TOTAL, revision=1, **more):
        caps = {"max_amount": "1000.00", "currency": "GBP", "decimals": 2, **more}
        if total is not None:
            caps["total"] = total
        self.set("limits", {"revision": revision, "caps": {"payments": caps}})

    def setUp(self):
        super().setUp()
        self.limits()

    def pay(self, amount, now=NOW, expiry=EXPIRY, limits=1, cap="ledger.pay", **kw):
        """An approval and a request for one payment to a target of its own. Returns the answer."""
        Totals.N += 1
        aid, target = f"p{Totals.N}", f"J-{Totals.N}"
        payload = {"amount": amount}
        self.approve(aid, cap=cap, target=target, payload=payload, expiry=expiry, limits=limits)
        return self.ask(aid=aid, cap=cap, target=target, payload=payload, run=f"run-{aid}", now=now, **kw)

    def claims(self):
        return [json.loads(p.read_text()) for p in sorted((self.state / "claims").glob("*.json"))]

    def test_a_total_refuses_what_would_take_the_period_over_its_cap_and_the_cap_itself_is_allowed(self):
        self.expect(self.pay("40.00"), "applied", None, 1)
        self.expect(self.pay("59.99"), "applied", None, 2)
        self.expect(self.pay("0.02"), "refused", "over_limit", 2)
        self.expect(self.pay("0.01"), "applied", None, 3)  # exactly the cap
        self.expect(self.pay("0.00"), "applied", None, 4)
        self.expect(self.pay("0.01"), "refused", "over_limit", 4)
        self.assertEqual({c["currency"] for c in self.claims()}, {"GBP"})  # each claim records the currency it was counted in

    def test_a_credit_counts_by_its_size_and_frees_no_room(self):
        self.expect(self.pay("60.00"), "applied", None, 1)
        self.expect(self.pay("-50.00"), "refused", "over_limit", 1)
        self.expect(self.pay("-40.00"), "applied", None, 2)
        self.expect(self.pay("0.01"), "refused", "over_limit", 2)

    def test_a_route_without_a_total_behaves_exactly_as_before(self):
        """The same requests, with no total in the limits record: the answers, the claims and the locks are those of the version before totals, which this test also passes."""
        self.limits(total=None)
        answers = [self.pay(a) for a in ("600.00", "400.00", "0.01", "1000.01", "-1000.00")]
        self.assertEqual([(a["status"], a["reason"]) for a in answers], [("applied", None), ("applied", None), ("applied", None), ("refused", "over_limit"), ("applied", None)])
        self.assertEqual(self.effects(), 4)
        self.assertTrue(all(set(c) - {"route", "currency"} == set(self.claims()[0]) - {"route", "currency"} for c in self.claims()))  # only the two stored fields are new
        self.assertEqual({(c.get("route"), c.get("currency")) for c in self.claims()}, {("payments", "GBP")})
        self.assertEqual([p.name for p in (self.state / "locks").iterdir() if p.name.startswith("m-")], [])  # no lock of a total is taken or made

    def test_another_currency_than_an_earlier_claim_was_counted_in_is_refused_and_not_added(self):
        self.expect(self.pay("10.00"), "applied", None, 1)
        self.limits(revision=2, currency="EUR")
        self.expect(self.pay("10.00", limits=2), "refused", "not_allowed", 1)
        self.assertIn("currency", json.loads(self.receipts()[-1]["evidence"])["why"])
        self.limits(revision=2, currency="EUR", total={**TOTAL, "period": "day"})
        self.expect(self.pay("10.00", limits=2, now=f"{YEAR}-01-01T00:00:00Z"), "refused", "not_allowed", 1)  # the same day: the earlier claim is there, in another currency
        self.expect(self.pay("10.00", limits=2, now=f"{YEAR}-01-02T00:00:00Z", expiry=f"{YEAR}-01-03T00:00:00Z"), "applied", None, 2)

    def test_a_held_claim_counts_and_a_claim_proven_not_applied_does_not(self):
        aid, target, payload = "h1", "J-h1", {"amount": "60.00"}
        self.approve(aid, cap="ledger.pay", target=target, payload=payload)
        self.killed_at("before-send", aid=aid, cap="ledger.pay", target=target, payload=payload)  # claimed, never sent: its outcome is unknown
        self.expect(self.pay("50.00", receipts=2), "refused", "over_limit", 0)  # the restart gives the dead claim its held receipt first
        self.expect(self.pay("40.00"), "applied", None, 1)
        self.person("record_outcome", operation=self.key(aid, cap="ledger.pay", target=target, payload=payload), outcome="not_applied", evidence="the lookup shows no effect and the send never started")
        self.expect(self.pay("60.00"), "applied", None, 2)  # the 60.00 that was proven not to have happened is no longer counted
        self.expect(self.pay("0.01"), "refused", "over_limit", 2)

    def test_the_applied_outcome_of_a_held_claim_stays_counted(self):
        aid, target, payload = "h2", "J-h2", {"amount": "60.00"}
        self.approve(aid, cap="ledger.pay", target=target, payload=payload)
        self.killed_at("before-send", aid=aid, cap="ledger.pay", target=target, payload=payload)
        self.go({"call": "list_held"}, kind="person", who="person://ann")  # the restart gives the dead claim its held receipt
        self.person("record_outcome", operation=self.key(aid, cap="ledger.pay", target=target, payload=payload), outcome="applied", evidence="the supplier's portal shows the payment")
        self.expect(self.pay("50.00"), "refused", "over_limit")

    def test_the_time_that_decides_is_the_claims_own_and_a_new_period_starts_empty(self):
        later = f"{YEAR}-01-31T23:59:59Z"
        self.expect(self.pay("100.00", expiry=f"{YEAR}-03-01T00:00:00Z"), "applied", None, 1)
        self.expect(self.pay("1.00", now=later, expiry=f"{YEAR}-03-01T00:00:00Z"), "refused", "over_limit", 1)
        self.expect(self.pay("100.00", now=f"{YEAR}-02-01T00:00:00Z", expiry=f"{YEAR}-03-01T00:00:00Z"), "applied", None, 2)
        self.expect(self.pay("1.00", now=f"{YEAR}-02-01T00:00:01Z", expiry=f"{YEAR}-03-01T00:00:00Z"), "refused", "over_limit", 2)

    def test_the_month_changes_at_midnight_of_the_stated_zone_and_not_of_utc(self):
        """Tokyo is nine hours ahead: 15:00 UTC on the 31st is midnight on the 1st there."""
        for zone, third in (("Asia/Tokyo", "applied"), ("UTC", "refused")):
            with self.subTest(zone=zone):
                self.setUp()  # a fresh state for each zone
                self.limits(total={**TOTAL, "timezone": zone})
                end = f"{YEAR}-03-01T00:00:00Z"
                self.expect(self.pay("80.00", now=f"{YEAR}-01-31T14:30:00Z", expiry=end), "applied", None, 1)
                self.expect(self.pay("30.00", now=f"{YEAR}-01-31T14:59:59Z", expiry=end), "refused", "over_limit", 1)
                ans = self.pay("30.00", now=f"{YEAR}-01-31T15:00:00Z", expiry=end)
                self.assertEqual(ans["status"], third, ans)

    def test_a_day_in_a_zone_that_changes_its_clock_has_the_hours_it_has(self):
        """London falls back on the last Sunday of October: the local hour 01:00 to 02:00 is there twice and the day has 25 hours. The day is the zone's calendar day."""
        self.limits(total={**TOTAL, "period": "day"})
        end = f"{YEAR + 1}-01-01T00:00:00Z"
        day = clocks_change(YEAR, 10)
        before, after = day - datetime.timedelta(days=1), day + datetime.timedelta(days=1)
        self.expect(self.pay("100.00", now=f"{before}T22:59:59Z", expiry=end), "applied", None, 1)  # 23:59 on the day before
        for at in (f"{day}T00:00:00Z", f"{day}T00:30:00Z", f"{day}T01:30:00Z"):  # 01:00 BST, 01:30 BST, then 01:30 GMT: the same local time twice, one day
            self.expect(self.pay("30.00", now=at, expiry=end), "applied", None)
        self.expect(self.pay("20.00", now=f"{day}T23:30:00Z", expiry=end), "refused", "over_limit")  # 23:30 GMT: still that day, 90.00 used
        self.expect(self.pay("10.00", now=f"{day}T23:59:59Z", expiry=end), "applied", None)
        self.expect(self.pay("100.00", now=f"{after}T00:00:00Z", expiry=end), "applied", None)

    def test_a_day_that_is_shorter_ends_at_the_zones_midnight_too(self):
        self.limits(total={**TOTAL, "period": "day"})
        end = f"{YEAR + 1}-01-01T00:00:00Z"
        day = clocks_change(YEAR, 3)  # the clocks go forward at 01:00 UTC: the day has 23 hours
        self.expect(self.pay("100.00", now=f"{day}T22:59:59Z", expiry=end), "applied", None)  # 23:59 at GMT+1
        self.expect(self.pay("1.00", now=f"{day}T22:59:59Z", expiry=end), "refused", "over_limit")
        self.expect(self.pay("100.00", now=f"{day}T23:00:00Z", expiry=end), "applied", None)  # midnight

    def test_a_clock_that_went_backwards_before_a_claim_stops_the_total_too(self):
        self.expect(self.pay("10.00", now=f"{YEAR}-01-01T10:00:00Z"), "applied", None, 1)
        (path,) = (self.state / "claims").glob("*.json")
        claim = json.loads(path.read_text())
        path.write_text(json.dumps({**claim, "at": f"{YEAR}-01-01T12:00:00Z"}))  # a claim from the future of this clock, which the receipts' own check does not see
        ans = self.pay("10.00", now=f"{YEAR}-01-01T11:00:00Z")
        self.expect(ans, "refused", "not_allowed", 1)
        self.assertIn("clock", json.loads(self.receipts()[-1]["evidence"])["why"])
        self.expect(self.pay("10.00", now=f"{YEAR}-01-01T09:00:00Z"), "refused", "source_unreadable", 1)  # earlier than the newest receipt: the existing rule

    def test_an_earlier_claim_without_an_amount_or_a_currency_stops_the_total_and_is_named(self):
        self.expect(self.pay("10.00"), "applied", None, 1)
        (path,) = (self.state / "claims").glob("*.json")
        claim = json.loads(path.read_text())
        for field in ("amount", "currency"):
            with self.subTest(field=field):
                path.write_text(json.dumps({k: v for k, v in claim.items() if k != field}))
                ans = self.pay("10.00")
                self.expect(ans, "refused", "not_allowed", 1)
                why = json.loads(self.receipts()[-1]["evidence"])["why"]
                self.assertIn(claim["key"][:12], why)
        path.write_text(json.dumps({k: v for k, v in claim.items() if k != "amount"} | {"at": f"{YEAR - 1}-12-31T00:00:00Z"}))  # outside the period it does not matter
        self.expect(self.pay("10.00"), "applied", None, 2)
        path.write_text(json.dumps({k: v for k, v in claim.items() if k != "amount"} | {"capability": "ledger.write", "route": "journal"}))  # another route's claim does not count here
        self.expect(self.pay("10.00"), "applied", None, 3)

    def test_a_damaged_claim_stops_the_action_and_so_does_a_damaged_outcome_naming_the_claim(self):
        self.expect(self.pay("60.00"), "applied", None, 1)
        (path,) = (self.state / "claims").glob("*.json")
        outcome = self.state / "outcomes" / path.name
        outcome.write_text("{")  # damaged: the records cannot be read, so no total is worked out
        self.expect(self.pay("1.00"), "refused", "not_allowed", 1)
        self.assertIn(path.stem[:12], json.loads(self.receipts()[-1]["evidence"])["why"])
        path.write_text("{")
        self.expect(self.pay("1.00"), "refused", "claim_failed", 1)

    def test_a_total_that_cannot_be_used_refuses_and_is_never_taken_as_no_total(self):
        bad = [{"cap": "100.00", "period": "week", "timezone": "Europe/London"}, {"cap": "100.00", "period": "month", "timezone": "Nowhere/Town"},
               {"cap": "100.00", "period": "month", "timezone": "../etc/localtime"}, {"cap": "100.001", "period": "month", "timezone": "UTC"},
               {"cap": "-1.00", "period": "month", "timezone": "UTC"}, {"cap": "100.00", "period": "month"},
               {"cap": "100.00", "period": "month", "timezone": "UTC", "extra": 1}, "100.00", 100, None, [], {}]
        for n, total in enumerate(bad):
            with self.subTest(total=total):
                caps = {"max_amount": "1000.00", "currency": "GBP", "decimals": 2, "total": total}
                self.set("limits", {"revision": 1, "caps": {"payments": caps}})
                self.expect(self.pay("1.00"), "refused", "not_allowed", 0)
        self.set("limits", {"revision": 1, "caps": {"payments": {"max_amount": "1000.00", "decimals": 2, "total": TOTAL}}})  # no currency to count in
        self.expect(self.pay("1.00"), "refused", "not_allowed", 0)
        self.set("limits", {"revision": 1, "caps": {"payments": {"max_amount": 1000, "currency": "GBP", "total": {**TOTAL, "cap": "100.00"}}}})  # a cap with decimals where the record states none
        self.expect(self.pay("1"), "refused", "not_allowed", 0)
        self.set("limits", {"revision": 1, "caps": {"payments": {"max_amount": 1000, "currency": "GBP", "total": {**TOTAL, "cap": 100}}}})  # as before: a whole number
        self.expect(self.pay("60"), "applied", None, 1)
        self.expect(self.pay("60"), "refused", "over_limit", 1)

    def test_a_total_needs_an_action_that_names_an_amount(self):
        self.set("limits", {"revision": 1, "caps": {"sends": {"max_count": 10, "currency": "GBP", "decimals": 2, "total": TOTAL}}})
        self.approve("a", cap="ledger.send", payload={"count": 1})
        self.expect(self.ask(aid="a", cap="ledger.send", payload={"count": 1}), "refused", "not_allowed", 0)

    def test_a_claim_holds_its_route_and_its_currency_with_or_without_a_total(self):
        for total in (TOTAL, None):
            self.limits(total=total)
            self.expect(self.pay("1.00"), "applied")
        self.assertEqual({(c.get("route"), c.get("currency")) for c in self.claims()}, {("payments", "GBP")})

    def test_a_change_of_configuration_does_not_free_room(self):
        """The claim's own route counts: a capability that was removed, or moved to another route, leaves its payments in the total."""
        self.expect(self.pay("60.00"), "applied", None, 1)
        (path,) = (self.state / "claims").glob("*.json")
        path.write_text(json.dumps({**json.loads(path.read_text()), "capability": "ledger.gone"}))  # the capability is no longer configured
        self.expect(self.pay("50.00"), "refused", "over_limit", 1)

    def test_a_claim_from_before_the_route_was_stored_is_read_by_the_configuration_or_refused_and_named(self):
        self.expect(self.pay("60.00"), "applied", None, 1)
        (path,) = (self.state / "claims").glob("*.json")
        claim = {k: v for k, v in json.loads(path.read_text()).items() if k != "route"}
        path.write_text(json.dumps(claim))
        self.expect(self.pay("50.00"), "refused", "over_limit", 1)  # the configuration maps its capability
        self.cfg["routes"]["ledger.update"]["route"] = "payments"  # another capability of the same route, as the configuration says
        self.config()
        path.write_text(json.dumps({**claim, "capability": "ledger.update"}))
        self.expect(self.pay("50.00"), "refused", "over_limit", 1)
        self.cfg["routes"]["ledger.update"]["route"] = "updates"
        self.config()
        path.write_text(json.dumps({**claim, "capability": "ledger.gone"}))
        self.expect(self.pay("1.00"), "refused", "not_allowed", 1)
        self.assertIn(claim["key"][:12], json.loads(self.receipts()[-1]["evidence"])["why"])
        for edit in ({"at": f"{YEAR - 1}-12-31T00:00:00Z"}, {"amount": None}):  # outside the period, or no amount: nothing to count
            body = {k: v for k, v in {**claim, "capability": "ledger.gone", **edit}.items() if v is not None}
            path.write_text(json.dumps(body))
            self.assertEqual(self.pay("1.00")["status"], "applied", edit)

    def test_a_claim_recorded_as_not_applied_counts_for_nothing_and_needs_no_route(self):
        aid, target, payload = "o1", "J-o1", {"amount": "60.00"}
        self.approve(aid, cap="ledger.pay", target=target, payload=payload)
        self.killed_at("before-send", aid=aid, cap="ledger.pay", target=target, payload=payload)
        self.go({"call": "list_held"}, kind="person", who="person://ann")
        key = self.key(aid, cap="ledger.pay", target=target, payload=payload)
        self.person("record_outcome", operation=key, outcome="not_applied", evidence="the lookup shows no effect and the send never started")  # the outcome and its receipt, as the service writes them
        path = self.state / "claims" / f"{key}.json"
        claim = {k: v for k, v in json.loads(path.read_text()).items() if k != "route"}
        path.write_text(json.dumps({**claim, "capability": "ledger.gone"}))
        self.expect(self.pay("100.00"), "applied", None, 1)

    def test_a_route_renamed_still_counts_the_claims_of_its_capability(self):
        self.expect(self.pay("60.00"), "applied", None, 1)
        (path,) = (self.state / "claims").glob("*.json")
        path.write_text(json.dumps({**json.loads(path.read_text()), "route": "old-name"}))
        self.expect(self.pay("50.00"), "refused", "over_limit", 1)

    def test_a_total_on_a_route_that_does_not_limit_the_amount_is_refused_also_when_nothing_would_read_the_limits(self):
        self.set("limits", {"revision": 1, "caps": {"journal": {"max_amount": "1000.00", "currency": "GBP", "decimals": 2, "total": TOTAL}}})
        self.approve("a", payload=PAY)  # ledger.write: the route states no limit, the payload no amount
        self.expect(self.ask(aid="a", payload=PAY), "refused", "not_allowed", 0)
        self.approve("b", target="J-b", payload={"amount": "1.00"})
        self.expect(self.ask(aid="b", target="J-b", payload={"amount": "1.00"}), "refused", "not_allowed", 0)
        (self.control / "limits.json").write_text("{")  # a damaged record might state a total: it stops the route too
        self.approve("c", target="J-c", payload=PAY)
        self.expect(self.ask(aid="c", target="J-c", payload=PAY), "refused", "source_unreadable", 0)

    def test_a_route_with_no_limits_record_or_no_total_in_it_is_exactly_as_before(self):
        (self.control / "limits.json").unlink()
        self.approve("a")
        self.expect(self.ask(aid="a"), "applied", None, 1)
        self.assertEqual(self.receipts()[-1]["limits_revision"], 1)
        self.assertNotIn("limits", self.receipts()[-1]["sources"])  # the record was not a source of this action
        self.set("limits", {"revision": 1, "caps": {"journal": {"max_amount": "5"}, "payments": {"total": TOTAL}}})  # no total for this route
        self.approve("b", target="J-b")
        self.expect(self.ask(aid="b", target="J-b"), "applied", None, 2)
        self.assertNotIn("limits", self.receipts()[-1]["sources"])

    def test_an_amount_that_does_not_fit_the_places_is_an_error_and_the_figures_shown_add_up(self):
        import random
        from fractions import Fraction
        for bad in (Fraction(1, 4), Fraction(35, 100), Fraction(1, 3) * 3 + Fraction(1, 8)):
            with self.assertRaises(ValueError):
                CA.money(bad, 0 if bad.denominator == 4 else 1)
        self.assertEqual(CA.money(Fraction(1, 4), 2), "0.25")
        spec = {"cap": Fraction(10), "decimals": 0}
        try:
            figures = CA.total_figures(spec, Fraction(1, 4), Fraction(1))
        except ValueError as exc:  # a figure that does not fit its places is a failed assertion, not an error that could come from anywhere
            self.fail(f"a figure was cut or refused instead of shown with the places it needs: {exc}")
        self.assertEqual(figures, ("0.25", "1.00", "10.00", "8.75"))  # more places where a figure needs them, one number of places for all
        rng = random.Random(7)
        for _ in range(400):
            decimals = rng.randint(0, 4)
            fixed = lambda places: Fraction(rng.randint(0, 10 ** (places + 3)), 10 ** places)  # noqa: E731
            spec = {"cap": fixed(decimals), "decimals": decimals}
            used, size = fixed(rng.randint(0, 6)), fixed(rng.randint(0, decimals))  # what was used was counted under other decimals, this action under these
            shown = CA.total_figures(spec, used, size)
            read = [Fraction(x) for x in shown]
            self.assertEqual(read, [used, size, spec["cap"], spec["cap"] - used - size])
            self.assertEqual(read[0] + read[1] + read[3], read[2], shown)
            self.assertEqual(len({len(x.partition(".")[2]) for x in shown}), 1, shown)
            self.assertGreaterEqual(len(shown[0].partition(".")[2]), decimals)

    def test_the_decimals_of_the_record_changed_since_an_earlier_claim_still_shows_what_it_was(self):
        self.limits(max_amount="1000.00", total={**TOTAL, "cap": "10.00"})
        self.expect(self.pay("0.25"), "applied")
        self.limits(revision=2, decimals=0, max_amount=1000, total={**TOTAL, "cap": 10})
        ans = self.pay("10", limits=2)
        self.expect(ans, "refused", "over_limit")
        self.assertIn("0.25 used, this action 10.00, cap 10.00", json.loads(self.receipts()[-1]["evidence"])["why"])

    def test_one_balance_for_a_route_whichever_capability_asks_also_after_a_rename(self):
        for cap in ("ledger.pay", "ledger.update"):  # the route has two capabilities; a claim of one counts for the other
            with self.subTest(cap=cap):
                self.setUp()
                self.cfg["routes"]["ledger.update"] = {**ROUTES["ledger.update"], "route": "payments", "limits": "amount"}
                self.config()
                self.expect(self.pay("60.00"), "applied", None, 1)
                caps = {"max_amount": "1000.00", "currency": "GBP", "decimals": 2, "total": TOTAL}
                self.set("limits", {"revision": 1, "caps": {"payments2": caps}})  # the route is renamed, both capabilities with it
                for name in ("ledger.pay", "ledger.update"):
                    self.cfg["routes"][name]["route"] = "payments2"
                self.config()
                aid, target, payload = "x1", "J-x1", {"amount": "50.00"}
                digest = CA.payload_digest(payload)
                self.approve(aid, cap=cap, target=target, payload=payload, hashed=CA.action_hash(cap, target, digest, "payments2", 1, 1, EXPIRY))
                self.expect(self.ask(aid=aid, cap=cap, target=target, payload=payload), "refused", "over_limit", 1)
                aid, target, payload = "x2", "J-x2", {"amount": "40.00"}
                self.approve(aid, cap=cap, target=target, payload=payload, hashed=CA.action_hash(cap, target, CA.payload_digest(payload), "payments2", 1, 1, EXPIRY))
                self.expect(self.ask(aid=aid, cap=cap, target=target, payload=payload), "applied", None, 2)

    def test_a_claim_of_a_route_the_configuration_does_not_know_and_a_capability_mapped_nowhere_is_refused_and_named(self):
        self.expect(self.pay("10.00"), "applied", None, 1)
        (path,) = (self.state / "claims").glob("*.json")
        claim = json.loads(path.read_text())
        path.write_text(json.dumps({**claim, "capability": "ledger.gone", "route": "no-such-route"}))
        self.expect(self.pay("1.00"), "refused", "not_allowed", 1)
        self.assertIn(claim["key"][:12], json.loads(self.receipts()[-1]["evidence"])["why"])
        path.write_text(json.dumps({**claim, "capability": "ledger.gone", "route": "journal"}))  # a route that the configuration knows, of another route: nothing to count
        self.expect(self.pay("1.00"), "applied", None, 2)

    def test_the_clock_is_read_after_the_claims_lock_and_once_for_the_period_the_sum_and_the_claim(self):
        """The clock passes midnight at the end of the month while a request waits for its locks: it is judged and stored by the time it has when it gets them."""
        self.limits(total={**TOTAL, "timezone": "UTC"})
        end = f"{YEAR}-03-01T00:00:00Z"
        self.expect(self.pay("100.00"), "applied", None, 1)  # January is full
        late = f"{YEAR}-02-01T00:00:01Z"
        ans = self.pay("100.00", now=f"{YEAR}-01-31T23:59:59Z", expiry=end, env={"CHECKED_ACTIONS_CLOCK_LATER": late})
        self.expect(ans, "applied", None, 2)  # a new month by the time it holds the lock
        self.assertEqual(sorted(c["at"] for c in self.claims()), [NOW, late])
        self.setUp()
        self.limits(total={**TOTAL, "timezone": "UTC"})
        self.expect(self.pay("100.00"), "applied", None, 1)
        still = f"{YEAR}-01-31T23:59:59Z"
        self.expect(self.pay("100.00", now=f"{YEAR}-01-31T23:59:58Z", expiry=end, env={"CHECKED_ACTIONS_CLOCK_LATER": still}), "refused", "over_limit", 1)

    def test_a_history_with_a_claim_missing_gives_no_total_and_nothing_is_added_up(self):
        self.expect(self.pay("10.00"), "applied", None, 1)
        (path,) = (self.state / "claims").glob("*.json")
        saved = path.read_text()
        path.unlink()  # its receipts and its outcome remain
        self.expect(self.pay("1.00"), "refused", "source_unreadable", 1)
        self.assertIn("incomplete", json.loads(self.receipts()[-1]["evidence"])["why"])
        path.write_text(saved)
        self.expect(self.pay("1.00"), "applied", None, 2)
        self.limits(total=None)  # a route without a total reads no history, as before
        path.unlink()
        self.expect(self.pay("1.00"), "applied", None, 3)

    def stored(self, outcome, receipt):
        """A state with one claim, built by hand: its outcome record (None, or an outcome and its evidence) and one receipt (None, or the outcome that it says). The chain is real."""
        CA.open_state(self.state)
        svc = CA.Service(CA.configuration(self.tmp / "config.json"), self.state, NOW)
        claim = {"key": "k" * 64, "operation": "k" * 64, "approval": "a", "action_hash": "h", "intent": "i", "attempt": 1, "target": "J-1", "payload_hash": "p",
                 "capability": "ledger.pay", "role": "clerk", "run": "r", "call": "c1", "at": NOW, "amount": "5.00", "currency": "GBP", "route": "payments"}
        CA.create(self.state / "claims" / f"{claim['key']}.json", claim)
        if outcome is not None:
            CA.create(self.state / "outcomes" / f"{claim['key']}.json", {"outcome": outcome[0], "by": "ann", "at": NOW, "reference": None, "evidence": outcome[1]})
        if receipt is not None:
            c = {"call": "c1", "who": "clerk", "run": "r", "capability": "ledger.pay", "target": "J-1", "key": claim["key"], "hash": "h"}
            svc.chain.append(svc.entry(c, "receipt", receipt, None, receipt), NOW)
        return svc, claim

    def test_form_and_service_give_the_same_verdict_for_every_combination_of_outcome_and_receipts(self):
        evidence = "the lookup shows no effect"
        table = [  # (outcome record, receipt's outcome) -> the one verdict, or None where the records disagree
            ((None, None), "held"), ((None, "applied"), "held"), ((None, "not_applied"), "held"),
            ((("not_applied", evidence), None), None), ((("not_applied", evidence), "not_applied"), "not_applied"), ((("not_applied", evidence), "applied"), None),
            ((("not_applied", " "), None), "held"), ((("not_applied", " "), "not_applied"), "held"), ((("not_applied", " "), "applied"), None),
            ((("applied", evidence), None), None), ((("applied", evidence), "applied"), "applied"), ((("applied", evidence), "not_applied"), None),
        ]
        for (outcome, receipt), expected in table:
            with self.subTest(outcome=outcome, receipt=receipt):
                self.setUp()
                svc, claim = self.stored(outcome, receipt)
                try:
                    form = CA.attempts(self.state)[0]["state"]
                except CA.Unreadable:
                    form = None
                try:
                    service = svc.state_of(claim)
                except CA.Unreadable:
                    service = None
                self.assertEqual((form, service), (expected, expected))
                self.assertEqual(svc.stands(claim), expected != "not_applied")  # retries and `once` use the same verdict

    def verdicts(self, svc, claim):
        """What the form and the service say about a claim: its state, or None where the records disagree."""
        svc.entries = None
        out = []
        for read in (lambda: CA.attempts(self.state)[0]["state"], lambda: svc.state_of(claim)):
            try:
                out.append(read())
            except CA.Unreadable:
                out.append(None)
        return tuple(out)

    def test_reading_a_stored_outcome_again_never_changes_whether_the_claim_is_settled(self):
        """An answer to the same request asked again repeats the stored outcome in its own receipt. That is no evidence: only the attempt's own receipt and a person's settlement are."""
        evidence = "the lookup shows no effect"
        for outcome in (None, ("not_applied", evidence), ("not_applied", " "), ("applied", evidence)):
            for receipt in (None, "applied", "not_applied"):
                with self.subTest(outcome=outcome, receipt=receipt):
                    self.setUp()
                    svc, claim = self.stored(outcome, receipt)
                    before = self.verdicts(svc, claim)
                    said = outcome[0] if outcome else "unknown"
                    for n in range(2):
                        c = {"call": f"again-{n}", "who": "clerk", "run": "r", "capability": "ledger.pay", "target": "J-1", "key": claim["key"], "hash": "h"}
                        svc.chain.append(svc.entry(c, "receipt", said if outcome else "held", "asked_again", said), NOW)
                        self.assertEqual(self.verdicts(svc, claim), before)

    def test_asking_again_does_not_free_a_target_whose_outcome_has_no_receipt_of_its_own(self):
        self.cfg["routes"]["ledger.pay"]["once"] = True
        self.config()
        aid, target, payload = "e1", "J-e", {"amount": "10.00"}
        self.approve(aid, cap="ledger.pay", target=target, payload=payload)
        self.killed_at("before-send", aid=aid, cap="ledger.pay", target=target, payload=payload)
        key = self.key(aid, cap="ledger.pay", target=target, payload=payload)
        (self.state / "outcomes" / f"{key}.json").write_text(json.dumps({"outcome": "not_applied", "by": "ann", "at": NOW, "reference": None, "evidence": "typed by hand"}))
        self.assertEqual(self.go(self.request(aid=aid, cap="ledger.pay", target=target, payload=payload))["reason"], "asked_again")  # its receipt repeats the stored outcome
        other = {"amount": "11.00"}
        self.approve("e2", cap="ledger.pay", target=target, payload=other, expiry=f"{YEAR}-01-03T00:00:00Z")
        self.assertEqual(self.ask(aid="e2", cap="ledger.pay", target=target, payload=other, run="run-2")["reason"], "once_per_target")

    def test_a_total_whose_records_disagree_is_refused_naming_the_claim(self):
        self.expect(self.pay("10.00"), "applied", None, 1)
        (path,) = (self.state / "claims").glob("*.json")
        (self.state / "outcomes" / path.name).write_text(json.dumps({"outcome": "not_applied", "by": "ann", "at": NOW, "reference": None, "evidence": "typed by hand"}))  # the receipt says applied
        self.expect(self.pay("1.00"), "refused", "not_allowed", 1)
        self.assertIn(path.stem[:12], json.loads(self.receipts()[-1]["evidence"])["why"])

    def test_after_a_crash_between_the_receipt_and_the_outcome_a_person_records_it_again_and_the_target_is_free(self):
        self.cfg["routes"]["ledger.pay"]["once"] = True
        self.config()
        aid, target, payload = "c1", "J-c", {"amount": "10.00"}
        self.approve(aid, cap="ledger.pay", target=target, payload=payload)
        self.killed_at("before-send", aid=aid, cap="ledger.pay", target=target, payload=payload)
        self.go({"call": "list_held"}, kind="person", who="person://ann")
        key = self.key(aid, cap="ledger.pay", target=target, payload=payload)
        self.person("record_outcome", operation=key, outcome="not_applied", evidence="the lookup shows no effect and the send never started")
        (self.state / "outcomes" / f"{key}.json").unlink()  # the process died after the receipt and before the outcome record
        other = {"amount": "11.00"}  # another content for the same target: the rule of `once`, not of a retry
        self.approve("c2", cap="ledger.pay", target=target, payload=other, expiry=f"{YEAR}-01-03T00:00:00Z")
        self.expect(self.ask(aid="c2", cap="ledger.pay", target=target, payload=other, run="run-2"), "refused", "once_per_target", 0)  # held again: it stands
        self.assertEqual([h["operation"] for h in self.person("list_held")["held"]], [key])  # and it is listed
        self.person("record_outcome", operation=key, outcome="not_applied", evidence="the lookup shows no effect and the send never started")
        self.expect(self.ask(aid="c2", cap="ledger.pay", target=target, payload=other, run="run-2"), "applied", None, 1)

    def test_an_outcome_typed_by_hand_without_its_receipt_frees_nothing(self):
        self.cfg["routes"]["ledger.pay"]["once"] = True
        self.config()
        aid, target, payload = "d1", "J-d", {"amount": "10.00"}
        self.approve(aid, cap="ledger.pay", target=target, payload=payload)
        self.killed_at("before-send", aid=aid, cap="ledger.pay", target=target, payload=payload)
        key = self.key(aid, cap="ledger.pay", target=target, payload=payload)
        (self.state / "outcomes" / f"{key}.json").write_text(json.dumps({"outcome": "not_applied", "by": "ann", "at": NOW, "reference": None, "evidence": "typed by hand"}))
        other = {"amount": "11.00"}
        self.approve("d2", cap="ledger.pay", target=target, payload=other, expiry=f"{YEAR}-01-03T00:00:00Z")
        self.expect(self.ask(aid="d2", cap="ledger.pay", target=target, payload=other, run="run-2", receipts=2), "refused", "once_per_target", 0)

    def test_each_route_has_its_own_total(self):
        self.cfg["routes"]["ledger.write"]["limits"] = "amount"
        self.config()
        self.set("limits", {"revision": 1, "caps": {"payments": {"max_amount": "1000.00", "currency": "GBP", "decimals": 2, "total": TOTAL},
                                                    "journal": {"max_amount": "1000.00", "currency": "GBP", "decimals": 2, "total": TOTAL}}})
        self.expect(self.pay("100.00"), "applied", None, 1)
        self.expect(self.pay("100.00", cap="ledger.write"), "applied", None, 2)
        self.expect(self.pay("1.00", cap="ledger.write"), "refused", "over_limit", 2)
        self.expect(self.pay("1.00"), "refused", "over_limit", 2)

    def test_the_limit_is_decided_again_at_the_moment_of_acting_not_when_it_was_approved(self):
        aid, target, payload = "late", "J-late", {"amount": "60.00"}
        self.approve(aid, cap="ledger.pay", target=target, payload=payload)  # approved while nothing was used
        self.expect(self.pay("50.00"), "applied", None, 1)
        self.expect(self.ask(aid=aid, cap="ledger.pay", target=target, payload=payload), "refused", "over_limit", 1)

    # ---- two requests at the same moment ----
    def test_requests_at_the_same_moment_cannot_all_pass_the_total(self):
        """Six processes, each for 30.00 against 100.00, are released together: three get through and three do not, in whatever order."""
        started, wake = [], time.time() + 8
        for n in range(6):
            aid, target, payload = f"w{n}", f"J-w{n}", {"amount": "30.00"}
            self.approve(aid, cap="ledger.pay", target=target, payload=payload)
            started.append(self.start(self.request(aid, cap="ledger.pay", target=target, payload=payload, run=f"run-w{n}"), env={"CHECKED_ACTIONS_AT": f"before-claim:@{wake}"}))
        answers = self.together(*started)
        self.assertEqual(sorted((a["status"], a["reason"]) for a in answers), [("applied", None)] * 3 + [("refused", "over_limit")] * 3)
        self.assertEqual(self.effects(), 3)
        self.assertEqual(len(self.claims()), 3)

    def test_a_request_waits_while_another_holds_the_totals_lock(self):
        """The test holds the lock of the route's total itself: the request may not decide until it is free, whatever the timing."""
        import fcntl
        aid, target, payload = "wait", "J-wait", {"amount": "10.00"}
        self.approve(aid, cap="ledger.pay", target=target, payload=payload)
        (self.state / "locks").mkdir(mode=0o700, parents=True, exist_ok=True)
        fd = os.open(self.state / "locks" / ("m-" + CA.sha("payments")), os.O_RDWR | os.O_CREAT, 0o600)
        self.addCleanup(os.close, fd)
        fcntl.flock(fd, fcntl.LOCK_EX)
        p, data = self.start(self.request(aid, cap="ledger.pay", target=target, payload=payload))
        p.stdin.write(data + b"\n")
        p.stdin.close()
        with self.assertRaises(subprocess.TimeoutExpired):
            p.wait(timeout=8)  # far longer than a request takes
        self.assertEqual(self.effects(), 0)
        fcntl.flock(fd, fcntl.LOCK_UN)
        answer = json.loads(p.stdout.read())
        p.wait(timeout=120)
        for pipe in (p.stdout, p.stderr):
            pipe.close()
        self.assertEqual(answer["status"], "applied", answer)

    def test_the_locks_are_taken_in_one_order_and_a_total_lock_comes_after_the_target_lock_and_before_the_key_lock(self):
        """With the target's lock held (a route that states `once`), a request waits there and has not yet made the total's lock; with the total's lock held it has made the target's."""
        import fcntl
        self.cfg["routes"]["ledger.pay"]["once"] = True
        self.config()
        aid, target, payload = "order", "J-order", {"amount": "10.00"}
        self.approve(aid, cap="ledger.pay", target=target, payload=payload)
        (self.state / "locks").mkdir(mode=0o700, parents=True, exist_ok=True)
        held = self.state / "locks" / ("t-" + CA.sha(CA.canon(["ledger.pay", target])))
        fd = os.open(held, os.O_RDWR | os.O_CREAT, 0o600)
        self.addCleanup(os.close, fd)
        fcntl.flock(fd, fcntl.LOCK_EX)
        p, data = self.start(self.request(aid, cap="ledger.pay", target=target, payload=payload))
        p.stdin.write(data + b"\n")
        p.stdin.close()
        with self.assertRaises(subprocess.TimeoutExpired):
            p.wait(timeout=6)
        self.assertFalse((self.state / "locks" / ("m-" + CA.sha("payments"))).exists(), "the total's lock must not be asked for while the target's is still waited for")
        fcntl.flock(fd, fcntl.LOCK_UN)
        answer = json.loads(p.stdout.read())
        p.wait(timeout=120)
        for pipe in (p.stdout, p.stderr):
            pipe.close()
        self.assertEqual(answer["status"], "applied", answer)
        self.assertTrue((self.state / "locks" / ("m-" + CA.sha("payments"))).exists())


def clocks_change(year, month):
    """The day on which London changes its clock in this year: the last Sunday of March or of October."""
    last = datetime.date(year, month, 31)
    return last - datetime.timedelta(days=(last.weekday() + 1) % 7)


if __name__ == "__main__":
    unittest.main()
