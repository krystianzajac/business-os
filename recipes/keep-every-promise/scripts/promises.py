#!/usr/bin/env python3
"""Keep every promise: a register of what we told a person to expect, and a daily check.

    promises.py start REG
    promises.py add REG --to ROLE --where MESSAGE_ID --what TEXT [--due DATE | --look-at DATE] [--made DATE]
    promises.py redate REG ID --due DATE --reason TEXT [--told WHERE]
    promises.py close REG ID (--kept | --withdrawn) --evidence REFERENCE
    promises.py check REG

REG: a first line {"last_id": N} (the last number given, kept even when the entry is removed), then one JSON object per line, appended; a later line with the
same id counts, and only due, status, evidence, reason and told may change. `when` is the day the line was written, `made` the day the promise was made
(--made, for one found later; today if not given). Without a date it is due to be looked at again seven days after it was made.
Exit 0 and silence when all is well; 1 with one line per problem; 2 when a command is refused. Standard library only, no network.
"""
import argparse
import contextlib
import datetime
import fcntl
import json
import os
import re
import sys
import time
import unicodedata

FIXED = ("made", "to", "where", "what")
FIELDS = ("id", "when", "made", "to", "where", "what", "due", "due_kind", "status", "evidence", "reason", "told")
LIMITS = {"to": 80, "where": 200, "what": 300, "evidence": 300, "reason": 300, "told": 200}
LOOK_AGAIN_DAYS = 7

class Refused(Exception):
    pass


def today():
    return datetime.datetime.now(datetime.timezone.utc).date()

def day(value):
    if isinstance(value, str) and re.fullmatch(r"\d{4}-\d{2}-\d{2}", value):
        try:
            return datetime.date.fromisoformat(value)
        except ValueError:
            return None

def visible(value):
    return isinstance(value, str) and any(unicodedata.category(c)[0] in "LN" and c not in "ᅟᅠㅤﾠ" for c in value)

def clean(text, limit=160):
    text = re.sub(r"\s+", " ", "".join(" " if unicodedata.category(c)[0] == "C" else c for c in text)).strip()
    return text if len(text) <= limit else text[:limit - 3] + "..."

def strict(text):
    def pairs(items):
        if len(dict(items)) != len(items):
            raise ValueError("a field is given twice")
        return dict(items)
    return json.loads(text, object_pairs_hook=pairs, parse_constant=int)

def reference(text):
    return any(len(w) >= 4 and (re.search(r"\d", w) or re.match(r"https?://\S", w)) for w in text.split())

def line_problem(p):
    if not isinstance(p, dict) or set(p) != set(FIELDS) or not all(isinstance(v, str) for v in p.values()):
        return "needs exactly the fields " + ", ".join(FIELDS) + ", all text"
    if not re.fullmatch(r"PRM-\d{4,}", p["id"]) or p["status"] not in ("open", "kept", "withdrawn") or p["due_kind"] not in ("told", "ours"):
        return "id, status or due_kind is not one of its allowed forms"
    if not (day(p["when"]) and day(p["due"])):
        return "when or due is not a real date YYYY-MM-DD"
    if not day(p["made"]) or day(p["made"]) > day(p["when"]):
        return "made is not a real date YYYY-MM-DD on or before the day of the line"
    if not all(visible(p[k]) for k in ("to", "where", "what")):
        return "to, where and what need visible text"
    if any(len(p[k]) > n for k, n in LIMITS.items()):
        return "a field is too long: keep a reference, never a copy of a message"
    if any(unicodedata.category(c)[0] == "C" for v in p.values() for c in v):
        return "a field holds a control character"
    if "@" in p["to"] or len(re.findall(r"\d", p["to"])) >= 8:
        return "to is a role or a reference, never an email address or a phone number"
    if p["status"] != "open" and not (reference(p["evidence"]) and p["evidence"].strip() != p["where"].strip()):
        return "a closed promise needs a reference to the message or record that shows it (an ID, a link or a date and time), not the promise itself"
    if p["status"] == "open" and p["evidence"]:
        return "an open promise has no evidence"

