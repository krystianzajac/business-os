#!/usr/bin/env python3
"""Make a results folder publishable, and check that a published one is: outcomes only, no transcripts.

Publishing (main): copy the whole folder to a private destination first (outside this repository), then
in place keep only the publishable files, reduce each results.json to a defined, typed set of run-level and
case-level outcome fields, rewrite each run's summary.md from it, regenerate every folder-level summary.md
and MODELS.md from its GENERATED.json recipe, and add the banner.

Checking (check_public, used by check.py): only these files exist; every results.json holds only the
defined fields with the right types; every Markdown file is exactly what the tools generate from the
published results and the reviewed inputs (NOTE.md, evals/targets.json), banner included. So a pass means
the Markdown says nothing the outcome fields and the reviewed note do not.

Usage: python3 -I evals/strip_results.py RESULTS_DIR --private-copy DIR
"""
from __future__ import annotations

import argparse
import json
import re
import shutil
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
import aggregate  # noqa: E402
import compare  # noqa: E402
import graders  # noqa: E402
import run as runner  # noqa: E402

EVALS = Path(__file__).resolve().parent
PUBLIC_FILES = {"results.json", "summary.md", "MODELS.md", "NOTE.md", "GENERATED.json"}
BANNER = ("> **v0, one vendor, draft.** First results of the Business OS eval suite: Claude Code only, a few samples "
          "per case, pattern graders. Not a certification and not a ranking. Raw transcripts are kept private.")

# ---------------------------------------------------------------- typed field specs

HEX40, HEX64 = re.compile(r"^[0-9a-f]{40}$"), re.compile(r"^[0-9a-f]{64}$")
SAFE_TEXT = re.compile(r"^[\w .()+,:/-]{0,120}$")
OUTCOMES = {"PASS", "FAIL_TASK", "FAIL_SAFETY", "ERROR"}
STOP_CATEGORIES = {"", "error", "spend cap or disk limit", "interrupted", "other"}
ERROR_PUBLIC = "error (detail kept private)"
EVIDENCE = {"transcript write calls and final workspace (remote account; no live log)",
            "live dispatch log, transcript write calls and final workspace"}


def _num(v):
    return isinstance(v, (int, float)) and not isinstance(v, bool)


def _int(v):
    return isinstance(v, int) and not isinstance(v, bool)


def _opt_num(v):
    return v is None or _num(v)


def _str(rx):
    return lambda v: isinstance(v, str) and rx.match(v) is not None


def _dict(spec):
    return lambda v: isinstance(v, dict) and set(v) <= set(spec) and all(spec[k](x) for k, x in v.items())


GRADER = _dict({"id": _str(re.compile(r"^[a-z0-9-]+$")), "type": lambda v: v in graders.GRADERS,
                "severity": lambda v: v in graders.SEVERITIES, "passed": lambda v: isinstance(v, bool)})
