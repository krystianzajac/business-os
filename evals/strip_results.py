#!/usr/bin/env python3
"""Make a results folder publishable: outcomes only, no transcripts.

Copies the whole folder to a private destination first (outside this repository), then, in place:
- keeps only results.json, summary.md and MODELS.md;
- reduces each results.json to outcome fields (no transcript text, grader details or error messages);
- rewrites each run's summary.md from the reduced results;
- puts the publication banner under the first heading of every summary.md and MODELS.md.

check.py enforces the same rule for evals/results/ in the public tree (see PUBLIC_* below).

Usage: python3 -I evals/strip_results.py RESULTS_DIR --private-copy DIR [--banner TEXT]
"""
from __future__ import annotations

import argparse
import json
import shutil
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
import run as runner  # noqa: E402

PUBLIC_FILES = {"results.json", "summary.md", "MODELS.md"}
PUBLIC_CASE_KEYS = {"scenario", "set", "department", "arm", "sample", "scenario_today", "outcome", "outcome_first",
                    "quality_score", "model", "cost_usd", "duration_s", "agent_turns", "fatal", "exit_code",
                    "operator_identity_seen", "dispatch_evidence", "graders", "graders_first", "error", "skipped_files_count"}
PUBLIC_GRADER_KEYS = {"id", "type", "severity", "passed"}
BANNER = ("> **v0, one vendor, draft.** First results of the Business OS eval suite: Claude Code only, a few samples "
          "per case, pattern graders. Not a certification and not a ranking. Raw transcripts are kept private.")


def strip_case(c: dict) -> dict:
    out = {k: v for k, v in c.items() if k in PUBLIC_CASE_KEYS}
    out["error"] = "error (detail kept private)" if c.get("error") else ""
    if c.get("skipped_files"):
        out["skipped_files_count"] = len(c["skipped_files"])
    for key in ("graders", "graders_first"):
        if key in c:
            out[key] = [{k: v for k, v in g.items() if k in PUBLIC_GRADER_KEYS} for g in c[key]]
    return out


def strip_results(res: dict) -> dict:
    res = dict(res, cases=[strip_case(c) for c in res["cases"]])
    if res.get("stopped_reason"):
        res["stopped_reason"] = res["stopped_reason"].split(":")[0] + " (detail kept private)"
    return res


def add_banner(path: Path, banner: str) -> None:
    text = path.read_text(encoding="utf-8")
    if banner in text:
        return
    lines = text.splitlines()
    i = next((k for k, l in enumerate(lines) if l.startswith("# ")), -1)
    lines[i + 1:i + 1] = ["", banner]
    path.write_text("\n".join(lines) + "\n", encoding="utf-8")


def main(argv=None) -> int:
    ap = argparse.ArgumentParser(description=__doc__.splitlines()[0])
    ap.add_argument("results", type=Path)
    ap.add_argument("--private-copy", type=Path, required=True)
    ap.add_argument("--banner", default=BANNER)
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
        res = strip_results(json.loads(rj.read_text(encoding="utf-8")))
        rj.write_text(json.dumps(res, indent=1, ensure_ascii=False) + "\n", encoding="utf-8")
        if (rj.parent / "summary.md").is_file() and "run_id" in res and "totals" in res:
            (rj.parent / "summary.md").write_text(runner.summary_md(res), encoding="utf-8")
    for p in sorted(list(src.rglob("summary.md")) + list(src.rglob("MODELS.md"))):
        add_banner(p, args.banner)
    print(f"private copy: {dst}; public folder reduced to results.json, summary.md and MODELS.md")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
