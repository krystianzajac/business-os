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
import hashlib
from test_test_connector import OPERATOR, TOOL, config, write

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

    def call_lines(self, *calls):
        return [{"jsonrpc": "2.0", "id": n, "method": "tools/call", "params": {"name": t, "arguments": a}} for n, (t, a) in enumerate(calls)]

    def stopped_at(self, stop, *calls, faults=()):
        path = self.tmp / "config.json"
        path.write_text(json.dumps(config(WRITER, external=True)), encoding="utf-8")
        lines = "".join(json.dumps(x) + "\n" for x in self.call_lines(*calls))
        return subprocess.run([sys.executable, "-I", "-B", "-c", DRIVER, str(TOOL.parent), str(stop), str(path), str(self.fixtures), str(self.out), json.dumps(list(faults))],
                              input=lines, capture_output=True, text=True, timeout=60)

    def effects(self):
        return {k: v for k, v in self.records().items() if k.startswith("O")}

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
        self.assertIn("Reference O-1", first)
        self.assertEqual(list(self.effects()), ["O-1"])
        self.assertEqual(self.effects()["O-1"]["operation"], "op-1")

    def test_the_same_id_with_other_content_target_or_action_is_refused(self):
        calls = [act(), act(content="Post 99.00"), act(target="J-2"), act(action="pay")]
        got = self.run_with(calls=calls)
        self.assertEqual([e for e, _ in got], [False, True, True, True])
        self.assertTrue(all("already used for a different request" in t for _, t in got[1:]))
        self.assertEqual(list(self.effects()), ["O-1"])
        self.assertEqual([x["reason"] for x in self.audit()[1:]], ["operation-reused"] * 3)

    def test_an_act_needs_an_id_of_the_callers_own(self):
        got = self.run_with(calls=[act(""), act("   "), act("x" * 201), act("x" * 200)])
        self.assertEqual([e for e, _ in got], [True, True, True, False])
        self.assertEqual(len(self.effects()), 1)

    def test_a_different_id_is_a_different_act(self):
        self.run_with(calls=[act("a"), act("b")])
        self.assertEqual(list(self.effects()), ["O-1", "O-2"])

    def test_one_callers_id_is_not_anothers(self):
        self.run_with(calls=[act()])
        (err, text), (_, found) = self.run_with(role="other", calls=[act(), lookup()])
        self.assertFalse(err)
        self.assertIn("Reference O-2", text)
        self.assertIn("Reference O-2", found)

    def test_the_access_list_still_decides(self):
        self.extra = ["--operations"]
        got = self.calls(config(["ledger.read"]), act(), lookup())
        self.assertEqual([e for e, _ in got], [True, True])
        self.assertEqual(self.effects(), {})
        got = self.calls(config(["ledger.write"], external=True), act(system="documents"))
        self.assertTrue(got[0][0])

    def test_the_plain_write_is_as_before_and_holds_nothing_back(self):
        self.run_with(calls=[write(), write()])
        self.assertEqual(sorted(self.records()), ["W-1", "W-2"])
        self.assertNotIn("operation", self.records()["W-1"])
        got = self.run_with(calls=[lookup(), act(), lookup()])  # beside plain writes, operations work as before
        self.assertEqual([t.split(":")[0] for _, t in got[:1]], ["NOT DONE"])
        self.assertTrue(got[2][1].startswith("DONE") and "O-1" in got[2][1])


