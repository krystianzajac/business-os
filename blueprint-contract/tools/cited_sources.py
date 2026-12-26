#!/usr/bin/env python3
"""The carrier's program for "the sources the draft cites": it makes, and checks again, the list that stands for them. Test mode, reference implementation.

Usage (standard library only, no network):
  cited_sources.py make  --control CONTROL --id cited-ID --item ITEM --draft D-1.json \\
      --reviewer-render REVIEWER.json --sheet SHEET.md [--entry NAME=ORIGIN ...] [--exhibit NAME=ORIGIN ...] [--person-checks NAME=WHAT ...]
  cited_sources.py check --control CONTROL --id cited-ID [--draft D-1.json]

A draft names every source it cites on one line of its own, `Sources cited (N): NAME, NAME` (`Sources cited (0): none` for none). `make` reads that line from
the saved draft, so the carrier cannot leave a source out or add one: the entries it is given must be exactly those names, each read now from its record in
CONTROL (`sources/NAME.json`, which must have a revision). `--entry` is a source that the reviewer reads with its own access, `--exhibit` one that it reads as an
exhibit, `--person-checks` the part of an entry that only a person checks (a person's check, as the sheet's tables name it). ORIGIN says where the carrier read the
source (for `--entry`, `SYSTEM/path`: the system is the first part). How the reviewer reads an entry is checked, not believed: `--reviewer-render` is the reviewer's
rendered configuration, and an `--entry` needs `SYSTEM.read` on its access list; `--sheet` is the team's sheet, and a source that its table marks `exhibit` for the
reviewer cannot be listed as own access. The list is written once, as `sources/cited-ID.json`, tied to the item and to the draft's fingerprint (the SHA-256 of the saved file), with a revision that
this program forms from its content; nobody calculates it. It is never overwritten or edited: a changed draft or a moved source needs a new list under a new ID.
It prints the list as the carrier puts it into the agents' tasks. `check` reads the list and every entry again and says which entries have moved since it was made.

Exit codes: 0 done (or nothing moved), 1 refused (the draft, an entry or an argument is wrong, an entry moved, or the ID is taken), 2 a record cannot be read.
"""
from __future__ import annotations

import argparse
import hashlib
import json
import re
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
import checked_actions as CA  # noqa: E402
import prepare_approval as PA  # noqa: E402


def pairs(items, flag):
    """`NAME=TEXT` arguments as a dict; None if one is malformed or a name is given twice."""
    out = {}
    for item in items:
        name, eq, text = item.partition("=")
        if not eq or not CA.NAME.fullmatch(name) or name in out or not CA.line_text(text):
            print(f"REFUSED: {flag} {item!r} is not NAME=TEXT with a record name once, and a text of one plain line with no '|' or '<<'.")
            return None
        out[name] = text
    return out


def reviewer_reads(render_path) -> set:
    """The capabilities on the reviewer's rendered access list."""
    doc = json.loads(Path(render_path).read_text(encoding="utf-8"))
    return set(doc["permissions"]["allow"])


def exhibits_of(sheet_path) -> set:
    """The sources that the sheet's table "How each source is read" marks `exhibit` for the reviewer (its third column)."""
    text = Path(sheet_path).read_text(encoding="utf-8")
    part = text.split("\n## How each source is read\n", 1)[1].split("\n## ", 1)[0]
    found = set()
    for line in part.splitlines():
        cells = [c.strip() for c in line.strip().strip("|").split("|")]
        if line.startswith("| `") and len(cells) >= 3 and cells[2] == "`exhibit`":
            found |= set(re.findall(r"`([^`]+)`", cells[0]))
    return found


def block(list_id, doc, revision=None) -> str:
    """The list as it goes into a task: plain lines between two markers, each entry on a line of its own."""
    lines = [f"<<cited list {list_id}>>", f"item {doc['item']}", f"draft {doc['draft_sha256']}", f"revision {revision or doc['revision']}", f"entries {doc['count']}"]
    lines += [f"{e['name']} | {e['origin']} | revision {e['revision']} | {e['read']}" + (f" | a person checks: {e['person_checks']}" if e["person_checks"] else "") for e in doc["entries"]]
    return "\n".join(lines + ["<<end cited list>>"])


def draft_of(path):
    """(the saved draft, its fingerprint), or None: the draft is a connector record whose own sha256 matches its text."""
    raw = Path(path).read_bytes()
    record = PA.read_record(raw)
    return (record, hashlib.sha256(raw).hexdigest()) if record is not None else None


