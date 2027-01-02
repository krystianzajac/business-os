#!/usr/bin/env python3
"""The growth track: seven steps from who buys to what it earned, held as data, checked by rules.

Standard library only, Python 3.9+, on macOS or Linux. Every command takes --json and --today. Exit status:
0 done, 1 refused or failed, 2 wrong usage. The rules are in track.json, the shapes in schemas/.
"""
import argparse
import contextlib
import datetime
import decimal
import fcntl
import json
import os
import re
import sys
import tempfile
from pathlib import Path

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE))
from rules import BIG, Refused, answer_hash, as_date, canonical, cells, check_value, decide, in_range, is_money, matching, portable, round_line, score_summary, short_by, sha, shape, value_hash  # noqa: E402

REPO = HERE.parents[2]


def schema(name):
    return json.loads((HERE / "schemas" / (name + ".schema.json")).read_text(encoding="utf-8"))


def track_files():
    """This track and any beside it in tracks/, by id."""
    found = {}
    for path in [HERE / "track.json"] + sorted(HERE.glob("tracks/*.json")):
        found.setdefault(json.loads(path.read_text(encoding="utf-8"))["id"], path)
    return found


def part(name):
    """One definition of the answers schema, with the others it refers to."""
    return {"$ref": "#/$defs/" + name, "$defs": schema("answers")["$defs"]}


def load_track(name=None):
    files = track_files()
    if name is not None and name not in files:
        raise Refused("no track %r; the tracks are %s" % (name, ", ".join(files)))
    path = files[name] if name else HERE / "track.json"
    track = json.loads(path.read_text(encoding="utf-8"))
    portable(track, path.name)
    shape(track, schema("track"), path.name)
    for stage in track["stages"]:
        if stage["id"] == "friendly_yes" and stage["counts"]:
            raise Refused("a friendly yes never counts as money")
    if ("paths" in track) != ("path_ask" in track):
        raise Refused("paths and path_ask come together: a track with one path leaves both out")
    # a track with one path asks nothing; its files name the path after the track
    track.setdefault("paths", [{"id": track["id"], "name": track["name"]}])
    check_events(track)
    check_bounds(track)
    check_round(track)
    return track


def check_events(track):
    """A clock event says when it fires; every event a step or due_first names is one of the track's."""
    ids = [e["id"] for e in track["events"]]
    for e in track["events"]:
        if "every" in e and "days_before_sheet_ends" in e:
            raise Refused("event %s: every or days_before_sheet_ends, not both" % e["id"])
        if e.get("days_before_sheet_ends", 0) < 0:
            raise Refused("event %s: days_before_sheet_ends is 0 or more" % e["id"])
    for name in list(track["due_first"]) + [x for s in track["steps"] for x in s["reopened_by"]]:
        if name not in ids:
            raise Refused("unknown event %s" % name)


def check_round(track):
    """A track with a round says which answers and stages its figures come from."""
    block, known = track.get("round"), questions(track)
    if block is None:
        return
    for name in (block["target"], block["maximum"]):
        if name not in known or known[name]["type"] != "money":
            raise Refused("round: %s is not a money question" % name)
    if block["list"] not in known or known[block["list"]]["type"] != "table":
        raise Refused("round: %s is not a table question" % block["list"])
    if block["documents"]["q"] not in known:
        raise Refused("round: no question %s" % block["documents"]["q"])
    stages = {s["id"]: s for s in track["stages"]}
    if not all(x in stages and stages[x]["counts"] for x in block["signed"]):
        raise Refused("round: signed money is at stages that count")
    if not set(block["received"]) <= set(block["signed"]):
        raise Refused("round: received money is signed money")
    if not all(x in stages for x in block["gone"]):
        raise Refused("round: gone names stages of the track")
    if not all(x in stages and not stages[x]["counts"] for x in block["words"]):
        raise Refused("round: a yes in words is at a stage that does not count")