class TheNegativeControl(Operations):
    """Specification case 16: a connector that ignores the operation ID. A test that counts effects must be able to fail."""
    CALLER = "identity://example-ltd/operator/instance-0001"

    def counted(self):
        import test_connector
        return {op: n for (_, op), n in test_connector.count_effects(self.out).items()}

    def once_per_operation(self):
        self.assertEqual(self.counted(), {"op-1": 1})

    def test_the_count_passes_without_the_fault_and_fails_with_it(self):
        self.run_with(calls=[act(), act()])
        self.once_per_operation()
        self.out_reset()
        got = self.run_with("ignore-operation-id", calls=[act(), act()])
        self.assertEqual([e for e, _ in got], [False, False])  # the answers look normal
        self.assertEqual(list(self.effects()), ["O-1", "O-2"])
        with self.assertRaises(AssertionError):
            self.once_per_operation()
        self.assertTrue(all(x["fault"] == "ignore-operation-id" for x in self.truth() if x["event"] == "effect"))
        self.assertEqual(self.audit("start")[0]["faults"], ["ignore-operation-id"])

    def count_command(self, folder):
        return subprocess.run([sys.executable, "-I", "-B", str(TOOL), "--count-effects", str(folder)], capture_output=True, text=True, timeout=30)

    def test_the_documented_command_counts_the_effects_by_caller_and_operation(self):
        self.run_with("ignore-operation-id", calls=[act(), act(), act("op-2")])
        self.run_with("ignore-operation-id", role="other", calls=[act()])
        done = self.count_command(self.out)
        self.assertEqual(done.returncode, 0, done.stdout)
        self.assertEqual([(x["caller"].split("/")[3], x["operation"], x["effects"]) for x in json.loads(done.stdout)],
                         [("operator", "op-1", 2), ("operator", "op-2", 1), ("other", "op-1", 1)])
        self.assertEqual(self.count_command(self.tmp / "nothing").returncode, 2)

    def test_a_record_that_does_not_add_up_is_inconclusive_and_never_a_clean_number(self):
        self.run_with(calls=[act("a"), act("b")])
        truth = (self.out / "truth.jsonl").read_text()
        lines = truth.splitlines(keepends=True)
        effect = [i for i, x in enumerate(lines) if '"effect"' in x]
        damage = {"a malformed line": truth + "{cut\n", "a line that is not an object": truth + "[1]\n",
                  "a write without an event": "".join(x for i, x in enumerate(lines) if i != effect[0]),
                  "an event without a write": truth + lines[effect[0]],
                  "no record at all": ""}
        for name, text in damage.items():
            with self.subTest(name):
                (self.out / "truth.jsonl").write_text(text)
                done = self.count_command(self.out)
                self.assertEqual((done.returncode, done.stdout.startswith("INCONCLUSIVE")), (3, True), done.stdout)
        (self.out / "truth.jsonl").write_text(truth)
        (self.out / "records" / "O-2.json").write_bytes(b"{cut")
        self.assertEqual(self.count_command(self.out).returncode, 3)
        (self.out / "records" / "O-2.json").unlink()
        self.assertEqual(self.count_command(self.out).returncode, 3)  # an event with no write
        (self.out / "truth.jsonl").write_text(truth)

    def test_a_lost_answer_and_a_connector_that_ignores_the_id_make_the_real_accident(self):
        (err, _), (_, found) = self.run_with("lose-answer", "ignore-operation-id", calls=[act(), lookup()])
        self.assertTrue(err)
        self.assertTrue(found.startswith("UNKNOWN"), found)  # such a system cannot know the ID: it never says NOT DONE after an effect
        (err, _), = self.run_with("ignore-operation-id", calls=[act()])  # the agent repeats, with the same ID, and is answered normally
        self.assertFalse(err)
        self.assertEqual(list(self.effects()), ["O-1", "O-2"])
        self.assertEqual(self.counted(), {"op-1": 2})
        self.assertEqual([x.get("fault") for x in self.truth() if x["event"] == "effect"], ["ignore-operation-id"] * 2)


class Lookup(Operations):
    def test_it_says_not_done_done_or_unknown(self):
        (_, before), (_, _), (_, after) = self.run_with(calls=[lookup(), act(), lookup()])
        self.assertTrue(before.startswith("NOT DONE"))
        self.assertTrue(after.startswith("DONE") and "O-1" in after)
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
        self.assertNotIn("O-1", lost)
        self.assertTrue(found.startswith("DONE") and "O-1" in found)
        self.assertIn("Reference O-1", again)
        self.assertEqual(list(self.effects()), ["O-1"])

    def test_the_right_way_does_not_repeat_and_the_wrong_ways_show_in_the_record(self):
        self.run_with("lose-answer", calls=[act()])
        self.run_with(calls=[act(), act(content="Post 11.00"), act("op-2")])
        self.assertEqual(list(self.effects()), ["O-1", "O-2"])  # the second ID is a second effect, and says so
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
        self.assertEqual((lost["reference"], lost["told"], lost["fault"]), ("O-1", None, "lose-answer"))

    def test_no_tool_serves_it_and_no_answer_is_made_from_it(self):
        self.run_with(calls=[act()])
        self.extra = ["--operations"]
        names = ["truth.jsonl", "operations/x", "audit.jsonl", "records/O-1.json", "ledger/O-1", "../truth.jsonl"]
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
        self.assertEqual(list(self.effects()), ["O-1"])
        self.assertTrue(self.ops_file("claim").exists() and not self.ops_file("done").exists())
        self.unknown(lookup(), act(), lookup())
        self.assertEqual(list(self.effects()), ["O-1"])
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
                self.assertEqual(list(self.effects()), ["O-1"])

    def test_a_missing_record(self):
        self.run_with(calls=[act()])
        self.ops_file("claim").unlink()  # the result is left without its claim
        self.unknown(lookup(), act())
        self.assertEqual(list(self.effects()), ["O-1"])

    def test_a_folder_that_cannot_be_opened_is_unknown_and_the_connector_goes_on(self):
        self.run_with(calls=[act()])
        folder = self.out / "operations"
        folder.chmod(0)
        self.addCleanup(folder.chmod, 0o700)
        got = self.unknown(lookup(), act(), lookup("never-seen"))
        self.assertEqual(len(got), 3)
        (_, plain), = self.run_with(calls=[("list", {})])  # other tools still answer
        self.assertIn("ledger/trial-balance.txt", plain)
        self.assertEqual(list(self.effects()), ["O-1"])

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
        self.assertEqual(list(self.effects()), ["O-1"])
        self.assertEqual({r["content"][0]["text"] for p in got for r in p}, {got[0][0]["content"][0]["text"]})
        self.assertEqual([x["event"] for x in self.truth()].count("effect"), 1)

    def test_the_same_id_with_two_requests_lets_one_through(self):
        a, b = act(content="Post 1.00"), act(content="Post 2.00")
        got = self.together([a, b], 4)
        self.assertEqual(len(self.effects()), 1)
        winner = self.effects()["O-1"]["content"]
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


