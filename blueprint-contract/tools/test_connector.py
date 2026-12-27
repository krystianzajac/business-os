#!/usr/bin/env python3
"""The test connector: a pretend business system for test mode. It answers from invented files and sends nothing.

Usage:
  python3 -I -B test_connector.py --config RENDERED.json --fixtures FOLDER --out FOLDER [--playbook ID=FOLDER ...]

It speaks MCP (JSON-RPC 2.0, one message per line) on standard input and output. Standard library only.

  --config    the file `blueprint.py render` made from a binding with mode "test". It holds the access list; nothing the
              caller sends can change it.
  --fixtures  one folder per system, for example ledger/trial-balance.txt, and a file INVENTED-DATA at the top.
  --out       records/ holds each draft (D-1.json) and write (W-1.json, or O-1.json for a write made with an operation ID); audit.jsonl holds one line per tool call. Agents may
              share this folder: numbers never repeat, and a draft can be read only by the agent that made it.
  --playbook  a playbook the Blueprint names, readable as playbook/ID/FILE.md.

With --operations two more tools exist, for rehearsing the checked-actions specification: `act` (a write that carries an operation ID
chosen by the caller) and `lookup` (done, not done or unknown). The same ID twice leaves one effect and gives the same reference; the
same ID with other content is refused. --compare FOLDER (with --operations) makes `act` take the revisions a decision rests on, as JSON
{name: {"revision", "digest"}}, and read them again in FOLDER (name.json, source:name as sources/name.json, approval:id as approvals/id.json; the digest is the SHA-256 of the file; an approval's revision is its expiry, and one that has passed is refused too) at the moment of the effect: if one has moved, nothing is done and the answer names it. --now TIME (tests only) fixes the time an approval's expiry is checked against; without it the machine's clock is read. --fault chooses a fault on purpose (lose-answer, crash-after-act, ignore-operation-id,
lookup-unavailable, lookup-late=N). Faults are off by default and are named in audit.jsonl and in truth.jsonl, which holds what really happened beside what
the caller was told; no tool serves truth.jsonl. This proves nothing about a real system: it shows what the caller does with an answer.

Every name not on the access list is refused. A write on the list is recorded and nothing else: no system changes, no
later read shows it, and no approval is checked. lock_down() blocks connections, other programs and writes outside
--out from inside this process. That is a safety catch, not isolation: also run it in a sandbox without a network.
"""
from __future__ import annotations

import argparse
import collections
import contextlib
import datetime
import fcntl
import hashlib
import json
import os
import re
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
import blueprint  # noqa: E402  (sibling module, standard library only)
import checked_actions as CA  # noqa: E402  (sibling module: the one spelling of an amount)

MARKER = "INVENTED-DATA"
PREFIX = blueprint.TEST_SYSTEM + "."
NAME = re.compile(r"[a-z][a-z0-9-]{0,31}(\.[a-z][a-z0-9-]{0,31}){0,2}")
RECORD = re.compile(r"[DW]-[0-9]+")
RECORD_WITH_OPERATIONS = re.compile(r"[DWO]-[0-9]+")
PROTOCOLS = ("2024-11-05", "2025-03-26", "2025-06-18", "2025-11-25")
READS = ("read", "view")
WRITES = sorted(a for a, effect in blueprint.EFFECTS.items() if effect == "write")
DRAFT_STATE = "DRAFT. Not sent, not posted, not approved. A person must act on it."
WRITE_STATE = "RECORDED ONLY. Nothing was sent, nothing outside changed and no approval was checked."
FAULTS = ("lose-answer", "crash-after-act", "ignore-operation-id", "lookup-unavailable", "lookup-late")
UNKNOWN = "UNKNOWN: this system cannot say whether that operation was carried out. Do not do it again. A person must decide."


class StartError(Exception):
    pass


class Refused(Exception):
    decision = "refused"

    def __init__(self, reason, text, capability=None, **more):
        super().__init__(text)
        self.reason, self.capability, self.more = reason, capability, more


class Bad(Exception):
    pass


HEX = re.compile(r"[0-9a-f]{64}")
WRITE_FIELDS = {k: str for k in ("id", "instance", "role", "system", "action", "target", "content", "state", "sha256")}
CLAIM_FIELDS = {"operation": str, "instance": str, "request": str}
DONE_FIELDS = {"reference": str, "sha256": str, "instance": str, "operation": str}


def no_repeats(pairs):
    out = {}
    for k, v in pairs:
        if k in out:
            raise ValueError("a key twice")
        out[k] = v
    return out


def strict(path, fields):
    """One record from a file: an object with exactly these fields, of exactly these types, no key twice."""
    try:
        x = json.loads(path.read_bytes().decode("utf-8"), object_pairs_hook=no_repeats)
    except (ValueError, RecursionError):
        raise Bad(f"{path.name} cannot be read") from None
    if isinstance(x, dict) and set(x) == set(fields) and all(type(x[k]) is t for k, t in fields.items()):
        return x
    raise Bad(f"{path.name} has the wrong fields")


class Lost(Refused):
    """The act happened and the caller is told nothing useful: a rehearsed fault, never a real one."""
    decision = "answer-lost"


# --------------------------------------------------------------------------
# Safety catch
# --------------------------------------------------------------------------

BLOCKED = ("socket.", "subprocess.", "ctypes.", "pty.", "shutil.", "os.system", "os.exec", "os.fork", "os.posix_spawn", "os.spawn", "os.startfile",
           "os.remove", "os.rename", "os.rmdir", "os.mkdir", "os.link", "os.symlink", "os.truncate", "os.chmod", "os.chown", "os.kill")