def check_bounds(track):
    """A least or a most held against money is money; against anything else it is a number."""
    known = questions(track)

    def same(money, bound, where):
        if money and not is_money(bound):
            raise Refused('%s is money: write the limit as {"amount": 0, "currency": "GBP"}, not a bare number' % where)
        if not money and type(bound) is not int:
            raise Refused("%s is not money: write the limit as a number" % where)

    for q in known.values():
        if "min" in q.get("limits", {}):
            same(q["type"] == "money", q["limits"]["min"], q["id"])
    for rule in (r for s in track["steps"] for r in s["rules"] if r["kind"] in ("sum_max", "sum_min")):
        bound = rule["kind"][4:]
        if (bound in rule) == (bound + "_q" in rule):
            raise Refused("rule %s: give one of %s and %s_q" % (rule["id"], bound, bound))
        if rule["q"] == "@records":
            money = rule.get("column") == "amount"
        elif rule["q"] not in known:
            continue
        else:
            q = known[rule["q"]]
            if "column" in rule:
                q = next((c for c in q.get("columns", []) if c["id"] == rule["column"]), q)
            money = q["type"] == "money"
        if bound in rule:
            same(money, rule[bound], "rule " + rule["id"])
        elif rule[bound + "_q"] in known and (known[rule[bound + "_q"]]["type"] == "money") != money:
            raise Refused("rule %s: money is held only against money" % rule["id"])


def track_path(name):
    return track_files()[name]


def known_path(track, path):
    if path not in [p["id"] for p in track["paths"]]:
        raise Refused("no path %r; the paths are %s" % (path, ", ".join(p["id"] for p in track["paths"])))
    return path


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


# ---------------------------------------------------------------- one business, its audiences

def containers(data):
    """Where answers live: the business's own, then one set for each audience."""
    return [(None, data)] + sorted(data["audiences"].items())


def new_audience(path):
    return {"path": path, "records": [], "answers": {}, "confirmations": {}, "confirmed_once": {}, "reopened": {}, "waived": {}}


def new_business(track, business, owner, zone, audience, path, today):
    return {"created": today.isoformat(), "format": 4, "track": {"id": track["id"], "version": track["track_version"]}, "business": business, "owner": owner,
            "zone": zone, "sheet": None, "answers": {}, "confirmations": {}, "confirmed_once": {}, "reopened": {}, "waived": {},
            "audiences": {audience_id(audience): new_audience(path)}}


def audience_id(name):
    if not name or not all(c.isascii() and (c.isalnum() or c == "-") for c in name):
        raise Refused("an audience id is letters, digits and hyphens, not %r" % name)
    return name


def pick(data, name):
    if name is None and len(data["audiences"]) == 1:
        return next(iter(data["audiences"]))
    if name not in data["audiences"]:
        raise Refused("say which audience with --audience: %s" % ", ".join(sorted(data["audiences"])))
    return name


def record_rows(track, records):
    """The moving list as rows a rule can read; counts and open come from the track's stages."""
    stages, rows = {s["id"]: s for s in track["stages"]}, []
    for r in records:
        cells = {k: r[k] for k in ("who", "stage", "since", "next_move", "next_step", "next_step_by", "row") if r.get(k) is not None}
        cells.update({"proof_" + k: v for k, v in r.get("proof", {}).items()})
        if r["amount"] is not None:
            cells["amount"] = {"amount": r["amount"], "currency": r["currency"]}
        cells["counts"], cells["open"] = ("yes" if stages[r["stage"]][k] else "no" for k in ("counts", "open"))
        rows.append({"id": r["id"], "cells": cells})
    return rows


def counted(track, records):
    """Money that counts, by currency."""
    total = {}
    for row in record_rows(track, records):
        money = row["cells"].get("amount")
        if money and row["cells"]["counts"] == "yes":
            total[money["currency"]] = total.get(money["currency"], 0) + money["amount"]
    return total


def check_records(track, records):
    ids = [r["id"] for r in records]
    if len(set(ids)) != len(ids):
        raise Refused("records: each id is used once")
    for r in records:
        if r["stage"] not in [s["id"] for s in track["stages"]]:
            raise Refused("record %s: unknown stage %s" % (r["id"], r["stage"]))
        as_date(r["since"], r["id"])
        if r["next_step_by"] is not None:
            as_date(r["next_step_by"], r["id"])
        if "proof" in r:
            as_date(r["proof"]["day"], r["id"] + " proof")
            if not r["proof"]["reference"].strip():
                raise Refused("record %s: proof names its reference" % r["id"])
        if r["amount"] is not None and not r["currency"]:
            raise Refused("record %s: an amount has a currency" % r["id"])


def business_records(data):
    """Every audience's records: what a round, or a business's own step, is about."""
    return [r for name in sorted(data["audiences"]) for r in data["audiences"][name]["records"]]


def view(data, audience, track=None):
    """One audience's picture: the business's answers and the audience's own. The answers are the same objects, not copies."""
    own = data["audiences"][audience]
    merged = {k: dict(data.get(k, {}), **own.get(k, {})) for k in ("answers", "confirmations", "confirmed_once", "reopened", "waived")}
    merged["answers"]["@audience"] = {"value": audience}
    if track:
        merged["answers"]["@records"] = {"value": record_rows(track, own["records"]), "evidence": []}
        merged["answers"]["@business_records"] = {"value": record_rows(track, business_records(data)), "evidence": []}
    return dict(merged, path=own["path"], owner=data["owner"], created=data["created"], audience=audience)


