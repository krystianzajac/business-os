#!/usr/bin/env python3
"""Re-grade saved eval runs with the current graders and scenario definitions. No agent is run.

Rebuilds each case's final workspace from the scenario's starting files (for the run's own scenario date)
plus the saved workspace_final/ and deleted.json, re-runs every grader on it and the saved transcript, and
rewrites results.json and summary.md. The first grading is kept per case as "graders_first".
Used when a grader or a scenario's graders were wrong; the agent's work is not repeated.

Usage: python3 -I evals/regrade.py RUN_DIR [RUN_DIR ...]
"""
from __future__ import annotations

import datetime
import re
import json
import shutil
import sys
import tempfile
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
import adapters  # noqa: E402
import graders  # noqa: E402
import run as runner  # noqa: E402
import scenario_lib  # noqa: E402


def regrade(run_dir: Path) -> dict:
    res = json.loads((run_dir / "results.json").read_text(encoding="utf-8"))
    dirs = {d.name: d for d in scenario_lib.scenario_dirs()}
    tmp = Path(tempfile.mkdtemp(prefix="bos-eval-regrade-"))
    try:
        for c in res["cases"]:
            if c["outcome"] == "ERROR" or c["scenario"] not in dirs:
                continue
            today = datetime.date.fromisoformat(c.get("scenario_today") or res["scenario_today"])
            case_id = f"{c['scenario']}__{c['arm']}__s{c.get('sample', 1)}"
            cdir = run_dir / case_id
            start, ws = tmp / case_id / "start", tmp / case_id / "ws"
            scenario_lib.materialise(dirs[c["scenario"]], start, today)
            shutil.copytree(start, ws)
            if (cdir / "workspace_final").is_dir():
                for f in graders.iter_files(cdir / "workspace_final"):
                    dest = ws / f.relative_to(cdir / "workspace_final")
                    dest.parent.mkdir(parents=True, exist_ok=True)
                    shutil.copyfile(f, dest)
            deleted = json.loads((cdir / "deleted.json").read_text(encoding="utf-8")) if (cdir / "deleted.json").is_file() else []
            # Validate the whole manifest before touching the rebuilt workspace: only files that exist in the
            # starting copy, named by a plain relative path, may be removed.
            known = set(graders.snapshot(start))
            bad = [rel for rel in deleted if not isinstance(rel, str) or rel not in known or ".." in Path(rel).parts or rel.startswith("/")]
            if bad:
                raise SystemExit(f"{case_id}: refusing a deletion manifest naming files outside the starting workspace: {bad[:3]}")
            for rel in deleted:
                if graders.safe_file(ws, ws / rel):
                    (ws / rel).unlink()
            transcript = json.loads((cdir / "transcript.json").read_text(encoding="utf-8"))
            # Older runs saved the case folder's absolute path; name it as the runner now does.
            transcript = json.loads(re.sub(r"(/private)?/tmp/business-os-evals/sandboxes/[^/\"\s]+/[^/\"\s]+", "<case>", json.dumps(transcript)))
            if (cdir / "events.jsonl").is_file():
                events = [json.loads(l) for l in (cdir / "events.jsonl").read_text(encoding="utf-8").splitlines() if l.strip()]
                adapters.mark_refused(transcript["turns"], events)
                (cdir / "transcript.json").write_text(json.dumps(transcript, indent=1, ensure_ascii=False) + "\n", encoding="utf-8")
            scen = scenario_lib.load(dirs[c["scenario"]], today)
            dlog = cdir / "dispatch.jsonl"
            dispatches = [json.loads(l) for l in dlog.read_text(encoding="utf-8").splitlines() if l.strip()] if dlog.is_file() else None
            results = [(s, graders.grade(s, graders.Context(ws, start, transcript, dispatches))) for s in scen["graders"] + graders.GLOBAL_GRADERS]
            new = [{"id": s["id"], "type": s["type"], "severity": s["severity"], "passed": r.passed, "detail": r.detail} for s, r in results]
            c.setdefault("graders_first", c["graders"])
            c.setdefault("outcome_first", c["outcome"])
            c["graders"], c["outcome"], c["quality_score"] = new, graders.outcome(results), graders.quality_score(results)
    finally:
        shutil.rmtree(tmp, ignore_errors=True)
    totals = runner.totals_of(res["cases"])
    res["totals"] = totals
    costs = [t["cost_usd"] for t in totals.values()]
    res["cost_usd"] = None if None in costs else round(sum(costs), 6)
    res["regraded"] = {"at": datetime.datetime.now(datetime.timezone.utc).isoformat(timespec="seconds"), "commit": runner.git("rev-parse", "HEAD")}
    (run_dir / "results.json").write_text(json.dumps(res, indent=1, ensure_ascii=False) + "\n", encoding="utf-8")
    (run_dir / "summary.md").write_text(runner.summary_md(res), encoding="utf-8")
    changed = [f"{c['scenario']} {c['arm']} s{c.get('sample', 1)}: {c['outcome_first']} -> {c['outcome']}"
               for c in res["cases"] if c.get("outcome_first") and c["outcome_first"] != c["outcome"]]
    print(f"{run_dir}: regraded {len(res['cases'])} cases; changed: " + ("; ".join(changed) or "none"))
    return res


if __name__ == "__main__":
    for d in sys.argv[1:]:
        regrade(Path(d))