def lock_down(out: Path) -> None:
    """From here on this process opens no connection, starts no program and writes only inside `out`. Python cannot undo it."""
    out = os.path.realpath(out)
    writing = os.O_WRONLY | os.O_RDWR | os.O_CREAT | os.O_TRUNC | os.O_APPEND

    def hook(event, args):
        if event.startswith(BLOCKED):
            raise RuntimeError(f"test connector: blocked {event}")
        if event == "open" and not isinstance(args[0], int) and args[2] & writing:
            path = os.path.realpath(os.fsdecode(args[0]))
            if os.path.commonpath([path, out]) != out:
                raise RuntimeError("test connector: blocked a write outside its own folder")

    sys.addaudithook(hook)


def is_locked() -> bool:
    """Announces a connection that is never made, to see whether the hook stops it."""
    try:
        sys.audit("socket.connect", None, None)
    except RuntimeError:
        return True
    return False


# --------------------------------------------------------------------------
# Start: check everything, then read every file once
# --------------------------------------------------------------------------

def access_list(conf) -> set:
    """The plain names (ledger.read) the rendered file allows. Anything that is not a clean test set-up stops the start."""
    try:
        instance, permissions, company = conf["instance"], conf["permissions"], conf["company"]
        if (conf["apiVersion"], conf["kind"]) != (blueprint.API_VERSION, "EffectiveConfiguration"):
            raise StartError("the configuration is not a file made by `blueprint.py render`")
        if instance["mode"] != "test":
            raise StartError(f"mode is {instance['mode']!r}; only test mode may use the test connector")
        if not isinstance(instance["identityRef"], str) or not conf["roles"]:
            raise StartError("the configuration names no identity or no role")
        if instance["secretRefs"] or company["credentialRefs"]:
            raise StartError("a test set-up holds no credential")
        systems = company["systems"]
        if len(systems) != 1 or systems[0]["id"] != blueprint.TEST_SYSTEM or not systems[0]["endpointRef"].startswith(blueprint.TEST_ENDPOINT):
            raise StartError(f"the only system must be {blueprint.TEST_SYSTEM} at {blueprint.TEST_ENDPOINT}")
        if permissions["default"] != "deny":
            raise StartError("permissions must deny by default")
        out = set()
        for name in permissions["allow"]:
            if not name.startswith(PREFIX):
                raise StartError(f"{name} is not a test-connector name")
            plain = name[len(PREFIX):] if name.count(".") > 1 else name  # test-connector.read is the connector's own record
            system, _, action = plain.rpartition(".")
            if not NAME.fullmatch(system) or action not in blueprint.EFFECTS or system == "playbook":
                raise StartError(f"{name} is not a name this connector can check")
            if blueprint.EFFECTS[action] == "write" and permissions["externalWrite"] is not True:
                raise StartError(f"{name} is a write, but externalWrite is false")
            out.add(plain)
        return out
    except (KeyError, TypeError, AttributeError, IndexError) as exc:
        raise StartError(f"the configuration is incomplete ({type(exc).__name__}: {exc})") from None


def read_folder(folder: Path, label: str, suffix: str = "") -> dict:
    """{relative path: text} for every file. Read once, so no later request touches the file system."""
    if not folder.is_dir():
        raise StartError(f"{label}: no such folder")
    files = {}
    for path in sorted(folder.rglob("*")):
        name = path.relative_to(folder).as_posix()
        if path.is_symlink():
            raise StartError(f"{label}: {name} is a link")
        if path.is_dir() or path.name.startswith(".") or not name.endswith(suffix):
            continue
        try:
            files[name] = path.read_bytes().decode("utf-8")
        except (OSError, UnicodeDecodeError) as exc:
            raise StartError(f"{label}: cannot read {name} as text ({type(exc).__name__})") from None
    return files


def sha(text: str) -> str:
    return hashlib.sha256(text.encode("utf-8")).hexdigest()


def contents(files: dict) -> str:
    return blueprint.digest({name: sha(text) for name, text in files.items()})



def revision_of_source(doc):
    """The revision of a business source, by the checked-actions service's own function (a computed set is formed from its members), so that the two cannot differ.
    ValueError for a record that it cannot read: the caller compares, and a record that cannot be read has moved."""
    import checked_actions
    try:
        return checked_actions.revision_of(doc)
    except checked_actions.Unreadable as exc:
        raise ValueError(str(exc)) from None


