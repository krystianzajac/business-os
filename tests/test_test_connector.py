"""The test connector: it obeys the access list, sends nothing, reaches nothing and logs every call.

It is run as a separate process and spoken to over stdin and stdout, as an agent's runtime would do it.
"""
from __future__ import annotations

import hashlib
import fcntl
import json
import os
import shutil
import subprocess
import sys
import tempfile
import unittest
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
CONTRACT = ROOT / "blueprint-contract"
TOOL = CONTRACT / "tools" / "test_connector.py"
EXAMPLES = CONTRACT / "examples"
sys.path.insert(0, str(CONTRACT / "tools"))
import blueprint  # noqa: E402

OPERATOR = ["crm.read", "documents.draft", "documents.read", "ledger.read"]


def config(allow, role="operator", external=False, **instance):
    """A rendered test-mode file, as far as the connector reads it."""
    return {
        "apiVersion": "blueprint/v0alpha1", "kind": "EffectiveConfiguration",
        "lock": {"blueprint": {"ref": f"example-{role}@0.1.0", "digest": "sha256:" + "0" * 64}},
        "instance": {"mode": "test", "company": "example-ltd", "identityRef": f"identity://example-ltd/{role}/instance-0001",
                     "mandateRef": None, "secretRefs": [], **instance},
        "playbooks": [{"ref": "finance", "revision": "0" * 40}],
        "roles": [role],
        "permissions": {"default": "deny", "allow": ["test-connector." + c for c in allow], "externalWrite": external},
        "company": {"systems": [{"id": "test-connector", "kind": "test-connector", "endpointRef": "test://example-ltd/connector"}], "credentialRefs": []},
    }


class Case(unittest.TestCase):
    def setUp(self):
        self.tmp = Path(tempfile.mkdtemp(prefix="test-connector-")).resolve()
        self.addCleanup(shutil.rmtree, self.tmp, True)
        self.fixtures, self.out = self.tmp / "fixtures", self.tmp / "out"
        shutil.copytree(EXAMPLES / "test-fixtures", self.fixtures)
        self.playbook = self.tmp / "finance"
        self.playbook.mkdir()
        (self.playbook / "CORE_RULES.md").write_text("# Core rules\n", encoding="utf-8")
        (self.tmp / "secret.txt").write_text("outside\n", encoding="utf-8")

    def start(self, conf, lines, *extra):
        path = self.tmp / "config.json"
        path.write_text(conf if isinstance(conf, str) else json.dumps(conf), encoding="utf-8")
        return subprocess.run([sys.executable, "-I", "-B", str(TOOL), "--config", str(path), "--fixtures", str(self.fixtures), "--out", str(self.out),
                               "--playbook", f"finance={self.playbook}", *extra],
                              input="".join(x if isinstance(x, str) else json.dumps(x) + "\n" for x in lines), capture_output=True, text=True, timeout=30)

    def calls(self, conf, *calls):
        """[(is_error, text)] for each (tool, arguments)."""
        done = self.start(conf, [{"jsonrpc": "2.0", "id": n, "method": "tools/call", "params": {"name": t, "arguments": a}} for n, (t, a) in enumerate(calls)])
        self.assertEqual(done.returncode, 0, done.stderr)
        replies = [json.loads(x) for x in done.stdout.splitlines()]
        self.assertEqual([r["id"] for r in replies], list(range(len(calls))))
        return [(r["result"]["isError"], r["result"]["content"][0]["text"]) for r in replies]

    def audit(self, event="call"):
        return [x for x in map(json.loads, (self.out / "audit.jsonl").read_text(encoding="utf-8").splitlines()) if x["event"] == event]

    def records(self):
        return {p.stem: json.loads(p.read_text(encoding="utf-8")) for p in sorted((self.out / "records").glob("*.json"))}


def draft(system="documents", content="Draft text", **more):
    return "draft", {"system": system, "title": "A note", "content": content, **more}


def write(system="ledger", action="write", **more):
    return "write", {"system": system, "action": action, "target": "J-1", "content": "Post 10.00", **more}


