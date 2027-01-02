#!/usr/bin/env python3
"""The growth track: seven steps from who buys to what it earned, held as data, checked by rules.

Standard library only, Python 3.9+, on macOS or Linux. Every command takes --json and --today. Exit status:
0 done, 1 refused or failed, 2 wrong usage. The rules are in track.json, the shapes in schemas/.
"""
import argparse
import contextlib
import datetime
import fcntl
import json
import os
import sys
import tempfile
from pathlib import Path

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE))
from rules import Refused, answer_hash, as_date, canonical, check_value, decide, portable, score_summary, sha, shape, value_hash  # noqa: E402

REPO = HERE.parents[2]


def schema(name):
    return json.loads((HERE / "schemas" / (name + ".schema.json")).read_text(encoding="utf-8"))


def load_track():
    track = json.loads((HERE / "track.json").read_text(encoding="utf-8"))
    portable(track, "track.json")
    shape(track, schema("track"), "track.json")
    return track


def questions(track):
    return {q["id"]: dict(q, step=s["id"]) for s in track["steps"] for q in s["questions"]}


def step_of(track, name):
    for step in track["steps"]:
        if step["id"] == name:
            return step
    raise Refused("no step %r; the steps are %s" % (name, ", ".join(s["id"] for s in track["steps"])))


def applies(item, path):
    return path in item.get("paths", [path])


def of_business(step):
    return bool(step["questions"]) and all(q["scope"] == "business" for q in step["questions"])


def chain(track, name):
    """The step and every step it stands on."""
    found, grew = {name}, True
    while grew:
        more = {n for s in track["steps"] if s["id"] in found for n in s["needs"]} - found
        found, grew = found | more, bool(more)
    return found


# ---------------------------------------------------------------- one business, its buyers

def containers(data):
    """Where answers live: the business's own, then one set for each buyer."""
    return [(None, data)] + sorted(data["buyers"].items())


def new_buyer(path):
    return {"path": path, "answers": {}, "confirmations": {}, "reopened": {}, "waived": {}}


def new_business(track, business, owner, zone, buyer, path, today):
    return {"created": today.isoformat(), "format": 1, "track": {"id": track["id"], "version": track["track_version"]}, "business": business, "owner": owner,
            "zone": zone, "sheet": None, "answers": {}, "confirmations": {}, "reopened": {}, "waived": {},
            "buyers": {buyer_id(buyer): new_buyer(path)}}


def buyer_id(name):
    if not name or not all(c.isascii() and (c.isalnum() or c == "-") for c in name):
        raise Refused("a buyer id is letters, digits and hyphens, not %r" % name)
    return name


def pick(data, name):
    if name is None and len(data["buyers"]) == 1:
        return next(iter(data["buyers"]))
    if name not in data["buyers"]:
        raise Refused("say which buyer with --buyer: %s" % ", ".join(sorted(data["buyers"])))
    return name


def view(data, buyer):
    """One buyer's picture: the business's answers and the buyer's own. The answers are the same objects, not copies."""
    own = data["buyers"][buyer]
    merged = {k: dict(data[k], **own[k]) for k in ("answers", "confirmations", "reopened", "waived")}
    merged["answers"]["@buyer"] = {"value": buyer}
    return dict(merged, path=own["path"], owner=data["owner"], created=data["created"], buyer=buyer)


def keeper(data, buyer, business):
    return data if business else data["buyers"][buyer]