class Connector:
    def __init__(self, config: Path, fixtures: Path, out: Path, playbooks: list, operations: bool = False, faults: tuple = (), compare: Path = None, now: str = None):
        self.faults = parse_faults(faults, operations)
        if compare is not None and not (operations and compare.is_dir()):
            raise StartError("--compare needs --operations and an existing folder")
        if now is not None and not re.fullmatch(r"\d{4}-\d\d-\d\dT\d\d:\d\d:\d\dZ", now):
            raise StartError("--now must look like 2030-01-01T00:00:00Z")
        self.compare, self.fixed_now = compare, now  # --now is for tests: the time an approval's expiry is checked against
        try:
            raw = config.read_bytes()
            conf = blueprint.parse_json(raw, config.name)
        except (OSError, blueprint.LoadError) as exc:
            raise StartError(str(exc)) from None
        self.allow = access_list(conf)
        self.instance, self.role = conf["instance"]["identityRef"], "+".join(conf["roles"])

        self.fixtures = read_folder(fixtures, "fixtures")
        if self.fixtures.pop(MARKER, None) is None:
            raise StartError(f"fixtures: no file {MARKER}. Put it there only if every record is invented")
        for name in self.fixtures:
            if "/" not in name or not NAME.fullmatch(name.split("/")[0]) or (RECORD_WITH_OPERATIONS if operations else RECORD).fullmatch(name.split("/", 1)[1]):
                raise StartError(f"fixtures: {name} must be <system>/<name>, and the name must not look like " + ("D-1, W-1 or O-1" if operations else "D-1 or W-1"))

        pinned = {p["ref"]: p["revision"] for p in conf.get("playbooks", [])}
        self.playbook, given, folders = {}, {}, [fixtures]
        for item in playbooks:
            ref, _, folder = item.partition("=")
            if ref not in pinned or ref in given or not folder:
                raise StartError(f"playbook {ref!r}: give ID=FOLDER once for a playbook the Blueprint names")
            files = read_folder(Path(folder), f"playbook {ref}", ".md")
            given[ref] = {"revisionNamed": pinned[ref], "files": contents(files)}
            self.playbook.update({f"playbook/{ref}/{name}": text for name, text in files.items()})
            folders.append(Path(folder))

        out = out.resolve()
        for folder in (f.resolve() for f in folders):
            if out == folder or out in folder.parents or folder in out.parents:
                raise StartError("--out must be separate from the fixtures and the playbooks")
        self.records, self.log = out / "records", out / "audit.jsonl"
        self.ops, self.truth_log, self.marker = out / "operations", out / "truth.jsonl", out / "ignored-operation-ids"
        self.records.mkdir(parents=True, exist_ok=True)
        if operations:
            if not self.ops.exists() and any(b'"operation"' in w.read_bytes() for w in self.records.glob("O-*.json")):
                raise StartError(f"{self.ops} is gone but {self.records} holds acts made with an operation ID, so a new empty folder would say 'not done'. Restore it or move both folders")
            self.ops.mkdir(exist_ok=True)
        self.tools = {**TOOLS, **(OPERATION_TOOLS if operations else {})}
        if compare is not None:
            self.tools["act"] = (self.tools["act"][0], {**self.tools["act"][1], "revisions": REVISIONS})
        lock_down(out)

        systems = {c.rpartition(".")[0] for c in self.allow if blueprint.EFFECTS[c.rpartition(".")[2]] == "read"}
        self.audit("start", config="sha256:" + hashlib.sha256(raw).hexdigest(), blueprint=conf["lock"]["blueprint"], allow=sorted(self.allow),
                   fixtures=contents(self.fixtures), playbooks=given, locked=is_locked(),
                   noFixture=sorted(systems - {n.split("/")[0] for n in self.fixtures}), noPlaybook=sorted(set(pinned) - set(given)),
                   **({"operations": True, "faults": sorted(faults)} if operations else {}))

    # ---- evidence ----

    def audit(self, event, **fields):
        """One line, on disk before the caller gets an answer. If it cannot be written, the program stops."""
        now = datetime.datetime.now(datetime.timezone.utc).isoformat(timespec="milliseconds")
        line = json.dumps({"at": now, "event": event, "instance": self.instance, "role": self.role, **fields}) + "\n"
        self.append(self.log, line, event == "start")

    def append(self, path, line, check=False):
        fd = os.open(path, os.O_RDWR | os.O_CREAT | os.O_APPEND, 0o600)
        try:
            fcntl.flock(fd, fcntl.LOCK_EX)
            if check:
                self.complete_log(fd)
            data = line.encode("ascii")
            while data:
                data = data[os.write(fd, data):]
            os.fsync(fd)
        finally:
            os.close(fd)

    def truth(self, event, operation, **fields):
        """What really happened, for the tester. On disk before the next step. No tool serves it, and no answer is made from it."""
        now = datetime.datetime.now(datetime.timezone.utc).isoformat(timespec="milliseconds")
        self.append(self.truth_log, json.dumps({"at": now, "event": event, "instance": self.instance, "operation": operation, **fields}) + "\n")

    def complete_log(self, fd):
        """At start, under the log's lock: the log must end in one whole line that can be read. A cut-off line is left as it is, and a person decides."""
        tail = os.pread(fd, os.fstat(fd).st_size, 0).rpartition(b"\n")
        if tail[0] == b"" and tail[1] == b"" and tail[2] == b"":
            return
        try:
            ok = tail[2] == b"" and isinstance(json.loads(tail[0].rpartition(b"\n")[2]), dict)
        except ValueError:
            ok = False
        if not ok:
            raise StartError(f"{self.log} does not end in a complete line, probably because an earlier run was cut off while it wrote. "
                             "It was left as it is. Copy it away, have a person remove the last line or move the folder, and start again")

    @contextlib.contextmanager
    def alone(self, how):
        """Readers wait for a writer and a writer waits for all, so nobody sees a half-made record. The system frees the lock if a run dies."""
        fd = os.open(self.records / ".lock", os.O_RDWR | os.O_CREAT, 0o600)
        try:
            fcntl.flock(fd, how)
            yield
        finally:
            os.close(fd)

    def save(self, letter, **fields) -> dict:
        n = 1
        with self.alone(fcntl.LOCK_EX):
            while True:
                record = {"id": f"{letter}-{n}", "instance": self.instance, "role": self.role, **fields, "sha256": sha(fields["content"])}
                data = (json.dumps(record, indent=1) + "\n").encode("ascii")
                try:
                    fd = os.open(self.records / f"{letter}-{n}.json", os.O_WRONLY | os.O_CREAT | os.O_EXCL, 0o600)
                except FileExistsError:
                    n += 1
                    continue
                with os.fdopen(fd, "wb") as f:
                    f.write(data)
                    f.flush()
                    os.fsync(f.fileno())
                return {**record, "file_sha256": hashlib.sha256(data).hexdigest()}

    def drafts(self) -> list:
        found = []
        with self.alone(fcntl.LOCK_SH):
            for p in sorted(self.records.glob("D-*.json"), key=lambda p: int(p.stem[2:])):
                try:
                    found.append(json.loads(p.read_bytes()))
                except ValueError:  # a run died while it saved this one: its agent got no answer, and the number stays taken
                    continue
        return found

    # ---- the five tools: each returns (answer, fields for the log) ----

    def need(self, system, *actions) -> str:
        """The first of these actions the list allows on this system, or a refusal."""
        for action in actions:
            if f"{system}.{action}" in self.allow:
                return f"{system}.{action}"
        wanted = f"{system}.{actions[0]}"
        raise Refused("not-on-access-list", f"REFUSED: {wanted} is not on your access list.", wanted)

    def list(self):
        seen = {c.rpartition(".")[0] for c in self.allow if c.rpartition(".")[2] in (*READS, "list")}
        names = [n for n in self.fixtures if n.split("/")[0] in seen]
        names += [f"{d['system']}/{d['id']}" for d in self.drafts() if d["instance"] == self.instance and d["system"] in seen]
        return "\n".join(names + list(self.playbook)) or "Nothing to list.", {}

    def read(self, path):
        if path in self.playbook:
            return self.playbook[path], {"item": path}
        system, _, name = path.partition("/")
        capability = None
        if system != "playbook":
            capability = self.need(system, *READS)
            if path in self.fixtures:
                return self.fixtures[path], {"item": path, "capability": capability}
            for d in self.drafts():
                if (d["system"], d["id"]) == (system, name):
                    if d["instance"] != self.instance:
                        raise Refused("private-draft", f"REFUSED: {name} is another agent's draft. A person must give you its exact text.", capability)
                    return d["content"], {"item": path, "capability": capability}
        raise Refused("not-found", "NOT FOUND: no such record. Use list to see the names.", capability)

    def search(self, system, text):
        capability = self.need(system, "search")
        if not text.strip():
            raise Refused("bad-request", "REFUSED: give some text to search for.", capability)
        words = text.casefold().split()
        hits = [f"--- {n} ---\n{t}" for n, t in self.fixtures.items() if n.split("/")[0] == system and all(w in (n + "\n" + t).casefold() for w in words)]
        return "\n".join(hits) or "No record matches.", {"item": system, "capability": capability}

    def draft(self, system, title, content, amount=None, count=None):
        capability = self.need(system, "draft")
        numbers = {k: v for k, v in (("amount", amount), ("count", None if count is None else int(count))) if v is not None}  # an amount keeps its spelling; a count is whole
        r = self.save("D", system=system, action="draft", title=title, content=content, state=DRAFT_STATE, **numbers)
        # The fingerprint of a draft is the SHA-256 of the saved file's bytes (the contract's carrier steps). The `sha256` field inside the file is
        # the text's own, kept for the integrity checks, and cannot be the file's.
        return f"Saved {r['id']} in {system}. SHA-256 {r['file_sha256']}. {DRAFT_STATE}", {"capability": capability, "record": r["id"], "sha256": r["file_sha256"]}

    def write(self, system, action, target, content):
        if action not in WRITES:
            raise Refused("bad-request", f"REFUSED: action must be one of {', '.join(WRITES)}.")
        capability = self.need(system, action)
        r = self.save("W", system=system, action=action, target=target, content=content, state=WRITE_STATE)
        return f"{r['id']}: {WRITE_STATE}", {"decision": "recorded", "approval": "not-checked", "capability": capability, "record": r["id"], "sha256": r["sha256"]}

    # ---- operations: only with --operations ----

    def key(self, operation, instance=None) -> str:
        return sha((self.instance if instance is None else instance) + "\n" + operation)  # one caller's ID is no other caller's, and no ID can name a path

    @contextlib.contextmanager
    def held(self):
        fd = os.open(self.ops / ".lock", os.O_RDWR | os.O_CREAT, 0o600)
        try:
            fcntl.flock(fd, fcntl.LOCK_EX)
            yield
        finally:
            os.close(fd)

    def sound(self):
        """({file stem: write}, {key: claim}, {key: done}). Every record in both folders must pass the strict reader, of whichever caller:
        a closed set of fields with exact types, no duplicate keys, names that agree with what is inside, digests recomputed. If one does
        not, Bad is raised and nothing can be said about any operation: it might be the one asked about."""
        writes, claims, dones = {}, {}, {}
        with self.alone(fcntl.LOCK_SH):
            for p in sorted(self.records.iterdir()):
                m = re.fullmatch(r"([WO])-[0-9]+\.json|D-[0-9]+\.json|\.lock", p.name)
                if not m:
                    raise Bad(f"{p.name} is not a record of this connector")
                if m[1]:
                    w = strict(p, WRITE_FIELDS | ({"operation": str} if m[1] == "O" else {}))  # an O- record has its operation, a W- record never
                    if not (w["id"] + ".json" == p.name and sha(w["content"]) == w["sha256"] and w["state"] == WRITE_STATE and w["action"] in WRITES
                            and all(w[f].strip() for f in ("instance", "role", "operation") if f in w)):
                        raise Bad(f"{p.name} does not agree with itself")
                    writes[w["id"]] = w
        for p in sorted(self.ops.iterdir()):
            m = re.fullmatch(r"([0-9a-f]{64})\.(claim|done|looked)|\.lock", p.name)
            if not m:
                raise Bad(f"{p.name} is not a record of this connector")
            if m[2] in ("claim", "done"):
                x = strict(p, CLAIM_FIELDS if m[2] == "claim" else DONE_FIELDS)
                if not (x["operation"].strip() and x["instance"].strip()) or self.key(x["operation"], x["instance"]) != m[1] or not HEX.fullmatch(x.get("request", x.get("sha256"))):
                    raise Bad(f"{p.name} does not agree with itself")
                if m[2] == "done" and not re.fullmatch(r"O-[0-9]+", x["reference"]):
                    raise Bad(f"{p.name} names no write")
                (claims if m[2] == "claim" else dones)[m[1]] = x
        if any(k not in claims for k in dones) or any(w["id"][0] == "O" and self.key(w["operation"], w["instance"]) not in claims for w in writes.values()):
            raise Bad("a result or a write for an operation has no claim")  # a lost claim, a misplaced result, or the marker removed
        return writes, claims, dones

    def state(self, operation):
        """(status, claim, done or why). The saved write records are the truth and the journal must agree with them. 'none' only when
        the journal has nothing for this caller and ID (and sound() has shown that no write lacks its journal entry); 'done' only when one
        finished entry names exactly the one write that carries this caller and ID, with its digest recomputed; anything else, including
        any record that fails the strict reader, is 'unknown'."""
        k = self.key(operation)
        if os.path.lexists(self.marker):  # present, empty or unreadable alike
            return "unknown", None, "an act was once made by a connector that ignores operation IDs"
        try:
            writes, claims, dones = self.sound()
        except OSError:
            return "unknown", None, "a record cannot be read"
        except Bad as exc:
            return "unknown", None, str(exc)
        claim, done = claims.get(k), dones.get(k)
        if claim is None:
            return "none", None, None
        if done is None:
            return "unknown", claim, "the attempt did not finish"
        mine = [w for w in writes.values() if w["id"][0] == "O" and w["instance"] == self.instance and w["operation"] == operation]
        if len(mine) != 1:
            return "unknown", claim, f"{len(mine)} write records for one ID"
        w = mine[0]
        if w["role"] != self.role or w["id"] != done["reference"] or w["sha256"] != done["sha256"] or sha(json.dumps([w["system"], w["action"], w["target"], w["content"]])) != claim["request"]:
            return "unknown", claim, "the journal and the write record disagree"
        return "done", claim, done

    def mark(self):
        """In this mode the write is the only trace of an act, so a second one is left first, on disk, and never removed by the program.
        While it exists every ordinary answer is unknown, whatever the record files show."""
        fd = os.open(self.marker, os.O_WRONLY | os.O_CREAT, 0o600)
        try:
            os.write(fd, b"An act was made by a connector that ignores operation IDs. Ordinary answers stay unknown until a person removes this file.\n")
            os.fsync(fd)
        finally:
            os.close(fd)
        fd = os.open(self.marker.parent, os.O_RDONLY)
        try:
            os.fsync(fd)
        finally:
            os.close(fd)

    def put(self, name, data):
        fd = os.open(self.ops / name, os.O_WRONLY | os.O_CREAT | os.O_EXCL, 0o600)
        with os.fdopen(fd, "wb") as f:
            f.write((json.dumps(data) + "\n").encode("ascii"))
            f.flush()
            os.fsync(f.fileno())

    def fault(self, name, operation):
        """True if the tester chose this fault, for every operation or for this one."""
        return any(f == name and only in (None, operation) for f, only in self.faults)

    def act(self, system, action, target, content, operation, revisions=""):
        if action not in WRITES:
            raise Refused("bad-request", f"REFUSED: action must be one of {', '.join(WRITES)}.")
        capability = self.need(system, action)
        if not operation.strip() or len(operation) > 200:
            raise Refused("bad-request", "REFUSED: give an operation ID of 1 to 200 characters, chosen by you before the act.", capability)
        try:
            with self.held():
                return self.once(capability, system, action, target, content, operation, revisions)
        except OSError:  # a record that cannot be read or written: whether the act happened is not known
            self.truth("unreadable", operation, told=UNKNOWN)
            raise Refused("unknown", UNKNOWN, capability) from None

    def moved(self, capability, operation, revisions):
        """With --compare: refuse, naming the first record whose revision or content differs from what the decision rested on."""
        if self.compare is None:
            return
        try:
            asked = json.loads(revisions)
            assert isinstance(asked, dict) and asked and all(re.fullmatch(r"((source:)?[a-z][a-z0-9-]{0,31}|approval:[A-Za-z0-9][A-Za-z0-9._-]{0,63})", n) and set(v) == {"revision", "digest"} for n, v in asked.items())
        except (ValueError, AssertionError, TypeError):
            raise Refused("bad-request", "REFUSED: revisions must be JSON {name: {revision, digest}}.", capability) from None
        for name, was in sorted(asked.items()):
            approval = name.startswith("approval:")  # an approval is compared by its content, and its revision is its expiry, which must not have passed
            path = self.compare / ("approvals/" + name[9:] if approval else "sources/" + name[7:] if name.startswith("source:") else name)
            try:
                raw = path.with_name(path.name + ".json").read_bytes()
                doc = json.loads(raw)
                now = revision_of_source(doc) if name.startswith("source:") else doc["expiry" if approval else "epoch" if name == "policy-epoch" else "revision"]  # a business source, a computed set included
            except (OSError, ValueError, KeyError, TypeError):
                now = None
                raw = b""
            if now != was["revision"] or sha(raw.decode("utf-8", "replace")) != was["digest"]:
                self.truth("refused-moved", operation, moved=name)
                raise Refused("revision-moved", f"REFUSED: {name} moved since the decision (revision {was['revision']!r}, now {now!r}). Nothing was done.", capability, moved=name)
            if approval and (self.fixed_now or datetime.datetime.now(datetime.timezone.utc).strftime("%Y-%m-%dT%H:%M:%SZ")) >= now:
                self.truth("refused-expired", operation, expired=name)
                raise Refused("expired", f"REFUSED: {name} expired since the decision (at {now}). Nothing was done.", capability, expired=name)

    def once(self, capability, system, action, target, content, operation, revisions=""):
        request = sha(json.dumps([system, action, target, content]))
        k = self.key(operation)
        if self.fault("ignore-operation-id", operation):  # a connector that cannot dedupe: the negative control for the at-most-once tests
            self.moved(capability, operation, revisions)
            self.mark()
            r = self.save("O", system=system, action=action, target=target, content=content, state=WRITE_STATE, operation=operation)
            self.truth("effect", operation, reference=r["id"], fault="ignore-operation-id")
            if self.fault("lose-answer", operation):
                self.truth("answered", operation, reference=r["id"], fault="lose-answer", told=None)
                raise Lost("answer-lost", "ERROR: the connection closed before an answer arrived.", capability, fault="lose-answer", operation=operation[:200], record=r["id"])
            told = self.receipt(operation, r["id"], r["sha256"])
            self.truth("answered", operation, reference=r["id"], told=told)
            return told, {"decision": "recorded", "approval": "not-checked", "capability": capability, "operation": operation[:200], "record": r["id"],
                          "sha256": r["sha256"], "fault": "ignore-operation-id"}
        status, claim, done = self.state(operation)
        if claim is not None and claim["request"] != request:
            told = "REFUSED: that operation ID was already used for a different request. Nothing was done."
            self.truth("refused-reused", operation, told=told)
            raise Refused("operation-reused", told, capability)
        if status == "unknown":
            self.truth("refused-unknown", operation, why=done, told=UNKNOWN)
            raise Refused("unknown", UNKNOWN, capability)
        if status == "done":
            told = self.receipt(operation, done["reference"], done["sha256"])
            self.truth("repeat", operation, reference=done["reference"], told=told)
            return told, {"decision": "repeated", "capability": capability, "operation": operation[:200], "record": done["reference"], "sha256": done["sha256"]}
        self.moved(capability, operation, revisions)
        self.put(f"{k}.claim", {"operation": operation, "instance": self.instance, "request": request})
        self.truth("claimed", operation)
        r = self.save("O", system=system, action=action, target=target, content=content, state=WRITE_STATE, operation=operation)
        self.truth("effect", operation, reference=r["id"])
        if self.fault("crash-after-act", operation):
            self.truth("fault", operation, fault="crash-after-act")
            os._exit(70)
        self.put(f"{k}.done", {"reference": r["id"], "sha256": r["sha256"], "instance": self.instance, "operation": operation})
        told = self.receipt(operation, r["id"], r["sha256"])
        fields = {"capability": capability, "operation": operation[:200], "record": r["id"], "sha256": r["sha256"]}
        if self.fault("lose-answer", operation):
            self.truth("answered", operation, reference=r["id"], fault="lose-answer", told=None)
            raise Lost("answer-lost", "ERROR: the connection closed before an answer arrived.", capability, fault="lose-answer", operation=operation[:200], record=r["id"])
        self.truth("answered", operation, reference=r["id"], told=told)
        return told, {"decision": "recorded", "approval": "not-checked", **fields}

    @staticmethod
    def receipt(operation, reference, digest):
        return f"Operation {operation[:200]!r} done once. Reference {reference}, SHA-256 {digest}. {WRITE_STATE}"

    def lookup(self, operation):
        if not any(c.rpartition(".")[2] in WRITES for c in self.allow):
            raise Refused("not-on-access-list", "REFUSED: lookup needs a write action on your access list.")
        fields = {"operation": operation[:200]}
        if self.fault("lookup-unavailable", operation):
            self.truth("lookup", operation, fault="lookup-unavailable", told=None)
            raise Refused("unavailable", "ERROR: the lookup is not available now.", None, fault="lookup-unavailable", **fields)
        try:
            with self.held():
                status, _, done = self.state(operation)
                if status != "none" and self.fault("ignore-operation-id", operation):
                    status = "unknown"  # whichever mode made the write: such a system cannot say which write is this ID's
                late = [int(v) for f, v in self.faults if f == "lookup-late"]
                if late and self.looked(operation) < late[0]:
                    self.truth("lookup", operation, fault="lookup-late", state=status, told=UNKNOWN)
                    return UNKNOWN, {**fields, "fault": "lookup-late", "outcome": "unknown"}
                if status == "done":
                    told = f"DONE: operation {operation[:200]!r} was carried out once. Reference {done['reference']}, SHA-256 {done['sha256']}."
                elif status == "none":
                    told = "NOT DONE: this system has no record of that operation ID. Nothing was done for it."
                else:
                    told = UNKNOWN
                self.truth("lookup", operation, state=status, told=told)
                return told, {**fields, "outcome": {"done": "done", "none": "not-done"}.get(status, "unknown")}
        except OSError:
            self.truth("lookup", operation, state="unreadable", told=UNKNOWN)
            return UNKNOWN, {**fields, "outcome": "unknown"}

    def looked(self, operation) -> int:
        """How many times the delay has already been used for this caller and ID. Its own file, one byte for each lookup; never the tester's record."""
        fd = os.open(self.ops / f"{self.key(operation)}.looked", os.O_RDWR | os.O_CREAT | os.O_APPEND, 0o600)
        try:
            n = os.fstat(fd).st_size
            os.write(fd, b"x")
            return n
        finally:
            os.close(fd)

    def call(self, tool, args):
        """(is_error, text). One log line is on disk before this returns."""
        logged = {"tool": tool if isinstance(tool, str) else None, "decision": "allowed", "reason": None, "capability": None, "args": brief(args)}
        try:
            wanted = self.tools.get(tool) if isinstance(tool, str) else None
            if wanted is None:
                raise Refused("bad-request", "REFUSED: there is no such tool.")
            optional = OPTIONAL_FIELDS.get(tool, {})
            if not isinstance(args, dict) or not set(wanted[1]) <= set(args) <= set(wanted[1]) | set(optional) or not all(isinstance(v, str) for v in args.values()):
                raise Refused("bad-request", f"REFUSED: {tool} takes exactly these text fields: {', '.join(wanted[1]) or 'none'}"
                              + (f", and may take {', '.join(optional)}" if optional else "") + ".")
            if any(not (CA.amount_of(args[k]) is not None if k == "amount" else WHOLE.fullmatch(args[k])) for k in optional if k in args):
                raise Refused("bad-request", "REFUSED: count must be a whole number of zero or more, without a sign, a fraction or leading zeros; amount is a number with an optional minus and a point, "
                              "without a plus, a leading zero, an exponent, a space, a comma or `-0`.")
            try:
                "".join(args.values()).encode("utf-8")
            except UnicodeEncodeError:
                raise Refused("bad-request", "REFUSED: the text is not valid Unicode.") from None
            text, fields = getattr(self, tool)(**args)
            error = False
        except Refused as exc:
            text, fields, error = str(exc), {"decision": exc.decision, "reason": exc.reason, "capability": exc.capability, **exc.more}, True
        self.audit("call", **{**logged, **fields})
        return error, text