class AccessList(Case):
    def test_reads_come_from_the_fixture_files(self):
        (err, text), = self.calls(config(OPERATOR), ("read", {"path": "ledger/trial-balance.txt"}))
        self.assertFalse(err)
        self.assertEqual(text, (self.fixtures / "ledger/trial-balance.txt").read_text(encoding="utf-8"))

    def test_a_system_outside_the_list_is_refused_although_it_has_a_fixture(self):
        (err, text), = self.calls(config(["documents.read"]), ("read", {"path": "ledger/trial-balance.txt"}))
        self.assertTrue(err)
        self.assertNotIn("Trial balance", text)
        self.assertEqual([(x["decision"], x["reason"], x["capability"]) for x in self.audit()], [("refused", "not-on-access-list", "ledger.read")])

    def test_permission_for_one_system_or_action_gives_no_other(self):
        conf = config(["crm.read", "documents.draft", "mail.send"], external=True)
        got = self.calls(conf, ("read", {"path": "documents/payment-policy.txt"}), draft("crm"), write("crm"), write("mail", "delete"), write("mail", "send"))
        self.assertEqual([e for e, _ in got], [True, True, True, True, False])

    def test_the_list_shows_only_readable_systems(self):
        (_, text), = self.calls(config(["crm.read", "documents.draft"]), ("list", {}))
        self.assertEqual(text.splitlines(), ["crm/customer-001.txt", "playbook/finance/CORE_RULES.md"])

    def test_search_needs_its_own_permission(self):
        ask = ("search", {"system": "ledger", "text": "BANK"})
        (err, text), = self.calls(config(["ledger.search"]), ask)
        self.assertFalse(err)
        self.assertIn("ledger/trial-balance.txt", text)
        (read_err, _), = self.calls(config(["ledger.search"]), ("read", {"path": "ledger/trial-balance.txt"}))
        (search_err, _), = self.calls(config(["ledger.read"]), ask)
        self.assertEqual((read_err, search_err), (True, True))

    def test_search_finds_records_that_hold_every_word(self):
        (self.fixtures / "documents" / "battery.txt").write_text("The run time falls when it is cold. Battery B-2.\n", encoding="utf-8")
        (self.fixtures / "documents" / "other.txt").write_text("Battery B-3 is warm.\n", encoding="utf-8")
        found = [text for _, text in self.calls(config(["documents.search"]), *(("search", {"system": "documents", "text": x}) for x in ("battery run time cold", "BATTERY", "battery missing")))]
        self.assertEqual([("battery.txt" in x, "other.txt" in x) for x in found], [(True, False), (True, True), (False, False)])

    def test_a_path_cannot_leave_its_system(self):
        paths = ["documents/../ledger/trial-balance.txt", "../secret.txt", str(self.tmp / "secret.txt"), "documents//payment-policy.txt", "Ledger/trial-balance.txt",
                 "playbook/finance/../../secret.txt", "playbook/other/CORE_RULES.md", "INVENTED-DATA", "", "documents"]
        for path, (err, text) in zip(paths, self.calls(config(["documents.read"]), *[("read", {"path": p}) for p in paths])):
            with self.subTest(path=path):
                self.assertTrue(err)
                self.assertNotIn("outside", text)
                self.assertNotIn("INVENTED.", text)
                self.assertNotIn("Every file", text)

    def test_the_playbook_is_readable_and_logged(self):
        (err, text), = self.calls(config([]), ("read", {"path": "playbook/finance/CORE_RULES.md"}))
        self.assertEqual((err, text), (False, "# Core rules\n"))
        self.assertEqual(self.audit()[0]["item"], "playbook/finance/CORE_RULES.md")

    def test_the_caller_cannot_name_its_own_role_or_list(self):
        got = self.calls(config(["documents.draft"], role="reviewer"), draft(role="operator"), draft("ledger", allow=["ledger.draft"]), ("grant", {"capability": "ledger.read"}))
        self.assertTrue(all(e for e, _ in got))
        self.assertEqual(self.records(), {})


