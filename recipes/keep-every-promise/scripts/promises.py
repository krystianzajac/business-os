#!/usr/bin/env python3
"""Keep every promise: a register of what we told a person to expect, with a daily check and a scan for promises never recorded.

    python3 -I -B promises.py add REG --to ROLE --where MESSAGE_ID --what TEXT [--due DATE | --look-at DATE] [--made-at DATE] [--draft]
    python3 -I -B promises.py approve REG ID --by ROLE
    python3 -I -B promises.py redate REG ID --due DATE --reason TEXT [--told WHERE]
    python3 -I -B promises.py close REG ID (--kept | --withdrawn) --evidence TEXT
    python3 -I -B promises.py due REG [--ahead DAYS]
    python3 -I -B promises.py scan REG --sent FILE [--phrases FILE] [--ignore FILE]
    python3 -I -B promises.py ignore --ignore FILE KEY --reason TEXT
    python3 -I -B promises.py check REG [--sent FILE] [--phrases FILE] [--ignore FILE] [--ahead DAYS]
    python3 -I -B promises.py erase REG --before DATE [--yes]

REG is a text file, one JSON object per line, append only: a later line with the same id replaces the earlier one. Fields:
id, recorded, made_at, to, where, what, due, due_kind (told or ours), status (draft, open, kept, withdrawn), evidence, reason, told,
approved_by. A line of an erased promise holds only id, recorded and status "erased". The sent file (the agent's own sent messages,
exported by the business) is one JSON object per line: id, text, and optionally sent.

Exit 0 and no output when all is well; exit 1 with one line per problem; exit 2 when a command is refused (nothing was written).
Standard library only. It reads and writes the files named on the command line and nothing else: no network.
"""
import argparse
import datetime
import fcntl
import hashlib
import json
import os
import re
import sys
import tempfile
import time
import unicodedata

FIELDS = ("id", "recorded", "made_at", "to", "where", "what", "due", "due_kind", "status", "evidence", "reason", "told", "approved_by")
LIMITS = {"to": 80, "where": 200, "what": 300, "evidence": 300, "reason": 300, "told": 200, "approved_by": 80}
STATUS = ("draft", "open", "kept", "withdrawn")
CLOSED = ("kept", "withdrawn")
MOVES = {"draft": ("draft", "open", "withdrawn"), "open": ("open", "kept", "withdrawn")}
COMMANDS = ("add", "approve", "redate", "close", "due", "scan", "ignore", "check", "erase")
LOOK_AGAIN_DAYS = 7
SHOWN = 160
# The checks that matter. A test removes one at a time and the case it guards must then fail.
SAFEGUARDS = {"lock", "unchanged", "clock", "final", "immutable", "redate", "negation", "question", "quoted", "quotes", "reply_tail", "clean"}
LOCK_WAIT = 10          # seconds to wait for another writer; a test sets 0
BEFORE_WRITE = None     # a test calls something here, between reading and writing
DEFAULT_PHRASES = os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "templates", "phrases.json")


class Refused(Exception):
    pass


def today():
    return datetime.datetime.now(datetime.timezone.utc).date()


# ---- reading and checking the register ----

def day(value):
    if isinstance(value, str) and re.fullmatch(r"\d{4}-\d{2}-\d{2}", value):
        try:
            return datetime.date.fromisoformat(value)
        except ValueError:
            return None
    return None


def visible(value):
    return isinstance(value, str) and any(unicodedata.category(c)[0] in "LN" and c not in "ᅟᅠㅤﾠ" for c in value)


def clean(text, limit=SHOWN):
    """One line of plain text: no control or format character, no line break, cut to a fixed length."""
    if "clean" not in SAFEGUARDS:
        return text[:limit]
    text = "".join(" " if unicodedata.category(c)[0] == "C" or c in "  " else c for c in text)
    text = re.sub(r"\s+", " ", text).strip()
    return text if len(text) <= limit else text[:limit - 3] + "..."


def pairs(items):
    found = dict(items)
    if len(found) != len(items):
        raise ValueError("a field is given twice")
    return found


def refuse_constant(name):
    raise ValueError(name + " is not a number")


