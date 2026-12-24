#!/usr/bin/env python3
"""Check blueprints/UPDATES.md, the feed adopters read, against the Git history.

Standard library and git only, read-only, no credentials. Rules:
  1. Every entry is "## UPD-nnnn" followed by exactly these fields, once each, in this order:
     Date (YYYY-MM-DD), Blueprint (blueprints/<name>), Version, Status ("Ready to run" or "Not ready"),
     Changed, Do, Tree (one full 40-character Git tree ID, and no other on the line). Version is a
     pre-rule build number or MAJOR.MINOR.PATCH[-rc.N]; against --base, a new entry must use the full form.
  2. Ids are unique and strictly decreasing from the top: newest first.
  3. The newest entry for each Blueprint folder at HEAD names that folder's tree at HEAD.
  4. A Blueprint named in the feed whose folder is gone at HEAD has a newest entry "Not ready" (withdrawn).
  5. Against --base REV: the base's entries stay byte for byte, at the bottom, in order; new entries
     go above them with higher ids; a Blueprint whose tree changed has a new entry naming its new tree;
     a Blueprint folder removed since the base has a new "Not ready" entry.
     A withdrawal or a status change is a new entry, never an edit. A base that cannot be read fails;
     only a readable base without the feed counts as first publication.

Usage: python3 -I scripts/check_updates.py [--root PATH] [--base REV]
Exit status: 0 pass, 1 a rule failed, 2 git could not be read.
"""
from __future__ import annotations

import argparse
import re
import subprocess
import sys
from pathlib import Path

FEED = "blueprints/UPDATES.md"
FIELDS = ("Date", "Blueprint", "Version", "Status", "Changed", "Do", "Tree")
HEAD_RE = re.compile(r"^## (UPD-\d{4})$")
FIELD_RE = re.compile(r"^- \*\*([A-Za-z]+):\*\* (.+)$")
TREE_RE = re.compile(r"\b[0-9a-f]{40}\b")
N = r"(?:0|[1-9][0-9]*)"
FULL_VERSION = rf"{N}\.{N}\.{N}(?:-rc\.[1-9][0-9]*)?"
CHECKS = {
    "Date": re.compile(r"\d{4}-\d{2}-\d{2}"),
    "Blueprint": re.compile(r"`blueprints/[a-z0-9-]+`"),
    # A pre-rule build number ("13"), or MAJOR.MINOR.PATCH with -rc.N for a candidate (core/VERSIONING.md).
    # Against a base, a new entry must use the full form: only entries already published keep a build number.
    "Version": re.compile(r"[1-9][0-9]*|" + FULL_VERSION),
    "Status": re.compile(r"Ready to run|Not ready"),
    "Tree": re.compile(r"`[0-9a-f]{40}`"),
}


def git(root: Path, *args: str) -> str:
    """Raw output: no newline translation, so a CRLF rewrite of an old entry is seen."""
    return subprocess.run(["git", "-C", str(root), *args], check=True, capture_output=True).stdout.decode("utf-8")


def parse(text: str) -> tuple[list[dict], list[str]]:
    """Return the entries (id, fields, exact raw text) and format errors. Text above the first entry is free."""
    errs: list[str] = []
    entries: list[dict] = []
    blocks = re.split(r"(?m)^(?=## )", text)
    for block in blocks[1:]:
        lines = block.rstrip("\n").split("\n")
        m = HEAD_RE.match(lines[0])
        if not m:
            errs.append(f"{lines[0]!r}: an entry heading must be exactly '## UPD-nnnn'")
            continue
        uid, body = m.group(1), [l for l in lines[1:] if l.strip()]
        fields = [FIELD_RE.match(l) for l in body]
        names = [f.group(1) if f else None for f in fields]
        if tuple(names) != FIELDS:
            errs.append(f"{uid}: fields must be exactly {', '.join(FIELDS)}, once each, in that order")
            continue
        vals = {f.group(1): f.group(2) for f in fields}
        for k, rx in CHECKS.items():
            if not rx.fullmatch(vals[k]):
                errs.append(f"{uid}: {k} {vals[k]!r} is not valid")
        if len(TREE_RE.findall(block)) != 1:
            errs.append(f"{uid}: the entry must hold exactly one 40-character ID, its Tree")
        entries.append({"id": uid, "n": int(uid[4:]), "raw": block, "bp": vals["Blueprint"].strip("`"), "version": vals["Version"],
                        "tree": vals["Tree"].strip("`"), "status": vals["Status"]})
    ns = [e["n"] for e in entries]
    if ns != sorted(set(ns), reverse=True):
        errs.append("entry ids must be unique and strictly decreasing from the top (newest first)")
    return entries, errs


