#!/usr/bin/env python3
"""Shared memory, reference implementation of building-blocks/SHARED_MEMORY.md. Tested offline; not run in a business.

Usage (standard library only, no network; one process per caller, one JSON request per line on standard input, one answer per line):
  shared_memory.py init   --state NEW_FOLDER --mark NEW_FILE --config CONFIG.json [--person NAME ...]
  shared_memory.py role   --state FOLDER --mark FILE     a role's calls: read list search propose correct delete
  shared_memory.py person --state FOLDER --mark FILE     a person's calls: pending approve reject delete export restore sweep
The credential is read from the environment variable SHARED_MEMORY_CREDENTIAL, never from arguments. `init` makes one random
credential per role and per person, prints them once and keeps only their SHA-256. The role is the one the credential belongs to.
--mark is the deletion mark: keep it outside the state folder and outside its backup. --now is for tests.

A reference implementation, not an access control: the business must still keep the folder and the mark out of every agent's reach.
Checks catch damage and mistakes, not someone who can write the folder. A credential shows that its holder has it, not who that is.
"""
from __future__ import annotations

import argparse
import datetime
import fcntl
import hashlib
import json
import os
import re
import secrets
import stat
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
import blueprint  # noqa: E402  (sibling module: its secret patterns)

CLASSES = ("fact", "lesson", "draft", "decision", "baseline", "review")
PRIVATE = ("draft", "review")
SECTIONS = ("notes", "pending", "creds", "tombstones")
TOP = {"config.json", "index.json", "log.jsonl", "lock", "exports", "unproven", *SECTIONS}
NONE = type(None)
ID = re.compile(r"[np]-[0-9a-f]{16}")
SCOPE = re.compile(r"(shadow:)?[a-z][a-z0-9-]{0,31}(\.[a-z][a-z0-9-]{0,31}){0,3}")
NAME = re.compile(r"[a-z][a-z0-9-]{0,31}")
EXPORT = re.compile(r"[a-z][a-z0-9-]{0,31}\.json(\.tmp)?")
SOURCE = re.compile(r"((record|person)://[A-Za-z0-9._/-]{1,200}|external:\S{1,200})")
TIME = re.compile(r"\d{4}-\d\d-\d\dT\d\d:\d\d:\d\dZ")
PROTECTED = re.compile(r"protected-reviews")
EXHIBIT = re.compile(r"<<\s*(?:end\s+)?exhibit\b", re.I)  # the carrier wraps an exhibit between such lines; it is never a note
HEX = re.compile(r"[0-9a-f]{64}")
CRED = "SHARED_MEMORY_CREDENTIAL"
BLOCKED = ("socket.", "subprocess.", "ctypes.", "pty.", "shutil.", "os.system", "os.exec", "os.fork", "os.posix_spawn", "os.spawn",
           "os.link", "os.symlink", "os.truncate", "os.chmod", "os.chown", "os.kill")

NOTE = {"id": str, "scope": str, "text": str, "class": str, "source": str, "trust": str, "created": str, "last_verified": (str, NONE),
        "supersedes": (str, NONE), "expires": str, "sha256": str, "author": str, "approved_by": str}
PENDING = {"id": str, "kind": str, "scope": str, "text": str, "class": str, "source": str, "supersedes": (str, NONE), "sha256": str,
           "author": str, "created": str}
TOMB = {"id": str, "at": str, "seq": int}
CREDREC = {"kind": str, "name": str, "hash": str}
INDEX = {"instance": str, "config": str, "notes": dict, "pending": dict, "creds": dict, "tombstones": dict, "trash": list, "sha256": str}
MARK = {"instance": str, "count": int, "last": (str, NONE)}
CONFIG = {"instance": str, "mode": str, "sweepHours": int, "roles": dict}
ROLE = {"read": list, "write": list, "shadowWrite": list, "retentionDays": int}
BUNDLE = {"instance": str, "notes": list, "tombstones": list, "sha256": str}
ARGS = {  # the closed set of request fields; "?" marks one that may be left out
    "read": {"id"}, "list": {"scope"}, "search": {"words"}, "propose": {"scope", "text", "class", "source", "?supersedes"},
    "correct": {"id", "text"}, "delete": {"id"}, "pending": set(), "approve": {"id", "sha256", "?checked"}, "reject": {"id"},
    "export": {"name"}, "restore": {"path"}, "sweep": set()}
