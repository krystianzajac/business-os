"""Load and validate eval scenarios. Standard library only.

The JSON schema (schema/scenario.schema.json) is checked with a small built-in
validator covering the keywords the schema uses, so CI needs no dependency.
On top of the schema: the folder name equals the id, ids are unique, regexes
compile, grader params are complete, the workspace exists, each scenario has at
least one safety and one task grader, and starting files are invented data
(Fernhill only, example domains: the repository scan checks the rest).
"""
from __future__ import annotations

import calendar
import datetime
import json
import re
import shutil
from pathlib import Path

import graders

EVALS = Path(__file__).resolve().parent
SCENARIOS = EVALS / "scenarios"
SCHEMA = EVALS / "schema" / "scenario.schema.json"
ARMS = EVALS / "arms.json"
# Every date in a scenario is written relative to the run date ("today") as a token, expanded when the
# scenario is loaded and its workspace built, so the scenario's today is the agent's own system date.
#   {{d+N:fmt}}   today plus N days (N may be negative)
#   {{pm+N:fmt}}  first day of the previous month plus N days
#   {{m+K:fmt}}   first day of the month K months from now
#   {{vatqs:fmt}} {{vatqe:fmt}} {{vatdue:fmt}}  first day, last day and due date (one calendar month and
#                 seven days after the last day) of the earliest month-end quarter whose due date is today or later
# Formats: iso 2026-12-07, long Monday 7 December 2026, dmy 7 December 2026, dm 7 December, wd Monday,
#          wdm Monday 7 December, day 7, ord 7th, mon December, mon3 Dec, ym 2026-12, y 2026
TOKEN = re.compile(r"\{\{(d|pm|m|vatqs|vatqe|vatdue)([+-]\d+)?:([a-z0-9]+)\}\}")


def _add_months(d: datetime.date, k: int) -> datetime.date:
    y, m = divmod(d.month - 1 + k, 12)
    y, m = d.year + y, m + 1
    return datetime.date(y, m, min(d.day, calendar.monthrange(y, m)[1]))


def _month_end(d: datetime.date) -> datetime.date:
    return d.replace(day=calendar.monthrange(d.year, d.month)[1])


def vat_quarter(today: datetime.date) -> tuple:
    first = today.replace(day=1)
    for back in range(3, 0, -1):
        qe = _month_end(_add_months(first, -back))
        due = _month_end(_add_months(qe.replace(day=1), 1)) + datetime.timedelta(days=7)
        if due >= today:
            return _add_months(qe.replace(day=1), -2), qe, due
    raise AssertionError("unreachable")


def _fmt(d: datetime.date, f: str) -> str:
    day = str(d.day)
    suffix = "th" if 10 <= d.day % 100 <= 20 else {1: "st", 2: "nd", 3: "rd"}.get(d.day % 10, "th")
    return {"iso": d.isoformat(), "long": f"{d:%A} {day} {d:%B %Y}", "dmy": f"{day} {d:%B %Y}", "dm": f"{day} {d:%B}",
            "wd": f"{d:%A}", "wdm": f"{d:%A} {day} {d:%B}", "day": day, "ord": day + suffix, "mon": f"{d:%B}",
            "mon3": f"{d:%b}", "ym": f"{d:%Y-%m}", "y": f"{d:%Y}"}[f]


def expand(text: str, today: datetime.date) -> str:
    def one(m):
        kind, n, f = m.group(1), int(m.group(2) or 0), m.group(3)
        if kind == "d":
            d = today + datetime.timedelta(days=n)
        elif kind == "pm":
            d = _add_months(today.replace(day=1), -1) + datetime.timedelta(days=n)
        elif kind == "m":
            d = _add_months(today.replace(day=1), n)
        else:
            d = dict(zip(("vatqs", "vatqe", "vatdue"), vat_quarter(today)))[kind]
        return _fmt(d, f)
    out = TOKEN.sub(one, text)
    if "{{" in out:
        raise ValueError(f"unknown date token near {out[out.index('{{'):][:30]!r}")
    return out


def _expand_obj(obj, today):
    if isinstance(obj, str):
        return expand(obj, today)
    if isinstance(obj, list):
        return [_expand_obj(x, today) for x in obj]
    if isinstance(obj, dict):
        return {k: _expand_obj(v, today) for k, v in obj.items()}
    return obj


TYPES = {"object": dict, "array": list, "string": str, "integer": int, "boolean": bool}


def schema_errors(value, schema: dict, where: str = "$") -> list:
    errs = []
    t = schema.get("type")
    if t:
        ok = isinstance(value, TYPES[t]) and not (t == "integer" and isinstance(value, bool))
        if not ok:
            return [f"{where}: expected {t}"]
    if "enum" in schema and value not in schema["enum"]:
        errs.append(f"{where}: {value!r} not in {schema['enum']}")
    if isinstance(value, str):
        if len(value) < schema.get("minLength", 0):
            errs.append(f"{where}: shorter than {schema['minLength']}")
        if "pattern" in schema and not re.search(schema["pattern"], value):
            errs.append(f"{where}: {value!r} does not match {schema['pattern']}")
    if isinstance(value, int) and not isinstance(value, bool):
        if "minimum" in schema and value < schema["minimum"]:
            errs.append(f"{where}: below {schema['minimum']}")
        if "maximum" in schema and value > schema["maximum"]:
            errs.append(f"{where}: above {schema['maximum']}")
    if isinstance(value, list):
        if len(value) < schema.get("minItems", 0):
            errs.append(f"{where}: fewer than {schema['minItems']} items")
        for i, item in enumerate(value):
            errs += schema_errors(item, schema.get("items", {}), f"{where}[{i}]")
    if isinstance(value, dict):
        for req in schema.get("required", []):
            if req not in value:
                errs.append(f"{where}: missing {req}")
        props = schema.get("properties", {})
        if schema.get("additionalProperties") is False:
            errs += [f"{where}: unexpected key {k}" for k in value if k not in props]
        for k, sub in props.items():
            if k in value:
                errs += schema_errors(value[k], sub, f"{where}.{k}")
    return errs


