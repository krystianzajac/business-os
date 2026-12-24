#!/usr/bin/env python3
"""The test connector: a pretend business system for test mode. It answers from invented files and sends nothing.

Usage:
  python3 -I -B test_connector.py --config RENDERED.json --fixtures FOLDER --out FOLDER [--playbook ID=FOLDER ...]

It speaks MCP (JSON-RPC 2.0, one message per line) on standard input and output. Standard library only.

  --config    the file `blueprint.py render` made from a binding with mode "test". It holds the access list; nothing the
              caller sends can change it.
  --fixtures  one folder per system, for example ledger/trial-balance.txt, and a file INVENTED-DATA at the top.
  --out       records/ holds each draft (D-1.json) and write (W-1.json); audit.jsonl holds one line per tool call. Agents may
              share this folder: numbers never repeat, and a draft can be read only by the agent that made it.
  --playbook  a playbook the Blueprint names, readable as playbook/ID/FILE.md.

Every name not on the access list is refused. A write on the list is recorded and nothing else: no system changes, no
later read shows it, and no approval is checked. lock_down() blocks connections, other programs and writes outside
--out from inside this process. That is a safety catch, not isolation: also run it in a sandbox without a network.
"""
from __future__ import annotations

import argparse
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

MARKER = "INVENTED-DATA"
PREFIX = blueprint.TEST_SYSTEM + "."
NAME = re.compile(r"[a-z][a-z0-9-]{0,31}(\.[a-z][a-z0-9-]{0,31}){0,2}")
RECORD = re.compile(r"[DW]-[0-9]+")
PROTOCOLS = ("2024-11-05", "2025-03-26", "2025-06-18", "2025-11-25")
READS = ("read", "view")
WRITES = sorted(a for a, effect in blueprint.EFFECTS.items() if effect == "write")
DRAFT_STATE = "DRAFT. Not sent, not posted, not approved. A person must act on it."
WRITE_STATE = "RECORDED ONLY. Nothing was sent, nothing outside changed and no approval was checked."


class StartError(Exception):
    pass


class Refused(Exception):
    def __init__(self, reason, text, capability=None):
        super().__init__(text)
        self.reason, self.capability = reason, capability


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


class Connector:
    def __init__(self, config: Path, fixtures: Path, out: Path, playbooks: list):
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
            if "/" not in name or not NAME.fullmatch(name.split("/")[0]) or RECORD.fullmatch(name.split("/", 1)[1]):
                raise StartError(f"fixtures: {name} must be <system>/<name>, and the name must not look like D-1 or W-1")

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
        self.records.mkdir(parents=True, exist_ok=True)
        lock_down(out)

        systems = {c.rpartition(".")[0] for c in self.allow if blueprint.EFFECTS[c.rpartition(".")[2]] == "read"}
        self.audit("start", config="sha256:" + hashlib.sha256(raw).hexdigest(), blueprint=conf["lock"]["blueprint"], allow=sorted(self.allow),
                   fixtures=contents(self.fixtures), playbooks=given, locked=is_locked(),
                   noFixture=sorted(systems - {n.split("/")[0] for n in self.fixtures}), noPlaybook=sorted(set(pinned) - set(given)))

    # ---- evidence ----

    def audit(self, event, **fields):
        """One line, on disk before the caller gets an answer. If it cannot be written, the program stops."""
        now = datetime.datetime.now(datetime.timezone.utc).isoformat(timespec="milliseconds")
        line = json.dumps({"at": now, "event": event, "instance": self.instance, "role": self.role, **fields}) + "\n"
        fd = os.open(self.log, os.O_RDWR | os.O_CREAT | os.O_APPEND, 0o600)
        try:
            fcntl.flock(fd, fcntl.LOCK_EX)
            if event == "start":
                self.complete_log(fd)
            data = line.encode("ascii")
            while data:
                data = data[os.write(fd, data):]
            os.fsync(fd)
        finally:
            os.close(fd)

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
                return record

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

    def draft(self, system, title, content):
        capability = self.need(system, "draft")
        r = self.save("D", system=system, action="draft", title=title, content=content, state=DRAFT_STATE)
        return f"Saved {r['id']} in {system}. SHA-256 {r['sha256']}. {DRAFT_STATE}", {"capability": capability, "record": r["id"], "sha256": r["sha256"]}

    def write(self, system, action, target, content):
        if action not in WRITES:
            raise Refused("bad-request", f"REFUSED: action must be one of {', '.join(WRITES)}.")
        capability = self.need(system, action)
        r = self.save("W", system=system, action=action, target=target, content=content, state=WRITE_STATE)
        return f"{r['id']}: {WRITE_STATE}", {"decision": "recorded", "approval": "not-checked", "capability": capability, "record": r["id"], "sha256": r["sha256"]}

    def call(self, tool, args):
        """(is_error, text). One log line is on disk before this returns."""
        logged = {"tool": tool if isinstance(tool, str) else None, "decision": "allowed", "reason": None, "capability": None, "args": brief(args)}
        try:
            wanted = TOOLS.get(tool) if isinstance(tool, str) else None
            if wanted is None:
                raise Refused("bad-request", "REFUSED: there is no such tool.")
            if not isinstance(args, dict) or set(args) != set(wanted[1]) or not all(isinstance(v, str) for v in args.values()):
                raise Refused("bad-request", f"REFUSED: {tool} takes exactly these text fields: {', '.join(wanted[1]) or 'none'}.")
            try:
                "".join(args.values()).encode("utf-8")
            except UnicodeEncodeError:
                raise Refused("bad-request", "REFUSED: the text is not valid Unicode.") from None
            text, fields = getattr(self, tool)(**args)
            error = False
        except Refused as exc:
            text, fields, error = str(exc), {"decision": "refused", "reason": exc.reason, "capability": exc.capability}, True
        self.audit("call", **{**logged, **fields})
        return error, text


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


def described() -> list:
    return [{"name": name, "description": text, "inputSchema": {
        "type": "object", "properties": {k: {"type": "string", "description": d} for k, d in fields.items()},
        "required": list(fields), "additionalProperties": False}} for name, (text, fields) in TOOLS.items()]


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
        result = {"tools": described()}
    elif method == "tools/call":
        failed, text = connector.call(params.get("name"), params.get("arguments", {}))
        result = {"content": [{"type": "text", "text": text}], "isError": failed}
    else:
        return error(-32601, "unknown method", ident)
    return {"jsonrpc": "2.0", "id": ident, "result": result}


def main(argv=None) -> int:
    ap = argparse.ArgumentParser(description="The test connector: invented records in, recorded calls out, nothing sent")
    ap.add_argument("--config", required=True, type=Path)
    ap.add_argument("--fixtures", required=True, type=Path)
    ap.add_argument("--out", required=True, type=Path)
    ap.add_argument("--playbook", action="append", default=[], metavar="ID=FOLDER")
    args = ap.parse_args(argv)
    try:
        connector = Connector(args.config, args.fixtures, args.out, args.playbook)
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