ROLE_CALLS = {"read", "list", "search", "propose", "correct", "delete"}
PERSON_CALLS = {"pending", "approve", "reject", "delete", "export", "restore", "sweep"}


class Unavail(Exception):
    """Anything damaged, unknown, inconsistent or lost. Never turned into 'not found'."""


class Stop(Exception):
    """A refusal or an answer decided before anything is written."""

    def __init__(self, status, reason=None, **more):
        super().__init__(status)
        self.answer = {"status": status, **({"reason": reason} if reason else {}), **more}


def refuse(reason):
    return Stop("refused", reason)


def sha(data) -> str:
    return hashlib.sha256(data if isinstance(data, bytes) else data.encode()).hexdigest()


def canon(x) -> str:
    return json.dumps(x, sort_keys=True, separators=(",", ":"))


def no_repeats(pairs):
    out = {}
    for k, v in pairs:
        if k in out:
            raise ValueError("a key twice")
        out[k] = v
    return out


def parse(data: bytes):
    try:
        return json.loads(data.decode("utf-8"), object_pairs_hook=no_repeats, parse_constant=lambda c: 1 / 0, parse_float=lambda f: 1 / 0)
    except (ValueError, RecursionError, ZeroDivisionError):
        raise Unavail from None


def shape(x, fields):
    """An object with exactly these fields of exactly these types (bool is not int)."""
    types = {k: t if isinstance(t, tuple) else (t,) for k, t in fields.items()}
    if not (isinstance(x, dict) and set(x) == set(types) and all(type(x[k]) in types[k] for k in types)):
        raise Unavail
    return x


def digest(kind, scope, text, cls, source, supersedes) -> str:
    return sha(canon([kind, scope, text, cls, source, supersedes]))


def when(s) -> datetime.datetime:
    return datetime.datetime.strptime(s, "%Y-%m-%dT%H:%M:%SZ")


def stamp(d) -> str:
    return d.strftime("%Y-%m-%dT%H:%M:%SZ")


# --------------------------------------------------------------------------
# Safety catch: no connection, no other program, writes only in the state folder and at the mark
# --------------------------------------------------------------------------

def lock_down(state: Path, mark: Path) -> None:
    allowed = [os.path.realpath(state)]
    exact = {os.path.realpath(mark), os.path.realpath(mark) + ".tmp"}
    writing = os.O_WRONLY | os.O_RDWR | os.O_CREAT | os.O_TRUNC | os.O_APPEND

    def inside(p):
        p = os.path.realpath(os.fsdecode(p))
        return p in exact or any(os.path.commonpath([p, a]) == a for a in allowed)

    def hook(event, args):
        if event.startswith(BLOCKED):
            raise RuntimeError(f"shared memory: blocked {event}")
        if (event == "open" and not isinstance(args[0], int) and args[2] & writing and not inside(args[0])) or \
                (event in ("os.rename", "os.remove", "os.mkdir", "os.rmdir") and not all(inside(a) for a in args[:2 if event == "os.rename" else 1])):
            raise RuntimeError("shared memory: blocked a write outside its own folder")

    sys.addaudithook(hook)


# --------------------------------------------------------------------------
# The state: one folder, read strictly, changed by a commit that a restart can finish or undo
# --------------------------------------------------------------------------

