#!/usr/bin/env python3
"""Know what nobody is watching: read the list of what an always-on agent depends on, print the gaps and the rows whose last good result is too old.

    watched.py check LIST

LIST: a text file, one JSON object per line, one line per row, with exactly these fields: name, kind, owner, check, max_age_hours (a whole number),
last_good, last_fired (a time like 2027-03-01T08:00:00Z, or "" for none), action. An empty check is a gap. The script reads this one file and sends nothing.
Exit 0 and silence when every row has a check, a recent good result and a check seen to fire; 1 with one line per problem and a last line with the counts;
2 when the list cannot be read or a row is damaged (the line is named).
"""
import datetime
import json
import re
import sys
import unicodedata

KINDS = ("model", "fallback", "credential", "credit", "quota", "backup", "job", "memory", "channel", "monitor", "cost")
FIELDS = ("name", "kind", "owner", "check", "max_age_hours", "last_good", "last_fired", "action")
FALLBACK_HOURS = 2
SKEW = datetime.timedelta(minutes=5)  # two clocks may differ this much; a time further ahead is reported


class Refused(Exception):
    pass


def now():
    return datetime.datetime.now(datetime.timezone.utc)

def stamp(value):
    if isinstance(value, str) and re.fullmatch(r"\d{4}-\d\d-\d\dT\d\d:\d\d:\d\dZ", value):
        try:
            return datetime.datetime.strptime(value, "%Y-%m-%dT%H:%M:%SZ").replace(tzinfo=datetime.timezone.utc)
        except ValueError:
            return None

def visible(value):
    return isinstance(value, str) and any(unicodedata.category(c)[0] in "LN" and c not in "ᅟᅠㅤﾠ" for c in value)

def clean(text, limit=100):
    text = re.sub(r"\s+", " ", "".join(" " if unicodedata.category(c)[0] == "C" else c for c in text)).strip()
    return text if len(text) <= limit else text[:limit - 3] + "..."

def strict(text):
    def pairs(items):
        if len(dict(items)) != len(items):
            raise ValueError("a field is given twice")
        return dict(items)
    return json.loads(text, object_pairs_hook=pairs, parse_constant=int)

def row_problem(r):
    if not isinstance(r, dict) or set(r) != set(FIELDS):
        return "needs exactly the fields " + ", ".join(FIELDS)
    if not all(isinstance(r[k], str) for k in FIELDS if k != "max_age_hours") or type(r["max_age_hours"]) is not int or r["max_age_hours"] < 0:
        return "all fields are text except max_age_hours, a whole number of hours"
    if r["kind"] not in KINDS:
        return "kind is one of " + ", ".join(KINDS)
    if not all(visible(r[k]) for k in ("name", "owner", "action")):
        return "name, owner and action need visible text: who looks, and what the person does"
    if any(unicodedata.category(c)[0] == "C" for k in FIELDS if k != "max_age_hours" for c in r[k]):
        return "a field holds a control character"
    if any(r[k] and not stamp(r[k]) for k in ("last_good", "last_fired")):
        return "last_good and last_fired are empty or a time like 2027-03-01T08:00:00Z"
    if r["check"] and (not visible(r["check"]) or r["max_age_hours"] < 1):
        return "a check needs visible text and a limit of at least one hour"
    if r["check"] and r["kind"] == "fallback" and r["max_age_hours"] > FALLBACK_HOURS:
        return "a fallback counts only with a call in the last %d hours, so its limit cannot be longer" % FALLBACK_HOURS

def read(path):
    try:
        with open(path, "rb") as f:
            raw = f.read()
        text = raw.decode("utf-8")
    except FileNotFoundError:
        raise Refused("no list at %s" % path)
    except UnicodeDecodeError as e:
        raise Refused("list line %d: not UTF-8 text" % (raw.count(b"\n", 0, e.start) + 1))
    if not text.endswith("\n"):
        raise Refused("list line %d: cut off, there is no end of line" % (text.count("\n") + 1))
    rows, names = [], set()
    for n, line in enumerate(text.split("\n")[:-1], 1):
        try:
            r = strict(line)
        except ValueError as e:
            raise Refused("list line %d: not strict JSON: %s" % (n, clean(str(e), 60)))
        why = row_problem(r) or ("the name is used twice" if r["name"] in names else None)
        if why:
            raise Refused("list line %d: %s" % (n, why))
        names.add(r["name"])
        rows.append(r)
    return rows

def problems(rows, t):
    out, gaps, old, unproven, clock = [], 0, 0, 0, 0
    for r in rows:
        who = "%s (%s), owner %s" % (clean(r["name"], 60), r["kind"], clean(r["owner"], 40))
        good, fired = stamp(r["last_good"]), stamp(r["last_fired"])
        if not r["check"]:
            gaps += 1
            out.append("GAP %s: no check. Then: %s" % (who, clean(r["action"])))
            continue
        for field, when in (("last_good", good), ("last_fired", fired)):  # each time is judged by itself: a wrong one never hides the other
            if when and when > t + SKEW:
                clock += 1
                out.append("CLOCK %s: %s is in the future, so the clock or the list is wrong. Then: %s" % (who, field, clean(r["action"])))
        if not good or t - good > datetime.timedelta(hours=r["max_age_hours"]):
            old += 1
            age = "no good result recorded" if not good else "last good result %d hours ago" % int((t - good).total_seconds() // 3600)
            out.append("OLD %s: %s, too old after %d hours. Then: %s" % (who, age, r["max_age_hours"], clean(r["action"])))
        if not fired:
            unproven += 1
            out.append("UNPROVEN %s: its check was never seen to fire; break the thing on purpose in a safe place and see who hears" % who)
    if out:
        out.append("ROWS %d, GAPS %d, OLD %d, UNPROVEN %d, CLOCK %d" % (len(rows), gaps, old, unproven, clock))
    return out

def main(argv):
    try:
        if len(argv) != 2 or argv[0] != "check":
            raise Refused("usage: watched.py check LIST")
        lines = problems(read(argv[1]), now())
        print("\n".join(lines)) if lines else None
        return 1 if lines else 0
    except Refused as e:
        print(e)
        return 2
    except Exception as e:  # anything unforeseen: never status 1, which means "checked, lines to act on"
        print(f"could not work: {type(e).__name__}: {e}")
        return 2


if __name__ == "__main__":
    sys.exit(main(sys.argv[1:]))
