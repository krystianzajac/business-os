#!/usr/bin/env python3
"""The carrier's program for "the sources the draft cites": it makes, and checks again, the list that stands for them. Test mode, reference implementation.

Usage (standard library only, no network):
  cited_sources.py make  --control CONTROL --id cited-ID --item ITEM --draft D-1.json \\
      --reviewer-render REVIEWER.json --sheet SHEET.md --route ROUTE [--entry NAME=ORIGIN ...] [--exhibit NAME=ORIGIN ...] [--person-checks NAME=WHAT ...]
  cited_sources.py check --control CONTROL --id cited-ID [--draft D-1.json]

A draft names every source it cites on one line of its own, `Sources cited (N): NAME, NAME` (`Sources cited (0): none` for none). `make` reads that line from
the saved draft, so the carrier cannot leave a source out or add one: the entries it is given must be exactly those names, each read now from its record in
CONTROL (`sources/NAME.json`, which must have a revision). `--entry` is a source that the reviewer reads with its own access, `--exhibit` one that it reads as an
exhibit, `--person-checks` the part of an entry that only a person checks, which must be exactly the words of the sheet's table (`a person checks: WHAT`) for a source
that it marks, and nothing for one that it does not; where the sheet marks the whole list, this program writes that part into the list itself. ORIGIN says where the carrier read the
source, as `SYSTEM/path`: the system is the first part. An entry inherits its rule from the sheet: its origin must be a system of the data column of the route's row
in the "Routes" table (`--route`), and how it is read must be one that the collective row ("the reviewer reads each entry: own access or exhibit" or "exhibit") allows. How the reviewer reads an entry is checked, not believed: `--reviewer-render` is the reviewer's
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


def sheet_parts(sheet_path):
    """({source: WHAT} for every row of the sheet's table that says `a person checks: WHAT`, the sources whose reviewer cell is `cited list`)."""
    text = Path(sheet_path).read_text(encoding="utf-8")
    part = text.split("\n## How each source is read\n", 1)[1].split("\n## ", 1)[0]
    parts, lists, records = {}, set(), {}
    for line in part.splitlines():
        cells = [c.strip() for c in line.strip().strip("|").split("|")]
        if not (line.startswith("| `") and len(cells) >= 4):
            continue
        names = re.findall(r"`([^`]+)`", cells[0])
        said = re.search(r"a person checks:\s*(\S.*)$", cells[3])
        parts.update({n: said[1].strip() for n in names} if said else {})
        where = re.search(r"the person looks at the record `([^`]+)`", cells[3])
        records.update({n: where[1] for n in names} if where and said else {})
        if cells[2] == "`cited list`":
            lists |= set(names)
    return parts, lists, records


def route_data(sheet_path, route):
    """The systems of the data column (the last) of the sheet's "Routes" table for this route, or None if the sheet has no such route."""
    text = Path(sheet_path).read_text(encoding="utf-8")
    part = text.split("\n## Routes\n", 1)[1].split("\n## ", 1)[0]
    for line in part.splitlines():
        cells = [c.strip() for c in line.strip().strip("|").split("|")]
        if line.startswith("| ") and cells[0] == route:
            return {x.strip() for x in cells[-1].split(",") if x.strip()}
    return None


def collective_row(sheet_path):
    """(how the reviewer reads each entry, the record the person looks at, the systems that the row allows or None for the route's data column) from the sheet's row that
    says `cited list`."""
    text = Path(sheet_path).read_text(encoding="utf-8")
    part = text.split("\n## How each source is read\n", 1)[1].split("\n## ", 1)[0]
    for line in part.splitlines():
        cells = [c.strip() for c in line.strip().strip("|").split("|")]
        if line.startswith("| `") and len(cells) >= 4 and cells[2] == "`cited list`":
            mode = re.search(r"the reviewer reads each entry: (own access or exhibit|exhibit); entries come from: (the route's data column|[a-z][a-z0-9 -]*(?:, [a-z][a-z0-9 -]*)*);", cells[3])
            seen = re.search(r"the person looks at the record `([^`]+)`", cells[3])
            if mode:
                return mode[1], (seen[1] if seen else None), (None if mode[2].startswith("the route") else {x.strip() for x in mode[2].split(",")})
    raise ValueError("no collective row")


def block(list_id, doc, revision=None) -> str:
    """The list as it goes into a task: plain lines between two markers, each entry on a line of its own."""
    lines = [f"<<cited list {list_id}>>", f"item {doc['item']}", f"draft {doc['draft_sha256']}", f"revision {revision or doc['revision']}", f"entries {doc['count']}"]
    lines += [f"whole list | a person checks: {doc['person_checks']}"] if doc["person_checks"] else []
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
        sheet_part, sheet_lists, sheet_record = sheet_parts(args.sheet)
    except (OSError, ValueError, KeyError, IndexError, TypeError):
        print("REFUSED: the reviewer's rendered configuration or the team's sheet cannot be read, so how the reviewer reads an entry cannot be checked.")
        return 2
    try:
        route_systems, (mode, person_record, row_systems) = route_data(args.sheet, args.route), collective_row(args.sheet)
        data = route_systems
    except (OSError, ValueError, IndexError):
        data = None
    if data is None:
        print(f"REFUSED: the sheet has no route {args.route} or no row for the cited list, so what an entry may be cannot be checked.")
        return 1
    for name, origin in sorted({**own, **exhibits}.items()):  # an entry inherits its origin from the data column of the route's row
        system = origin.split("/", 1)[0]
        if system not in data:  # an origin must be allowed by the route AND by the row for the list: the intersection, not the wider list
            problems.append(f"{name}: its origin {origin} is not a system of the data column of route {args.route} ({', '.join(sorted(data))})")
        elif row_systems is not None and system not in row_systems:
            problems.append(f"{name}: its origin {origin} is not a system that the sheet's row for the list allows ({', '.join(sorted(row_systems))})")
    if own and mode == "exhibit":
        problems.append("the sheet's row for the list says that the reviewer reads every entry as an exhibit, so " + ", ".join(sorted(own)) + " cannot be own access")
    for name, origin in sorted(own.items()):  # own access is checked against the reviewer's configuration and the sheet, not believed
        system = origin.split("/", 1)[0] if "/" in origin else ""
        if not {f"{system}.read", f"test-connector.{system}.read"} & allowed:  # a test-mode render prefixes every capability with its connector
            problems.append(f"{name} is listed as own access, and the reviewer's configuration has no read capability for its origin ({origin})")
        if name in marked:
            problems.append(f"{name} is listed as own access, and the sheet marks it as an exhibit for the reviewer")
    if set(own) & set(exhibits):
        problems.append("an entry is both read with own access and as an exhibit")
    for name in sorted(said):  # a person's part is the sheet's: exactly its words for every source it marks, and none for a source it does not
        if parts.get(name) != sheet_part.get(name):
            what = "gives none" if name not in parts else "gives other words" if name in sheet_part else "names a part that the sheet does not"
            problems.append(f"the sheet's person's check for {name} is {sheet_part.get(name)!r}, and the carrier {what} ({parts.get(name)!r})")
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
            revision = CA.revision_of(CA.load(control / "sources" / f"{name}.json", fractions=True))
        except CA.Unreadable:
            revision = None
        if not CA.revision_value(revision):
            print(f"REFUSED: the source {name} cannot be read from the control store, or has no revision.")
            return 2
        if parts.get(name) and sheet_record.get(name) != name:  # the record that the person looks at, where it is not the source itself, must be readable now
            try:
                if not CA.revision_value(CA.revision_of(CA.load(control / "sources" / f"{sheet_record[name]}.json", fractions=True))):
                    raise CA.Unreadable(name)
            except (CA.Unreadable, KeyError):
                print(f"REFUSED: the record {sheet_record.get(name)}, which the person looks at for {name}, cannot be read or has no revision.")
                return 2
        entries.append({"name": name, "origin": origins[name], "read": "exhibit" if name in exhibits else "own access", "revision": revision, "person_checks": parts.get(name),
                        "person_record": sheet_record.get(name) if parts.get(name) else None})
    whole = next((sheet_part[n] for n in sorted(sheet_lists) if n in sheet_part), None)  # the sheet's part for the whole list, written by this program
    if whole and person_record:  # what the person looks at has a record and a revision of its own, which must be readable now
        try:
            if not CA.revision_value(CA.revision_of(CA.load(control / "sources" / f"{person_record}.json", fractions=True))):
                raise CA.Unreadable(person_record)
        except CA.Unreadable:
            print(f"REFUSED: the record {person_record}, which the person looks at, cannot be read or has no revision.")
            return 2
    record = person_record if whole else None
    doc = {"item": args.item, "draft": draft["id"], "draft_sha256": fingerprint, "count": len(entries), "entries": entries, "person_checks": whole, "person_record": record,
           "revision": CA.cited_revision(args.item, fingerprint, entries, whole, record)}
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
    for name in ("control", "id", "item", "draft", "reviewer-render", "sheet", "route"):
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