def trees(root: Path, rev: str) -> dict[str, str]:
    out = git(root, "ls-tree", rev, "blueprints/")
    return {f"blueprints/{l.split(chr(9))[1].split('/')[-1]}": l.split()[2]
            for l in out.splitlines() if l.split()[1] == "tree"}


def check(root: Path, base: str | None) -> list[str]:
    text = git(root, "show", f"HEAD:{FEED}")
    entries, errs = parse(text)
    head_trees = trees(root, "HEAD")
    newest = {}
    for e in entries:
        newest.setdefault(e["bp"], e)
    for bp, tree in sorted(head_trees.items()):
        if bp not in newest or newest[bp]["tree"] != tree:
            errs.append(f"{bp}: the newest entry for it does not name its tree {tree}")
    for bp, e in sorted(newest.items()):
        if bp not in head_trees and e["status"] != "Not ready":
            errs.append(f"{bp}: the folder is gone but its newest entry {e['id']} is not 'Not ready'")
    if base:
        try:
            git(root, "rev-parse", "--verify", "--quiet", f"{base}^{{commit}}")
        except subprocess.CalledProcessError:
            return errs + [f"the base revision {base!r} cannot be read; it is never taken as first publication"]
        listed = git(root, "ls-tree", "--name-only", base, "--", FEED).strip()
        old_text = git(root, "show", f"{base}:{FEED}") if listed else ""
        old, old_errs = parse(old_text)
        errs += [f"base: {e}" for e in old_errs]
        k = len(old)
        if [e["raw"] for e in entries[len(entries) - k:]] != [e["raw"] for e in old] or len(entries) < k:
            errs.append("an entry that is already on the base was edited, moved or removed; add a new entry instead")
        added = entries[:len(entries) - k]
        top = max((e["n"] for e in old), default=0)
        if any(e["n"] <= top for e in added):
            errs.append("a new entry reuses or goes below an id already on the base")
        for e in added:
            if not (e["version"].isascii() and re.fullmatch(FULL_VERSION, e["version"])):
                errs.append(f"{e['id']}: a new entry's Version {e['version']!r} must be MAJOR.MINOR.PATCH (core/VERSIONING.md)")
        base_trees = trees(root, base)
        for bp, tree in sorted(head_trees.items()):
            if base_trees.get(bp) != tree and not any(e["bp"] == bp and e["tree"] == tree for e in added):
                errs.append(f"{bp}: its tree changed but no new entry names {tree}")
        for bp in sorted(set(base_trees) - set(head_trees)):
            mine = [e for e in added if e["bp"] == bp]
            if not mine or mine[0]["status"] != "Not ready":
                errs.append(f"{bp}: the folder was removed but no new 'Not ready' entry withdraws it")
    return errs


def main(argv: list[str] | None = None) -> int:
    ap = argparse.ArgumentParser(description=__doc__.splitlines()[0])
    ap.add_argument("--root", default=Path(__file__).resolve().parent.parent, type=Path)
    ap.add_argument("--base", help="the base revision: the pull request's base, or the previous commit on main")
    args = ap.parse_args(argv)
    base = args.base
    if base is not None and (not base.strip() or set(base) == {"0"}):
        print(f"FAIL the base revision {base!r} is empty or all zeros; it is never taken as first publication")
        print("RESULT FAIL (1 problem(s))")
        return 1
    try:
        errs = check(args.root.resolve(), base)
    except (subprocess.CalledProcessError, OSError) as exc:
        print(f"ERROR: cannot read git: {exc}")
        return 2
    for e in errs:
        print(f"FAIL {e}")
    print("RESULT", "FAIL" if errs else "PASS", f"({len(errs)} problem(s))" + ("" if base else ", no base revision: history not compared"))
    return 1 if errs else 0


if __name__ == "__main__":
    sys.exit(main())
