#!/usr/bin/env python3
"""Keep every promise: a register of what we told a person to expect, a daily check, and a scan for promises never recorded.

    promises.py add REG --to ROLE --where MESSAGE_ID --what TEXT [--due DATE | --look-at DATE]
    promises.py redate REG ID --due DATE --reason TEXT [--told WHERE]
    promises.py close REG ID (--kept | --withdrawn) --evidence TEXT
    promises.py check REG [--sent FILE] [--phrases FILE] [--ignore FILE]
    promises.py ignore FILE KEY --reason TEXT

REG: one JSON object per line, append only, a later line with the same id counts. SENT: the agent's own sent messages, one JSON object per line with
id and text. Exit 0 and silence when all is well; 1 with one line per problem; 2 when a command is refused. Standard library only, no network.
"""
import argparse
import contextlib
import datetime
import fcntl
import hashlib
import json
import os
import re
import sys
import time
import unicodedata

FIELDS = ("id", "when", "to", "where", "what", "due", "due_kind", "status", "evidence", "reason", "told")
LIMITS = {"to": 80, "where": 200, "what": 300, "evidence": 300, "reason": 300, "told": 200}
LOOK_AGAIN_DAYS = 7
DEFAULT_PHRASES = os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "templates", "phrases.json")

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
    """One line of plain text: no control character, no line break, cut to a fixed length."""
    text = re.sub(r"\s+", " ", "".join(" " if unicodedata.category(c)[0] == "C" else c for c in text)).strip()
    return text if len(text) <= limit else text[:limit - 3] + "..."

def strict(text):
    def pairs(items):
        if len(dict(items)) != len(items):
            raise ValueError("a field is given twice")
        return dict(items)
    return json.loads(text, object_pairs_hook=pairs, parse_constant=int)

def line_problem(p):
    if not isinstance(p, dict) or set(p) != set(FIELDS) or not all(isinstance(v, str) for v in p.values()):
        return "needs exactly the fields " + ", ".join(FIELDS) + ", all text"
    if not re.fullmatch(r"PRM-\d{4,}", p["id"]) or p["status"] not in ("open", "kept", "withdrawn") or p["due_kind"] not in ("told", "ours"):
        return "id, status or due_kind is not one of its allowed forms"
    if not (day(p["when"]) and day(p["due"])):
        return "when or due is not a real date YYYY-MM-DD"
    if not all(visible(p[k]) for k in ("to", "where", "what")):
        return "to, where and what need visible text"
    if any(len(p[k]) > n for k, n in LIMITS.items()):
        return "a field is too long: keep a reference, never a copy of a message"
    if any(unicodedata.category(c)[0] == "C" for v in p.values() for c in v):
        return "a field holds a control character"
    if "@" in p["to"] or len(re.findall(r"\d", p["to"])) >= 8:
        return "to is a role or a reference, never an email address or a phone number"
    if p["status"] != "open" and not (visible(p["evidence"]) and p["evidence"].strip() != p["where"].strip()):
        return "a closed promise needs evidence of its own, not the promise"
    if p["status"] == "open" and p["evidence"]:
        return "an open promise has no evidence"

def history_problem(prev, p):
    if prev["status"] != "open":
        return "the promise is closed; a new promise gets a new id"
    if (p["due"], p["due_kind"]) != (prev["due"], prev["due_kind"]):
        if not visible(p["reason"]):
            return "a new date needs a reason"
        if "told" in (prev["due_kind"], p["due_kind"]) and not visible(p["told"]):
            return "a new date that the person was or is told needs a note of where they were told"

def examine(raw):
    """(latest line of each id, highest id number, latest day written). A damaged line stops everything."""
    try:
        text = raw.decode("utf-8")
    except UnicodeDecodeError:
        raise Refused("register line 1: not UTF-8 text")
    if text and not text.endswith("\n"):
        raise Refused("register line %d: cut off, there is no end of line" % (text.count("\n") + 1))
    latest, newest = {}, None
    for n, row in enumerate(text.split("\n")[:-1], 1):
        try:
            p = strict(row)
        except ValueError as e:
            raise Refused("register line %d: not strict JSON: %s" % (n, clean(str(e), 60)))
        why = line_problem(p) or (history_problem(latest[p["id"]], p) if p.get("id") in latest else None)
        if why or (newest and day(p["when"]) < newest):
            raise Refused("register line %d: %s" % (n, why or "written before the line above it"))
        latest[p["id"]], newest = p, day(p["when"])
    return latest, max([int(k[4:]) for k in latest], default=0), newest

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


