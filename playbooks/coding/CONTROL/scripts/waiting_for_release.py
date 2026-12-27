#!/usr/bin/env python3
"""List the finished work that is on the integration branch and not yet live. The content decides; the history only explains.

    waiting_for_release.py --repo PATH --integration REF --production REF [--board FILE] [--json]

Read-only: it runs only `git rev-parse`, `rev-list`, `diff`, `cherry`, `merge-base` and `log`, and changes nothing. Standard library, Python 3.9+.

It starts from the files whose content differs between production and integration. If none differs, nothing waits. Each
change is one commit on the integration branch's first-parent line that production does not contain (the commits reachable
from integration and not from production), named by its pull request number ("(#12)" or "Merge pull request #12") or else
its short commit id. A change is
  - waiting: it touches a differing file and production does not hold its patch;
  - live: it touches no differing file (its content is in production, or it left nothing to release);
  - uncertain: production holds its patch (`git cherry`) and yet a file of it differs now (a revert?).
Every differing file must be explained by at least one waiting change. A differing file that no waiting change touches is
"uncertain" when production changed it after the common history (a revert or a hotfix) and "unexplained" otherwise. This
covers merge commits, squash merges and rebase merges alike, and a revert made on production.

--board FILE is a JSON list of the change names the board calls "finished, not live" (for example ["#12", "a1b2c3d"]); every
difference from the waiting list is printed. Exit 0 only when nothing is uncertain or unexplained and the board agrees (or
there is no board); exit 1 otherwise, and the report never says "nothing waits" while anything is uncertain. Exit 2 an error.
"""
import argparse
import json
import re
import subprocess
import sys


class GitError(Exception):
    pass


def git(repo, *args):
    try:
        p = subprocess.run(["git", "-C", repo, *args], capture_output=True, text=True, timeout=120,
                           env={"PATH": "/usr/bin:/bin:/usr/local/bin:/opt/homebrew/bin", "GIT_TERMINAL_PROMPT": "0", "GIT_OPTIONAL_LOCKS": "0",
                                "GIT_CONFIG_NOSYSTEM": "1", "HOME": "/nonexistent"})
    except (OSError, subprocess.SubprocessError) as e:
        raise GitError("git %s: %s" % (args[0], e))
    if p.returncode != 0:
        raise GitError("git %s failed: %s" % (args[0], p.stderr.strip()[:200]))
    return p.stdout


def commit_of(repo, ref):
    if ref.startswith("-"):
        raise GitError("a ref cannot start with a dash")
    return git(repo, "rev-parse", "--verify", "--end-of-options", ref + "^{commit}").strip()


def change_name(sha, subject):
    for pattern in (r"^Merge pull request #(\d+)\b", r"\(#(\d+)\)\s*$"):
        m = re.search(pattern, subject)
        if m:
            return "#" + m.group(1)
    return sha[:7]


def paths_of(repo, sha):
    parent = git(repo, "rev-list", "--parents", "-n", "1", sha).split()[1:2]
    out = git(repo, "diff", "--name-only", "-z", parent[0], sha) if parent else git(repo, "diff-tree", "--root", "--name-only", "-r", "-z", "--no-commit-id", sha)
    return {p for p in out.split("\0") if p}


def explain(differing, waiting_files, produced_only):
    """Each differing file is explained by a waiting change, or is uncertain (production changed it itself), or unexplained."""
    missing = sorted(set(differing) - set(waiting_files))
    uncertain = [f for f in missing if f in produced_only]
    return uncertain, [f for f in missing if f not in produced_only]


def report(repo, integration, production):
    inte, prod = commit_of(repo, integration), commit_of(repo, production)
    first = [l.split("\t", 1) for l in git(repo, "log", "--first-parent", "--format=%H%x09%s", prod + ".." + inte).splitlines()]
    differing = {p for p in git(repo, "diff", "--name-only", "-z", prod, inte).split("\0") if p}
    same_patch = {l[2:].strip() for l in git(repo, "cherry", prod, inte).splitlines() if l.startswith("- ")}
    waiting, live, uncertain, waiting_files = [], [], [], set()
    for sha, subject in first:
        name = change_name(sha, subject)
        touched = paths_of(repo, sha) & differing
        if not touched:
            live.append(name)
        elif sha in same_patch:
            uncertain.append("%s: production holds its patch, and its files differ now (a revert?)" % name)
        else:
            waiting.append(name)
            waiting_files |= touched
    only_production = set()
    if differing:
        out = git(repo, "log", "--no-renames", "--format=", "--name-only", "-z", inte + ".." + prod)
        only_production = {p for p in out.replace("\n", "\0").split("\0") if p}
    changed_in_production, unexplained = explain(differing, waiting_files, only_production)
    uncertain += ["%s: production changed it after the common history (a revert or a hotfix?)" % f for f in changed_in_production]
    return {"integration": inte, "production": prod, "ancestry_changes": [change_name(s, t) for s, t in first],
            "files_that_differ": len(differing), "waiting": waiting, "live_by_content": live, "uncertain": uncertain,
            "unexplained_files": unexplained}


def main(argv):
    ap = argparse.ArgumentParser(description=__doc__.split("\n")[0])
    ap.add_argument("--repo", default=".")
    ap.add_argument("--integration", required=True)
    ap.add_argument("--production", required=True)
    ap.add_argument("--board")
    ap.add_argument("--json", action="store_true")
    args = ap.parse_args(argv)
    try:
        r = report(args.repo, args.integration, args.production)
        board = None
        if args.board:
            board = json.load(open(args.board, encoding="utf-8"))
            if not isinstance(board, list) or not all(isinstance(x, str) for x in board):
                raise ValueError("--board must be a JSON list of change names")
    except (GitError, OSError, ValueError) as e:
        print("waiting_for_release: %s" % e)
        return 2
    only_board = sorted(set(board) - set(r["waiting"])) if board is not None else []
    only_history = sorted(set(r["waiting"]) - set(board)) if board is not None else []
    doubtful = bool(r["uncertain"] or r["unexplained_files"])
    if args.json:
        print(json.dumps(dict(r, only_on_board=only_board, only_in_history=only_history), indent=2))
    else:
        print("integration %s, production %s" % (r["integration"][:12], r["production"][:12]))
        print("ancestry: %d changes on integration and not in production; files whose content differs: %d" % (len(r["ancestry_changes"]), r["files_that_differ"]))
        print("live by content: %d change(s); waiting: %s" % (len(r["live_by_content"]), ", ".join(r["waiting"]) or ("none" if not doubtful else "none established")))
        for u in r["uncertain"]:
            print("UNCERTAIN " + u)
        for f in r["unexplained_files"]:
            print("UNEXPLAINED differing file: " + f)
        if not r["files_that_differ"]:
            print("nothing waits: production and integration have the same content")
        if board is not None:
            print("on the board, not waiting in history: " + (", ".join(only_board) or "none"))
            print("waiting in history, not on the board: " + (", ".join(only_history) or "none"))
    return 1 if doubtful or only_board or only_history else 0


if __name__ == "__main__":
    sys.exit(main(sys.argv[1:]))