def check_answer(track, data, q, a):
    qid = q["id"]
    check_value(q, a["value"], track["limits"], qid)
    if len(canonical(a)) >= track["limits"]["answer"]:
        raise Refused("%s: the whole answer is 1 MB or more" % qid)
    rows = [r for r in a["value"] if isinstance(r, dict)] if q["type"] == "table" else []
    for item in [a] + rows:
        shape(item.get("evidence", []), schema("answers")["$defs"]["evidences"], qid)
        for e in item.get("evidence", []):
            as_date(e["date"], qid)
        status, by = item.get("status"), (item.get("confirmed_by") or {}).get("name")
        if status not in (None, "proposed", "confirmed", "out_of_date"):
            raise Refused("%s: unknown status %s" % (qid, status))
        if status == "confirmed" and (not by or (by != data["owner"] and ("agent" not in q["confirm"] or by == a["given_by"]["name"]))):
            raise Refused("%s: only %s confirms this" % (qid, data["owner"]))
    as_date(a["date"], qid)
    if a["guess"]:
        as_date(a["guess"]["by"], qid)
    role, name = a["given_by"]["role"], a["given_by"]["name"]
    if role not in q["who"]:
        raise Refused("%s: %s cannot answer this; it is for %s" % (qid, role, " or ".join(q["who"])))
    if role == "owner" and name != data["owner"]:
        raise Refused("%s: the owner is %s, not %s" % (qid, data["owner"], name))


def check_answers(track, data):
    portable(data, "answers")
    shape(data, schema("answers"), "answers")
    if data["track"] != {"id": track["id"], "version": track["track_version"]}:
        raise Refused("answers were written for track %s and this is %s %s: migrate them first"
                      % (" ".join(data["track"].values()), track["id"], track["track_version"]))
    zone_of(data["zone"])
    as_date(data["created"], "created")
    known = questions(track)
    for buyer, box in containers(data):
        if buyer is not None:
            buyer_id(buyer)
        for qid, a in box["answers"].items():
            if qid not in known:
                raise Refused("unknown question %s" % qid)
            if (known[qid]["scope"] == "business") != (buyer is None):
                raise Refused("%s belongs to the %s" % (qid, known[qid]["scope"]))
            check_answer(track, data, known[qid], a)


def zone_of(name):
    from zoneinfo import ZoneInfo
    try:
        return ZoneInfo(name)
    except Exception:
        raise Refused("unknown time zone %r" % name)


# ---------------------------------------------------------------- rules and states

def covered(rule):
    """The answers a rule or a waiver reads."""
    return [x for x in (rule.get("q"), rule.get("max_q"), rule.get("to", {}).get("q")) if x and x != "@buyer"]


def hashes(seen, ids):
    return {q: value_hash(seen["answers"][q]) if q in seen["answers"] else "" for q in ids}


def check_step(track, seen, name, today):
    """Every rule of a step and each required question, as [{rule, outcome, why}]."""
    step, answers, path = step_of(track, name), seen["answers"], seen["path"]
    checks = []
    for q in step["questions"]:
        if not applies(q, path) or not (q["required"] or q["id"] in answers):
            continue
        a = answers.get(q["id"])
        outcome, why = ("passed", "answered") if a else ("failed", "not answered: " + q["ask"])
        if a and q["evidence"] and not a["evidence"]:
            outcome, why = "failed", "needs evidence, a guess will not do: " + q["ask"]
        checks.append({"rule": "answered:" + q["id"], "outcome": outcome, "why": why})
    for rule in step["rules"]:
        if applies(rule, path):
            outcome, reason = decide(rule, answers, today)
            checks.append({"rule": rule["id"], "outcome": outcome, "why": rule["say"] + (" (%s)" % reason if reason else "")})
    for check in checks:
        waiver = seen["waived"].get(check["rule"])
        # a waiver lasts as long as what it covered stays as it was
        if waiver and check["outcome"] != "passed" and waiver["covered"] == hashes(seen, waiver["covered"]):
            check.update(outcome="waived", why="waived by the owner, %s on %s: %s" % (waiver["by"], waiver["date"], waiver["reason"]))
    return checks


def used_by(track, seen, step):
    """The content a confirmation of this step stands on."""
    known, steps = questions(track), chain(track, step["id"])
    return hashes(seen, sorted(q for q in seen["answers"]
                               if q in known and known[q]["step"] in steps and (not of_business(step) or known[q]["scope"] == "business")))


