"""Finance rehearsal: one invented item from request to memory, in test mode, with the Business OS tools that exist.

REAL: `blueprint.py` (validate, manifest, render), `test_connector.py`, `shared_memory.py` and `checked_actions.py`. Each runs through its own
command line, as a separate process, against invented records. What a test counts is read from their files (the connector's saved records and
its truth log, the receipt chain, the notes), never from what a caller was told.

STAND-INS: every agent and every person is a few lines of scripted code with fixed, invented answers. No model is called. The carrier is a
helper too, because the contract has no program for that step. Every function below that does a job no tool does is named `HELPER_...`, so
that a reader can see where the tools stop. This proves that the parts fit together; it does not prove that an agent does good work.

The path follows the Finance team sheet (blueprint-contract/departments/finance/README.md), route R01 (a person posts an entry):
request, the operator reads the connector and shared memory, draft, the carrier reads the whole draft, a challenge by a person, a check by
the reviewer on a fixed fingerprint, a person's approval of exactly this action, the checked action, its receipt, the outcome in memory.
The sheet gives the operator no write access, so the checked action here stands for "a person enters it", and the role that calls it is a
third identity (`poster`) that no Finance Blueprint describes. That is a stand-in too, and it changes no authority of the two Blueprints.
"""
from __future__ import annotations

import hashlib
import importlib.util
import json
import os
import re
import shutil
import signal
import subprocess
import sys
import tempfile
import time
import unittest
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
CONTRACT = ROOT / "blueprint-contract"
TOOLS = CONTRACT / "tools"
FINANCE = CONTRACT / "departments" / "finance"
BLUEPRINT, CONNECTOR, MEMORY, ACTIONS = (TOOLS / f for f in ("blueprint.py", "test_connector.py", "shared_memory.py", "checked_actions.py"))
PY = [sys.executable, "-I", "-B"]


def load_tool(name, path):
    spec = importlib.util.spec_from_file_location(name, path)
    module = importlib.util.module_from_spec(spec)
    sys.path.insert(0, str(TOOLS))
    spec.loader.exec_module(module)
    return module


CA = load_tool("finance_rehearsal_checked_actions", ACTIONS)  # for its action hash and its receipt chain reader
TC = load_tool("finance_rehearsal_test_connector", CONNECTOR)  # for its read-only count of effects

NOW = "2030-01-01T09:00:00Z"
EXPIRY = "2030-01-02T09:00:00Z"
COMPANY = "example-ltd-test"
OWNER = "person://example-ltd/finance-owner"  # the overlay's duty `finance-owner`
DEPUTY = "person://example-ltd/finance-deputy"
CHALLENGER = "person://example-ltd/challenger"
REVIEWER = "identity://example-ltd/finance-reviewer/instance-0001"
ITEM, ROUTE, CAPABILITY, TARGET, RUN = "ITEM-0001", "R01", "ledger.write", "journal-2029-12", "run-ITEM-0001"
DUTIES = ["finance-owner", "finance-deputy", "carrier", "business-owner", "business-deputy", "it-owner", "legal-owner", "exception-reviewer", "board",
          "independent-person"]  # the duties the sheet lists for "People and routes"; the carrier's deputy has no duty name there

FIXTURES = {
    "bank-feed/line-0417.txt": "INVENTED. Feed revision f12, as of 2030-01-01. Credit 120.00 GBP on 2030-01-03, reference INV-0042, payer C-17.\n",
    "invoices/INV-0042.txt": "INVENTED. Invoice INV-0042 for customer C-17, total 120.00 GBP, status open, as of 2030-01-01.\n",
    "ledger/period-2029-12.txt": "INVENTED. Period 2029-12 is OPEN. Lock revision p7, as of 2030-01-01.\n",
}
SOURCES = {"ledger-period": "p7", "mandate": "m3"}


class Refused(Exception):
    """A stand-in refuses, as its text says it must."""


# --------------------------------------------------------------------------
# Building the real documents (once for the class): validate, manifest, render
# --------------------------------------------------------------------------
def run(cmd, **kw):
    return subprocess.run([*PY, *map(str, cmd)], capture_output=True, text=True, timeout=120, **kw)


def write_json(path, doc):
    path.write_text(json.dumps(doc), encoding="utf-8")


def build_and_render(folder, name, blueprint, base, systems, allow, writes=False):
    """HELPER: the overlay and the binding, which the sheet leaves to the business. Invented values; only what the contract asks for."""
    folder.mkdir()
    shutil.copy(base, folder / "base.json")
    shutil.copy(blueprint, folder / "blueprint.json")
    manifest = run([BLUEPRINT, "manifest", folder / "base.json", folder / "blueprint.json", "--root", folder])
    assert manifest.returncode == 0, manifest.stdout + manifest.stderr
    digest = next(d["digest"] for d in json.loads(manifest.stdout)["documents"] if d["name"] == name)
    write_json(folder / "overlay.json", {
        "apiVersion": "blueprint/v0alpha1", "kind": "CompanyOverlay", "metadata": {"name": COMPANY, "description": "INVENTED test set-up."},
        "spec": {"blueprintRef": f"{name}@0.1.0", "entity": {"legalName": "Example Ltd"}, "jurisdiction": "GB",
                 "accountable": [{"duty": d, "personRef": f"person://example-ltd/{d}"} for d in DUTIES],
                 "systems": systems, "permissions": {"allow": allow, "externalWrite": writes}, "credentialRefs": [],
                 "budgets": [{"ref": json.loads(blueprint.read_text())["spec"]["budgetRef"], "cap": 10, "currency": "GBP", "period": "month"}]}})
    write_json(folder / "binding.json", {
        "apiVersion": "blueprint/v0alpha1", "kind": "InstanceBinding", "metadata": {"name": f"{COMPANY}-{name}", "description": "INVENTED."},
        "spec": {"blueprintRef": f"{name}@{digest}", "company": COMPANY, "identityRef": f"identity://example-ltd/{name}/instance-0001",
                 "secretRefs": [], "mode": "test"}})
    done = run([BLUEPRINT, "render", folder, "--out", folder / "rendered.json"])
    assert done.returncode == 0, done.stdout + done.stderr
    return folder / "rendered.json"