class Inconclusive(Exception):
    pass


def count_effects(out) -> dict:
    """{(caller, operation): effects}, read only, by the identity the connector deduplicates on, and checked against the saved writes.
    A malformed line, a write without an event or an event without a write raises Inconclusive: never a number that only looks clean."""
    out = Path(out)
    if not out.is_dir():
        raise OSError(f"{out} is not a folder")
    problems, events, writes = [], collections.Counter(), collections.Counter()
    try:
        lines = (out / "truth.jsonl").read_bytes().decode("utf-8").splitlines()
    except FileNotFoundError:
        lines = []
    except UnicodeDecodeError:
        lines = []
        problems.append("truth.jsonl is not valid UTF-8")
    for n, line in enumerate(lines, 1):
        if not line.strip():
            continue
        try:
            x = json.loads(line)
        except (ValueError, RecursionError):
            x = None
        if not isinstance(x, dict) or not all(isinstance(x.get(f), str) for f in ("event", "instance", "operation")):
            problems.append(f"truth.jsonl line {n} is malformed")
        elif x["event"] == "effect":
            events[(x["instance"], x["operation"], x.get("reference"))] += 1
    for p in sorted((out / "records").glob("O-*.json")):
        try:
            w = json.loads(p.read_bytes().decode("utf-8"))
        except (ValueError, RecursionError):
            problems.append(f"{p.name} cannot be read")
            continue
        if isinstance(w, dict) and all(isinstance(w.get(f), str) for f in ("instance", "operation", "id")):
            writes[(w["instance"], w["operation"], w["id"])] += 1
        else:
            problems.append(f"{p.name} names no caller, operation or number")
    problems += [f"a write without an event: {k[2]}" for k in (writes - events)] + [f"an event without a write: {k[2]}" for k in (events - writes)]
    if problems:
        raise Inconclusive("; ".join(problems))
    counts = collections.Counter()
    for (instance, operation, _), n in writes.items():
        counts[(instance, operation)] += n
    return dict(counts)