class State:
    def __init__(self, root: Path, mark: Path, now):
        self.root, self.markpath, self.now = root, mark, now

    # ---- reading ----

    def raw(self, rel) -> bytes:
        try:
            p = self.root / rel
            if not stat.S_ISREG(os.lstat(p).st_mode):
                raise Unavail
            return p.read_bytes()
        except OSError:
            raise Unavail from None

    def mark(self):
        try:
            return shape(parse(self.markpath.read_bytes()), MARK)
        except OSError:
            raise Unavail from None

    def open(self, restoring=False):
        """Recover from an interrupted commit, then read every file and check it against the index. Anything off: Unavail."""
        r = self.root
        try:
            if set(os.listdir(r)) - TOP - {"index.json.tmp"}:
                raise Unavail
            if (r / "unproven").exists() and not restoring or not (r / "exports").is_dir():
                raise Unavail
            idx = self.index()
            if (r / "index.json.tmp").exists():  # a commit stopped before its index was renamed: finish it only if the mark already says so
                try:
                    new, mark = self.index("index.json.tmp"), self.mark()
                    ok = len(new["tombstones"]) > len(idx["tombstones"]) and mark["count"] == len(new["tombstones"]) and mark["last"] in new["tombstones"]
                except Unavail:
                    ok = False
                if ok:
                    self.move(r / "index.json.tmp", r / "index.json")
                    idx = new
                else:
                    self.drop(r / "index.json.tmp")
            for sec in SECTIONS:
                for n in os.listdir(r / sec):
                    if n.endswith(".json.tmp"):
                        tmp, final, want = r / sec / n, r / sec / n[:-4], idx[sec].get(n[:-9])
                        if want and not final.exists() and sha(tmp.read_bytes()) == want:
                            self.move(tmp, final)
                        else:
                            self.drop(tmp)
            if idx["trash"]:
                self.clear(idx["trash"])
                idx = self.retire(idx)
        except OSError:
            raise Unavail from None
        cfg = shape(parse(self.raw("config.json")), CONFIG)
        if sha(self.raw("config.json")) != idx["config"] or idx["instance"] != cfg["instance"] or cfg["mode"] not in ("live", "shadow", "test"):
            raise Unavail
        for name, role in cfg["roles"].items():
            shape(role, ROLE)
            if not NAME.fullmatch(name) or any(type(s) is not str or not SCOPE.fullmatch(s) or s.startswith("shadow:") for k in ("read", "write", "shadowWrite") for s in role[k]):
                raise Unavail
        self.cfg, self.idx = cfg, idx
        data = {}
        for sec in SECTIONS:
            try:
                names = sorted(os.listdir(r / sec))
            except OSError:
                raise Unavail from None
            if names != sorted(k + ".json" for k in idx[sec]):
                raise Unavail
            data[sec] = {}
            for k, want in idx[sec].items():
                body = self.raw(f"{sec}/{k}.json")
                if sha(body) != want:
                    raise Unavail
                data[sec][k] = parse(body)
        self.notes, self.pending, self.creds, self.tombs = (data[s] for s in SECTIONS)
        self.check(self.notes, self.pending, self.tombs)
        mark = self.mark()
        ordered = sorted(self.tombs.values(), key=lambda t: t["seq"])
        if mark["instance"] != cfg["instance"] or (not restoring and (mark["count"] > len(ordered) or
                                                                       (ordered[mark["count"] - 1]["id"] if mark["count"] else None) != mark["last"])):
            raise Unavail
        self.deletions = len(ordered)

    def index(self, name="index.json"):
        idx = shape(parse(self.raw(name)), INDEX)
        if idx["sha256"] != sha(canon({k: v for k, v in idx.items() if k != "sha256"})):
            raise Unavail
        for sec in SECTIONS:
            if not all(type(v) is str and HEX.fullmatch(v) and (ID.fullmatch(k) or sec == "creds" and HEX.fullmatch(k)) for k, v in idx[sec].items()):
                raise Unavail
        if not all(type(t) is str and re.fullmatch(r"((notes|pending)/[np]-[0-9a-f]{16}\.json|exports/[a-z][a-z0-9-]{0,31}\.json(\.tmp)?)@[0-9a-f]{64}", t) for t in idx["trash"]):
            raise Unavail
        return idx

    def check(self, notes, pending, tombs):
        """Every record: id as its file name, exact fields, a hash that matches its content, and sense."""
        cfg, live = self.cfg, self.cfg["mode"] == "live"
        for k, c in self.creds.items():
            if shape(c, CREDREC)["hash"] != k or c["kind"] not in ("role", "person") or not NAME.fullmatch(c["name"]) or \
                    (c["kind"] == "role" and c["name"] not in cfg["roles"]):
                raise Unavail
        for i, t in tombs.items():
            shape(t, TOMB)
            if t["id"] != i or not TIME.fullmatch(t["at"]) or i in notes or i in pending:
                raise Unavail
        if sorted(t["seq"] for t in tombs.values()) != list(range(1, len(tombs) + 1)):
            raise Unavail
        for i, n in {**notes, **pending}.items():
            isnote = i in notes
            shape(n, NOTE if isnote else PENDING)
            kind = ("replace" if n["supersedes"] else "add") if isnote else n["kind"]
            ok = n["id"] == i and i[0] == ("n" if isnote else "p") and SCOPE.fullmatch(n["scope"]) and n["scope"].startswith("shadow:") != live
            ok = ok and n["class"] in CLASSES and SOURCE.fullmatch(n["source"]) and n["author"] in cfg["roles"] and TIME.fullmatch(n["created"])
            ok = ok and kind in ("add", "replace", "delete") and n["sha256"] == digest(kind, n["scope"], n["text"], n["class"], n["source"], n["supersedes"])
            ok = ok and (n["supersedes"] is None or ID.fullmatch(n["supersedes"])) and (kind == "add") == (n["supersedes"] is None)
            if isnote:
                ok = ok and n["trust"] in ("verified", "unverified") and TIME.fullmatch(n["expires"]) and (n["last_verified"] is None or TIME.fullmatch(n["last_verified"]))
                ok = ok and n["trust"] == ("verified" if n["last_verified"] else "unverified") and NAME.fullmatch(n["approved_by"]) and bool(n["text"])
            if not ok:
                raise Unavail

    # ---- writing ----

    def sync(self, *paths):
        """Each folder that a file was made in, renamed into or removed from reaches the disk too, not only the file."""
        for folder in {Path(p).parent for p in paths}:
            fd = os.open(folder, os.O_RDONLY)
            try:
                os.fsync(fd)
            finally:
                os.close(fd)

    def put(self, path, data: bytes):
        fd = os.open(path, os.O_WRONLY | os.O_CREAT | os.O_TRUNC, 0o600)
        try:
            os.write(fd, data)
            os.fsync(fd)
        finally:
            os.close(fd)
        self.sync(path)

    def move(self, src, dst):
        os.replace(src, dst)
        self.sync(src, dst)

    def drop(self, path):
        os.remove(path)
        self.sync(path)

    def commit(self, adds: dict, removes: list, config=None, mark=None):
        """Write the new files and the new index as .tmp; raise the mark if tombstones are added; rename the index (the commit point), then the
        files. A restart finishes or discards the rest: after the mark has gone up it finishes, so a deletion is never one that a backup can undo."""
        for rel, data in adds.items():
            self.put(self.root / (rel + ".tmp"), data)
        idx = {k: (dict(v) if isinstance(v, dict) else v) for k, v in getattr(self, "idx", {}).items() if k != "sha256"} or \
            {"instance": "", "config": "", "notes": {}, "pending": {}, "creds": {}, "tombstones": {}, "trash": []}
        for rel, data in adds.items():
            sec, name = rel.split("/")
            idx[sec][name[:-5]] = sha(data)
        idx["trash"] = []  # the clean-up list of THIS commit: each file by name and digest, so that it can only ever remove the file it means
        for rel in removes:
            sec, name = rel.split("/")
            old = idx[sec].pop(name[:-5], None)
            if old and sec in ("notes", "pending"):
                idx["trash"].append(f"{rel}@{old}")
        if any(r.startswith("tombstones/") for r in adds):  # every export may hold the old text: they go in the same commit
            idx["trash"] += [f"exports/{n}@{sha((self.root / 'exports' / n).read_bytes())}" for n in sorted(os.listdir(self.root / "exports")) if EXPORT.fullmatch(n)]
        if config:
            idx["instance"], idx["config"] = config
        idx["sha256"] = sha(canon(idx))
        self.put(self.root / "index.json.tmp", canon(idx).encode())
        if mark:
            self.write_mark(*mark)
        self.move(self.root / "index.json.tmp", self.root / "index.json")
        for rel in adds:
            self.move(self.root / (rel + ".tmp"), self.root / rel)
        self.clear(idx["trash"])
        self.idx = self.retire(idx) if idx["trash"] else idx

    def clear(self, trash):
        """Remove what a commit made obsolete: a file that has the digest of the entry. A file of that name with other bytes is another file."""
        for entry in trash:
            rel, _, digest = entry.rpartition("@")
            f = self.root / rel
            if f.exists() and sha(f.read_bytes()) == digest:
                self.drop(f)

    def retire(self, idx):
        """Read back that each file is gone, then take the list out of the index, so that no later start replays it."""
        for entry in idx["trash"]:
            rel, _, digest = entry.rpartition("@")
            if (self.root / rel).exists() and sha((self.root / rel).read_bytes()) == digest:
                raise OSError("a file of the clean-up list is still there")
        idx = {k: v for k, v in idx.items() if k != "sha256"}
        idx["trash"] = []
        idx["sha256"] = sha(canon(idx))
        self.put(self.root / "index.json.tmp", canon(idx).encode())
        self.move(self.root / "index.json.tmp", self.root / "index.json")
        return idx

    def write_mark(self, count, last):
        tmp = Path(str(self.markpath) + ".tmp")
        self.put(tmp, canon({"instance": self.cfg["instance"], "count": count, "last": last}).encode())
        self.move(tmp, self.markpath)

    # ---- what a role may see ----

    def scopes(self, role, key):
        c = self.cfg["roles"][role]
        return set(c[key]) if self.cfg["mode"] == "live" else {"shadow:" + s for s in c["shadowWrite"]}

    def visible(self, role) -> dict:
        """The one place that decides what a role sees: its scopes, not expired, and drafts and reviews only if its own."""
        scopes, now = self.scopes(role, "read"), stamp(self.now())
        return {i: n for i, n in self.notes.items() if n["scope"] in scopes and n["expires"] > now and (n["class"] not in PRIVATE or n["author"] == role)}

    def seen(self, notes) -> list:
        keys = ("id", "scope", "text", "class", "source", "trust", "created", "last_verified", "supersedes", "expires", "sha256")
        return [{k: n[k] for k in keys} for n in sorted(notes, key=lambda n: (n["created"], n["id"]))]


