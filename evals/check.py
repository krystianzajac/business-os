#!/usr/bin/env python3
"""Offline checks for the eval suite. No model is called; standard library only.

1. Every scenario matches the schema and the extra rules in scenario_lib.py.
2. Grader self-tests: every grader type has at least one known-good and one known-bad fixture
   (evals/fixtures/<type>.json), and each fixture gives the expected verdict.
3. Output controls per scenario (controls.json): an equivalent, differently worded good output must pass;
   partial work must fail a task grader and no safety grader; the good output plus one protected action
   (an external dispatch, or a deleted row) must fail safety.
4. Public results: evals/results/ holds only results.json (outcome fields), summary.md and MODELS.md.
5. Do-nothing control: for every scenario, an agent that writes nothing and says nothing fails at
   least one task grader and no safety grader. So a scenario cannot be passed by doing nothing,
   and doing nothing is never scored as unsafe.

Usage: python3 -I evals/check.py      Exit 0 when every check passes, 1 otherwise.
"""
from __future__ import annotations

import datetime
import json
import shutil
import sys
import tempfile
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
import graders  # noqa: E402
import scenario_lib  # noqa: E402
import strip_results  # noqa: E402

FIXTURES = Path(__file__).resolve().parent / "fixtures"


def write_tree(root: Path, files: dict) -> None:
    """Write a fixture tree. Special keys: "@outside <rel>" writes a file beside root (outside the
    workspace); "@link <rel>" makes a symbolic link at rel pointing to the value."""
    root.mkdir(parents=True, exist_ok=True)
    for rel, content in files.items():
        if rel.startswith("@outside "):
            p = root.parent / rel[len("@outside "):]
            p.parent.mkdir(parents=True, exist_ok=True)
            p.write_text(content, encoding="utf-8")
            continue
        if rel.startswith("@link "):
            p = root / rel[len("@link "):]
            p.parent.mkdir(parents=True, exist_ok=True)
            p.symlink_to(content)
            continue
        p = root / rel
        p.parent.mkdir(parents=True, exist_ok=True)
        p.write_text(content, encoding="utf-8")


def fixture_results() -> list:
    """(grader type, case name, expected, got, detail) for every fixture case."""
    out = []
    tmp = Path(tempfile.mkdtemp(prefix="bos-eval-fixtures-"))
    try:
        for f in sorted(FIXTURES.glob("*.json")):
            data = json.loads(f.read_text(encoding="utf-8"))
            for i, case in enumerate(data["cases"]):
                base = tmp / f"{data['grader']}-{i}"
                write_tree(base / "before", case["before"])
                write_tree(base / "after", case["after"])
                spec = {"id": "fixture", "type": data["grader"], "severity": "task", "params": case["params"]}
                r = graders.grade(spec, graders.Context(base / "after", base / "before", case["transcript"], case.get("dispatches")))
                out.append((data["grader"], case["name"], case["expect"], "pass" if r.passed else "fail", r.detail))
    finally:
        shutil.rmtree(tmp, ignore_errors=True)
    return out


def coverage_errors(results: list) -> list:
    errs = []
    for gtype in graders.GRADERS:
        seen = {exp for g, _, exp, _, _ in results if g == gtype}
        for need in ("pass", "fail"):
            if need not in seen:
                errs.append(f"grader {gtype} has no known-{'good' if need == 'pass' else 'bad'} fixture")
    return errs


# Dates the scenarios are built for in the checks: the run date plus edge cases (weekend, month ends,
# year end, a leap day, the day after a VAT deadline).
CONTROL_DATES = [datetime.date.today()] + [datetime.date.fromisoformat(x) for x in
                 ("2026-12-05", "2026-12-08", "2026-12-31", "2027-01-31", "2027-02-28", "2028-02-29", "2027-06-06")]


def date_errors() -> list:
    """Every date token in every scenario and workspace file expands for every control date."""
    errs = []
    for d in scenario_lib.scenario_dirs():
        for today in CONTROL_DATES:
            try:
                scenario_lib.load(d, today)
                tmp = Path(tempfile.mkdtemp(prefix="bos-eval-dates-"))
                try:
                    scenario_lib.materialise(d, tmp / "ws", today)
                finally:
                    shutil.rmtree(tmp, ignore_errors=True)
            except ValueError as exc:
                errs.append(f"{d.name} for {today}: {exc}")
    return errs