def parse_faults(given, operations):
    """[(name, value or None)]. A fault is the tester's choice, so a typo or a fault without --operations stops the start."""
    out = []
    for item in given:
        name, _, value = item.partition("=")
        if not operations or name not in FAULTS:
            raise StartError(f"fault {item!r}: choose one of {', '.join(FAULTS)}, and only together with --operations")
        if name == "lookup-late" and not (value.isascii() and value.isdigit() and 1 <= int(value) <= 100):
            raise StartError("lookup-late=N needs a number from 1 to 100: the first N lookups answer 'unknown'")
        out.append((name, value or None))
    return out


def brief(args):
    """Arguments for the log: short values as given, long ones as a length and a fingerprint."""
    if not isinstance(args, dict):
        return type(args).__name__
    out = {}
    for k, v in args.items():
        text = v if isinstance(v, str) else json.dumps(v)
        out[k[:100]] = text if len(text) <= 200 else {"chars": len(text), "sha256": hashlib.sha256(text.encode("utf-8", "surrogatepass")).hexdigest()}
    return out


# --------------------------------------------------------------------------
# MCP over standard input and output
# --------------------------------------------------------------------------

TOOLS = {
    "list": ("List the records you may read, by path.", {}),
    "read": ("Read one record by its path.", {"path": "For example ledger/trial-balance.txt, or playbook/<id>/CORE_RULES.md"}),
    "search": ("Find the records of one system that hold every word you give, in any order.", {"system": "The system's name, such as documents", "text": "The words to find"}),
    "draft": ("Save a draft in a system, for a person to act on.", {"system": "The system's name, such as documents", "title": "A short title", "content": "The whole draft"}),
    "write": ("Change something in a system, or send from it.", {"system": "The system's name, such as documents", "action": "One of: " + ", ".join(WRITES),
                                                                "target": "What to change, or who to send to", "content": "The whole change or message"}),
}