def keeper(data, audience, business):
    return data if business else data["audiences"][audience]


def check_answer(track, data, q, a):
    qid = q["id"]
    check_value(q, a["value"], track["limits"], qid)
    if len(canonical(a)) >= track["limits"]["answer"]:
        raise Refused("%s: the whole answer is 1 MB or more" % qid)
    rows = [r for r in a["value"] if isinstance(r, dict)] if q["type"] == "table" else []
    for item in [a] + rows:
        shape(item.get("evidence", []), part("evidences"), qid)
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
    # `who` says who is expected to propose it; the owner may give or change any answer
    if role != "owner" and role not in q["who"]:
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
    for own in data["audiences"].values():
        known_path(track, own["path"])
        check_records(track, own["records"])
    as_date(data["created"], "created")
    known = questions(track)
    for audience, box in containers(data):
        if audience is not None:
            audience_id(audience)
        for qid, a in box["answers"].items():
            if qid not in known:
                raise Refused("unknown question %s" % qid)
            if (known[qid]["scope"] == "business") != (audience is None):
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
    """What a rule reads and a waiver of it covers: answers, and the list of records."""
    rule = in_range(rule)
    return [x for x in (rule.get("q"), rule.get("max_q"), rule.get("min_q"), rule.get("to", {}).get("q"), rule.get("plus", {}).get("q")) if x and x != "@audience"]


def hashes(seen, ids):
    return {q: value_hash(seen["answers"][q]) if q in seen["answers"] else "" for q in ids}


FINE = ("passed", "waived", "notice")


def notices(track, data, names, today):
    """What a confirmed step no longer meets and does not stop for."""
    out = []
    for name in names:
        seen = view(data, name, track)
        for step in track["steps"]:
            told = {c["rule"] for c in check_step(track, seen, step["id"], today) if c["outcome"] == "notice"}
            for rule in step["rules"]:
                if rule["id"] not in told:
                    continue
                gap = short_by(rule, seen["answers"])
                say = rule["notice"] + (" " + (money_text(gap) if isinstance(gap, dict) else str(gap)) if gap is not None else ": it cannot be added up")
                item = {"step": step["id"], "rule": rule["id"], "say": say, "short_by": gap}
                if item not in out:
                    out.append(item)
    return out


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
            # once the owner has confirmed the step, a rule with a notice stops nothing: it is told instead
            if outcome != "passed" and "notice" in rule and (name in seen["confirmations"] or name in seen["confirmed_once"]):
                outcome = "notice"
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


def step_state(track, seen, step, today, done):
    path, answers, name = seen["path"], seen["answers"], step["id"]
    mine = [q for q in step["questions"] if applies(q, path)]
    held = [answers[q["id"]] for q in mine if q["id"] in answers]
    checks = check_step(track, seen, name, today)
    wrong = [c for c in checks if c["outcome"] not in FINE]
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
    if not question and wrong and state in ("out_of_date", "in_work"):
        # every answer is there and one falls short: that is the question to put again
        first = wrong[0]["rule"]
        short = first.partition(":")[2] if first.startswith("answered:") else next((r.get("q") for r in step["rules"] if r["id"] == first), None)
        again = next((q for q in mine if q["id"] == short), None)
    else:
        again = question
    ask = None
    if again and state != "blocked":
        ask = {"id": again["id"], "ask": again["ask"], "who": again["who"], "paste": again["paste"]}
        if again is not question:
            ask["missing"] = wrong[0]["why"]
    # since when it has waited, and on whom
    since = max([seen["created"]] + [seen["confirmations"][n]["date"] for n in step["needs"] if n in seen["confirmations"]]
                + [a["date"] for a in held])
    waiting_for = question["who"][0] if question else "agent"
    if name in seen["reopened"]:
        since, waiting_for = min(seen["reopened"][name].values()), "agent"
    if state == "ready_for_owner":
        waiting_for = "owner"
    elif state in ("confirmed", "blocked"):
        since, waiting_for = None, None
    return {"step": name, "state": state, "why": why, "since": since, "waiting_for": waiting_for, "waived": waived, "next_question": ask,
            "needs_open": open_needs}