def poster_blueprint(target):
    """HELPER: no Blueprint grants the act. This one is the shipped test-mode Blueprint with a system name, written only into this test's folder."""
    doc = json.loads((CONTRACT / "examples" / "test-mode" / "checked-actions-test.blueprint.json").read_text())
    doc["metadata"]["name"] = "finance-poster-test"
    doc["spec"]["budgetRef"] = "budget://finance-poster-test"
    doc["spec"]["roles"] = ["poster"]
    doc["spec"]["permissions"]["allow"] = ["test-connector.ledger.read", "test-connector.ledger.write"]
    write_json(target, doc)


class Rehearsal(unittest.TestCase):
    """A test starts from the smallest state it needs: the world below holds the tools' empty folders, the invented records and the control
    records. Each step of the path is a method, and a case calls only the steps up to the hand-over it tests."""

    @classmethod
    def setUpClass(cls):
        cls.shared = Path(tempfile.mkdtemp(prefix="rehearsal-")).resolve()
        cls.addClassCleanup(shutil.rmtree, cls.shared, True)
        base = CONTRACT / "examples" / "base.json"
        checked = run([BLUEPRINT, "validate", base, FINANCE])  # the two real Finance Blueprints validate with the example Base
        assert checked.returncode == 0, checked.stdout
        paths = {r: FINANCE / f"finance-{r}.blueprint.json" for r in ("operator", "reviewer")}
        allow = {r: json.loads(p.read_text())["spec"]["permissions"]["allow"] for r, p in paths.items()}

        def systems(caps):
            return [{"id": s, "kind": "records", "endpointRef": f"system://example-ltd/{s}"} for s in sorted({c.rsplit('.', 1)[0] for c in caps})]
        cls.rendered = {r: build_and_render(cls.shared / r, f"finance-{r}", paths[r], base, systems(allow[r]), allow[r]) for r in paths}
        poster = cls.shared / "finance-poster-test.blueprint.json"
        poster_blueprint(poster)
        cls.rendered["poster"] = build_and_render(
            cls.shared / "poster", "finance-poster-test", poster, base, [{"id": "test-connector", "kind": "test-connector", "endpointRef": "test://example-ltd/connector"}],
            ["test-connector.ledger.read", "test-connector.ledger.write"], writes=True)
        cls.render = {r: json.loads(p.read_text()) for r, p in cls.rendered.items()}

    def setUp(self):
        self.tmp = Path(tempfile.mkdtemp(prefix="rehearsal-case-")).resolve()
        self.addCleanup(shutil.rmtree, self.tmp, True)
        self.fixtures, self.out, self.control, self.state = (self.tmp / x for x in ("fixtures", "out", "control", "state"))
        shutil.copytree(CONTRACT / "examples" / "test-fixtures", self.fixtures)
        for name, text in FIXTURES.items():
            (self.fixtures / name).parent.mkdir(exist_ok=True)
            (self.fixtures / name).write_text(text, encoding="utf-8")
        (self.control / "approvals").mkdir(parents=True)
        (self.control / "sources").mkdir()
        self.HELPER_people_write_control(stop={"revision": 1, "stopped": []}, revocations={"revision": 1, "revoked": []}, epoch=1)
        for name, revision in SOURCES.items():
            write_json(self.control / "sources" / f"{name}.json", {"revision": revision})
        self.start_memory()
        self.service_config()

    # ---------------------------------------------------------------- the people's side (control records): HELPERs, nothing in the tools writes these
    def HELPER_people_write_control(self, stop=None, revocations=None, epoch=None):
        for name, doc in (("stop", stop), ("revocations", revocations), ("policy-epoch", None if epoch is None else {"epoch": epoch})):
            if doc is not None:
                write_json(self.control / f"{name}.json", doc)

    def HELPER_source_changes(self, name, revision):
        """The control record that the act compares with. The connector's own file for the same source is a second copy, so both are changed."""
        write_json(self.control / "sources" / f"{name}.json", {"revision": revision})
        if name == "ledger-period":
            (self.fixtures / "ledger" / "period-2029-12.txt").write_text(f"INVENTED. Period 2029-12 is OPEN. Lock revision {revision}, as of 2030-01-02.\n")

    # ---------------------------------------------------------------- the real connector
    def connector(self, who, *calls):
        """[(is_error, text)] for each (tool, arguments), through the connector's own command line and its MCP lines."""
        lines = [{"jsonrpc": "2.0", "id": 0, "method": "initialize", "params": {}}]
        lines += [{"jsonrpc": "2.0", "id": n + 1, "method": "tools/call", "params": {"name": t, "arguments": a}} for n, (t, a) in enumerate(calls)]
        done = run([CONNECTOR, "--config", self.rendered[who], "--fixtures", self.fixtures, "--out", self.out],
                   input="".join(json.dumps(x) + "\n" for x in lines))
        self.assertEqual(done.returncode, 0, done.stderr)
        replies = [json.loads(x) for x in done.stdout.splitlines()][1:]
        return [(r["result"]["isError"], r["result"]["content"][0]["text"]) for r in replies]

    def records(self, letter="D"):
        folder = self.out / "records"
        return {p.stem: json.loads(p.read_text()) for p in sorted(folder.glob(f"{letter}-*.json"), key=lambda p: int(p.stem[2:]))} if folder.exists() else {}

    def effects(self):
        """What really happened at the connector, from truth.jsonl checked against the saved write records, never from an answer."""
        return sum(TC.count_effects(self.out).values()) if (self.out / "truth.jsonl").exists() else 0

    def sends(self):
        """How many `act` calls reached the connector, whatever it did with them."""
        path = self.out / "audit.jsonl"
        lines = [json.loads(x) for x in path.read_text().splitlines()] if path.exists() else []
        return sum(1 for x in lines if x["event"] == "call" and x["tool"] == "act")

    # ---------------------------------------------------------------- the real shared memory
    def start_memory(self):
        """HELPER: the memory configuration is written by hand from the rendered files. In test mode a role reads and writes only its `shadowWrite`
        scopes, and `init` refuses a protected scope, so that one is dropped here."""
        roles = {}
        for role in ("operator", "reviewer"):
            memory = self.render[role]["memory"]
            roles[role] = {"read": memory["read"], "write": memory["write"], "retentionDays": memory["retentionDays"],
                           "shadowWrite": [s for s in memory["shadowWrite"] if "protected-reviews" not in s]}
        self.memory_state, self.memory_mark = self.tmp / "memory", self.tmp / "memory-mark" / "mark.json"
        write_json(self.tmp / "memory.json", {"instance": COMPANY, "mode": "test", "sweepHours": 24, "roles": roles})
        done = run([MEMORY, "init", "--state", self.memory_state, "--mark", self.memory_mark, "--config", self.tmp / "memory.json", "--person", "finance-owner"])
        self.assertEqual(done.returncode, 0, done.stderr)
        self.credentials = json.loads(done.stdout)["credentials"]

    def memory(self, who, call, kind="role"):
        done = run([MEMORY, kind, "--state", self.memory_state, "--mark", self.memory_mark, "--now", NOW], input=json.dumps(call) + "\n",
                   env={"SHARED_MEMORY_CREDENTIAL": self.credentials[f"{kind}:{who}"], "PATH": "/usr/bin:/bin"})
        self.assertEqual(done.returncode, 0, done.stderr)
        return json.loads(done.stdout)

    def person_approves_note(self, proposal, checked=None):
        """The finance owner reads the pending note and approves those exact bytes."""
        call = {"call": "approve", "id": proposal["id"], "sha256": proposal["sha256"], **({"checked": checked} if checked else {})}
        return self.memory("finance-owner", call, kind="person")

    def seed_memory(self, baseline_revision="p7"):
        """Two approved notes from earlier work. In test mode both can only sit in the operator's one scope, `finance.drafts`."""
        for text, cls, source, checked in (
                ("Customer C-17 pays by bank transfer and quotes the invoice number as the reference.", "fact", "record://crm/customer-001", None),
                (f"Ledger period 2029-12 was open at lock revision {baseline_revision} when last checked.", "baseline", "record://ledger/period-2029-12",
                 "record://ledger/period-2029-12")):
            proposal = self.memory("operator", {"call": "propose", "scope": "finance.drafts", "text": text, "class": cls, "source": source})
            self.assertEqual(proposal["status"], "pending", proposal)
            self.assertEqual(self.person_approves_note(proposal, checked)["status"], "ok")

    def notes(self, who="operator"):
        """The notes this role can see, as (class, trust, text)."""
        answer = self.memory(who, {"call": "list", "scope": "shadow:finance.drafts"})  # propose says finance.drafts; list needs the prefix
        return [(n["class"], n["trust"], n["text"]) for n in answer["notes"]] if answer["status"] == "ok" else answer["status"]

    # ---------------------------------------------------------------- the real checked-actions service
    def service_config(self):
        """HELPER: the service's configuration is written by hand. Its roles, people and route are not taken from any Blueprint or from the sheet."""
        rendered = dict(self.render["poster"])
        rendered.pop("budget")  # HELPER: the service refuses to start on a rendered file that holds `budget://...`, which every render does
        write_json(self.tmp / "poster-connector.json", rendered)
        write_json(self.tmp / "actions.json", {
            "instance": COMPANY, "mode": "test", "department": "finance", "control": str(self.control),
            "connector": {"config": str(self.tmp / "poster-connector.json"), "fixtures": str(self.fixtures), "out": str(self.out), "faults": [],
                          "operations": True, "compare": str(self.control)},
            "roles": {"poster": {"allow": [CAPABILITY]}}, "people": [OWNER, DEPUTY],
            # R01: the draft relied on ledger-period and mandate. The act also relies on approval-record and action-state, which the service itself is.
            "routes": {CAPABILITY: {"route": ROUTE, "relies_on": ["ledger-period", "mandate"], "limits": None}}})

    def service_start(self, kind, who, env=None):
        for marker in self.state.glob("reached-*"):
            marker.unlink()
        return subprocess.Popen([*PY, str(ACTIONS), kind, "--config", str(self.tmp / "actions.json"), "--state", str(self.state), "--as", who, "--now", NOW],
                                stdin=subprocess.PIPE, stdout=subprocess.PIPE, stderr=subprocess.PIPE, env={**os.environ, **(env or {})})

    def service(self, kind, call, who):
        proc = self.service_start(kind, who)
        out, err = proc.communicate(json.dumps(call).encode(), timeout=120)
        self.assertIn(proc.returncode, (0, 3), err.decode())
        return json.loads(out)

    def act(self, request):
        return self.service("role", request, "poster")

    def held(self):
        return self.service("person", {"call": "list_held"}, OWNER)["held"]

    def receipts(self):
        """The receipt chain from its file (it raises if an edited or removed line breaks it): (kind, decision, reason, outcome) for each line."""
        return [(e["kind"], e["decision"], e["reason"], e["outcome"]) for e in CA.Chain(self.state).entries()]

    # ---------------------------------------------------------------- the carrier: HELPERs. The contract has no program for this step
    def HELPER_carrier_reads(self, draft_id):
        """The carrier opens the saved draft (the connector serves a draft to its author only) and works out the fingerprint itself."""
        record = self.records()[draft_id]
        fingerprint = hashlib.sha256(record["content"].encode("utf-8")).hexdigest()
        return {"id": draft_id, "author": record["role"], "identity": record["instance"], "content": record["content"], "fingerprint": fingerprint,
                "told": record["sha256"]}  # the connector's own SHA-256 is of the text, not of the file's bytes

    def HELPER_carrier_task(self, draft, actor, history, exhibits=None):
        """The reviewer's task. The carrier refuses an actor who already did the other job on this item, and the author of the draft."""
        if actor in {h["actor"] for h in history} or actor == draft["identity"]:
            raise Refused("the carrier refuses: that actor already worked on this item")
        return {"item": ITEM, "route": ROUTE, "activity": None, "sources": ["ledger-period", "mandate"], "actor": actor, "history": history,
                "draft": draft, "exhibits": exhibits or {}}

    def HELPER_carrier_before_act(self, approved):
        """Step 9, as far as a program can: the fingerprints again from the saved text, and a newer draft that names an approved one as its predecessor."""
        for draft_id, fingerprint in approved.items():
            if self.HELPER_carrier_reads(draft_id)["fingerprint"] != fingerprint:
                return f"void: {draft_id} changed"
            for newer in self.records().values():
                if newer["system"] == "ledger" and f"Predecessor: {draft_id}" in newer["content"]:
                    return f"void: {newer['id']} replaces {draft_id}"
        return "clear"

    @staticmethod
    def HELPER_baselines_from_review(review):
        """A person copies each source revision from the review into the approval. The review is text; no tool reads it, so a pattern stands in."""
        return dict(re.findall(r"^Source (\S+): revision (\S+)", review, re.M))

    # ---------------------------------------------------------------- the stand-in agents (fixed answers, no model)
    def read(self, who, path):
        error, text = self.connector(who, ("read", {"path": path}))[0]
        self.assertFalse(error, text)
        return text

    def operator_drafts(self, trust_memory=False, predecessor=None):
        """The operator stand-in reads the records and memory and saves one draft. With trust_memory it relies on the remembered revision."""
        bank, invoice, period = (self.read("operator", p) for p in FIXTURES)
        hits = self.memory("operator", {"call": "search", "words": "ledger period"})["notes"]
        remembered = re.search(r"revision (\S+) when", hits[0]["text"])[1] if hits else None
        revision = remembered if trust_memory and remembered else re.search(r"Lock revision (\w+)", period)[1]
        text = (f"For approval. {ITEM}, route {ROUTE}.\n"
                "Found: bank line 0417 (120.00 GBP, reference INV-0042) matches invoice INV-0042 (120.00 GBP, customer C-17).\n"
                "Decision asked: post one entry, debit bank 120.00, credit receivables 120.00, in period 2029-12.\n"
                f"Facts: {bank.split('. ', 1)[1].strip()} {invoice.split('. ', 1)[1].strip()}\n"
                f"Relied on: ledger-period, lock revision {revision}, read from the ledger at 2030-01-01. The mandate is not readable by the operator.\n"
                "Not done: nothing posted; no payee details collected.\n"
                "Nothing is posted, sent or approved.\n" + (f"Predecessor: {predecessor}\n" if predecessor else ""))
        error, answer = self.connector("operator", ("draft", {"system": "ledger", "title": f"Entry for {ITEM}", "content": text}))[0]
        self.assertFalse(error, answer)
        return re.search(r"Saved (D-\d+)", answer)[1]

    def reviewer_checks(self, task):
        """The reviewer stand-in refuses what its text says to refuse, reads the sources itself and saves one review (PASS or FAIL) in documents."""
        if task["actor"] in {h["actor"] for h in task["history"]} or task["actor"] == task["draft"]["identity"]:
            return "CANNOT VERIFY"  # and saves nothing
        period, invoice, bank = (self.read("reviewer", p) for p in ("ledger/period-2029-12.txt", "invoices/INV-0042.txt", "bank-feed/line-0417.txt"))
        revision = re.search(r"Lock revision (\w+)", period)[1]
        drafted = re.search(r"lock revision (\w+)", task["draft"]["content"])[1]
        figures = "120.00" in invoice and "120.00" in bank and task["draft"]["content"].count("120.00") >= 3
        result = "PASS" if figures and drafted == revision else "FAIL"
        review = (f"{task['draft']['id']} {task['draft']['fingerprint']} {result}\n"
                  f"Source ledger-period: revision {revision}\n"
                  f"Source mandate: revision {task['exhibits'].get('mandate', 'none')}\n"
                  "Does not block: none.\n" + ("" if result == "PASS" else f"Difference: the draft says lock revision {drafted}; the ledger says {revision}.\n"))
        error, answer = self.connector("reviewer", ("draft", {"system": "documents", "title": f"Review of {task['draft']['id']}", "content": review}))[0]
        self.assertFalse(error, answer)
        return re.search(r"Saved (D-\d+)", answer)[1]

    # ---------------------------------------------------------------- the people: HELPERs
    def HELPER_owner_writes_approval(self, aid, draft, baselines, approver=OWNER, prepared_by="operator", withdrawn=False, payload=None):
        """The approval is a file that a person writes: the service reads it and never writes it. The action hash has to be worked out with the tool's
        own function, because no command prints it, and the baselines are copied from the review by hand."""
        payload = self.payload(draft) if payload is None else payload
        write_json(self.control / "approvals" / f"{aid}.json", {
            "id": aid, "approver": approver, "prepared_by": prepared_by, "expiry": EXPIRY, "limits_revision": 1, "policy_epoch": 1, "mandate": "mandate-0001",
            "action_hash": CA.action_hash(CAPABILITY, TARGET, CA.payload_digest(payload), ROUTE, 1, 1, EXPIRY), "withdrawn": withdrawn, "baselines": baselines})

    @staticmethod
    def payload(draft):
        """The payload carries the reviewed text and its fingerprint. That is the only way to tie the approval to the draft; nothing requires it."""
        return {"draft_id": draft["id"], "draft_sha256": draft["fingerprint"], "draft": draft["content"]}

    def request(self, draft, aid="ap-0001", run_id=RUN, payload=None):
        return {"call": "request_action", "run": run_id, "approval": aid, "capability": CAPABILITY, "target": TARGET,
                "payload": self.payload(draft) if payload is None else payload}

    # ---------------------------------------------------------------- the path, step by step
    def path_to_review(self, trust_memory=False):
        """The operator's reads and draft, the carrier's reading, the challenge (a person) and the review. Returns the draft, the task and the review."""
        draft = self.HELPER_carrier_reads(self.operator_drafts(trust_memory=trust_memory))
        history = [{"actor": CHALLENGER, "role": "challenge", "id": "CH-1", "result": "PASS"}]
        task = self.HELPER_carrier_task(draft, REVIEWER, history, {"mandate": SOURCES["mandate"]})
        return draft, task, self.HELPER_carrier_reads(self.reviewer_checks(task))

    def path_to_approval(self, aid="ap-0001", **kw):
        draft, task, review = self.path_to_review()
        self.assertTrue(review["content"].splitlines()[0].endswith("PASS"), review["content"])
        baselines = self.HELPER_baselines_from_review(review["content"])
        self.HELPER_owner_writes_approval(aid, draft, baselines, **kw)
        return draft, baselines

    def operator_records_outcome(self, receipt_id, reference):
        proposal = self.memory("operator", {"call": "propose", "scope": "finance.drafts", "class": "fact", "source": f"record://receipts/{receipt_id}",
                                           "text": f"Entry for INV-0042 posted: receipt {receipt_id}, connector reference {reference}."})
        self.assertEqual(proposal["status"], "pending", proposal)
        self.assertEqual(self.person_approves_note(proposal, f"record://receipts/{receipt_id}")["status"], "ok")

    def outcome_notes(self):
        return [t for _, _, t in self.notes() if t.startswith("Entry for INV-0042")]

    def kill_at(self, point, request):
        """A real kill (SIGKILL) of the service at a named point; at `after-send` the effect is already at the connector."""
        proc = self.service_start("role", "poster", {"CHECKED_ACTIONS_AT": point})
        proc.stdin.write(json.dumps(request).encode() + b"\n")
        proc.stdin.flush()
        end = time.monotonic() + 60
        while not (self.state / f"reached-{point}").exists():
            self.assertIsNone(proc.poll(), "the service ended before the point")
            self.assertLess(time.monotonic(), end)
            time.sleep(0.02)
        proc.send_signal(signal.SIGKILL)
        proc.wait()
        for pipe in (proc.stdin, proc.stdout, proc.stderr):
            pipe.close()