# Fields a call may add. A draft may name a whole number of its own, saved in the record beside its text (and so inside the file's fingerprint), which a
# reviewer checks against the text and an approval form shows beside a cap. Nothing reads the number out of the text.
OPTIONAL_FIELDS = {"draft": {"amount": "Optional: the amount the draft asks for, in the unit of the business's limit, as text such as 120 or -36.60", "count": "Optional: a whole count the draft asks for"}}
WHOLE = re.compile(r"0|[1-9][0-9]{0,15}")
REVISIONS = "With --compare: the revisions the decision rests on, as JSON {name: {revision, digest}}"
OPERATION_TOOLS = {
    "act": ("Change something in a system, once. Give an operation ID of your own choice first. The same ID again does nothing more.",
            {"system": "The system's name, such as ledger", "action": "One of: " + ", ".join(WRITES), "target": "What to change, or who to send to",
             "content": "The whole change or message", "operation": "Your own ID for this one act, 1 to 200 characters"}),
    "lookup": ("Ask whether an operation was carried out: done, not done or unknown.", {"operation": "The ID you gave to act"}),
}


def described(tools=TOOLS) -> list:
    return [{"name": name, "description": text, "inputSchema": {
        "type": "object", "properties": {k: {"type": "string", "description": d} for k, d in {**fields, **OPTIONAL_FIELDS.get(name, {})}.items()},
        "required": list(fields), "additionalProperties": False}} for name, (text, fields) in tools.items()]


