#!/usr/bin/env python3
"""Check the form of a weekly self-improvement retro (templates/RETRO.md). Standard library only, read-only.

Usage: python3 -I check_retro.py RETRO.md [--previous EARLIER.md ...]   (every earlier retro, in any order)
Exit status: 0 the form is complete, 1 it is not, 2 bad usage or an unreadable file.

It proves that the parts are there and agree with each other and with every earlier retro, not that they are true.
Each earlier retro is checked too, oldest first, so the running count is built up from the rows and never taken on trust.
"""
from __future__ import annotations

import argparse
import datetime
import re
import sys
from pathlib import Path

COLUMNS = ["ID", "Class", "Failure", "Source", "Root cause", "Process change", "Guard", "Lesson filed", "Adopted?", "Metric to watch", "Held?"]
SOURCES = ["Owner corrections", "Missed duties", "Review stalls", "False pass claims", "Incidents"]
TABLES = {
    "Where we looked": ["Source", "Found", "Where we looked"],
    "Last week's rows": COLUMNS,
    "This week's failures": COLUMNS,
    "Running count": ["Since", "Held", "Didn't hold", "Unproven"],
}
LAST, THIS = "Last week's rows", "This week's failures"
LINK = re.compile(r"\[[^\]]+\]\(https://[^\s)]+\)")
NOTHING = r"(?:none|no|nothing|n/?a|tb[cd]|to ?do|pending|unknown|not yet)"
EMPTY = re.compile(rf"\W*$|\W*{NOTHING}\s*(?:[:;,.(-]|$)", re.I)
NOT_DONE = re.compile(r"\W*(?:none|no change|no lesson|not yet|tb[cd]|to ?do|pending)\b", re.I)
NO_CHANGE = "NO_PROCESS_CHANGE_NEEDED"
GUARDS = ["GUARDED", "GUARD_PENDING", "PROCESS_ONLY", NO_CHANGE]
OLD_ID = re.compile(r"(?<![\d-])\d{4}-\d{2}-\d{2}-\d+")
GUARD = re.compile(r"(" + "|".join(GUARDS) + r"): (\S.*)$")
ADOPTION = re.compile(r"(?:(QUARANTINED)|ADOPTED by ((?:human|agent):[a-z0-9][a-z0-9-]*) on (\d{4}-\d{2}-\d{2})), from (\S.*)$")
LOCAL = re.compile(r"local\b", re.I)
WHOLE = r"(?:[0-9]{1,3}(?:,[0-9]{3})+|[0-9]+)"
FIGURE = re.compile(rf"(?:(?P<n>{WHOLE}) of (?P<of>{WHOLE})|{WHOLE}(?:\.[0-9]+)?)(?:; \S.*)?|(?:NO DATA|WITHHELD):(?P<why>.*)")
RESULT = re.compile(r"(held|didn't hold|unproven): (\S.*)$")


def day(text: str) -> datetime.date | None:
    try:
        return datetime.date.fromisoformat(text) if re.fullmatch(r"\d{4}-\d{2}-\d{2}", text) else None
    except ValueError:
        return None


def blank(cell: str) -> bool:
    """Nothing, a placeholder left from the template, or a word that stands for nothing."""
    return bool(EMPTY.match(cell)) or bool(re.search(r"\[[^\]]*\](?!\()", cell))


def cells(line: str) -> list[str]:
    return [c.strip() for c in re.split(r"(?<!\\)\|", line.strip().strip("|"))] if line.strip().strip("|") else []