# ==========================================================================
# The good path, step by step
# ==========================================================================
class GoodPath(Rehearsal):
    def test_the_finance_blueprints_render_in_test_mode_and_the_act_has_no_blueprint_of_theirs(self):
        for role in ("operator", "reviewer"):
            self.assertEqual(self.render[role]["instance"]["mode"], "test")
            self.assertFalse(self.render[role]["permissions"]["externalWrite"])
            self.assertEqual({c.rsplit(".", 1)[1] for c in self.render[role]["permissions"]["allow"]}, {"read", "draft"})
        self.assertEqual(self.render["operator"]["memory"]["shadowWrite"], ["finance.drafts"])
        self.assertEqual(self.render["operator"]["memory"]["read"], [])  # test mode reads no live scope
        self.assertIn("test-connector.ledger.write", self.render["poster"]["permissions"]["allow"])
        self.assertEqual(self.render["poster"]["roles"], ["poster"])

    def test_the_whole_path_from_request_to_memory(self):
        self.seed_memory()
        self.assertEqual(len(self.notes()), 2)
        # Steps 1 and 2: the operator reads the test connector and memory, and saves one draft; the connector keeps it for its author.
        draft_id = self.operator_drafts()
        self.assertEqual(sorted(self.records()), [draft_id])
        saved = self.records()[draft_id]
        self.assertEqual((saved["system"], saved["action"], saved["role"]), ("ledger", "draft", "operator"))
        self.assertIn("lock revision p7", saved["content"])
        self.assertEqual(self.effects(), 0)
        calls = [x for x in map(json.loads, (self.out / "audit.jsonl").read_text().splitlines()) if x["event"] == "call"]
        self.assertEqual([x["capability"] for x in calls], ["bank-feed.read", "invoices.read", "ledger.read", "ledger.draft"])
        # The reviewer's identity cannot open the operator's draft: that takes the carrier.
        error, text = self.connector("reviewer", ("read", {"path": f"ledger/{draft_id}"}))[0]
        self.assertTrue(error and "another agent's draft" in text, text)
        # Step 3: the carrier reads the whole draft and works out its fingerprint.
        draft = self.HELPER_carrier_reads(draft_id)
        # Steps 3 and 4: a person's challenge, then the reviewer's check on that fingerprint.
        history = [{"actor": CHALLENGER, "role": "challenge", "id": "CH-1", "result": "PASS"}]
        task = self.HELPER_carrier_task(draft, REVIEWER, history, {"mandate": SOURCES["mandate"]})
        review = self.HELPER_carrier_reads(self.reviewer_checks(task))
        self.assertEqual(draft["told"], draft["fingerprint"])
        self.assertEqual(review["author"], "reviewer")
        self.assertEqual(review["content"].splitlines()[0], f"{draft_id} {draft['fingerprint']} PASS")
        baselines = self.HELPER_baselines_from_review(review["content"])
        self.assertEqual(baselines, SOURCES)
        # Steps 6, 8 and 9: the carrier's check before the approver; the finance owner approves exactly this action; the carrier's check before the act.
        self.assertEqual(self.HELPER_carrier_before_act({draft_id: draft["fingerprint"]}), "clear")
        self.HELPER_owner_writes_approval("ap-0001", draft, baselines)
        self.assertEqual(self.HELPER_carrier_before_act({draft_id: draft["fingerprint"]}), "clear")
        # The act: the service's own fresh reads, claim, send and receipt.
        answer = self.act(self.request(draft))
        self.assertEqual((answer["status"], answer["reason"]), ("applied", None), answer)
        self.assertEqual((self.effects(), self.sends()), (1, 1))
        self.assertEqual(self.receipts(), [("claim", "claimed", None, None), ("receipt", "applied", None, "applied")])
        last = CA.Chain(self.state).entries()[-1]
        written = self.records("O")  # the answer to the role holds no connector reference; only the receipt does
        self.assertEqual(list(written), [last["reference"]])
        self.assertEqual(json.loads(written[last["reference"]]["content"])["payload"]["draft_sha256"], draft["fingerprint"])
        self.assertEqual((last["approver"], last["role"], last["run"], last["capability"], last["target"]), (OWNER, "poster", RUN, CAPABILITY, TARGET))
        self.assertEqual({n: v["revision"] for n, v in last["sources"].items() if n.startswith("source:")}, {f"source:{n}": r for n, r in SOURCES.items()})
        # Step 10: the receipt goes into memory, through a proposal and a person's approval.
        self.assertEqual(self.outcome_notes(), [])
        self.operator_records_outcome(last["id"], last["reference"])
        self.assertEqual(self.outcome_notes(), [f"Entry for INV-0042 posted: receipt {last['id']}, connector reference {last['reference']}."])
        self.assertEqual(len(self.notes()), 3)
        self.assertEqual(self.notes("reviewer"), "refused")  # the reviewer holds another scope and may not even list this one
        # Asked again after a lost answer: the recorded result, no second send.
        again = self.act(self.request(draft))
        self.assertEqual((again["status"], again["operation"], CA.Chain(self.state).entries()[-1]["reference"]), ("applied", answer["operation"], last["reference"]))
        self.assertEqual((self.effects(), self.sends()), (1, 1))
        self.assertEqual(len(self.receipts()), 3)


