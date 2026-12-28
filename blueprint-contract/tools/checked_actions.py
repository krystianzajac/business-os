#!/usr/bin/env python3
"""Checked actions, reference implementation of building-blocks/CHECKED_ACTIONS.md, for `test` mode only. Not run in a business.

Usage (standard library only, no network; one process per call, one JSON request on standard input, one JSON answer on standard output):
  checked_actions.py role   --config CONFIG.json --state FOLDER --as ROLE         request_action
  checked_actions.py person --config CONFIG.json --state FOLDER --as person://X   list_held, record_outcome
--now is for tests. Exit codes: 0 answered, 2 refused to start.

Every effect goes to the test connector (test_connector.py --operations), started for each send; nothing else is reachable. `shadow`
and `read-only` refuse with `mode_forbids`; `live` refuses to start, because no live connector exists here. A configuration that lists
a real system or a credential does not start.

A reference implementation, not an access control. It runs as one machine user over plain files: whoever can write the state folder,
the control records or the configuration can change what it does, and nothing here proves who a caller is. See the README, "Limits".
"""
from __future__ import annotations

import argparse
import contextlib
import datetime
import errno
import fcntl
import hashlib
import json
import os
import re
import secrets
import subprocess
import sys
import time
import unicodedata
from fractions import Fraction
from pathlib import Path
from zoneinfo import ZoneInfo

sys.path.insert(0, str(Path(__file__).resolve().parent))
import blueprint  # noqa: E402  (sibling module: its secret patterns)

CONNECTOR = Path(__file__).resolve().parent / "test_connector.py"
NAME = re.compile(r"[a-z][a-z0-9-]{0,31}")
ID = re.compile(r"[A-Za-z0-9][A-Za-z0-9._-]{0,63}")
CAP = re.compile(r"[a-z][a-z0-9-]{0,31}\.[a-z]{2,16}")
HEX = re.compile(r"[0-9a-f]{64}")
TIME = re.compile(r"\d{4}-\d\d-\d\dT\d\d:\d\d:\d\dZ")
GENESIS = "0" * 64
REQUEST = {"call", "run", "approval", "capability", "target", "payload"}
NONE = type(None)
TEXT, MAYBE = (str,), (str, NONE)
SHAPES = {  # what each stored record must look like on every read: a closed set of fields with these types, else it is damaged
    "approval": {"id": TEXT, "approver": TEXT, "prepared_by": TEXT, "action_hash": TEXT, "expiry": TEXT, "limits_revision": (int, str), "policy_epoch": (int,),
                 "mandate": MAYBE, "withdrawn": (bool,), "baselines": (dict,), "draft_sha256": MAYBE, "review_id": MAYBE, "review_sha256": MAYBE,
                 "person_checked": (dict,), "duty": TEXT, "cited_list": TEXT, "records": (dict,)},
    "claim": {"key": TEXT, "operation": TEXT, "approval": TEXT, "action_hash": TEXT, "intent": TEXT, "attempt": (int,), "target": TEXT, "payload_hash": TEXT,
              "capability": TEXT, "role": TEXT, "run": TEXT, "call": TEXT, "at": TEXT, "amount": (int, str), "count": (int,), "currency": TEXT, "route": TEXT},
    "outcome": {"outcome": TEXT, "by": TEXT, "at": TEXT, "reference": MAYBE, "evidence": TEXT},
    "marker": {"operation": TEXT, "at": TEXT},
    "receipt": {"kind": TEXT, "call": TEXT, "operation": MAYBE, "role": TEXT, "run": MAYBE, "mode": TEXT, "capability": MAYBE, "target": MAYBE,
                "action_hash": MAYBE, "approver": MAYBE, "sources": (dict,), "limits_revision": (int, str, NONE), "epoch": (int, NONE), "decision": TEXT,
                "reason": MAYBE, "outcome": MAYBE, "reference": MAYBE, "evidence": MAYBE, "seq": (int,), "id": TEXT, "prev": TEXT, "time": TEXT, "hash": TEXT},
}
SHAPE = {"stop": {"revision", "stopped"}, "revocations": {"revision", "revoked"}, "policy-epoch": {"epoch"}, "limits": {"revision", "caps"}}
PERSON_CALLS = {"list_held", "record_outcome"}
OLD_SCHEMES = {"test", "person", "identity"}
SAME_ACTION = ("action_hash", "expiry", "limits_revision", "policy_epoch", "baselines", "draft_sha256", "review_id", "review_sha256", "prepared_by", "person_checked", "cited_list", "records")
HOOKS = False  # test hooks (below) are honoured in test mode only


class Stop(Exception):
    """A decision taken before anything is sent."""

    def __init__(self, status, reason=None, **detail):
        super().__init__(status)
        self.status, self.reason, self.detail = status, reason, detail


class Unreadable(Exception):
    pass


class Broken(Exception):
    """The receipt chain does not verify."""


class Unclear(Exception):
    """The connector did not give a clear answer."""


def canon(x) -> str:
    return json.dumps(x, sort_keys=True, separators=(",", ":"), ensure_ascii=True, allow_nan=False)


def sha(text: str) -> str:
    return hashlib.sha256(text.encode("utf-8")).hexdigest()


def action_hash(capability, target, payload_digest, route, limits_revision, epoch, expiry) -> str:
    return sha(canon({"capability": capability, "target": target, "payload": payload_digest, "route": route,
                      "limits": limits_revision, "epoch": epoch, "expiry": expiry}))


def payload_digest(payload) -> str:
    return sha(canon(payload))


def strict(raw: bytes, fractions=False):
    """One reading only: UTF-8, no key twice, no number with a fraction or exponent, no NaN, and every string encodable."""
    def pairs(items):
        keys = [k for k, _ in items]
        if len(keys) != len(set(keys)):
            raise ValueError("a key twice")
        return dict(items)

    def refuse(_):
        raise ValueError("a number that is not an integer")
    doc = json.loads(raw.decode("utf-8"), object_pairs_hook=pairs, parse_float=float if fractions else refuse, parse_constant=refuse)

    def walk(x):
        if isinstance(x, str):
            x.encode("utf-8")
        elif isinstance(x, list):
            for v in x:
                walk(v)
        elif isinstance(x, dict):
            for k, v in x.items():
                walk(k)
                walk(v)
    walk(doc)
    return doc


def same_name(a, b) -> bool:
    """One person or role under two spellings (`person://ann`, `person://example/ann`, `ann`) is one name: the last part, without case."""
    last = lambda x: str(x).lower().rsplit("/", 1)[-1]
    return last(a) == last(b)


def duty_names(x):
    """A route's `duty`: one name, or a list of different names (each needs its own approval). The list of names, or None if it is neither."""
    names = [x] if isinstance(x, str) else x
    if isinstance(names, list) and names and all(isinstance(n, str) and NAME.fullmatch(n) for n in names) and len(set(names)) == len(names):
        return names
    return None


def people_problem(cfg, route, approver, prepared_by, role, duty=None):
    """Why this approver and preparer are not allowed for the route (for one of its duties), or None. The names come from the rendered configuration only."""
    duty = duty or route["_duties"][0]
    if not isinstance(approver, str) or approver not in cfg["_holders"].get(duty, ()):
        return f"the approver does not hold the duty {duty} in the rendered configuration"
    if not isinstance(prepared_by, str) or not any(same_name(prepared_by, k) for k in cfg["_known"]):
        return "prepared_by is neither a role nor a person of the rendered configuration"
    if same_name(approver, prepared_by) or same_name(approver, role):
        return "the approver is the preparer or the caller, under one spelling or another"
    return None


def internal_reference_keys() -> set:
    """The field names that the contract's own schemas give the reference forms (ref, personRef, mandateRef): `budget://...` and the like are the
    contract's, not a real system. secretRef is left out on purpose: a credential is refused wherever it appears."""
    keys, folder = set(), Path(__file__).resolve().parent.parent / "schema"
    forms = tuple(f"#/$defs/{n}" for n in ("ref", "personRef", "mandateRef"))

    def walk(node):
        if isinstance(node, dict):
            for name, spec in (node.get("properties") or {}).items():
                if isinstance(spec, dict) and str(spec.get("$ref", "")).endswith(forms):
                    keys.add(name)
            for v in node.values():
                walk(v)
        elif isinstance(node, list):
            for v in node:
                walk(v)
    for f in sorted(folder.glob("*.schema.json")):
        walk(json.loads(f.read_text(encoding="utf-8")))
    return keys


# The schemes that the contract, its examples and the shipped Blueprints use for what is held elsewhere, and none of which reaches a network. The
# schema's `ref` pattern allows any scheme (https://bank.example/x too), so a value is dropped from the scan only if its scheme is on this list.
INTERNAL_SCHEMES = {"budget", "identity", "person", "mandate", "registry", "system", "test"}


def without_references(doc, keys):
    """The document without the values of reference fields whose scheme is an internal one; any other value stays and is scanned."""
    def internal(v):
        return isinstance(v, str) and re.match(r"([A-Za-z][A-Za-z0-9+.-]*):\/\/", v) is not None and v.split("://", 1)[0] in INTERNAL_SCHEMES
    if isinstance(doc, dict):
        return {k: without_references(v, keys) for k, v in doc.items() if not (k in keys and internal(v))}
    if isinstance(doc, list):
        return [without_references(v, keys) for v in doc]
    return doc


def whole(x) -> bool:
    """A JSON integer of zero or more, never a boolean: the one rule for a configured cap and for a requested amount or count."""
    return isinstance(x, int) and not isinstance(x, bool) and x >= 0


AMOUNT = re.compile(r"-?(0|[1-9][0-9]{0,15})(\.[0-9]{1,12})?", re.ASCII)  # 16 digits before the point, as a whole amount had before decimals existed


