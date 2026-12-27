#!/usr/bin/env python3
"""Prepare an approval for a person to read and save. Test mode, reference implementation. It approves nothing and writes nothing.

Usage (standard library only, no network):
  prepare_approval.py --config CONFIG.json --state STATE --capability CAP --target TARGET --draft D-1.json --review D-2.json \\
      --approver person://X --id APPROVAL-ID --expiry 2030-01-02T09:00:00Z [--duty DUTY] [--mandate ID] [--cited-list ID] [--person-checked SOURCE=REVISION ...]

CONFIG is the checked-actions configuration. The draft and the review are the saved files of the test connector; who prepared the draft and who
reviewed it are read from those files (their `role`), never from the command line. It reads the draft, the review, the route and the sources
now, and prints two things: in plain words what would be approved, and, as the last block, the finished approval record (action hash,
baselines and the fingerprints of the draft and of the review, the SHA-256 of each file's bytes). The person reads the first, and saves the second as
`approvals/ID.json` in the control store, which this program never writes.

It shows three more things that the decision depends on. First, every earlier attempt of the same action (same capability, target and content) and, apart,
the similar ones (same target, other content), read from the service's own STATE folder, read only: the form has no call on the service and writes nothing
there. Second, an amount or a count that the draft names in a field of its own (never read out of its text) beside the route's cap and what is left up to
it. Where the limits record states a running total for the route (`total`), the form also shows what is used in the period, this action and what is left, and gives no record for an action that would go over it (`--now` is for tests). Third, for a route that names several duties, who has approved, who is still missing and that one approval alone is not enough; `--duty` says which duty
this record is for.

A route whose draft relies on "the sources the draft cites" has a cited list for each item, made by the carrier's program (cited_sources.py), and `--cited-list` names it. The
form reads the list and every entry again, forms the list's revision from them, shows each entry, and records the list's ID and revision in the approval; the review must hold one
`Source NAME: revision R` for each entry and one for the list itself, and the list must be the one made for this draft and hold exactly the sources that the draft's own line
`Sources cited (N): NAME, NAME` names.

Everything that comes from a file is shown escaped (control, format, line-separator and non-ASCII space characters as \\x.. or \\u....), and
the draft's text line by line behind `| `, so that a draft cannot imitate this form: the one line that starts with `RECORD (save as` is the
real one, and what follows it is the record. It prints no record, and exits 1, when: a file's own `sha256` does not match its text; the review
is not a PASS on this draft's fingerprint; the review comes from the draft's own role, from the approver, from a role that is not in the
rendered files, or from another instance family; the review lacks, rewords or adds a `Person checks: SOURCE: what` line for a part that the route's
configuration says only a person checks, or has more than one Source line for it; the list of cited sources is not the one of this draft, does not hold what the draft cites, or is damaged (exit 2: an entry that cannot be read); an earlier attempt of the same action was applied (already done) or is held
(first somebody settles it); an amount or a count is over its cap, has no cap, is missing where the route limits it, or is not confirmed by exactly one
`Amount checked: N` or `Count checked: N` line of the review; the duty is not one of the route's, is already approved, or the person already approved this
action for another duty; the approver has not named each such part as checked with the
revision of the source now (`--person-checked SOURCE=REVISION`, a statement, not proof); a source is recorded twice or is not one of the route's; a source differs from the revision the
review recorded; a stop is set; or the approver is not allowed. Exit 2: the configuration or an input cannot be read, the service's state included (a state that is missing,
damaged, or whose receipt chain does not verify gives no record).
"""
from __future__ import annotations