def step_state(track, seen, step, today, done, before):
    path, answers, name = seen["path"], seen["answers"], step["id"]
    mine = [q for q in step["questions"] if applies(q, path)]
    held = [answers[q["id"]] for q in mine if q["id"] in answers]
    checks = check_step(track, seen, name, today)
    wrong = [c for c in checks if c["outcome"] not in ("passed", "waived")]
    waived = [c["rule"] for c in checks if c["outcome"] == "waived"]
    missing = [q for q in mine if q["required"] and q["id"] not in answers and "answered:" + q["id"] not in waived]
    ready = [q for q in missing if all(n in answers or n not in [m["id"] for m in missing] for n in q["needs"])]
    question = (ready or missing or [None])[0]
    open_needs = [n for n in step["needs"] if n not in done]
    record = seen["confirmations"].get(name)
    changed = record and sorted(q for q, h in used_by(track, seen, step).items() if record["used"].get(q, "") != h)
    if name in seen["reopened"]:
        state, why = "out_of_date", "reopened by " + ", ".join(sorted(seen["reopened"][name]))
    elif changed:
        state, why = "out_of_date", "%s changed since it was confirmed" % changed[0]
    elif record and wrong:
        state, why = "out_of_date", wrong[0]["why"]
    elif open_needs:
        state, why = "blocked", "%s is not confirmed" % open_needs[0]
    elif record:
        state, why = "confirmed", "confirmed by " + record["by"]
    elif not held and not waived:
        state, why = "empty", "no answers yet"
    elif wrong:
        state, why = "in_work", wrong[0]["why"]
    else:
        state, why = "ready_for_owner", "every check passes; %s confirms" % seen["owner"]
    if waived:
        why += "; waived by the owner: " + ", ".join(waived)
    ask = None
    if question and state != "blocked":
        ask = {"id": question["id"], "ask": question["ask"], "who": question["who"], "paste": question["paste"]}
    # since when it has waited, and on whom
    since = max([seen["created"]] + [seen["confirmations"][n]["date"] for n in step["needs"] if n in seen["confirmations"]]
                + [a["date"] for a in held])
    waiting_for = question["who"][0] if question else "agent"
    if name in seen["reopened"]:
        since, waiting_for = min(seen["reopened"][name].values()), "agent"
    if state == "ready_for_owner":
        waiting_for = "owner"
    elif state == "blocked" and open_needs[0] in before:
        since, waiting_for = before[open_needs[0]]["since"], before[open_needs[0]]["waiting_for"]
    elif state == "confirmed":
        since, waiting_for = None, None
    return {"step": name, "state": state, "why": why, "since": since, "waiting_for": waiting_for, "waived": waived, "next_question": ask}


def walk(track, seen, today, stop=None, also=()):
    done, out = [], []
    for step in track["steps"]:
        if step["id"] == stop:
            break
        # the business's own step opens once any one buyer is far enough
        row = step_state(track, seen, step, today, done + list(also) if of_business(step) else done, {r["step"]: r for r in out})
        if row["state"] == "confirmed":
            done.append(step["id"])
        out.append(row)
    return out


def status(track, data, buyer, today):
    also = []
    for step in track["steps"]:
        if of_business(step):
            for other in data["buyers"]:
                if other != buyer:
                    also += [r["step"] for r in walk(track, view(data, other), today, step["id"]) if r["state"] == "confirmed"]
    return walk(track, view(data, buyer), today, also=also)


# ---------------------------------------------------------------- what changes the answers

def put(track, data, buyer, qid, item, role, name, today):
    """One answer in. Rows that did not change keep their confirmation; the step loses its own."""
    known = questions(track)
    if qid not in known:
        raise Refused("unknown question %s" % qid)
    q = known[qid]
    box = keeper(data, buyer, q["scope"] == "business")
    old, value = box["answers"].get(qid), item["value"]
    if q["type"] == "table" and isinstance(value, list):
        before = {r["id"]: r for r in old["value"]} if old else {}
        rows = []
        for row in value:
            if not isinstance(row, dict) or not isinstance(row.get("id"), str):
                raise Refused("%s: every row has an id and cells" % qid)
            kept = before.get(row["id"])
            row = {k: v for k, v in row.items() if k in ("id", "cells", "evidence")} if set(row) <= {"id", "cells", "evidence", "status", "confirmed_by"} else row
            if kept and kept.get("cells") == row.get("cells"):
                row.update({k: kept[k] for k in ("status", "confirmed_by") if k in kept})
            rows.append(row)
        value = rows
    new = {"version": old["version"] + 1 if old else 1, "value": value, "status": "proposed", "evidence": item.get("evidence") or [],
           "guess": item.get("guess"), "source": item.get("source") or "said by " + name, "date": today.isoformat(),
           "given_by": {"role": role, "name": name}, "confirmed_by": None}
    check_answer(track, data, q, new)
    same = old and value_hash(old) == value_hash(new)
    box["answers"][qid] = new
    if not same:
        keeper(data, buyer, of_business(step_of(track, q["step"])))["confirmations"].pop(q["step"], None)