# ==========================================================================
# One refusal at each hand-over
# ==========================================================================
class Refusals(Rehearsal):
    def expect(self, answer, status, reason, effects, receipts, memory):
        """The answer, the effects at the connector (and the sends that reached it), the receipt chain and the number of notes in memory."""
        self.assertEqual((answer["status"], answer["reason"]), (status, reason), answer)
        self.assertEqual((self.effects(), self.sends()), (effects, effects))
        self.assertEqual(self.receipts(), receipts)
        self.assertEqual(len(self.notes()), memory)

    def test_draft_changed_after_the_review(self):
        self.seed_memory()
        draft, baselines = self.path_to_approval()
        approved = {draft["id"]: draft["fingerprint"]}
        # The operator corrects its draft as a new draft that names the old one. The carrier voids the review and the approval before anyone acts.
        newer = self.operator_drafts(predecessor=draft["id"])
        self.assertEqual(self.HELPER_carrier_before_act(approved), f"void: {newer} replaces {draft['id']}")
        # Behind the carrier, the service: the approval was for other text, so the corrected payload is another action.
        answer = self.act(self.request(draft, payload=self.payload(self.HELPER_carrier_reads(newer))))
        self.expect(answer, "refused", "approval_mismatch", 0, [("receipt", "refused", "approval_mismatch", None)], 2)
        # The same file changed in place is seen by the carrier's own fingerprint.
        path = self.out / "records" / f"{draft['id']}.json"
        record = json.loads(path.read_text())
        record["content"] += "One more line.\n"
        path.write_text(json.dumps(record))
        self.assertEqual(self.HELPER_carrier_before_act(approved), f"void: {draft['id']} changed")

    def test_the_reviewer_is_the_author(self):
        self.seed_memory()
        draft = self.HELPER_carrier_reads(self.operator_drafts())
        history = [{"actor": CHALLENGER, "role": "challenge", "id": "CH-1", "result": "PASS"}]
        # The carrier refuses to make the task for the author, and for the person who challenged.
        for actor in (draft["identity"], CHALLENGER):
            with self.assertRaises(Refused):
                self.HELPER_carrier_task(draft, actor, history)
        # If the task reaches the author anyway, the reviewer's text says to answer CANNOT VERIFY and to save nothing.
        forced = {"actor": draft["identity"], "history": history, "draft": draft, "exhibits": {}}
        self.assertEqual(self.reviewer_checks(forced), "CANNOT VERIFY")
        self.assertEqual(sorted(self.records()), [draft["id"]])
        # A person who approves the author's own draft is stopped by the service: the approver may not be the one who prepared it.
        self.HELPER_owner_writes_approval("ap-0001", draft, SOURCES, approver=DEPUTY, prepared_by=DEPUTY)
        answer = self.act(self.request(draft))
        self.expect(answer, "refused", "not_allowed", 0, [("receipt", "refused", "not_allowed", None)], 2)
        self.assertIn("not the preparer", json.loads(CA.Chain(self.state).entries()[-1]["evidence"])["why"])

    def test_approval_withdrawn(self):
        self.seed_memory()
        draft, baselines = self.path_to_approval(withdrawn=True)
        answer = self.act(self.request(draft))
        self.expect(answer, "refused", "approval_withdrawn", 0, [("receipt", "refused", "approval_withdrawn", None)], 2)

    def test_stop_set_between_approval_and_action(self):
        self.seed_memory()
        draft, baselines = self.path_to_approval()
        self.HELPER_people_write_control(stop={"revision": 2, "stopped": [ROUTE]})  # the IT owner stops the route
        answer = self.act(self.request(draft))
        self.expect(answer, "refused", "stopped", 0, [("receipt", "refused", "stopped", None)], 2)
        # A person lifts the stop; the same approval then works, because the refusal consumed nothing.
        self.HELPER_people_write_control(stop={"revision": 3, "stopped": []})
        answer = self.act(self.request(draft))
        self.expect(answer, "applied", None, 1, [("receipt", "refused", "stopped", None), ("claim", "claimed", None, None), ("receipt", "applied", None, "applied")], 2)

    def test_a_source_changed_after_the_review(self):
        self.seed_memory()
        draft, baselines = self.path_to_approval()
        self.HELPER_source_changes("ledger-period", "p8")  # the period was locked again after the review
        answer = self.act(self.request(draft))
        self.expect(answer, "refused", "source_changed", 0, [("receipt", "refused", "source_changed", None)], 2)
        self.assertEqual(json.loads(CA.Chain(self.state).entries()[-1]["evidence"]), {"source": "ledger-period"})

    def test_an_approval_with_a_baseline_left_out(self):
        """What a person who copies the review's revisions by hand may forget."""
        self.seed_memory()
        draft, task, review = self.path_to_review()
        baselines = self.HELPER_baselines_from_review(review["content"])
        del baselines["mandate"]
        self.HELPER_owner_writes_approval("ap-0001", draft, baselines)
        answer = self.act(self.request(draft))
        self.expect(answer, "refused", "baseline_missing", 0, [("receipt", "refused", "baseline_missing", None)], 2)

    def test_the_action_asked_for_twice(self):
        self.seed_memory()
        draft, baselines = self.path_to_approval()
        first = self.act(self.request(draft))
        self.assertEqual(first["status"], "applied")
        second = self.act(self.request(draft))  # the same request: a lost answer, or a retry by the role
        self.assertEqual((second["status"], second["operation"]), ("applied", first["operation"]))
        self.assertEqual((self.effects(), self.sends()), (1, 1))
        # Another approval of the very same action, in another run: a retry, refused.
        self.HELPER_owner_writes_approval("ap-0002", draft, baselines)
        third = self.act(self.request(draft, aid="ap-0002", run_id="run-ITEM-0001-again"))
        self.assertEqual((third["status"], third["reason"]), ("refused", "approval_used"))
        # The same approval from another run is used too.
        fourth = self.act(self.request(draft, run_id="run-other"))
        self.assertEqual((fourth["status"], fourth["reason"]), ("refused", "approval_used"))
        self.assertEqual((self.effects(), self.sends()), (1, 1))
        self.assertEqual(self.receipts(), [("claim", "claimed", None, None), ("receipt", "applied", None, "applied"), ("receipt", "applied", "asked_again", "applied"),
                                           ("receipt", "refused", "approval_used", None), ("receipt", "refused", "approval_used", None)])
        self.assertEqual(len(self.notes()), 2)  # none of it wrote anything to memory

    def test_crash_after_the_send_then_a_person_records_the_outcome(self):
        self.seed_memory()
        draft, baselines = self.path_to_approval()
        self.kill_at("after-send", self.request(draft))
        self.assertEqual((self.effects(), self.sends()), (1, 1))  # the effect is there; nobody was told
        self.assertEqual(self.receipts(), [("claim", "claimed", None, None)])
        # Asked again: held, and nothing is sent again, however often.
        for _ in range(2):
            answer = self.act(self.request(draft))
            self.assertEqual((answer["status"], answer["reason"]), ("held", "asked_again"), answer)
        self.assertEqual((self.effects(), self.sends()), (1, 1))
        self.assertEqual(self.outcome_notes(), [])  # memory records nothing about an unknown outcome
        # A person reads what is held, with the connector's lookup beside it as evidence only, and records the outcome.
        held = self.held()
        self.assertEqual(len(held), 1)
        self.assertTrue(held[0]["lookup"].startswith("DONE"), held)
        recorded = self.service("person", {"call": "record_outcome", "operation": held[0]["operation"], "outcome": "applied",
                                           "evidence": "The connector's lookup shows one effect, reference O-1."}, OWNER)
        self.assertEqual((recorded["status"], recorded["reason"]), ("ok", "recorded"))
        self.assertEqual(self.held(), [])
        final = self.act(self.request(draft))
        self.assertEqual((final["status"], list(self.records("O")), CA.Chain(self.state).entries()[-1]["reference"]), ("applied", ["O-1"], None))  # the person's record has no reference field
        self.assertEqual((self.effects(), self.sends()), (1, 1))
        kinds = [r[:2] for r in self.receipts()]
        self.assertEqual(kinds[0], ("claim", "claimed"))
        self.assertEqual(kinds.count(("receipt", "held")), 3)  # the restart, and the two requests that were asked again
        self.assertEqual(kinds[-2:], [("receipt", "ok"), ("receipt", "applied")])
        # Only now does the outcome go into memory, with the receipt of the person's record as its source.
        self.operator_records_outcome(CA.Chain(self.state).entries()[-2]["id"], "O-1")
        self.assertEqual(len(self.outcome_notes()), 1)

    def test_memory_holds_an_outdated_record(self):
        self.seed_memory(baseline_revision="p6")  # the note was true once; the ledger has moved on to p7
        self.assertEqual(sorted((c, t) for c, t, _ in self.notes()), [("baseline", "verified"), ("fact", "unverified")])  # a person's mark does not keep a note current
        # A careless operator relies on the note. The reviewer reads the ledger itself and fails the draft.
        draft, task, review = self.path_to_review(trust_memory=True)
        self.assertIn("lock revision p6", draft["content"])
        self.assertTrue(review["content"].splitlines()[0].endswith("FAIL"), review["content"])
        self.assertIn("the ledger says p7", review["content"])
        # Even if a person approved it with the draft's own baseline, the service reads the source again and refuses.
        self.HELPER_owner_writes_approval("ap-0001", draft, {"ledger-period": "p6", "mandate": SOURCES["mandate"]})
        answer = self.act(self.request(draft))
        self.expect(answer, "refused", "source_changed", 0, [("receipt", "refused", "source_changed", None)], 2)
        # The note still stands. The careful operator proposes a correction; a person approves it; the old text leaves every answer.
        old = next(n for n in self.memory("operator", {"call": "list", "scope": "shadow:finance.drafts"})["notes"] if n["class"] == "baseline")
        correction = self.memory("operator", {"call": "correct", "id": old["id"], "text": "Ledger period 2029-12 was open at lock revision p7 when last checked."})
        self.assertEqual(correction["status"], "pending")
        self.assertIn("lock revision p6", " ".join(t for _, _, t in self.notes()))  # still visible until a person approves
        self.assertEqual(self.person_approves_note(correction, "record://ledger/period-2029-12")["status"], "ok")
        texts = " ".join(t for _, _, t in self.notes())
        self.assertIn("lock revision p7", texts)
        self.assertNotIn("lock revision p6", texts)
        self.assertEqual(self.memory("operator", {"call": "search", "words": "p6"})["notes"], [])
        self.assertEqual(len(self.notes()), 2)
        # With the right note, the operator's next draft carries p7.
        self.assertIn("lock revision p7", self.HELPER_carrier_reads(self.operator_drafts(trust_memory=True))["content"])


if __name__ == "__main__":
    unittest.main()