import argparse
import datetime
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
    for name in ("config", "state", "capability", "target", "draft", "review", "approver", "id", "expiry"):
        ap.add_argument("--" + name, required=True)
    ap.add_argument("--mandate")
    ap.add_argument("--now", help="for tests")
    ap.add_argument("--cited-list", help="the ID of the item's list of cited sources, on a route that has one")
    ap.add_argument("--record", action="append", default=[], metavar="SLOT=ID", help="the record that stands in a slot of the route (such as figures) for this item")
    ap.add_argument("--duty", help="which duty of the route this approval is for (needed when the route names several)")
    ap.add_argument("--person-checked", action="append", default=[], metavar="SOURCE=REVISION")
    args = ap.parse_args(argv)
    cfg = CA.configuration(Path(args.config))
    route = cfg["routes"].get(args.capability)
    if route is None or not route.get("draft") or not CA.TIME.fullmatch(args.expiry) or not CA.ID.fullmatch(args.id):
        return fail(2, "REFUSED: no draft-bound route for that capability, or the expiry or the ID is malformed.")
    cited = route.get("cited")  # the source of the route that is "the sources the draft cites", which no single record stands for
    if bool(cited) != bool(args.cited_list):
        return fail(1, "NO RECORD. Nothing here can be approved:", "- " + (f"the route relies on the sources the draft cites, and the command line names no cited list (--cited-list)" if cited
                                                                         else "the route has no cited list, and the command line names one"))
    slots = route["records"]
    named_records = dict(x.partition("=")[::2] for x in args.record)
    if len(named_records) != len(args.record) or set(named_records) != set(slots) or not all(CA.item_record_ok(k, v) for k, v in named_records.items()):
        return fail(1, "NO RECORD. Nothing here can be approved:", "- the route's item records are " + (", ".join(slots) or "none") + ", and the command line names " + (", ".join(args.record) or "none") + " (--record SLOT=ID, once each)")
    try:
        # each file is read once: what is checked, shown and fingerprinted is the same bytes
        raw, review_raw = Path(args.draft).read_bytes(), Path(args.review).read_bytes()
        draft, review = read_record(raw), read_record(review_raw)
        control = Path(cfg["control"])
        names = route["relies_on"] + route["act_only"]
        docs = {n: CA.load(control / "sources" / f"{named_records.get(n, n)}.json", fractions=True) for n in names if n != cited}
        now = {n: CA.revision_of(d) for n, d in docs.items()}
        clist = CA.cited_list(control, args.cited_list) if cited else None
        if clist:
            docs[cited] = {"cited list": args.cited_list, "revision": clist["revision"], "entries": clist["doc"]["count"]}
            now[cited] = clist["revision"]
            now.update({k: v for k, v in clist["fresh"].items() if k not in now})
        # the record that the person looks at, for each part that names one: the route's (from the sheet), an entry's, never one that the approver picks
        asked = set(route.get("person_records", {}).values()) | ({e["person_record"] for e in clist["doc"]["entries"] if e["person_record"]} if clist else set())
        looked = {r: CA.revision_of(CA.load(control / "sources" / f"{r}.json", fractions=True)) for r in asked}  # an entry never takes the place of a source of the route; the form refuses such a list below
        revoked = CA.load(control / "revocations.json")["revoked"]
        stop = CA.load(control / "stop.json")
        epoch = CA.load(control / "policy-epoch.json")["epoch"]
        limits = CA.load(control / "limits.json")
        history = CA.attempts(Path(args.state))
        given = [CA.load(p, shape="approval") for p in sorted((control / "approvals").iterdir()) if not p.name.startswith(".")] if len(route["_duties"]) > 1 else []
    except (OSError, ValueError, KeyError, CA.Unreadable, CA.Broken) as exc:
        return fail(2, f"REFUSED: something to read is missing or damaged ({exc.__class__.__name__}: {safe(exc)}).")
    if draft is None or review is None:
        return fail(1, "NO RECORD. A saved file is damaged: its own sha256 does not match its text, or a field is missing.")
    fingerprint = hashlib.sha256(raw).hexdigest()
    review_fingerprint = hashlib.sha256(review_raw).hexdigest()
    named = {k: draft[k] for k in ("amount", "count") if (CA.amount_of(draft.get(k)) is not None if k == "amount" else CA.whole(draft.get(k)))}  # numbers that the draft names in fields of its own, never read from its text
    payload = {"draft_id": draft["id"], "draft_sha256": fingerprint, "draft": draft["content"], "review_id": review["id"], "review_sha256": review_fingerprint, **named,
               **({"cited_list": args.cited_list} if cited else {}), **({"records": named_records} if named_records else {})}
    action_hash = CA.action_hash(args.capability, args.target, CA.payload_digest(payload), route["route"], limits["revision"], epoch, args.expiry)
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
    for slot, record_id in sorted(named_records.items()):  # an item's record is for that item's draft, and a figures sheet is whole and for this route's act
        try:
            problem = CA.item_record_problem(slot, record_id, docs[slot], args.capability, fingerprint)
        except CA.Unreadable:
            return fail(2, f"REFUSED: the record {safe(record_id)} for {safe(slot)} is damaged or was edited: it is not what the program made.")
        if problem:
            problems.append(safe(problem))
    entries = clist["doc"]["entries"] if clist else []
    if clist:  # the list of the sources that the draft cites: made for this draft, and exactly what its own line names
        if clist["doc"]["draft_sha256"] != fingerprint:
            problems.append(f"the cited list {safe(args.cited_list)} was made for another draft (item {safe(clist['doc']['item'])}, draft {safe(clist['doc']['draft'])})")
        if cited in {e["name"] for e in entries}:  # a source that the route names AND the draft cites has one line for both; only the list's own name is taken
            problems.append(f"an entry of the cited list has the list's own name ({safe(cited)}): the review's line for it would be two things")
        said = CA.cited_names(draft["content"])
        have = {e["name"] for e in entries}
        if said is None:
            problems.append("the draft has not exactly one well formed line 'Sources cited (N): NAME, NAME'")
        elif set(said) != have:
            problems.append("the cited list does not hold the sources that the draft cites: cited and not listed: " + (safe(", ".join(sorted(set(said) - have))) or "none")
                            + "; listed and not cited: " + (safe(", ".join(sorted(have - set(said)))) or "none"))
    found = RECORDED.findall(review["content"])
    recorded = dict(found)
    for name in sorted({n for n, _ in found}):
        if sum(1 for n, _ in found if n == name) > 1:
            problems.append(f"source {safe(name)} is recorded more than once in the review")
        if name not in now:
            problems.append(f"source {safe(name)} in the review is not a source of this route")
    wanted = {**route.get("person_checks", {}), **{e["name"]: e["person_checks"] for e in entries if e["person_checks"]},
              **({cited: clist["doc"]["person_checks"]} if clist and clist["doc"]["person_checks"] else {})}  # the list's own parts count even if the route's configuration forgot them
    for e in entries:
        if e["person_checks"] and route.get("person_checks", {}).get(e["name"], e["person_checks"]) != e["person_checks"]:
            problems.append(f"{safe(e['name'])} is a source of the route and an entry, and the two name different person's parts")
    seen = dict(now)
    for name in wanted:  # the revision of the record that the part names, where the sheet names one other than the source itself
        record = next((e["person_record"] for e in entries if e["name"] == name), None) or route.get("person_records", {}).get(name)
        if record:
            seen[name] = looked[record]
    # (and for the whole list, the record that the list names:) the revision of what the person looks at: the source itself, or for the whole list the record that the sheet names, not the list's
    if clist and clist["person_seen"]:
        seen[cited] = clist["person_seen"][0]  # the route's, and those that the list's entries name
    lines = PERSON.findall(review["content"])
    for name, what in sorted(wanted.items()):
        if lines.count((name, what)) != 1:
            problems.append(f"the review does not hold exactly one line 'Person checks: {safe(name)}: {safe(what)}', so it is void")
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
        elif confirmed[name] != str(seen[name]):
            problems.append(f"the approver saw {safe(name)} at revision {safe(confirmed[name])}, now it is {safe(seen[name])}")
    for name in route["relies_on"] + [e["name"] for e in entries]:
        if recorded.get(name) != str(now[name]):
            problems.append(f"source {name}: the review recorded revision {safe(recorded.get(name))}, now it is {safe(now[name])}")
    if {"all", cfg["department"], route["route"], args.capability} & set(stop["stopped"]):
        problems.append("a stop is set for this route")
    if {args.id, args.mandate} & set(revoked):
        problems.append("this approval ID or this mandate is in the revocations")
    duties = route["_duties"]
    duty = args.duty or (duties[0] if len(duties) == 1 else None)
    if duty is None:
        problems.append("the route needs approvals for several duties and the command line names no duty (--duty)")
    elif duty not in duties:
        problems.append(f"{safe(duty)} is not a duty of this route ({safe(', '.join(duties))})")
    else:
        problem = CA.people_problem(cfg, route, args.approver, preparer, "", duty)
        if problem:
            problems.append(safe(problem))
    used = {i for a in history if a["kind"] == "claim" for i in a["approvals"]}  # an approval is used up with the claim it was in, whatever came of it
    if args.id in used:
        problems.append(f"the approval {safe(args.id)} is used up in an earlier attempt: a new approval needs a new ID")
    covered = {}  # who has already approved this very action, by duty: an approval that is used up, withdrawn or revoked is not an approval
    for other in given:
        if other["id"] != args.id and other["id"] not in used and other["action_hash"] == action_hash and other["withdrawn"] is False and not {other["id"], other["mandate"]} & set(revoked):
            covered[other.get("duty")] = other
    if duty in covered:
        problems.append(f"the duty {safe(duty)} is already approved by {safe(covered[duty]['approver'])} ({safe(covered[duty]['id'])}), so this adds nothing")
    for other_duty, other in covered.items():
        if CA.same_name(other["approver"], args.approver):
            problems.append(f"{safe(args.approver)} has already approved this action for the duty {safe(other_duty)}; each duty needs a different person")
    same = [a for a in history if a["target"] == args.target and a["capability"] == args.capability
            and (a["payload_hash"] == CA.payload_digest(payload) if a["kind"] == "claim" else a["action_hash"] == action_hash)]
    similar = [a for a in history if a not in same and a["target"] == args.target and (a["kind"] == "claim" or a["capability"] == args.capability)]
    for a in same:
        what = f"(receipt {safe(a['receipt'] or 'none')}" + (f", reference {safe(a['reference'])}" if a["reference"] else "") + ")"
        if a["state"] == "applied":
            problems.append(f"an earlier attempt of this action was applied {what}: it is already done")
        elif a["state"] == "held":
            problems.append(f"an earlier attempt of this action is held, its outcome unknown {what}: first somebody must settle it (list_held, record_outcome)")
    if route.get("once"):  # a route that allows one action for each target: an earlier one that is applied, or whose outcome is unknown, refuses a second, whatever its content
        for a in history:
            if a["kind"] == "claim" and a["target"] == args.target and a["capability"] == args.capability and a["state"] in ("applied", "held") and a not in same:
                problems.append(f"this route allows one action for each target, and an earlier one stands ({'applied' if a['state'] == 'applied' else 'its outcome is unknown: first somebody must settle it'}, "
                                f"receipt {safe(a['receipt'] or 'none')}): a second is refused, not only warned about")
    for kind in ("amount", "count"):
        if draft.get(kind) is not None and kind not in named:
            problems.append(f"the draft's {kind} is not " + ("in the one spelling of an amount" if kind == "amount" else "a whole number of zero or more"))
    for kind in ("amount", "count"):  # the reviewer confirms each number the draft names against its text, and no other
        said = re.findall(rf"^{kind.capitalize()} checked: (.*\S)[ \t]*$", review["content"], re.M)
        if kind in named and said != [str(named[kind])]:
            problems.append(f"the review does not hold exactly one line '{kind.capitalize()} checked: {named[kind]}' to confirm the draft's {kind} against its text")
        if kind not in named and said:
            problems.append(f"the review has a line '{kind.capitalize()} checked' for a {kind} that the draft does not name")
    numbers = []
    caps = limits["caps"].get(route["route"])
    caps = caps if isinstance(caps, dict) else {}
    for kind in sorted(set(named) | ({route["limits"]} if route["limits"] else set())):
        label, unit = kind.capitalize(), caps.get("currency" if kind == "amount" else "unit")
        size, cap, decimals, bad = CA.measure(kind, named.get(kind), caps) if kind in named else (None, None, 0, [])
        if kind not in named:
            problems.append(f"the route limits the {kind}, and the draft names no {kind} in a field of its own (its text is never read for one)")
        problems += [f"no cap for the {kind} on route {safe(route['route'])}: {b}" if "cap" in b else b for b in bad]
        if unit is not None and not (isinstance(unit, str) and unit.strip()):
            problems.append(f"the limits record names a {'currency' if kind == 'amount' else 'unit'} that is not text")
        if kind in named and not bad and size > cap:
            problems.append(f"the {kind} {named[kind]} is over the cap {cap}" + (" (a credit counts by its size)" if kind == "amount" and CA.amount_of(named[kind]) < 0 else ""))
        if kind in named and not bad and (unit is None or isinstance(unit, str)):
            tail = f" {safe(unit)}" if unit else ""
            shown = (lambda x: CA.money(x, decimals)) if "decimals" in caps and kind == "amount" else str
            credit = "credit of " if kind == "amount" and CA.amount_of(named[kind]) < 0 else ""
            numbers.append(f"{label}: {credit}{shown(size) if credit else named[kind] if 'decimals' not in caps else shown(size)}{tail}, cap {shown(cap)}{tail}, {shown(cap - size)}{tail} left up to the cap" + (" (a credit counts by its size and frees no room)." if credit else "."))
    spec, bad_total = CA.total_of(caps)  # a running total of the route's amounts in a period: what is used, this action, and what is left, read from the service's own history
    problems += bad_total
    if "total" in caps and route["limits"] != "amount":
        problems.append("the limits record states a total for this route, and the route's configuration does not say limits amount: the service refuses such a route, so no record is made")
    size, _, _, unmeasured = CA.measure("amount", named["amount"], caps) if "amount" in named else (None, None, 0, [])
    if spec and "amount" in named and not unmeasured:
        now_at = args.now or datetime.datetime.now(datetime.timezone.utc).strftime("%Y-%m-%dT%H:%M:%SZ")
        used, bad_used = CA.running_total(spec, now_at, [
            {"label": f"the attempt at {a['at']} (receipt {safe(a['receipt'] or 'none')})", "at": a["at"], "capability": a["capability"], "amount": a.get("amount"),
             "route": a.get("route") or (cfg["routes"].get(a["capability"]) or {}).get("route"), "currency": a.get("currency")}
            for a in history if a["kind"] == "claim" and a["state"] in ("applied", "held")], route["route"], args.capability)
        problems += [f"the running total cannot be worked out: {b}" for b in bad_used[:3]]
        if not bad_used:
            fmt = lambda x: f"{CA.money(x, spec['decimals'])} {safe(spec['currency'])}"  # noqa: E731
            if used + size > spec["cap"]:
                problems.append(f"this action would take the {spec['period']}'s total over its cap: {fmt(used)} used, this action {fmt(size)}, cap {fmt(spec['cap'])}")
            numbers.append(f"Total this {spec['period']} (calendar of {safe(spec['timezone'])}): {fmt(used)} used of {fmt(spec['cap'])}; this action {fmt(size)}; "
                           f"{fmt(spec['cap'] - used - size)} left afterwards. This figure can change until the action runs: the service works the total out again when it acts, and decides then.")
    if problems:
        return fail(1, "NO RECORD. Nothing here can be approved:", *("- " + p for p in problems))
    record = {"id": args.id, "approver": args.approver, "prepared_by": preparer, "expiry": args.expiry,
              "limits_revision": limits["revision"], "policy_epoch": epoch, "mandate": args.mandate, "withdrawn": False,
              "baselines": {n: now[n] for n in route["relies_on"]}, "draft_sha256": fingerprint,
              "person_checked": {n: seen[n] for n in sorted(wanted)},  # the source's own value with its own type, once the text of the confirmation matched it
              "review_id": review["id"], "review_sha256": review_fingerprint,
              "action_hash": action_hash, **({"duty": duty} if len(duties) > 1 else {}), **({"cited_list": args.cited_list} if cited else {}), **({"records": named_records} if named_records else {})}
    def shown(text):
        lines = text.split("\n")
        if lines and lines[-1] == "":
            lines.pop()
        return lines
    def listed(label, items, limit=None):
        shown_items = items if limit is None else items[-limit:]
        out = [label + (f"{len(items)}." if items else "none.")]
        for a in shown_items:
            out.append(f"  {a['state']}, {safe(a['at'])}, receipt {safe(a['receipt'] or 'none')}" + (f", reference {safe(a['reference'])}" if a["reference"] else "")
                       + (f", reason {safe(a['reason'])}" if a.get("reason") else "") + (f", approver {safe(a['approver'])}" if a["approver"] else "")
                       + "".join(f", {k} {a[k]}" for k in ("amount", "count") if k in a)
                       + ("" if a["kind"] == "claim" or a["capability"] == args.capability else f", {safe(a['capability'])}"))
        if len(items) > len(shown_items):
            out.append(f"  and {len(items) - len(shown_items)} older ones.")
        return out
    needs = []
    if len(duties) > 1:
        left = [d for d in duties if d != duty and d not in covered]
        done = "; ".join(f"{safe(d)} by {safe(covered[d]['approver'])} ({safe(covered[d]['id'])})" for d in duties if d in covered) or "none"
        needs = [f"Approvals needed: {safe(', '.join(duties))}, each from a different person; one alone is not enough.", f"Approved so far: {done}.",
                 "Still missing after this record: " + ("; ".join(f"{safe(d)} (held by {safe(', '.join(sorted(cfg['_holders'][d])))})" for d in left) or "none") + "."]
    done = [a for a in similar if a["state"] in ("applied", "held")]  # never cut by the limit that holds for the others
    others = [a for a in similar if a not in done]
    warning = ([f"Something has already been carried out for this target: {len(done)} attempt(s) with other content, applied or held (a held one may have taken effect). "
                "No refusal: a second, different entry can be right. Read them first:"] + listed("", done)[1:]) if done else []
    repeat = [f"REPEAT: an earlier attempt of this action was proven not applied (receipt {safe(a['settled_by'])}); this record is for a repeat." for a in [c for c in same if c["kind"] == "claim" and c["state"] == "not_applied"][-1:]]
    lines, review_lines = shown(draft["content"]), shown(review["content"])
    caps = safe(limits["caps"].get(route["route"]) or "none set for this route")
    print("\n".join([
        "WHAT YOU WOULD APPROVE (this tool approves nothing; you save the record below yourself)",
        *warning,
        *(["A PERSON CHECKS THESE, NOT THE REVIEWER. You named each as checked, at the revision shown; that is your statement, not proof:"]
          + [f"  {safe(n)}: {safe(w)} (revision {safe(confirmed[n])})" for n, w in sorted(wanted.items())]
          + (["Every approver has to look at these for themselves: each approval holds its own confirmation, and the service acts only when they are the same."] if len(duties) > 1 else [])
          if wanted else []),
        f"Action: {safe(args.capability)} on {safe(args.target)}, route {safe(route['route'])}, once, until {safe(args.expiry)} (UTC), by role {safe(', '.join(cfg['_roles']))}.",
        *numbers, *needs, *repeat,
        *listed("Earlier attempts of this action (same capability, target and content): ", same),
        *listed("Other similar attempts (same target, other content; any that was carried out or held is listed at the top): ", others, 5),
        f"Draft {safe(draft['id'])} by role {safe(preparer)}, fingerprint {fingerprint} (SHA-256 of the saved file).",
        f"Content of the draft: {len(lines)} lines, {len(draft['content'])} characters; each line follows behind '| ', with unusual characters shown escaped:",
        *("| " + safe(line) for line in lines),
        f"The whole review {safe(review['id'])} by role {safe(reviewer)}, fingerprint {review_fingerprint}: {len(review_lines)} lines, {len(review['content'])} characters, the same way "
        "(a reservation of the reviewer is in it):",
        *("| " + safe(line) for line in review_lines),
        "Sources the draft relied on, as the review recorded them and as they are now: " + "; ".join(f"{safe(n)} = {safe(CA.canon(docs[n]))}" for n in route["relies_on"]),
        *(["The sources the draft cites, as the carrier's list " + safe(args.cited_list) + f" holds them (item {safe(clist['doc']['item'])}, {clist['doc']['count']} entries), each read again now:"]
          + [f"  {safe(e['name'])} | {safe(e['origin'])} | revision {safe(now[e['name']])} | {safe(e['read'])}" + (f" | a person checks: {safe(e['person_checks'])}" if e["person_checks"] else "")
             for e in entries] if clist else []),
        "Sources only the act relies on, read now: " + ("; ".join(f"{safe(n)} = {safe(CA.canon(docs[n]))}" for n in route["act_only"]) or "none"),
        f"Limits: revision {safe(limits['revision'])}, caps {caps}. Policy epoch {safe(epoch)}. Stop: none for this route.",
        f"Approver {safe(args.approver)}, duty {safe(duty)}. Prepared by {safe(preparer)}.",
        "Payload the caller must send, exactly: " + CA.canon(payload),
        "", f"RECORD (save as approvals/{args.id}.json)", json.dumps(record, indent=1, sort_keys=True)]))
    return 0


if __name__ == "__main__":
    sys.exit(main())
