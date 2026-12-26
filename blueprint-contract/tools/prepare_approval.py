#!/usr/bin/env python3
"""Prepare an approval for a person to read and save. Test mode, reference implementation. It approves nothing and writes nothing.

Usage (standard library only, no network):
  prepare_approval.py --config CONFIG.json --capability CAP --target TARGET --draft D-1.json --review D-2.json \\
      --approver person://X --prepared-by ROLE --id APPROVAL-ID --expiry 2030-01-02T09:00:00Z [--mandate ID]

CONFIG is the checked-actions configuration. The draft and the review are the saved files of the test connector. It reads the draft, the route
and the sources now, and prints two things: in plain words what would be approved, and the finished approval record (action hash, baselines
and the draft's fingerprint, the SHA-256 of the draft file's bytes). The person reads the first, and saves the second as
`approvals/ID.json` in the control store, which this program never writes. It prints no record, and exits 1, when the review is not a PASS on
this draft's fingerprint, when a source differs from the revision the review recorded, when a stop is set, or when the approver or preparer
is not allowed. Exit 2: the configuration or an input cannot be read.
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

RECORDED = re.compile(r"^Source (\S+): revision (\S+)$", re.M)


def fail(code, *lines):
    print("\n".join(lines))
    return code


def main(argv=None) -> int:
    ap = argparse.ArgumentParser(description="Prepare an approval for a person to read and save")
    for name in ("config", "capability", "target", "draft", "review", "approver", "prepared-by", "id", "expiry"):
        ap.add_argument("--" + name, required=True)
    ap.add_argument("--mandate")
    args = ap.parse_args(argv)
    cfg = CA.configuration(Path(args.config))
    route = cfg["routes"].get(args.capability)
    if route is None or not route.get("draft") or not CA.TIME.fullmatch(args.expiry) or not CA.ID.fullmatch(args.id):
        return fail(2, "REFUSED: no draft-bound route for that capability, or the expiry or the ID is malformed.")
    try:
        raw = Path(args.draft).read_bytes()
        draft, review = json.loads(raw), json.loads(Path(args.review).read_bytes())
        control = Path(cfg["control"])
        now = {n: CA.load(control / "sources" / f"{n}.json", fractions=True)["revision"] for n in route["relies_on"] + route["act_only"]}
        stop = CA.load(control / "stop.json")
        epoch = CA.load(control / "policy-epoch.json")["epoch"]
        limits = CA.load(control / "limits.json")
    except (OSError, ValueError, KeyError, CA.Unreadable) as exc:
        return fail(2, f"REFUSED: something to read is missing or damaged ({exc.__class__.__name__}: {exc}).")
    fingerprint = hashlib.sha256(raw).hexdigest()
    first = review["content"].splitlines()[0].split() if review.get("content") else []
    problems = []
    if first != [draft["id"], fingerprint, "PASS"]:
        problems.append(f"the review does not open with '{draft['id']} {fingerprint} PASS': it is not a PASS on this draft's fingerprint")
    recorded = dict(RECORDED.findall(review.get("content", "")))
    for name in route["relies_on"]:
        if recorded.get(name) != str(now[name]):
            problems.append(f"source {name}: the review recorded revision {recorded.get(name)}, now it is {now[name]}")
    if {"all", cfg["department"], route["route"], args.capability} & set(stop["stopped"]):
        problems.append("a stop is set for this route")
    problem = CA.people_problem(cfg, route, args.approver, args.prepared_by, "")
    if problem:
        problems.append(problem)
    if problems:
        return fail(1, "NO RECORD. Nothing here can be approved:", *("- " + p for p in problems))
    payload = {"draft_id": draft["id"], "draft_sha256": fingerprint, "draft": draft["content"]}
    record = {"id": args.id, "approver": args.approver, "prepared_by": args.prepared_by, "expiry": args.expiry,
              "limits_revision": limits["revision"], "policy_epoch": epoch, "mandate": args.mandate, "withdrawn": False,
              "baselines": {n: now[n] for n in route["relies_on"]}, "draft_sha256": fingerprint,
              "action_hash": CA.action_hash(args.capability, args.target, CA.payload_digest(payload), route["route"], limits["revision"], epoch, args.expiry)}
    caps = limits["caps"].get(route["route"]) or "none set for this route"
    print("\n".join([
        "WHAT YOU WOULD APPROVE (this tool approves nothing; you save the record below yourself)",
        f"Action: {args.capability} on {args.target}, route {route['route']}, once, until {args.expiry}.",
        f"Draft {draft['id']}, fingerprint {fingerprint} (SHA-256 of the saved file), checked by {review['id']}: PASS on that fingerprint.",
        "Content, word for word:", draft["content"].rstrip("\n"),
        "Sources the draft relied on, as the review recorded them and as they are now: "
        + ", ".join(f"{n} revision {now[n]}" for n in route["relies_on"]),
        "Sources only the act relies on, read now: " + (", ".join(f"{n} revision {now[n]}" for n in route["act_only"]) or "none"),
        f"Limits: revision {limits['revision']}, caps {caps}. Policy epoch {epoch}. Stop: none for this route.",
        f"Approver {args.approver}, duty {route['duty']}. Prepared by {args.prepared_by}.",
        "Payload the caller must send, exactly: " + CA.canon(payload),
        "", f"RECORD (save as approvals/{args.id}.json)", json.dumps(record, indent=1, sort_keys=True)]))
    return 0


if __name__ == "__main__":
    sys.exit(main())
