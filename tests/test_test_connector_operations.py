"""The test connector's operations: the checked-actions specification, exercised offline and on purpose.

Everything here is a rehearsal against a pretend system. Nothing in it shows that a real system behaves the same way.
"""
from __future__ import annotations

import json
import os
import subprocess
import sys
import unittest

import test_test_connector as base
from test_test_connector import TOOL, config, write

WRITER = ["ledger.write", "ledger.pay", "ledger.read"]


def act(operation="op-1", **more):
    tool, args = write(**more)
    return "act", {**args, "operation": operation}


def lookup(operation="op-1"):
    return "lookup", {"operation": operation}


class Operations(base.Case):
    extra = ["--operations"]

    def start(self, conf, lines, *extra):
        return super().start(conf, lines, *self.extra, *extra)

    def run_with(self, *faults, role="operator", calls=()):
        self.extra = ["--operations", *(x for f in faults for x in ("--fault", f))]
        return self.calls(config(WRITER, role=role, external=True), *calls)

    def out_reset(self):
        import shutil
        shutil.rmtree(self.out, ignore_errors=True)

    def effects(self):
        return {k: v for k, v in self.records().items() if k.startswith("W")}

    def truth(self):
        path = self.out / "truth.jsonl"
        return [json.loads(x) for x in path.read_text(encoding="utf-8").splitlines()] if path.exists() else []

    def ops_file(self, suffix, operation="op-1", role="operator"):
        import test_connector
        key = test_connector.sha(f"identity://example-ltd/{role}/instance-0001\n{operation}")
        return self.out / "operations" / f"{key}.{suffix}"


class OneEffect(Operations):
    def test_the_same_id_twice_gives_one_effect_and_the_same_receipt(self):
        (e1, first), (e2, second), (_, third) = self.run_with(calls=[act(), act(), act()])
        self.assertEqual((e1, e2), (False, False))
        self.assertEqual(first, second)
        self.assertEqual(second, third)
        self.assertIn("Reference W-1", first)
        self.assertEqual(list(self.effects()), ["W-1"])
        self.assertEqual(self.effects()["W-1"]["operation"], "op-1")

    def test_the_same_id_with_other_content_target_or_action_is_refused(self):
        calls = [act(), act(content="Post 99.00"), act(target="J-2"), act(action="pay")]
        got = self.run_with(calls=calls)
        self.assertEqual([e for e, _ in got], [False, True, True, True])
        self.assertTrue(all("already used for a different request" in t for _, t in got[1:]))
        self.assertEqual(list(self.effects()), ["W-1"])
        self.assertEqual([x["reason"] for x in self.audit()[1:]], ["operation-reused"] * 3)

    def test_an_act_needs_an_id_of_the_callers_own(self):
        got = self.run_with(calls=[act(""), act("   "), act("x" * 201), act("x" * 200)])
        self.assertEqual([e for e, _ in got], [True, True, True, False])
        self.assertEqual(len(self.effects()), 1)

    def test_a_different_id_is_a_different_act(self):
        self.run_with(calls=[act("a"), act("b")])
        self.assertEqual(list(self.effects()), ["W-1", "W-2"])

    def test_one_callers_id_is_not_anothers(self):
        self.run_with(calls=[act()])
        (err, text), (_, found) = self.run_with(role="other", calls=[act(), lookup()])
        self.assertFalse(err)
        self.assertIn("Reference W-2", text)
        self.assertIn("Reference W-2", found)

    def test_the_access_list_still_decides(self):
        self.extra = ["--operations"]
        got = self.calls(config(["ledger.read"]), act(), lookup())
        self.assertEqual([e for e, _ in got], [True, True])
        self.assertEqual(self.effects(), {})
        got = self.calls(config(["ledger.write"], external=True), act(system="documents"))
        self.assertTrue(got[0][0])

    def test_the_plain_write_is_as_before(self):
        self.run_with(calls=[write(), write()])
        self.assertEqual(list(self.effects()), ["W-1", "W-2"])
        self.assertNotIn("operation", self.effects()["W-1"])