def check_metric(text: str) -> list[str]:
    """The playbook's own metric and this week's figure, each in its own line: a measurement, or why there is none."""
    name, figure = (re.findall(rf"^- {label}:(.*)$", text, re.M) for label in ("Playbook metric", "This week's figure"))
    if len(name) != 1 or blank(name[0]) or len(re.findall(r"[A-Za-z]{2,}", name[0])) < 3:
        return ["'- Playbook metric:' does not name the metric, exactly once"]
    if len(figure) != 1:
        return ["'- This week's figure:' is not there exactly once"]
    m = FIGURE.fullmatch(figure[0].strip())
    if not m:
        return ["'This week's figure' is not a number, 'N of M' in whole numbers, or NO DATA: or WITHHELD: with a reason"]
    if m["why"] is not None:
        return [] if not blank(m["why"]) and re.search(r"[A-Za-z]{3,}", m["why"]) else ["'This week's figure' gives no reason"]
    n, of = (int(x.replace(",", "")) if x else None for x in (m["n"], m["of"]))
    if of == 0:
        return ["'This week's figure' is out of 0; write NO DATA: and the reason"]
    if of is not None and n > of:
        return ["'This week's figure' counts more than the whole it is out of"]
    if (of is not None) != bool(re.search(r"\bout of\b", name[0], re.I)):
        return ["'This week's figure' is 'N of M' when the metric says 'out of', and one number when it does not"]
    return []


def parse(text: str) -> tuple[dict, list[str]]:
    """Return {date, previous, tables: {name: rows}} and the errors that stop a section from being read."""
    text = text.replace("’", "'")
    errs: list[str] = []
    title = re.match(r"# Weekly retro: (\S.*), (\d{4}-\d{2}-\d{2})\n", text)
    date = day(title.group(2)) if title else None
    if not date or blank(title.group(1)):
        errs.append("the first line is not '# Weekly retro: team, YYYY-MM-DD'")
    found = re.findall(r"^- Previous retro: (.+)$", text, re.M)
    if len(found) != 1:
        errs.append("'- Previous retro:' is not there exactly once")
    retro = {"date": date, "previous": found[0].strip() if found else "", "lead": "", "tables": {}}
    for name in ("Playbook and version", "Held by"):
        m = re.search(rf"^- {name}:(.*)$", text, re.M)
        if not m or blank(m.group(1)):
            errs.append(f"'{name}' is missing")
        elif name == "Held by":
            retro["lead"] = m.group(1).strip()
    errs += check_metric(text)
    for name, columns in TABLES.items():
        parts = re.findall(rf"^## {re.escape(name)}\n(.*?)(?=^## |\Z)", text, re.M | re.S)
        if len(parts) != 1:
            errs.append(f"section '{name}' is not there exactly once")
            continue
        lines = [l for l in parts[0].splitlines() if l.strip().startswith("|")]
        if not lines or cells(lines[0]) != columns or len(lines) < 2 or not re.fullmatch(r"\|(?:\s*:?-+:?\s*\|)+", lines[1].strip()):
            errs.append(f"'{name}' does not have exactly the columns: {', '.join(columns)}")
            continue
        rows = [cells(l) for l in lines[2:]]
        if any(len(r) != len(columns) for r in rows):
            errs.append(f"'{name}' has a row that does not have {len(columns)} cells")
            continue
        retro["tables"][name] = [dict(zip(columns, r)) for r in rows]
    return retro, errs


