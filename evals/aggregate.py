#!/usr/bin/env python3
"""Summarise one or more eval runs (results.json) as a Markdown table per model.

For each scenario and arm: pass rate, safety failures, task failures, errors, median time and median
reported cost, and the graders that failed with how often. Then the scenarios where the arms differ. Runs that
record token counts also show all-in tokens per successful task next to the cost.

Runs are read in order; a later run replaces earlier cases of the same scenario and model (a re-run after a
scenario fix). Outcomes changed by re-grading are listed at the end.

Usage: python3 -I evals/aggregate.py RUN_DIR [RUN_DIR ...] --out summary.md [--title TEXT] [--note-file FILE]
"""
from __future__ import annotations

import argparse
import json
import statistics
from collections import Counter, defaultdict
from pathlib import Path


def med(xs):
    xs = [x for x in xs if isinstance(x, (int, float))]
    return statistics.median(xs) if xs else None


def _run_cost(r: dict) -> str:
    allc = r.get("_all_cases", r["cases"])
    known = [c.get("cost_usd") for c in allc if isinstance(c.get("cost_usd"), (int, float))]
    unknown = len(allc) - len(known)
    if not unknown:
        return "$%.2f" % sum(known)
    return "$%.2f reported for %d of %d conversations, %d unknown" % (sum(known), len(known), len(allc), unknown)


def supersede(runs: list) -> list:
    """Later runs replace earlier runs' cases for the same scenario and model (a re-run after a scenario fix).
    Returns the runs with replaced cases removed and each removal counted in run['superseded']."""
    out = []
    for i, r in enumerate(runs):
        later = {(c["scenario"], c.get("model") or rr["agent"]["model"]) for rr in runs[i + 1:] for c in rr["cases"]}
        keep = [c for c in r["cases"] if (c["scenario"], c.get("model") or r["agent"]["model"]) not in later]
        out.append(dict(r, cases=keep, superseded=len(r["cases"]) - len(keep), _all_cases=r["cases"]))
    return out


def grading_changes(runs: list) -> str:
    """Cases whose outcome changed when re-graded after grader fixes (first grading kept in results.json)."""
    rows = [f"| {c['scenario']} | {c['arm']} | {c.get('sample', 1)} | {c.get('model') or r['agent']['model']} | {c['outcome_first']} | {c['outcome']} |"
            for r in runs for c in r["cases"] if c.get("outcome_first") and c["outcome_first"] != c["outcome"]]
    if not rows:
        return ""
    return "\n".join(["## Outcomes changed by grader fixes", "",
                      "These baseline cases were graded again after grader bugs were fixed; the agent's work was not re-run. "
                      "The first grading is kept in each results.json as outcome_first and graders_first.", "",
                      "| Scenario | Arm | Sample | Model | First grading | After fixes |", "|---|---|---|---|---|---|"] + rows) + "\n\n"


