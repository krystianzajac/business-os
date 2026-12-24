#!/usr/bin/env python3
"""Check a weekly retro against the form in recipes/weekly-retro/templates/RETRO.md.

    python3 -I -B check_retro.py THIS.md [PREVIOUS.md]

Exit 0 when every rule holds, 1 with one line per problem. It reads the form, not whether a cause is right or a
sign is a good one. Standard library only; it reads two files and sends nothing.
"""
import datetime
import re
import sys

QUIET = "Nothing to report this week."
RESULTS = {"HELD", "NOT HELD", "NOT DONE"}
FINDING_COLUMNS = 6


def day(text):
    try:
        return datetime.date.fromisoformat(text) if re.fullmatch(r"\d{4}-\d{2}-\d{2}", text) else None
    except ValueError:
        return None


def parse(text):
    """The week, whether the quiet line is there, and the rows of the two tables."""
    week = re.search(r"^# Weekly retro, week of (\S+)\s*$", text, re.M)
    sections, name = {}, None
    for line in text.splitlines():
        if line.startswith("## "):
            name = line[3:].strip().lower()
        elif name and line.startswith("|"):
            cells = [c.strip() for c in line.strip().strip("|").split("|")]
            if not all(re.fullmatch(r":?-+:?", c) for c in cells):
                sections.setdefault(name, []).append(cells)
    # the first row of each table is its header
    rows = {k: v[1:] for k, v in sections.items()}
    return {"week": day(week.group(1)) if week else None, "quiet": QUIET in text.splitlines(),
            "closing": rows.get("last week's changes", []), "findings": rows.get("findings", [])}


def rule_week(this, prev):
    return [] if this["week"] else ["the title is not '# Weekly retro, week of YYYY-MM-DD' with a real date"]


def rule_quiet_or_findings(this, prev):
    n = len(this["findings"])
    if this["quiet"] and n:
        return ["it says nothing to report and also lists findings"]
    return [] if this["quiet"] or n else ["it has no findings and does not say 'Nothing to report this week.'"]


def rule_finding_complete(this, prev):
    errs = []
    for i, row in enumerate(this["findings"], 1):
        if len(row) != FINDING_COLUMNS or not all(row):
            errs.append(f"finding {i} is missing a cell: what happened, cause, change, owner, date and sign are all needed")
        elif not day(row[4]) or (this["week"] and day(row[4]) < this["week"]):
            errs.append(f"finding {i}: the date is not a real date on or after the week")
    return errs


def rule_last_week_closed(this, prev):
    if not prev:
        return []
    errs = []
    if this["week"] and prev["week"] and prev["week"] >= this["week"]:
        errs.append("the previous retro is not from an earlier week")
    closed = {row[0]: row for row in this["closing"] if len(row) == 3}
    for row in prev["findings"]:
        change = row[2] if len(row) == FINDING_COLUMNS else ""
        done = closed.get(change)
        if not change or not done or done[1] not in RESULTS or not done[2]:
            errs.append(f"last week's change has no result (HELD, NOT HELD or NOT DONE, with evidence): {change or '(missing)'}")
    return errs


RULES = (rule_week, rule_quiet_or_findings, rule_finding_complete, rule_last_week_closed)


def check(this_text, prev_text=None, rules=RULES):
    this, prev = parse(this_text), parse(prev_text) if prev_text is not None else None
    return [e for rule in rules for e in rule(this, prev)]


def main(argv):
    if len(argv) not in (2, 3):
        print(__doc__)
        return 2
    texts = [open(a, encoding="utf-8").read() for a in argv[1:]]
    problems = check(*texts)
    print("\n".join(problems) if problems else "PASS: the retro has the form")
    return 1 if problems else 0


if __name__ == "__main__":
    sys.exit(main(sys.argv))
