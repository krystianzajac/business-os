#!/usr/bin/env python3
"""Prepare an approval for a person to read and save. Test mode, reference implementation. It approves nothing and writes nothing.

Usage (standard library only, no network):
  prepare_approval.py --config CONFIG.json --capability CAP --target TARGET --draft D-1.json --review D-2.json \\
      --approver person://X --id APPROVAL-ID --expiry 2030-01-02T09:00:00Z [--mandate ID] [--person-checked SOURCE=REVISION ...]

CONFIG is the checked-actions configuration. The draft and the review are the saved files of the test connector; who prepared the draft and who
reviewed it are read from those files (their `role`), never from the command line. It reads the draft, the review, the route and the sources
now, and prints two things: in plain words what would be approved, and, as the last block, the finished approval record (action hash,
baselines and the fingerprints of the draft and of the review, the SHA-256 of each file's bytes). The person reads the first, and saves the second as
`approvals/ID.json` in the control store, which this program never writes.

Everything that comes from a file is shown escaped (control, format, line-separator and non-ASCII space characters as \\x.. or \\u....), and
the draft's text line by line behind `| `, so that a draft cannot imitate this form: the one line that starts with `RECORD (save as` is the
real one, and what follows it is the record. It prints no record, and exits 1, when: a file's own `sha256` does not match its text; the review
is not a PASS on this draft's fingerprint; the review comes from the draft's own role, from the approver, from a role that is not in the
rendered files, or from another instance family; the review lacks, rewords or adds a `Person checks: SOURCE: what` line for a part that the route's
configuration says only a person checks, or names that part anywhere but that line (a claim); the approver has not named each such part as checked with the
revision of the source now (`--person-checked SOURCE=REVISION`, a statement, not proof); a source is recorded twice or is not one of the route's; a source differs from the revision the
review recorded; a stop is set; or the approver is not allowed. Exit 2: the configuration or an input cannot be read.
"""
from __future__ import annotations

import argparse
import hashlib
import json
import re
import sys
import unicodedata
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
import checked_actions as CA  # noqa: E402

PERSON = re.compile(r"^Person checks: (\S+): (.*\S)[ \t]*$", re.M)
RECORDED = re.compile(r"^Source (\S+): revision (.*\S)[ \t]*$", re.M)  # the whole field: a revision may be an as-of time with spaces
FIELDS = ("id", "instance", "role", "system", "action", "content", "sha256")


def safe(x) -> str:
    """Text that came from a file, made visible: nothing in it can move the cursor, hide a character, reorder a line or end a line."""
    out = []
    for ch in str(x):
        if ch == "\\":
            out.append("\\\\")
        elif ch != " " and (unicodedata.category(ch)[0] in "CZ"):
            out.append(f"\\x{ord(ch):02x}" if ord(ch) < 256 else f"\\u{ord(ch):04x}" if ord(ch) < 0x10000 else f"\\U{ord(ch):08x}")
        else:
            out.append(ch)
    return "".join(out)


def fail(code, *lines):
    print("\n".join(lines))
    return code


def family(instance) -> str:
    """`identity://example-ltd/finance-operator/instance-1` belongs to the family `example-ltd`."""
    m = re.match(r"identity://([^/]+)/", instance)
    return m[1] if m else ""


def read_record(raw):
    """A saved connector record whose own `sha256` matches its text, else None."""
    doc = json.loads(raw)
    ok = isinstance(doc, dict) and all(isinstance(doc.get(f), str) for f in FIELDS) and hashlib.sha256(doc["content"].encode("utf-8")).hexdigest() == doc["sha256"]
    return doc if ok else None