def append(path, raw, row):
    """Add a line under the lock, only if the file is still exactly as it was read; False if it changed."""
    with lock(path):
        if read(path) != raw:
            return False
        with open(path, "ab") as f:
            f.write(row.encode("utf-8"))
            f.flush()
            os.fsync(f.fileno())
        return True


def write_line(path, make):
    """make(latest, top) returns the new line as a dict; it is read again, up to three times, if another writer got there first."""
    for _ in range(3):
        raw = read(path)
        latest, top, newest = examine(raw)
        if newest and today() < newest:
            raise Refused("the clock is behind the register (last written %s, today %s); nothing was written" % (newest, today()))
        p = make(latest, top)
        why = line_problem(p) or (history_problem(latest[p["id"]], p) if p["id"] in latest else None)
        if why:
            raise Refused("refused: " + why)
        if append(path, raw, json.dumps(p, ensure_ascii=False) + "\n"):
            return p["id"]
    raise Refused("the register kept changing under us; nothing was written, try again")

def follow(a, edit):
    def make(latest, top):
        if a.id not in latest:
            raise Refused("no such promise")
        p = dict(latest[a.id], when=today().isoformat(), reason="", told="")
        edit(p, latest[a.id])
        return p
    write_line(a.reg, make)

def cmd_add(a):
    t = today()
    due = a.due or a.look_at or (t + datetime.timedelta(days=LOOK_AGAIN_DAYS)).isoformat()
    print(write_line(a.reg, lambda latest, top: {"id": "PRM-%04d" % (top + 1), "when": t.isoformat(), "to": a.to, "where": a.where, "what": a.what, "due": due,
                                                  "due_kind": "told" if a.due else "ours", "status": "open", "evidence": "", "reason": "", "told": ""}))

def cmd_redate(a):
    follow(a, lambda p, prev: p.update(due=a.due, reason=a.reason, told=a.told or "", due_kind="told" if a.told else prev["due_kind"]))

def cmd_close(a):
    follow(a, lambda p, prev: p.update(status="kept" if a.kept else "withdrawn", evidence=a.evidence))

def due_lines(latest):
    rows = []
    for pid in sorted(latest):
        p = latest[pid]
        if p["status"] == "open" and day(p["due"]) <= today() + datetime.timedelta(days=1):
            rows.append("%s %s to %s, due %s (%s): %s" % ("OVERDUE" if day(p["due"]) < today() else "DUE", pid, clean(p["to"], 80), p["due"],
                        "our date" if p["due_kind"] == "ours" else "told", clean(p["what"], 120)))
    return rows

def words(text):
    return re.findall(r"[^\W_]+(?:'[^\W_]+)*", text.lower().replace("’", "'"))

def load_phrases(path):
    try:
        data = strict(open(path, encoding="utf-8").read())
        ok = isinstance(data, dict) and data and all(isinstance(v, dict) and set(v) == {"phrases", "negations"} and all(isinstance(v[k], list) and v[k]
                 and all(visible(x) for x in v[k]) for k in v) for v in data.values())
    except (OSError, ValueError):
        ok = False
    if not ok:
        raise Refused("phrase file: needs languages, each with phrases and negations (lists of words)")
    return [([words(x) for x in v["phrases"]], {x.lower() for x in v["negations"]}) for v in data.values()]

REPLY_HEADER = re.compile(r"^\s*(?:on .{0,200} wrote:|-{2,}\s*(?:original|forwarded) message.*|from:.*|von:.*|am .{0,200} schrieb.*)$", re.I)
QUOTED = re.compile(r'"[^"\n]*"|“[^”\n]*”|„[^“”\n]*[“”]|«[^»\n]*»')

def promises_in(text, phrases):
    """The sentences of our own text that look like a promise: not quoted, not a question, not negated."""
    kept = []
    for row in text.splitlines():
        if REPLY_HEADER.match(row):
            break
        if not row.lstrip().startswith(">"):
            kept.append(row)
    text = QUOTED.sub(" ", "\n".join(kept))
    text = "".join(c for c in unicodedata.normalize("NFKC", text) if unicodedata.category(c) != "Cf")
    found = []
    for sentence in re.split(r"(?<=[.!?;])\s+|\n+", text):
        tokens = words(sentence)
        if not sentence.rstrip().endswith("?") and any(
                tokens[i:i + len(ph)] == ph and not any(w in neg or w.endswith("n't") and "n't" in neg for w in tokens[i:i + len(ph) + 3])
                for phrase_list, neg in phrases for ph in phrase_list for i in range(len(tokens) - len(ph) + 1)):
            found.append(sentence)
    return found