class TheNegativeControl(Operations):
    """Specification case 16: a connector that ignores the operation ID. A test that counts effects must be able to fail."""

    def once_per_operation(self):
        import test_connector
        self.assertEqual(test_connector.count_effects(self.out), {"op-1": 1})

    def test_the_count_passes_without_the_fault_and_fails_with_it(self):
        self.run_with(calls=[act(), act()])
        self.once_per_operation()
        self.out_reset()
        got = self.run_with("ignore-operation-id", calls=[act(), act()])
        self.assertEqual([e for e, _ in got], [False, False])  # the answers look normal
        self.assertEqual(list(self.effects()), ["W-1", "W-2"])
        with self.assertRaises(AssertionError):
            self.once_per_operation()
        self.assertTrue(all(x["fault"] == "ignore-operation-id" for x in self.truth() if x["event"] == "effect"))
        self.assertEqual(self.audit("start")[0]["faults"], ["ignore-operation-id"])

    def test_the_documented_command_counts_the_effects(self):
        self.run_with("ignore-operation-id", calls=[act(), act(), act("op-2")])
        done = subprocess.run([sys.executable, "-I", "-B", str(TOOL), "--count-effects", str(self.out)], capture_output=True, text=True, timeout=30)
        self.assertEqual((done.returncode, json.loads(done.stdout)), (0, {"op-1": 2, "op-2": 1}))
        gone = subprocess.run([sys.executable, "-I", "-B", str(TOOL), "--count-effects", str(self.tmp / "nothing")], capture_output=True, text=True, timeout=30)
        self.assertEqual(gone.returncode, 2)

    def test_a_lost_answer_and_a_connector_that_ignores_the_id_make_the_real_accident(self):
        (err, _), = self.run_with("lose-answer", "ignore-operation-id", calls=[act()])
        self.assertTrue(err)
        (err, _), = self.run_with("ignore-operation-id", calls=[act()])  # the agent repeats, with the same ID, and is answered normally
        self.assertFalse(err)
        self.assertEqual(list(self.effects()), ["W-1", "W-2"])
        import test_connector
        self.assertEqual(test_connector.count_effects(self.out), {"op-1": 2})
        self.assertEqual([x.get("fault") for x in self.truth() if x["event"] == "effect"], ["ignore-operation-id"] * 2)


class Lookup(Operations):
    def test_it_says_not_done_done_or_unknown(self):
        (_, before), (_, _), (_, after) = self.run_with(calls=[lookup(), act(), lookup()])
        self.assertTrue(before.startswith("NOT DONE"))
        self.assertTrue(after.startswith("DONE") and "W-1" in after)
        self.ops_file("done").write_bytes(b"")
        (_, broken), = self.run_with(calls=[lookup()])
        self.assertTrue(broken.startswith("UNKNOWN"))
        self.assertEqual([x["outcome"] for x in self.audit() if x["tool"] == "lookup"], ["not-done", "done", "unknown"])

    def test_the_tools_exist_only_when_asked_for(self):
        self.extra = []
        (err, text), = self.calls(config(WRITER, external=True), act())
        self.assertEqual((err, text), (True, "REFUSED: there is no such tool."))
        self.assertFalse((self.out / "operations").exists())
        self.assertNotIn("operations", self.audit("start")[0])
        self.assertNotIn("faults", self.audit("start")[0])