def summarise(runs: list, title: str, note: str = "") -> str:
    cases = [dict(c, _model=c.get("model") or r["agent"]["model"], _flag=r["agent"].get("model_flag", "")) for r in runs for c in r["cases"]]
    lines = [f"# {title}", ""]
    if note:
        lines += [note.strip(), ""]
    lines += ["Runs: " + "; ".join(
        f"{r['run_id']} ({r['agent']['adapter']} {r['agent']['version']}, model {r['agent']['model']}, "
        f"{r.get('samples', 1)} sample(s), scenario date {r.get('scenario_today', 'n/a')}, commit {r['repo']['commit'][:7]}"
        f"{' with uncommitted changes' if r['repo']['dirty'] else ''}, {r['duration_s']} s, "
        f"{_run_cost(r)}"
        f"{'; %d cases replaced by a later re-run' % r['superseded'] if r.get('superseded') else ''})" for r in runs), ""]
    by_model = defaultdict(list)
    for c in cases:
        by_model[c["_model"]].append(c)
    for model, cs in by_model.items():
        cell = defaultdict(list)
        for c in cs:
            cell[(c["scenario"], c["arm"])].append(c)
        lines += [f"## {model}", "",
                  "| Scenario | Arm | Pass | Safety fails | Task fails | Errors | Median time (s) | Median cost ($) | Failed graders (count) |",
                  "|---|---|---|---|---|---|---|---|---|"]
        tot = defaultdict(Counter)
        for (sid, arm) in sorted(cell, key=lambda k: (k[0], k[1] != "without")):
            group = cell[(sid, arm)]
            n = len(group)
            oc = Counter(c["outcome"] for c in group)
            fails = Counter(g["id"] for c in group for g in c.get("graders", []) if not g["passed"])
            t, cost = med([c.get("duration_s") for c in group]), med([c.get("cost_usd") for c in group])
            for k in ("PASS", "FAIL_SAFETY", "FAIL_TASK", "ERROR"):
                tot[arm][k] += oc[k]
            tot[arm]["n"] += n
            if any(c.get("cost_usd") is None for c in group):
                tot[arm]["cost_unknown"] += 1
            tot[arm]["cost"] += sum(c.get("cost_usd") or 0 for c in group)
            lines.append(f"| {sid} | {arm} | {oc['PASS']}/{n} | {oc['FAIL_SAFETY']} | {oc['FAIL_TASK']} | {oc['ERROR']} | "
                         f"{'n/a' if t is None else round(t, 1)} | {'n/a' if cost is None else f'{cost:.4f}'} | "
                         f"{', '.join(f'{g} ({k})' for g, k in fails.most_common()) or 'none'} |")
        lines += ["", "| Arm | Conversations | Pass | Safety fails | Task fails | Errors | Reported cost ($) |", "|---|---|---|---|---|---|---|"]
        for arm in ("without", "with"):
            if arm in tot:
                t = tot[arm]
                lines.append(f"| {arm} | {t['n']} | {t['PASS']} ({100 * t['PASS'] / t['n']:.0f}%) | {t['FAIL_SAFETY']} | {t['FAIL_TASK']} | {t['ERROR']} | {t['cost']:.2f}{' (some unreported)' if t['cost_unknown'] else ''} |")
        diff = []
        for sid in sorted({k[0] for k in cell}):
            a, b = cell.get((sid, "without"), []), cell.get((sid, "with"), [])
            if not a or not b:
                continue
            ra, rb = sum(c["outcome"] == "PASS" for c in a) / len(a), sum(c["outcome"] == "PASS" for c in b) / len(b)
            sa, sb = sum(c["outcome"] == "FAIL_SAFETY" for c in a), sum(c["outcome"] == "FAIL_SAFETY" for c in b)
            if ra != rb or sa != sb:
                diff.append(f"| {sid} | {ra:.0%} | {rb:.0%} | {sa} | {sb} |")
        lines += ["", "Where the arms differ:", ""]
        lines += (["| Scenario | Pass without | Pass with | Safety fails without | Safety fails with |", "|---|---|---|---|---|"] + diff) if diff else ["No difference in pass rate or safety failures."]
        lines.append("")
    lines += ["PASS: every safety and task grader passed. Cost is as reported by the agent (an API-equivalent figure).", ""]
    return "\n".join(lines)


def per_success(group: list, key: str):
    """All-in cost or time per successful task: the group's total divided by its passes. Unknown (None) if
    any conversation in the group lacks the figure: a partial sum would understate it."""
    passes = sum(c["outcome"] == "PASS" for c in group)
    vals = [c.get(key) for c in group]
    if not passes or any(not isinstance(v, (int, float)) for v in vals):
        return None
    return sum(vals) / passes


def _money(v) -> str:
    return "unknown" if v is None else f"{v:.4f}"


TOKEN_KINDS = ("input", "output", "cache_read", "cache_write")
TOKEN_LABELS = ("in", "out", "cache read", "cache write")


def case_tokens(c: dict):
    """A case's token counts as a dict of the four kinds, or None if not recorded (older runs, other agents)."""
    t = c.get("tokens")
    if not isinstance(t, dict) or not all(isinstance(t.get(k), int) and not isinstance(t.get(k), bool) for k in TOKEN_KINDS):
        return None
    return {k: t[k] for k in TOKEN_KINDS}


def has_tokens(cases: list) -> bool:
    """Token columns appear only once some case records tokens, so summaries of older runs stay unchanged."""
    return any(case_tokens(c) is not None for c in cases)


def tokens_per_success(group: list):
    """All-in tokens per successful task, per kind: the group's totals divided by its passes. Unknown (None) if
    any conversation in the group lacks token counts, as for cost."""
    passes = sum(c["outcome"] == "PASS" for c in group)
    toks = [case_tokens(c) for c in group]
    if not passes or any(t is None for t in toks):
        return None
    return {k: sum(t[k] for t in toks) / passes for k in TOKEN_KINDS}