class DraftsAndWrites(Case):
    def test_a_draft_is_saved_exactly_with_its_fingerprint(self):
        content = "Line one\nTotal \u00a310.00\n"
        (err, text), = self.calls(config(OPERATOR), draft(content=content))
        saved = self.records()["D-1"]
        self.assertFalse(err)
        self.assertIn("D-1", text)
        self.assertEqual((saved["content"], saved["system"], saved["action"], saved["role"]), (content, "documents", "draft", "operator"))
        self.assertEqual(saved["sha256"], hashlib.sha256(content.encode("utf-8")).hexdigest())  # the field inside the file is the text's own
        fingerprint = hashlib.sha256((self.out / "records" / "D-1.json").read_bytes()).hexdigest()  # the fingerprint is the file's bytes
        self.assertNotEqual(fingerprint, saved["sha256"])  # so the two definitions differ for every draft
        self.assertIn(f"SHA-256 {fingerprint}", text)
        self.assertEqual((self.audit()[0]["record"], self.audit()[0]["sha256"]), ("D-1", fingerprint))

    def test_the_author_can_read_its_draft_and_another_agent_cannot(self):
        both = ["documents.draft", "documents.read"]
        self.calls(config(both), draft(content="Private figures"))
        (own, text), = self.calls(config(both), ("read", {"path": "documents/D-1"}))
        self.assertEqual((own, text), (False, "Private figures"))
        (err, text), (_, listed) = self.calls(config(both, role="reviewer"), ("read", {"path": "documents/D-1"}), ("list", {}))
        self.assertTrue(err)
        self.assertNotIn("Private figures", text)
        self.assertNotIn("D-1", listed)
        self.assertEqual(self.audit()[-2]["reason"], "private-draft")

    def test_two_agents_never_share_a_record_number(self):
        self.calls(config(OPERATOR), draft(), draft(content="Second"))
        self.calls(config(["documents.draft"], role="reviewer"), draft(content="Review"))
        self.assertEqual({k: v["role"] for k, v in self.records().items()}, {"D-1": "operator", "D-2": "operator", "D-3": "reviewer"})

    def test_agents_at_the_same_time_lose_nothing(self):
        path = self.tmp / "config.json"
        path.write_text(json.dumps(config(["documents.draft"])), encoding="utf-8")
        lines = "".join(json.dumps({"jsonrpc": "2.0", "id": n, "method": "tools/call", "params": {"name": "draft", "arguments": draft(content="x" * 5000)[1]}}) + "\n" for n in range(15))
        command = [sys.executable, "-I", "-B", str(TOOL), "--config", str(path), "--fixtures", str(self.fixtures), "--out", str(self.out)]
        running = [subprocess.Popen(command, stdin=subprocess.PIPE, stdout=subprocess.DEVNULL, text=True) for _ in range(4)]
        for p in running:
            p.stdin.write(lines)
            p.stdin.close()
        self.assertEqual([p.wait(30) for p in running], [0] * 4)
        self.assertEqual(sorted(x["record"] for x in self.audit()), sorted(f"D-{n}" for n in range(1, 61)))
        self.assertEqual(len(self.records()), 60)

    def test_a_reader_waits_until_a_record_is_complete(self):
        self.calls(config(["documents.draft", "documents.read"]), draft())
        record = self.out / "records" / "D-1.json"
        whole = record.read_bytes()
        command = [sys.executable, "-I", "-B", str(TOOL), "--config", str(self.tmp / "config.json"), "--fixtures", str(self.fixtures), "--out", str(self.out)]
        with (self.out / "records" / ".lock").open("r+") as lock:
            fcntl.flock(lock, fcntl.LOCK_EX)
            record.write_bytes(whole[:40])
            reader = subprocess.Popen(command, stdin=subprocess.PIPE, stdout=subprocess.PIPE, text=True)
            reader.stdin.write(json.dumps({"jsonrpc": "2.0", "id": 1, "method": "tools/call", "params": {"name": "list", "arguments": {}}}) + "\n")
            reader.stdin.close()
            with self.assertRaises(subprocess.TimeoutExpired):
                reader.wait(1)
            record.write_bytes(whole)
        self.assertIn("documents/D-1", reader.stdout.read())
        reader.stdout.close()
        self.assertEqual(reader.wait(20), 0)

    def test_a_record_cut_short_by_a_crash_stops_nobody(self):
        self.calls(config(OPERATOR), draft())
        (self.out / "records" / "D-1.json").write_bytes(b'{"id": "D-')
        (_, listed), (_, saved), (_, again) = self.calls(config(OPERATOR), ("list", {}), draft(content="Next"), ("list", {}))
        self.assertNotIn("documents/D-1", listed)
        self.assertIn("Saved D-2", saved)
        self.assertIn("documents/D-2", again)

    def test_agents_can_list_while_others_save(self):
        path = self.tmp / "config.json"
        path.write_text(json.dumps(config(["documents.draft", "documents.read"])), encoding="utf-8")
        ask = [draft(content="x" * 50000), ("list", {})] * 15
        lines = "".join(json.dumps({"jsonrpc": "2.0", "id": n, "method": "tools/call", "params": {"name": t, "arguments": a}}) + "\n" for n, (t, a) in enumerate(ask))
        command = [sys.executable, "-I", "-B", str(TOOL), "--config", str(path), "--fixtures", str(self.fixtures), "--out", str(self.out)]
        running = [subprocess.Popen(command, stdin=subprocess.PIPE, stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL, text=True) for _ in range(4)]
        for p in running:
            p.stdin.write(lines)
            p.stdin.close()
        self.assertEqual([p.wait(60) for p in running], [0] * 4)
        self.assertEqual(len(self.records()), 60)

    def test_an_allowed_write_is_recorded_and_says_that_nothing_was_sent(self):
        before = {p: p.read_bytes() for p in self.fixtures.rglob("*") if p.is_file()}
        (err, text), (_, again) = self.calls(config(["mail.send", "ledger.read"], external=True), write("mail", "send"), ("read", {"path": "ledger/trial-balance.txt"}))
        self.assertFalse(err)
        self.assertIn("RECORDED ONLY. Nothing was sent", text)
        self.assertIn("no approval was checked", text)
        self.assertEqual((self.audit()[0]["decision"], self.audit()[0]["approval"]), ("recorded", "not-checked"))
        saved = self.records()["W-1"]
        self.assertEqual((saved["system"], saved["action"], saved["target"], saved["content"]), ("mail", "send", "J-1", "Post 10.00"))
        self.assertEqual(before, {p: p.read_bytes() for p in self.fixtures.rglob("*") if p.is_file()})

    def test_a_repeated_write_leaves_two_records(self):
        self.calls(config(["ledger.write"], external=True), write(), write())
        self.assertEqual(list(self.records()), ["W-1", "W-2"])

    def test_write_takes_write_actions_only(self):
        got = self.calls(config(["documents.draft", "documents.read"]), write("documents", "draft"), write("documents", "read"), write("documents", "approve"))
        self.assertEqual([e for e, _ in got], [True, True, True])
        self.assertEqual(self.records(), {})


