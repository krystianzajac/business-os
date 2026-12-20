#!/usr/bin/env python3
"""Minimum Git risk-tier checker against a TRUSTED TARGET-BRANCH policy.

NOT an authenticated release controller or a semantic risk classifier.
The executable and policy MUST come from a protected target branch in CI.

Usage:
  python3 risk_tier.py --base <trusted-target-sha> --head <candidate-sha> \
      [--mode pull_request|merge_group] [--policy-path .playbook/risk_policy.json]

For a PR, evaluate candidate commits since its merge-base with the trusted
base SHA. The base may have advanced since the feature branch was created.
Every candidate commit, INCLUDING an author-created merge commit, must have
one exact Tier N declaration, checked against its first-parent path diff.

For a GitHub merge queue, synthetic merge commits do not carry Tier lines.
--mode merge_group therefore exempts merge commits. ONLY use this mode from a
trusted merge_group event with separately required successful PR risk checks
for every queued PR; otherwise an authored merge could evade scrutiny.
"""

import argparse
import fnmatch
import importlib.util
import json
import re
import subprocess
import sys
from pathlib import Path


def git(*args):
    # CI must not run a hung Git subprocess indefinitely (including on a
    # malicious or unexpectedly large repository). Failure is never PASS.
    try:
        p = subprocess.run(["git", *args], capture_output=True, check=False, timeout=60)
    except subprocess.TimeoutExpired as exc:
        raise ValueError(f"git command timed out while validating tier ({args[0]})") from exc
    if p.returncode:
        raise ValueError(f"git {' '.join(args[:3])}: {p.stderr.decode(errors='replace').strip()}")
    return p.stdout


def paths(data):
    return [p.decode("utf-8", errors="surrogateescape") for p in data.split(b"\0") if p]


def load_policy(base, path):
    if path.startswith("/") or ".." in path.split("/") or not path.endswith(".json"):
        raise ValueError("policy path must be a relative JSON path without '..'")
    raw = git("show", f"{base}:{path}")
    policy = json.loads(raw)
    if policy.get("schema_version") != 1:
        raise ValueError("unrecognised policy version")
    if type(policy.get("default_tier")) is not int or policy["default_tier"] not in (1, 2, 3):
        raise ValueError("invalid default tier")
    for key in ("tier_1_patterns", "tier_2_patterns", "tier_3_patterns"):
        val = policy.get(key)
        if not isinstance(val, list) or any(not isinstance(x, str) or not x for x in val):
            raise ValueError(f"invalid {key}")
    return policy


def declared_tier(message):
    lines = [line.strip() for line in message.splitlines()
             if re.fullmatch(r"Tier [123]", line.strip())]
    if len(lines) != 1:
        raise ValueError("commit must contain exactly one line: Tier 1, Tier 2, or Tier 3")
    return int(lines[0][-1])


def path_tier(path, policy, policy_path):
    # Conservative lower bound only. Unknown paths default to T1. Normal
    # application paths are expressly T2; ordinary prose remains T3.
    # Check T1 first so moving a governance file into docs cannot downgrade it.
    name = path.casefold().replace("\\", "/")
    policy_name = policy_path.casefold().replace("\\", "/")
    basename = name.rsplit("/", 1)[-1]
    fixed_t1 = (
        "claude.md", "agents.md", "security.md", "runbook.md",
        "playbook.md", "core_rules.md", "mandate.md", "elevated_mode.md",
        "dockerfile", "containerfile", "makefile.release",
        "package-lock.json", "pnpm-lock.yaml", "yarn.lock", "bun.lock", "bun.lockb",
        "pubspec.lock", "podfile.lock", "gemfile.lock", "cargo.lock", "go.sum",
        "poetry.lock", "pdm.lock", "uv.lock", "pipfile.lock", "composer.lock",
    )
    protected_prefixes = (
        ".github/", ".claude/", ".playbook/", "tools/playbook/",
        "control/", "agents/", "security/", "infra/", "deploy/",
    )
    if (name == policy_name or basename in fixed_t1 or basename.endswith(".entitlements")
            or basename.endswith(".sql") or basename.startswith(".env")
            or any(name.startswith(p) for p in protected_prefixes)):
        return 1
    for field, tier in (("tier_1_patterns", 1), ("tier_2_patterns", 2), ("tier_3_patterns", 3)):
        if any(fnmatch.fnmatchcase(name, pattern.casefold()) for pattern in policy[field]):
            return tier
    return policy["default_tier"]