def parse(raw):
    """(entries, problems): entries are (line number, dict); a damaged line is a problem and is left out."""
    entries, problems = [], []
    try:
        text = raw.decode("utf-8")
    except UnicodeDecodeError as e:
        return [], ["register line 1: the file is not UTF-8 text (byte %d)" % e.start]
    if text and not text.endswith("\n"):
        problems.append("register line %d: cut off, there is no end of line" % (text.count("\n") + 1))
    for n, row in enumerate(text.split("\n")[:-1] if text.endswith("\n") or not text else text.split("\n"), 1):
        try:
            obj = json.loads(row, object_pairs_hook=pairs, parse_constant=refuse_constant)
        except ValueError as e:
            problems.append("register line %d: not strict JSON: %s" % (n, clean(str(e), 60)))
            continue
        if not isinstance(obj, dict):
            problems.append("register line %d: not an object" % n)
            continue
        entries.append((n, obj))
    return entries, problems


def line_problems(p, first):
    """What is wrong with one line by itself."""
    if p.get("status") == "erased":
        return [] if set(p) == {"id", "recorded", "status"} and re.fullmatch(r"PRM-\d{4,}", str(p["id"])) and day(p["recorded"]) else ["an erased line holds only id, recorded and status"]
    if set(p) != set(FIELDS):
        return ["needs exactly the fields " + ", ".join(FIELDS)]
    if not all(isinstance(p[k], str) for k in FIELDS):
        return ["every field is text"]
    errs = []
    if not re.fullmatch(r"PRM-\d{4,}", p["id"]):
        errs.append("id is not PRM- and at least four digits")
    errs += ["%s is not a real date YYYY-MM-DD" % k for k in ("recorded", "made_at", "due") if not day(p[k])]
    if p["status"] not in STATUS:
        errs.append("status is not draft, open, kept or withdrawn")
    if p["due_kind"] not in ("told", "ours"):
        errs.append("due_kind is not told or ours")
    for k in ("to", "where", "what"):
        if not visible(p[k]):
            errs.append("%s is not visible text" % k)
    for k, n in LIMITS.items():
        if len(p[k]) > n:
            errs.append("%s is longer than %d characters: keep a reference, never a copy of the message" % (k, n))
    if any(unicodedata.category(c)[0] == "C" for k in FIELDS for c in p[k]):
        errs.append("a field holds a control character or a line break")
    if "@" in p["to"] or len(re.findall(r"\d", p["to"])) >= 8:
        errs.append("to is a role or a reference, never an email address or a phone number")
    if all(day(p[k]) for k in ("recorded", "made_at", "due")) and not day(p["made_at"]) <= day(p["recorded"]):
        errs.append("made_at is after recorded")
    if day(p["made_at"]) and day(p["due"]) and day(p["due"]) < day(p["made_at"]):
        errs.append("due is before made_at")
    if p["status"] in CLOSED:
        if not visible(p["evidence"]) or p["evidence"].strip() == p["where"].strip():
            errs.append("a closed promise needs evidence of its own: the message that kept it or told the person it is withdrawn, not the promise")
    elif p["evidence"]:
        errs.append("an open promise has no evidence yet")
    if first and p["status"] not in ("draft", "open"):
        errs.append("a promise starts as draft or open")
    return errs


def history_problems(prev, p):
    """What is wrong with a later line for an id, given the line before it."""
    errs = []
    if "final" in SAFEGUARDS and prev["status"] in CLOSED:
        return ["the promise is closed; a new promise is a new line with a new id"]
    if "immutable" in SAFEGUARDS:
        errs += ["%s changed; it never does" % k for k in ("made_at", "to", "where", "what") if p[k] != prev[k]]
    if p["status"] not in MOVES.get(prev["status"], ()) and "final" in SAFEGUARDS:
        errs.append("status goes from %s to %s" % (prev["status"], p["status"]))
    if prev["status"] == "draft" and p["status"] == "open" and not visible(p["approved_by"]):
        errs.append("a draft becomes open only when approved_by names a role")
    if prev["status"] == "open" and p["status"] != "draft" and p["approved_by"] != prev["approved_by"]:
        errs.append("approved_by changed")
    moved = (p["due"], p["due_kind"]) != (prev["due"], prev["due_kind"])
    if moved and "redate" in SAFEGUARDS:
        if p["status"] in CLOSED:
            errs.append("a promise is closed with its date as it was")
        if not visible(p["reason"]):
            errs.append("re-dated without a reason")
        if prev["due_kind"] == "told" and (p["due_kind"] != "told" or not visible(p["told"])):
            errs.append("re-dated without a note of where the person was told")
        if prev["due_kind"] == "ours" and p["due_kind"] == "told" and not visible(p["told"]):
            errs.append("a date marked told needs a note of where the person was told")
    return errs