def main(argv=None) -> int:
    ap = argparse.ArgumentParser(description="Prepare an approval for a person to read and save")
    for name in ("config", "capability", "target", "draft", "review", "approver", "id", "expiry"):
        ap.add_argument("--" + name, required=True)
    ap.add_argument("--mandate")
    ap.add_argument("--person-checked", action="append", default=[], metavar="SOURCE=REVISION")
    args = ap.parse_args(argv)
    cfg = CA.configuration(Path(args.config))
    route = cfg["routes"].get(args.capability)
    if route is None or not route.get("draft") or not CA.TIME.fullmatch(args.expiry) or not CA.ID.fullmatch(args.id):
        return fail(2, "REFUSED: no draft-bound route for that capability, or the expiry or the ID is malformed.")
    try:
        # each file is read once: what is checked, shown and fingerprinted is the same bytes
        raw, review_raw = Path(args.draft).read_bytes(), Path(args.review).read_bytes()
        draft, review = read_record(raw), read_record(review_raw)
        control = Path(cfg["control"])
        names = route["relies_on"] + route["act_only"]
        docs = {n: CA.load(control / "sources" / f"{n}.json", fractions=True) for n in names}
        now = {n: d["revision"] for n, d in docs.items()}
        revoked = CA.load(control / "revocations.json")["revoked"]
        stop = CA.load(control / "stop.json")
        epoch = CA.load(control / "policy-epoch.json")["epoch"]
        limits = CA.load(control / "limits.json")
    except (OSError, ValueError, KeyError, CA.Unreadable) as exc:
        return fail(2, f"REFUSED: something to read is missing or damaged ({exc.__class__.__name__}: {safe(exc)}).")
    if draft is None or review is None:
        return fail(1, "NO RECORD. A saved file is damaged: its own sha256 does not match its text, or a field is missing.")
    fingerprint = hashlib.sha256(raw).hexdigest()
    review_fingerprint = hashlib.sha256(review_raw).hexdigest()
    preparer, reviewer = draft["role"], review["role"]  # from the files the connector wrote, not from the command line
    first = review["content"].splitlines()[0].split() if review["content"] else []
    problems = []
    if first != [draft["id"], fingerprint, "PASS"]:
        problems.append(f"the review does not open with '{safe(draft['id'])} {fingerprint} PASS': it is not a PASS on this draft's fingerprint")
    if CA.same_name(reviewer, preparer):
        problems.append(f"the review comes from the same role as the draft ({safe(reviewer)})")
    if CA.same_name(reviewer, args.approver):
        problems.append(f"the review comes from the approver ({safe(reviewer)})")
    for who, role in (("draft", preparer), ("review", reviewer)):
        if role not in cfg["_known_roles"]:
            problems.append(f"the {who}'s role ({safe(role)}) is not a role of the rendered files")
    if not family(draft["instance"]) or family(draft["instance"]) != family(review["instance"]):
        problems.append(f"the draft ({safe(draft['instance'])}) and the review ({safe(review['instance'])}) are not of one instance family")
    found = RECORDED.findall(review["content"])
    recorded = dict(found)
    for name in sorted({n for n, _ in found}):
        if sum(1 for n, _ in found if n == name) > 1:
            problems.append(f"source {safe(name)} is recorded more than once in the review")
        if name not in names:
            problems.append(f"source {safe(name)} in the review is not a source of this route")
    wanted = route.get("person_checks", {})
    lines = PERSON.findall(review["content"])
    for name, what in sorted(wanted.items()):
        if lines.count((name, what)) != 1:
            problems.append(f"the review does not hold exactly one line 'Person checks: {safe(name)}: {safe(what)}', so it is void")
        if sum(what.lower() in line.lower() for line in review["content"].splitlines()) != 1:
            problems.append(f"the review names {safe(what)} outside its Person checks line, which claims a part that only a person checks, so it is void")
    for name, what in sorted(set(lines) - {(n, w) for n, w in wanted.items()}):
        problems.append(f"the review has a line 'Person checks: {safe(name)}: {safe(what)}' that the route's configuration does not name, so it is void")
    confirmed = dict(c.partition("=")[::2] for c in args.person_checked)
    if len(confirmed) != len(args.person_checked) or not all(confirmed.values()):
        problems.append("a --person-checked is repeated or has no revision")
    for name in sorted(set(wanted) | set(confirmed)):
        if name not in wanted:
            problems.append(f"--person-checked names {safe(name)}, which is not a part that this route leaves to a person")
        elif confirmed.get(name) is None:
            problems.append(f"the approver has not named {safe(name)} as checked by a person (--person-checked {safe(name)}=REVISION)")
        elif confirmed[name] != str(now[name]):
            problems.append(f"the approver saw {safe(name)} at revision {safe(confirmed[name])}, now it is {safe(now[name])}")
    for name in route["relies_on"]:
        if recorded.get(name) != str(now[name]):
            problems.append(f"source {name}: the review recorded revision {safe(recorded.get(name))}, now it is {safe(now[name])}")
    if {"all", cfg["department"], route["route"], args.capability} & set(stop["stopped"]):
        problems.append("a stop is set for this route")
    if {args.id, args.mandate} & set(revoked):
        problems.append("this approval ID or this mandate is in the revocations")
    problem = CA.people_problem(cfg, route, args.approver, preparer, "")
    if problem:
        problems.append(safe(problem))
    if problems:
        return fail(1, "NO RECORD. Nothing here can be approved:", *("- " + p for p in problems))
    payload = {"draft_id": draft["id"], "draft_sha256": fingerprint, "draft": draft["content"], "review_id": review["id"], "review_sha256": review_fingerprint}
    record = {"id": args.id, "approver": args.approver, "prepared_by": preparer, "expiry": args.expiry,
              "limits_revision": limits["revision"], "policy_epoch": epoch, "mandate": args.mandate, "withdrawn": False,
              "baselines": {n: now[n] for n in route["relies_on"]}, "draft_sha256": fingerprint,
              "person_checked": {n: now[n] for n in sorted(wanted)},  # the source's own value with its own type, once the text of the confirmation matched it
              "review_id": review["id"], "review_sha256": review_fingerprint,
              "action_hash": CA.action_hash(args.capability, args.target, CA.payload_digest(payload), route["route"], limits["revision"], epoch, args.expiry)}
    def shown(text):
        lines = text.split("\n")
        if lines and lines[-1] == "":
            lines.pop()
        return lines
    lines, review_lines = shown(draft["content"]), shown(review["content"])
    caps = safe(limits["caps"].get(route["route"]) or "none set for this route")
    print("\n".join([
        "WHAT YOU WOULD APPROVE (this tool approves nothing; you save the record below yourself)",
        *(["A PERSON CHECKS THESE, NOT THE REVIEWER. You named each as checked, at the revision shown; that is your statement, not proof:"]
          + [f"  {safe(n)}: {safe(w)} (revision {safe(confirmed[n])})" for n, w in sorted(wanted.items())] if wanted else []),
        f"Action: {safe(args.capability)} on {safe(args.target)}, route {safe(route['route'])}, once, until {safe(args.expiry)} (UTC), by role {safe(', '.join(cfg['_roles']))}.",
        f"Draft {safe(draft['id'])} by role {safe(preparer)}, fingerprint {fingerprint} (SHA-256 of the saved file).",
        f"Content of the draft: {len(lines)} lines, {len(draft['content'])} characters; each line follows behind '| ', with unusual characters shown escaped:",
        *("| " + safe(line) for line in lines),
        f"The whole review {safe(review['id'])} by role {safe(reviewer)}, fingerprint {review_fingerprint}: {len(review_lines)} lines, {len(review['content'])} characters, the same way "
        "(a reservation of the reviewer is in it):",
        *("| " + safe(line) for line in review_lines),
        "Sources the draft relied on, as the review recorded them and as they are now: " + "; ".join(f"{safe(n)} = {safe(CA.canon(docs[n]))}" for n in route["relies_on"]),
        "Sources only the act relies on, read now: " + ("; ".join(f"{safe(n)} = {safe(CA.canon(docs[n]))}" for n in route["act_only"]) or "none"),
        f"Limits: revision {safe(limits['revision'])}, caps {caps}. Policy epoch {safe(epoch)}. Stop: none for this route.",
        f"Approver {safe(args.approver)}, duty {safe(route['duty'])}. Prepared by {safe(preparer)}.",
        "Payload the caller must send, exactly: " + CA.canon(payload),
        "", f"RECORD (save as approvals/{args.id}.json)", json.dumps(record, indent=1, sort_keys=True)]))
    return 0


if __name__ == "__main__":
    sys.exit(main())