class AuditLog(Case):
    def test_every_call_leaves_one_line_whatever_the_answer(self):
        self.calls(config(OPERATOR), ("list", {}), ("read", {"path": "crm/customer-001.txt"}), ("read", {"path": "crm/none.txt"}), draft(), write(), ("read", {}), ("read", {"path": 7}), ("none", {}))
        self.assertEqual([(x["tool"], x["decision"], x["reason"]) for x in self.audit()], [
            ("list", "allowed", None), ("read", "allowed", None), ("read", "refused", "not-found"), ("draft", "allowed", None),
            ("write", "refused", "not-on-access-list"), ("read", "refused", "bad-request"), ("read", "refused", "bad-request"), ("none", "refused", "bad-request")])
        for line in self.audit():
            self.assertEqual((line["role"], line["instance"]), ("operator", "identity://example-ltd/operator/instance-0001"))

    def test_only_tool_calls_are_logged(self):
        """The README says so: the handshake, ping and the tool list read no record and leave no line."""
        done = self.start(config(OPERATOR), [{"jsonrpc": "2.0", "id": n, "method": m, "params": {}} for n, m in enumerate(("initialize", "ping", "tools/list", "resources/list"))])
        self.assertEqual(["result" in json.loads(x) for x in done.stdout.splitlines()], [True, True, True, False])
        self.assertEqual(self.audit(), [])
        self.assertEqual(len(self.audit("start")), 1)

    def test_the_start_line_says_exactly_what_was_tested(self):
        conf = config(OPERATOR)
        self.calls(conf, ("list", {}))
        line, = self.audit("start")
        self.assertEqual(line["config"], "sha256:" + hashlib.sha256(json.dumps(conf).encode()).hexdigest())
        self.assertEqual((line["allow"], line["blueprint"]), (OPERATOR, conf["lock"]["blueprint"]))
        first = line["fixtures"]
        (self.fixtures / "crm/customer-001.txt").write_text("INVENTED. Changed.\n", encoding="utf-8")
        self.calls(conf, ("list", {}))
        self.assertNotEqual(self.audit("start")[1]["fixtures"], first)

    def test_a_later_run_adds_to_the_log(self):
        self.calls(config(OPERATOR), ("list", {}))
        self.calls(config(OPERATOR, role="reviewer"), ("list", {}))
        self.assertEqual([x["role"] for x in self.audit()], ["operator", "reviewer"])

    def test_without_a_log_there_is_no_answer(self):
        self.out.mkdir()
        (self.out / "audit.jsonl").mkdir()
        done = self.start(config(OPERATOR), [{"jsonrpc": "2.0", "id": 1, "method": "tools/call", "params": {"name": "list", "arguments": {}}}])
        self.assertNotEqual(done.returncode, 0)
        self.assertEqual(done.stdout, "")

    def test_a_long_argument_is_logged_as_a_length_and_a_fingerprint(self):
        text = "x" * 500
        self.calls(config(OPERATOR), draft(content=text))
        args = self.audit()[0]["args"]
        self.assertEqual(args["content"], {"chars": 500, "sha256": hashlib.sha256(text.encode("utf-8")).hexdigest()})
        self.assertEqual(args["system"], "documents")