def walk(track, seen, today, stop=None, also=()):
    done, out = [], []
    for step in track["steps"]:
        if step["id"] == stop:
            break
        # the business's own step opens once any one audience is far enough
        row = step_state(track, seen, step, today, done + list(also) if of_business(step) else done)
        if row["state"] == "confirmed":
            done.append(step["id"])
        out.append(row)
    return out


def status(track, data, audience, today):
    also = []
    for step in track["steps"]:
        if of_business(step):
            for other in data["audiences"]:
                if other != audience:
                    also += [r["step"] for r in walk(track, view(data, other, track), today, step["id"]) if r["state"] == "confirmed"]
    return walk(track, view(data, audience, track), today, also=also)


# ---------------------------------------------------------------- what changes the answers

def put(track, data, audience, qid, item, role, name, today):
    """One answer in. Rows that did not change keep their confirmation; the step loses its own."""
    known = questions(track)
    if qid not in known:
        raise Refused("unknown question %s" % qid)
    q = known[qid]
    box = keeper(data, audience, q["scope"] == "business")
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
        keeper(data, audience, of_business(step_of(track, q["step"])))["confirmations"].pop(q["step"], None)


def do_answer(track, data, audience, given, name, role, today):
    """A person's own answers: the owner, or one of the audience in their own words. Agents answer through start and finish."""
    for qid, item in given.items():
        item = dict(item)
        item["evidence"] = item.get("evidence") or [{"kind": role + "_words", "source": item.get("source") or "said by " + name,
                                                     "date": today.isoformat(), "checked_by": None,
                                                     "quote": item["value"] if isinstance(item["value"], str) else ""}]
        put(track, data, audience, qid, item, role, name, today)


def do_confirm(track, data, audience, what, name, today):
    known, seen = questions(track), view(data, audience, track)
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
    failed = [c for c in check_step(track, seen, what, today) if c["outcome"] not in FINE]
    if failed:
        raise Refused("%s is not ready: %s" % (what, failed[0]["why"]))
    open_needs = next(r["needs_open"] for r in status(track, data, audience, today) if r["step"] == what)
    if open_needs:
        raise Refused("confirm %s first" % open_needs[0])
    ids = [q["id"] for q in step["questions"] if q["id"] in seen["answers"] and applies(q, seen["path"])]
    for qid in ids:
        a = seen["answers"][qid]
        a.update(status="confirmed", confirmed_by=stamp)
        for row in a["value"] if known[qid]["type"] == "table" else []:
            row.update(status="confirmed", confirmed_by=stamp)
    box = keeper(data, audience, of_business(step))
    box["reopened"].pop(what, None)
    box["confirmations"][what] = {"by": name, "date": today.isoformat(), "used": used_by(track, seen, step)}
    box.setdefault("confirmed_once", {}).setdefault(what, today.isoformat())
    return ids


def do_waive(track, data, audience, rule, name, reason, today):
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
    keeper(data, audience, of_business(step))["waived"][rule] = {"by": name, "date": today.isoformat(), "reason": reason,
                                                              "covered": hashes(view(data, audience, track), ids)}


def do_event(track, data, audiences, event, today):
    """Something happened: the steps it touches are due again. Twice is the same as once."""
    events = [e["id"] for e in track["events"]]
    if event not in events:
        raise Refused("no event %s; the events are %s" % (event, ", ".join(events)))
    known, due = questions(track), []
    if event in track["due_first"]:
        due.append({"step": None, "audiences": audiences, "skill": None, "do": track["due_first"][event]})
    for step in track["steps"]:
        if event not in step["reopened_by"]:
            continue
        for box in [data] if of_business(step) else [data["audiences"][n] for n in audiences]:
            box["reopened"].setdefault(step["id"], {}).setdefault(event, today.isoformat())
        for box in [data] + [data["audiences"][n] for n in audiences]:
            for qid, a in box["answers"].items():
                if known[qid]["step"] == step["id"]:
                    for item in [a] + [r for r in (a["value"] if known[qid]["type"] == "table" else [])]:
                        item.update(status="out_of_date", confirmed_by=None)
        due.append({"step": step["id"], "audiences": [] if of_business(step) else audiences, "skill": step["skill"]["name"], "do": step["number"]["rule"]})
    return due


# ---------------------------------------------------------------- files

def inside(folder, path):
    """The real path of a file the business may hold; a link that leads elsewhere is refused."""
    real, root = Path(os.path.realpath(path)), Path(os.path.realpath(folder))
    if root != real and root not in real.parents:
        raise Refused("%s leads out of the business folder" % path)
    return real


