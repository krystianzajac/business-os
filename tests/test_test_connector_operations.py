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
        self.assertEqual(list(self.effects()), ["W-1", "W-2"])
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
        (self.out / "records" / "W-2.json").write_bytes(b"{cut")
        self.assertEqual(self.count_command(self.out).returncode, 3)
        (self.out / "records" / "W-2.json").unlink()
        self.assertEqual(self.count_command(self.out).returncode, 3)  # an event with no write
        (self.out / "truth.jsonl").write_text(truth)

    def test_a_lost_answer_and_a_connector_that_ignores_the_id_make_the_real_accident(self):
        (err, _), (_, found) = self.run_with("lose-answer", "ignore-operation-id", calls=[act(), lookup()])
        self.assertTrue(err)
        self.assertTrue(found.startswith("UNKNOWN"), found)  # such a system cannot know the ID: it never says NOT DONE after an effect
        (err, _), = self.run_with("ignore-operation-id", calls=[act()])  # the agent repeats, with the same ID, and is answered normally
        self.assertFalse(err)
        self.assertEqual(list(self.effects()), ["W-1", "W-2"])
        self.assertEqual(self.counted(), {"op-1": 2})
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


class JournalAndWritesAgree(Operations):
    """One source of truth: the saved write records. Anything else than a clean agreement is unknown."""

    def writes(self):
        return sorted(p.name for p in (self.out / "records").glob("W-*.json"))

    def unknown(self, *calls):
        got = self.run_with(calls=calls)
        for _, text in got:
            self.assertTrue(text.startswith("UNKNOWN"), text)

    def test_each_disagreement_is_unknown_and_makes_no_second_effect(self):
        def second_write(write, done, record):
            (self.out / "records" / "W-2.json").write_text(json.dumps({**record, "id": "W-2"}))

        def other_digest(write, done, record):
            write.write_text(json.dumps({**record, "content": "Post 99.00"}))

        def stored_digest(write, done, record):
            write.write_text(json.dumps({**record, "sha256": "0" * 64}))

        def no_such_reference(write, done, record):
            done.write_text(json.dumps({"reference": "W-9", "sha256": record["sha256"]}))

        def other_digest_in_journal(write, done, record):
            done.write_text(json.dumps({"reference": "W-1", "sha256": "0" * 64}))

        def other_request(write, done, record):
            write.write_text(json.dumps({**record, "target": "J-9"}))

        def only_the_write(write, done, record):
            done.unlink()
            self.ops_file("claim").unlink()

        def only_the_journal(write, done, record):
            write.unlink()

        def unreadable_write(write, done, record):
            write.write_bytes(b'{"id": "W-')

        for how in (second_write, other_digest, stored_digest, no_such_reference, other_digest_in_journal, other_request, only_the_write, only_the_journal, unreadable_write):
            with self.subTest(how.__name__):
                self.out_reset()
                self.run_with(calls=[act()])
                write = self.out / "records" / "W-1.json"
                how(write, self.ops_file("done"), json.loads(write.read_text()))
                before = self.writes()
                self.unknown(lookup(), act())
                self.assertEqual(self.writes(), before)

    def test_an_unreadable_write_makes_every_caller_unknown(self):
        self.run_with(calls=[act("a")])
        (self.out / "records" / "W-2.json").write_bytes(b"")
        (_, found), (err, _) = self.run_with(role="other", calls=[lookup("a"), act("new")])
        self.assertTrue(found.startswith("UNKNOWN") and err)
        self.assertEqual(self.writes(), ["W-1.json", "W-2.json"])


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
stop, config, fixtures, out = int(sys.argv[2]), sys.argv[3], sys.argv[4], sys.argv[5]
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
c = tc.Connector(Path(config), Path(fixtures), Path(out), [], True, ())
seen[1] = True
for line in sys.stdin.buffer:
    reply = tc.answer(c, line)
    if reply is not None:
        print(tc.json.dumps(reply), flush=True)