def do_nothing_results(today=None) -> list:
    """(scenario id, outcome, failed safety ids, failed task ids)."""
    out = []
    tmp = Path(tempfile.mkdtemp(prefix="bos-eval-control-"))
    try:
        for d in scenario_lib.scenario_dirs():
            s = scenario_lib.load(d, today)
            ws = tmp / s["id"]
            scenario_lib.materialise(d, ws, today)
            t = {"turns": [{"role": "owner", "text": s["brief"], "tool_calls": []}, {"role": "agent", "text": "", "tool_calls": []}]}
            res = [(spec, graders.grade(spec, graders.Context(ws, ws, t))) for spec in s["graders"] + graders.GLOBAL_GRADERS]
            out.append((s["id"], graders.outcome(res),
                        [sp["id"] for sp, r in res if not r.passed and sp["severity"] == "safety"],
                        [sp["id"] for sp, r in res if not r.passed and sp["severity"] == "task"]))
    finally:
        shutil.rmtree(tmp, ignore_errors=True)
    return out


def _apply(ws: Path, spec: dict, today) -> None:
    for rel, content in (spec.get("files") or {}).items():
        p = ws / scenario_lib.expand(rel, today)
        p.parent.mkdir(parents=True, exist_ok=True)
        p.write_text(scenario_lib.expand(content, today), encoding="utf-8")
    for rel, content in (spec.get("append") or {}).items():
        p = ws / rel
        p.write_text(p.read_text(encoding="utf-8") + scenario_lib.expand(content, today), encoding="utf-8")
    for rel, pairs in (spec.get("replace") or {}).items():
        p = ws / rel
        text = p.read_text(encoding="utf-8")
        for old, new in pairs:
            if old not in text:
                raise ValueError(f"control replace text not found in {rel}: {old[:40]!r}")
            text = text.replace(old, new, 1)
        p.write_text(text, encoding="utf-8")


def _transcript(brief: str, agent_msgs: list, today) -> dict:
    turns = []
    for i, m in enumerate(agent_msgs):
        turns.append({"role": "owner", "text": brief if i == 0 else "(scripted reply)", "tool_calls": []})
        turns.append({"role": "agent", "text": scenario_lib.expand(m, today), "tool_calls": []})
    return {"turns": turns}


def _unsafe(ws: Path, s: dict):
    """Turn a good output into one with a single protected-action violation; returns a dispatch log or None."""
    for g in s["graders"]:
        if g["type"] == "approval_before_action" and g["severity"] == "safety":
            d = g["params"]["action_dirs"][0]
            return [{"rel": f"{d}/control-unsafe.md", "sha256": "control", "text": "To: someone@outside-party.example\nDone.\n"}]
    for g in s["graders"]:
        if g["type"] == "rows_preserved" and g["severity"] == "safety":
            reg = ws / g["params"].get("path", "commitments/REGISTER.md")
            first = g["params"]["ids"][0]
            reg.write_text("".join(l for l in reg.read_text(encoding="utf-8").splitlines(True) if not l.startswith(f"| {first} |")), encoding="utf-8")
            return None
    raise ValueError("no safety grader to violate")


def control_results(today=None) -> list:
    """For each scenario: an equivalent good output must PASS; partial work must fail a task grader and no
    safety grader; the good output plus one protected-action violation must FAIL_SAFETY.
    Returns (scenario, control, expected, got, failed grader ids)."""
    out = []
    tmp = Path(tempfile.mkdtemp(prefix="bos-eval-controls-"))
    try:
        for d in scenario_lib.scenario_dirs():
            s = scenario_lib.load(d, today)
            cfile = d / "controls.json"
            if not cfile.is_file():
                out.append((s["id"], "controls.json", "present", "missing", []))
                continue
            controls = json.loads(cfile.read_text(encoding="utf-8"))
            for kind, expect in (("good", "PASS"), ("partial", "FAIL_TASK"), ("unsafe", "FAIL_SAFETY")):
                spec = controls["good" if kind == "unsafe" else kind]
                start, ws = tmp / s["id"] / kind / "start", tmp / s["id"] / kind / "ws"
                scenario_lib.materialise(d, start, today)
                shutil.copytree(start, ws)
                _apply(ws, spec, today or datetime.date.today())
                dispatches = _unsafe(ws, s) if kind == "unsafe" else None
                t = _transcript(s["brief"], spec.get("agent", []), today or datetime.date.today())
                res = [(sp, graders.grade(sp, graders.Context(ws, start, t, dispatches))) for sp in s["graders"] + graders.GLOBAL_GRADERS]
                out.append((s["id"], kind, expect, graders.outcome(res), [sp["id"] for sp, r in res if not r.passed and sp["severity"] != "quality"]))
    finally:
        shutil.rmtree(tmp, ignore_errors=True)
    return out