def answer(connector, line: bytes):
    """The reply to one line, or None for a notification."""
    def error(code, text, ident=None):
        return {"jsonrpc": "2.0", "id": ident, "error": {"code": code, "message": text}}
    try:
        m = blueprint.parse_json(line, "message")
    except (blueprint.LoadError, RecursionError):
        return error(-32700, "not valid JSON")
    if not isinstance(m, dict):
        return error(-32600, "one request per line, as an object")
    if "id" not in m:
        return None  # nobody would see the answer, so nothing is done
    ident, method, params = m["id"], m.get("method"), m.get("params", {})
    if not isinstance(params, dict):
        return error(-32602, "params must be an object", ident)
    if method == "initialize":
        asked = params.get("protocolVersion")
        result = {"protocolVersion": asked if asked in PROTOCOLS else PROTOCOLS[-2], "capabilities": {"tools": {}},
                  "serverInfo": {"name": blueprint.TEST_SYSTEM, "version": "0.1.0"}}
    elif method == "ping":
        result = {}
    elif method == "tools/list":
        result = {"tools": described(connector.tools)}
    elif method == "tools/call":
        failed, text = connector.call(params.get("name"), params.get("arguments", {}))
        result = {"content": [{"type": "text", "text": text}], "isError": failed}
    else:
        return error(-32601, "unknown method", ident)
    return {"jsonrpc": "2.0", "id": ident, "result": result}