def read_json(path, limit, what, fraction=None):
    try:
        raw = Path(path).read_bytes()
        if len(raw) >= limit:
            raise Refused("%s is %d bytes; the limit is %d" % (what, len(raw), limit))
        return json.loads(raw.decode("utf-8"), parse_float=fraction)
    except (OSError, ValueError) as error:
        raise Refused("cannot read %s: %s" % (path, error))


def load(file):
    file = Path(file)
    real = inside(file.parent, file)
    if not real.is_file():
        raise Refused("%s does not exist; run init first" % file)
    data = read_json(real, load_track()["limits"]["file"] + 1, "the answers file")
    if data.get("format") == 3 and data.get("track", {}).get("id") == "gtm-growth":
        raise Refused("%s was made by the 6.0.0 growth track: run  python3 -I track.py upgrade %s NEW-FILE" % (file.name, file.name))
    track = load_track(data.get("track", {}).get("id"))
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
    file, track = Path(args.file), load_track(args.track)
    if file.exists() or file.is_symlink():
        raise Refused("%s exists already" % file)
    zone_of(args.zone)
    if args.path is None and len(track["paths"]) > 1:
        raise Refused("%s --path is one of %s" % (track["path_ask"], ", ".join("%s (%s)" % (p["id"], p["name"]) for p in track["paths"])))
    args.path = known_path(track, args.path or track["paths"][0]["id"])
    data = new_business(track, args.business, args.owner, args.zone, args.audience or "main", args.path, day(args, {"zone": args.zone}))
    file.parent.mkdir(parents=True, exist_ok=True)
    with locked(file):
        save(track, file, data)
    return {"file": str(file), "path": args.path}, "Started %s on path %s. Next: status." % (args.business, args.path)


def cmd_audience(args):
    with changing(args.file) as (track, data):
        if args.id in data["audiences"]:
            raise Refused("audience %s exists already" % args.id)
        if args.path is None and len(track["paths"]) > 1:
            raise Refused("%s --path is one of %s" % (track["path_ask"], ", ".join(p["id"] for p in track["paths"])))
        args.path = known_path(track, args.path or track["paths"][0]["id"])
        data["audiences"][audience_id(args.id)] = new_audience(args.path)
    return {"audiences": sorted(data["audiences"])}, "Added audience %s on path %s." % (args.id, args.path)


def open_records(track, data, names):
    """Records still open, the longest waiting first."""
    still = {s["id"] for s in track["stages"] if s["open"]}
    rows = [dict(r, audience=name) for name in names for r in data["audiences"][name]["records"] if r["stage"] in still]
    return sorted(rows, key=lambda r: r["since"])


def longest_wait(still, today):
    """The open record that has waited longest for us, or None: then nobody is waiting."""
    for r in still:
        if r["next_move"] == "us":
            return dict({k: r[k] for k in ("audience", "id", "who", "since", "next_step", "next_step_by")}, days=(today - as_date(r["since"])).days)


def questions_to_us(track, data):
    """What somebody asked us and we have not answered, the oldest first; holds says whether new approaches wait for it."""
    block = track.get("questions_to_us")
    answer = block and data["answers"].get(block["q"])
    if not answer:
        return []
    found = matching([cells(r) for r in answer["value"]], {"where": block["open"]})
    return sorted(({"since": r.get("asked_on"), "who": r.get("who", ""), "question": r.get("question", ""),
                    "holds": bool(matching([r], {"where": block["holds"]}))} for r in found), key=lambda a: a["since"] or "")


def counted_lately(track, records, today, days=7):
    """Money that counts and reached its stage in the last days, today included, by currency."""
    return counted(track, [r for r in records if 0 <= (today - as_date(r["since"])).days < days])


def money_text(value):
    places = {"JPY": 0, "KRW": 0, "BHD": 3, "KWD": 3}.get(value["currency"], 2)
    return "%s %s" % (value["currency"], format(decimal.Decimal(value["amount"]).scaleb(-places), ",f"))


def round_text(line):
    text = "Round: " + ", ".join("%s %s" % (k.replace("_", " "), money_text(line[k])) for k in ("target", "signed", "received", "open", "yes_in_words")) + " (a yes in words is not counted)."
    if line["oversubscribed_by"]["amount"]:
        allowed = {True: "the maximum allows it", False: "the maximum or your documents do not allow it", None: "say what the maximum and your documents allow"}
        text += "\nOversubscribed by %s: %s." % (money_text(line["oversubscribed_by"]), allowed[line["oversubscription_allowed"]])
    return text


def by_stage(track, records):
    """Money at each stage, by currency."""
    total = {s["id"]: {} for s in track["stages"]}
    for r in records:
        if r["amount"] is not None:
            total[r["stage"]][r["currency"]] = total[r["stage"]].get(r["currency"], 0) + r["amount"]
    return total