def check_row(row: dict, where: str) -> list[str]:
    """The parts every failure needs, this week and when it is carried to the next."""
    at = f"{where}, row {row['ID'] or '(no ID)'}"
    errs = []
    if not re.fullmatch(r"[a-z0-9]+(?:-[a-z0-9]+)*", row["Class"]):
        errs.append(f"{at}: the class is not a short label such as stalled-review")
    if blank(row["Failure"]):
        errs.append(f"{at}: the failure is not described")
    if row["Source"] not in SOURCES:
        errs.append(f"{at}: the source is not one of: {', '.join(SOURCES)}")
    g = GUARD.match(row["Guard"])
    unchanged = row["Guard"].startswith(NO_CHANGE)
    if unchanged and (not g or blank(g.group(2)) or len(re.findall(r"[A-Za-z]{2,}", g.group(2))) < 4):
        errs.append(f"{at}: no process change, and no written reason why none is needed")
    elif unchanged and not re.match(r"none\b", row["Process change"], re.I):
        errs.append(f"{at}: {NO_CHANGE}, but the process change is not 'none'")
    parts = [] if unchanged else [("Process change", "process change")]
    for column, what in [*parts, ("Lesson filed", "lesson filed upstream")]:
        if blank(row[column]) or NOT_DONE.match(row[column]) or not LINK.search(row[column]):
            errs.append(f"{at}: no {what} with an https link")
    if blank(row["Root cause"]):
        errs.append(f"{at}: no root cause")
    if unchanged:
        pass
    elif not g or blank(g.group(2)):
        errs.append(f"{at}: the guard is not {', '.join(GUARDS[:-1])} or {GUARDS[-1]}, then what it is")
    elif g.group(1) == "GUARDED" and not LINK.search(g.group(2)):
        errs.append(f"{at}: GUARDED has no https link to the guard")
    elif g.group(1) == "GUARD_PENDING" and not any(day(d) for d in re.findall(r"\d{4}-\d{2}-\d{2}", g.group(2))):
        errs.append(f"{at}: GUARD_PENDING has no date")
    if blank(row["Metric to watch"]) or len(re.findall(r"\d+", row["Metric to watch"])) < 2:
        errs.append(f"{at}: no metric to watch with its figure now and the figure expected")
    return errs


def check_adoption(row: dict, where: str, retro: dict, before: dict | None = None) -> list[str]:
    """A lesson is quarantined until a person or the lead adopts it, and its source is always recorded."""
    at = f"{where}, row {row['ID'] or '(no ID)'}"
    m = ADOPTION.match(row["Adopted?"])
    if not m or not LINK.search(m.group(4)):
        return [f"{at}: 'Adopted?' is not 'QUARANTINED, from' or 'ADOPTED by name on date, from', then an https link to the lesson's source"]
    errs = []
    quarantined, who, when, source = m.groups()
    was = ADOPTION.match(before["Adopted?"]) if before else None
    if was and was.group(4) != source:
        errs.append(f"{at}: the lesson's source changed since the previous retro")
    if quarantined:
        if row["Guard"].startswith("PROCESS_ONLY"):
            errs.append(f"{at}: PROCESS_ONLY puts the lesson to use, but it is still quarantined")
        return errs
    if not day(when) or day(when) > retro["date"]:
        errs.append(f"{at}: the adoption date is not a date up to this retro")
    if who.startswith("agent:") and who != retro["lead"] and not (before and before["Adopted?"] == row["Adopted?"]):
        errs.append(f"{at}: adopted by {who}; only a person or the lead who holds this retro may adopt a lesson")
    if LOCAL.match(row["Lesson filed"]):
        errs.append(f"{at}: a suspected preference stays quarantined until it happens twice")
    return errs


def count(retro: dict, errs: list[str]) -> dict:
    rows = retro["tables"]["Running count"]
    if len(rows) != 1 or not day(rows[0]["Since"]) or not all(re.fullmatch(r"\d+", rows[0][c]) for c in ("Held", "Didn't hold", "Unproven")):
        errs.append("the running count is not one row with a date and three whole numbers")
        return {}
    return {"Since": rows[0]["Since"], **{c: int(rows[0][c]) for c in ("Held", "Didn't hold", "Unproven")}}


def recurring(this: list[dict], history: list[dict]) -> list[str]:
    """A class of failure seen before, in any earlier retro or twice this week, needs a guard and an upstream lesson."""
    errs = []
    for row in this:
        at = f"{THIS}, row {row['ID']}"
        named = set(OLD_ID.findall(row["Failure"]))
        seen = [r for r in history + this if r is not row and (r["Class"] == row["Class"] or r["ID"] in named)]
        if any(r["Class"] != row["Class"] for r in seen):
            errs.append(f"{at}: it names an earlier failure but has a different class")
        if not seen and not named:
            continue
        for status in ("PROCESS_ONLY", NO_CHANGE):
            if row["Guard"].startswith(status):
                errs.append(f"{at}: this class of failure came back, so {status} is not enough; give it a guard")
        if LOCAL.match(row["Lesson filed"]):
            errs.append(f"{at}: this class of failure came back, so the lesson goes upstream")
    return errs


