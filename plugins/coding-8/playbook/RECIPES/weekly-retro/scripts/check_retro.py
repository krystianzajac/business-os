#!/usr/bin/env python3
"""Check the register of changes that every weekly retro carries on: changes.json (see templates/changes.json).

    python3 -I -B check_retro.py changes.json

Exit 0 when every rule holds, 1 with one line per problem. It reads only this file, never the retro text. It cannot
see whether the evidence is true, or whether someone reset last_id together with the last change: a person
compares the numbers with last week's note. Standard library only; it sends nothing.
"""
import datetime
import json
import sys
import unicodedata

TOP = {"last_id", "last_retro", "changes"}
FIELDS = {"id", "opened", "change", "owner", "due", "sign", "status", "looked_at", "evidence", "reason", "by"}
OPTIONAL = {"built"}     # the merged change, test, hook or checklist that carries the decision out
DATES = ("opened", "due", "looked_at")
TEXT = ("change", "owner", "sign")
STATUS = {"open", "held", "dropped"}
FILLERS = "ᅟᅠㅤﾠ"


def visible(value):
    """At least one letter or digit a reader can see: not a space, a format or control character, or a blank filler letter."""
    return isinstance(value, str) and any(unicodedata.category(c)[0] in "LN" and c not in FILLERS for c in value)


def day(value):
    try:
        return datetime.date.fromisoformat(value) if isinstance(value, str) and len(value) == 10 else None
    except ValueError:
        return None


def whole(value):
    return type(value) is int and value >= 0


def pairs(items):
    found = dict(items)
    if len(found) != len(items):
        raise ValueError("a field is given twice")
    return found


def refuse(constant):
    raise ValueError(f"{constant} is not a number")


def check_change(c, last):
    """Problems of one change, given the date of the last retro."""
    if not isinstance(c, dict) or not FIELDS <= set(c) <= FIELDS | OPTIONAL:
        return ["needs exactly the fields " + ", ".join(sorted(FIELDS)) + ", and may have built"]
    errs = [f"{k} is not text" for k in TEXT + ("evidence", "reason", "by") + tuple(OPTIONAL & set(c)) if not isinstance(c[k], str)]
    errs += [f"{k} is not a real date YYYY-MM-DD" for k in DATES if not day(c[k])]
    errs += [f"{k} is not visible text" for k in TEXT if isinstance(c[k], str) and not visible(c[k])]
    if c["status"] not in STATUS:
        return errs + ["status is not open, held or dropped"]
    needs = {"held": ("evidence",), "dropped": ("reason", "by"), "open": ()}[c["status"]]
    errs += [f"a {c['status']} change needs {k}" for k in needs if not visible(c[k])]
    d = [day(c[k]) for k in DATES]
    if all(d) and last and not (d[0] <= d[2] <= last and d[0] <= d[1]):
        errs.append("the dates are not in order: opened, then looked_at, then last_retro; due not before opened")
    if c["status"] != "dropped" and d[0] and last and d[0] < last and not visible(c.get("built")):
        errs.append("a change decided in an earlier retro names no built change: build it the same day (built) or drop it with a reason")
    if c["status"] == "open" and day(c["looked_at"]) != last:
        errs.append("an open change was not looked at in the last retro")
    return errs


def check(text):
    try:
        reg = json.loads(text, object_pairs_hook=pairs, parse_constant=refuse)
    except ValueError as e:
        return [f"not strict JSON: {e}"]
    if not isinstance(reg, dict) or set(reg) != TOP or not whole(reg["last_id"]) or not isinstance(reg["changes"], list):
        return ["needs exactly last_id (a whole number), last_retro (a date) and changes (a list)"]
    last = day(reg["last_retro"])
    errs = [] if last else ["last_retro is not a real date YYYY-MM-DD"]
    ids = [c["id"] if isinstance(c, dict) and type(c.get("id")) is int else None for c in reg["changes"]]
    if ids != list(range(1, reg["last_id"] + 1)):
        errs.append("the IDs are not exactly 1 to last_id, each once, in order: nothing may be removed or reused")
    return errs + [f"change {i + 1}: {e}" for i, c in enumerate(reg["changes"]) for e in check_change(c, last)]


def main(argv):
    if len(argv) != 2:
        print(__doc__)
        return 2
    try:
        text = open(argv[1], encoding="utf-8").read()
    except OSError as e:
        print(f"cannot read {e.filename}")
        return 1
    problems = check(text)
    print("\n".join(problems) if problems else "PASS: the register has the form")
    return 1 if problems else 0


if __name__ == "__main__":
    sys.exit(main(sys.argv))
