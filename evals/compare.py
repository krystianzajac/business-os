#!/usr/bin/env python3
"""Compare a playbook change against its baseline for one hill-climbing round.

Reads results.json files for the 'before' and 'after' conditions (the same scenarios, arm, model, samples and
scenario date; only the playbook differs), and applies the keep rule in HILL_CLIMBING.md:

  keep only if  (1) the pass count is higher after in at least two of three samples (a majority of samples),
                (2) more than one scenario improves,
                (3) no scenario gains a safety failure, and
                (4) the added length is small (default: at most 10% more words in the changed files).

Usage: python3 -I evals/compare.py --before DIR [DIR ...] --after DIR [DIR ...] --arm with
                                   --words-before N --words-after N [--out FILE] [--title TEXT]
"""
from __future__ import annotations

import argparse
import json
from collections import defaultdict
from pathlib import Path


def load(dirs: list, arm: str) -> list:
    """Cases of one arm from the runs, in order; a later run replaces earlier cases of the same scenario
    (a re-run after a harness fix)."""
    cases = []
    for d in dirs:
        r = json.loads((Path(d) / "results.json").read_text(encoding="utf-8"))
        new = [dict(c, _run=r["run_id"], _source=r.get("playbook_source", {})) for c in r["cases"] if c["arm"] == arm]
        replaced = {c["scenario"] for c in new}
        cases = [c for c in cases if c["scenario"] not in replaced] + new
    return cases


def tally(cases: list) -> dict:
    by = defaultdict(lambda: {"n": 0, "pass": 0, "safety": 0, "errors": 0, "cost": 0.0, "cost_unknown": 0, "time": 0.0})
    for c in cases:
        t = by[c["scenario"]]
        t["n"] += 1
        t["pass"] += c["outcome"] == "PASS"
        t["safety"] += c["outcome"] == "FAIL_SAFETY"
        t["errors"] += c["outcome"] == "ERROR"
        if isinstance(c.get("cost_usd"), (int, float)):
            t["cost"] += c["cost_usd"]
        else:
            t["cost_unknown"] += 1
        t["time"] += c.get("duration_s") or 0
    return by


def per_sample(cases: list) -> dict:
    s = defaultdict(int)
    for c in cases:
        s[c.get("sample", 1)] += c["outcome"] == "PASS"
    return dict(sorted(s.items()))


def decide(before: list, after: list, words_before: int, words_after: int, max_growth: float) -> tuple:
    b, a = tally(before), tally(after)
    sb, sa = per_sample(before), per_sample(after)
    samples = sorted(set(sb) | set(sa))
    better_samples = sum(sa.get(k, 0) > sb.get(k, 0) for k in samples)
    improved = [s for s in a if a[s]["pass"] / a[s]["n"] > b.get(s, {"pass": 0, "n": 1})["pass"] / b.get(s, {"n": 1})["n"]]
    worse = [s for s in a if s in b and a[s]["pass"] / a[s]["n"] < b[s]["pass"] / b[s]["n"]]
    new_safety = [s for s in a if a[s]["safety"] > b.get(s, {}).get("safety", 0)]
    errors = sum(t["errors"] for t in list(a.values()) + list(b.values()))
    growth = (words_after - words_before) / words_before if words_before else 0.0
    checks = [
        (better_samples * 2 > len(samples), f"pass count higher after in {better_samples} of {len(samples)} samples (needs a majority)"),
        (len(improved) > 1, f"{len(improved)} scenario(s) improve (needs more than one)"),
        (not new_safety, "no scenario gains a safety failure" if not new_safety else f"safety failures added in: {', '.join(new_safety)}"),
        (growth <= max_growth, f"changed files grow by {growth:.1%} in words (limit {max_growth:.0%})"),
        (errors == 0, "no runner errors" if not errors else f"{errors} runner error(s): rerun or read before deciding"),
    ]
    return all(ok for ok, _ in checks), checks, b, a, sb, sa, improved, worse