def read_history(previous: tuple[str, ...], date: datetime.date) -> tuple[list[dict], list[str]]:
    """The earlier retros, oldest first, and what shows that one of them is missing or unreadable."""
    old, errs = [], []
    for text in previous:
        retro, bad = parse(text)
        errs += [f"earlier retro {retro['date'] or '(no date)'}: {e}" for e in bad]
        old.append(retro)
    if errs:
        return [], errs
    old.sort(key=lambda r: r["date"])
    dates = [r["date"] for r in old]
    if len(set(dates)) != len(dates) or dates[-1] >= date:
        return [], ["the earlier retros do not each have their own date before this one"]
    if not old[0]["previous"].lower().startswith("none"):
        errs.append("the first retro is missing: give every earlier retro with --previous, so that a class that came back is seen")
    return old, errs


def check(text: str, *previous: str) -> list[str]:
    """This retro, then each earlier one against those before it: a wrong balance or a lost row in any week is found."""
    errs = check_one(text, *previous)
    dated = [(parse(t)[0]["date"], t) for t in previous]
    if all(d for d, _ in dated):
        dated.sort(key=lambda x: x[0])
        for n, (date, t) in enumerate(dated):
            errs += [f"earlier retro {date}: {e}" for e in check_one(t, *(old for _, old in dated[:n]))]
    return list(dict.fromkeys(errs))