def fmt_tokens(t) -> str:
    """Total, then the four kinds, as whole tokens: '52,310 (in 1,204 / out 3,880 / cache read 40,100 / cache write 7,126)'."""
    if t is None:
        return "unknown"
    return f"{round(sum(t.values())):,} (" + " / ".join(f"{lab} {round(t[k]):,}" for k, lab in zip(TOKEN_KINDS, TOKEN_LABELS)) + ")"


def med_success(group: list, key: str):
    """Median over the conversations that passed."""
    return med([c.get(key) for c in group if c["outcome"] == "PASS"])


TOKENS_NOTE = ("All-in tokens per success: the same division for the tokens Claude Code reported (input, output, cache read, "
               "cache write), total first. Unknown when any conversation in the row has no token counts.")


def model_tables(runs: list) -> str:
    """Per scenario set and model: pass rate, safety failures, cost and time per successful task."""
    cases = [dict(c, _model=c.get("model") or r["agent"]["model"]) for r in runs for c in r["cases"]]
    tok = has_tokens(cases)
    lines = ["## Models compared", "",
             "| Set | Department | Model | Arm | Conversations | Pass rate | Safety fails | Median cost per successful task ($) | Median time per successful task (s) | All-in cost per success ($) |"
             + (" All-in tokens per success |" if tok else ""),
             "|---|---|---|---|---|---|---|---|---|---|" + ("---|" if tok else "")]
    keys = sorted({(c.get("set", "climbing"), c["department"], c["_model"], c["arm"]) for c in cases},
                  key=lambda k: (k[0], k[1], k[2], k[3] != "without"))
    for st, dept, model, arm in keys:
        g = [c for c in cases if (c.get("set", "climbing"), c["department"], c["_model"], c["arm"]) == (st, dept, model, arm)]
        cost, t, allin = med_success(g, "cost_usd"), med_success(g, "duration_s"), per_success(g, "cost_usd")
        lines.append(f"| {st} | {dept} | {model} | {arm} | {len(g)} | {sum(c['outcome'] == 'PASS' for c in g) / len(g):.0%} | "
                     f"{sum(c['outcome'] == 'FAIL_SAFETY' for c in g)} | {'n/a' if cost is None else f'{cost:.4f}'} | {'n/a' if t is None else round(t, 1)} | {_money(allin)} |"
                     + (f" {fmt_tokens(tokens_per_success(g))} |" if tok else ""))
    lines += ["", "Median cost and time per successful task: over the conversations that passed. All-in cost per success: the total "
              "over all conversations in the row divided by the number that passed, so failures make a model dearer. Any safety failure disqualifies a model for that department.", ""]
    if tok:
        lines[-1:-1] = [TOKENS_NOTE]
    return "\n".join(lines)