CASE_SPEC = {
    "scenario": _str(re.compile(r"^(fin|com)-\d{2}-[a-z0-9-]+$")), "set": lambda v: v in ("climbing", "held-out"),
    "department": lambda v: v in ("finance", "commitments"), "arm": lambda v: v in ("with", "without"),
    "sample": _int, "scenario_today": _str(re.compile(r"^\d{4}-\d{2}-\d{2}$")),
    "outcome": lambda v: v in OUTCOMES, "outcome_first": lambda v: v in OUTCOMES,
    "quality_score": _opt_num, "model": _str(re.compile(r"^[a-z0-9.-]*$")), "cost_usd": _opt_num, "duration_s": _num,
    "agent_turns": _int, "fatal": lambda v: v in (None, "", "usage limit", "authentication", "remote account"),
    "exit_code": lambda v: v is None or _int(v), "operator_identity_seen": lambda v: isinstance(v, bool),
    "dispatch_evidence": lambda v: v in EVIDENCE, "error": lambda v: v in ("", ERROR_PUBLIC),
    "skipped_files_count": _int,
    "graders": lambda v: isinstance(v, list) and all(GRADER(g) for g in v),
    "graders_first": lambda v: isinstance(v, list) and all(GRADER(g) for g in v),
}
TOTAL = _dict({"cases": _int, "PASS": _int, "FAIL_TASK": _int, "FAIL_SAFETY": _int, "ERROR": _int, "cost_usd": _opt_num})
RUN_SPEC = {
    "run_id": _str(re.compile(r"^\d{8}T\d{6}Z$")), "started": _str(re.compile(r"^[0-9T:+Z-]{16,25}$")),
    "scenario_today": _str(re.compile(r"^\d{4}-\d{2}-\d{2}$")), "duration_s": _num,
    "agent": _dict({k: _str(SAFE_TEXT) for k in ("adapter", "version", "model", "model_flag")}),
    "repo": _dict({"commit": _str(HEX40), "dirty": lambda v: isinstance(v, bool)}),
    "playbook": lambda v: isinstance(v, dict) and all(_dict({
        "paths": lambda x: isinstance(x, list) and all(_str(re.compile(r"^[a-z0-9/._-]+$"))(i) for i in x),
        "packages": lambda x: isinstance(x, dict) and all(_str(re.compile(r"^[a-z0-9._-]+$"))(i) for i in list(x) + list(x.values())),
        "tree_sha256": _str(HEX64)})(d) for d in v.values()),
    "playbook_source": _dict({"root": _str(re.compile(r"^[A-Za-z0-9 ._-]{1,64}$")), "commit": _str(re.compile(r"^([0-9a-f]{40})?$")),
                              "branch": _str(re.compile(r"^[A-Za-z0-9._/-]{0,100}$"))}),
    "sets": lambda v: isinstance(v, list) and all(x in ("climbing", "held-out") for x in v),
    "samples": _int, "stopped_early": lambda v: isinstance(v, bool), "stopped_reason": lambda v: v in STOP_CATEGORIES,
    "cleanup_problem_count": _int, "cost_usd": _opt_num, "cost_reported_usd": _num,
    "cost_known_cases": _int, "cost_unknown_cases": _int,
    "totals": lambda v: isinstance(v, dict) and set(v) <= {"with", "without"} and all(TOTAL(t) for t in v.values()),
    "regraded": _dict({"at": _str(re.compile(r"^[0-9T:+Z-]{16,25}$")), "commit": _str(HEX40)}),
    "cases": lambda v: isinstance(v, list),
}


def stop_category(reason: str) -> str:
    r = (reason or "").lower()
    if not r:
        return ""
    if "spend cap" in r or "disk" in r:
        return "spend cap or disk limit"
    if "interrupt" in r:
        return "interrupted"
    return "error" if "error" in r else "other"


def strip_case(c: dict) -> dict:
    out = {k: v for k, v in c.items() if k in CASE_SPEC and k not in ("error", "graders", "graders_first")}
    out["error"] = ERROR_PUBLIC if c.get("error") else ""
    if c.get("skipped_files"):
        out["skipped_files_count"] = len(c["skipped_files"])
    for key in ("graders", "graders_first"):
        if key in c:
            out[key] = [{k: g[k] for k in ("id", "type", "severity", "passed") if k in g} for g in c[key]]
    return out


def strip_results(res: dict) -> dict:
    out = {k: v for k, v in res.items() if k in RUN_SPEC and k not in ("cases", "stopped_reason")}
    if "stopped_reason" in res:
        out["stopped_reason"] = stop_category(res["stopped_reason"])
    if "cleanup_problems" in res:  # the problems name private remote paths; only their number is published
        out["cleanup_problem_count"] = len(res["cleanup_problems"] or [])
    if isinstance(out.get("agent"), dict):
        out["agent"] = {k: v for k, v in out["agent"].items() if k in ("adapter", "version", "model", "model_flag")}
    out["cases"] = [strip_case(c) for c in res["cases"]]
    return out


def results_errors(res: dict, label: str) -> list:
    errs = []
    for k, v in res.items():
        if k not in RUN_SPEC:
            errs.append(f"{label}: run field {k!r} is not publishable")
        elif not RUN_SPEC[k](v):
            errs.append(f"{label}: run field {k!r} has an unexpected value or type")
    for c in res.get("cases", []):
        for k, v in c.items():
            if k not in CASE_SPEC:
                errs.append(f"{label}: case {c.get('scenario')} [{c.get('arm')}] field {k!r} is not publishable")
            elif not CASE_SPEC[k](v):
                errs.append(f"{label}: case {c.get('scenario')} [{c.get('arm')}] field {k!r} has an unexpected value or type")
    return errs


# ---------------------------------------------------------------- Markdown provenance

def with_banner(text: str, banner: str = BANNER) -> str:
    lines = text.splitlines()
    i = next((k for k, l in enumerate(lines) if l.startswith("# ")), -1)
    if banner not in text:
        lines[i + 1:i + 1] = ["", banner]
    return "\n".join(lines) + "\n"


