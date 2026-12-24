#!/usr/bin/env python3
"""Check a weekly retro against the form in recipes/weekly-retro/templates/RETRO.md.

    python3 -I -B check_retro.py THIS.md PREVIOUS.md
    python3 -I -B check_retro.py --first THIS.md      (only for the very first retro)

Exit 0 when every rule holds, 1 with one line per problem. It reads the form, not whether a cause is right, a sign
is a good one or the evidence is true: a person checks that. Standard library only; it sends nothing.
"""
import datetime
import re
import sys

QUIET = "Nothing to report this week."
RESULTS = {"HELD", "NOT HELD", "NOT DONE", "DROPPED"}
STILL_OPEN = {"NOT HELD", "NOT DONE"}


def day(text):
    try:
        return datetime.date.fromisoformat(text) if re.fullmatch(r"\d{4}-\d{2}-\d{2}", text) else None
    except ValueError:
        return None


def parse(text):
    """The week, the quiet line, and the rows of the two tables (header row dropped)."""
    week = re.search(r"^# Weekly retro, week of (\S+)\s*$", text, re.M)
    tables, name = {}, None
    for line in text.splitlines():
        if line.startswith("## "):
            name = line[3:].strip().lower()
        elif name and line.startswith("|"):
            cells = [c.strip() for c in line.strip().strip("|").split("|")]
            if not all(re.fullmatch(r":?-+:?", c) for c in cells):
                tables.setdefault(name, []).append(cells)
    rows = lambda key: tables.get(key, [])[1:]
    return {"week": day(week.group(1)) if week else None, "quiet": QUIET in text.splitlines(),
            "new": rows("new findings"), "open": rows("open changes")}


def still_open(retro):
    """What this retro leaves open: its new changes, and its listed changes that are not HELD or DROPPED. ID -> change."""
    return {**{r[0]: r[3] for r in retro["new"] if len(r) == 7}, **{r[0]: r[1] for r in retro["open"] if len(r) == 4 and r[2] in STILL_OPEN}}


def rule_week(this, prev, first):
    return [] if this["week"] else ["the title is not '# Weekly retro, week of YYYY-MM-DD' with a real date"]


def rule_quiet_or_findings(this, prev, first):
    if this["quiet"] and this["new"]:
        return ["it says nothing to report and also lists new findings"]
    return [] if this["quiet"] or this["new"] else ["it has no new findings and does not say 'Nothing to report this week.'"]


def rule_finding_complete(this, prev, first):
    errs, seen = [], set()
    for row in this["new"]:
        cid = row[0]
        if len(row) != 7 or not all(row):
            errs.append(f"finding {cid or '(no ID)'} is missing a cell: ID, what happened, cause, change, owner, date and sign are all needed")
            continue
        n = re.fullmatch(r"(\d{4}-\d{2}-\d{2})-[1-9]\d*", cid)
        if not n or not this["week"] or day(n.group(1)) != this["week"]:
            errs.append(f"finding {cid}: the ID is not the date of this retro, a dash and a number")
        if cid in seen:
            errs.append(f"finding {cid}: the ID is used twice")
        seen.add(cid)
        if not day(row[5]) or (this["week"] and day(row[5]) < this["week"]):
            errs.append(f"finding {cid}: the date is not a real date on or after the week")
    return errs


def rule_predecessor(this, prev, first):
    if prev is None:
        return [] if first else ["there is no previous retro; --first is only for the very first one, and later weeks need last week's file"]
    if first:
        return ["--first was given with a previous retro"]
    return ["the previous retro is not from an earlier week"] if this["week"] and not (prev["week"] and prev["week"] < this["week"]) else []


def rule_open_changes_listed(this, prev, first):
    """Exactly one row for each change the previous retro left open: no missing, doubled, unknown or renamed ID."""
    expected = still_open(prev) if prev else {}
    ids = [r[0] for r in this["open"]]
    errs = [f"{i}: listed twice" for i in sorted({i for i in ids if ids.count(i) > 1})]
    errs += [f"{i}: left open last week and not listed: {expected[i]}" for i in sorted(set(expected) - set(ids))]
    errs += [f"{i}: not an open change of the previous retro" for i in sorted(set(ids) - set(expected))]
    for row in this["open"]:
        if row[0] not in expected:
            continue
        if len(row) != 4 or not all(row) or row[2] not in RESULTS:
            errs.append(f"{row[0]}: it needs the change, a result (HELD, NOT HELD, NOT DONE or DROPPED) and evidence")
        elif row[1] != expected[row[0]]:
            errs.append(f"{row[0]}: the change is not copied exactly from the previous retro")
        elif row[2] == "DROPPED" and not re.match(r"[^:]+:\s*\S", row[3]):
            errs.append(f"{row[0]}: a dropped change needs 'role: reason' as its evidence")
    return errs


RULES = (rule_week, rule_quiet_or_findings, rule_finding_complete, rule_predecessor, rule_open_changes_listed)


def check(this_text, prev_text=None, first=False, rules=RULES):
    this, prev = parse(this_text), parse(prev_text) if prev_text and prev_text.strip() else None
    return [e for rule in rules for e in rule(this, prev, first)]


def main(argv):
    first = "--first" in argv
    files = [a for a in argv[1:] if a != "--first"]
    if len(files) != (1 if first else 2):
        print(__doc__)
        return 2
    try:
        texts = [open(f, encoding="utf-8").read() for f in files]
    except OSError as e:
        print(f"cannot read {e.filename}: a later week needs last week's file; --first is only for the very first retro")
        return 1
    problems = check(*texts, first=first)
    print("\n".join(problems) if problems else "PASS: the retro has the form")
    return 1 if problems else 0


if __name__ == "__main__":
    sys.exit(main(sys.argv))