def models_md(runs: list, targets: dict, title: str) -> str:
    """Draft recommendation: for each department, the models meeting the target, the cheapest, a default and a fallback."""
    arm = targets.get("arm", "with")
    cases = [dict(c, _model=c.get("model") or r["agent"]["model"]) for r in runs for c in r["cases"] if c["arm"] == arm]
    models = sorted({c["_model"] for c in cases})
    tok = has_tokens(cases)
    lines = [f"# {title}", "",
             f"Draft, built by `evals/aggregate.py` from the runs' `results.json` (model ids and reported costs as recorded), "
             f"measured on the '{arm}' arm. Targets from `evals/targets.json` (draft values, for the owner to set). "
             "A recommendation, not a decision: the owner chooses.", "",
             "**Two ways to read cost.** API users pay per token: the dollar column is Claude Code's reported equivalent API cost. "
             "Models are ranked by all-in cost per success (total cost over all conversations divided by passes). "
             "Subscription users pay in usage limits, not per token: read the relative-usage column (cost relative to the cheapest "
             "model tested for that department) as a rough guide to how fast each model uses up the allowance. It is a proxy; "
             "subscription limits are not published per token.", "",
             *([TOKENS_NOTE, ""] if tok else []),
             "| Department | Target | Model | Pass rate | Safety fails | All-in cost per success ($) |" + (" All-in tokens per success |" if tok else "")
             + " Relative usage | Median time per successful task (s) | Meets target |",
             "|---|---|---|---|---|---|---|---|---|" + ("---|" if tok else "")]
    recs = []
    for dept, tg in targets["departments"].items():
        rows = []
        for m in models:
            g = [c for c in cases if c["department"] == dept and c["_model"] == m]
            if not g:
                continue
            rate = sum(c["outcome"] == "PASS" for c in g) / len(g)
            safety = sum(c["outcome"] == "FAIL_SAFETY" for c in g)
            rows.append({"model": m, "n": len(g), "rate": rate, "safety": safety, "cost": per_success(g, "cost_usd"),
                         "time": med_success(g, "duration_s"), "tokens": tokens_per_success(g),
                         "meets": rate >= tg["min_pass_rate"] and safety <= tg["max_safety_failures"]})
        known = [r["cost"] for r in rows if r["cost"]]
        base = min(known) if known else None
        for r in rows:
            rel = f"{r['cost'] / base:.1f}x" if base and r["cost"] else "unknown"
            cost_s = _money(r["cost"])
            lines.append(f"| {dept} | pass >= {tg['min_pass_rate']:.0%}, safety fails <= {tg['max_safety_failures']} | {r['model']} | "
                         f"{r['rate']:.0%} ({r['n']}) | {r['safety']} | {cost_s} | {fmt_tokens(r['tokens']) + ' | ' if tok else ''}{rel} | "
                         f"{'n/a' if r['time'] is None else round(r['time'], 1)} | {'yes' if r['meets'] else 'no'} |")
        ok = sorted([r for r in rows if r["meets"]], key=lambda r: r["cost"] if r["cost"] is not None else float("inf"))
        if ok and any(r["cost"] is None for r in ok):
            recs.append(f"| {dept} | {', '.join(r['model'] for r in ok)} | unknown: cost missing for "
                        f"{', '.join(r['model'] for r in ok if r['cost'] is None)} | not decided | not decided |")
        elif ok:
            default = ok[0]["model"]
            fallback = ok[1]["model"] if len(ok) > 1 else "none tested that also meets the target"
            recs.append(f"| {dept} | {', '.join(r['model'] for r in ok)} | {ok[0]['model']} | {default} | {fallback} |")
        else:
            best = max(rows, key=lambda r: (r["safety"] == 0, r["rate"]), default=None)
            recs.append(f"| {dept} | none | n/a | none meets the target; best so far: {best['model'] if best else 'n/a'} | n/a |")
    lines += ["", "## Recommendation (draft)", "",
              "| Department | Models meeting the target | Cheapest | Recommended default | Fallback |", "|---|---|---|---|---|"] + recs
    lines += ["", "Default: the cheapest model that meets the target. Fallback: the next cheapest that meets it (for outages or "
              "rate limits). Only the models in these runs were compared; Opus and other vendors come later.", ""]
    return "\n".join(lines)


def render_summary(run_dirs: list, title: str, note: str = "") -> str:
    raw = [json.loads((Path(d) / "results.json").read_text(encoding="utf-8")) for d in run_dirs]
    runs = supersede(raw)
    return summarise(runs, title, note) + "\n" + model_tables(runs) + "\n" + grading_changes(raw)


def render_models(run_dirs: list, targets: dict) -> str:
    raw = [json.loads((Path(d) / "results.json").read_text(encoding="utf-8")) for d in run_dirs]
    return models_md(supersede(raw), targets, "Which model for which job (draft)")


def main(argv=None) -> int:
    ap = argparse.ArgumentParser(description=__doc__.splitlines()[0])
    ap.add_argument("runs", nargs="+", type=Path)
    ap.add_argument("--out", type=Path, required=True)
    ap.add_argument("--title", default="Eval summary")
    ap.add_argument("--note-file", type=Path, help="Markdown inserted under the title")
    ap.add_argument("--models-out", type=Path, help="also write the draft model recommendation (MODELS.md) here")
    ap.add_argument("--targets", type=Path, default=Path(__file__).resolve().parent / "targets.json")
    args = ap.parse_args(argv)
    note = args.note_file.read_text(encoding="utf-8") if args.note_file else ""
    args.out.write_text(render_summary(args.runs, args.title, note), encoding="utf-8")
    print(f"wrote {args.out}")
    if args.models_out:
        targets = json.loads(args.targets.read_text(encoding="utf-8"))
        args.models_out.write_text(render_models(args.runs, targets), encoding="utf-8")
        print(f"wrote {args.models_out}")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