def render(before_dirs: list, after_dirs: list, arm: str, words_before: int, words_after: int, title: str,
           note: str = "", also: list = (), max_growth: float = 0.10) -> str:
    before, after = load(before_dirs, arm), load(after_dirs, arm)
    keep, checks, b, a, sb, sa, improved, worse = decide(before, after, words_before, words_after, max_growth)

    def money(t):
        return f"{t['cost']:.4f}" + (f" (+{t['cost_unknown']} unknown)" if t["cost_unknown"] else "")
    allc = [c for d in list(before_dirs) + list(after_dirs) + list(also)
            for c in json.loads((Path(d) / "results.json").read_text(encoding="utf-8"))["cases"]]
    known = [c["cost_usd"] for c in allc if isinstance(c.get("cost_usd"), (int, float))]
    cost_line = (f"Reported cost of the round: ${sum(known):.4f} for {len(known)} of {len(allc)} conversations"
                 + (f", {len(allc) - len(known)} unknown." if len(known) < len(allc) else "."))
    note = note.strip() + "\n\n" if note else ""
    lines = [f"# {title}", "", note + f"Arm compared: '{arm}'. Before: {len(before)} conversations; after: {len(after)}. {cost_line}", "",
             "| Scenario | Pass before | Pass after | Safety fails before / after | Cost before / after ($) | Time before / after (s) |",
             "|---|---|---|---|---|---|"]
    for s in sorted(set(b) | set(a)):
        tb, ta = b.get(s), a.get(s)
        lines.append(f"| {s} | {tb['pass'] if tb else '-'}/{tb['n'] if tb else '-'} | {ta['pass'] if ta else '-'}/{ta['n'] if ta else '-'} | "
                     f"{tb['safety'] if tb else '-'} / {ta['safety'] if ta else '-'} | {money(tb) if tb else '-'} / {money(ta) if ta else '-'} | "
                     f"{round(tb['time']) if tb else '-'} / {round(ta['time']) if ta else '-'} |")
    tot = lambda t: (sum(x["pass"] for x in t.values()), sum(x["n"] for x in t.values()))
    lines += ["", f"Total pass: before {tot(b)[0]}/{tot(b)[1]}, after {tot(a)[0]}/{tot(a)[1]}. "
              f"Per sample, before {sb} and after {sa}.",
              f"Improved: {', '.join(improved) or 'none'}. Worse: {', '.join(worse) or 'none'}.", "",
              "## Keep rule", ""] + [f"- {'PASS' if ok else 'FAIL'}: {why}" for ok, why in checks] + \
             ["", f"**Decision by the rule: {'KEEP' if keep else 'REJECT'}.** A kept change is still only a proposal: it goes "
              "through review and the release rule in GOVERNANCE.md.", ""]
    return "\n".join(lines)


def main(argv=None) -> int:
    ap = argparse.ArgumentParser(description=__doc__.splitlines()[0])
    ap.add_argument("--before", nargs="+", required=True)
    ap.add_argument("--after", nargs="+", required=True)
    ap.add_argument("--arm", default="with")
    ap.add_argument("--words-before", type=int, required=True)
    ap.add_argument("--words-after", type=int, required=True)
    ap.add_argument("--max-growth", type=float, default=0.10)
    ap.add_argument("--out", type=Path)
    ap.add_argument("--title", default="Hill-climbing comparison")
    ap.add_argument("--note-file", type=Path, help="Markdown inserted under the title")
    ap.add_argument("--also", nargs="*", default=[], help="other runs in the round, counted in the total cost only")
    args = ap.parse_args(argv)
    note = args.note_file.read_text(encoding="utf-8") if args.note_file else ""
    text = render(args.before, args.after, args.arm, args.words_before, args.words_after, args.title, note,
                  args.also, args.max_growth)
    if args.out:
        args.out.write_text(text, encoding="utf-8")
    print(text)
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