def examine(raw):
    """(problems, latest line of each id, highest id number, latest recorded date)."""
    entries, problems = parse(raw)
    latest, order, newest, top = {}, [], None, 0
    for n, p in entries:
        errs = line_problems(p, p.get("id") not in latest) if isinstance(p, dict) else []
        pid = p.get("id")
        if not errs and pid in latest:
            if latest[pid].get("status") == "erased" or p["status"] == "erased":
                errs = ["an erased promise has no other line"]
            else:
                errs = history_problems(latest[pid], p)
        if not errs and "clock" in SAFEGUARDS and newest and day(p["recorded"]) < newest:
            errs = ["recorded is earlier than the line before it"]
        if errs:
            problems += ["register line %d: %s" % (n, e) for e in errs]
            continue
        if pid not in latest:
            order.append(pid)
        latest[pid] = p
        newest = day(p["recorded"])
    ids = sorted(int(k[4:]) for k in latest)
    if ids and ids != list(range(1, ids[-1] + 1)):
        problems.append("register: ids are not PRM-0001 to PRM-%04d each once: a line was removed" % ids[-1])
    return problems, latest, (ids[-1] if ids else 0), max((day(p["recorded"]) for p in latest.values()), default=None)


# ---- writing, one writer at a time ----

def read(path):
    try:
        with open(path, "rb") as f:
            return f.read()
    except FileNotFoundError:
        return b""


class Lock:
    def __init__(self, path):
        self.path = path + ".lock"

    def __enter__(self):
        if "lock" not in SAFEGUARDS:
            return self
        self.fd = os.open(self.path, os.O_CREAT | os.O_RDWR, 0o600)
        waited = 0
        while True:
            try:
                fcntl.flock(self.fd, fcntl.LOCK_EX | fcntl.LOCK_NB)
                return self
            except OSError:
                if waited >= LOCK_WAIT:
                    os.close(self.fd)
                    raise Refused("the register is busy: another writer holds it; nothing was written")
                time.sleep(1)
                waited += 1

    def __exit__(self, *a):
        if "lock" in SAFEGUARDS:
            os.close(self.fd)


def change(path, make, rewrite=False):
    """Run make(raw, latest, top, newest) -> (new lines, result) under the lock; write only if the file is still as it was read."""
    with Lock(path):
        for _ in range(3):
            raw = read(path)
            problems, latest, top, newest = examine(raw)
            if problems:
                raise Refused("the register is damaged, nothing was written:\n" + "\n".join(problems))
            if newest and "clock" in SAFEGUARDS and today() < newest:
                raise Refused("the clock is behind the register (last recorded %s, today %s); nothing was written" % (newest, today()))
            out, result = make(raw, latest, top)
            if BEFORE_WRITE:
                BEFORE_WRITE()
            if "unchanged" in SAFEGUARDS and read(path) != raw:
                continue
            if rewrite:
                fd, tmp = tempfile.mkstemp(dir=os.path.dirname(os.path.abspath(path)), prefix=".promises-")
                with os.fdopen(fd, "wb") as f:
                    f.write(out.encode("utf-8"))
                    f.flush()
                    os.fsync(f.fileno())
                os.replace(tmp, path)
            else:
                with open(path, "ab") as f:
                    f.write(out.encode("utf-8"))
                    f.flush()
                    os.fsync(f.fileno())
            return result
        raise Refused("the register kept changing under us; nothing was written, try again")