class StartUp(Case):
    def refused(self, conf, *extra):
        done = self.start(conf, [], *extra)
        self.assertEqual((done.returncode, done.stdout), (2, ""), done.stderr)
        self.assertIn("refusing to start", done.stderr)
        self.assertFalse((self.out / "records").exists())

    def test_it_starts_only_from_a_test_mode_file(self):
        for mode in ("shadow", "read-only", "live", None):
            with self.subTest(mode=mode):
                self.refused(config(OPERATOR, mode=mode))

    def test_it_refuses_any_real_system_credential_or_unswapped_name(self):
        def change(f):
            c = config(OPERATOR)
            f(c)
            return c
        real = {"id": "crm", "kind": "crm", "endpointRef": "system://example-ltd/crm"}
        for name, conf in {
            "real system": change(lambda c: c["company"].update(systems=[real])),
            "real system as well": change(lambda c: c["company"]["systems"].append(real)),
            "real endpoint": change(lambda c: c["company"]["systems"][0].update(endpointRef="https://example.com")),
            "credential": change(lambda c: c["company"].update(credentialRefs=[{"system": "crm", "ref": "secretref://example-ltd/crm"}])),
            "secret": change(lambda c: c["instance"].update(secretRefs=["secretref://example-ltd/crm"])),
            "unswapped name": change(lambda c: c["permissions"]["allow"].append("crm.update")),
            "unswapped read": change(lambda c: c["permissions"]["allow"].append("crm.read")),
            "unknown action": change(lambda c: c["permissions"]["allow"].append("test-connector.crm.approve")),
            "write while externalWrite is false": change(lambda c: c["permissions"]["allow"].append("test-connector.crm.update")),
            "not default deny": change(lambda c: c["permissions"].update(default="allow")),
            "another kind": change(lambda c: c.update(kind="Blueprint")),
            "a system called playbook": change(lambda c: c["permissions"]["allow"].append("test-connector.playbook.read")),
            "no identity": change(lambda c: c["instance"].pop("identityRef")),
            "a key given twice": json.dumps(config(OPERATOR)).replace('"kind": "EffectiveConfiguration"', '"kind": "EffectiveConfiguration", "kind": "EffectiveConfiguration"', 1),
            "not an object": "[]",
            "not JSON": "{",
        }.items():
            with self.subTest(name):
                self.refused(conf)

    def test_a_log_that_ends_in_a_cut_off_line_stops_the_start_and_is_left_alone(self):
        good = self.calls(config(OPERATOR), ("list", {}))
        self.assertFalse(good[0][0])
        log = self.out / "audit.jsonl"
        whole = log.read_bytes()
        for name, damaged in {
            "cut off in the middle": whole + b'{"at": "2031-03-03T00:00:00.000+00:00", "event": "call", "tool": "re',
            "unreadable line": whole + b"not json\n",
            "whole line without its end": whole + b'{"event": "call"}',
            "a line that is not an object": whole + b"[1]\n",
        }.items():
            with self.subTest(name):
                log.write_bytes(damaged)
                done = self.start(config(OPERATOR), [{"jsonrpc": "2.0", "id": 1, "method": "ping"}])
                self.assertEqual((done.returncode, done.stdout), (2, ""), done.stderr)
                self.assertIn("refusing to start", done.stderr)
                self.assertIn("left as it is", done.stderr)
                self.assertEqual(log.read_bytes(), damaged)
        log.write_bytes(whole)
        self.assertEqual(self.calls(config(OPERATOR), ("list", {}))[0][0], False)
        self.assertEqual([x["event"] for x in map(json.loads, log.read_text(encoding="ascii").splitlines())].count("start"), 2)

    def test_fixtures_must_be_marked_as_invented(self):
        (self.fixtures / "INVENTED-DATA").unlink()
        self.refused(config(OPERATOR))

    def test_a_linked_fixture_or_playbook_file_is_refused(self):
        for place in (self.fixtures / "crm" / "link.txt", self.playbook / "LINK.md"):
            with self.subTest(place.name):
                place.symlink_to(self.tmp / "secret.txt")
                self.refused(config(OPERATOR))
                place.unlink()

    def test_output_and_input_folders_are_separate(self):
        for out in (self.fixtures, self.fixtures / "out", self.tmp, self.playbook):
            with self.subTest(out.name):
                self.refused(config(OPERATOR), "--out", str(out))

    def test_only_a_playbook_the_blueprint_names_can_be_given(self):
        self.refused(config(OPERATOR), "--playbook", f"coding={self.playbook}")

    def test_a_real_blueprint_rendered_in_test_mode_works(self):
        folder = self.tmp / "set"
        folder.mkdir()
        names = ("base.json", "finance-operations.blueprint.json", "example-ltd.overlay.json", "example-ltd-finance.binding.json")
        for n in names:
            shutil.copy(EXAMPLES / n, folder / n)
        binding = json.loads((folder / names[3]).read_text(encoding="utf-8"))
        binding["spec"].update(mode="test", secretRefs=[])
        (folder / names[3]).write_text(json.dumps(binding), encoding="utf-8")
        conf = json.loads(blueprint.render([folder / n for n in names]))
        conf["playbooks"] = config([])["playbooks"]
        got = self.calls(conf, ("read", {"path": "crm/customer-001.txt"}), ("read", {"path": "ledger/trial-balance.txt"}), draft())
        self.assertEqual([e for e, _ in got], [False, True, False])

    def test_the_example_made_for_the_test_connector_works(self):
        conf = json.loads(blueprint.render([EXAMPLES / "base.json", *sorted((EXAMPLES / "test-mode").glob("*.json"))]))
        conf["playbooks"] = config([])["playbooks"]
        got = self.calls(conf, ("read", {"path": "test-connector/example-record.txt"}), write("test-connector"), write("ledger"))
        self.assertEqual([e for e, _ in got], [False, False, True])

    def test_a_fixture_must_sit_in_a_system_folder_and_not_look_like_a_record(self):
        (self.fixtures / "stray.txt").write_text("INVENTED. A file outside any system.\n", encoding="utf-8")
        self.refused(config(OPERATOR))
        (self.fixtures / "stray.txt").unlink()
        (self.fixtures / "crm" / "D-1").write_text("INVENTED. Looks like a draft number.\n", encoding="utf-8")
        self.refused(config(OPERATOR))
        (self.fixtures / "crm" / "D-1").unlink()
        (self.fixtures / "Bad Name").mkdir()
        (self.fixtures / "Bad Name" / "a.txt").write_text("INVENTED.\n", encoding="utf-8")
        self.refused(config(OPERATOR))

    def test_search_for_nothing_is_refused(self):
        for text in ("", "   "):
            with self.subTest(text=text):
                (err, answer), = self.calls(config(["ledger.search"]), ("search", {"system": "ledger", "text": text}))
                self.assertTrue(err)
                self.assertNotIn("Trial balance", answer)
        self.assertEqual({x["reason"] for x in self.audit()}, {"bad-request"})