def history_problem(prev, p):
    if prev["status"] != "open":
        return "the promise is closed; a new promise gets a new id"
    if any(p[k] != prev[k] for k in FIXED):
        return "made, to, where and what never change under one id"
    if (p["due"], p["due_kind"]) != (prev["due"], prev["due_kind"]):
        if not visible(p["reason"]):
            return "a new date needs a reason"
        if "told" in (prev["due_kind"], p["due_kind"]) and not visible(p["told"]):
            return "a new date that the person was or is told needs a note of where they were told"

def examine(raw, path):
    if not raw:
        raise Refused("no register at %s; promises.py start creates one" % path)
    try:
        text = raw.decode("utf-8")
    except UnicodeDecodeError:
        raise Refused("register line 1: not UTF-8 text")
    if not text.endswith("\n"):
        raise Refused("register line %d: cut off, there is no end of line" % (text.count("\n") + 1))
    latest, newest = {}, None
    for n, row in enumerate(text.split("\n")[:-1], 1):
        try:
            p = strict(row)
        except ValueError as e:
            raise Refused("register line %d: not strict JSON: %s" % (n, clean(str(e), 60)))
        if n == 1:
            if not (isinstance(p, dict) and list(p) == ["last_id"] and type(p["last_id"]) is int and p["last_id"] >= 0):
                raise Refused('register line 1: the first line is {"last_id": N}')
            last = p["last_id"]
            continue
        why = line_problem(p) or (history_problem(latest[p["id"]], p) if p.get("id") in latest else None)
        if not why and int(p["id"][4:]) > last:
            why = "the number is above last_id"
        if why or (newest and day(p["when"]) < newest):
            raise Refused("register line %d: %s" % (n, why or "written before the line above it"))
        latest[p["id"]], newest = p, day(p["when"])
    return latest, last, newest

def read(path):
    try:
        with open(path, "rb") as f:
            return f.read()
    except FileNotFoundError:
        return b""


@contextlib.contextmanager
def lock(path):
    fd = os.open(path + ".lock", os.O_CREAT | os.O_RDWR, 0o600)
    try:
        for _ in range(10):
            try:
                fcntl.flock(fd, fcntl.LOCK_EX | fcntl.LOCK_NB)
                break
            except OSError:
                time.sleep(0.2)
        else:
            raise Refused("the register is busy: another writer holds it; nothing was written")
        yield
    finally:
        os.close(fd)


def append(path, raw, row, last_id=None):
    """Add a line under the lock, only if the file is still exactly as it was read; False if it changed. A new number rewrites the first line."""
    with lock(path):
        if read(path) != raw:
            return False
        if last_id is None:
            with open(path, "ab") as f:
                f.write(row.encode("utf-8"))
                f.flush()
                os.fsync(f.fileno())
        else:
            with open(path + ".new", "wb") as f:
                f.write(('{"last_id": %d}\n' % last_id).encode() + raw.split(b"\n", 1)[1] + row.encode("utf-8"))
                f.flush()
                os.fsync(f.fileno())
            os.replace(path + ".new", path)
        return True

def write_line(path, make, t):
    """make(latest, last_id) returns the new line as a dict, dated t; it is read again, up to three times, if another writer got there first."""
    for _ in range(3):
        raw = read(path)
        latest, last, newest = examine(raw, path)
        p = make(latest, last)
        if newest and day(p["when"]) < newest:
            raise Refused("the clock is behind the register (last written %s, today %s); nothing was written" % (newest, p["when"]))
        why = line_problem(p) or (history_problem(latest[p["id"]], p) if p["id"] in latest else None)
        if why:
            raise Refused("refused: " + why)
        if append(path, raw, json.dumps(p, ensure_ascii=False) + "\n", last + 1 if p["id"] not in latest else None):
            return p["id"]
    raise Refused("the register kept changing under us; nothing was written, try again")