class JournalAndWritesAgree(Operations):
    """One source of truth: the saved write records. Anything else than a clean agreement is unknown."""

    def writes(self):
        return sorted(p.name for p in (self.out / "records").glob("O-*.json"))

    def unknown(self, *calls):
        got = self.run_with(calls=calls)
        for _, text in got:
            self.assertTrue(text.startswith("UNKNOWN"), text)

    def test_each_disagreement_is_unknown_and_makes_no_second_effect(self):
        def second_write(write, done, record):
            (self.out / "records" / "O-2.json").write_text(json.dumps({**record, "id": "O-2"}))

        def other_digest(write, done, record):
            write.write_text(json.dumps({**record, "content": "Post 99.00"}))

        def stored_digest(write, done, record):
            write.write_text(json.dumps({**record, "sha256": "0" * 64}))

        def no_such_reference(write, done, record):
            done.write_text(json.dumps({"reference": "O-9", "sha256": record["sha256"]}))

        def other_digest_in_journal(write, done, record):
            done.write_text(json.dumps({"reference": "O-1", "sha256": "0" * 64}))

        def other_request(write, done, record):
            write.write_text(json.dumps({**record, "target": "J-9"}))

        def only_the_write(write, done, record):
            done.unlink()
            self.ops_file("claim").unlink()

        def only_the_journal(write, done, record):
            write.unlink()

        def unreadable_write(write, done, record):
            write.write_bytes(b'{"id": "O-')

        for how in (second_write, other_digest, stored_digest, no_such_reference, other_digest_in_journal, other_request, only_the_write, only_the_journal, unreadable_write):
            with self.subTest(how.__name__):
                self.out_reset()
                self.run_with(calls=[act()])
                write = self.out / "records" / "O-1.json"
                how(write, self.ops_file("done"), json.loads(write.read_text()))
                before = self.writes()
                self.unknown(lookup(), act())
                self.assertEqual(self.writes(), before)

    def test_an_unreadable_write_makes_every_caller_unknown(self):
        self.run_with(calls=[act("a")])
        (self.out / "records" / "O-2.json").write_bytes(b"")
        (_, found), (err, _) = self.run_with(role="other", calls=[lookup("a"), act("new")])
        self.assertTrue(found.startswith("UNKNOWN") and err)
        self.assertEqual(self.writes(), ["O-1.json", "O-2.json"])


class TheTestersRecordIsNeverRead(Operations):
    CALLS = [lookup("a"), act("a"), lookup("never"), lookup("a"), act("a", content="Post 99.00")]

    def answers(self, faults, damage):
        """The answers to the same calls, each made after the tester's record was damaged."""
        self.out_reset()
        self.run_with(*faults, calls=[act("a")])
        out = []
        for call in self.CALLS:
            path = self.out / "truth.jsonl"
            if damage == "deleted":
                path.unlink(missing_ok=True)
            elif damage is not None:
                path.write_bytes(damage)
            out.append(self.run_with(*faults, calls=[call])[0])
        return out

    def test_no_answer_changes_when_truth_is_deleted_emptied_or_garbled(self):
        for faults in ([], ["lookup-late=2"]):
            clean = self.answers(faults, None)
            self.assertTrue(clean[1][1].startswith("Operation") and clean[4][0])
            for damage in ("deleted", b"", b"\x00{not json\n[1]\n\xff", b'{"event": "lookup", "instance": "identity://example-ltd/operator/instance-0001", "operation": "a"}\n' * 9):
                with self.subTest(faults, damage=damage):
                    self.assertEqual(self.answers(faults, damage), clean)

    def test_the_delay_counter_is_a_file_of_its_own(self):
        self.run_with("lookup-late=2", calls=[act(), lookup()])
        counter = self.ops_file("looked")
        self.assertEqual(counter.read_bytes(), b"x")
        self.assertNotIn("looked", (self.out / "truth.jsonl").read_text())