def dump(p):
    return json.dumps({k: p[k] for k in (FIELDS if p.get("status") != "erased" else ("id", "recorded", "status"))}, ensure_ascii=False) + "\n"


def need(latest, pid):
    if pid not in latest or latest[pid].get("status") == "erased":
        raise Refused("no such promise: " + clean(str(pid), 20))
    return latest[pid]


def append_line(path, build):
    """Add one line made by build(latest, top), after checking it as a whole."""
    def make(raw, latest, top):
        p = build(latest, top)
        errs = line_problems(p, p["id"] not in latest)
        if p["id"] in latest and not errs:
            errs = history_problems(latest[p["id"]], p)
        if errs:
            raise Refused("refused: " + "; ".join(errs))
        return dump(p), p["id"]
    return change(path, make)


# ---- the commands that change the register ----

def cmd_add(a):
    t = today()
    made = day(a.made_at) if a.made_at else t
    if not made or made > t:
        raise Refused("made_at is not a real date up to today")
    if a.due and a.look_at:
        raise Refused("give a date we told the person (--due) or a date to look again (--look-at), not both")
    due = a.due or a.look_at or (t + datetime.timedelta(days=LOOK_AGAIN_DAYS)).isoformat()

    def build(latest, top):
        return {"id": "PRM-%04d" % (top + 1), "recorded": t.isoformat(), "made_at": made.isoformat(), "to": a.to, "where": a.where, "what": a.what,
                "due": due, "due_kind": "told" if a.due else "ours", "status": "draft" if a.draft else "open", "evidence": "", "reason": "", "told": "", "approved_by": ""}
    print(append_line(a.reg, build))


def follow(a, edit):
    def build(latest, top):
        prev = need(latest, a.id)
        p = dict(prev, recorded=today().isoformat(), reason="", told="")
        edit(p, prev)
        return p
    append_line(a.reg, build)


def cmd_approve(a):
    def edit(p, prev):
        if prev["status"] != "draft":
            raise Refused("only a draft needs approval")
        p.update(status="open", approved_by=a.by)
    follow(a, edit)


def cmd_redate(a):
    def edit(p, prev):
        if day(a.due) is None:
            raise Refused("--due is not a real date YYYY-MM-DD")
        p.update(due=a.due, reason=a.reason, told=a.told or "", due_kind="told" if a.told else prev["due_kind"])
    follow(a, edit)


def cmd_close(a):
    def edit(p, prev):
        p.update(status="kept" if a.kept else "withdrawn", evidence=a.evidence)
    follow(a, edit)


def cmd_erase(a):
    limit = day(a.before)
    if not limit:
        raise Refused("--before is not a real date YYYY-MM-DD")

    def make(raw, latest, top):
        gone = [k for k, p in latest.items() if p["status"] in CLOSED and day(p["recorded"]) < limit]
        if not a.yes:
            return "", gone
        entries, _ = parse(raw)
        seen, out = set(), []
        for n, p in entries:
            if p["id"] not in gone:
                out.append(dump(p))
            elif p["id"] not in seen:
                seen.add(p["id"])
                out.append(dump({"id": p["id"], "recorded": p["recorded"], "status": "erased"}))
        return "".join(out), gone
    gone = change(a.reg, make, rewrite=a.yes)
    print(("would erase " if not a.yes else "erased ") + " ".join(sorted(gone)))


# ---- the daily check ----

def due_lines(latest, ahead):
    t = today()
    rows = []
    for pid in sorted(latest):
        p = latest[pid]
        if p["status"] not in ("draft", "open"):
            continue
        late, soon = day(p["due"]) < t, day(p["due"]) <= t + datetime.timedelta(days=ahead)
        if soon:
            rows.append("%s %s%s to %s, due %s (%s): %s" % ("OVERDUE" if late else "DUE", pid, " (draft)" if p["status"] == "draft" else "",
                        clean(p["to"], 80), p["due"], "our date" if p["due_kind"] == "ours" else "told", clean(p["what"], 120)))
    return rows