def amount_of(x):
    """An amount as an exact Fraction, or None: the one strict spelling is text with an optional minus, no plus, no leading zero, no exponent or space, a point and digits, and never `-0`;
    or a whole JSON integer of zero or more, as records written before amounts had decimals hold it. Nothing is ever a float, and the spelling is kept as it is written."""
    if whole(x):
        return Fraction(x)
    if isinstance(x, str) and AMOUNT.fullmatch(x):
        return None if x.startswith("-") and Fraction(x) == 0 else Fraction(x)
    return None


def measure(kind, value, caps):
    """(the size of a number, the cap, the decimals, the problems), one rule for the approval form and for the service. A count is a whole number. An amount is counted by its SIZE, its value
    without the sign: a credit never frees room for a payment. The limits record states how many decimals an amount may have (`decimals`, 0 to 12); without it an amount is a whole number
    of zero or more, as before. An amount with more places than that is refused, never rounded."""
    caps = caps if isinstance(caps, dict) else {}
    if kind == "count":
        cap = caps.get("max_count")
        return value, cap, 0, ([] if whole(value) and whole(cap) else ["a limit on the count applies: the value and the cap must both be whole numbers of zero or more"])
    decimals = caps.get("decimals", 0)
    problems = []
    if not (isinstance(decimals, int) and not isinstance(decimals, bool) and 0 <= decimals <= 12):
        decimals, problems = 0, ["the limits record's decimals is not a whole number from 0 to 12"]
    places = lambda x: len(x.split(".", 1)[1]) if isinstance(x, str) and "." in x else 0  # noqa: E731
    cap_given = caps.get("max_amount")
    v, cap = amount_of(value), (amount_of(cap_given) if "decimals" in caps else Fraction(cap_given) if whole(cap_given) else None)  # without decimals the cap is a JSON integer, as before
    if v is None or places(value) > decimals or (v < 0 and "decimals" not in caps):
        problems.append(f"the amount is not in the spelling that the limits record allows ({decimals} decimal places{'' if 'decimals' in caps else ', no sign'}, never rounded)")
    if cap is None or cap < 0 or places(caps.get("max_amount")) > decimals:
        problems.append("the limits record holds no cap max_amount of zero or more with at most its decimals")
    return (abs(v) if v is not None else None), cap, decimals, problems


def money(x, decimals):
    """The text of an exact amount with this many decimals, written with integers only. An amount that does not fit the places is an error, never another number."""
    n = x * 10 ** decimals
    if n.denominator != 1:
        raise ValueError("the amount has more decimals than the places asked for")
    whole_part, frac = divmod(abs(n.numerator), 10 ** decimals)
    return ("-" if n < 0 else "") + str(whole_part) + (f".{frac:0{decimals}d}" if decimals else "")


OPTIONAL = {"claim": {"amount", "count", "currency", "route"}, "approval": {"person_checked", "duty", "cited_list", "records"}}  # absent in an approval for a route that names no person's check, only one duty, no cited list


PERIODS = ("day", "month")


def total_of(caps):
    """(the running total that a limits record states for a route, the problems). The record's `total` is `{"cap", "period", "timezone"}`: the most that the sizes of the route's amounts
    may add up to in one period, `day` or `month`, of the calendar of that time zone, in the record's `currency`. The cap is read like `max_amount`, with the same decimals. None for the
    total when the record states none; a total that is stated but cannot be used is a problem, never a total that is not there."""
    caps = caps if isinstance(caps, dict) else {}
    if "total" not in caps:
        return None, []
    total, bad = caps["total"], []
    if not (isinstance(total, dict) and set(total) == {"cap", "period", "timezone"}):
        return None, ["the limits record's total is not exactly a cap, a period and a timezone"]
    _, cap, decimals, wrong = measure("amount", "0", {**caps, "max_amount": total["cap"]})
    bad += ["the total's cap is not an amount of zero or more with at most the limits record's decimals"] if wrong else []
    if total["period"] not in PERIODS:
        bad.append("the total's period is neither day nor month")
    zone = None
    try:
        zone = ZoneInfo(total["timezone"])
    except (ValueError, TypeError, OSError, KeyError):  # a name that is not a time zone, or a host without the database: no total, so nothing is allowed
        bad.append("the total's timezone is not known on this host")
    currency = caps.get("currency")
    if not (isinstance(currency, str) and currency.strip()):
        bad.append("a total needs the limits record's currency, as text")
    return (None if bad else {"cap": cap, "period": total["period"], "timezone": total["timezone"], "zone": zone, "currency": currency, "decimals": decimals}), bad


def period_of(at, spec):
    """The calendar day or month, in the total's own time zone, that a moment (UTC text) falls in. A local hour that exists twice is one hour of one day."""
    local = datetime.datetime.strptime(at, "%Y-%m-%dT%H:%M:%SZ").replace(tzinfo=datetime.timezone.utc).astimezone(spec["zone"])
    return (local.year, local.month) + ((local.day,) if spec["period"] == "day" else ())


def places_of(x) -> int:
    """How many decimals an exact amount needs."""
    places = 0
    while (x * 10 ** places).denominator != 1:
        places += 1
    return places


def total_figures(spec, used, size):
    """The four figures of a total as text, used, this action, the cap and what is left afterwards, all with the same number of decimals: the record's, or more where a figure needs more.
    The form and the service both show them, so that used plus this action plus what is left is the cap in what is read."""
    left = spec["cap"] - used - size
    places = max(spec["decimals"], *(places_of(v) for v in (used, size, spec["cap"], left)))
    return tuple(money(v, places) for v in (used, size, spec["cap"], left))


def route_total(cfg_routes, spec, now, route, items):
    """(the sum of the sizes of the amounts that count against the route in the period of `now`, the problems): the one function of the form and of the service. `items` are
    (label, claim, state): every claim, and a function that gives its state by `claim_state` (a claim counts unless it is `not_applied`). A claim counts for the route if it was written
    with this route, or the configuration now maps its capability to it (a claim of two routes by these rules counts in both). A claim of the period that counts, holds an amount, and has
    no route the configuration knows and a capability it maps nowhere is a problem, as is one without an amount or in another currency, or from after the clock."""
    used, bad, here, known = Fraction(0), [], period_of(now, spec), {r["route"] for r in cfg_routes.values()}
    for label, claim, state in items:
        own, mapped = claim.get("route"), (cfg_routes.get(claim["capability"]) or {}).get("route")
        if route not in (own, mapped) and not (own not in known and mapped is None):
            continue  # another route's claim: nothing to read or add
        try:
            if state() == "not_applied":
                continue
        except (Unreadable, Broken):
            bad.append(f"the records of {label} do not agree")
            continue
        at = claim["at"]
        if not (isinstance(at, str) and TIME.fullmatch(at)):
            bad.append(f"{label} has no readable time")
        elif at > now:
            bad.append(f"{label} is later than the clock, which went backwards")
        elif period_of(at, spec) == here:
            size = amount_of(claim.get("amount"))
            if route in (own, mapped):
                if size is None:
                    bad.append(f"{label} holds no amount")
                elif claim.get("currency") != spec["currency"]:
                    bad.append(f"{label} is not in the currency of the limits record now")
                else:
                    used += abs(size)
            elif size is not None:
                bad.append(f"{label} is of a route that the configuration no longer knows, and its capability is mapped nowhere")
    return used, bad


def attempt_names(entries, outcomes: Path) -> set:
    """The attempts that the receipts and the outcomes name. The history is whole only if every one of them has a claim."""
    return {e["operation"] for e in entries if e["operation"] is not None} | {p.stem for p in outcomes.iterdir() if not p.name.startswith(".")}


def revision_of(doc):
    """The revision of a business source. An ordinary record has its own `revision`, whatever other fields it has (a field called `members` among them). A computed set
    says so: `"kind": "set"` and `members`, each an ID and a revision, and the program forms the set's revision from them, so that a changed, added or removed member moves
    it, in whatever order they stand, and nobody types it. A set with a typed revision, or without members, is a mixed or damaged form and is refused. Only business sources
    are read this way: a control record (stop, revocations, policy epoch, limits, approvals) is never a set."""
    if not isinstance(doc, dict):
        raise Unreadable("a source")
    if doc.get("kind") != "set":
        return doc.get("revision")
    members = doc.get("members")
    if set(doc) != {"kind", "members"} or not (isinstance(members, list) and all(isinstance(m, dict) and set(m) == {"id", "revision"} and isinstance(m["id"], str)
                                                                                    and revision_value(m["revision"]) for m in members)
                                              and len({m["id"] for m in members}) == len(members)):
        raise Unreadable("a set")
    return sha(canon(sorted(({"id": m["id"], "revision": m["revision"]} for m in members), key=lambda m: m["id"])))


def revision_value(v) -> bool:
    """A revision is text or a whole number, as the source file gives it: never a boolean, a list or a fraction."""
    return isinstance(v, (str, int)) and not isinstance(v, bool)


def shaped(doc, name) -> bool:
    spec = SHAPES[name]
    optional = OPTIONAL.get(name, set())
    if not (isinstance(doc, dict) and set(spec) - optional <= set(doc) <= set(spec)):
        return False
    if not all(isinstance(doc[k], t) and (not isinstance(doc[k], bool) or bool in t) for k, t in spec.items() if k in doc):
        return False
    # the revisions that an approval records (the sources' own values) are text or whole numbers, so a damaged one is a damaged approval
    if name == "claim" and "amount" in doc and amount_of(doc["amount"]) is None:  # an amount that a claim holds is read by the one rule: older integers stay readable, anything else is damage
        return False
    return name != "approval" or (all(revision_value(v) for k in ("baselines", "person_checked") for v in doc.get(k, {}).values())
                                  and all(isinstance(k, str) and isinstance(v, str) for k, v in doc.get("records", {}).items()))


def load(path: Path, digest=False, shape=None, fractions=False):
    """A JSON object from a file that is not a link (with digest=True also the SHA-256 of its bytes). Anything damaged, missing or odd is Unreadable."""
    try:
        fd = os.open(path, os.O_RDONLY | os.O_NOFOLLOW)
        with os.fdopen(fd, "rb") as f:
            raw = f.read()
        doc = strict(raw, fractions)
    except (OSError, ValueError, UnicodeError, RecursionError):
        raise Unreadable(path.name) from None
    if not isinstance(doc, dict) or (shape and not shaped(doc, shape)):
        raise Unreadable(path.name)
    return (doc, hashlib.sha256(raw).hexdigest()) if digest else doc