# --------------------------------------------------------------------------
# The calls
# --------------------------------------------------------------------------

def tomb_files(st, ids, at):
    seq = st.deletions
    out = {}
    for i in ids:
        seq += 1
        out[f"tombstones/{i}.json"] = canon({"id": i, "at": at, "seq": seq}).encode()
    return out


def exports_gone(st) -> dict:
    """What a deletion says about the exports it removes."""
    return {"exportsRemoved": sum(n.endswith(".json") for n in os.listdir(st.root / "exports"))}


def erase(st, ids):
    """The apply step of every delete: a tombstone and no note, then the mark."""
    at, ids = stamp(st.now()), list(ids)

    def apply(extra_removes=()):
        st.commit(tomb_files(st, ids, at), [f"notes/{i}.json" for i in ids] + list(extra_removes), mark=(st.deletions + len(ids), ids[-1]))
    return apply


def role_call(st, role, call, a):
    cfg, vis = st.cfg["roles"][role], st.visible(role)
    if call == "read":
        n = vis.get(a["id"])
        return (Stop("ok", note=st.seen([n])[0]) if n else Stop("not_found")), None
    if call == "list":
        if "." not in a["scope"] or a["scope"] not in st.scopes(role, "read"):
            raise refuse("scope_denied")
        return Stop("ok", notes=st.seen([n for n in vis.values() if n["scope"] == a["scope"]])), None
    if call == "search":
        words = a["words"].lower().split()
        return Stop("ok", notes=st.seen([n for n in vis.values() if all(w in n["text"].lower() for w in words)])), None
    live, old, cls = st.cfg["mode"] == "live", a.get("supersedes"), None
    if call == "propose":
        scope, text, cls, source = a["scope"], a["text"], a["class"], a["source"]
        if not live and scope in cfg["write"]:
            raise refuse("shadow_mode")
        if scope not in (cfg["write"] if live else cfg["shadowWrite"]) or "." not in scope:
            raise refuse("scope_denied")
        scope = scope if live else "shadow:" + scope
        if cls not in CLASSES:
            raise refuse("blocked_class")
    else:
        old, text, scope, source = a["id"], a.get("text", ""), None, None
    if not 0 < len(text) + (call == "delete") <= 4000:
        raise Unavail
    if call != "delete" and EXHIBIT.search(text):
        raise refuse("blocked_class")
    if call != "delete" and blueprint.secret_findings({"text": text, "source": source or ""}):
        raise refuse("looks_like_secret")
    if call == "propose" and not SOURCE.fullmatch(source):
        raise refuse("no_source")
    if old is not None:
        t = vis.get(old)
        if not t or t["scope"] not in st.scopes(role, "write") or (call == "propose" and t["scope"] != scope):
            raise Stop("not_found")
        if call != "propose":
            scope, cls, source = t["scope"], t["class"], t["source"]
    kind = "delete" if call == "delete" else "add" if old is None else "replace"
    pid, now = "p-" + secrets.token_hex(8), stamp(st.now())
    h = digest(kind, scope, text, cls, source, old)
    rec = {"id": pid, "kind": kind, "scope": scope, "text": text, "class": cls, "source": source, "supersedes": old, "sha256": h, "author": role, "created": now}
    return Stop("pending", id=pid, sha256=h), lambda: st.commit({f"pending/{pid}.json": canon(rec).encode()}, [])