def do_answer(track, data, buyer, given, name, role, today):
    """A person's own answers: the owner, or a buyer in their own words. Agents answer through start and finish."""
    for qid, item in given.items():
        item = dict(item)
        item["evidence"] = item.get("evidence") or [{"kind": role + "_words", "source": item.get("source") or "said by " + name,
                                                     "date": today.isoformat(), "checked_by": None,
                                                     "quote": item["value"] if isinstance(item["value"], str) else ""}]
        put(track, data, buyer, qid, item, role, name, today)


def do_confirm(track, data, buyer, what, name, today):
    known, seen = questions(track), view(data, buyer)
    stamp = {"name": name, "date": today.isoformat()}
    qid, _, row_id = what.partition("#")
    if qid in known:
        if qid not in seen["answers"]:
            raise Refused("%s has no answer to confirm" % qid)
        a = seen["answers"][qid]
        if name != data["owner"] and ("agent" not in known[qid]["confirm"] or name == a["given_by"]["name"]):
            raise Refused("%s: only %s confirms this" % (qid, data["owner"]))
        targets = [r for r in a["value"] if isinstance(r, dict) and r["id"] == row_id] if row_id else [a]
        if not targets:
            raise Refused("%s has no row %s" % (qid, row_id))
        for target in targets:
            target.update(status="confirmed", confirmed_by=stamp)
        return [what]
    step = step_of(track, what)
    if name != data["owner"]:
        raise Refused("only %s confirms a step" % data["owner"])
    failed = [c for c in check_step(track, seen, what, today) if c["outcome"] not in ("passed", "waived")]
    if failed:
        raise Refused("%s is not ready: %s" % (what, failed[0]["why"]))
    rows = {r["step"]: r for r in status(track, data, buyer, today)}
    open_needs = [n for n in step["needs"] if rows[n]["state"] != "confirmed"]
    if rows[what]["state"] == "blocked" or (open_needs and not of_business(step)):
        raise Refused("confirm %s first" % (open_needs or step["needs"])[0])
    ids = [q["id"] for q in step["questions"] if q["id"] in seen["answers"] and applies(q, seen["path"])]
    for qid in ids:
        a = seen["answers"][qid]
        a.update(status="confirmed", confirmed_by=stamp)
        for row in a["value"] if known[qid]["type"] == "table" else []:
            row.update(status="confirmed", confirmed_by=stamp)
    box = keeper(data, buyer, of_business(step))
    box["reopened"].pop(what, None)
    box["confirmations"][what] = {"by": name, "date": today.isoformat(), "used": used_by(track, seen, step)}
    return ids


def do_waive(track, data, buyer, rule, name, reason, today):
    """The owner lets a rule go, and the record says so. The owner's own limits are changed, not waived."""
    if name != data["owner"]:
        raise Refused("only %s waives a rule" % data["owner"])
    if not reason.strip():
        raise Refused("a waiver needs a reason")
    for step in track["steps"]:
        found = [x for x in step["rules"] if x["id"] == rule] + [x for x in step["questions"] if "answered:" + x["id"] == rule]
        if found:
            break
    else:
        raise Refused("no rule %s" % rule)
    if not found[0].get("waivable", True):
        raise Refused("%s holds a limit you set: change it on the start sheet or in the answer" % rule)
    ids = [found[0]["id"]] if rule.startswith("answered:") else covered(found[0])
    keeper(data, buyer, of_business(step))["waived"][rule] = {"by": name, "date": today.isoformat(), "reason": reason,
                                                              "covered": hashes(view(data, buyer), ids)}