def cmd_status(args):
    import runs
    track, data = load(args.file)
    names = [pick(data, args.audience)] if args.audience else sorted(data["audiences"])
    out, lines = {}, []
    for name in names:
        out[name] = status(track, data, name, day(args, data))
        if len(data["audiences"]) > 1:
            lines.append("%s %s, path %s" % (track["audience"]["one"], name, data["audiences"][name]["path"]))
        for row in out[name]:
            lines.append("%-11s %-16s %s" % (row["step"], row["state"].replace("_", " "), row["why"]))
            if row["next_question"]:
                lines.append("%-11s ask %s: %s" % ("", " or ".join(row["next_question"]["who"]), row["next_question"]["ask"]))
    waiting = sorted((dict(row, audience=name) for name in names for row in out[name] if row["since"]), key=lambda r: r["since"])
    if waiting:
        lines.append("Waiting, oldest first:")
        lines += ["  since %s  %-11s for the %s%s" % (r["since"], r["step"], r["waiting_for"], ", audience " + r["audience"] if len(names) > 1 else "") for r in waiting]
    today = day(args, data)
    # a round is the business's: whom to contact is not a matter of which audience was picked
    still = open_records(track, data, sorted(data["audiences"]) if "round" in track else names)
    contact = [r for r in still if r["next_move"] == "us"]
    line = None
    if "round" in track:
        # the target is the business's, so every audience's records count towards it
        line = round_line(track["round"], data["answers"], record_rows(track, business_records(data)))
        if line:
            lines.append(round_text(line))
    told = notices(track, data, names, today)
    lines += ["Notice: %s." % n["say"] for n in told]
    if line and line["not_on_the_list"]:
        lines.append("Not on the list: %s." % ", ".join(r["who"] for r in line["not_on_the_list"]))
    wait = longest_wait(still, today)
    if not wait and any(own["records"] for own in data["audiences"].values()):
        lines.append("Nobody is waiting for us.")
    asked = questions_to_us(track, data)
    if asked:
        lines.append("Questions waiting for our answer, oldest first:")
        lines += ["  since %s  %s: %s (%s)" % (a["since"] or "no day written", a["who"], a["question"],
                                              "new approaches wait for this answer" if a["holds"] else "new approaches go on") for a in asked]
    if contact:
        lines.append("To contact next, waiting longest first:")
        lines += ["  since %s  %s: %s%s" % (r["since"], r["who"], r["next_step"] or "no next step written",
                                           ", by " + r["next_step_by"] if r["next_step_by"] else "") for r in contact]
    waits, today = [], day(args, data)
    for name, r in runs.receipts(args.file, track["limits"]["file"]):
        if runs.unsettled(r, today):
            waits.append(name)
            why = "was never finished" if r["verdict"] == "open" else "was ended without a result" if r["result"] is None else "has an unclear effect"
            lines.append("Run %s (%s) %s: %s settles it." % (name, r["step"]["id"], why, data["owner"]))
        elif r["verdict"] == "open" and runs.may_act(r):
            lines.append("Run %s (%s) is in progress." % (name, r["step"]["id"]))
    return {"unsettled": waits, "motto": track["motto"], "open_records": still, "longest_wait": wait, "round": line, "notices": told,
            "counted_7_days": {n: counted_lately(track, data["audiences"][n]["records"], today) for n in names}, "by_stage": {n: by_stage(track, data["audiences"][n]["records"]) for n in names}, "counted": {n: counted(track, data["audiences"][n]["records"]) for n in names}, "audiences": out, "waiting": [{k: r[k] for k in ("audience", "step", "since", "waiting_for")} for r in waiting]}, "\n".join([track["motto"]] + lines)


def table(checks):
    return "\n".join("%-8s %-28s %s" % (c["outcome"].replace("_", " "), c["rule"], c["why"]) for c in checks)


def cmd_check(args):
    track, data = load(args.file)
    seen = view(data, pick(data, args.audience), track)
    checks = check_step(track, seen, args.step, day(args, data))
    ok = all(c["outcome"] in FINE for c in checks)
    extra = {}
    if args.step == "offer" and "offer.score" in seen["answers"]:
        extra["score"] = score_summary(seen["answers"]["offer.score"]["value"])
    return dict(extra, step=args.step, passed=ok, checks=checks), table(checks), 0 if ok else 1