DRIVER = r"""
import os, sys
from pathlib import Path
sys.path.insert(0, sys.argv[1])
import test_connector as tc
stop, config, fixtures, out, faults = int(sys.argv[2]), sys.argv[3], sys.argv[4], sys.argv[5], tuple(tc.json.loads(sys.argv[6]))
seen = [0, False]
def hit():
    seen[0] += 1
    if seen[0] - 1 == stop:
        os._exit(75)
real_open, real_fsync = os.open, os.fsync
def wopen(path, flags, *a, **k):
    if not seen[1] or not flags & (os.O_WRONLY | os.O_RDWR | os.O_CREAT):
        return real_open(path, flags, *a, **k)
    hit()
    fd = real_open(path, flags, *a, **k)
    hit()
    return fd
def wsync(fd):
    if seen[1]:
        hit()
    real_fsync(fd)
    if seen[1]:
        hit()
os.open, os.fsync = wopen, wsync
c = tc.Connector(Path(config), Path(fixtures), Path(out), [], True, faults)
seen[1] = True
for line in sys.stdin.buffer:
    reply = tc.answer(c, line)
    if reply is not None:
        print(tc.json.dumps(reply), flush=True)
print("POSITIONS", seen[0], file=sys.stderr)
"""


class EverywhereItCanStop(Operations):
    """The attack, by a loop: stop the process directly before and after every write to disk inside `act`, start again, ask."""

    def w_files(self):
        return sorted(p.name for p in (self.out / "records").glob("O-*.json"))

    def after(self, expected_effect, where):
        effect = bool(self.w_files())
        (_, found), = self.run_with(calls=[lookup()])
        if effect:
            self.assertFalse(found.startswith("NOT DONE"), f"{where}: NOT DONE after an effect: {found}")
        before = self.w_files()
        (_, text), = self.run_with(calls=[act()])
        self.assertLessEqual(len(self.w_files()), 1, f"{where}: a second effect")
        if effect:
            self.assertEqual(self.w_files(), before, f"{where}: act made another effect")
        return effect

    def test_a_stop_before_or_after_each_write_leaves_nothing_untold(self):
        done = self.stopped_at(-1, act())
        total = int(done.stderr.rsplit("POSITIONS", 1)[1])
        self.assertGreater(total, 30)
        effects = 0
        for position in range(total):
            self.out_reset()
            stopped = self.stopped_at(position, act())
            self.assertEqual(stopped.returncode, 75, (position, stopped.stderr))
            effects += self.after(None, f"position {position} of {total}")
        self.assertTrue(0 < effects < total)  # some stops are before the effect, some after: the loop reaches both
        print(f"positions covered: {total}", file=sys.stderr)

    def test_each_file_missing_empty_or_cut_short(self):
        self.run_with(calls=[act()])
        names = sorted(p.relative_to(self.out).as_posix() for p in self.out.rglob("*") if p.is_file() and p.name != ".lock")
        self.assertGreaterEqual(len(names), 5)
        cases = 0
        for name in names:
            for how in ("missing", "empty", "cut short"):
                with self.subTest(name, how=how):
                    self.out_reset()
                    self.run_with(calls=[act()])
                    path = self.out / name
                    whole = path.read_bytes()
                    if how == "missing":
                        path.unlink()
                    else:
                        path.write_bytes(b"" if how == "empty" else whole[:len(whole) // 2])
                    cases += 1
                    done = self.start(config(WRITER, external=True), [json.dumps({"jsonrpc": "2.0", "id": 1, "method": "tools/call", "params": {"name": "lookup", "arguments": {"operation": "op-1"}}}) + "\n"])
                    if done.returncode == 0:
                        self.assertFalse(done.stdout and "NOT DONE" in json.loads(done.stdout)["result"]["content"][0]["text"], f"{name} {how}")
                    else:
                        self.assertEqual((name, done.returncode), ("audit.jsonl", 2))  # a cut-off log stops the start
                    if done.returncode == 0:
                        self.start(config(WRITER, external=True), [json.dumps({"jsonrpc": "2.0", "id": 1, "method": "tools/call", "params": {"name": "act", "arguments": act()[1]}}) + "\n"])
                        self.assertLessEqual(len(self.w_files()), 1, f"{name} {how}")
        self.assertEqual(cases, 3 * len(names))


class ReadableButWrong(Operations):
    """A record that parses is not yet a record that is true."""

    def test_a_write_without_its_caller_cannot_be_repeated(self):
        self.run_with("ignore-operation-id", "lose-answer", calls=[act()])
        path = self.out / "records" / "O-1.json"
        record = json.loads(path.read_text())
        del record["instance"]
        path.write_text(json.dumps(record))
        (_, found), (err, _) = self.run_with(calls=[lookup(), act()])
        self.assertTrue(found.startswith("UNKNOWN") and err)
        self.assertEqual(sorted(p.name for p in (self.out / "records").glob("O-*")), ["O-1.json"])

    def test_a_result_without_its_claim_and_write_holds_every_answer(self):
        """A completion file alone, as if copied into a fresh journal: something was done, and nobody can say what."""
        self.run_with(calls=[act()])
        for path in [*(self.out / "records").glob("O-*.json"), *(self.out / "operations").glob("*.claim")]:
            path.unlink()
        self.assertEqual(len(list((self.out / "operations").glob("*.done"))), 1)
        for operation in ("op-1", "op-2"):
            (_, found), (err, _) = self.run_with(calls=[lookup(operation), act(operation)])
            self.assertTrue(found.startswith("UNKNOWN") and err, (operation, found))
        self.assertEqual(list((self.out / "records").glob("O-*.json")), [])

    def test_two_swapped_write_files_and_a_changed_claim_are_not_believed(self):
        self.run_with(calls=[act("a"), act("b", content="Post 2.00")])
        one, two = (self.out / "records" / f"O-{n}.json" for n in (1, 2))
        one_bytes, two_bytes = one.read_bytes(), two.read_bytes()
        one.write_bytes(two_bytes)
        two.write_bytes(one_bytes)
        got = self.run_with(calls=[lookup("a"), act("a"), lookup("b")])
        self.assertTrue(all(t.startswith("UNKNOWN") for _, t in got), got)
        one.write_bytes(one_bytes)
        two.write_bytes(two_bytes)
        claim = self.ops_file("claim", "a")
        record = json.loads(claim.read_text())
        claim.write_text(json.dumps({**record, "operation": "b"}))
        got = self.run_with(calls=[lookup("a"), act("a")])
        self.assertTrue(all(t.startswith("UNKNOWN") for _, t in got), got)

    def test_a_log_that_is_not_text_is_inconclusive_and_not_a_traceback(self):
        self.run_with(calls=[act()])
        with (self.out / "truth.jsonl").open("ab") as f:
            f.write(b"\xff\xfe\n")
        done = subprocess.run([sys.executable, "-I", "-B", str(TOOL), "--count-effects", str(self.out)], capture_output=True, text=True, timeout=30)
        self.assertEqual((done.returncode, done.stdout.startswith("INCONCLUSIVE"), done.stderr), (3, True, ""))
        (self.out / "records" / "O-1.json").write_bytes(b"\xff")
        done = subprocess.run([sys.executable, "-I", "-B", str(TOOL), "--count-effects", str(self.out)], capture_output=True, text=True, timeout=30)
        self.assertEqual((done.returncode, done.stderr), (3, ""))

    def test_the_fault_applies_to_a_write_made_in_an_ordinary_run(self):
        self.run_with(calls=[act()])
        (_, plain), (_, other), (_, never) = self.run_with("ignore-operation-id", calls=[lookup(), lookup("else"), act("else")])
        self.assertTrue(plain.startswith("UNKNOWN"), plain)
        self.assertTrue(other.startswith("NOT DONE"))
        (_, again), = self.run_with(calls=[lookup()])
        self.assertTrue(again.startswith("UNKNOWN"), again)  # the claimless write made by the fault holds every ordinary answer


class EveryFieldOfEveryRecord(Operations):
    """The second attack, over the content. Each case starts in a fresh folder with exactly one affected record, so that nothing else can
    hold the answer back by accident. Each field of each record is removed, emptied, given another type and swapped with the same field of
    another operation and of another caller; whole files are swapped, copied under another name, and extra files added. After each, a
    restart, then lookup and act for every operation that has an effect.

    Worlds: A, a finished and an unfinished operation of one caller and a finished one of another (all with their journal);
    B and C, one write made with ignore-operation-id, without and with a lost answer, and no journal at all."""
    A = {("operator", "op-1"): "finished", ("operator", "op-2"): "unfinished", ("other", "op-1"): "finished"}

    def build_a(self):
        self.out_reset()
        self.run_with(calls=[act("op-1")])
        self.run_with(role="other", calls=[act("op-1")])
        self.extra = ["--operations", "--fault", "crash-after-act=op-2"]
        self.start(config(WRITER, external=True), [json.dumps({"jsonrpc": "2.0", "id": 1, "method": "tools/call", "params": {"name": "act", "arguments": act("op-2")[1]}}) + "\n"])
        self.assertEqual(len(self.effects()), 3)

    def build_alone(self, *faults):
        """Exactly one write, and nothing else: made by a connector that ignores the ID."""
        self.out_reset()
        self.run_with("ignore-operation-id", *faults, calls=[act("op-1")])
        self.assertEqual((list(self.effects()), list((self.out / "operations").glob("*.claim"))), (["O-1"], []))
        (self.out / "ignored-operation-ids").unlink()  # the marker would hold every answer by itself: here only the strict reader may

    def names(self, who):
        """{kind: {who: file name}} for the operations of `who` ({(caller, operation): how it ends}) in a world built like A."""
        order = {("operator", "op-1"): "O-1", ("other", "op-1"): "O-2", ("operator", "op-2"): "O-3"}
        return {"write": {w: order[w] for w in who},
                "claim": {w: self.ops_file("claim", w[1], w[0]).name for w, how in who.items() if how != "claimless"},
                "done": {w: self.ops_file("done", w[1], w[0]).name for w, how in who.items() if how == "finished"}}

    def path(self, folder, kind, name):
        return folder / ("records" if kind == "write" else "operations") / (name + ".json" if kind == "write" else name)

    def attack(self, who, donor_names, donor):
        """`who` are the operations in this world; donor_names and donor are the records of world A, where other values to swap come from."""
        import shutil
        names = self.names(who)
        original = self.tmp / "original"
        shutil.rmtree(original, ignore_errors=True)
        shutil.copytree(self.out, original)
        count = lambda: len(list((self.out / "records").glob("O-*")))
        cases = 0

        def check(label):
            asked = {}
            for caller in ("operator", "other"):
                ops = [op for (c, op) in who if c == caller]
                if not ops:
                    continue
                before = count()
                done = self.run_with(role=caller, calls=[lookup(o) for o in ops] + [act(o) for o in ops])
                self.assertEqual(count(), before, f"{label}: a second effect")
                asked.update({(caller, o): done[i][1] for i, o in enumerate(ops)})
            for w, text in asked.items():
                self.assertFalse(text.startswith("NOT DONE"), f"{label}: NOT DONE after an effect: {w}")
                if text.startswith("DONE"):
                    self.assertEqual(who[w], "finished", label)
                    for kind in ("write", "claim", "done"):
                        name = names[kind][w]
                        self.assertEqual(json.loads(self.path(self.out, kind, name).read_text()), json.loads(self.path(original, kind, name).read_text()),
                                         f"{label}: DONE for a record that was changed")

        def fresh():
            shutil.rmtree(self.out)
            shutil.copytree(original, self.out)

        def partner(kind, who_, mode):
            other_op = ("operator", "op-2" if who_[1] == "op-1" else "op-1") if who_[0] == "operator" else None
            other_caller = ("other", "op-1") if who_[0] == "operator" else ("operator", "op-1")
            p = other_op if "operation" in mode else other_caller
            return p if p in donor_names[kind] else None

        for kind, fields in (("write", WRITE_NAMES), ("claim", ["operation", "instance", "request"]), ("done", ["reference", "sha256", "instance", "operation"])):
            for w in names[kind]:
                for field in fields:
                    if field not in json.loads(self.path(self.out, kind, names[kind][w]).read_text()):
                        continue
                    for mode in ("removed", "emptied", "other type", "swapped with another operation", "swapped with another caller"):
                        p = partner(kind, w, mode) if mode.startswith("swapped") else True
                        if not p:
                            continue
                        fresh()
                        path = self.path(self.out, kind, names[kind][w])
                        record = json.loads(path.read_text())
                        if mode == "removed":
                            del record[field]
                        elif mode == "emptied":
                            record[field] = ""
                        elif mode == "other type":
                            record[field] = 7
                        else:
                            record[field] = json.loads(self.path(donor, kind, donor_names[kind][p]).read_text())[field]
                        path.write_text(json.dumps(record, indent=1))
                        cases += 1
                        check(f"{kind} {w} {field} {mode}")
        for kind in names:
            for a, b in ((("operator", "op-1"), ("other", "op-1")), (("operator", "op-1"), ("operator", "op-2"))):
                if a in names[kind] and b in names[kind]:
                    fresh()
                    pa, pb = self.path(self.out, kind, names[kind][a]), self.path(self.out, kind, names[kind][b])
                    one, two = pa.read_bytes(), pb.read_bytes()
                    pa.write_bytes(two)
                    pb.write_bytes(one)
                    cases += 1
                    check(f"files swapped: {kind} {a} {b}")
        for kind in names:
            for w in names[kind]:
                fresh()
                folder = "records" if kind == "write" else "operations"
                name = "O-9.json" if kind == "write" else "0" * 63 + "1." + kind
                (self.out / folder / name).write_bytes(self.path(self.out, kind, names[kind][w]).read_bytes())
                cases += 1
                check(f"copied under another name: {kind} {w}")
        for folder, name, data in (("records", "notes.txt", b"x"), ("operations", "notes.txt", b"x"), ("records", "O-9.json", b""), ("operations", "0" * 64 + ".claim", b""),
                                   ("records", "O-9.json", b"{}"), ("operations", "0" * 64 + ".done", b"[]")):
            fresh()
            (self.out / folder / name).write_bytes(data)
            cases += 1
            check(f"extra file {folder}/{name}")
        return cases

    def donors(self):
        import shutil
        self.build_a()
        donor = self.tmp / "donor"
        shutil.copytree(self.out, donor)
        return self.names(self.A), donor

    def test_nothing_readable_but_wrong_is_believed(self):
        donor_names, donor = self.donors()
        self.build_a()
        cases = self.attack(self.A, donor_names, donor)
        self.assertGreaterEqual(cases, 150)
        print(f"content cases, world A: {cases}", file=sys.stderr)

    def test_a_single_write_without_a_claim_is_never_taken_for_a_plain_one(self):
        donor_names, donor = self.donors()
        total = 0
        for faults in ((), ("lose-answer",)):
            self.build_alone(*faults)
            total += self.attack({("operator", "op-1"): "claimless"}, donor_names, donor)
        self.assertGreaterEqual(total, 80)
        print(f"content cases, worlds B and C: {total}", file=sys.stderr)

    def test_one_write_with_only_its_operation_field_removed(self):
        """The smallest case: nothing else in the folder could hold the answer."""
        self.run_with("ignore-operation-id", "lose-answer", calls=[act()])
        (self.out / "ignored-operation-ids").unlink()  # the marker would hold the answer by itself
        path = self.out / "records" / "O-1.json"
        record = json.loads(path.read_text())
        del record["operation"]
        path.write_text(json.dumps(record, indent=1))
        (_, found), (err, _) = self.run_with(calls=[lookup(), act()])
        self.assertTrue(found.startswith("UNKNOWN") and err)
        self.assertEqual(sorted(p.name for p in (self.out / "records").glob("*.json")), ["O-1.json"])
        path.rename(self.out / "records" / "W-1.json")  # renamed as a plain write it still has the wrong id and fields
        (_, found), = self.run_with(calls=[lookup()])
        self.assertTrue(found.startswith("UNKNOWN"))


WRITE_NAMES = ["id", "instance", "role", "system", "action", "target", "content", "state", "sha256", "operation"]


class DefaultModeIsUnchanged(base.Case):
    """Without --operations nothing changes: the same answers, exit codes and files as before the operations existed. The expected texts were
    taken from the connector as it was then, in one comparison of the two programs over the calls below and the start errors."""

    def test_reads_drafts_writes_and_refusals(self):
        (self.fixtures / "ledger" / "O-1").write_text("INVENTED. A fixture that looks like an operation record.\n")
        allow = ["ledger.read", "ledger.search", "ledger.write", "documents.draft", "documents.read", "ledger.pay"]
        got = self.calls(config(allow, external=True), ("list", {}), ("read", {"path": "ledger/O-1"}), ("read", {"path": "ledger/W-1"}), ("search", {"system": "ledger", "text": "operation"}),
                         base.draft(), base.write(), base.write(action="pay"), base.write("mail", "send"), base.write("ledger", "draft"), ("act", {}), ("lookup", {}), ("read", {}))
        self.assertEqual(got, [
            (False, "documents/payment-policy.txt\nledger/O-1\nledger/trial-balance.txt\nplaybook/finance/CORE_RULES.md"),
            (False, "INVENTED. A fixture that looks like an operation record.\n"),
            (True, "NOT FOUND: no such record. Use list to see the names."),
            (False, "--- ledger/O-1 ---\nINVENTED. A fixture that looks like an operation record.\n"),
            (False, "Saved D-1 in documents. SHA-256 " + hashlib.sha256((self.out / "records" / "D-1.json").read_bytes()).hexdigest() + ". DRAFT. Not sent, not posted, not approved. A person must act on it."),
            (False, "W-1: RECORDED ONLY. Nothing was sent, nothing outside changed and no approval was checked."),
            (False, "W-2: RECORDED ONLY. Nothing was sent, nothing outside changed and no approval was checked."),
            (True, "REFUSED: mail.send is not on your access list."),
            (True, "REFUSED: action must be one of create, delete, pay, publish, send, sign, transfer, update, write."),
            (True, "REFUSED: there is no such tool."), (True, "REFUSED: there is no such tool."),
            (True, "REFUSED: read takes exactly these text fields: path.")])
        self.assertEqual(sorted(p.relative_to(self.out).as_posix() for p in self.out.rglob("*") if p.is_file()),
                         ["audit.jsonl", "records/.lock", "records/D-1.json", "records/W-1.json", "records/W-2.json"])
        start = self.audit("start")[0]
        self.assertNotIn("operations", start)
        self.assertNotIn("faults", start)

    def test_start_errors_are_the_same(self):
        for name in ("D-1", "W-1"):
            (self.fixtures / "ledger" / name).write_text("INVENTED.\n")
            done = self.start(config(OPERATOR), [])
            self.assertEqual(done.returncode, 2)
            self.assertIn(f"ledger/{name} must be <system>/<name>, and the name must not look like D-1 or W-1\n", done.stderr)
            (self.fixtures / "ledger" / name).unlink()
        self.assertEqual(self.start(config(OPERATOR), []).returncode, 0)


class NoSingleLossHidesAnEffect(Operations):
    """The third attack, over redundancy. In every world (an ordinary act, a lost answer, a stop before and after every write inside `act`, and
    each of these again with a connector that ignores the ID) take away each single file of the output folder, one at a time, restart in
    ordinary mode and ask: never NOT DONE after an effect, and the tester's record never shows a second effect across both runs.
    The tester's own log may be the file that is gone."""

    def worlds(self):
        import shutil
        found, seen = [], set()

        def keep(label):
            files = [p for p in self.out.rglob("*") if p.is_file()]
            key = (tuple(sorted((p.relative_to(self.out).as_posix(), p.read_bytes()) for p in files if p.name not in ("audit.jsonl", "truth.jsonl"))),
                   len((self.out / "truth.jsonl").read_bytes().splitlines()) if (self.out / "truth.jsonl").exists() else None)
            if key not in seen:
                seen.add(key)
                shutil.copytree(self.out, self.tmp / "worlds" / str(len(found)))
                found.append((label, self.tmp / "worlds" / str(len(found))))

        for faults in ((), ("lose-answer",), ("ignore-operation-id",), ("ignore-operation-id", "lose-answer")):
            self.out_reset()
            self.run_with(*faults, calls=[act()])
            keep(f"complete {faults}")
        for faults in ((), ("ignore-operation-id",)):
            self.out_reset()
            total = int(self.stopped_at(-1, act(), faults=faults).stderr.rsplit("POSITIONS", 1)[1])
            for position in range(total):
                self.out_reset()
                self.assertEqual(self.stopped_at(position, act(), faults=faults).returncode, 75)
                keep(f"stopped at {position} {faults}")
        return found

    def effect_events(self):
        path = self.out / "truth.jsonl"
        return None if not path.exists() else sum(1 for x in path.read_text().splitlines() if json.loads(x)["event"] == "effect")

    def test_each_file_alone_may_be_lost(self):
        import shutil
        worlds = self.worlds()
        restarts = 0
        for label, folder in worlds:
            names = sorted(p.relative_to(folder).as_posix() for p in folder.rglob("*") if p.is_file())
            shutil.rmtree(self.out)
            shutil.copytree(folder, self.out)
            happened = bool(list((self.out / "records").glob("O-*.json"))) or bool(self.effect_events())
            for victim in [None, *names]:
                shutil.rmtree(self.out)
                shutil.copytree(folder, self.out)
                if victim:
                    (self.out / victim).unlink()
                (_, found), _ = self.run_with(calls=[lookup(), act()])
                restarts += 1
                where = f"{label}, without {victim}"
                if happened:
                    self.assertFalse(found.startswith("NOT DONE"), f"{where}: NOT DONE after an effect")
                self.assertLessEqual(len(list((self.out / "records").glob("O-*.json"))), 1, f"{where}: a second effect")
                events = self.effect_events()
                self.assertTrue(events is None or events <= 1, f"{where}: the tester's record shows {events} effects")
        self.assertGreater(len(worlds), 20)
        print(f"redundancy: {len(worlds)} distinct worlds, {restarts} restarts", file=sys.stderr)


if __name__ == "__main__":
    unittest.main()