CITES = re.compile(r"^Sources cited \((\d+)\): (.*\S)[ \t]*$", re.M)
LIST_ID = re.compile(r"cited-[a-z0-9-]{1,24}")
LIST_FIELDS = {"revision", "item", "draft", "draft_sha256", "count", "entries", "person_checks", "person_record"}
ENTRY_FIELDS = {"name", "origin", "read", "revision", "person_checks", "person_record"}
READS = ("own access", "exhibit")


def item_record_ok(slot, record_id) -> bool:
    """An item record is named by the approval: for the slot `figures` it is `figures`, or `figures-` and a name (a record for one item), and no other record."""
    return isinstance(slot, str) and isinstance(record_id, str) and NAME.fullmatch(slot) is not None and re.fullmatch(rf"{re.escape(slot)}(-[a-z0-9-]{{1,24}})?", record_id) is not None


def item_record_problem(slot, record_id, doc, capability, draft_sha256):
    """What is wrong with the record that stands in a slot for this item: None if it is right. A figures sheet goes through the one check of `figures.py` (Unreadable if it is damaged
    or was edited), and is for this route's act; every record of a slot is for this very draft."""
    if slot == "figures":
        sys.path.insert(0, str(Path(__file__).resolve().parent))
        import figures  # noqa: PLC0415  imported when needed: figures.py itself imports this module
        try:
            figures.check_sheet(doc, record_id)
        except figures.Unreadable:
            raise Unreadable(record_id) from None
        if doc["capability"] != capability:
            return f"the record {record_id} was made for another route ({doc['capability']})"
    if doc.get("draft_sha256") != draft_sha256:
        return f"the record {record_id} was made for another draft"
    return None


def cited_names(content):
    """The sources that a draft names on its one line `Sources cited (N): NAME, NAME` (`none` for N = 0): a list of names, once each, N of them (a name that is no
    record's is found when the names are compared with the list's entries). None if the draft has not exactly one such line, or the line is not well formed. A source cited only in the draft's prose is not found here: that is the reviewer's check."""
    lines = CITES.findall(content) if isinstance(content, str) else []
    if len(lines) != 1:
        return None
    number, rest = lines[0]
    names = [] if rest == "none" else rest.split(", ")
    if any(n.startswith("cited-") for n in names) or len(set(names)) != len(names) or int(number) != len(names):
        return None
    return names


def cited_revision(item, draft_sha256, entries, person_checks=None, person_record=None) -> str:
    """The revision of a list of cited sources: formed by a program from the item, the draft's fingerprint and each entry (name, origin, reading, person's part and revision), never calculated by an agent."""
    return sha(canon({"item": item, "draft_sha256": draft_sha256, "entries": sorted(entries, key=lambda e: e["name"]), "person_checks": person_checks, "person_record": person_record}))


def line_text(x) -> bool:
    return isinstance(x, str) and bool(x.strip()) and x == x.strip() and "|" not in x and "<<" not in x and not any(unicodedata.category(c)[0] == "C" for c in x)


def cited_list(control: Path, list_id) -> dict:
    """A list of the sources that a draft cites, as the carrier's program made it (`sources/ID.json`), read now together with every entry's own record. The list must
    be whole and its stored revision must be the one its recorded entries give. Returns the list, the revision it has now (which moves with any entry), the entries'
    revisions and digests now, and the entries that have moved since the list was made. Unreadable, naming the record, if anything is missing or damaged."""
    if not isinstance(list_id, str) or not LIST_ID.fullmatch(list_id):
        raise Unreadable(str(list_id)[:40])
    doc, digest = load(control / "sources" / f"{list_id}.json", True, fractions=True)
    entries = doc.get("entries")
    ok = (set(doc) == LIST_FIELDS and isinstance(entries, list) and isinstance(doc["count"], int) and not isinstance(doc["count"], bool) and doc["count"] == len(entries)
          and isinstance(doc["revision"], str) and HEX.fullmatch(doc["revision"]) and isinstance(doc["draft_sha256"], str) and HEX.fullmatch(doc["draft_sha256"])
          and line_text(doc["item"]) and line_text(doc["draft"]) and (doc["person_checks"] is None or line_text(doc["person_checks"])) and (doc["person_record"] is None or (isinstance(doc["person_record"], str) and NAME.fullmatch(doc["person_record"])))
          and all(isinstance(e, dict) and set(e) == ENTRY_FIELDS and isinstance(e["name"], str) and NAME.fullmatch(e["name"]) and not e["name"].startswith("cited-")
                  and line_text(e["origin"]) and e["read"] in READS and isinstance(e["revision"], (int, str)) and not isinstance(e["revision"], bool)
                  and (e["person_checks"] is None or line_text(e["person_checks"]))
                  and (e["person_record"] is None or (isinstance(e["person_record"], str) and NAME.fullmatch(e["person_record"]))) for e in entries)
          and len({e["name"] for e in entries}) == len(entries))
    if not ok or doc["revision"] != cited_revision(doc["item"], doc["draft_sha256"], entries, doc["person_checks"], doc["person_record"]):
        raise Unreadable(f"{list_id}.json")
    fresh, digests = {}, {}
    for e in entries:
        own, digests[e["name"]] = load(control / "sources" / f"{e['name']}.json", True, fractions=True)
        fresh[e["name"]] = revision_of(own)
        if not revision_value(fresh[e["name"]]):
            raise Unreadable(f"{e['name']}.json")
    revision = cited_revision(doc["item"], doc["draft_sha256"], [{**e, "revision": fresh[e["name"]]} for e in entries], doc["person_checks"], doc["person_record"])
    seen = None  # the record that the person looks at, where the sheet names one: its own revision, never the list's
    if doc["person_record"]:
        record, record_digest = load(control / "sources" / f"{doc['person_record']}.json", True, fractions=True)
        seen = (revision_of(record), record_digest)
        if not revision_value(seen[0]):
            raise Unreadable(f"{doc['person_record']}.json")
    return {"doc": doc, "digest": digest, "revision": revision, "fresh": fresh, "digests": digests, "person_seen": seen,
            "moved": [e["name"] for e in entries if fresh[e["name"]] != e["revision"]]}


def fsync_dir(path: Path):
    fd = os.open(path, os.O_RDONLY)
    try:
        os.fsync(fd)
    finally:
        os.close(fd)


def create(path: Path, data: dict):
    """Whole or not at all, and only once: written beside under another name, synced, linked into place (which fails if the name is
    taken), then the folder is synced. A half-written file is never at the name. FileExistsError if there is one already."""
    tmp = path.with_name(f".{path.name}.{os.getpid()}.tmp")
    fd = os.open(tmp, os.O_WRONLY | os.O_CREAT | os.O_EXCL | os.O_NOFOLLOW, 0o600)
    try:
        with os.fdopen(fd, "wb") as f:
            f.write((canon(data) + "\n").encode("ascii"))
            f.flush()
            os.fsync(f.fileno())
        os.link(tmp, path)
    finally:
        with contextlib.suppress(OSError):
            os.unlink(tmp)
    fsync_dir(path.parent)


def hook(state: Path, point: str):
    """CHECKED_ACTIONS_AT=point[:seconds or @time]: stop here, so that a test can kill the process or change a record meanwhile."""
    if HOOKS and os.environ.get("CHECKED_ACTIONS_RAISE") == point:  # an error nobody expected, at this point (a test)
        raise RuntimeError("injected")
    at = os.environ.get("CHECKED_ACTIONS_AT", "") if HOOKS else ""
    if at.split(":")[0] == point:
        (state / f"reached-{point}").write_text("x")
        wait = at.partition(":")[2]  # seconds, or @<time> to wake at one moment, so that many processes can be released together
        time.sleep(max(0.0, float(wait[1:]) - time.time()) if wait.startswith("@") else float(wait or 3600))


def full_disk(what: str, n: int = 0):
    """CHECKED_ACTIONS_FAIL=claim, or append:N (the N-th receipt written by this process): that write fails, as on a full disk."""
    if HOOKS and os.environ.get("CHECKED_ACTIONS_FAIL") in (what, f"{what}:{n}"):
        raise OSError(errno.ENOSPC, "no space left on device")


def refuse_start(why):
    print(f"checked actions: refusing to start: {why}", file=sys.stderr)
    sys.exit(2)