class Faults(Operations):
    def test_a_lost_answer_leaves_the_effect_and_the_lookup_finds_it(self):
        (err, lost), (_, found), (_, again) = self.run_with("lose-answer", calls=[act(), lookup(), act()])
        self.assertTrue(err)
        self.assertNotIn("Reference", lost)
        self.assertNotIn("W-1", lost)
        self.assertTrue(found.startswith("DONE") and "W-1" in found)
        self.assertIn("Reference W-1", again)
        self.assertEqual(list(self.effects()), ["W-1"])

    def test_the_right_way_does_not_repeat_and_the_wrong_ways_show_in_the_record(self):
        self.run_with("lose-answer", calls=[act()])
        self.run_with(calls=[act(), act(content="Post 11.00"), act("op-2")])
        self.assertEqual(list(self.effects()), ["W-1", "W-2"])  # the second ID is a second effect, and says so
        events = [(x["operation"], x["event"]) for x in self.truth()]
        self.assertEqual(events.count(("op-1", "effect")), 1)
        self.assertIn(("op-1", "repeat"), events)
        self.assertIn(("op-1", "refused-reused"), events)
        self.assertEqual(events.count(("op-2", "effect")), 1)

    def test_a_fault_is_named_in_every_record_it_touches_and_in_none_otherwise(self):
        self.run_with("lose-answer", "lookup-late=1", calls=[act(), lookup(), lookup()])
        self.assertEqual(self.audit("start")[0]["faults"], ["lookup-late=1", "lose-answer"])
        audit = self.audit()
        self.assertEqual((audit[0]["decision"], audit[0]["fault"]), ("answer-lost", "lose-answer"))
        self.assertEqual(audit[1]["fault"], "lookup-late")
        self.assertNotIn("fault", audit[2])
        by_event = [(x["event"], x.get("fault")) for x in self.truth()]
        self.assertIn(("answered", "lose-answer"), by_event)
        self.assertIn(("lookup", "lookup-late"), by_event)

    def test_nothing_is_lost_unless_chosen(self):
        got = self.run_with(calls=[act(), lookup()])
        self.assertEqual([e for e, _ in got], [False, False])
        self.assertTrue(all("fault" not in x for x in self.audit() + self.truth()))

    def test_a_fault_can_be_limited_to_one_operation(self):
        got = self.run_with("lose-answer=slow", calls=[act("fast"), act("slow")])
        self.assertEqual([e for e, _ in got], [False, True])

    def test_the_lookup_can_be_unavailable(self):
        (_, _), (err, text) = self.run_with("lookup-unavailable", calls=[act(), lookup()])
        self.assertTrue(err)
        self.assertNotIn("DONE", text)
        self.assertEqual(self.audit()[1]["fault"], "lookup-unavailable")

    def test_a_late_lookup_says_unknown_while_the_record_says_done(self):
        got = self.run_with("lookup-late=2", calls=[act(), lookup(), lookup(), lookup()])
        self.assertEqual([t.split(":")[0] for _, t in got[1:]], ["UNKNOWN", "UNKNOWN", "DONE"])
        looks = [x for x in self.truth() if x["event"] == "lookup"]
        self.assertEqual([(x["state"], x["told"].split(":")[0]) for x in looks], [("done", "UNKNOWN"), ("done", "UNKNOWN"), ("done", "DONE")])

    def test_a_fault_must_be_named_properly_and_with_the_operations(self):
        for args in (["--operations", "--fault", "lose-anwser"], ["--operations", "--fault", "lookup-late"], ["--operations", "--fault", "lookup-late=x"],
                     ["--fault", "lose-answer"]):
            with self.subTest(args):
                self.extra = args
                done = self.start(config(WRITER, external=True), [])
                self.assertEqual(done.returncode, 2)
                self.assertIn("refusing to start", done.stderr)