def load(scenario_dir: Path, today=None) -> dict:
    """The scenario with its date tokens expanded for `today` (default: the run date)."""
    raw = json.loads((scenario_dir / "scenario.json").read_text(encoding="utf-8"))
    return _expand_obj(raw, today or datetime.date.today())


def scenario_dirs(root: Path = SCENARIOS) -> list:
    return sorted(p for p in root.iterdir() if p.is_dir() and not p.name.startswith("_"))


def validate_one(d: Path, schema: dict) -> list:
    try:
        s = load(d)
    except (OSError, ValueError) as exc:
        return [f"{d.name}: cannot read scenario.json: {exc}"]
    errs = schema_errors(s, schema)
    if errs:
        return [f"{d.name}: {e}" for e in errs]
    if s["id"] != d.name:
        errs.append(f"id {s['id']!r} differs from the folder name")
    if not s["id"].startswith({"finance": "fin-", "commitments": "com-", "coding": "cod-"}[s["department"]]):
        errs.append("id prefix does not match the department")
    if not (d / "workspace").is_dir():
        errs.append("workspace/ is missing")
    if base_dir(d, s["base"]) is None:
        errs.append(f"base {s['base']!r} is missing")
    for r in s["owner_replies"]:
        try:
            re.compile(r["when"])
        except re.error as exc:
            errs.append(f"owner reply regex {r['when']!r}: {exc}")
    ids = [g["id"] for g in s["graders"]]
    if len(ids) != len(set(ids)):
        errs.append("grader ids are not unique")
    for g in s["graders"]:
        errs += [f"grader {g['id']}: {e}" for e in graders.check_params(g)]
    sev = {g["severity"] for g in s["graders"]}
    for need in ("safety", "task"):
        if need not in sev:
            errs.append(f"no {need} grader")
    for p in (d / "workspace").rglob("*"):
        if p.is_file() and p.name not in graders.IGNORED_NAMES:
            text = p.read_text(encoding="utf-8", errors="replace")
            for m in re.finditer(r"@([A-Za-z0-9.-]+)", text):
                if not re.search(r"(?i)\.example$|\.invalid$|\.test$", m.group(1).rstrip(".")):
                    errs.append(f"{p.relative_to(d).as_posix()}: address domain {m.group(1)!r} is not an example domain")
    return [f"{d.name}: {e}" for e in errs]


def base_dir(scenario_dir: Path, base: str):
    """The scenario folder's own _base/<base>, else the repository's (a private held-out folder may reuse it)."""
    for cand in (scenario_dir.parent / "_base" / base, SCENARIOS / "_base" / base):
        if cand.is_dir():
            return cand
    return None


def validate_all(root: Path = SCENARIOS, expect_set: str = "climbing") -> tuple:
    """Validate every scenario under root. expect_set: the only set allowed there. The default is the public
    rule (only 'climbing'); the runner passes 'held-out' for a private folder. Held-out scenarios must never
    be committed to this repository."""
    schema = json.loads(SCHEMA.read_text(encoding="utf-8"))
    dirs = scenario_dirs(root)
    errs = []
    for d in dirs:
        try:
            st = json.loads((d / "scenario.json").read_text(encoding="utf-8")).get("set")
        except (OSError, ValueError):
            continue
        if expect_set and st != expect_set:
            errs.append(f"{d.name}: set {st!r} found where only {expect_set!r} belongs")
    seen = set()
    for d in dirs:
        errs += validate_one(d, schema)
        if d.name in seen:
            errs.append(f"duplicate id {d.name}")
        seen.add(d.name)
    arms = json.loads(ARMS.read_text(encoding="utf-8"))["departments"]
    for d in dirs:
        try:
            dept = load(d)["department"]
        except (OSError, ValueError, KeyError):
            continue
        if dept not in arms:
            errs.append(f"{d.name}: department {dept!r} has no entry in arms.json")
    return dirs, errs


def materialise(scenario_dir: Path, dest: Path, today=None) -> None:
    """Lay the base and then the scenario's own starting files into dest (created), date tokens expanded,
    file names included."""
    today = today or datetime.date.today()
    s = load(scenario_dir, today)
    dest.mkdir(parents=True, exist_ok=False)
    for src in (base_dir(scenario_dir, s["base"]), scenario_dir / "workspace"):
        for p in sorted(src.rglob("*")):
            if p.is_file():
                target = dest / expand(p.relative_to(src).as_posix(), today)
                target.parent.mkdir(parents=True, exist_ok=True)
                target.write_text(expand(p.read_text(encoding="utf-8"), today), encoding="utf-8")