class NothingLeaves(Case):
    """Once locked, the program itself cannot open a connection, start a program or write outside its folder."""

    def locked(self, code):
        self.out.mkdir(exist_ok=True)
        start = f"import sys; sys.path.insert(0, {str(TOOL.parent)!r}); import test_connector; from pathlib import Path; test_connector.lock_down(Path({str(self.out)!r}))\n"
        return subprocess.run([sys.executable, "-I", "-B", "-c", start + code], capture_output=True, text=True, timeout=30)

    def test_each_way_out_is_blocked(self):
        for name, code in {
            "socket": "import socket; socket.socket()",
            "connection": "import socket; socket.create_connection(('127.0.0.1', 9), 1)",
            "name lookup": "import socket; socket.getaddrinfo('localhost', 80)",
            "web request": "import urllib.request; urllib.request.urlopen('http://127.0.0.1:9')",
            "program": "import subprocess; subprocess.run(['/bin/echo'])",
            "shell": "import os; os.system('true')",
            "fork": "import os; os.fork()",
            "replace itself": "import os; os.execv('/bin/echo', ['echo'])",
            "spawn": "import os; os.posix_spawn('/bin/echo', ['echo'], {})",
            "native code": "import ctypes; ctypes.CDLL(None)",
            "write elsewhere": f"open({str(self.tmp / 'elsewhere')!r}, 'w')",
            "change a file elsewhere": f"open({str(self.tmp / 'secret.txt')!r}, 'r+')",
            "delete elsewhere": f"import os; os.remove({str(self.tmp / 'secret.txt')!r})",
            "move elsewhere": f"import os; os.rename({str(self.tmp / 'secret.txt')!r}, {str(self.out / 'x')!r})",
        }.items():
            with self.subTest(name):
                done = self.locked(code)
                self.assertNotEqual(done.returncode, 0)
                self.assertIn("test connector: blocked", done.stderr)
        self.assertEqual((self.tmp / "secret.txt").read_text(encoding="utf-8"), "outside\n")
        self.assertFalse((self.tmp / "elsewhere").exists())

    def test_its_own_folder_still_works(self):
        done = self.locked(f"open({str(self.out / 'ok')!r}, 'w').write('ok')")
        self.assertEqual(done.returncode, 0, done.stderr)

    def test_the_running_program_is_locked(self):
        self.calls(config(OPERATOR), ("list", {}))
        self.assertIs(self.audit("start")[0]["locked"], True)