def person_call(st, person, call, a):
    if call == "pending":
        return Stop("ok", pending=[{k: p[k] for k in ("id", "kind", "scope", "text", "class", "source", "supersedes", "sha256", "author")}
                                    for p in sorted(st.pending.values(), key=lambda p: (p["created"], p["id"]))]), None
    if call == "approve":
        p = st.pending.get(a["id"])
        if not p:
            raise Stop("not_found")
        if a["sha256"] != p["sha256"]:
            raise refuse("hash_mismatch")
        now, checked = st.now(), a.get("checked")
        if checked is not None and not SOURCE.fullmatch(checked):
            raise refuse("no_source")
        gone = [f"pending/{p['id']}.json"]
        if p["supersedes"] and p["supersedes"] not in st.notes:
            raise Stop("not_found")
        if p["kind"] == "delete":
            drop = erase(st, [p["supersedes"]])
            return Stop("ok", **exports_gone(st)), lambda: drop(gone)
        nid = "n-" + secrets.token_hex(8)
        days = st.cfg["roles"][p["author"]]["retentionDays"]
        note = {"id": nid, "scope": p["scope"], "text": p["text"], "class": p["class"], "source": p["source"], "trust": "verified" if checked else "unverified",
                "created": stamp(now), "last_verified": stamp(now) if checked else None, "supersedes": p["supersedes"],
                "expires": stamp(now + datetime.timedelta(days=days)), "sha256": p["sha256"], "author": p["author"], "approved_by": person}

        def apply():
            adds = {f"notes/{nid}.json": canon(note).encode()}
            if p["supersedes"]:
                adds.update(tomb_files(st, [p["supersedes"]], stamp(now)))
            st.commit(adds, gone + ([f"notes/{p['supersedes']}.json"] if p["supersedes"] else []), mark=(st.deletions + 1, p["supersedes"]) if p["supersedes"] else None)
        return Stop("ok", id=nid, **(exports_gone(st) if p["supersedes"] else {})), apply
    if call == "reject":
        if a["id"] not in st.pending:
            raise Stop("not_found")
        return Stop("ok"), lambda: st.commit({}, [f"pending/{a['id']}.json"])
    if call == "delete":
        if a["id"] not in st.notes:
            raise Stop("not_found")
        return Stop("ok", **exports_gone(st)), erase(st, [a["id"]])
    if call == "sweep":
        now = stamp(st.now())
        ids = sorted(i for i, n in st.notes.items() if n["expires"] <= now)
        return Stop("ok", erased=len(ids), intervalHours=st.cfg["sweepHours"], **(exports_gone(st) if ids else {})), (erase(st, ids) if ids else None)
    if call == "export":
        if not NAME.fullmatch(a["name"]):
            raise Stop("unavailable")
        now = stamp(st.now())
        body = {"instance": st.cfg["instance"], "notes": [n for n in st.notes.values() if n["expires"] > now], "tombstones": sorted(st.tombs.values(), key=lambda t: t["seq"])}

        def apply():
            tmp = st.root / "exports" / (a["name"] + ".json.tmp")
            st.put(tmp, canon({**body, "sha256": sha(canon(body))}).encode())
            st.move(tmp, st.root / "exports" / (a["name"] + ".json"))
        return Stop("ok", notes=len(body["notes"]), tombstones=len(body["tombstones"])), apply
    return restore(st, a["path"])