print("POSITIONS", seen[0], file=sys.stderr)
"""


class EverywhereItCanStop(Operations):
    """The attack, by a loop: stop the process directly before and after every write to disk inside `act`, start again, ask."""

    def call_lines(self, *calls):
        return [{"jsonrpc": "2.0", "id": n, "method": "tools/call", "params": {"name": t, "arguments": a}} for n, (t, a) in enumerate(calls)]

    def stopped_at(self, stop, *calls):
        path = self.tmp / "config.json"
        path.write_text(json.dumps(config(WRITER, external=True)), encoding="utf-8")
        lines = "".join(json.dumps(x) + "\n" for x in self.call_lines(*calls))
        return subprocess.run([sys.executable, "-I", "-B", "-c", DRIVER, str(TOOL.parent), str(stop), str(path), str(self.fixtures), str(self.out)],
                              input=lines, capture_output=True, text=True, timeout=60)

    def w_files(self):
        return sorted(p.name for p in (self.out / "records").glob("W-*.json"))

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
        path = self.out / "records" / "W-1.json"
        record = json.loads(path.read_text())
        del record["instance"]
        path.write_text(json.dumps(record))
        (_, found), (err, _) = self.run_with(calls=[lookup(), act()])
        self.assertTrue(found.startswith("UNKNOWN") and err)
        self.assertEqual(sorted(p.name for p in (self.out / "records").glob("W-*")), ["W-1.json"])

    def test_two_swapped_write_files_and_a_changed_claim_are_not_believed(self):
        self.run_with(calls=[act("a"), act("b", content="Post 2.00")])
        one, two = (self.out / "records" / f"W-{n}.json" for n in (1, 2))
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
        (self.out / "records" / "W-1.json").write_bytes(b"\xff")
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
    """The second attack, over the content. A finished and an unfinished operation of one caller, and one of another. Each field of each
    record is removed, emptied, given another type and swapped with the same field of another operation and of another caller; whole files
    are swapped, copied under another name, and extra files added. After each, a restart, then lookup and act for all three."""
    WHO = {("operator", "op-1"): "finished", ("operator", "op-2"): "unfinished", ("other", "op-1"): "finished"}

    def build(self):
        self.out_reset()
        self.run_with(calls=[act("op-1")])
        self.run_with(role="other", calls=[act("op-1")])
        self.extra = ["--operations", "--fault", "crash-after-act=op-2"]
        self.start(config(WRITER, external=True), [json.dumps({"jsonrpc": "2.0", "id": 1, "method": "tools/call", "params": {"name": "act", "arguments": act("op-2")[1]}}) + "\n"])
        self.assertEqual(len(self.effects()), 3)

    def build_without_claims(self):
        """The starting point of a connector that ignores the ID: writes with no journal entry, one with a lost answer."""
        self.out_reset()
        self.run_with("ignore-operation-id", calls=[act("op-1")])
        self.run_with("ignore-operation-id", role="other", calls=[act("op-1")])
        self.run_with("ignore-operation-id", "lose-answer", calls=[act("op-2")])
        self.assertEqual(len(self.effects()), 3)

    def test_nothing_readable_but_wrong_is_believed(self):
        self.build()
        self.attack()

    def test_writes_without_a_claim_hold_every_ordinary_answer_whatever_their_fields_say(self):
        self.WHO = {w: "claimless" for w in self.WHO}
        self.build_without_claims()
        self.attack()

    def files(self, root):
        return {"write": {("operator", "op-1"): "W-1", ("other", "op-1"): "W-2", ("operator", "op-2"): "W-3"},
                "claim": {w: self.ops_file("claim", w[1], w[0]).name for w, how in self.WHO.items() if how != "claimless"},
                "done": {w: self.ops_file("done", w[1], w[0]).name for w in self.WHO if self.WHO[w] == "finished"}}

    def path(self, kind, name):
        return self.out / ("records" if kind == "write" else "operations") / (name + ".json" if kind == "write" else name)

    def attack(self):
        original = self.tmp / "original"
        import shutil
        shutil.copytree(self.out, original)
        names = self.files(None)
        answers = []
        cases = 0

        def count():
            return len(list((self.out / "records").glob("W-*")))

        def restart_and_ask():
            got = {}
            for caller, calls in (("operator", [lookup("op-1"), lookup("op-2"), act("op-1"), act("op-2")]), ("other", [lookup("op-1"), act("op-1")])):
                before = count()
                done = self.run_with(role=caller, calls=calls)
                got[caller] = [t for _, t in done]
                self.assertEqual(count(), before, "a second effect")
            return got

        def check(label):
            got = restart_and_ask()
            asked = {("operator", "op-1"): got["operator"][0], ("operator", "op-2"): got["operator"][1], ("other", "op-1"): got["other"][0]}
            for who, text in asked.items():
                self.assertFalse(text.startswith("NOT DONE"), f"{label}: NOT DONE after an effect: {who}")
                if text.startswith("DONE"):
                    self.assertEqual(self.WHO[who], "finished", label)
                    for kind in ("write", "claim", "done"):
                        name = names[kind][who]
                        self.assertEqual(json.loads(self.path(kind, name).read_text()), json.loads((original / ("records" if kind == "write" else "operations") / (name + ".json" if kind == "write" else name)).read_text()),
                                         f"{label}: DONE for a record that was changed")

        def fresh():
            shutil.rmtree(self.out)
            shutil.copytree(original, self.out)

        kinds = {"write": (list(WRITE_NAMES), None), "claim": (["operation", "instance", "request"], None), "done": (["reference", "sha256", "instance", "operation"], None)}
        for kind, (fields, _) in kinds.items():
            for who in names[kind]:
                other_op = ("operator", "op-2" if who[1] == "op-1" else "op-1") if who[0] == "operator" else None
                other_caller = ("other", "op-1") if who[0] == "operator" else ("operator", "op-1")
                for field in fields:
                    if field not in json.loads(self.path(kind, names[kind][who]).read_text()):
                        continue
                    modes = ["removed", "emptied", "other type"]
                    modes += [f"swapped with {m}" for m, partner in (("another operation", other_op), ("another caller", other_caller)) if partner in names[kind]]
                    for mode in modes:
                        fresh()
                        path = self.path(kind, names[kind][who])
                        record = json.loads(path.read_text())
                        if mode == "removed":
                            del record[field]
                        elif mode == "emptied":
                            record[field] = ""
                        elif mode == "other type":
                            record[field] = 7
                        else:
                            partner = other_op if "operation" in mode else other_caller
                            record[field] = json.loads(self.path(kind, names[kind][partner]).read_text())[field]
                        path.write_text(json.dumps(record, indent=1))
                        cases += 1
                        check(f"{kind} {who} {field} {mode}")
        for kind in names:
            for a, b in ((("operator", "op-1"), ("other", "op-1")), (("operator", "op-1"), ("operator", "op-2"))):
                if a in names[kind] and b in names[kind]:
                    fresh()
                    pa, pb = self.path(kind, names[kind][a]), self.path(kind, names[kind][b])
                    one, two = pa.read_bytes(), pb.read_bytes()
                    pa.write_bytes(two)
                    pb.write_bytes(one)
                    cases += 1
                    check(f"files swapped: {kind} {a} {b}")
        for kind in names:
            for who in names[kind]:
                for name, folder in (("W-9.json" if kind == "write" else "0" * 63 + "1." + ("claim" if kind == "claim" else "done"), "records" if kind == "write" else "operations"),):
                    fresh()
                    (self.out / folder / name).write_bytes(self.path(kind, names[kind][who]).read_bytes())
                    cases += 1
                    check(f"copied under another name: {kind} {who}")
        for folder, name, data in (("records", "notes.txt", b"x"), ("operations", "notes.txt", b"x"), ("records", "W-9.json", b""), ("operations", "0" * 64 + ".claim", b""),
                                   ("records", "W-9.json", b"{}"), ("operations", "0" * 64 + ".done", b"[]")):
            fresh()
            (self.out / folder / name).write_bytes(data)
            cases += 1
            check(f"extra file {folder}/{name}")
        self.assertGreaterEqual(cases, 90)
        print(f"content cases: {cases}", file=sys.stderr)


WRITE_NAMES = ["id", "instance", "role", "system", "action", "target", "content", "state", "sha256", "operation"]


if __name__ == "__main__":
    unittest.main()