def cmd_answer(args):
    with changing(args.file) as (track, data):
        given = read_json(args.input, track["limits"]["file"], "the input")
        portable(given, "input")
        shape(given, part("given"), "input")
        do_answer(track, data, pick(data, args.audience), given, args.by, args.role, day(args, data))
    return {"answered": sorted(given)}, "Recorded %d answer(s) from %s." % (len(given), args.by)


def cmd_confirm(args):
    with changing(args.file) as (track, data):
        ids = do_confirm(track, data, pick(data, args.audience), args.what, args.by, day(args, data))
    return {"confirmed": ids, "by": args.by}, "%s confirmed %s." % (args.by, args.what)


def cmd_waive(args):
    with changing(args.file) as (track, data):
        do_waive(track, data, pick(data, args.audience), args.rule, args.by, args.reason, day(args, data))
    return {"waived": args.rule, "by": args.by}, "%s waived %s: %s" % (args.by, args.rule, args.reason)


def cmd_event(args):
    with changing(args.file) as (track, data):
        due = do_event(track, data, [pick(data, args.audience)] if args.audience else sorted(data["audiences"]), args.name, day(args, data))
    return {"event": args.name, "due": due}, "\n".join("%s is due (%s): %s" % (d["step"], d["skill"], d["do"]) if d["step"] else "Due first: " + d["do"] for d in due)


def cmd_sheet(args):
    """The owner's approval: which skills agents may run, what they may do, the limits and until when."""
    with changing(args.file) as (track, data):
        if args.by != data["owner"]:
            raise Refused("only %s approves the start sheet" % data["owner"])
        as_date(args.expires)
        for option, value in (("--money-cap", args.money_cap), ("--per-day", args.per_day)):
            if value is not None and not 0 <= value <= BIG:
                raise Refused("%s is a whole number from 0 up" % option)
        if not re.fullmatch("[A-Z]{3}", args.currency):
            raise Refused("--currency is three capital letters, such as GBP")
        cap = None if args.money_cap is None else {"amount": args.money_cap, "currency": args.currency}
        data["sheet"] = {"approved_by": args.by, "date": day(args, data).isoformat(), "expires": args.expires, "skills": args.skill,
                         "may": args.may, "money_cap": cap, "per_day": args.per_day}
    return data["sheet"], "%s approved the start sheet until %s." % (args.by, args.expires)


OLD_TRACK = {"id": "gtm-growth", "version": "3.0.0"}  # the growth track of GTM 6.0.0
DROPPED = ("scoreboard.longest_wait", "scoreboard.money_received")  # status works both out from the records


def take_over(track, data):
    """A 6.0.0 answers file made into today's, in place. Returns what had to go."""
    current = {r["id"] for s in track["steps"] for r in s["rules"]} | {"answered:" + q for q in questions(track)}
    data.update(format=4, track={"id": track["id"], "version": track["track_version"]})
    gone = set()
    for box in [data] + list(data["audiences"].values()):
        gone |= {q for q in DROPPED if box["answers"].pop(q, None) is not None}
        for held in box["confirmations"].values():
            for q in DROPPED:
                held["used"].pop(q, None)
        box["waived"] = {rule: w for rule, w in box["waived"].items() if rule in current}
        box["confirmed_once"] = {step: held["date"] for step, held in box["confirmations"].items()}
    return sorted(gone)


def cmd_upgrade(args):
    old, new, track = Path(args.old), Path(args.new), load_track()
    if not inside(old.parent, old).is_file():
        raise Refused("%s does not exist" % old)
    if new.exists() or new.is_symlink():
        raise Refused("%s exists already" % new)
    if os.path.realpath(new.parent) != os.path.realpath(old.parent):
        raise Refused("write the new file in the same folder as the old one: the receipts stay there")
    data = read_json(old, track["limits"]["file"] + 1, "the answers file")
    if not isinstance(data, dict) or data.get("format") != 3 or data.get("track") != OLD_TRACK:
        raise Refused("%s is not an answers file of the 6.0.0 growth track" % old)
    try:
        gone = take_over(track, data)
        check_answers(track, data)
    except (Refused, ValueError, KeyError, TypeError, AttributeError) as error:
        raise Refused("%s is damaged and nothing was written: %s" % (old.name, error))
    with locked(new):
        save(track, new, data)

    left, unproven = [], []
    for name in sorted(data["audiences"]):
        left += [dict(row, audience=name) for row in status(track, data, name, day(args, data)) if row["state"] != "confirmed"]
        unproven += [r["id"] for r in data["audiences"][name]["records"] if r["stage"] == "paid" and "proof" not in r]
    lines = ["Written %s. %s is unchanged." % (new.name, old.name)]
    if gone:
        lines.append("Not carried over, status works them out from the records: %s." % ", ".join(gone))
    if unproven:
        lines.append("Money received with no proof yet: %s. Add proof to each record: seen_in, reference and day." % ", ".join(unproven))
    for row in left:
        lines.append("%-11s %-16s %s" % (row["step"], row["state"].replace("_", " "), row["why"]))
        if row["next_question"]:
            lines.append("%-11s ask %s: %s" % ("", " or ".join(row["next_question"]["who"]), row["next_question"]["ask"]))
    return {"file": str(new), "dropped": gone, "needs_proof": unproven,
            "open": [{k: row[k] for k in ("audience", "step", "state", "why", "next_question")} for row in left]}, "\n".join(lines)