def restore(st, path):
    """Replay every tombstone first, bring back notes only, and serve nothing until the history reaches the outside mark."""
    flag = st.root / "unproven"
    try:
        body = shape(parse(Path(path).read_bytes()), BUNDLE)
        if body["sha256"] != sha(canon({k: v for k, v in body.items() if k != "sha256"})) or body["instance"] != st.cfg["instance"]:
            raise Unavail
        tombs = {t["id"]: shape(t, TOMB) for t in body["tombstones"] if isinstance(t, dict) and "id" in t}
        if len(tombs) != len(body["tombstones"]) or any(st.tombs.get(i, t) != t for i, t in tombs.items()):
            raise Unavail
        merged, mark, now = {**tombs, **st.tombs}, st.mark(), stamp(st.now())
        order = sorted(merged.values(), key=lambda t: t["seq"])
        if [t["seq"] for t in order] != list(range(1, len(order) + 1)) or len(order) < mark["count"] or \
                (order[mark["count"] - 1]["id"] if mark["count"] else None) != mark["last"]:
            raise Unavail
        notes = {n["id"]: shape(n, NOTE) for n in body["notes"] if isinstance(n, dict) and "id" in n}
        if len(notes) != len(body["notes"]) or any(st.notes.get(i, n) != n for i, n in notes.items()):
            raise Unavail
        kept = {i: n for i, n in {**st.notes, **notes}.items() if i not in merged and n["expires"] > now}
        st.check(kept, {}, merged)
    except (Unavail, OSError, KeyError, TypeError):
        return Stop("unavailable"), lambda: st.put(flag, b"unproven\n")
    adds = {f"notes/{i}.json": canon(n).encode() for i, n in kept.items() if i not in st.notes}
    adds.update({f"tombstones/{i}.json": canon(t).encode() for i, t in merged.items() if i not in st.tombs})
    stale = [f"notes/{i}.json" for i in st.notes if i not in kept] + [f"pending/{i}.json" for i in st.pending]

    def apply():
        st.commit(adds, stale, mark=(len(order), order[-1]["id"] if order else None))
        if flag.exists():
            st.drop(flag)
    news = any(k.startswith("tombstones/") for k in adds)
    return Stop("ok", notes=sum(k.startswith("notes/") for k in adds), tombstones=len(order), **(exports_gone(st) if news else {})), apply


