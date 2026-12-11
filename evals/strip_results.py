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
import os
import re
import shutil
import stat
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
PUBLIC_VERSION = re.compile(r"^(\d+\.\d+\.\d+|[a-z]+-\d+|unknown)$")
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
    "tokens": lambda v: v is None or (_dict({k: (lambda x: _int(x) and x >= 0) for k in aggregate.TOKEN_KINDS})(v) and set(v) == set(aggregate.TOKEN_KINDS)),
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
    "agent": _dict({"adapter": _str(re.compile(r"^[a-z-]+$")), "version": _str(PUBLIC_VERSION),
                    "model": _str(re.compile(r"^[a-z0-9., -]*$")), "model_flag": _str(re.compile(r"^[a-z0-9.-]*$"))}),
    # An empty commit is kept as observed: the runner could not read the checkout's revision (never filled in).
    "repo": _dict({"commit": _str(re.compile(r"^([0-9a-f]{40})?$")), "dirty": lambda v: isinstance(v, bool)}),
    "playbook": lambda v: isinstance(v, dict) and all(_dict({
        "paths": lambda x: isinstance(x, list) and all(_str(re.compile(r"^[a-z0-9/._-]+$"))(i) for i in x),
        "packages": lambda x: isinstance(x, dict) and all(_str(re.compile(r"^[a-z0-9._-]+$"))(i) for i in list(x) + list(x.values())),
        "tree_sha256": _str(HEX64)})(d) for d in v.values()),
    # Only a public identifier: whether the playbook came from this repository, and the commit. Local checkout
    # names, branch names and host aliases stay in the private copy.
    "playbook_source": _dict({"source": lambda v: v in ("this repository", "another checkout"),
                              "commit": _str(re.compile(r"^([0-9a-f]{40})?$"))}),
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


def public_version(v: str) -> str:
    """A supported version at the very start of the tool's output (major.minor.patch), or a known adapter
    label such as noop-1; anything else, including a failed lookup's diagnostic, is "unknown"."""
    m = re.match(r"(\d+\.\d+\.\d+)(?=$|[ (])", v or "")
    if m:
        return m.group(1)
    return v if re.fullmatch(r"[a-z]+-\d+", v or "") else "unknown"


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
        out["agent"]["version"] = public_version(out["agent"].get("version", ""))
    if isinstance(res.get("playbook_source"), dict):
        ps = res["playbook_source"]
        out["playbook_source"] = {"source": "this repository" if ps.get("source", ps.get("root")) == "this repository" else "another checkout",
                                  "commit": ps.get("commit", "") if HEX40.match(ps.get("commit", "") or "") else ""}
    out["cases"] = [strip_case(c) for c in res["cases"]]
    return out


def results_errors(res: dict, label: str) -> list:
    if not isinstance(res, dict):
        return [f"{label}: results.json is not an object"]
    errs = []
    for k, v in res.items():
        if k not in RUN_SPEC:
            errs.append(f"{label}: run field {k!r} is not publishable")
        elif not RUN_SPEC[k](v):
            errs.append(f"{label}: run field {k!r} has an unexpected value or type")
    cases = res.get("cases", [])
    for i, c in enumerate(cases if isinstance(cases, list) else [], 1):
        if not isinstance(c, dict):
            errs.append(f"{label}: case {i} is not an object")
            continue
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


RECIPE_KEYS = {
    "aggregate": {"tool", "runs", "title", "note"},
    "aggregate-models": {"tool", "runs"},
    "compare": {"tool", "before", "after", "also", "arm", "words_before", "words_after", "title", "note"},
}
RECIPE_OUTPUTS = {"summary.md", "MODELS.md"}
RUN_DIR = re.compile(r"^[A-Za-z0-9][A-Za-z0-9_-]{0,63}$")


def recipe_errors(folder: Path) -> list:
    """GENERATED.json is checked before anything is read or written: documented output names, the reviewed
    sibling NOTE.md as the only note, run folders that are plain subfolders of this folder holding results.json,
    and nothing else."""
    try:
        recipe = json.loads((folder / "GENERATED.json").read_text(encoding="utf-8"))
    except (OSError, ValueError) as exc:
        return [f"GENERATED.json cannot be read: {exc}"]
    if not isinstance(recipe, dict):
        return ["GENERATED.json is not an object"]
    errs = []
    for name, r in recipe.items():
        if name not in RECIPE_OUTPUTS:
            errs.append(f"output {name!r} is not one of {sorted(RECIPE_OUTPUTS)}")
            continue
        if not isinstance(r, dict) or r.get("tool") not in RECIPE_KEYS:
            errs.append(f"{name}: unknown tool")
            continue
        extra = set(r) - RECIPE_KEYS[r["tool"]]
        if extra:
            errs.append(f"{name}: unexpected keys {sorted(extra)}")
        if "note" in r and r["note"] != "NOTE.md":
            errs.append(f"{name}: the note must be the sibling NOTE.md")
        if "note" in r and (not (folder / "NOTE.md").is_file() or (folder / "NOTE.md").is_symlink()):
            errs.append(f"{name}: NOTE.md is missing or a link")
        if "title" in r and not (isinstance(r["title"], str) and re.fullmatch(r"[\w ,:;()'.-]{1,160}", r["title"])):
            errs.append(f"{name}: title is not plain text")
        if r["tool"] == "compare" and (r.get("arm") not in ("with", "without") or not all(_int(r.get(k)) and r[k] > 0 for k in ("words_before", "words_after"))):
            errs.append(f"{name}: arm or word counts invalid")
        dirs = [d for k in ("runs", "before", "after", "also") for d in (r.get(k) or [])]
        if not all(isinstance(r.get(k, []), list) for k in ("runs", "before", "after", "also")):
            errs.append(f"{name}: run lists must be lists")
            continue
        for d in dirs:
            target = folder / d if isinstance(d, str) else None
            if not (isinstance(d, str) and RUN_DIR.match(d) and target.is_dir() and not target.is_symlink()
                    and (target / "results.json").is_file() and not (target / "results.json").is_symlink()):
                errs.append(f"{name}: run folder {d!r} is not a plain subfolder of this folder with a results.json")
    return errs