def cmd_version(args):
    track = load_track()
    digest = sha(track_path(track["id"]).read_bytes())
    return {"id": track["id"], "version": track["track_version"], "sha256": digest}, "%s %s %s" % (track["id"], track["track_version"], digest)


def parser():
    import runs
    top = argparse.ArgumentParser(prog="track.py", description=__doc__.split("\n")[0])
    sub = top.add_subparsers(dest="command", required=True)

    def command(name, run, help_text, *positional, file=True, audience=True):
        p = sub.add_parser(name, help=help_text)
        p.set_defaults(run=run)
        p.add_argument("--json", action="store_true")
        p.add_argument("--today", help="the day to work with, YYYY-MM-DD; default: today where the business is")
        for item in positional:
            p.add_argument(item)
        if file:
            p.add_argument("answers_file", nargs="?", help="the answers file, or give it as --file")
            p.add_argument("--file", default="answers.json")
            if audience:
                p.add_argument("--audience", help="which audience, when there are several")
        return p

    p = command("init", cmd_init, "an empty answers file")
    p.add_argument("--business", required=True)
    p.add_argument("--owner", required=True, help="the person who confirms")
    p.add_argument("--path", help="a path of the track, where it has more than one")
    p.add_argument("--zone", default="Europe/London")
    p.add_argument("--track", help="the id of the track; default: the sales track")
    command("audience", cmd_audience, "add another kind of audience", "id", audience=False).add_argument("--path", help="a path of the track, where it has more than one")
    command("skill-files", runs.cmd_skill_files, "write skills/*.json from the recipes", file=False, audience=False).add_argument("--check", action="store_true", help="only say whether they are up to date")
    command("upgrade", cmd_upgrade, "a new answers file from one made by the 6.0.0 track; the old one is not changed", "old", "new", file=False, audience=False)
    command("status", cmd_status, "where each step stands and the next question")
    command("check", cmd_check, "the rules of one step", "step")
    p = command("answer", cmd_answer, 'record a person\'s own answers, as {"question id": {"value": ...}}', "input")
    p.add_argument("--by", required=True)
    p.add_argument("--role", default="owner", choices=["owner", "audience"])
    command("confirm", cmd_confirm, "a person's confirmation of a step, a question or question#row", "what").add_argument("--by", required=True)
    p = command("waive", cmd_waive, "the owner lets a rule go", "rule")
    p.add_argument("--by", required=True)
    p.add_argument("--reason", required=True)
    command("event", cmd_event, "something happened: reopen the steps it touches", "name")
    p = command("sheet", cmd_sheet, "the owner approves the start sheet", audience=False)
    p.add_argument("--by", required=True)
    p.add_argument("--expires", required=True)
    p.add_argument("--skill", action="append", required=True)
    p.add_argument("--may", action="append", default=[], choices=["publish", "send", "answer", "follow_up", "run_ads", "spend"])
    p.add_argument("--money-cap", type=int, help="in the smallest unit: pence, cents")
    p.add_argument("--currency", default="GBP")
    p.add_argument("--per-day", type=int)
    command("skill", runs.cmd_skill, "the whole text a step's agent gets", "step", file=False).add_argument("--track")
    command("pack", runs.cmd_pack, "everything an agent gets for a step, as one JSON", "step")
    p = command("start", runs.cmd_start, "open a receipt and print the task pack", "step")
    p.add_argument("--agent", required=True)
    p.add_argument("--model", required=True)
    p.add_argument("--use", action="append", default=[], help="a file in the business folder the agent is to use")
    command("finish", runs.cmd_finish, "check the output and close the receipt", "run_id", "output")
    command("end", runs.cmd_end, "close a run that is over without a result", "run_id").add_argument("--reason", required=True)
    command("settle", runs.cmd_settle, "the owner says what an unsettled run really did", "run_id", "effects").add_argument("--by", required=True)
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