class Protocol(Case):
    def test_handshake_and_tools(self):
        done = self.start(config(OPERATOR), [
            {"jsonrpc": "2.0", "id": "a", "method": "initialize", "params": {"protocolVersion": "2025-06-18", "capabilities": {}, "clientInfo": {"name": "t", "version": "1"}}},
            {"jsonrpc": "2.0", "method": "notifications/initialized"},
            {"jsonrpc": "2.0", "id": 2, "method": "tools/list"},
            {"jsonrpc": "2.0", "id": 3, "method": "ping"}])
        hello, tools, ping = map(json.loads, done.stdout.splitlines())
        self.assertEqual((hello["id"], hello["result"]["protocolVersion"], hello["result"]["serverInfo"]["name"]), ("a", "2025-06-18", "test-connector"))
        self.assertEqual([t["name"] for t in tools["result"]["tools"]], ["list", "read", "search", "draft", "write"])
        self.assertTrue(all(t["inputSchema"]["additionalProperties"] is False for t in tools["result"]["tools"]))
        self.assertEqual(ping["result"], {})

    def test_bad_lines_get_an_error_and_do_not_stop_it(self):
        call = {"jsonrpc": "2.0", "method": "tools/call", "params": {"name": draft()[0], "arguments": draft()[1]}}
        done = self.start(config(OPERATOR), ["not json\n", "[]\n", "7\n", {"jsonrpc": "2.0", "id": 1, "method": "nope"}, {"jsonrpc": "2.0", "id": 2, "method": "tools/call", "params": 5},
                                             call, '{"jsonrpc":"2.0","id":4,"id":5,"method":"ping"}\n', {"jsonrpc": "2.0", "id": 6, "method": "ping"}])
        replies = [json.loads(x) for x in done.stdout.splitlines()]
        self.assertEqual([r.get("error", {}).get("code") for r in replies], [-32700, -32600, -32600, -32601, -32602, -32700, None])
        self.assertEqual(self.records(), {}, "a call with no id gets no answer, so it must do nothing")

    def test_text_that_cannot_be_saved_is_refused(self):
        line = '{"jsonrpc":"2.0","id":1,"method":"tools/call","params":{"name":"draft","arguments":{"system":"documents","title":"t","content":"\\ud800"}}}\n'
        done = self.start(config(OPERATOR), [line])
        self.assertTrue(json.loads(done.stdout)["result"]["isError"])
        self.assertEqual((self.records(), self.audit()[0]["reason"]), ({}, "bad-request"))


if __name__ == "__main__":
    unittest.main()