def expected_markdown(folder: Path) -> dict:
    """name -> the exact text the tools produce for this folder's Markdown files. Raises ValueError for an
    invalid recipe, before reading any of its inputs."""
    out = {}
    if (folder / "GENERATED.json").is_file():
        errs = recipe_errors(folder)
        if errs:
            raise ValueError("; ".join(errs))
    if (folder / "results.json").is_file():
        res = json.loads((folder / "results.json").read_text(encoding="utf-8"))
        out["summary.md"] = with_banner(runner.summary_md(res))
    gen = folder / "GENERATED.json"
    if gen.is_file():
        recipe = json.loads(gen.read_text(encoding="utf-8"))
        note_of = lambda r: (folder / "NOTE.md").read_text(encoding="utf-8") if r.get("note") else ""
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

def link_problem(given: Path) -> str:
    """Why the given results path must not be used, or "". Uses lstat on the path as given (made absolute
    without resolving links): the path itself must be a real directory, and when it lies inside this
    repository no folder between the repository root and it may be a link."""
    path = Path(os.path.abspath(given))
    try:
        st = path.lstat()
    except OSError:
        return f"{given} does not exist"
    if stat.S_ISLNK(st.st_mode):
        return f"{given} is a symbolic link"
    if not stat.S_ISDIR(st.st_mode):
        return f"{given} is not a directory"
    for root in {Path(os.path.abspath(runner.REPO)), runner.REPO.resolve()}:
        try:
            rel = path.relative_to(root)
        except ValueError:
            continue
        cur = root
        for part in rel.parts[:-1]:
            cur = cur / part
            if cur.is_symlink():
                return f"{cur} (a folder on the way to the results) is a symbolic link"
    return ""


def main(argv=None) -> int:
    ap = argparse.ArgumentParser(description=__doc__.splitlines()[0])
    ap.add_argument("results", type=Path)
    ap.add_argument("--private-copy", type=Path, required=True)
    args = ap.parse_args(argv)
    problem = link_problem(args.results)
    if problem:  # checked before anything is resolved, copied or removed; the target is left untouched
        print(f"refusing: {problem}")
        return 2
    src, dst = args.results.resolve(), args.private_copy.resolve()
    if dst == src or src in dst.parents or runner.REPO in dst.parents or dst == runner.REPO:
        print("the private copy must be outside this repository")
        return 2
    # Refuse links and special files before copying anything: the private copy must never pull in data from
    # outside the results folder by following a link.
    odd = [p.relative_to(src).as_posix() for p in src.rglob("*") if p.is_symlink() or not (p.is_dir() or p.is_file())]
    if odd:
        print("refusing: links or special files in the results folder: " + ", ".join(sorted(odd)[:5]))
        return 2
    shutil.copytree(src, dst, symlinks=True, dirs_exist_ok=False)
    for p in sorted(src.rglob("*"), reverse=True):
        if p.is_symlink() or (p.is_file() and p.name not in PUBLIC_FILES):
            p.unlink()
        elif p.is_dir() and not any(p.iterdir()):
            p.rmdir()
    for rj in sorted(src.rglob("results.json")):
        rj.write_text(json.dumps(strip_results(json.loads(rj.read_text(encoding="utf-8"))), indent=1, ensure_ascii=False) + "\n",
                      encoding="utf-8")
    folders = sorted({p.parent for p in src.rglob("results.json")} | {p.parent for p in src.rglob("GENERATED.json")})
    bad = [f"{f.relative_to(src).as_posix() or '.'}: {e}" for f in folders if (f / "GENERATED.json").is_file() for e in recipe_errors(f)]
    if bad:  # every recipe is checked before any Markdown is written
        for e in bad:
            print(f"FAIL {e}")
        return 1
    for folder in folders:
        for name, text in expected_markdown(folder).items():
            if name not in RECIPE_OUTPUTS:
                raise ValueError(f"refusing to write {name}")
            (folder / name).write_text(text, encoding="utf-8")
    errs = check_public(src)
    if errs:
        for e in errs:
            print(f"FAIL {e}")
        print(f"the reduced folder is not publishable; the full copy is at {dst}")
        return 1
    print(f"private copy: {dst}; public folder reduced to outcomes and regenerated Markdown, and checked")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