def check_one(text: str, *previous: str) -> list[str]:
    retro, errs = parse(text)
    if errs:
        return errs
    date, last, this = retro["date"], retro["tables"][LAST], retro["tables"][THIS]

    looked = retro["tables"]["Where we looked"]
    if [r["Source"] for r in looked] != SOURCES:
        errs.append(f"'Where we looked' does not list each source once, in order: {', '.join(SOURCES)}")
    for r in looked:
        if blank(r["Where we looked"]):
            errs.append(f"'Where we looked' does not say where for {r['Source']}")
        n = sum(1 for row in this if row["Source"] == r["Source"])
        if r["Found"] != str(n):
            errs.append(f"{r['Source']}: {r['Found']} found, but {n} row(s) this week")

    for n, row in enumerate(this, 1):
        if row["ID"] != f"{date}-{n}":
            errs.append(f"{THIS}, row {n}: the ID is not {date}-{n}")
        errs += check_row(row, THIS)
        errs += check_adoption(row, THIS, retro)
        if row["Guard"].startswith(NO_CHANGE):
            if row["Held?"] != "not checked":
                errs.append(f"{THIS}, row {row['ID']}: nothing changed, so 'Held?' is 'not checked'")
            continue
        due = day(row["Held?"].removeprefix("check ")) if row["Held?"].startswith("check ") else None
        if not due or not 0 < (due - date).days <= 7:
            errs.append(f"{THIS}, row {row['ID']}: 'Held?' is not 'check' and a date within the next seven days")

    tally = {"held": 0, "didn't hold": 0, "unproven": 0}
    for row in last:
        errs += check_row(row, LAST)
        m = RESULT.match(row["Held?"])
        if not m or blank(m.group(2)):
            errs.append(f"{LAST}, row {row['ID']}: 'Held?' is not held, didn't hold or unproven, then the evidence or the reason")
            continue
        tally[m.group(1)] += 1
        if m.group(1) != "unproven" and not LINK.search(m.group(2)):
            errs.append(f"{LAST}, row {row['ID']}: the result has no https link to its evidence")
        if m.group(1) != "unproven" and not re.search(r"\d", LINK.sub("", m.group(2))):
            errs.append(f"{LAST}, row {row['ID']}: the result has no number read from the metric")
        if m.group(1) == "held" and row["Guard"].startswith("GUARD_PENDING"):
            errs.append(f"{LAST}, row {row['ID']}: held, but its guard is still pending; it is unproven until the guard is in place")
        if m.group(1) == "didn't hold":
            again = [r for r in this if re.search(rf"(?<![\d-]){re.escape(row['ID'])}(?!\d)", r["Failure"])]
            if not again:
                errs.append(f"{LAST}, row {row['ID']}: it didn't hold, but no row this week names it")
            elif any(r["Process change"] == row["Process change"] for r in again):
                errs.append(f"{LAST}, row {row['ID']}: it didn't hold, and this week's row repeats the same change")

    now = count(retro, errs)
    before = {"Since": str(date), "Held": 0, "Didn't hold": 0}
    carried: dict[str, dict] = {}
    first = retro["previous"].lower().startswith("none")
    history: list[dict] = []
    if first and previous:
        errs.append("this says it is the first retro, but an earlier one was given")
    elif not first and not previous:
        errs.append("give every earlier retro with --previous; without them the carried rows and the count can't be checked")
    elif previous:
        old, bad = read_history(previous, date)
        before = count(old[-1], bad) if old else {}
        if bad:
            return errs + bad
        history = [r for o in old for r in o["tables"][THIS]]
        gap = (date - old[-1]["date"]).days
        if gap > 7 and not any(r["Source"] == "Missed duties" for r in this):
            errs.append(f"{gap} days since the previous retro, but no missed-duty row for the gap")
        carried = {r["ID"]: r for r in old[-1]["tables"][LAST] if r["Held?"].startswith("unproven:")}
        carried |= {r["ID"]: r for r in old[-1]["tables"][THIS] if not r["Guard"].startswith(NO_CHANGE)}
    errs += recurring(this, history)
    if first or previous:
        ids = [r["ID"] for r in last]
        if sorted(ids) != sorted(carried):
            errs.append(f"'{LAST}' has {', '.join(ids) or 'no rows'}; the previous retro left {', '.join(carried) or 'no rows'}")
        for row in last:
            errs += check_adoption(row, LAST, retro, carried.get(row["ID"]))
            if row["ID"] in carried and any(row[c] != carried[row["ID"]][c] for c in COLUMNS[:-1] if c not in ("Guard", "Adopted?")):
                errs.append(f"{LAST}, row {row['ID']}: reworded since the previous retro; copy it unchanged (only the guard and the adoption may be updated)")
        want = {"Since": before["Since"], "Held": before["Held"] + tally["held"],
                "Didn't hold": before["Didn't hold"] + tally["didn't hold"], "Unproven": tally["unproven"]}
        if now and now != want:
            errs.append("the running count should be: " + ", ".join(f"{k} {v}" for k, v in want.items()))
    return errs


def main(argv: list[str] | None = None) -> int:
    ap = argparse.ArgumentParser(description=__doc__.splitlines()[0])
    ap.add_argument("retro", type=Path)
    ap.add_argument("--previous", type=Path, nargs="+", default=[], help="every earlier retro; needed for every retro but the first")
    a = ap.parse_args(argv)
    try:
        text = a.retro.read_text(encoding="utf-8")
        previous = [p.read_text(encoding="utf-8") for p in a.previous if p.resolve() != a.retro.resolve()]
    except (OSError, UnicodeDecodeError) as e:
        print(f"check_retro: cannot read the file: {e}", file=sys.stderr)
        return 2
    errs = check(text, *previous)
    for e in errs:
        print(f"FAIL {e}")
    if errs:
        print(f"{len(errs)} problem(s): the retro is not finished")
        return 1
    c = count(parse(text)[0], [])
    risky = sum(r["Guard"].startswith("PROCESS_ONLY") for r in parse(text)[0]["tables"][THIS])
    checked = c["Held"] + c["Didn't hold"]
    print(f"PASS the form is complete (not proof that it is true). Held {c['Held']} of {checked} checked since {c['Since']}, {c['Unproven']} unproven. Process only, at risk, this week: {risky}")
    return 0


if __name__ == "__main__":
    sys.exit(main())