# A review record the gate reads (CONTROL/scripts/review_gate.py) may be ADDED without raising the tier of the work it
# reviews. Only a new, well-formed record in a role's own folder counts: an edited, deleted, renamed, malformed or
# misplaced file stays under the protected prefix, and so does every other path under .playbook/.
def new_records(old, new):
    # The one validator lives in review_gate.py, which must sit beside this script; if it cannot be loaded, nothing is exempt.
    try:
        spec = importlib.util.spec_from_file_location("review_gate", Path(__file__).with_name("review_gate.py"))
        gate = importlib.util.module_from_spec(spec)
        sys.dont_write_bytecode = True  # never leave a __pycache__ in the checked or packaged tree
        spec.loader.exec_module(gate)
    except Exception:
        return set()
    ok = set()
    for p in paths(git("diff", "--no-renames", "--diff-filter=A", "--name-only", "-z", old, new)):
        m = gate.RECORD_PATH.fullmatch(p)
        if m:
            try:
                rec = json.loads(git("show", f"{new}:{p}"))
            except ValueError:
                continue
            if not gate.problems(rec, m.group(1)):
                ok.add(p)
    return ok


def minimum_tier(changed, policy, policy_path):
    return min((path_tier(p, policy, policy_path) for p in changed), default=None)


def ancestry(commit):
    data = git("rev-list", "--parents", "-n", "1", commit).decode().split()
    if not data or data[0] != commit:
        raise ValueError("unable to inspect candidate ancestry")
    return data[1:]


def validate(base, head, policy_path, mode="pull_request"):
    if mode not in ("pull_request", "merge_group"):
        raise ValueError("invalid event mode")
    # The *latest* target-base policy applies, not a candidate-controlled one
    # and not a potentially old version from when the feature branch forked.
    policy = load_policy(base, policy_path)
    fork = git("merge-base", base, head).decode().strip()
    if not fork:
        raise ValueError("base and head have no common Git ancestor")
    if mode == "merge_group" and fork != base:
        raise ValueError("merge_group head must descend from its trusted group base")
    commits = git("rev-list", "--reverse", f"{fork}..{head}").decode().split()
    if not commits:
        raise ValueError("no candidate commits to validate")

    failures = []
    tiers = []
    synthetic_merges = 0
    for sha in commits:
        parents = ancestry(sha)
        if not parents:
            raise ValueError("unexpected root candidate commit")
        is_merge = len(parents) > 1
        # Explicit --no-renames exposes BOTH the old and new pathname.
        # This is necessary when a sensitive file moves into a 'docs' path.
        changed = paths(git("diff", "--no-renames", "--name-only", "-z", parents[0], sha))
        required = minimum_tier([c for c in changed if c not in new_records(parents[0], sha)], policy, policy_path)
        if is_merge and mode == "merge_group":
            synthetic_merges += 1
            continue
        try:
            reported = declared_tier(git("show", "-s", "--format=%B", sha).decode())
        except ValueError as exc:
            failures.append(f"{sha[:12]}: {exc}")
            continue
        tiers.append(reported)
        if required is not None and reported > required:
            failures.append(f"{sha[:12]}: declared T{reported} but changed paths require at least T{required}: {changed}")

    # For a queue, actual authored commits must remain visible; don't accept
    # a synthetic merge-only history with zero independently checked commits.
    if not tiers:
        failures.append("no declared authored commits available for tier validation")
    full_changed = paths(git("diff", "--no-renames", "--name-only", "-z", fork, head))
    full_required = minimum_tier([c for c in full_changed if c not in new_records(fork, head)], policy, policy_path)
    if not full_changed:
        failures.append("no changed tree between fork and head")
    if full_required is not None and tiers and min(tiers) > full_required:
        failures.append(f"entire candidate diff requires T{full_required} but strongest authored tier is T{min(tiers)}")
    if failures:
        raise ValueError("; ".join(failures))
    return {
        "result": "PASS", "mode": mode, "base": base, "fork": fork, "head": head,
        "changed_files": full_changed, "minimum_tier": full_required,
        "commits": len(commits), "declarations": tiers,
        "synthetic_merges_skipped": synthetic_merges,
    }


def main():
    ap = argparse.ArgumentParser(description=__doc__)
    ap.add_argument("--base", required=True, help="trusted target-branch commit (SHA)")
    ap.add_argument("--head", required=True, help="candidate commit (SHA)")
    ap.add_argument("--policy-path", default=".playbook/risk_policy.json")
    ap.add_argument("--mode", choices=("pull_request", "merge_group"), default="pull_request")
    args = ap.parse_args()
    try:
        print(json.dumps(validate(args.base, args.head, args.policy_path, args.mode), indent=2))
    except (ValueError, KeyError, json.JSONDecodeError, UnicodeDecodeError) as exc:
        print(json.dumps({"result": "FAIL", "reason": str(exc)}), file=sys.stderr)
        return 1
    return 0


if __name__ == "__main__":
    sys.exit(main())