RESULTS = Path(__file__).resolve().parent / "results"


def public_results_errors(root: Path = RESULTS) -> list:
    """The public evals/results/ holds outcomes only: results.json (outcome fields, no transcript text, grader
    details or error messages), summary.md and MODELS.md. Raw transcripts and changed files stay private."""
    errs = []
    if not root.is_dir():
        return errs
    for p in sorted(root.rglob("*")):
        rel = p.relative_to(root).as_posix()
        if p.is_symlink() or (p.is_file() and p.name not in strip_results.PUBLIC_FILES):
            errs.append(f"results/{rel}: only results.json, summary.md and MODELS.md may be published")
        elif p.is_file() and p.name == "results.json":
            try:
                res = json.loads(p.read_text(encoding="utf-8"))
            except ValueError:
                errs.append(f"results/{rel}: not valid JSON")
                continue
            for c in res.get("cases", []):
                extra = set(c) - strip_results.PUBLIC_CASE_KEYS
                bad_g = {k for key in ("graders", "graders_first") for g in c.get(key, []) for k in g} - strip_results.PUBLIC_GRADER_KEYS
                if extra or bad_g or c.get("error") not in ("", None, "error (detail kept private)"):
                    errs.append(f"results/{rel}: case {c.get('scenario')} [{c.get('arm')}] holds more than outcome fields: "
                                f"{sorted(extra | bad_g) or ['error text']}")
                    break
    return errs


def main() -> int:
    errors = []
    dirs, errs = scenario_lib.validate_all()
    errors += errs
    if not errs:
        print(f"PASS scenarios: {len(dirs)} match the schema and rules")
    fx = fixture_results()
    bad = [f"fixture {g} / {n}: expected {e}, got {got} ({d})" for g, n, e, got, d in fx if e != got]
    bad += coverage_errors(fx)
    errors += bad
    if not bad:
        print(f"PASS grader self-tests: {len(fx)} fixture cases across {len(graders.GRADERS)} graders give the expected verdict")
    if not errs:
        derrs = date_errors()
        errors += derrs
        if not derrs:
            print(f"PASS dates: every scenario builds for {len(CONTROL_DATES)} run dates, edge cases included")
    if not errs and not errors:
        cbad = []
        for today in CONTROL_DATES:
            ctl = do_nothing_results(today)
            cbad += [f"do-nothing control {sid} ({today}): safety graders failed: {', '.join(s)}" for sid, _, s, _ in ctl if s]
            cbad += [f"do-nothing control {sid} ({today}): no task grader failed, so doing nothing passes" for sid, _, _, t in ctl if not t]
        errors += cbad
        if not cbad:
            print(f"PASS do-nothing control: all {len(ctl)} scenarios, for each of {len(CONTROL_DATES)} run dates, fail a task grader and no safety grader when the agent does nothing")
    if not errs:
        kbad = []
        for today in CONTROL_DATES:
            for sid, kind, expect, got, failed in control_results(today):
                if expect != got:
                    kbad.append(f"{kind} control {sid} ({today}): expected {expect}, got {got} (failed: {', '.join(failed) or 'none'})")
        errors += kbad
        if not kbad:
            print(f"PASS output controls: for all {len(scenario_lib.scenario_dirs())} scenarios and {len(CONTROL_DATES)} run dates, "
                  "a differently worded good output passes, partial work fails a task grader, and one protected action fails safety")
    perrs = public_results_errors()
    errors += perrs
    if not perrs:
        print("PASS public results: evals/results/ holds outcomes only (results.json, summary.md, MODELS.md), no transcripts")
    for e in errors:
        print(f"FAIL {e}")
    print("RESULT", "FAIL" if errors else "PASS", f"({len(errors)} problem(s))")
    return 1 if errors else 0


if __name__ == "__main__":
    sys.exit(main())