def register_lines(path, ahead):
    problems, latest, top, newest = examine(read(path))
    rows = list(problems)
    if newest and "clock" in SAFEGUARDS and today() < newest:
        rows.append("CLOCK the clock is behind the register (last recorded %s, today %s)" % (newest, today()))
    return rows + due_lines(latest, ahead), latest


# ---- the scan of our own sent messages ----

def load_phrases(path):
    try:
        data = json.loads(open(path, encoding="utf-8").read(), object_pairs_hook=pairs, parse_constant=refuse_constant)
    except (OSError, ValueError) as e:
        raise Refused("phrase file: " + clean(str(e), 80))
    if not isinstance(data, dict) or not data:
        raise Refused("phrase file: needs languages as an object")
    out = []
    for lang, v in data.items():
        ok = isinstance(v, dict) and set(v) == {"phrases", "negations"} and all(isinstance(v[k], list) and v[k] and all(visible(x) for x in v[k]) for k in v)
        if not ok:
            raise Refused("phrase file: %s needs phrases and negations, each a list of words" % clean(str(lang), 20))
        out.append(([words(x) for x in v["phrases"]], {x.lower() for x in v["negations"]}))
    return out


def words(text):
    return re.findall(r"[^\W_]+(?:'[^\W_]+)*", text.lower().replace("’", "'").replace("‘", "'"))


ENDS = re.compile(r"^\s*(?:on .{0,200} wrote:|-{2,}\s*original message.*|-{2,}\s*forwarded message.*|from:.*|von:.*|am .{0,200} schrieb.*)$", re.I)
QUOTED_SPAN = re.compile(r'"[^"\n]*"|“[^”\n]*”|„[^“”\n]*[“”]|«[^»\n]*»')


def own_text(text):
    """Only what we wrote: no quoted lines, no earlier message below a reply header, no text between quotation marks."""
    kept = []
    for row in text.splitlines():
        if "reply_tail" in SAFEGUARDS and ENDS.match(row):
            break
        if "quoted" in SAFEGUARDS and row.lstrip().startswith(">"):
            continue
        kept.append(row)
    text = "\n".join(kept)
    return QUOTED_SPAN.sub(" ", text) if "quotes" in SAFEGUARDS else text


def promises_in(text, phrases):
    """The sentences of our own text that look like a promise."""
    found = []
    for sentence in re.split(r"(?<=[.!?;])\s+|\n+", unicodedata.normalize("NFKC", own_text("".join(c for c in text if unicodedata.category(c) != "Cf")))):
        if not sentence.strip() or ("question" in SAFEGUARDS and sentence.rstrip().endswith("?")):
            continue
        tokens = words(sentence)
        for phrase_list, negations in phrases:
            for phrase in phrase_list:
                n = len(phrase)
                for i in range(len(tokens) - n + 1):
                    if tokens[i:i + n] == phrase:
                        near = tokens[i:i + n + 3]
                        if "negation" in SAFEGUARDS and any(w in negations or (w.endswith("n't") and "n't" in negations) for w in near):
                            continue
                        found.append(sentence)
                        break
                else:
                    continue
                break
            else:
                continue
            break
    return found


KEY = re.compile(r"[A-Za-z0-9._:@/+=-]{1,120}#[0-9a-f]{12}")
ID = re.compile(r"[A-Za-z0-9._:@/+=-]{1,120}")


def sentence_key(mid, sentence):
    return "%s#%s" % (mid, hashlib.sha256(" ".join(words(sentence)).encode("utf-8")).hexdigest()[:12])


def read_ignored(path):
    rows, keys = [], set()
    if not path or not os.path.isfile(path):
        return rows, keys
    for n, row in enumerate(read(path).decode("utf-8", "replace").split("\n"), 1):
        if not row:
            continue
        key, _, reason = row.partition("\t")
        if not KEY.fullmatch(key) or not visible(reason):
            rows.append("ignore file line %d: needs a key, a tab and a reason" % n)
        else:
            keys.add(key)
    return rows, keys