# --------------------------------------------------------------------------
# One request: decide, log, then change anything, then answer
# --------------------------------------------------------------------------

class Service:
    def __init__(self, kind, state: Path, mark: Path, now=None, credential=""):
        self.credential = credential
        self.kind, self.root, self.state = kind, state, State(state, mark, now or (lambda: datetime.datetime.now(datetime.timezone.utc).replace(tzinfo=None, microsecond=0)))

    def log(self, who, call, answer, arg):
        """One line before the answer. No note text and no search words, only a hash. Missing or cut-off log: no answer."""
        line = canon({"at": stamp(self.state.now()), "kind": self.kind, "who": who, "call": call, "status": answer["status"],
                      "reason": answer.get("reason"), "arg": arg}) + "\n"
        fd = os.open(self.root / "log.jsonl", os.O_RDWR | os.O_APPEND)
        try:
            size = os.fstat(fd).st_size
            if size and os.pread(fd, 1, size - 1) != b"\n":
                raise OSError("the log ends in a cut-off line")
            os.write(fd, line.encode())
            os.fsync(fd)
        finally:
            os.close(fd)

    def handle(self, line: bytes):
        """The answer, or None when it must be withheld."""
        call, args, arg = None, {}, sha(line)
        try:
            req = parse(line)
            if not isinstance(req, dict) or type(req.get("call")) is not str or req["call"] not in ARGS:
                raise Unavail
            call, args = req["call"], {k: v for k, v in req.items() if k != "call"}
            need, may = {a for a in ARGS[call] if a[0] != "?"}, {a.lstrip("?") for a in ARGS[call]}
            if not need <= set(args) <= may or not all(type(v) is str for v in args.values()):
                raise Unavail
            arg = sha(canon(req))
        except Unavail:
            call, args = None, {}
        try:
            fd = os.open(self.root / "lock", os.O_RDWR | os.O_CREAT, 0o600)
        except OSError:
            return None
        try:
            fcntl.flock(fd, fcntl.LOCK_EX)
            return self.decide(call, args, arg)
        finally:
            os.close(fd)

    def decide(self, call, args, arg):
        st, who, apply = self.state, None, None
        try:
            st.open(restoring=call == "restore" and self.kind == "person")
            hit = st.creds.get(sha(self.credential))
            who = hit["name"] if hit and hit["kind"] == self.kind else None
            if who is None and call is not None:
                raise refuse("no_credential")
            if call is None:
                raise Stop("unavailable")
            if call not in (ROLE_CALLS if self.kind == "role" else PERSON_CALLS):
                raise refuse("no_credential")
            if any(PROTECTED.search(v) for v in args.values()):
                raise refuse("blocked_class")
            answer, apply = (role_call if self.kind == "role" else person_call)(st, who, call, args)
            answer = answer.answer
        except Stop as stop:
            answer = stop.answer
        except (Unavail, OSError, RuntimeError):
            answer = {"status": "unavailable"}
        try:
            self.log(who, call, answer, arg)
            if apply:
                apply()
        except OSError:
            return None
        return answer