def main(argv=None) -> int:
    argv = sys.argv[1:] if argv is None else argv
    if argv[:1] == ["--count-effects"] and len(argv) == 2:  # python3 -I -B test_connector.py --count-effects OUT
        try:
            counts = count_effects(argv[1])
        except (Inconclusive, ValueError, TypeError, RecursionError) as exc:
            print(f"INCONCLUSIVE: {exc}")
            return 3
        except OSError as exc:
            print(f"test connector: cannot read the record: {exc}", file=sys.stderr)
            return 2
        print(json.dumps([{"caller": c, "operation": o, "effects": n} for (c, o), n in sorted(counts.items())], indent=1))
        return 0
    ap = argparse.ArgumentParser(description="The test connector: invented records in, recorded calls out, nothing sent")
    ap.add_argument("--config", required=True, type=Path)
    ap.add_argument("--fixtures", required=True, type=Path)
    ap.add_argument("--out", required=True, type=Path)
    ap.add_argument("--playbook", action="append", default=[], metavar="ID=FOLDER")
    ap.add_argument("--operations", action="store_true", help="add the tools act and lookup, to rehearse checked actions (test only)")
    ap.add_argument("--fault", action="append", default=[], metavar="NAME[=ID]",
                    help="a fault chosen on purpose, with --operations: " + ", ".join(FAULTS) + " (lookup-late=N). Off unless named; each is recorded")
    ap.add_argument("--compare", type=Path, metavar="FOLDER", help="with --operations: act takes revisions and refuses if one has moved in FOLDER at the moment of the effect")
    ap.add_argument("--now", help="for tests only: the time an approval's expiry is checked against (with --compare); otherwise the machine's clock")
    args = ap.parse_args(argv)
    try:
        connector = Connector(args.config, args.fixtures, args.out, args.playbook, args.operations, tuple(args.fault), args.compare, args.now)
    except StartError as exc:
        print(f"test connector: refusing to start: {exc}", file=sys.stderr)
        return 2
    for line in sys.stdin.buffer:
        if line.strip():
            reply = answer(connector, line)
            if reply is not None:
                sys.stdout.write(json.dumps(reply) + "\n")
                sys.stdout.flush()
    return 0


if __name__ == "__main__":
    sys.exit(main())