def do_event(track, data, buyers, event, today):
    """Something happened: the steps it touches are due again. Twice is the same as once."""
    if event not in track["events"]:
        raise Refused("no event %s; the events are %s" % (event, ", ".join(track["events"])))
    known, due = questions(track), []
    for step in track["steps"]:
        if event not in step["reopened_by"]:
            continue
        for box in [data] if of_business(step) else [data["buyers"][n] for n in buyers]:
            box["reopened"].setdefault(step["id"], {}).setdefault(event, today.isoformat())
        for box in [data] + [data["buyers"][n] for n in buyers]:
            for qid, a in box["answers"].items():
                if known[qid]["step"] == step["id"]:
                    for item in [a] + [r for r in (a["value"] if known[qid]["type"] == "table" else [])]:
                        item.update(status="out_of_date", confirmed_by=None)
        due.append({"step": step["id"], "buyers": [] if of_business(step) else buyers, "skill": step["skill"]["name"], "do": step["number"]["rule"]})
    return due


# ---------------------------------------------------------------- files

def inside(folder, path):
    """The real path of a file the business may hold; a link that leads elsewhere is refused."""
    real, root = Path(os.path.realpath(path)), Path(os.path.realpath(folder))
    if root != real and root not in real.parents:
        raise Refused("%s leads out of the business folder" % path)
    return real


def read_json(path, limit, what):
    try:
        raw = Path(path).read_bytes()
        if len(raw) >= limit:
            raise Refused("%s is %d bytes; the limit is %d" % (what, len(raw), limit))
        return json.loads(raw.decode("utf-8"))
    except (OSError, ValueError) as error:
        raise Refused("cannot read %s: %s" % (path, error))


def load(file):
    file = Path(file)
    real = inside(file.parent, file)
    if not real.is_file():
        raise Refused("%s does not exist; run init first" % file)
    track = load_track()
    data = read_json(real, track["limits"]["file"] + 1, "the answers file")
    check_answers(track, data)
    return track, data


def write(path, value, limit=None):
    """Temporary file, then rename, so a reader sees the old file or the new one."""
    text = json.dumps(value, indent=1, ensure_ascii=False) + "\n"
    if limit and len(text.encode("utf-8")) > limit:
        raise Refused("the file would be over %d bytes" % limit)
    handle, temporary = tempfile.mkstemp(dir=str(path.parent), prefix=".track-")
    with os.fdopen(handle, "w", encoding="utf-8") as out:
        out.write(text)
        out.flush()
        os.fsync(out.fileno())
    os.replace(temporary, str(path))


@contextlib.contextmanager
def locked(file):
    """One writer at a time, for the answers file and its receipts."""
    folder = Path(file).parent
    lock = inside(folder, folder / ".track.lock")
    with open(str(lock), "a") as handle:
        fcntl.flock(handle, fcntl.LOCK_EX)
        yield


def save(track, file, data):
    check_answers(track, data)
    write(inside(Path(file).parent, file), data, track["limits"]["file"])


@contextlib.contextmanager
def changing(file):
    with locked(file):
        track, data = load(file)
        yield track, data
        save(track, file, data)


# ---------------------------------------------------------------- commands

def day(args, data):
    """The day a command works with: the one given, or today where the business is."""
    if args.today:
        return as_date(args.today, "--today")
    return datetime.datetime.now(zone_of(data["zone"])).date()


def cmd_init(args):
    file, track = Path(args.file), load_track()
    if file.exists() or file.is_symlink():
        raise Refused("%s exists already" % file)
    zone_of(args.zone)
    data = new_business(track, args.business, args.owner, args.zone, args.buyer or "main", args.path, day(args, {"zone": args.zone}))
    file.parent.mkdir(parents=True, exist_ok=True)
    with locked(file):
        save(track, file, data)
    return {"file": str(file), "path": args.path}, "Started %s on path %s. Next: status." % (args.business, args.path)