def follow(a, edit):
    def make(latest, last):
        if a.id not in latest:
            raise Refused("no such promise")
        p = dict(latest[a.id], when=a.t.isoformat(), reason="", told="")
        edit(p, latest[a.id])
        return p
    write_line(a.reg, make, a.t)

def cmd_start(a):
    try:
        with open(a.reg, "x") as f:
            f.write('{"last_id": 0}\n')
    except FileExistsError:
        raise Refused("a register is there already; nothing was written")

def cmd_add(a):
    if a.due and a.look_at:
        raise Refused("give a date we told the person (--due) or a date to look again (--look-at), not both")
    made = a.t if a.made is None else day(a.made)
    if not made:
        raise Refused("refused: --made is not a real date YYYY-MM-DD")
    due = a.due or a.look_at or (made + datetime.timedelta(days=LOOK_AGAIN_DAYS)).isoformat()
    print(write_line(a.reg, lambda latest, last: {"id": "PRM-%04d" % (last + 1), "when": a.t.isoformat(), "made": made.isoformat(), "to": a.to, "where": a.where, "what": a.what,
        "due": due, "due_kind": "told" if a.due else "ours", "status": "open", "evidence": "", "reason": "", "told": ""}, a.t))

def cmd_redate(a):
    follow(a, lambda p, prev: p.update(due=a.due, reason=a.reason, told=a.told or "", due_kind="told" if a.told else prev["due_kind"]))

def cmd_close(a):
    follow(a, lambda p, prev: p.update(status="kept" if a.kept else "withdrawn", evidence=a.evidence))

def due_lines(latest, t):
    return ["%s %s to %s, due %s (%s): %s" % ("OVERDUE" if day(p["due"]) < t else "DUE", p["id"], clean(p["to"], 80), p["due"],
            "our date" if p["due_kind"] == "ours" else "told", clean(p["what"], 120))
            for p in sorted(latest.values(), key=lambda p: p["id"]) if p["status"] == "open" and day(p["due"]) <= t + datetime.timedelta(days=1)]

def cmd_check(a):
    latest, last, newest = examine(read(a.reg), a.reg)
    rows = ["CLOCK the clock is behind the register (last written %s, today %s)" % (newest, a.t)] if newest and a.t < newest else []
    rows += due_lines(latest, a.t)
    print("\n".join(rows)) if rows else None
    return 1 if rows else 0

ARGS = {"start": ("reg",), "add": ("reg", "--to", "--where", "--what", "--due", "--look-at", "--made"), "redate": ("reg", "id", "--due", "--reason", "--told"),
        "close": ("reg", "id", "--kept", "--withdrawn", "--evidence"), "check": ("reg",)}


def main(argv):
    ap = argparse.ArgumentParser(prog="promises.py", description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    sub = ap.add_subparsers(dest="cmd", required=True)
    for name, args in ARGS.items():
        p = sub.add_parser(name)
        for flag in args:
            p.add_argument(flag, **({"action": "store_true"} if flag in ("--kept", "--withdrawn") else {}))
    try:
        a = ap.parse_args(argv)
        a.t = today()
        if a.cmd == "add" and not (a.to and a.where and a.what) or a.cmd == "close" and a.kept == a.withdrawn or a.cmd == "redate" and not (day(a.due) and a.reason):
            raise Refused("missing or contradictory options")
        return cmd_check(a) if a.cmd == "check" else globals()["cmd_" + a.cmd](a) or 0
    except Refused as e:
        print(e)
        return 2
    except SystemExit as e:
        return 2 if e.code else 0
    except Exception as e:  # a file that cannot be read, or anything unforeseen: never status 1, which means "checked, lines to act on"
        print(f"could not work: {type(e).__name__}: {e}")
        return 2


if __name__ == "__main__":
    sys.exit(main(sys.argv[1:]))