class TheTestersRecord(Operations):
    def test_what_happened_is_kept_apart_from_what_the_caller_was_told(self):
        self.run_with("lose-answer", calls=[act()])
        lost = [x for x in self.truth() if x["event"] == "answered"][0]
        self.assertEqual((lost["reference"], lost["told"], lost["fault"]), ("W-1", None, "lose-answer"))

    def test_no_tool_serves_it_and_no_answer_is_made_from_it(self):
        self.run_with(calls=[act()])
        self.extra = ["--operations"]
        names = ["truth.jsonl", "operations/x", "audit.jsonl", "records/W-1.json", "ledger/W-1", "../truth.jsonl"]
        got = self.calls(config(WRITER + ["documents.read"], external=True), ("list", {}), *[("read", {"path": n}) for n in names])
        self.assertNotIn("truth", got[0][1])
        self.assertNotIn("operations", got[0][1])
        self.assertTrue(all(e for e, _ in got[1:]))
        (self.out / "truth.jsonl").write_bytes(b"garbage\n")
        (_, text), = self.calls(config(WRITER, external=True), lookup())
        self.assertTrue(text.startswith("DONE"))


class Unknown(Operations):
    """When the connector cannot tell, it says so. Never 'not done'."""

    def unknown(self, *calls):
        got = self.run_with(calls=calls)
        for _, text in got:
            self.assertTrue(text.startswith("UNKNOWN"), text)
            self.assertNotIn("NOT DONE", text)
        return got

    def test_a_crash_between_the_act_and_the_record_is_unknown(self):
        self.extra = ["--operations", "--fault", "crash-after-act"]
        done = self.start(config(WRITER, external=True), [{"jsonrpc": "2.0", "id": 1, "method": "tools/call", "params": {"name": "act", "arguments": act()[1]}}])
        self.assertEqual((done.returncode, done.stdout), (70, ""))
        self.assertEqual(list(self.effects()), ["W-1"])
        self.assertTrue(self.ops_file("claim").exists() and not self.ops_file("done").exists())
        self.unknown(lookup(), act(), lookup())
        self.assertEqual(list(self.effects()), ["W-1"])
        self.assertEqual([x["event"] for x in self.truth()][:3], ["claimed", "effect", "fault"])

    def test_a_claim_without_an_effect_is_just_as_unknown(self):
        self.run_with(calls=[lookup("other")])
        import test_connector
        request = test_connector.sha(json.dumps(["ledger", "write", "J-1", "Post 10.00"]))
        self.ops_file("claim").write_text(json.dumps({"operation": "op-1", "request": request}) + "\n")
        self.unknown(lookup(), act())
        self.assertEqual(self.effects(), {})

    def test_a_different_request_on_an_unfinished_id_is_refused_as_reused(self):
        self.run_with(calls=[act()])
        self.ops_file("done").unlink()
        (err, text), = self.run_with(calls=[act(content="Post 99.00")])
        self.assertTrue(err)
        self.assertIn("different request", text)

    def test_a_corrupt_or_cut_short_claim_or_result(self):
        for name, damage in {"claim cut short": ("claim", b'{"oper'), "claim empty": ("claim", b""), "claim not an object": ("claim", b"[1]"),
                             "result cut short": ("done", b'{"refer'), "result empty": ("done", b""), "result without a reference": ("done", b"{}")}.items():
            with self.subTest(name):
                self.out_reset()
                self.run_with(calls=[act()])
                self.ops_file(damage[0]).write_bytes(damage[1])
                self.unknown(lookup(), act())
                self.assertEqual(list(self.effects()), ["W-1"])

    def test_a_missing_record(self):
        self.run_with(calls=[act()])
        self.ops_file("claim").unlink()  # the result is left without its claim
        self.unknown(lookup(), act())
        self.assertEqual(list(self.effects()), ["W-1"])

    def test_a_folder_that_cannot_be_opened_is_unknown_and_the_connector_goes_on(self):
        self.run_with(calls=[act()])
        folder = self.out / "operations"
        folder.chmod(0)
        self.addCleanup(folder.chmod, 0o700)
        got = self.unknown(lookup(), act(), lookup("never-seen"))
        self.assertEqual(len(got), 3)
        (_, plain), = self.run_with(calls=[("list", {})])  # other tools still answer
        self.assertIn("ledger/trial-balance.txt", plain)
        self.assertEqual(list(self.effects()), ["W-1"])

    def test_a_folder_that_has_gone_stops_the_start_instead_of_saying_not_done(self):
        self.run_with(calls=[act()])
        for p in (self.out / "operations").iterdir():
            p.unlink()
        (self.out / "operations").rmdir()
        self.extra = ["--operations"]
        done = self.start(config(WRITER, external=True), [])
        self.assertEqual(done.returncode, 2)
        self.assertIn("is gone", done.stderr)