def cmd_buyer(args):
    with changing(args.file) as (track, data):
        if args.id in data["buyers"]:
            raise Refused("buyer %s exists already" % args.id)
        data["buyers"][buyer_id(args.id)] = new_buyer(args.path)
    return {"buyers": sorted(data["buyers"])}, "Added buyer %s on path %s." % (args.id, args.path)


def cmd_status(args):
    track, data = load(args.file)
    names = [pick(data, args.buyer)] if args.buyer else sorted(data["buyers"])
    out, lines = {}, []
    for name in names:
        out[name] = status(track, data, name, day(args, data))
        if len(data["buyers"]) > 1:
            lines.append("Buyer %s, path %s" % (name, data["buyers"][name]["path"]))
        for row in out[name]:
            lines.append("%-11s %-16s %s" % (row["step"], row["state"].replace("_", " "), row["why"]))
            if row["next_question"]:
                lines.append("%-11s ask %s: %s" % ("", " or ".join(row["next_question"]["who"]), row["next_question"]["ask"]))
    waiting = sorted((dict(row, buyer=name) for name in names for row in out[name] if row["since"]), key=lambda r: r["since"])
    if waiting:
        lines.append("Waiting, oldest first:")
        lines += ["  since %s  %-11s for the %s%s" % (r["since"], r["step"], r["waiting_for"], ", buyer " + r["buyer"] if len(names) > 1 else "") for r in waiting]
    return {"motto": track["motto"], "buyers": out, "waiting": [{k: r[k] for k in ("buyer", "step", "since", "waiting_for")} for r in waiting]}, "\n".join([track["motto"]] + lines)


def table(checks):
    return "\n".join("%-8s %-28s %s" % (c["outcome"].replace("_", " "), c["rule"], c["why"]) for c in checks)


def cmd_check(args):
    track, data = load(args.file)
    seen = view(data, pick(data, args.buyer))
    checks = check_step(track, seen, args.step, day(args, data))
    ok = all(c["outcome"] in ("passed", "waived") for c in checks)
    extra = {}
    if args.step == "offer" and "offer.score" in seen["answers"]:
        extra["score"] = score_summary(seen["answers"]["offer.score"]["value"])
    return dict(extra, step=args.step, passed=ok, checks=checks), table(checks), 0 if ok else 1


def cmd_answer(args):
    with changing(args.file) as (track, data):
        given = read_json(args.input, track["limits"]["file"], "the input")
        portable(given, "input")
        shape(given, schema("answers")["$defs"]["given"], "input")
        do_answer(track, data, pick(data, args.buyer), given, args.by, args.role, day(args, data))
    return {"answered": sorted(given)}, "Recorded %d answer(s) from %s." % (len(given), args.by)


def cmd_confirm(args):
    with changing(args.file) as (track, data):
        ids = do_confirm(track, data, pick(data, args.buyer), args.what, args.by, day(args, data))
    return {"confirmed": ids, "by": args.by}, "%s confirmed %s." % (args.by, args.what)


def cmd_waive(args):
    with changing(args.file) as (track, data):
        do_waive(track, data, pick(data, args.buyer), args.rule, args.by, args.reason, day(args, data))
    return {"waived": args.rule, "by": args.by}, "%s waived %s: %s" % (args.by, args.rule, args.reason)


def cmd_event(args):
    with changing(args.file) as (track, data):
        due = do_event(track, data, [pick(data, args.buyer)] if args.buyer else sorted(data["buyers"]), args.name, day(args, data))
    return {"event": args.name, "due": due}, "\n".join("%s is due (%s): %s" % (d["step"], d["skill"], d["do"]) for d in due)


def cmd_sheet(args):
    """The owner's approval: which skills agents may run, what they may do, the limits and until when."""
    with changing(args.file) as (track, data):
        if args.by != data["owner"]:
            raise Refused("only %s approves the start sheet" % data["owner"])
        as_date(args.expires)
        cap = None if args.money_cap is None else {"amount": args.money_cap, "currency": args.currency}
        data["sheet"] = {"approved_by": args.by, "date": day(args, data).isoformat(), "expires": args.expires, "skills": args.skill,
                         "may": args.may, "money_cap": cap, "per_day": args.per_day}
    return data["sheet"], "%s approved the start sheet until %s." % (args.by, args.expires)