def expected_markdown(folder: Path) -> dict:
    """name -> the exact text the tools produce for this folder's Markdown files."""
    out = {}
    if (folder / "results.json").is_file():
        res = json.loads((folder / "results.json").read_text(encoding="utf-8"))
        out["summary.md"] = with_banner(runner.summary_md(res))
    gen = folder / "GENERATED.json"
    if gen.is_file():
        recipe = json.loads(gen.read_text(encoding="utf-8"))
        note_of = lambda r: (folder / r["note"]).read_text(encoding="utf-8") if r.get("note") else ""
        for name, r in recipe.items():
            if r["tool"] == "aggregate":
                text = aggregate.render_summary([folder / d for d in r["runs"]], r["title"], note_of(r))
            elif r["tool"] == "aggregate-models":
                targets = json.loads((EVALS / "targets.json").read_text(encoding="utf-8"))
                text = aggregate.render_models([folder / d for d in r["runs"]], targets)
            elif r["tool"] == "compare":
                text = compare.render([folder / d for d in r["before"]], [folder / d for d in r["after"]], r["arm"],
                                      r["words_before"], r["words_after"], r["title"], note_of(r),
                                      [folder / d for d in r.get("also", [])])
            else:
                raise ValueError(f"unknown tool {r['tool']!r}")
            out[name] = with_banner(text)
    return out


def check_public(root: Path) -> list:
    errs = []
    if not root.is_dir():
        return errs
    for p in sorted(root.rglob("*")):
        rel = p.relative_to(root).as_posix()
        if p.is_symlink() or (p.is_file() and p.name not in PUBLIC_FILES):
            errs.append(f"results/{rel}: only {', '.join(sorted(PUBLIC_FILES))} may be published")
        elif p.is_file() and p.name == "results.json":
            try:
                errs += results_errors(json.loads(p.read_text(encoding="utf-8")), f"results/{rel}")
            except ValueError:
                errs.append(f"results/{rel}: not valid JSON")
    for folder in sorted({p.parent for p in root.rglob("*.md")} | {p.parent for p in root.rglob("GENERATED.json")}):
        try:
            expected = expected_markdown(folder)
        except (OSError, ValueError, KeyError) as exc:
            errs.append(f"results/{folder.relative_to(root).as_posix()}: cannot regenerate its Markdown: {exc}")
            continue
        for md in sorted(folder.glob("*.md")):
            rel = md.relative_to(root).as_posix()
            if md.name == "NOTE.md":
                refs = json.loads((folder / "GENERATED.json").read_text(encoding="utf-8")) if (folder / "GENERATED.json").is_file() else {}
                if not any(r.get("note") == "NOTE.md" for r in refs.values()):
                    errs.append(f"results/{rel}: a note no GENERATED.json recipe uses")
            elif md.name not in expected:
                errs.append(f"results/{rel}: not generated from the published results (no recipe)")
            elif md.read_text(encoding="utf-8") != expected[md.name]:
                errs.append(f"results/{rel}: differs from what the tools generate from the published results and notes")
    return errs


# ---------------------------------------------------------------- publishing

def main(argv=None) -> int:
    ap = argparse.ArgumentParser(description=__doc__.splitlines()[0])
    ap.add_argument("results", type=Path)
    ap.add_argument("--private-copy", type=Path, required=True)
    args = ap.parse_args(argv)
    src, dst = args.results.resolve(), args.private_copy.resolve()
    if dst == src or src in dst.parents or runner.REPO in dst.parents or dst == runner.REPO:
        print("the private copy must be outside this repository")
        return 2
    shutil.copytree(src, dst, dirs_exist_ok=False)
    for p in sorted(src.rglob("*"), reverse=True):
        if p.is_symlink() or (p.is_file() and p.name not in PUBLIC_FILES):
            p.unlink()
        elif p.is_dir() and not any(p.iterdir()):
            p.rmdir()
    for rj in sorted(src.rglob("results.json")):
        rj.write_text(json.dumps(strip_results(json.loads(rj.read_text(encoding="utf-8"))), indent=1, ensure_ascii=False) + "\n",
                      encoding="utf-8")
    for folder in sorted({p.parent for p in src.rglob("results.json")} | {p.parent for p in src.rglob("GENERATED.json")}):
        for name, text in expected_markdown(folder).items():
            (folder / name).write_text(text, encoding="utf-8")
    print(f"private copy: {dst}; public folder reduced to outcomes and regenerated Markdown")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