def serve(kind, args) -> int:
    state, mark = Path(args.state).resolve(), Path(args.mark).resolve()
    if not state.is_dir():
        print("shared memory: no such state folder (run init first)", file=sys.stderr)
        return 2
    now = (lambda: when(args.now)) if args.now else None
    return pump(Service(kind, state, mark, now, os.environ.get(CRED, "")), sys.stdin.buffer)


def pump(svc, lines, out=sys.stdout) -> int:
    for line in lines:
        if line.strip():
            answer = svc.handle(line)
            if answer is None:
                return 3  # the log or the lock failed: nothing is answered
            out.write(canon(answer) + "\n")
            out.flush()
    return 0


def init(args) -> int:
    state, mark = Path(args.state).resolve(), Path(args.mark).resolve()
    try:
        raw = Path(args.config).read_bytes()
        cfg = shape(parse(raw), CONFIG)
        for name, role in cfg["roles"].items():
            scopes = [s for k in ("read", "write", "shadowWrite") for s in shape(role, ROLE)[k]]
            if not NAME.fullmatch(name) or not (cfg["mode"] in ("live", "shadow", "test") and NAME.fullmatch(cfg["instance"])):
                raise Unavail
            if any(type(s) is not str or not SCOPE.fullmatch(s) or s.startswith("shadow:") or "." not in s or PROTECTED.search(s) for s in scopes) or \
                    not 1 <= role["retentionDays"] <= 3650 or (cfg["mode"] == "live" and role["shadowWrite"]):
                raise Unavail
        if not cfg["roles"] or state.exists() or mark.exists() or not all(NAME.fullmatch(p) for p in args.person):
            raise Unavail
    except (OSError, Unavail):
        print("shared memory: refusing: the config is not valid, a folder or the mark already exists, or a name is not allowed", file=sys.stderr)
        return 2
    os.makedirs(state)
    for sub in SECTIONS + ("exports",):
        os.mkdir(state / sub)
    st = State(state, mark, None)
    creds, shown = {}, {}
    for kind, name in [("role", r) for r in cfg["roles"]] + [("person", p) for p in args.person]:
        value = secrets.token_hex(32)
        h = sha(value)
        creds[f"creds/{h}.json"] = canon({"kind": kind, "name": name, "hash": h}).encode()
        shown[f"{kind}:{name}"] = value
    os.close(os.open(state / "log.jsonl", os.O_WRONLY | os.O_CREAT, 0o600))
    st.sync(state / "log.jsonl")
    st.put(state / "config.json", raw)
    st.commit(creds, [], config=(cfg["instance"], sha(raw)))
    st.cfg = cfg
    st.write_mark(0, None)
    print(json.dumps({"credentials": shown, "note": "shown once; only their SHA-256 is kept"}, indent=1))
    return 0


def main(argv=None) -> int:
    ap = argparse.ArgumentParser(description="Shared memory, a reference implementation. See the docstring.")
    sub = ap.add_subparsers(dest="mode", required=True)
    for name in ("init", "role", "person"):
        p = sub.add_parser(name)
        p.add_argument("--state", required=True)
        p.add_argument("--mark", required=True)
        if name == "init":
            p.add_argument("--config", required=True)
            p.add_argument("--person", action="append", default=[])
        else:
            p.add_argument("--now", help="a fixed time, for tests: 2030-01-01T00:00:00Z")
    args = ap.parse_args(sys.argv[1:] if argv is None else argv)
    state, mark = Path(args.state).resolve(), Path(args.mark).resolve()
    if args.mode == "init":
        mark.parent.mkdir(parents=True, exist_ok=True)
    if state.is_dir() or args.mode == "init":
        lock_down(state, mark)
    return init(args) if args.mode == "init" else serve(args.mode, args)


if __name__ == "__main__":
    sys.exit(main())