def cmd_version(args):
    track = load_track()
    digest = sha((HERE / "track.json").read_bytes())
    return {"id": track["id"], "version": track["track_version"], "sha256": digest}, "%s %s %s" % (track["id"], track["track_version"], digest)


def parser():
    import runs
    top = argparse.ArgumentParser(prog="track.py", description=__doc__.split("\n")[0])
    sub = top.add_subparsers(dest="command", required=True)

    def command(name, run, help_text, *positional, file=True, buyer=True):
        p = sub.add_parser(name, help=help_text)
        p.set_defaults(run=run)
        p.add_argument("--json", action="store_true")
        p.add_argument("--today", help="the day to work with, YYYY-MM-DD; default: today where the business is")
        for item in positional:
            p.add_argument(item)
        if file:
            p.add_argument("answers_file", nargs="?", help="the answers file, or give it as --file")
            p.add_argument("--file", default="answers.json")
            if buyer:
                p.add_argument("--buyer", help="which buyer, when there are several")
        return p

    p = command("init", cmd_init, "an empty answers file")
    p.add_argument("--business", required=True)
    p.add_argument("--owner", required=True, help="the person who confirms")
    p.add_argument("--path", required=True, choices=["A", "B", "C"])
    p.add_argument("--zone", default="Europe/London")
    command("buyer", cmd_buyer, "add another kind of buyer", "id", buyer=False).add_argument("--path", required=True, choices=["A", "B", "C"])
    command("status", cmd_status, "where each step stands and the next question")
    command("check", cmd_check, "the rules of one step", "step")
    p = command("answer", cmd_answer, 'record a person\'s own answers, as {"question id": {"value": ...}}', "input")
    p.add_argument("--by", required=True)
    p.add_argument("--role", default="owner", choices=["owner", "buyer"])
    command("confirm", cmd_confirm, "a person's confirmation of a step, a question or question#row", "what").add_argument("--by", required=True)
    p = command("waive", cmd_waive, "the owner lets a rule go", "rule")
    p.add_argument("--by", required=True)
    p.add_argument("--reason", required=True)
    command("event", cmd_event, "something happened: reopen the steps it touches", "name")
    p = command("sheet", cmd_sheet, "the owner approves the start sheet", buyer=False)
    p.add_argument("--by", required=True)
    p.add_argument("--expires", required=True)
    p.add_argument("--skill", action="append", required=True)
    p.add_argument("--may", action="append", default=[], choices=["publish", "send", "answer", "follow_up", "run_ads", "spend"])
    p.add_argument("--money-cap", type=int, help="in the smallest unit: pence, cents")
    p.add_argument("--currency", default="GBP")
    p.add_argument("--per-day", type=int)
    command("skill", runs.cmd_skill, "the whole text a step's agent gets", "step", file=False)
    command("pack", runs.cmd_pack, "everything an agent gets for a step, as one JSON", "step")
    p = command("start", runs.cmd_start, "open a receipt and print the task pack", "step")
    p.add_argument("--agent", required=True)
    p.add_argument("--model", required=True)
    p.add_argument("--use", action="append", default=[], help="a file in the business folder the agent is to use")
    command("finish", runs.cmd_finish, "check the output and close the receipt", "run_id", "output")
    command("verify", runs.cmd_verify, "what changed since a run", "run_id")
    command("version", cmd_version, "the track's version and hash", file=False)
    return top


def main(argv=None):
    args = parser().parse_args(argv)
    if getattr(args, "answers_file", None):
        args.file = args.answers_file
    try:
        result = args.run(args)
    except (Refused, OSError, ValueError) as error:
        print(json.dumps({"refused": str(error)}) if args.json else "Refused: %s" % error)
        return 1
    data, text = result[0], result[1]
    print(json.dumps(data, indent=1, ensure_ascii=False) if args.json else text)
    return result[2] if len(result) > 2 else 0


if __name__ == "__main__":
    sys.modules.setdefault("track", sys.modules[__name__])
    sys.exit(main())