KEY = re.compile(r"[A-Za-z0-9._:@/+=-]{1,120}#[0-9a-f]{12}")
ID = re.compile(r"[A-Za-z0-9._:@/+=-]{1,120}")

def scan_lines(sent, phrases_path, ignore_path, latest):
    phrases = load_phrases(phrases_path or DEFAULT_PHRASES)
    rows, ignored = [], set()
    for n, row in enumerate(read(ignore_path).decode("utf-8", "replace").split("\n") if ignore_path else [], 1):
        key, _, reason = row.partition("\t")
        if row and not (KEY.fullmatch(key) and visible(reason)):
            rows.append("ignore file line %d: needs a key, a tab and a reason" % n)
        ignored.add(key)
    try:
        raw = open(sent, "rb").read().decode("utf-8")
    except (OSError, UnicodeDecodeError):
        return rows + ["sent file: cannot read it"]
    recorded = {}
    for p in latest.values():
        recorded[p["where"]] = recorded.get(p["where"], 0) + 1
    for n, row in enumerate(raw.split("\n"), 1):
        if not row.strip():
            continue
        try:
            m = strict(row)
            assert isinstance(m["id"], str) and ID.fullmatch(m["id"]) and isinstance(m["text"], str)
        except (ValueError, KeyError, TypeError, AssertionError):
            rows.append("sent file line %d: needs an id of plain characters and a text, as strict JSON" % n)
            continue
        hits = {}
        for s in promises_in(m["text"], phrases):
            key = "%s#%s" % (m["id"], hashlib.sha256(" ".join(words(s)).encode("utf-8")).hexdigest()[:12])
            if key not in ignored:
                hits.setdefault(key, s)
        if len(hits) > recorded.get(m["id"], 0):
            rows += ["UNRECORDED %s: %s" % (k, clean(s)) for k, s in hits.items()]
    return rows

def cmd_check(a):
    latest, top, newest = examine(read(a.reg))
    rows = ["CLOCK the clock is behind the register (last written %s, today %s)" % (newest, today())] if newest and today() < newest else []
    rows += due_lines(latest)
    rows += scan_lines(a.sent, a.phrases, a.ignore, latest) if a.sent else []
    print("\n".join(rows)) if rows else None
    return 1 if rows else 0

def cmd_ignore(a):
    if not KEY.fullmatch(a.key) or not visible(a.reason) or re.search(r"[\t\n]", a.reason):
        raise Refused("needs a key as printed by the check and a reason on one line")
    with lock(a.file), open(a.file, "ab") as f:
        f.write(("%s\t%s\n" % (a.key, a.reason)).encode("utf-8"))

ARGS = {"add": ("reg", "--to", "--where", "--what", "--due", "--look-at"), "redate": ("reg", "id", "--due", "--reason", "--told"),
        "close": ("reg", "id", "--kept", "--withdrawn", "--evidence"), "check": ("reg", "--sent", "--phrases", "--ignore"), "ignore": ("file", "key", "--reason")}


def main(argv):
    ap = argparse.ArgumentParser(prog="promises.py", description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    sub = ap.add_subparsers(dest="cmd", required=True)
    for name, args in ARGS.items():
        p = sub.add_parser(name)
        for flag in args:
            p.add_argument(flag, **({"action": "store_true"} if flag in ("--kept", "--withdrawn") else {}))
    try:
        a = ap.parse_args(argv)
        if a.cmd == "add" and not (a.to and a.where and a.what) or a.cmd == "close" and a.kept == a.withdrawn or a.cmd == "redate" and not (day(a.due) and a.reason):
            raise Refused("missing or contradictory options")
        return cmd_check(a) if a.cmd == "check" else globals()["cmd_" + a.cmd](a) or 0
    except Refused as e:
        print(e)
        return 2
    except SystemExit as e:
        return 2 if e.code else 0


if __name__ == "__main__":
    sys.exit(main(sys.argv[1:]))