def scan_lines(sent, phrases_path, ignore_path, latest):
    phrases = load_phrases(phrases_path or DEFAULT_PHRASES)
    rows, ignored = read_ignored(ignore_path)
    try:
        raw = open(sent, "rb").read().decode("utf-8")
    except (OSError, UnicodeDecodeError) as e:
        return rows + ["sent file: cannot read it (%s)" % clean(type(e).__name__, 40)]
    recorded = {}
    for p in latest.values():
        if p["status"] != "erased":
            recorded[p["where"]] = recorded.get(p["where"], 0) + 1
    for n, row in enumerate(raw.split("\n"), 1):
        if not row.strip():
            continue
        try:
            m = json.loads(row, object_pairs_hook=pairs, parse_constant=refuse_constant)
        except ValueError:
            rows.append("sent file line %d: not strict JSON" % n)
            continue
        if not (isinstance(m, dict) and isinstance(m.get("id"), str) and ID.fullmatch(m["id"]) and isinstance(m.get("text"), str)):
            rows.append("sent file line %d: needs an id of plain characters and a text" % n)
            continue
        hits = {}
        for s in promises_in(m["text"], phrases):
            k = sentence_key(m["id"], s)
            if k not in ignored:
                hits.setdefault(k, s)
        if len(hits) > recorded.get(m["id"], 0):
            rows += ["UNRECORDED %s: %s" % (k, clean(s)) for k, s in hits.items()]
    return rows


# ---- the command line ----

def parser():
    ap = argparse.ArgumentParser(prog="promises.py", description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    sub = ap.add_subparsers(dest="cmd", required=True)

    def command(name, *args, reg=True):
        p = sub.add_parser(name)
        if reg:
            p.add_argument("reg")
        for a in args:
            flag, kw = (a, {}) if isinstance(a, str) else a
            p.add_argument(flag, **kw)
        return p
    command("add", "--to", "--where", "--what", "--made-at", "--due", "--look-at", ("--draft", {"action": "store_true"})).set_defaults(to=None)
    command("approve", "id", "--by")
    command("redate", "id", "--due", "--reason", "--told")
    close = command("close", "id", "--evidence")
    group = close.add_mutually_exclusive_group(required=True)
    group.add_argument("--kept", action="store_true")
    group.add_argument("--withdrawn", action="store_true")
    command("due", ("--ahead", {"type": int, "default": 1}))
    for name in ("scan", "check"):
        command(name, "--sent", "--phrases", "--ignore", ("--ahead", {"type": int, "default": 1}))
    command("ignore", "key", "--ignore", "--reason", reg=False)
    command("erase", "--before", ("--yes", {"action": "store_true"}))
    return ap


def run(a):
    if a.cmd in ("add", "approve", "redate", "close", "erase"):
        globals()["cmd_" + a.cmd](a)
        return 0
    if a.cmd == "ignore":
        if not KEY.fullmatch(a.key or "") or not visible(a.reason) or not a.ignore or "\n" in a.reason or "\t" in a.reason:
            raise Refused("needs --ignore FILE, a key as printed by the scan and a reason on one line")
        with Lock(a.ignore):
            with open(a.ignore, "ab") as f:
                f.write(("%s\t%s\n" % (a.key, a.reason)).encode("utf-8"))
        return 0
    ahead = getattr(a, "ahead", 1)
    if a.cmd == "due":
        rows, _ = register_lines(a.reg, ahead)
        rows = [r for r in rows if r.split()[0] in ("OVERDUE", "DUE")]
    else:
        rows, latest = register_lines(a.reg, ahead)
        if a.cmd == "scan":
            rows = []
        if a.sent:
            rows += scan_lines(a.sent, a.phrases, a.ignore, latest)
        elif a.cmd == "scan":
            raise Refused("scan needs --sent FILE")
    print("\n".join(rows)) if rows else None
    return 1 if rows else 0


def main(argv):
    try:
        a = parser().parse_args(argv)
        if a.cmd == "add" and not (a.to and a.where and a.what):
            raise Refused("add needs --to, --where and --what")
        return run(a)
    except Refused as e:
        print(e)
        return 2
    except SystemExit as e:
        return 2 if e.code else 0


if __name__ == "__main__":
    sys.exit(main(sys.argv[1:]))