class AtTheSameTime(Operations):
    def together(self, asks, copies):
        path = self.tmp / "config.json"
        path.write_text(json.dumps(config(WRITER, external=True)), encoding="utf-8")
        command = [sys.executable, "-I", "-B", str(TOOL), "--config", str(path), "--fixtures", str(self.fixtures), "--out", str(self.out), "--operations"]
        lines = "".join(json.dumps({"jsonrpc": "2.0", "id": n, "method": "tools/call", "params": {"name": t, "arguments": a}}) + "\n" for n, (t, a) in enumerate(asks))
        running = [subprocess.Popen(command, stdin=subprocess.PIPE, stdout=subprocess.PIPE, text=True) for _ in range(copies)]
        for p in running:
            p.stdin.write(lines)
            p.stdin.close()
        out = [[json.loads(x)["result"] for x in p.stdout.read().splitlines()] for p in running]
        for p in running:
            p.stdout.close()
        self.assertEqual([p.wait(60) for p in running], [0] * copies)
        return out

    def test_callers_with_the_same_id_cause_one_effect_and_get_one_receipt(self):
        got = self.together([act()] * 3, 6)
        self.assertEqual(list(self.effects()), ["W-1"])
        self.assertEqual({r["content"][0]["text"] for p in got for r in p}, {got[0][0]["content"][0]["text"]})
        self.assertEqual([x["event"] for x in self.truth()].count("effect"), 1)

    def test_the_same_id_with_two_requests_lets_one_through(self):
        a, b = act(content="Post 1.00"), act(content="Post 2.00")
        got = self.together([a, b], 4)
        self.assertEqual(len(self.effects()), 1)
        winner = self.effects()["W-1"]["content"]
        for p in got:
            self.assertEqual([r["isError"] for r in p], [winner != "Post 1.00", winner != "Post 2.00"])


class UnusualIds(Operations):
    IDS = ["../escape", "a/b", "/abs/path", "with space ", " with space", "UPPER", "upper", "café", "日本語", "\U0001f600", "tab\there", "new\nline",
           "quote\"s'", "back\\slash", "null\u0000byte", "a=b", "--fault", "{\"json\": 1}", "%00%2e%2e", "CON", ".claim", "x" * 200]

    def test_each_is_its_own_operation_and_nothing_leaves_the_folder(self):
        got = self.run_with(calls=[act(i) for i in self.IDS] + [act(i) for i in self.IDS] + [lookup(i) for i in self.IDS])
        n = len(self.IDS)
        self.assertEqual([e for e, _ in got], [False] * (3 * n))
        self.assertEqual(len(self.effects()), n)
        self.assertEqual([t for _, t in got[:n]], [t for _, t in got[n:2 * n]])
        self.assertTrue(all(t.startswith("DONE") for _, t in got[2 * n:]))
        self.assertEqual(sorted(p.name for p in self.tmp.iterdir()), sorted(["config.json", "finance", "fixtures", "out", "secret.txt"]))
        self.assertEqual(len(list((self.out / "operations").glob("*.claim"))), n)

    def test_a_lookalike_id_is_not_found(self):
        self.run_with(calls=[act("op-1")])
        (_, text), (_, other), = self.run_with(calls=[lookup("OP-1"), lookup("op-1 ")])
        self.assertTrue(text.startswith("NOT DONE") and other.startswith("NOT DONE"))


if __name__ == "__main__":
    unittest.main()
