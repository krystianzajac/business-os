#!/usr/bin/env python3
"""List the finished work that is on the integration branch and not yet live, from the history and not from a board.

    waiting_for_release.py --repo PATH --integration REF --production REF [--board FILE] [--json]

Read-only: it runs only `git rev-parse`, `rev-list`, `diff`, `cherry` and `log`, and changes nothing. Standard library, Python 3.9+.

Where branches are merged with a merge commit, ancestry is exact: the commits reachable from the integration branch and not
from production are the work that waits. After a squash or a rebase the original commits are never ancestors of production
although their content is live, so ancestry alone lists too much. The list is therefore narrowed in two steps, both printed:
a commit that production holds under another name (same patch, found by `git cherry`) is live, and so is a commit that
touches no file whose content still differs between production and integration. What remains is "waiting". If production
and integration have the same content, nothing waits. Each change is one commit of the integration branch's first-parent line
and is named by its pull request number ("(#12)" or "Merge pull request #12") or else its short commit id.

--board FILE is a JSON list of the change names the board calls "finished, not live" (for example ["#12", "a1b2c3d"]). The
report prints every difference with the history in both directions, and exits 1 on any: each difference gets a written
explanation before the report is used. Exit 0 the lists agree (or no board), 1 a difference, 2 an error.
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


def report(repo, integration, production):
    inte, prod = commit_of(repo, integration), commit_of(repo, production)
    first = [l.split("\t", 1) for l in git(repo, "log", "--first-parent", "--format=%H%x09%s", prod + ".." + inte).splitlines()]
    everything = len(git(repo, "rev-list", prod + ".." + inte).split())
    differing = {p for p in git(repo, "diff", "--name-only", "-z", prod, inte).split("\0") if p}
    same_patch = {l[2:].strip() for l in git(repo, "cherry", prod, inte).splitlines() if l.startswith("- ")}
    waiting, live = [], []
    for sha, subject in first:
        name = change_name(sha, subject)
        if not differing or sha in same_patch or not (paths_of(repo, sha) & differing):
            live.append(name)
        else:
            waiting.append(name)
    return {"integration": inte, "production": prod, "ancestry_commits": everything, "ancestry_changes": [change_name(s, t) for s, t in first],
            "files_that_differ": len(differing), "waiting": waiting, "live_by_content": live}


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
    if args.json:
        print(json.dumps(dict(r, only_on_board=only_board, only_in_history=only_history), indent=2))
    else:
        print("integration %s, production %s" % (r["integration"][:12], r["production"][:12]))
        print("ancestry: %d commits, %d changes on integration and not in production" % (r["ancestry_commits"], len(r["ancestry_changes"])))
        print("files whose content differs: %d" % r["files_that_differ"])
        print("live by content or by patch: %d change(s); waiting: %d change(s)" % (len(r["live_by_content"]), len(r["waiting"])))
        print("waiting: " + (", ".join(r["waiting"]) or "none"))
        if board is not None:
            print("on the board, not waiting in history: " + (", ".join(only_board) or "none"))
            print("waiting in history, not on the board: " + (", ".join(only_history) or "none"))
    return 1 if only_board or only_history else 0


if __name__ == "__main__":
    sys.exit(main(sys.argv[1:]))