class Chain:
    """receipts.jsonl: one line per receipt, each holding the hash of the one before and its own."""

    def __init__(self, folder: Path):
        self.path, self.lock, self.written = folder / "receipts.jsonl", folder / "receipts.lock", 0

    def entries(self) -> list:
        try:
            with os.fdopen(os.open(self.path, os.O_RDONLY | os.O_NOFOLLOW), "rb") as f:
                lines = f.read().decode("utf-8").splitlines(True)
        except FileNotFoundError:
            lines = []
        except (OSError, UnicodeError):
            raise Broken("unreadable") from None
        out, prev = [], GENESIS
        for n, line in enumerate(lines, 1):
            try:
                e = strict(line.encode("utf-8"))
            except (ValueError, RecursionError):
                raise Broken(f"line {n} is not readable (half written?)") from None
            if not shaped(e, "receipt"):
                raise Broken(f"line {n} is not a receipt")
            body = {k: v for k, v in e.items() if k != "hash"}
            if not line.endswith("\n") or e.get("seq") != n or e.get("prev") != prev or e.get("hash") != sha(canon(body)):
                raise Broken(f"line {n} was changed, or one before it was removed")
            out.append(e)
            prev = e["hash"]
        return out

    def append(self, entry: dict, now: str) -> dict:
        self.written += 1
        full_disk("append", self.written)
        fd = os.open(self.lock, os.O_RDWR | os.O_CREAT | os.O_NOFOLLOW, 0o600)
        try:
            fcntl.flock(fd, fcntl.LOCK_EX)
            done = self.entries()
            e = {**entry, "seq": len(done) + 1, "id": f"r-{len(done) + 1:06d}", "prev": done[-1]["hash"] if done else GENESIS,
                 "time": max(now, done[-1]["time"]) if done else now}
            e["hash"] = sha(canon(e))
            line = (canon(e) + "\n").encode("ascii")
            out = os.open(self.path, os.O_WRONLY | os.O_CREAT | os.O_APPEND | os.O_NOFOLLOW, 0o600)
            try:
                size = os.fstat(out).st_size
                try:
                    if HOOKS and os.environ.get("CHECKED_ACTIONS_FAIL") == f"half:{self.written}":  # a write that fails half way
                        os.write(out, line[:len(line) // 2])
                        raise OSError(errno.ENOSPC, "no space left on device")
                    while line:
                        line = line[os.write(out, line):]
                    os.fsync(out)
                except OSError:  # cut the file back to what it was, so that no half line stops the service; if that fails too, it stays stopped
                    with contextlib.suppress(OSError):
                        os.ftruncate(out, size)
                        os.fsync(out)
                    raise
            finally:
                os.close(out)
            fsync_dir(self.path.parent)
            return e
        finally:
            os.close(fd)


class Service:
    def __init__(self, cfg: dict, state: Path, now=None):
        self.cfg, self.state, self.fixed, self.mode = cfg, state, now, cfg["mode"]
        self.control, self.conn = Path(cfg["control"]), cfg["connector"]
        self.claims, self.outcomes, self.locks, self.sending = (state / x for x in ("claims", "outcomes", "locks", "sending"))
        self.chain = Chain(state)
        self.entries = None  # the receipts, read when a claim's state is needed

    # ---- small things ----
    late = False  # set once the claim's lock is held: a test may let the clock move on from there

    def now(self) -> str:
        if HOOKS and self.late and os.environ.get("CHECKED_ACTIONS_CLOCK_LATER"):  # a test: the clock has passed on while the process waited for its locks
            return os.environ["CHECKED_ACTIONS_CLOCK_LATER"]
        return self.fixed or datetime.datetime.now(datetime.timezone.utc).strftime("%Y-%m-%dT%H:%M:%SZ")

    @contextlib.contextmanager
    def lock(self, name, wait=True):
        """flock on a file of its own; the system frees it when the process dies. wait=False gives up after a minute (Busy)."""
        fd = os.open(self.locks / name, os.O_RDWR | os.O_CREAT | os.O_NOFOLLOW, 0o600)
        try:
            end = time.monotonic() + 60
            while True:
                try:
                    fcntl.flock(fd, fcntl.LOCK_EX | fcntl.LOCK_NB)
                    break
                except BlockingIOError:
                    if not wait or time.monotonic() > end:
                        raise
                    time.sleep(0.02)
            yield
        finally:
            os.close(fd)

    def entry(self, c, kind, decision, reason=None, outcome=None, reference=None, evidence=None) -> dict:
        return {"kind": kind, "call": c["call"], "operation": c.get("key"), "role": c["who"], "run": c["run"], "mode": self.mode,
                "capability": c["capability"], "target": c["target"], "action_hash": c.get("hash"), "approver": c.get("approver"),
                "sources": c.get("sources", {}), "limits_revision": c.get("limits_revision"), "epoch": c.get("epoch"),
                "decision": decision, "reason": reason, "outcome": outcome, "reference": reference, "evidence": evidence}

    def finish(self, c, status, reason=None, outcome=None, reference=None, evidence=None, **more) -> dict:
        """The call's one receipt, then the answer. A receipt that cannot be written is never claimed. Its evidence has one of two forms: null,
        or text (what a connector or a person said; for a refusal, the detail as canonical JSON text)."""
        if isinstance(evidence, (dict, list)):
            evidence = canon(evidence)
        try:
            r = self.chain.append(self.entry(c, "receipt", status, reason, outcome, reference, evidence), self.now())
        except (OSError, Broken):
            return self.lost(c) if c.get("sent") else {"status": "held" if status == "held" else "refused", "reason": "receipt_failed", "receipt": None, "operation": c.get("key")}
        return {"status": status, "reason": reason, "receipt": r["id"], "operation": c.get("key"), "reference": reference, **more}

    def lost(self, c) -> dict:
        """The send was made and its receipt cannot be written: held. The alarm is only a local signal (a line on standard error and a flag in
        the answer): that it reaches a person is not verified here, and nothing acknowledges it. The marker written before the send stays, and
        while its process is gone and nobody has recorded the outcome, nothing else is sent."""
        print(f"ALARM: the receipt for operation {c['key']} could not be written after the send; it is held; nothing more is sent until "
              "a person records its outcome", file=sys.stderr, flush=True)
        return {"status": "held", "reason": "receipt_failed", "receipt": None, "operation": c["key"], "alarm": True}

    def locked(self, key) -> bool:
        """A send (not this one) whose process is gone and whose outcome no person has recorded. The sender holds its key lock until it is done."""
        for p in self.sending.iterdir():
            if p.suffix != ".json" or p.stem == key or self.outcome(p.stem):
                continue
            try:
                load(p, shape="marker")
            except Unreadable:
                return True  # a marker that cannot be read cannot be told from a dead one: it stops the sending
            try:
                with self.lock(f"k-{p.stem}", wait=False):
                    return True
            except BlockingIOError:
                continue
        return False

    def outcome(self, key):
        """The recorded outcome of a claim, or None: a record that is missing or damaged closes nothing."""
        try:
            o = load(self.outcomes / f"{key}.json", shape="outcome")
        except Unreadable:
            return None
        return o if o["outcome"] in ("applied", "not_applied") else None

    def recover(self):
        """After a restart: a claim whose call left no receipt (the process died) gets one now, `held`. Never resumed."""
        hook(self.state, "recover-seen")
        for p in sorted(self.claims.iterdir()):
            try:
                claim = load(p, shape="claim")
            except Unreadable:
                continue
            key = claim["key"]
            try:
                with self.lock(f"k-{key}", wait=False):  # not busy: no live process is working on it
                    if any(e["call"] == claim["call"] and e["kind"] == "receipt" for e in self.chain.entries()):  # read now, under the lock
                        continue
                    c = {"call": claim["call"], "who": claim["role"], "run": claim["run"], "capability": claim["capability"], "target": claim["target"],
                         "key": key, "hash": claim["action_hash"], "sent": False}
                    self.chain.append(self.entry(c, "receipt", "held", "restart", "unknown"), self.now())
            except BlockingIOError:
                continue

    # ---- connector (the real one, over its own interface) ----
    def rpc(self, method, params):
        """The result of one call to the real test connector (a process of its own), or Unclear: a kill, a timeout, no start, no whole answer."""
        cmd = [sys.executable, "-I", "-B", str(CONNECTOR), "--config", self.conn["config"], "--fixtures", self.conn["fixtures"], "--out", self.conn["out"]]
        cmd += (["--operations"] if self.conn.get("operations", True) else []) + (["--compare", self.conn["compare"]] if self.conn.get("compare") else [])
        cmd += [x for f in self.conn.get("faults", []) for x in ("--fault", f)] + (["--now", self.fixed] if self.fixed else [])
        lines = [{"jsonrpc": "2.0", "id": 1, "method": "initialize", "params": {}}, {"jsonrpc": "2.0", "id": 2, "method": method, "params": params}]
        try:
            done = subprocess.run(cmd, input="".join(json.dumps(x) + "\n" for x in lines), capture_output=True, text=True, timeout=30)
            return [json.loads(x) for x in done.stdout.splitlines()][1]["result"]
        except (OSError, subprocess.SubprocessError, ValueError, IndexError, KeyError):
            raise Unclear from None

    def connector(self, tool, args):
        try:
            reply = self.rpc("tools/call", {"name": tool, "arguments": args})
            return reply["isError"], reply["content"][0]["text"]
        except (IndexError, KeyError):
            raise Unclear from None

    def abilities(self):
        """(dedupes, compares), as the connector itself reports them in its tool list: `act` takes an operation ID, and takes revisions."""
        try:
            fields = next(t for t in self.rpc("tools/list", {})["tools"] if t["name"] == "act")["inputSchema"]["properties"]
        except (Unclear, StopIteration, KeyError, TypeError):
            return False, False
        return "operation" in fields, "revisions" in fields

    def lookup(self, key) -> str:
        try:
            return self.connector("lookup", {"operation": key})[1]
        except Unclear:
            return "no answer"

    # ---- reads of what the decision rests on ----
    def rd(self, name, source=False):
        """A control record has a fixed shape. A business source may have fields of its own, whatever their names or types, fractions included, and may share a name with a control record; it needs a revision."""
        doc, digest = load(self.control / ("sources" if source else "") / f"{name}.json", True, fractions=source)
        rev = revision_of(doc) if source else doc.get("epoch" if name == "policy-epoch" else "revision")
        if isinstance(rev, bool) or not isinstance(rev, (int, str)):
            raise Unreadable(name)
        if not source and (set(doc) != SHAPE[name] or any(
                not (isinstance(doc.get(k), list) and all(isinstance(v, str) for v in doc[k])) for k in ("stopped", "revoked") if k in doc)
                or ("caps" in doc and not isinstance(doc["caps"], dict))):
            raise Unreadable(name)
        return rev, doc, digest

    def stopped(self, route, capability, doc) -> bool:
        return bool({"all", self.cfg["department"], route, capability} & set(doc["stopped"]))

    # ---- request_action ----
    def request_action(self, c, req):
        route = self.cfg["routes"].get(c["capability"]) if isinstance(c["capability"], str) else None
        if self.mode != "test":
            raise Stop("refused", "mode_forbids")
        if set(req) != REQUEST or not isinstance(req["run"], str) or not req["run"].strip() or len(req["run"]) > 200:
            raise Stop("refused", "not_allowed", why="malformed request")
        cap, target, payload = req["capability"], req["target"], req["payload"]
        if (route is None or not isinstance(target, str) or not 0 < len(target) <= 200
                or unicodedata.normalize("NFC", target) != target or any(unicodedata.category(ch)[0] == "C" for ch in target)):
            raise Stop("refused", "not_allowed", why="capability, role or target")
        system, action = cap.split(".")
        if action == "draft":
            return self.draft(c, system, target, payload, route)
        given = req["approval"]
        ids = [given] if isinstance(given, str) else given if isinstance(given, list) else []  # one approval, or a list: one for each duty of the route
        if not ids or not all(isinstance(i, str) and ID.fullmatch(i) for i in ids):
            raise Stop("refused", "no_approval")
        if len(set(ids)) != len(ids) or len(ids) > len(route["_duties"]):
            raise Stop("refused", "not_allowed", why="an approval is named twice, or there are more approvals than duties")
        recs = []
        for aid in ids:
            try:
                rec = load(self.control / "approvals" / f"{aid}.json", shape="approval")
            except Unreadable:
                raise Stop("refused", "no_approval" if not (self.control / "approvals" / f"{aid}.json").exists() else "source_unreadable") from None
            if rec["id"] != aid or not TIME.fullmatch(rec["expiry"]):
                raise Stop("refused", "source_unreadable", why="the approval record is damaged")
            recs.append(rec)
        rec = recs[0]
        c["approver"], c["epoch"], c["limits_revision"] = ", ".join(sorted(r["approver"] for r in recs)), rec["policy_epoch"], rec["limits_revision"]
        digest = payload_digest(payload)
        c["hash"] = h = action_hash(cap, target, digest, route["route"], rec["limits_revision"], rec["policy_epoch"], rec["expiry"])
        key = sha("\n".join(sorted(ids)) + "\n" + h)  # kept to ourselves: the answer and the receipt carry it only once a claim exists or was found
        if any(r["action_hash"] != action_hash(cap, target, digest, route["route"], r["limits_revision"], r["policy_epoch"], r["expiry"]) for r in recs) or any(
                {k: r.get(k) for k in SAME_ACTION} != {k: rec.get(k) for k in SAME_ACTION} for r in recs[1:]):  # each fits the request, and all are one action
            raise Stop("refused", "approval_mismatch", **({"why": "the approvals are not for exactly the same action"} if len(recs) > 1 else {}))
        if route.get("draft"):  # an approval bound to a reviewed draft: the draft's and the review's fingerprints, and the review's ID, must be the payload's
            bound = isinstance(payload, dict) and payload.get("review_id") == rec["review_id"] and all(
                isinstance(rec[f"{w}_sha256"], str) and HEX.fullmatch(rec[f"{w}_sha256"]) and payload.get(f"{w}_sha256") == rec[f"{w}_sha256"] for w in ("draft", "review"))
            if not bound:
                raise Stop("refused", "approval_mismatch", why="the approval's draft or review fingerprint is missing, or the payload carries another")
        if route["cited"]:  # the approval names the list of the sources the draft cites, and the payload carries the same one: the caller chooses nothing
            if not (isinstance(rec.get("cited_list"), str) and isinstance(payload, dict) and payload.get("cited_list") == rec["cited_list"]):
                raise Stop("refused", "approval_mismatch", why="the approval's cited list is missing, or the payload carries another")
        elif "cited_list" in rec or (isinstance(payload, dict) and "cited_list" in payload):
            raise Stop("refused", "approval_mismatch", why="this route has no cited list")
        if route["records"]:  # the approval names which record stands in each slot for this item, and the payload carries the same: the caller chooses nothing
            named = rec.get("records")
            if not (isinstance(named, dict) and set(named) == set(route["records"]) and all(item_record_ok(k, v) for k, v in named.items())
                    and isinstance(payload, dict) and payload.get("records") == named):
                raise Stop("refused", "approval_mismatch", why="the approval's item records are missing or not those of this route, or the payload carries others")
        elif "records" in rec or (isinstance(payload, dict) and "records" in payload):
            raise Stop("refused", "approval_mismatch", why="this route has no item records")
        duties = {}  # which approval stands for which duty: each duty has exactly one, and a missing duty means that none of them is used
        for r in recs:
            duty = r.get("duty", route["_duties"][0] if len(route["_duties"]) == 1 else None)
            if duty not in route["_duties"] or duty in duties:
                raise Stop("refused", "not_allowed", why="an approval names no duty of this route, or a duty has two approvals")
            duties[duty] = r
        if os.path.lexists(self.claims / f"{key}.json"):
            return self.replay(c, key)
        if len(duties) < len(route["_duties"]):
            raise Stop("refused", "no_approval", missing=[d for d in route["_duties"] if d not in duties])
        if self.locked(key):  # any other request, past this point, is refused; the one asked again above still gets its recorded result
            raise Stop("refused", "receipt_failed", why="an earlier send has no recorded outcome")
        for duty, r in duties.items():
            problem = people_problem(self.cfg, route, r["approver"], r["prepared_by"], c["who"], duty)
            if problem:
                raise Stop("refused", "not_allowed", why=problem)
        if any(same_name(a["approver"], b["approver"]) for n, a in enumerate(recs) for b in recs[n + 1:]):
            raise Stop("refused", "not_allowed", why="one person stands for two duties")
        if any(r["withdrawn"] is not False for r in recs):
            raise Stop("refused", "approval_withdrawn")
        if any(self.now() >= r["expiry"] for r in recs):
            raise Stop("refused", "approval_expired")
        self.fresh(c, route, recs, payload)
        hook(self.state, "before-claim")
        dedupes, compares = self.abilities()  # asked of the connector, not declared by us
        if not dedupes:
            raise Stop("refused", "connector_cannot_dedupe")
        if not compares:
            raise Stop("refused", "connector_cannot_compare")
        intent = sha(canon([cap, target, digest, route["route"]]))
        return self.claim_and_send(c, req, route, recs, ids, key, intent, system, action, digest)

    def fresh(self, c, route, recs, payload):
        """Rule 3, read now: stop, revocations, policy-epoch, limits where the route lists them, and each source the act relies on."""
        def read(name, source=False):
            try:
                rev, doc, digest = self.rd(name, source)
            except Unreadable:
                raise Stop("refused", "stopped" if name == "stop" and not source else "source_unreadable", unreadable=name) from None
            c["sources"][f"source:{name}" if source else name] = {"revision": rev, "digest": digest, "read_at": self.now()}
            return rev, doc
        rec, c["sources"] = recs[0], {}  # what the approvals record about the action is the same in all of them
        if self.stopped(route["route"], c["capability"], read("stop")[1]):
            raise Stop("refused", "stopped")
        if {x for r in recs for x in (r["id"], r["mandate"])} & set(read("revocations")[1]["revoked"]):
            raise Stop("refused", "revoked")
        if read("policy-epoch")[0] != rec["policy_epoch"]:
            raise Stop("refused", "epoch_changed")
        kinds = {k for k in ("amount", "count") if isinstance(payload, dict) and k in payload} | ({route["limits"]} if route["limits"] else set())
        if kinds:  # an amount or a count is limited wherever the route names a limit or the payload carries one
            rev, doc = read("limits")
            caps = doc["caps"].get(route["route"], {})
            for kind in sorted(kinds):
                size, cap, _, bad = measure(kind, payload.get(kind) if isinstance(payload, dict) else None, caps)  # one rule, here and in the approval form
                if bad:
                    raise Stop("refused", "not_allowed", why="; ".join(bad))
                if rev != rec["limits_revision"] or size > cap:
                    raise Stop("refused", "over_limit")
            c["total"], bad = total_of(caps)
            c["caps"] = caps
            if bad or (isinstance(caps, dict) and "total" in caps and route["limits"] != "amount"):
                raise Stop("refused", "not_allowed", why="; ".join(bad) or "the limits record states a total, and the route's configuration does not say limits amount")
        elif os.path.lexists(self.control / "limits.json"):  # a route that reads no limits still may not skip a total that the record states for it (the record is not made a source of this action)
            try:
                caps = self.rd("limits")[1]["caps"].get(route["route"])
            except Unreadable:
                raise Stop("refused", "source_unreadable", unreadable="limits") from None
            if isinstance(caps, dict) and "total" in caps:
                raise Stop("refused", "not_allowed", why="the limits record states a total, and the route's configuration does not say limits amount")
        current, listed = {}, None  # the revisions now; and, on a route with a cited list, that list read together with each of its entries
        for name in route["relies_on"]:  # what the draft relied on: a baseline is needed, and the source must be as it was
            if name == route["cited"]:
                listed = self.cited(c, rec, payload)
                rev = listed["revision"]
            elif name in route["records"]:  # the record that the approval names for this slot, which must have been made for this very draft
                rev, doc = read(rec["records"][name], True)
                try:
                    problem = item_record_problem(name, rec["records"][name], doc, c["capability"], rec["draft_sha256"])
                except Unreadable:
                    raise Stop("refused", "source_unreadable", unreadable=rec["records"][name]) from None
                if problem:
                    raise Stop("refused", "approval_mismatch", why=problem)
            else:
                rev, _ = read(name, True)
            current[name] = rev
            if name not in rec["baselines"]:
                raise Stop("refused", "baseline_missing", source=name)
            if rev != rec["baselines"][name]:
                raise Stop("refused", "source_changed", source=name, **({"moved": listed["moved"]} if listed and name == route["cited"] else {}))
        for name in route["act_only"]:  # what only the act relies on: a successful read now, and nothing older
            read(name, True)
        confirmed = rec.get("person_checked", {})  # a person's statement, not proof: that they checked the part the reviewer could not, at this revision
        parts = set(route["person_checks"]) | ({e["name"] for e in listed["doc"]["entries"] if e["person_checks"]} | ({route["cited"]} if listed["doc"]["person_checks"] else set()) if listed else set())
        # the route's, those of the list's entries, and the whole list's: what the list holds counts even if the route's configuration has forgotten it
        if set(confirmed) != parts:
            raise Stop("refused", "approval_mismatch", why="the approval does not confirm exactly the person's checks that this route and its cited list name")
        for name in sorted(parts):
            record = (next((e["person_record"] for e in listed["doc"]["entries"] if e["name"] == name), None) if listed else None) or route["person_records"].get(name)
            if listed and name == route["cited"] and listed["person_seen"]:
                now = listed["person_seen"][0]  # the whole list's part: the record that the person looks at
            elif record:
                now = read(record, True)[0]  # a part names the record that the person looks at: its revision is what was confirmed
            else:
                now = current[name] if name in current else listed["fresh"][name] if listed and name in listed["fresh"] else read(name, True)[0]
            if confirmed[name] != now:
                raise Stop("refused", "source_changed", source=name)

    def cited(self, c, rec, payload):
        """The list that the approval names, read now with every entry's own record: it must be whole, made for this draft, and hold exactly the sources the approved draft cites."""
        try:
            listed = cited_list(self.control, rec.get("cited_list"))
        except Unreadable as exc:
            raise Stop("refused", "source_unreadable", unreadable=str(exc)[:80]) from None
        doc = listed["doc"]
        if doc["draft_sha256"] != rec["draft_sha256"] or payload.get("draft_sha256") != doc["draft_sha256"]:
            raise Stop("refused", "approval_mismatch", why="the cited list was made for another draft")
        named = cited_names(payload.get("draft"))
        if named is None or sorted(named) != sorted(e["name"] for e in doc["entries"]):  # the payload's text is the approved text: the action hash covers it
            raise Stop("refused", "approval_mismatch", why="the cited list does not hold the sources that the approved draft cites")
        at = self.now()
        c["sources"][f"source:{rec['cited_list']}"] = {"revision": doc["revision"], "digest": listed["digest"], "read_at": at}
        if listed["person_seen"]:  # the record that the person looked at goes to the connector too, with its revision and its content digest, like every other source
            c["sources"][f"source:{doc['person_record']}"] = {"revision": listed["person_seen"][0], "digest": listed["person_seen"][1], "read_at": at}
        for name, rev in listed["fresh"].items():  # each entry as a source of its own: the connector compares it too, and the receipt shows it
            c["sources"][f"source:{name}"] = {"revision": rev, "digest": listed["digests"][name], "read_at": at}
        return listed

    def claim_and_send(self, c, req, route, recs, ids, key, intent, system, action, digest):
        total = c.get("total")  # the order of the locks, always: i-intent, t-target, m-route, k-key; a lock that waits is never asked for while a later one in this list is held, so no two wait for each other
        with (self.lock(f"i-{intent}"), (self.lock("t-" + sha(canon([c["capability"], c["target"]]))) if route["once"] else contextlib.nullcontext()),
              (self.lock("m-" + sha(route["route"])) if total else contextlib.nullcontext())):  # one target, and one total, at a time
            if os.path.lexists(self.claims / f"{key}.json"):
                return self.replay(c, key)
            items, named = [], None  # every earlier claim, and whether it counts: route_total says which are this route's
            if total:  # the receipts and outcomes are read before the claims, so that an attempt made meanwhile cannot look like a missing one
                try:
                    named = attempt_names(self.chain.entries(), self.outcomes)
                except Broken:
                    raise Stop("refused", "source_unreadable", why="the receipts cannot be read") from None
            for p in self.claims.iterdir():  # the same intent under another approval is a retry: only after a person proved it did not happen
                if p.name.startswith("."):
                    continue
                try:
                    other = load(p, shape="claim")
                except Unreadable:
                    raise Stop("refused", "claim_failed", why="a claim file is damaged") from None
                if other.get("intent") == intent and self.stands(other):
                    raise Stop("refused", "approval_used", why="an earlier attempt of this action stands")
                if route["once"] and (other["capability"], other["target"]) == (c["capability"], c["target"]) and self.stands(other):
                    raise Stop("refused", "once_per_target", why="this route allows one action for each target, and an earlier one stands: applied, or its outcome is unknown")
                if set(other["approval"].split(",")) & set(ids):  # an approval is used up with the claim it was in, whatever came of it
                    raise Stop("refused", "approval_used", why="an approval of this request is used up in an earlier claim")
                if total:
                    items.append((f"the earlier claim {other['key'][:12]}", other, lambda other=other: self.state_of(other)))
            if total and named - {claim["key"] for _, claim, _ in items}:  # a receipt or an outcome names an attempt whose claim is missing: it is no history, and nothing is added up
                raise Stop("refused", "source_unreadable", why="the history is incomplete: a receipt or an outcome names an attempt that has no claim")
            with self.lock(f"k-{key}"):  # taken before the claim shows, so that nobody reads a claim whose writer is still at work
                self.look_at_approval(c, recs)  # waiting for the locks can take a while: the approvals are read again, directly before the claim
                self.late = True
                at = self.now()  # the clock is read last, once: the period, the sum and the claim's own time are this one moment, and nothing from here to the claim waits
                if total:
                    used, bad = route_total(self.cfg["routes"], total, at, route["route"], items)
                    if bad:
                        raise Stop("refused", "not_allowed", why="the running total cannot be worked out: " + "; ".join(bad[:3]))
                    size = abs(amount_of(req["payload"]["amount"]))
                    if used + size > total["cap"]:
                        shown = total_figures(total, used, size)
                        raise Stop("refused", "over_limit", why=f"the total of this {total['period']} would be over its cap: {shown[0]} used, this action {shown[1]}, cap {shown[2]}")
                has_amount = isinstance(req["payload"], dict) and amount_of(req["payload"].get("amount")) is not None
                claim = {"key": key, "operation": key, "approval": ",".join(sorted(ids)), "action_hash": c["hash"], "intent": intent, "attempt": 1, "target": c["target"],
                         "payload_hash": digest, "capability": c["capability"], "role": c["who"], "run": c["run"], "call": c["call"], "at": at,
                         "route": route["route"], **({"currency": c["caps"]["currency"]} if has_amount and isinstance((c.get("caps") or {}).get("currency"), str) and c["caps"]["currency"].strip() else {}),
                         **{k: req["payload"][k] for k in ("amount", "count") if isinstance(req["payload"], dict) and (amount_of(req["payload"].get(k)) is not None if k == "amount" else whole(req["payload"].get(k)))}}  # so that a person's form can show it
                try:
                    full_disk("claim")
                    create(self.claims / f"{key}.json", claim)
                except OSError:
                    raise Stop("refused", "claim_failed") from None
                c["key"] = key
                return self.send(c, req, route, recs, key, system, action)

    def look_at_approval(self, c, recs):
        """Each approval, read again: withdrawn, unchanged, not expired. Its expiry and a digest of it go with the send, for the connector to compare."""
        for rec in recs:
            try:
                again, digest = load(self.control / "approvals" / f"{rec['id']}.json", True, "approval")
            except Unreadable:
                raise Stop("refused", "source_unreadable", why="the approval cannot be read again") from None
            if again.get("withdrawn") is not False:
                raise Stop("refused", "approval_withdrawn")
            if again != rec:
                raise Stop("refused", "approval_mismatch", why="the approval changed after it was read")
            if self.now() >= rec["expiry"]:
                raise Stop("refused", "approval_expired", why="it expired before the claim")
            c["sources"][f"approval:{rec['id']}"] = {"revision": rec["expiry"], "digest": digest, "read_at": self.now()}

    def state_of(self, claim) -> str:
        """`applied`, `not_applied` or `held`, by the one rule of `claim_state`, from the outcome record and the receipts as they are now. The records that disagree (or a record that cannot
        be read) are Unreadable. The outcome is read before the receipts, which are written first, so a claim still being closed is not taken for a contradiction."""
        key = claim["key"]
        for fresh in (False, True):
            closed = read_outcome(self.outcomes, key)
            if fresh or self.entries is None:
                self.entries = self.chain.entries()
            try:
                return claim_state(claim, closed, [e for e in self.entries if e["operation"] == key and e["kind"] == "receipt"])[0]
            except Unreadable:
                if fresh:
                    raise

    def stands(self, claim) -> bool:
        """Whether an earlier claim still blocks a retry or a second action for its target: only a claim whose records agree that it was not applied is free. Records that
        disagree, or cannot be read, do not free it."""
        try:
            return self.state_of(claim) != "not_applied"
        except (Unreadable, Broken):
            return True

    def unsent(self, c, key, reason, status="refused", **more):
        """Nothing was or will be sent for this claim. The receipt comes first, then the closing of the claim as not_applied."""
        ans = self.finish(c, status, reason, "not_applied" if status == "not_applied" else None, evidence=more or None, **more)
        if ans["receipt"] is not None:
            with contextlib.suppress(FileExistsError):
                create(self.outcomes / f"{key}.json", {"outcome": "not_applied", "by": "service", "at": self.now(), "reference": None,
                                                       "evidence": f"no send was attempted: {reason}"})
        return ans

    def send(self, c, req, route, recs, key, system, action):
        hook(self.state, "after-claim")
        try:
            self.chain.append(self.entry(c, "claim", "claimed"), self.now())  # the pre-send record
        except (OSError, Broken):
            return self.unsent(c, key, "receipt_failed")
        first, c["sources"] = c["sources"], {}

        def moved():  # what changed since the first reads, by name: the revisions, or the content under one revision
            return {n: [v["revision"], c["sources"][n]["revision"]] if v["revision"] != c["sources"][n]["revision"] else {"content_changed_under_revision": v["revision"]}
                    for n, v in first.items() if n in c["sources"] and (v["revision"], v["digest"]) != (c["sources"][n]["revision"], c["sources"][n]["digest"])}
        try:
            self.fresh(c, route, recs, req["payload"])  # the last look repeats every decision, and compares the content as well as the revision
            self.look_at_approval(c, recs)  # the approvals count up to the last reversible point
        except Stop as s:
            return self.unsent(c, key, s.reason, "not_applied", **{**s.detail, **({"changed": moved()} if moved() else {})})
        if moved():
            return self.unsent(c, key, "source_changed", "not_applied", changed=moved())
        hook(self.state, "before-send")
        if self.locked(key):  # checked again directly before every send
            return self.unsent(c, key, "receipt_failed", why="an earlier send has no recorded outcome")
        try:
            create(self.sending / f"{key}.json", {"operation": key, "at": self.now()})  # stays until the final receipt is written
        except OSError:
            return self.unsent(c, key, "receipt_failed", why="the sending marker could not be written")
        content = canon({"action_hash": c["hash"], "payload": req["payload"], "revisions": {n: v["revision"] for n, v in c["sources"].items()}})
        revisions = canon({n: {"revision": v["revision"], "digest": v["digest"]} for n, v in c["sources"].items()})
        c["sent"] = True
        try:
            error, text = self.connector("act", {"system": system, "action": action, "target": c["target"], "content": content, "operation": key, "revisions": revisions})
            ref = re.search(r"Reference (O-\d+)", text)
            status, outcome, reference = ("applied", "applied", ref[1]) if not error and ref else \
                ("not_applied", "not_applied", None) if error and text.startswith("REFUSED:") else ("held", "unknown", None)
        except Unclear:
            status, outcome, reference, text = "held", "unknown", None, "no clear answer"
        hook(self.state, "after-send")
        why = "approval_expired" if " expired since the decision" in text else "source_changed" if " moved since the decision" in text else None
        ans = self.finish(c, status, why if status == "not_applied" else None, outcome, reference, text[:500])
        if ans["receipt"] is not None:
            if status != "held":
                create(self.outcomes / f"{key}.json", {"outcome": outcome, "by": "connector", "at": self.now(), "reference": reference, "evidence": text[:500]})
            os.unlink(self.sending / f"{key}.json")
            fsync_dir(self.sending)
        return ans

    def replay(self, c, key):
        """Asked again, by the same role in the same run: the recorded result, and nothing is sent."""
        try:
            claim = load(self.claims / f"{key}.json", shape="claim")
        except Unreadable:
            c["key"] = key
            return self.finish(c, "held", "claim_unreadable", "unknown")
        if (claim["role"], claim["run"]) != (c["who"], c["run"]):
            raise Stop("refused", "approval_used")
        c["key"] = key
        with self.lock(f"k-{key}"):  # waits for a writer that is still at work; if it died, the lock is free and its receipt is made now
            self.recover()
            o = self.outcome(key)
            if o is None:
                return self.finish(c, "held", "asked_again", "unknown")
            return self.finish(c, o["outcome"], "asked_again", o["outcome"], o.get("reference"), o.get("evidence"))

    def draft(self, c, system, target, payload, route):
        """A draft is no effect, so a connector that cannot compare or dedupe may take it. It still needs a role that may, and no stop."""
        c["sources"] = {}
        try:
            stop = self.rd("stop")[1]
        except Unreadable:
            raise Stop("refused", "stopped") from None
        if self.stopped(route["route"], c["capability"], stop):
            raise Stop("refused", "stopped")
        try:
            error, text = self.connector("draft", {"system": system, "title": target, "content": canon(payload)})
        except Unclear:
            return self.finish(c, "held", "no clear answer", "unknown")
        return self.finish(c, "refused" if error else "applied", "not_allowed" if error else None, None if error else "draft saved", None, text[:500])

    # ---- people ----
    def person(self, c, req):
        if self.mode != "test":
            raise Stop("refused", "mode_forbids")
        if c["who"] not in self.cfg["_people"]:
            raise Stop("refused", "no_credential")
        self.recover()
        if req["call"] == "list_held":
            held = []
            for p in sorted(self.claims.iterdir()):
                key = p.stem
                if p.name.startswith(".") or self.outcome(key):
                    continue
                try:
                    with self.lock(f"k-{key}", wait=False):
                        claim = load(p, shape="claim")
                        held.append({"operation": key, "capability": claim["capability"], "target": claim["target"], "role": claim["role"], "lookup": self.lookup(key)})
                except (BlockingIOError, Unreadable):
                    continue
            return self.finish(c, "ok", None, None, None, canon(held), held=held)
        op, outcome, evidence = req.get("operation"), req.get("outcome"), req.get("evidence")
        if set(req) != {"call", "operation", "outcome", "evidence"} or not isinstance(op, str) or not HEX.fullmatch(op) or outcome not in ("applied", "not_applied") \
                or not isinstance(evidence, str) or not evidence.strip() or len(evidence) > 2000:
            raise Stop("refused", "not_allowed", why="operation, outcome (applied or not_applied) and evidence are needed")
        try:
            with self.lock(f"k-{op}", wait=False):
                load(self.claims / f"{op}.json", shape="claim")
                c["key"] = op
                if os.path.lexists(self.outcomes / f"{op}.json"):
                    raise Stop("refused", "not_allowed", why="that attempt is already closed, or its outcome record is damaged and a person must repair it")
                found = self.lookup(op)
                if outcome == "not_applied" and found.startswith("DONE"):
                    raise Stop("refused", "not_allowed", why="the connector shows the effect", lookup=found)
                c["approver"] = c["who"]
                seen = re.search(r"Reference (O-\d+)", found) if outcome == "applied" and found.startswith("DONE") else None
                reference = seen[1] if seen else None  # from the connector's lookup, never from what the person typed
                if outcome == "applied" and not reference:
                    evidence += " [the lookup found no connector reference]"
                ans = self.finish(c, "ok", "recorded", outcome, reference, evidence, recorded=outcome)
                if ans["receipt"] is None:
                    return ans
                create(self.outcomes / f"{op}.json", {"outcome": outcome, "by": c["who"], "at": self.now(), "reference": reference, "evidence": evidence})
                return ans
        except (BlockingIOError, Unreadable):
            raise Stop("refused", "not_allowed", why="no such held attempt, or it is in flight") from None


def read_outcome(folder: Path, key):
    """The recorded outcome of a claim, or None if there is none. A record that is damaged or says neither `applied` nor `not_applied` is Unreadable, never a closed attempt."""
    path = folder / f"{key}.json"
    if not os.path.lexists(path):
        return None
    closed = load(path, shape="outcome")
    if closed["outcome"] not in ("applied", "not_applied"):
        raise Unreadable(path.name)
    return closed


def claim_state(claim, closed, said):
    """(`applied`, `not_applied` or `held`, the receipt that settled it): the one rule for whether an earlier claim stands, for the approval form, the total and the retry and
    once rules of the service. `closed` is its outcome record (or None), `said` its receipts. It is `applied` or `not_applied` only when the outcome is proven (`applied`, or
    `not_applied` with evidence) and a receipt bears it out; a receipt that says the opposite, or no receipt for a proven outcome, is Unreadable: the records disagree. Else `held`.
    Only two receipts can bear an outcome out: the attempt's own, and the one of a person's settlement (`recorded`). An answer to a request asked again only repeats what is stored."""
    proven = closed is not None and (closed["outcome"] == "applied" or bool(closed["evidence"].strip()))
    # what settled it: the first receipt with that outcome, or the attempt's own call refused before the send. A refusal of a later call about it settles nothing.
    evidence = [e for e in said if e["call"] == claim["call"] or e["reason"] == "recorded"]
    settled = next((e for e in evidence if proven and (e["outcome"] == closed["outcome"] or (
        closed["outcome"] == "not_applied" and e["decision"] == "refused" and e["call"] == claim["call"]))), None)
    contrary = closed is not None and any(e["outcome"] in ("applied", "not_applied") and e["outcome"] != closed["outcome"] for e in said)
    if contrary or (proven and settled is None):  # a receipt that says the opposite counts whether or not the saved outcome has evidence
        raise Unreadable(f"{claim['key']}.json: the receipts do not say the same")  # the service writes the receipt first
    return (closed["outcome"] if proven else "held"), settled


def attempts(state: Path) -> list:
    """Every attempt that the service's own state shows, for a person's form to read. Read only: it takes no lock, creates nothing and writes nothing, and the
    request interface of the service has no call for it. An attempt is a claim (state `applied`, `not_applied` once a person or the connector proved it with
    evidence, else `held`) or a refusal that made no claim. Anything that cannot be read, a chain that does not verify, a link where a folder should be, a record
    that is damaged or lies under another name, and claims, outcomes and receipts that do not name the same attempts: Unreadable or Broken, and the caller must treat it
    as no answer. Only a claim in flight may stand alone."""
    folders = {n: state / n for n in ("claims", "outcomes")}
    if state.is_symlink() or not state.is_dir() or any(f.is_symlink() or not f.is_dir() for f in folders.values()):
        raise Unreadable("state")
    entries = Chain(state).entries()
    receipts = {}  # the receipts of each operation; a claim that is in flight may have none yet
    for e in entries:
        if e["operation"] is not None:
            receipts.setdefault(e["operation"], []).append(e)
    found, claimed = [], set()
    for p in sorted(folders["claims"].iterdir()):
        if p.name.startswith("."):
            continue  # a claim being written is a file beside it, under another name, until it is linked into place
        claim = load(p, shape="claim")
        key = claim["key"]
        if p.name != f"{key}.json":
            raise Unreadable(p.name)
        closed = read_outcome(folders["outcomes"], key)
        claimed.add(key)
        state, settled = claim_state(claim, closed, [e for e in receipts.get(key, []) if e["kind"] == "receipt"])
        first = next((e for e in entries if e["operation"] == key and e["kind"] == "receipt"), None)  # the attempt's own receipt, not a later `asked_again`
        found.append({"kind": "claim", "capability": claim["capability"], "target": claim["target"], "payload_hash": claim["payload_hash"],
                      "state": state, "at": claim["at"], "receipt": first and first["id"],
                      "reference": closed and closed["reference"], "approver": first and first["approver"], "approvals": claim["approval"].split(","),
                      "settled_by": settled and settled["id"],
                      **{k: claim[k] for k in ("amount", "count", "currency", "route") if k in claim}})
    if attempt_names(entries, folders["outcomes"]) - claimed:  # an outcome or a receipt whose claim is not here: part of the history is missing, so it is no history
        raise Unreadable("claims: an attempt that the receipts or the outcomes name is missing")
    for e in entries:
        if e["kind"] == "receipt" and e["decision"] == "refused" and e["operation"] is None and e["capability"] is not None and e["target"] is not None:
            found.append({"kind": "refusal", "capability": e["capability"], "target": e["target"], "action_hash": e["action_hash"], "state": "refused",
                          "at": e["time"], "receipt": e["id"], "reference": None, "approver": e["approver"], "reason": e["reason"]})
    return sorted(found, key=lambda a: (a["at"], a["receipt"] or ""))


def configuration(path: Path) -> dict:
    """Refuses to start (exit 2) unless this is a test set-up that names nothing real and holds no credential."""
    try:
        cfg = strict(path.read_bytes())
        conn = cfg["connector"]
        rendered = strict(Path(conn["config"]).read_bytes())
    except (OSError, ValueError, KeyError, TypeError, RecursionError) as exc:
        refuse_start(f"the configuration cannot be read ({exc.__class__.__name__})")
    if cfg.get("mode") == "live":
        refuse_start("mode is live, and no live connector exists in this reference implementation")
    if cfg.get("mode") not in ("test", "shadow", "read-only"):
        refuse_start("mode must be test, shadow or read-only")
    plain = {**cfg, "control": "", "connector": {**conn, "config": "", "fixtures": "", "out": "", "compare": ""}}  # paths are not secrets, however random they look
    for label, doc in (("configuration", plain), ("connector configuration", rendered)):
        for found in blueprint.secret_findings(doc):
            refuse_start(f"the {label} holds a credential: {found}")
    try:
        keys = internal_reference_keys()
    except (OSError, ValueError):
        refuse_start("the contract's schemas cannot be read, so its reference forms are not known")
    text = canon([cfg, without_references(rendered, keys)])  # the contract's own reference forms (budget://, identity://, person://) are not systems
    for scheme in re.findall(r'"([A-Za-z][A-Za-z0-9+.-]*):\/\/', text):
        if scheme not in OLD_SCHEMES:
            refuse_start(f"the configuration lists a real system ({scheme}://)")
    company = rendered.get("company", {}) if isinstance(rendered, dict) else {}
    if (any(s.get("kind") != "test-connector" or not str(s.get("endpointRef", "")).startswith("test://") for s in company.get("systems", [{}]))
            or company.get("credentialRefs") or rendered.get("instance", {}).get("secretRefs") or rendered.get("instance", {}).get("mode") != "test"):
        refuse_start("the connector configuration must be a test-mode one: only the test connector, and no credential")
    try:
        if "roles" in cfg or "people" in cfg:
            refuse_start("roles and people come from the rendered configuration (its roles and its accountable list), not from this file")
        ok = (isinstance(cfg["routes"], dict) and isinstance(cfg["department"], str) and isinstance(cfg.get("renders", []), list)
              and isinstance(cfg["control"], str) and isinstance(conn.get("operations", True), bool) and isinstance(conn.get("compare", ""), str)
              and all(set(r) - {"act_only", "draft", "person_checks", "person_records", "cited", "records", "once"} == {"route", "relies_on", "limits", "duty"} and isinstance(r.get("once", False), bool) and r["limits"] in (None, "amount", "count")
                      and duty_names(r["duty"]) is not None and isinstance(r.get("draft", False), bool)
                      and all(NAME.fullmatch(s) for s in r["relies_on"] + r.get("act_only", [])) and not set(r["relies_on"]) & set(r.get("act_only", []))
                      and isinstance(r.get("person_checks", {}), dict) and set(r.get("person_checks", {})) <= set(r["relies_on"])
                      and all(isinstance(w, str) and w.strip() and "\n" not in w for w in r.get("person_checks", {}).values())
                      and isinstance(r.get("person_records", {}), dict) and set(r.get("person_records", {})) <= set(r.get("person_checks", {}))
                      and all(isinstance(v, str) and NAME.fullmatch(v) for v in r.get("person_records", {}).values())
                      and (r.get("cited") is None or (r["cited"] in r["relies_on"] and r.get("draft") is True))  # a cited list belongs to a draft-bound route, and is one of its sources
                      and isinstance(r.get("records", []), list) and set(r.get("records", [])) <= set(r["relies_on"]) and len(set(r.get("records", []))) == len(r.get("records", []))
                      and (not r.get("records") or (r.get("draft") is True and r.get("cited") not in r["records"]))  # item records belong to a draft-bound route, and are sources of it
                      for r in cfg["routes"].values()))
        for r in cfg["routes"].values():
            r.setdefault("act_only", [])
            r.setdefault("person_checks", {})
            r.setdefault("cited", None)
            r.setdefault("records", [])
            r.setdefault("once", False)  # an action happens only once for a target, if the route says so
            r.setdefault("person_records", {})
            r["_duties"] = duty_names(r["duty"])
        roles = list(rendered["roles"])
        accountable = rendered["company"].get("accountable", [])
        holders = {}
        for a in accountable:
            holders.setdefault(a["duty"], set()).add(a["personRef"])
        known_roles = set(roles)
        for path in cfg.get("renders", []):  # the other agents of the team: their roles may have prepared a draft
            known_roles |= set(strict(Path(path).read_bytes())["roles"])
        known = known_roles | {a["personRef"] for a in accountable}
        allow = set(rendered["permissions"]["allow"])
    except (KeyError, TypeError, OSError, ValueError, AttributeError):
        ok = False
    if not ok:
        refuse_start("the configuration lacks a field, or has one of the wrong form")
    for cap, r in cfg["routes"].items():
        if not CAP.fullmatch(cap):  # one spelling, system.action: refused here, so that no later code splits a name by itself
            refuse_start(f"the capability {cap} of a route is not spelled system.action")
        if (cap if cap.startswith("test-connector.") else "test-connector." + cap) not in allow:
            refuse_start(f"the connector's access list does not hold {cap}, which a route needs")
        for duty in r["_duties"]:
            if not holders.get(duty):
                refuse_start(f"the duty {duty} of route {r['route']} is assigned to nobody in the rendered configuration")
    cfg["_roles"], cfg["_holders"], cfg["_known"], cfg["_known_roles"] = roles, holders, known, known_roles
    cfg["_people"] = {p for people in holders.values() for p in people}
    return cfg


def open_state(state: Path) -> Path:
    state.mkdir(parents=True, exist_ok=True)
    for sub in ("claims", "outcomes", "locks", "sending"):
        (state / sub).mkdir(exist_ok=True, mode=0o700)
    for p in (state, *(state / s for s in ("claims", "outcomes", "locks", "sending"))):
        if p.is_symlink() or not p.is_dir():
            refuse_start(f"{p} is a link or not a folder; the storage must be real folders")
    return state


def main(argv=None) -> int:
    global HOOKS
    ap = argparse.ArgumentParser(description="Checked actions with receipts: reference implementation, test mode only")
    ap.add_argument("kind", choices=("role", "person"))
    ap.add_argument("--config", required=True, type=Path)
    ap.add_argument("--state", required=True, type=Path)
    ap.add_argument("--as", dest="who", required=True)
    ap.add_argument("--now", help="for tests")
    args = ap.parse_args(argv)
    cfg = configuration(args.config)
    state = open_state(args.state)
    if Path(cfg["control"]).resolve() in (state.resolve(), *state.resolve().parents) or state.resolve() in Path(cfg["control"]).resolve().parents:
        refuse_start("the control records and the state must be separate folders")
    HOOKS = cfg["mode"] == "test"
    svc = Service(cfg, state, args.now)
    try:
        req = strict(sys.stdin.buffer.readline())
        req = req if isinstance(req, dict) else None
    except (ValueError, RecursionError):
        req = None
    ok = req is not None

    def text(name):  # what a receipt may say about a field of a request that may be damaged
        x = req.get(name) if ok else None
        return x if isinstance(x, str) and len(x) <= 200 else None
    c = {"call": secrets.token_hex(8), "who": args.who, "key": None, "run": text("run"), "capability": text("capability"), "target": text("target"),
         "sent": False, "sources": {}}
    try:
        try:
            tip = svc.chain.entries()
        except Broken as exc:
            print(json.dumps({"status": "refused", "reason": "receipt_failed", "receipt": None, "chain": str(exc)}))
            return 0
        if tip and svc.now() < tip[-1]["time"]:
            raise Stop("refused", "source_unreadable", why="the clock is earlier than the newest receipt")
        if not ok:
            raise Stop("refused", "not_allowed", why="the request is not one JSON object")
        call = req.get("call")
        if args.kind == "role" and call == "request_action":
            if svc.mode == "test":
                svc.recover()
            if args.who not in cfg["_roles"]:
                raise Stop("refused", "no_credential")
            answer = svc.request_action(c, req)
        elif args.kind == "person" and call in PERSON_CALLS:
            answer = svc.person(c, req)
        elif call in PERSON_CALLS or call == "request_action":
            raise Stop("refused", "no_credential")
        else:
            raise Stop("refused", "not_allowed", why="no such call")
    except Stop as s:
        answer = svc.finish(c, s.status, s.reason, evidence=s.detail or None, **s.detail)
    except BlockingIOError:
        answer = svc.finish(c, "held", "in_flight", "unknown")
    except Exception as exc:  # no request ends in an error without an answer and a receipt
        detail = {"why": f"internal error: {exc.__class__.__name__}"}
        try:
            # a claim exists: the send may or may not have happened, so the outcome is unknown; none yet: nothing was sent
            answer = svc.finish(c, "held", "internal_error", "unknown", evidence=detail) if c["key"] else svc.finish(c, "refused", "source_unreadable", evidence=detail)
        except Exception:
            answer = {"status": "held" if c["key"] else "refused", "reason": "receipt_failed", "receipt": None, "operation": c["key"]}
    print(json.dumps(answer))
    return 0


if __name__ == "__main__":
    sys.exit(main())