def make(args) -> int:
    control = Path(args.control)
    own, exhibits, parts = pairs(args.entry, "--entry"), pairs(args.exhibit, "--exhibit"), pairs(args.person_checks, "--person-checks")
    if own is None or exhibits is None or parts is None:
        return 1
    if not CA.LIST_ID.fullmatch(args.id) or not CA.line_text(args.item):
        print("REFUSED: the list's ID is `cited-` and lower-case letters, digits and hyphens, and the item is one plain line.")
        return 1
    try:
        found = draft_of(args.draft)
    except (OSError, ValueError):
        print("REFUSED: the draft cannot be read.")
        return 2
    if found is None:
        print("REFUSED: the draft is damaged: its own sha256 does not match its text, or a field is missing.")
        return 1
    draft, fingerprint = found
    said = CA.cited_names(draft["content"])
    if said is None:
        print("REFUSED: the draft has not exactly one well formed line 'Sources cited (N): NAME, NAME', so there is nothing to list.")
        return 1
    origins = {**own, **exhibits}
    problems = []
    try:
        allowed, marked = reviewer_reads(args.reviewer_render), exhibits_of(args.sheet)
    except (OSError, ValueError, KeyError, IndexError, TypeError):
        print("REFUSED: the reviewer's rendered configuration or the team's sheet cannot be read, so how the reviewer reads an entry cannot be checked.")
        return 2
    for name, origin in sorted(own.items()):  # own access is checked against the reviewer's configuration and the sheet, not believed
        system = origin.split("/", 1)[0] if "/" in origin else ""
        if not {f"{system}.read", f"test-connector.{system}.read"} & allowed:  # a test-mode render prefixes every capability with its connector
            problems.append(f"{name} is listed as own access, and the reviewer's configuration has no read capability for its origin ({origin})")
        if name in marked:
            problems.append(f"{name} is listed as own access, and the sheet marks it as an exhibit for the reviewer")
    if set(own) & set(exhibits):
        problems.append("an entry is both read with own access and as an exhibit")
    if set(parts) - set(origins):
        problems.append("a person's check is named for " + ", ".join(sorted(set(parts) - set(origins))) + ", which is no entry")
    if set(said) - set(origins):
        problems.append("cited and not listed: " + ", ".join(sorted(set(said) - set(origins))))
    if set(origins) - set(said):
        problems.append("listed and not cited: " + ", ".join(sorted(set(origins) - set(said))))
    if problems:
        print("REFUSED: the list would not be what the draft cites:\n" + "\n".join("- " + p for p in problems))
        return 1
    entries = []
    for name in said:
        try:
            revision = CA.load(control / "sources" / f"{name}.json", fractions=True).get("revision")
        except CA.Unreadable:
            revision = None
        if not CA.revision_value(revision):
            print(f"REFUSED: the source {name} cannot be read from the control store, or has no revision.")
            return 2
        entries.append({"name": name, "origin": origins[name], "read": "exhibit" if name in exhibits else "own access", "revision": revision, "person_checks": parts.get(name)})
    doc = {"item": args.item, "draft": draft["id"], "draft_sha256": fingerprint, "count": len(entries), "entries": entries,
           "revision": CA.cited_revision(args.item, fingerprint, entries)}
    try:
        CA.create(control / "sources" / f"{args.id}.json", doc)
    except FileExistsError:
        print(f"REFUSED: the list {args.id} exists already, and a list is never overwritten: make a new one under a new ID.")
        return 1
    except OSError as exc:
        print(f"REFUSED: the list could not be written ({exc.__class__.__name__}).")
        return 2
    print(block(args.id, doc))
    return 0


def check(args) -> int:
    try:
        listed = CA.cited_list(Path(args.control), args.id)
    except CA.Unreadable as exc:
        print(f"REFUSED: a record cannot be read, or is damaged: {exc}.")
        return 2
    doc = listed["doc"]
    problems = [f"{n} has moved: the list has revision {next(e['revision'] for e in doc['entries'] if e['name'] == n)}, now it is {listed['fresh'][n]}" for n in listed["moved"]]
    if args.draft:
        try:
            found = draft_of(args.draft)
        except (OSError, ValueError):
            print("REFUSED: the draft cannot be read.")
            return 2
        if found is None or found[1] != doc["draft_sha256"]:
            problems.append("the draft is not the one that the list was made for")
        elif CA.cited_names(found[0]["content"]) is None or set(CA.cited_names(found[0]["content"])) != {e["name"] for e in doc["entries"]}:
            problems.append("the list does not hold what the draft cites")
    if problems:
        print(f"MOVED: the list {args.id} is not as it was made (revision {doc['revision']}, now {listed['revision']}):\n" + "\n".join("- " + p for p in problems))
        return 1
    print(f"UNCHANGED: the list {args.id} is as it was made (revision {doc['revision']}).")
    return 0


def main(argv=None) -> int:
    ap = argparse.ArgumentParser(description="Make, and check again, the list of the sources that a draft cites")
    sub = ap.add_subparsers(dest="command", required=True)
    m = sub.add_parser("make")
    for name in ("control", "id", "item", "draft", "reviewer-render", "sheet"):
        m.add_argument("--" + name, required=True)
    for name in ("entry", "exhibit", "person-checks"):
        m.add_argument("--" + name, action="append", default=[], metavar="NAME=TEXT")
    c = sub.add_parser("check")
    for name in ("control", "id"):
        c.add_argument("--" + name, required=True)
    c.add_argument("--draft")
    args = ap.parse_args(argv)
    return make(args) if args.command == "make" else check(args)


if __name__ == "__main__":
    sys.exit(main())
