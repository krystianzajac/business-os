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
import shlex
import sys
import tempfile
from pathlib import Path

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE))
from rules import added_up, BIG, KINDS, Refused, as_date, canonical, cells, check_value, decide, decided, faulty, in_range, is_money, matching, name_key, portable, round_line, score_summary, short_by, sha, shape, value_hash  # noqa: E402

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
    return {"created": today.isoformat(), "format": 5, "track": {"id": track["id"], "version": track["track_version"]}, "business": business, "owner": owner,
            "zone": zone, "sheet": None, "proposals": [], "answers": {}, "confirmations": {}, "confirmed_once": {}, "reopened": {}, "waived": {},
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


def value_of(record):
    """What a version of a record holds."""
    return {k: v for k, v in record.items() if k not in ("versions", "erased")}


def person_columns(track):
    """The lists and columns that say who a line is about."""
    fields = [(track["round"]["list"], "name")] if "round" in track else []
    fields += [(track["questions_to_us"]["q"], "who")] if "questions_to_us" in track else []
    return fields + [(s["sends"]["q"], s["sends"]["for"]) for s in track["stages"] if "for" in s.get("sends", {})]


def forgotten(track, data):
    """The one place that knows who has been forgotten: (their lines' ids on the round's list, their lines on every list
    that says who a line is about, as {(question, line)}). Whatever writes or hands out a line asks here."""
    people = {r["row"] for own in data["audiences"].values() for r in own["records"] if "erased" in r and "row" in r}
    held = [(qid, column, row) for qid, column in person_columns(track) for box in [data] + list(data["audiences"].values())
            for row in box["answers"].get(qid, {}).get("value", [])]
    the_list = track.get("round", {}).get("list")
    people |= {row["id"] for qid, _, row in held if qid == the_list and about_forgotten(row["cells"].get("name"), ())}
    return people, {(qid, row["id"]) for qid, column, row in held
                    if about_forgotten(row["cells"].get(column), people) or qid == the_list and row["id"] in people}


def about_forgotten(cell, people):
    """Whether a cell that says who a line is about says somebody forgotten."""
    return str(cell) in people or re.fullmatch(r"forgotten person \d+", str(cell)) is not None


def hold_forgotten(track, data, q, before, rows, role):
    """The lines of a list as they may be written. Nothing is written about a forgotten person again: the owner changes
    the amounts, choices and dates on their line, or takes the line out. Anybody else's list is not shown the line, so one
    that comes back without it keeps it."""
    columns = {column for qid, column in person_columns(track) if qid == q["id"]}
    if not columns:
        return rows
    people, lines = forgotten(track, data)
    words = columns | {c["id"] for c in q["columns"] if c["type"] == "text"}
    for row in rows:
        prior, cells = before.get(row["id"]), row.get("cells") if isinstance(row.get("cells"), dict) else {}
        theirs = (q["id"], row["id"]) in lines
        if prior and theirs:
            changed = {c for c in set(cells) | set(prior["cells"]) if cells.get(c) != prior["cells"].get(c)}
            refused = (changed and role != "owner") or changed & words or says_more(prior.get("evidence"), None, row.get("evidence"), None)
        else:
            refused = (not prior or prior["cells"] != cells) and (any(about_forgotten(cells.get(c), people) for c in columns)
                                                                   or q["id"] == track.get("round", {}).get("list") and row["id"] in people)
        if refused:
            raise Refused("%s: line %s is about a forgotten person: nothing is written about them again%s"
                          % (q["id"], row["id"], ", and only %s changes their amounts and dates" % data["owner"] if role != "owner" else ""))
    given = {row["id"] for row in rows}
    return rows + ([] if role == "owner" else [row for i, row in before.items() if (q["id"], i) in lines and i not in given])


def named_ids(track, data, audience, q):
    """The line ids of this list that the list, or anything that points to it, still names: its lines, its marks and
    confirmations, what waits or was said no to, the columns that name its lines and, for the round's list, the records.
    Another list's line under the same letter is not the same number. A list that belongs to an audience has its own
    numbers per audience; a business-wide list is read everywhere."""
    qid, business, known = q["id"], q["scope"] == "business", questions(track)
    boxes = [data] + list(data["audiences"].values()) if business else [data["audiences"][audience]]
    waits = [p for key in ("proposals", "declined") for p in data.get(key, []) if business or p["audience"] in (None, audience)]
    ids = {p.get(key) for p in waits if p["q"] == qid for key in ("line", "asked_as")}

    def marks(value):
        if isinstance(value, dict):
            value = [*value, *value.values()]
        if isinstance(value, list):
            for item in value:
                marks(item)
        elif isinstance(value, str) and value.startswith(qid + "#"):
            ids.add(value.split("#")[1])

    for box in boxes:
        marks({k: v for k, v in box.items() if k not in ("audiences", "proposals", "declined")})
        ids |= {r["id"] for r in box.get("answers", {}).get(qid, {}).get("value", [])}
        if qid == track.get("round", {}).get("list"):
            ids |= {v.get("row") for r in box.get("records", []) for v in [r] + [old["value"] for old in r.get("versions", [])]}
    if any(s.get("sends", {}).get("q") == qid for s in track["stages"]):
        # a deal keeps the id of the message that went with it, in every version of the deal
        ids |= {v.get("sent", {}).get("message") for box in boxes for r in box.get("records", [])
                for v in [r] + [old["value"] for old in r.get("versions", [])]}
    for target, source, column in pointing_columns(track):
        if target != qid:
            continue
        for box in boxes + ([] if business or known[source]["scope"] != "business" else [data]):
            ids |= {r["cells"].get(column) for r in box.get("answers", {}).get(source, {}).get("value", [])}
        for p in waits:
            if p["q"] == source:
                value = p["value"].get("cells", p["value"]) if isinstance(p["value"], dict) else {p.get("field"): p["value"]}
                ids.add(value.get(column))
    return {i for i in ids if isinstance(i, str)}


def next_number(ids, stem, also=()):
    """One above the highest number of this kind among them."""
    return 1 + max((int(i[len(stem):]) for i in [*ids, *also] if i.startswith(stem) and i[len(stem):].isdigit()), default=0)


def pointing_columns(track):
    """(list pointed to, list that points, column), for every kind of column that names a line by its id."""
    every = [(c["row_of"], q["id"], c["id"]) for q in questions(track).values() for c in q.get("columns", []) if "row_of" in c]
    every += [(r["to"]["q"], r["q"], r["column"]) for s in track["steps"] for r in s["rules"] if r["kind"] == "refers" and r["to"].get("column") == "id"]
    the_list = track.get("round", {}).get("list")
    every += [(the_list, s["sends"]["q"], s["sends"]["for"]) for s in track["stages"] if the_list and "for" in s.get("sends", {})]
    return list(dict.fromkeys(every))


def fresh_ids(track, data, audience, q, rows, name, owner=False, renamed=(), had=None):
    """A line whose id is not in the list now is a new line, whoever writes it, and a new line never takes an id that
    anything still names (see named_ids): a record, a message, a mark or the history may point to the line that had it. A
    line handed in again while it waits for the owner is that line, and so is one handed in again under the id it could not
    have, with the same words. Whoever is not shown a forgotten person's lines and
    uses the id of one gets another too; renamed are the ids of the round's list that this hand-in gives up, so that a
    pointer to one is to the new line. Returns the rows, and what to say about it."""
    if not isinstance(rows, list) or not all(isinstance(r, dict) and isinstance(r.get("id"), str) and isinstance(r.get("cells"), dict) for r in rows):
        return rows, []
    columns = {column for qid, column in person_columns(track) if qid == q["id"]}
    people, lines = forgotten(track, data)
    business = q["scope"] == "business"
    now = keeper(data, audience, business)["answers"].get(q["id"], {}).get("value", [])
    held = {r["id"] for r in now}
    hidden = {line for qid, line in lines if qid == q["id"]} | (people if q["id"] == track.get("round", {}).get("list") else set())
    waiting = [p for p in data.get("proposals", []) if p["audience"] == (None if business else audience) and p["q"] == q["id"]
               and p["line"] is not None and p["field"] is None and p["value"] is not None]
    written = named_ids(track, data, audience, q)
    points = [(column, target) for target, source, column in pointing_columns(track) if source == q["id"]]
    claimed = {r["id"] for r in rows}
    out, said = [], []

    def same_words(line, cells):
        """But for a pointer to a line that is not there, which was given another id with it."""
        there = {column: {r["id"] for r in keeper(data, audience, questions(track)[to]["scope"] == "business")["answers"].get(to, {}).get("value", [])}
                 for column, to in points}
        return all(line.get(c) == cells.get(c) or c in there and cells.get(c) not in there[c] for c in {*line, *cells})

    for row in rows:
        named, new = row["id"], row["id"] not in held
        # a run that was not given this line, and brings another, has a new line of its own
        new = new or had is not None and named not in had and named not in hidden and next(r["cells"] for r in now if r["id"] == named) != row["cells"]
        mine = next((p for p in waiting if new and (p["value"] == row["cells"] or p["by"] == name and named in (p["line"], p.get("asked_as")))), None)
        if mine:
            taken, row = False, dict(row, id=mine["line"])
        else:
            taken = named in hidden and not owner or new and named in written
        if taken and not any(about_forgotten(row["cells"].get(c), people - set(renamed)) for c in columns):
            stem = named.rstrip("0123456789")
            again = next((r["id"] for r in now if new and r["id"] not in claimed and r["id"].rstrip("0123456789") == stem
                          and same_words(r["cells"], row["cells"])), None)
            claimed.add(again)
            number = next_number(written, stem, [r["id"] for r in rows] + [r["id"] for r in out])
            row = dict(row, id=again or "%s%d" % (stem, number))
        if row["id"] != named:
            said.append((named, row["id"], "%s: %s was taken, so your new line is %s" % (q["id"], named, row["id"])))
        out.append(row)
    return out, said


def renumber(track, data, audience, items, name, owner=False, given=None):
    """fresh_ids over everything handed in together: first every new id, then in one pass whatever pointed to an old one
    from the other lists, in any order of the lists. Changes the items; returns what to say, by question."""
    known, said, moved = questions(track), {}, {}
    the_list = track.get("round", {}).get("list")
    # the round's list first: whether another line is about a forgotten person depends on what it gives up
    lists = sorted((qid for qid, item in items.items() if qid in known and known[qid]["type"] == "table" and isinstance(item.get("value"), list)), key=lambda q: (q != the_list, q))
    as_given = {qid: items[qid]["value"] for qid in lists}
    for qid in lists:
        items[qid]["value"], changed = fresh_ids(track, data, audience, known[qid], as_given[qid], name, owner, moved.get(the_list, ()), None if given is None else given.get(qid, {}))
        if changed:
            said[qid] = [words for _, _, words in changed]
            moved[qid] = {old: new for old, new, _ in changed}
    for target, source, column in pointing_columns(track):
        if source not in lists or target not in moved:
            continue
        held = keeper(data, audience, known[source]["scope"] == "business")["answers"].get(source, {}).get("value", [])
        for n, (row, came) in enumerate(zip(items[source]["value"], as_given[source])):
            # a line handed back as it is held points where it pointed
            if known[source]["type"] != "table" or not isinstance(came, dict) or not isinstance(came.get("cells"), dict):
                continue
            to = came["cells"].get(column)
            if isinstance(to, str) and to in moved[target] and not any(r["id"] == came.get("id") and r["cells"] == came["cells"] for r in held):
                items[source]["value"][n] = dict(row, cells=dict(row["cells"], **{column: moved[target][to]}))
    return said


def clear_forgotten(track, data):
    """What still waits, was turned down or is marked on a forgotten person's lines goes. Returns the proposals dropped."""
    people, lines = forgotten(track, data)
    columns = person_columns(track)

    def theirs(p):
        value = p["value"]
        cells = value.get("cells", value) if isinstance(value, dict) else {p.get("field"): value}
        return (p["q"], p["line"]) in lines or any(qid == p["q"] and column in cells and about_forgotten(cells[column], people)
                                                   for qid, column in columns)

    gone = [p["id"] for p in data.get("proposals", []) if theirs(p)]
    for key in ("proposals", "declined"):
        if key in data:
            data[key] = [p for p in data[key] if not theirs(p)]
    for box in [data] + list(data["audiences"].values()):
        for record in box["confirmations"].values():
            for key in [key for key in record.get("stale", {}) if tuple(key.split("#", 1)) in lines]:
                del record["stale"][key]
            if not record.get("stale", True):
                del record["stale"]
    return gone


def in_force(records):
    """The records as they count, and the only way they are read. A withdrawn one is left out. One whose person has been
    forgotten keeps its stage, amount and dates, and reads "erased" where a name or free text stood."""
    out = []
    for r in records:
        if r.get("withdrawn"):
            continue
        shown = {k: v for k, v in r.items() if k != "versions"}
        if "erased" in r:
            shown.update(who="erased", next_step="erased")
            if "proof" in r:
                shown["proof"] = dict(r["proof"], seen_in="erased", reference="erased")
        out.append(shown)
    return out


def record_rows(track, records):
    """The moving list as rows a rule can read; counts and open come from the track's stages."""
    stages, rows = {s["id"]: s for s in track["stages"]}, []
    for r in in_force(records):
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
        if "versions" in r:
            newest = r["versions"][-1]
            if newest["value"] != value_of(r) or newest.get("erased") != r.get("erased"):
                raise Refused("record %s differs from its newest version: change it with  track.py record change %s" % (r["id"], r["id"]))
            if any(("erased" in v) != ("erased" in r) for v in r["versions"]):
                raise Refused("record %s: a person is forgotten in every version or in none" % r["id"])
        if r["next_step_by"] is not None:
            as_date(r["next_step_by"], r["id"])
        if "proof" in r:
            as_date(r["proof"]["day"], r["id"] + " proof")
            if r["proof"].get("seen_in") == "document" and next(s for s in track["stages"] if s["id"] == r["stage"]).get("needs_proof"):
                raise Refused("record %s: a signed document is not proof of a payment" % r["id"])
            if "erased" not in r and not r["proof"]["reference"].strip():
                raise Refused("record %s: proof names its reference" % r["id"])
        if r["amount"] is not None and not r["currency"]:
            raise Refused("record %s: an amount has a currency" % r["id"])


def business_records(data):
    """Every audience's records: what a round, or a business's own step, is about."""
    return in_force([r for name in sorted(data["audiences"]) for r in data["audiences"][name]["records"]])


def waiting_for_owner(data, audience):
    """The proposals that concern one audience: the business's and its own."""
    return [p for p in data.get("proposals", []) if p["audience"] in (None, audience)]


def arranged(track, qid, rows):
    """A list whose order means something, put in it: the groups, or the dates, as its in_order rule says. Within a group
    the order is as it was. Sorting is no change to what is held."""
    for rule in (r for s in track["steps"] for r in s["rules"] if r["kind"] == "in_order" and r["q"] == qid):
        column, order = rule["column"], rule.get("values")

        def place(row):
            held = row["cells"].get(column)
            if order:
                return (order.index(held) if held in order else len(order)), ""
            return (0, held) if isinstance(held, str) and held else (1, "")

        rows = sorted(rows, key=place)
    return rows


def apply(data, items, track=None):
    """Proposals put into the answers, in the order given. Only the owner's confirmation does this to the real file."""
    for p in items:
        box = data if p["audience"] is None else data["audiences"][p["audience"]]
        a = box["answers"].get(p["q"])
        value, basis = p["value"], (p["evidence"], p["guess"], p["source"])
        if p["line"] is not None and a and not p["evidence"] and (a["evidence"] or a["guess"]):
            # a change to one line touches that line: what the whole answer rests on stays, unless the change brings evidence
            basis = a["evidence"], a["guess"], a["source"]
        if p["field"] == EVIDENCE:
            # the evidence is replaced, with its date; the value and who confirmed it stay
            if p["line"] is None:
                box["answers"][p["q"]] = dict(a, version=a["version"] + 1, evidence=value, guess=p["guess"], date=p["when"])
            else:
                rows = [dict(r, evidence=value) if r["id"] == p["line"] else r for r in a["value"]]
                box["answers"][p["q"]] = dict(a, version=a["version"] + 1, value=rows, date=p["when"])
            continue
        if p["line"] is not None:
            rows = [dict(r, cells=dict(r["cells"])) for r in a["value"]] if a else []
            row = next((r for r in rows if r["id"] == p["line"]), None)
            if p["field"] is not None:
                if row:
                    row["cells"].pop(p["field"], None)
                    if value is not None:
                        row["cells"][p["field"]] = value
                    # the evidence was for the value before: it goes, unless the change brings its own
                    for key in ("status", "confirmed_by", "wrote", "evidence"):
                        row.pop(key, None)
                    if p.get("row_evidence"):
                        row["evidence"] = p["row_evidence"]
            elif value is None:
                rows = [r for r in rows if r["id"] != p["line"]]
            else:
                new = dict({"id": p["line"], "cells": dict(value)}, **({"evidence": p["row_evidence"]} if p.get("row_evidence") else {}))
                new = lay(track and questions(track)[p["q"]], row, new)
                rows = [new if r is row else r for r in rows] if row else rows + [new]
            value = rows
        if track and isinstance(value, list) and value and all(isinstance(r, dict) for r in value):
            value = arranged(track, p["q"], value)
        box["answers"][p["q"]] = {"version": a["version"] + 1 if a else 1, "value": value, "status": "proposed",
                                  "evidence": basis[0], "guess": basis[1], "source": basis[2],
                                  "date": p["when"], "given_by": {"role": p["role"], "name": p["by"]}, "confirmed_by": None}
        kind = track and questions(track)[p["q"]].get("approved_kind")
        if kind and approved_of(kind, a):
            box["answers"][p["q"]]["approved_kinds"] = sorted(k for k in approved_of(kind, a) if k)


def place_of(p):
    return p["audience"], p["q"], p["line"], p["field"]


def competes(p, other):
    """Whether two proposals cannot both be meant: one place, or a whole line against one of its cells."""
    if (p["audience"], p["q"], p["line"]) != (other["audience"], other["q"], other["line"]):
        return False
    fields = (p["field"], other["field"])
    return p["field"] == other["field"] or p["line"] is not None and None in fields and EVIDENCE not in fields


def competing(items):
    """The pairs among these that compete, the lower number first."""
    return [(p, other) for n, p in enumerate(items) for other in items[n + 1:] if competes(p, other)]


def two_for_one(pairs, owner):
    return "two are proposed for one place, %s: %s takes one first" % (
        " and ".join("p%d" % n for n in sorted({p["id"] for pair in pairs for p in pair})), owner)


def content(q, value):
    """A value without what is written about it. A table's rows are told apart by id, whatever order they are in."""
    return sorted(((r["id"], r["cells"]) for r in value), key=lambda row: row[0]) if q["type"] == "table" and isinstance(value, list) else value


# the field of a proposal that changes no value, only what the value rests on
EVIDENCE = "@evidence"


def piece(e):
    """One piece of evidence, as it is compared: where it stands in the list says nothing."""
    return canonical({k: e.get(k) for k in ("kind", "source", "date", "quote")}) if isinstance(e, dict) else repr(e)


def says_more(held, held_guess, handed, guess):
    """Whether a value handed back unchanged brings anything: evidence the answer in force does not have, or a guess where
    it has neither. Another source, or a guess beside evidence, is nothing new."""
    return bool({piece(e) for e in handed or []} - {piece(e) for e in held or []}) or bool(guess) and not held and not held_guess


def same_value(q, held, handed):
    try:
        return content(q, held) == content(q, handed)
    except (KeyError, TypeError, AttributeError):
        return False


def rests_on(evidence, guess):
    """Evidence, or the guess where there is none, in words."""
    if evidence:
        return "; ".join("%s: %s, %s%s" % (e["kind"], e["source"], e["date"], ' "%s"' % " ".join(e["quote"].split()) if e.get("quote") else "") for e in evidence)
    return "a guess, to be tested by %s: %s" % (guess["by"], " ".join(guess["test"].split())) if guess else "nothing"


def drop_outdated(data, q, where, old, new):
    """Evidence proposed for a value, or a line, that has since changed goes: it was never about what is there now."""
    def at(answer, line):
        if not answer:
            return None
        return content(q, answer["value"]) if line is None else next((r["cells"] for r in answer["value"] if r["id"] == line), None)

    data["proposals"] = [p for p in data.get("proposals", []) if not (p["field"] == EVIDENCE and p["audience"] == where
                         and p["q"] == q["id"] and at(old, p["line"]) != at(new, p["line"]))]


def named(track, data, audience, what, seen=None):
    """The proposals a name stands for: one by its number (p3), a step's, a question's or a line's. With seen, only those
    up to that number: what came later was not read."""
    known, waiting = questions(track), waiting_for_owner(data, audience)
    if re.fullmatch(r"p\d+", what):
        items = [p for p in waiting if p["id"] == int(what[1:])]
        if not items:
            raise Refused("nothing waits as %s" % what)
        return items
    qid, _, line = what.partition("#")
    if qid in known:
        items = [p for p in waiting if p["q"] == qid and (not line or p["line"] == line)]
    else:
        step_of(track, what)
        items = [p for p in waiting if known[p["q"]]["step"] == what]
    return [p for p in items if seen is None or p["id"] <= seen]


def decline(data, p, by, reason, today):
    entry = {"audience": p["audience"], "q": p["q"], "line": p["line"], "field": p["field"], "value": p["value"], "from": p["by"],
             "by": by, "reason": reason, "when": today.isoformat(), "guess": p.get("guess")}
    data["declined"] = [d for d in data.get("declined", []) if place_of(d) != place_of(entry) or d["value"] != entry["value"]
                        or d.get("guess") != entry["guess"]] + [entry]


def do_reject(track, data, audience, what, name, today, reason=None, seen=None):
    if not is_owner(data, name):
        raise Refused("only %s says no to a proposal" % data["owner"])
    items = named(track, data, audience, what, seen)
    if not items:
        raise Refused("nothing waits for %s" % what)
    for p in items:
        decline(data, p, name, reason or "", today)
    data["proposals"] = [p for p in data["proposals"] if not any(p is gone for gone in items)]


def in_words(value):
    """The whole of a value on one line: nobody confirms what is cut off."""
    if value is None:
        return "nothing"
    if is_money(value):
        return money_text(value)
    if isinstance(value, dict):
        return "; ".join(in_words(v) for v in value.values())
    if isinstance(value, list):
        return " | ".join(in_words(v["cells"] if isinstance(v, dict) and "cells" in v else v) for v in value) or "an empty list"
    return " ".join(value.split()) if isinstance(value, str) else json.dumps(value, ensure_ascii=False)


def change_in_words(track, data, p):
    """(what, old value, new value) of one proposal, against what is in force."""
    q = questions(track)[p["q"]]
    box = data if p["audience"] is None else data["audiences"][p["audience"]]
    a = box["answers"].get(p["q"])
    what, old, new = q["ask"].rstrip("?"), a["value"] if a else None, p["value"]
    if p["field"] == EVIDENCE:
        held, guess = a or {}, (a or {}).get("guess")
        if p["line"] is not None:
            row = next((r for r in old or [] if r["id"] == p["line"]), {"cells": {}})
            held, guess = row, None
            what = "%s, %s" % (what, next((in_words(row["cells"][c["id"]]) for c in q["columns"] if c["type"] == "text" and c["id"] in row["cells"]), "line " + p["line"]))
        before = held.get("evidence") or []
        kept = {piece(e) for e in new or []}
        lost = [e for e in before if piece(e) not in kept]
        return what + ", evidence", rests_on(before, guess), rests_on(new, p.get("guess")) + ("; lost: " + rests_on(lost, None) if lost else "")
    if p["line"] is not None:
        row = next((r for r in old or [] if r["id"] == p["line"]), None)
        cells = row["cells"] if row else (new or {}) if p["field"] is None else {}
        what = "%s, %s" % (what, next((in_words(cells[c["id"]]) for c in q["columns"] if c["type"] == "text" and c["id"] in cells), "line " + p["line"]))
        if p["field"] is None:
            old = row["cells"] if row else None
        else:
            what += ", " + next(c["name"] for c in q["columns"] if c["id"] == p["field"]).lower()
            old = row["cells"].get(p["field"]) if row else None
    said = "removed" if p["line"] is not None and p["field"] is None and new is None else in_words(new)
    if p["line"] is not None and a and p.get("evidence"):
        # the line's change brings evidence that replaces the whole answer's: said with it
        before, kept = a["evidence"], {piece(e) for e in p["evidence"]}
        if {piece(e) for e in before} != kept:
            lost = [e for e in before if piece(e) not in kept]
            said += "; evidence: %s -> %s%s" % (rests_on(before, a["guess"]), rests_on(p["evidence"], None), "; lost: " + rests_on(lost, None) if lost else "")
    return what, in_words(old), said


def typed(data, audience, file, words):
    """A command the owner can paste, with their name still to be written."""
    import records
    tail = "" if os.path.basename(str(file)) == "answers.json" else " --file " + shlex.quote(str(file))
    # with several audiences every command names one; the business's proposals are reached through any
    if len(data["audiences"]) > 1:
        tail += " --audience " + shlex.quote(audience or sorted(data["audiences"])[0])
    return '%s %s --by "your name"%s' % (records.how(), words, tail)


def waiting_lines(track, data, items, file):
    """One line for each proposal, with its yes and its no, and one for each step to take all that is shown."""
    out, steps = [], {}
    for p in items:
        what, old, new = change_in_words(track, data, p)
        out.append("  p%d %s: %s -> %s (%s, %s%s). Yes: %s  No: %s" % (p["id"], what, old, new, p["by"], p["when"], ", out of date" if p.get("out_of_date") else "",
                   typed(data, p["audience"], file, "confirm p%d" % p["id"]), typed(data, p["audience"], file, "reject p%d" % p["id"])))
        if not p.get("out_of_date"):
            key = questions(track)[p["q"]]["step"], p["audience"]
            steps[key] = max(p["id"], steps.get(key, 0))
    pairs = competing([p for p in items if not p.get("out_of_date")])
    for pair in pairs:
        # no yes to the whole step while two in it compete
        steps.pop((questions(track)[pair[0]["q"]]["step"], pair[0]["audience"]), None)
    out += ["  p%d and p%d are for one place: take one of them first." % (p["id"], other["id"]) for p, other in pairs]
    out += ["  All of %s as shown: %s" % (step, typed(data, audience, file, "confirm %s --seen %d" % (step, last))) for (step, audience), last in steps.items()]
    return out


def refusals(data):
    """What the owner said no to. An earlier version also wrote here what lost to another proposal, which is no such no."""
    return [d for d in data.get("declined", []) if d["reason"] != "the other one was taken"]


def declined_lines(track, data, today, days=7):
    """What the owner said no to lately, so that it is not proposed again."""
    out = []
    for d in refusals(data):
        if (today - as_date(d["when"], d["q"])).days <= days:
            what, old, new = change_in_words(track, data, d)
            if old != new:
                out.append("  %s: %s (from %s; no by %s%s)" % (what, new, d["from"], d["by"], ": " + d["reason"] if d["reason"] else ""))
    return ["Said no, do not propose again:"] + out if out else []


def preview(data, track=None):
    """A copy with every proposal taken: what the owner would confirm. Nothing counts, quotes, limits or is handed out from it."""
    held = json.loads(json.dumps(data))
    apply(held, held.get("proposals", []), track)
    return held


def view(data, audience, track=None, proposed=False, by=None):
    """One audience's picture: the business's answers and the audience's own, as they are in force. The answers are the
    same objects, not copies. With proposed, the name of a step: a copy that shows what waits for the owner in that step
    as if taken, since a yes to it takes that and nothing of an earlier step. Where two compete, neither is shown. With by,
    a run's own proposals go before anybody else's for the same place."""
    pending = sorted({p["q"] for p in waiting_for_owner(data, audience)})
    rivals = competing([p for p in waiting_for_owner(data, audience) if not p.get("out_of_date")])
    if proposed and pending:
        known = questions(track)
        taken = [p for p in waiting_for_owner(data, audience) if not p.get("out_of_date") and known[p["q"]]["step"] == proposed]
        own = [p for p in taken if p["by"] == by]
        taken = [p for p in taken if p["by"] == by or not any(competes(p, mine) for mine in own)]
        out = [p for pair in competing(taken) for p in pair]
        data = preview(dict(data, proposals=[p for p in taken if p not in out]), track)
    own = data["audiences"][audience]
    merged = {k: dict(data.get(k, {}), **own.get(k, {})) for k in ("answers", "confirmations", "confirmed_once", "reopened", "waived")}
    merged["answers"]["@audience"] = {"value": audience}
    if track:
        merged["answers"]["@records"] = {"value": record_rows(track, own["records"]), "evidence": []}
        merged["answers"]["@business_records"] = {"value": record_rows(track, business_records(data)), "evidence": []}
        merged["forgotten"] = forgotten(track, data)[1]
    return dict(merged, rivals=rivals, pending=pending, path=own["path"], owner=data["owner"], created=data["created"], audience=audience)


def standing(data, audience, track, step):
    """What a step is judged on: what is in force once the owner has confirmed it, and before that what is proposed."""
    seen = view(data, audience, track)
    return seen if step in seen["confirmations"] else view(data, audience, track, proposed=step)


def keeper(data, audience, business):
    return data if business else data["audiences"][audience]


NOT_NAMED = "not named"


def reserved(name):
    """Whether a name is the words the program writes for somebody unnamed."""
    return name_key(name) == NOT_NAMED


def is_owner(data, name):
    """Whoever is not identified is never the owner, whatever the owner is written as."""
    return name == data["owner"] and not reserved(name)


def local_file():
    """Who types on this computer. It is this computer's alone: no part of the business's records or the release."""
    return Path(os.environ.get("TRACK_LOCAL") or Path.home() / ".config" / "business-os-track" / "typing.json")


def typists():
    try:
        held = json.loads(local_file().read_text(encoding="utf-8"))
    except (OSError, ValueError):
        return {}
    return held if isinstance(held, dict) else {}


def at_terminal():
    """A person is typing: what is read and what is written are both a real terminal. An agent's command has none."""
    try:
        return sys.stdin.isatty() and sys.stdout.isatty()
    except (AttributeError, ValueError, OSError):
        return False


def typing(file):
    """The name given once with  track.py me , for the folder of this answers file, when a person is typing:
    (name, None), or (None, why a saved name was not taken), or (None, None) where no name is saved."""
    saved = typists().get(os.path.realpath(Path(file).parent))
    if not saved:
        return None, None
    marker = next((k for k in sorted(os.environ) if k == "CLAUDECODE" or k.startswith("CODEX_")), None)
    if marker:
        return None, "The saved name %s was not taken: %s is set, so an agent is at work here. Add --by with your own name." % (saved, marker)
    if not at_terminal():
        return None, "The saved name %s was not taken: nobody is typing at a terminal. Add --by with your own name." % saved
    return saved, None


def cmd_me(args):
    name = args.name.strip()
    if not name or name == NOT_NAMED:
        raise Refused('say your name: python3 -I TRACK/track.py me "Name"')
    held = typists()
    held[os.path.realpath(Path(args.file).parent)] = name
    local_file().parent.mkdir(parents=True, exist_ok=True)
    local_file().write_text(json.dumps(held, indent=1) + "\n", encoding="utf-8")
    return {"typing": name}, "%s types on this computer, for the business in this folder. An agent still gives its own name with --by." % name


def cmd_owner(args):
    """The owner's name, where the file has the words for somebody unnamed in its place. A person types it: an agent
    would be making itself, or somebody, the owner."""
    name = args.name.strip()
    if not name or reserved(name):
        raise Refused('say your name: python3 -I TRACK/track.py owner "Your Name"')
    with changing(args.file) as (track, data):
        if not reserved(data["owner"]):
            raise Refused("the owner is %s, and this changes only an owner written as \"%s\"" % (data["owner"], NOT_NAMED))
        if any(k == "CLAUDECODE" or k.startswith("CODEX_") for k in os.environ) or not at_terminal():
            raise Refused("a person types this at a terminal, not an agent")
        was = data["owner"]
        data["owner"] = name
        if data["sheet"] and data["sheet"]["approved_by"] == was:
            data["sheet"]["approved_by"] = name
        for box in [data] + list(data["audiences"].values()):
            for held in list(box["confirmations"].values()) + list(box["waived"].values()):
                if held["by"] == was:
                    held["by"] = name
            for a in box["answers"].values():
                for item in [a] + [r for r in a["value"] if isinstance(r, dict) and "cells" in r] if isinstance(a["value"], list) else [a]:
                    if (item.get("confirmed_by") or {}).get("name") == was:
                        item["confirmed_by"]["name"] = name
                    for key, who in (("given_by", "name"), ("wrote", "by"), ("added", "by")):
                        if item.get(key, {}).get("role") == "owner":
                            item[key][who] = name
    return {"owner": name}, "The owner is now %s." % name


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
        if status == "confirmed" and not item.get("wrote") and (not by or (by != data["owner"] and ("agent" not in q["confirm"] or by == a["given_by"]["name"]))):
            raise Refused("%s: only %s confirms this" % (qid, data["owner"]))
    as_date(a["date"], qid)
    if a["guess"]:
        as_date(a["guess"]["by"], qid)
    role, name = a["given_by"]["role"], a["given_by"]["name"]
    # `who` says who is expected to propose it; the owner may give or change any answer. Somebody not named may only
    # propose: nothing of theirs stands until the owner confirms it
    if role != "owner" and role not in q["who"] and not (role == "agent" and name == NOT_NAMED):
        raise Refused("%s: %s cannot answer this; it is for %s" % (qid, role, " or ".join(q["who"])))
    if role == "owner" and name != data["owner"]:
        raise Refused("%s: the owner is %s, not %s" % (qid, data["owner"], name))


# said with anything a newer version may have written that this one cannot read
NEWER = "If a newer version of the growth track wrote this file, use that version."


def check_answers(track, data):
    portable(data, "answers")
    try:
        shape(data, schema("answers"), "answers")
    except Refused as error:
        newer = "unknown field" in str(error) or isinstance(data, dict) and type(data.get("format")) is int and data["format"] > 5
        raise Refused("%s. %s" % (error, NEWER)) if newer else error
    if data["track"] != {"id": track["id"], "version": track["track_version"]}:
        raise Refused("answers were written for track %s and this is %s %s: migrate them first. %s"
                      % (" ".join(data["track"].values()), track["id"], track["track_version"], NEWER))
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
    if data.get("proposals"):
        for p in data["proposals"]:
            if p["q"] not in known or p["audience"] is not None and p["audience"] not in data["audiences"]:
                raise Refused("a proposal names an unknown question or audience")
        for audience, box in containers(preview(data)):
            for qid, a in box["answers"].items():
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
    """What a waiver covers: each answer as it is, a table's lines told apart by id whatever order they are in."""
    def whole(a):
        value = a["value"]
        if isinstance(value, list) and all(isinstance(r, dict) and "id" in r for r in value):
            a = dict(a, value=sorted(value, key=lambda r: r["id"]))
        return value_hash(a)

    return {q: whole(seen["answers"][q]) if q in seen["answers"] else "" for q in ids}


def still_covered(seen, waiver):
    """A waiver lasts as long as what it covered stays as it was. One written by 6.2.0 holds the lines in their order."""
    now = hashes(seen, waiver["covered"])
    return all(h in (now[q], value_hash(seen["answers"][q]) if q in seen["answers"] else "") for q, h in waiver["covered"].items())


FINE = ("passed", "waived", "notice")


def mark_now(track, answers, key):
    """Both fingerprints of what a mark is about, as it is now, or None where it is gone. A key is a question, or
    question#line. The first is the whole line, as 6.2.0 wrote it; the second is its own words. A line with no words
    the owner decides on, on a list that is all progress, carries no mark: None."""
    known = questions(track)
    qid, _, line = key.partition("#")
    if qid not in known or qid not in answers:
        return None
    value = answers[qid]["value"]
    if not line:
        return (decision_hashes(known[qid], value)[qid],) * 2
    row = next((r for r in value if r["id"] == line), None)
    words = row and decision_hashes(known[qid], [row]).get(key)
    return (sha(canonical(row["cells"])), words) if words else None


def unconfirm_written(track, data):
    """6.2.0 could leave "confirmed" on a line somebody had since written in. It is read as written, not confirmed; that it
    had a yes, and the approval of its kind of person, are kept."""
    known = questions(track)
    for _, box in containers(data):
        for qid, a in box["answers"].items():
            rows = a["value"] if known[qid]["type"] == "table" else []
            over = [r for r in rows if r.get("status") == "confirmed" and r.get("wrote") and not r.get("confirmed_by")]
            kind = known[qid].get("approved_kind")
            if over and kind:
                a["approved_kinds"] = sorted(k for k in approved_of(kind, a) if k)
            for row in over:
                del row["status"]
                row["wrote"]["over_yes"] = True
                if row.get("added", {}).get("approved") is False:
                    row["added"]["approved"] = True


def mark_unsigned(track, data):
    """Up to 6.2.0 an agent's line could stay without saying who added it, and would be taken for the owner's. On a list
    an agent gave, a line that nobody confirmed, and the owner did not write, is marked as the agent's."""
    known = questions(track)
    for _, box in containers(data):
        for qid, a in box["answers"].items():
            if known[qid].get("approved_kind") and a["given_by"]["role"] == "agent":
                for row in a["value"]:
                    wrote = row.get("wrote", {})
                    if row.get("status") != "confirmed" and "added" not in row and wrote.get("role") != "owner" and not wrote.get("over_yes"):
                        row["added"] = {"by": wrote.get("by") or a["given_by"]["name"], "role": "agent", "approved": False}


def as_read(track, data):
    """A file in the form this version holds it, whichever version wrote it."""
    unconfirm_written(track, data)
    mark_unsigned(track, data)
    drop_marks(track, data)
    clear_forgotten(track, data)
    import records
    records.clear_old_words(track, data)


def drop_marks(track, data):
    """A mark goes when what it is on changes its own words or is gone, and only then. A 6.2.0 mark, which holds the
    whole line, is moved to the line's words, so that progress does not lose it."""
    for audience in data["audiences"]:
        seen = view(data, audience, track)
        for record in seen["confirmations"].values():
            for key, mark in list(record.get("stale", {}).items()):
                now = mark_now(track, seen["answers"], key)
                if not now or mark["was"] not in now:
                    del record["stale"][key]
                else:
                    mark["was"] = now[1]
            if not record.get("stale", True):
                del record["stale"]


def in_force_now(answers, places):
    """What is held now at the place a mark waited on: a value its own place holds again is not a replaced one. A mark
    that waited on two places does not say which a value came from, so none counts as back."""
    if len(places) != 1:
        return []
    held = []
    for place in places:
        qid, _, rest = place.partition("#")
        line, _, column = rest.partition("#")
        value = answers.get(qid, {}).get("value")
        if not line:
            held.append(value)
        else:
            held += [r["cells"].get(column) for r in value or [] if r["id"] == line]
    return held


def still_holds(track, qid, mark, cells, now):
    """The cells of a line that still hold what its mark says was replaced, found as they were when it was marked; a
    cell that names another line holds it while it still points there."""
    links = {r["column"] for s in track["steps"] for r in s["rules"] if r["kind"] == "refers" and r["q"] == qid}
    links &= set(mark.get("carried_in", []))
    replaced = [v for v in mark["replaced"] if v not in now]
    return sorted(c for c, cell in cells.items() if any(says(cell, v) or c in links and cell == v for v in replaced))


def cells_taken(track, data, where, qid, old):
    """A line that was written, by the owner or by a yes, is released by what it now says, whichever cells were touched:
    its mark stays while a cell holds what was replaced, and where the mark does not say what that was (6.2.0)."""
    known, key = questions(track), "%s#%s" % (qid, old["id"])
    # cells that only name another line by its id hold none of what was replaced there: new words for the line answer them
    links = {r["column"] for s in track["steps"] for r in s["rules"] if r["kind"] == "refers" and r["q"] == qid and r["to"].get("column") == "id"}
    words = decision_hashes(known[qid], [old]).get(key)
    for name in data["audiences"] if where is None else [where]:
        seen = view(data, name, track)
        row = next((r for r in seen["answers"].get(qid, {}).get("value", []) if r["id"] == old["id"]), None)
        for record in seen["confirmations"].values():
            mark, now = record.get("stale", {}).get(key), mark_now(track, seen["answers"], key)
            if not mark or not now or mark["was"] not in (sha(canonical(old["cells"])), words):
                continue
            left = still_holds(track, qid, mark, row["cells"], in_force_now(seen["answers"], mark.get("waited_on", []))) if mark.get("replaced") else []
            reworded = any(c["type"] == "text" and c["id"] not in links and old["cells"].get(c["id"]) != row["cells"].get(c["id"])
                           for c in known[qid]["columns"])
            # a line left holding only another line's id is answered by new words
            if left and reworded and set(left) <= links:
                continue
            if left or not mark.get("replaced"):
                mark["was"] = now[1]
                if left:
                    mark["carried_in"] = left


def marks_follow(track, data, items, held):
    """What a yes to proposed changes of lines means for the marks on them."""
    for where, qid, line in {(p["audience"], p["q"], p["line"]) for p in items if p["line"] is not None and p["field"] != EVIDENCE}:
        old = next((r for r in (held[where, qid] or {"value": []})["value"] if r["id"] == line), None)
        if old:
            cells_taken(track, data, where, qid, old)


def owner_keeps(track, data, audience, key, stamp):
    """The owner's yes to what waits because an earlier value changed, exactly as it stands. An audience's own answer is
    kept for that audience only. A business-wide one is kept in another audience too, where everything it waited on
    there is the business's, and so was the same value."""
    known = questions(track)
    q = known[key.partition("#")[0]]
    step = step_of(track, q["step"])
    for name in data["audiences"] if q["scope"] == "business" else [audience]:
        record = keeper(data, name, of_business(step))["confirmations"].get(step["id"], {})
        mark = record.get("stale", {}).get(key)
        if not mark or mark.get("kept_by"):
            continue
        now = mark_now(track, view(data, name, track)["answers"], key)
        if not now or mark["was"] not in now:
            continue
        waited = mark.get("waited_on", [])
        if name == audience or waited and all(known[p.partition("#")[0]]["scope"] == "business" for p in waited):
            mark.update(kept_by=dict(stamp), was=now[1])
            record["used"][key] = now[1]


def sort_out(track, seen, today, counted=None):
    """A fault holds only the thing it is in. The answers with every line at fault left out, and what was left out.
    A rule or question says which it is with "fault": a "line" rule holds nothing but the lines it names, a "step"
    rule holds its step. This is the one place where lines are left out. counted is the step the owner is being asked to
    confirm: its yes approves the kinds of people shown, so they count for its own rules."""
    answers, aside = dict(seen["answers"]), []

    def leave(q, bad, step, rule, say):
        a = answers[q["id"]]
        for row in a["value"]:
            # a forgotten person's line is left out like any other at fault, and named to nobody
            if row["id"] in bad and (q["id"], row["id"]) not in seen.get("forgotten", ()):
                named = next((str(row["cells"][c["id"]]) for c in q["columns"] if c["type"] in ("text", "choice") and row["cells"].get(c["id"])), row["id"])
                aside.append({"step": step["id"], "rule": rule, "q": q["id"], "line": row["id"], "name": named, "say": say,
                              "needs": [c["name"] for c in q["columns"] if c["id"] in bad[row["id"]]]})
        answers[q["id"]] = dict(a, value=[row for row in a["value"] if row["id"] not in bad])

    known = questions(track)
    for step in track["steps"]:
        marks = seen["confirmations"].get(step["id"], {}).get("stale", {})
        for key, mark in sorted(marks.items()):
            qid, _, line = key.partition("#")
            # a mark on a single answer leaves nothing out: its step asks
            row = line and next((r for r in answers.get(qid, {}).get("value", []) if r["id"] == line), None)
            if row and not mark.get("kept_by") and mark["was"] in (mark_now(track, answers, key) or ()):
                leave(known[qid], {line: []}, step, "stale:" + qid, mark["why"])
        # somebody an agent added is contacted only inside the kinds of people the owner has confirmed
        for q in step["questions"]:
            column, a = q.get("approved_kind"), answers.get(q["id"])
            if column and a and step["id"] != counted:
                # a kind approved since counts at once; "added" only records how it stood when the line went in
                approved = approved_of(column, seen["answers"][q["id"]])
                # somebody else's line counts only while its kind is approved; "added.approved" is history and decides nothing
                bad = {r["id"]: [column] for r in a["value"]
                       if r.get("added", {}).get("role", "owner") != "owner" and r["cells"].get(column) not in approved}
                if bad:
                    leave(q, bad, step, "kind:" + q["id"], "Nobody of this kind has been approved yet: confirm %s to write to them." % step["id"])
        for rule in step["rules"]:
            if rule.get("fault") != "line" or rule["q"] not in answers or rule["q"] not in known or not applies(rule, seen["path"]):
                continue
            waiver = seen["waived"].get(rule["id"])
            if waiver and still_covered(seen, waiver):
                continue
            bad = faulty(rule, dict(answers, **{rule["to"]["q"]: seen["answers"][rule["to"]["q"]]}) if rule.get("reads") == "all" and rule["to"]["q"] in answers else answers)
            if bad:
                leave(known[rule["q"]], bad, step, rule["id"], rule["say"])
    return answers, aside


def notices(track, data, names, today):
    """What is left out or short and holds nothing else up: each line by name, and each rule that names no line."""
    out = []
    for name in names:
        for step in track["steps"]:
            seen = standing(data, name, track, step["id"])
            aside = sort_out(track, seen, today)[1]
            told = {c["rule"] for c in check_step(track, seen, step["id"], today) if c["outcome"] == "notice"}
            lines = [x for x in aside if x["step"] == step["id"]]
            found = list(lines)
            for rule in step["rules"]:
                over = over_with_left(seen, rule, aside, today)
                if over:
                    found.append({"step": step["id"], "rule": rule["id"], "say": over})
                held = seen["answers"].get(in_range(rule)["q"])
                if rule["id"] not in told or not held or not held["value"] or any(x["rule"] == rule["id"] for x in lines):
                    continue
                item = {"step": step["id"], "rule": rule["id"], "say": rule["say"]}
                if "notice" in rule:
                    gap = short_by(rule, sort_out(track, seen, today, None if step["id"] in seen["confirmations"] else step["id"])[0])
                    item.update(short_by=gap, say=rule["notice"] + (" " + (money_text(gap) if isinstance(gap, dict) else str(gap)) if gap is not None else ": it cannot be added up"))
                found.append(item)
            out += [item for item in found if item not in out]
    return out


def over_with_left(seen, rule, aside, today):
    """A total that holds over the usable lines and not with the lines left out: words for a notice, which holds nothing."""
    left = [x for x in aside if x["q"] == rule["q"]]
    if rule["kind"] != "sum_max" or "max_q" not in rule or rule.get("reads") == "all" or not left or rule["q"] not in seen["answers"]:
        return None
    ids = {x["line"] for x in left}
    answer = seen["answers"][rule["q"]]
    usable = dict(seen["answers"], **{rule["q"]: dict(answer, value=[r for r in answer["value"] if r["id"] not in ids])})
    why, total, limit = added_up(rule, seen["answers"])
    if why or total <= limit or decide(rule, usable, today)[0] != "passed":
        return None
    counted = {r["id"] for r in answer["value"] if rule["column"] in r["cells"]}
    names = " and ".join(dict.fromkeys(x["name"] for x in left if x["line"] in counted))
    bound = seen["answers"][rule["max_q"]]["value"]
    said = lambda n: money_text({"amount": int(n), "currency": bound["currency"]}) if isinstance(bound, dict) else str(n)
    return "With %s the %ss come to %s, over your total of %s." % (names, rule["column"], said(total), said(limit))


def notice_text(item):
    if "line" not in item:
        return "  %s: %s" % (item["step"], item["say"].rstrip("."))
    return "  %s: %s is left out. %s%s" % (item["step"], item["name"], item["say"], " (needs: %s)" % ", ".join(item["needs"]) if item["needs"] else "")


def passes_without_forgotten(rule, seen, answers, today):
    """Nobody can put a forgotten person's line right, so a rule that only it fails does not fail."""
    theirs = seen.get("forgotten")
    if not theirs:
        return False
    others = {qid: dict(a, value=[r for r in a["value"] if (qid, r["id"]) not in theirs]) if any(q == qid for q, _ in theirs) else a
              for qid, a in answers.items()}
    return decide(rule, others, today)[0] == "passed"


def check_step(track, seen, name, today, yes=False):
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
        if outcome == "failed" and q.get("fault") == "line":
            outcome = "notice"
        checks.append({"rule": "answered:" + q["id"], "outcome": outcome, "why": why})
    usable = sort_out(track, seen, today, name if yes or name not in seen["confirmations"] else None)[0]
    for rule in step["rules"]:
        if applies(rule, path):
            # a line that is left out counts for nothing and cannot be used; it can still forbid
            read = answers
            if rule["kind"] in ("at_least", "sum_min", "sum_max") and rule.get("reads") != "all":
                read = usable
            elif rule["kind"] == "refers" and rule.get("reads") != "all" and rule["to"]["q"] in usable:
                read = dict(answers, **{rule["to"]["q"]: usable[rule["to"]["q"]]})
            outcome, reason = decide(rule, read, today)
            known = rule["kind"] in KINDS
            if not known:
                outcome, reason = "not_run", "unknown kind of rule: %s" % rule["kind"]
            if outcome == "not_run" and rule.get("holds") and known:
                outcome, reason = "passed", None
            if outcome == "failed" and known and passes_without_forgotten(rule, seen, read, today):
                outcome, reason = "passed", None
            if outcome != "passed" and rule.get("fault") == "line" and known:
                outcome = "notice"
            checks.append({"rule": rule["id"], "outcome": outcome, "why": rule["say"] + (" (%s)" % reason if reason else "")})
    for check in checks:
        waiver = seen["waived"].get(check["rule"])
        # a waiver lasts as long as what it covered stays as it was
        if waiver and check["outcome"] != "passed" and still_covered(seen, waiver):
            check.update(outcome="waived", why="waived by the owner, %s on %s: %s" % (waiver["by"], waiver["date"], waiver["reason"]))
    return checks


def used_by(track, seen, step):
    """What a confirmation of this step stands on: what the owner decides on in each answer, and for a table in each
    line that is not at fault, keyed question#line."""
    known, steps = questions(track), chain(track, step["id"])
    usable, out = sort_out(track, seen, None)[0], {}
    for q in sorted(usable):
        if q in known and known[q]["step"] in steps and not known[q].get("progress") and (not of_business(step) or known[q]["scope"] == "business"):
            out.update(decision_hashes(known[q], usable[q]["value"]))
    return out


def decision_hashes(q, value):
    held = decided(q, value)
    if q["type"] == "table" and isinstance(held, list):
        return {"%s#%s" % (q["id"], row["id"]): sha(canonical(row["cells"])) for row in held}
    return {q["id"]: value_hash({"value": held})}


def moved(track, seen, step, record):
    """The questions whose decisions are no longer what was confirmed. A line added to an earlier step changes nothing here:
    the owner confirms it there."""
    known, now, out = questions(track), used_by(track, seen, step), set()
    for key, h in now.items():
        q, line = key.partition("#")[0], "#" in key
        if record.get(key) != h and not (line and key not in record and known[q]["step"] != step["id"]):
            out.add(q)
    out.update(key.partition("#")[0] for key in record if "#" in key and key not in now and key.partition("#")[0] in seen["answers"])
    return sorted(out)


def step_state(track, seen, step, today, done, draft=None):
    name = step["id"]
    record = seen["confirmations"].get(name)
    # a step the owner has not confirmed yet is judged on what is proposed for it
    if not record and draft:
        seen = draft(name)
    path, answers = seen["path"], seen["answers"]
    mine = [q for q in step["questions"] if applies(q, path)]
    held = [answers[q["id"]] for q in mine if q["id"] in answers]
    checks = check_step(track, seen, name, today)
    wrong = [c for c in checks if c["outcome"] not in FINE]
    waived = [c["rule"] for c in checks if c["outcome"] == "waived"]
    missing = [q for q in mine if q["required"] and q["id"] not in answers and "answered:" + q["id"] not in waived]
    ready = [q for q in missing if all(n in answers or n not in [m["id"] for m in missing] for n in q["needs"])]
    question = (ready or missing or [None])[0]
    open_needs = [n for n in step["needs"] if n not in done]
    changed = record and moved(track, seen, step, record["used"])
    rivals = [pair for pair in seen["rivals"] if pair[0]["q"] in {q["id"] for q in mine}]
    waits = [q["id"] for q in mine if q["id"] in seen["pending"]] if record else []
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
    elif rivals:
        state, why = "in_work", two_for_one(rivals, seen["owner"])
    elif not held and not waived:
        state, why = "empty", "no answers yet"
    elif wrong:
        state, why = "in_work", wrong[0]["why"]
    else:
        state, why = "ready_for_owner", "every check passes; %s confirms" % seen["owner"]
    if rivals and (record or open_needs):
        why += "; " + two_for_one(rivals, seen["owner"])
    if waits:
        why += "; a change to %s waits for %s, and what was confirmed goes on" % (", ".join(waits), seen["owner"])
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
    if rivals and not record and state == "in_work":
        # nothing to ask anybody: the owner takes one
        ask, waiting_for = None, "owner"
    return {"step": name, "state": state, "why": why, "since": since, "waiting_for": waiting_for, "waived": waived, "next_question": ask,
            "needs_open": open_needs, "waits_for_owner": waits}


def walk(track, seen, today, stop=None, also=(), draft=None):
    done, out = [], []
    for step in track["steps"]:
        if step["id"] == stop:
            break
        # the business's own step opens once any one audience is far enough
        row = step_state(track, seen, step, today, done + list(also) if of_business(step) else done, draft)
        if row["state"] == "confirmed":
            done.append(step["id"])
        out.append(row)
    return out


def status(track, data, audience, today):
    def both(name):
        seen = view(data, name, track)
        return seen, (lambda step: view(data, name, track, proposed=step)) if seen["pending"] else None

    also = []
    for step in track["steps"]:
        if of_business(step):
            for other in data["audiences"]:
                if other != audience:
                    seen, draft = both(other)
                    also += [r["step"] for r in walk(track, seen, today, step["id"], draft=draft) if r["state"] == "confirmed"]
    seen, draft = both(audience)
    return walk(track, seen, today, also=also, draft=draft)


# ---------------------------------------------------------------- what changes the answers

def say_who(data, q):
    """Somebody not named may do what an agent may do, and no more."""
    return '%s: only %s answers this. Say who you are, once with  python3 -I TRACK/track.py me "Name"  or each time with --by "your name"' % (q["id"], data["owner"])


def lay(q, stored, row):
    """One line written over the stored one, the only way a line is rebuilt: what is held about it stays with it or goes
    as a whole. Who added it and what it was before stay. Its evidence stays while nothing decided on it changes, unless
    the new line brings its own; the owner's yes and who wrote it are kept for keep() to judge."""
    if not stored or not isinstance(row.get("cells"), dict):
        return row
    moving = {c["id"] for c in q["columns"] if c.get("progress")} if q else set()

    def decided_on(line):
        return {k: v for k, v in line["cells"].items() if k not in moving}

    out = dict(row)
    same = decided_on(stored) == decided_on(row)
    if same and stored.get("evidence") and not row.get("evidence"):
        out["evidence"] = stored["evidence"]
    for key in ("wrote", "added", "past"):
        if key in stored:
            out[key] = stored[key]
    if (approved_part(q, stored) == approved_part(q, row)) if q else same:
        out.update({k: stored[k] for k in ("status", "confirmed_by") if k in stored})
    return out


def put(track, data, audience, qid, item, role, name, today, written=False):
    """One answer in. The owner's goes straight into the answers. Anybody else's decision is a proposal that waits for the
    owner; only what is progress goes straight in. With written, it is a record being written down, not a hand-back:
    what already waits for the owner goes on waiting. Returns the numbers of proposals dropped with nothing left to be about."""
    known = questions(track)
    if qid not in known:
        raise Refused("unknown question %s" % qid)
    if role == "owner" and reserved(name):
        raise Refused(say_who(data, known[qid]))
    q = known[qid]
    business = q["scope"] == "business"
    box, where = keeper(data, audience, business), None if business else audience
    old, value = box["answers"].get(qid), item["value"]
    before = {r["id"]: r for r in old["value"]} if old and q["type"] == "table" else {}
    kind = q.get("approved_kind")
    if q["type"] == "table" and isinstance(value, list):
        rows = []
        for row in value:
            if not isinstance(row, dict) or not isinstance(row.get("id"), str):
                raise Refused("%s: every row has an id and cells" % qid)
            row = {k: v for k, v in row.items() if k in ("id", "cells", "evidence")} if set(row) <= {"id", "cells", "evidence", "status", "confirmed_by", "added", "past", "wrote"} else row
            rows.append(lay(q, before.get(row["id"]), row))
        value = rows = hold_forgotten(track, data, q, before, rows, role)
        if role != "owner" and old:
            # the order in force is the owner's: anybody else's rows are taken in it, new lines at the end
            place = {i: n for n, i in enumerate(before)}
            value = sorted(rows, key=lambda r: place.get(r["id"], len(place)))
    new = {"version": old["version"] + 1 if old else 1, "value": value, "status": "proposed", "evidence": item.get("evidence") or [],
           "guess": item.get("guess"), "source": item.get("source") or "said by " + name, "date": today.isoformat(),
           "given_by": {"role": role, "name": name}, "confirmed_by": None}
    if role != "owner" and old and same_value(q, old["value"], value):
        handed_back(data, q, where, old, value, item, role, name, today)
        return
    if name == NOT_NAMED and role == "agent" and "agent" not in q["who"]:
        raise Refused(say_who(data, q))
    check_answer(track, data, q, new)
    if q["type"] == "table":
        value = new["value"] = arranged(track, qid, value)
    if kind:
        added(new["value"], before, approved_of(kind, old), kind, role, name)
        remember(q, new["value"], before, role, name, today)
    waiting = data.setdefault("proposals", [])

    def same_place(p):
        return p["audience"] == where and p["q"] == qid

    if role == "owner":
        # saving a form is not a no to anything: only reject says no
        keep(q, box, old, new, today)
        now = {r["id"]: r["cells"] for r in value} if q["type"] == "table" else {}
        was = {i: r["cells"] for i, r in before.items()}
        for line, cells in now.items():
            if line in was and was[line] != cells:
                cells_taken(track, data, where, qid, before[line])

        def judged(p):
            """Whether the owner's words already hold what is proposed, whether what it was proposed on changed, and
            whether there is nothing left for it to be about."""
            line, field = p["line"], p["field"]
            if line is None:
                changed = not old or content(q, old["value"]) != content(q, value)
                return p["value"] == value, changed, changed and field == EVIDENCE
            if field == EVIDENCE:
                return False, was.get(line) != now.get(line), was.get(line) != now.get(line)
            if field is None:
                return now.get(line) == p["value"], was.get(line) != now.get(line), False
            # a change to a cell of a line that has since gone has nothing left to change
            gone = line in was and line not in now
            return now.get(line, {}).get(field) == p["value"] and not gone, was.get(line, {}).get(field) != now.get(line, {}).get(field), gone

        dropped = []
        for p in [p for p in waiting if same_place(p)]:
            done, changed, moot = judged(p)
            if done or moot:
                waiting.remove(p)
                dropped += [p["id"]] if moot else []
            elif changed:
                p["out_of_date"] = True
        return dropped
    if q.get("progress") and not kind:
        keep(q, box, old, new, today)
        drop_outdated(data, q, where, old, box["answers"].get(qid))
        return

    def withdraw(line, field):
        # what is in force, handed back by the one who proposed otherwise, takes their proposal away
        if written:
            return
        waiting[:] = [p for p in waiting if place_of(p) != (where, qid, line, field) or p["by"] != name]

    def own_line(line, cells):
        """The id a new line is proposed under: its own, if another author's different line already has this one."""
        held = [p for p in waiting if p["audience"] == where and p["q"] == qid and p["field"] is None and p["value"] is not None]
        mine = next((p for p in held if p["by"] == name and line in (p["line"], p.get("asked_as"))), None)
        if mine:
            return mine["line"]
        if not any(p["line"] == line and p["value"] != cells for p in held):
            return line
        taken, number = {p["line"] for p in held} | set(before), 2
        while "%s-%d" % (line, number) in taken:
            number += 1
        return "%s-%d" % (line, number)

    def propose(line, field, proposed, row=None):
        # a newer hand-back replaces only what the same one proposed for the same place
        mine = [p for p in waiting if place_of(p) == (where, qid, line, field) and p["by"] == name]
        if mine and mine[0]["value"] == proposed:
            return
        for p in mine:
            waiting.remove(p)
        data["numbered"] = data.get("numbered", 0) + 1
        entry = {"id": data["numbered"], "audience": where, "q": qid, "line": line, "field": field, "value": proposed, "by": name, "role": role,
                 "when": today.isoformat(), "evidence": new["evidence"], "guess": new["guess"], "source": new["source"]}
        if row and field is None and row["id"] != line:
            entry["asked_as"] = row["id"]
        if row and row.get("evidence"):
            entry["row_evidence"] = row["evidence"]
        waiting.append(entry)

    # an empty list for a table nobody has filled is a decision too
    if q["type"] != "table" or not old and not kind and value == []:
        propose(None, None, value)
        return
    moving = {c["id"] for c in q["columns"] if c.get("progress")}
    decided_columns = {kind, "name"} if kind else {c["id"] for c in q["columns"]} - moving
    direct = []
    for row in value:
        prior = before.get(row["id"])
        if not prior:
            # somebody added to a list of people is progress; a line added to a decision is not
            if kind:
                direct.append(row)
            else:
                propose(own_line(row["id"], row["cells"]), None, row["cells"], row)
            continue
        cells = dict(prior["cells"])
        withdraw(row["id"], None)
        if row["cells"] == cells and says_more(prior.get("evidence"), None, row.get("evidence"), None):
            propose(row["id"], EVIDENCE, row["evidence"])
        for field in sorted(set(cells) | set(row["cells"]) | decided_columns):
            if prior["cells"].get(field) == row["cells"].get(field):
                withdraw(row["id"], field)
                continue
            if field in decided_columns:
                # evidence for the new value goes with it; what the line held already was for the old one
                propose(row["id"], field, row["cells"].get(field), row if says_more(prior.get("evidence"), None, row.get("evidence"), None) else None)
            else:
                cells.pop(field, None)
                if field in row["cells"]:
                    cells[field] = row["cells"][field]
        direct.append(dict(prior, cells=cells, **({"past": row["past"]} if "past" in row else {})))
    named = {r["id"] for r in value}
    for line, prior in before.items():
        if line not in named and (not kind or prior.get("status") == "confirmed" or prior.get("wrote", {}).get("over_yes")):
            propose(line, None, None)
            direct.append(prior)
    place = {i: n for n, i in enumerate(before)}
    direct = arranged(track, qid, sorted(direct, key=lambda r: place.get(r["id"], len(place))))
    if (old or kind) and (not old or direct != old["value"]):
        keep(q, box, old, dict(new, value=direct), today)
        drop_outdated(data, q, where, old, box["answers"].get(qid))


def remember(q, rows, before, role, name, today):
    """What an amount or a choice on a line was before it was changed, by whom and when."""
    watched = [c["id"] for c in q["columns"] if c["type"] in ("money", "choice") and c["id"] != q["approved_kind"]]
    for row in rows:
        prior = before.get(row["id"])
        if not prior:
            continue
        past = prior.get("past", []) + [{"field": c, "from": prior["cells"].get(c), "to": row["cells"].get(c), "by": name, "role": role, "when": today.isoformat()}
                                       for c in watched if prior["cells"].get(c) != row["cells"].get(c)]
        if past:
            row["past"] = past


def handed_back(data, q, where, old, value, item, role, name, today):
    """A value equal to the one in force, from somebody other than the owner. Nothing in force is touched; what they
    proposed before for this question goes; new evidence, for a line where it hangs on the line and for the answer, is
    proposed."""
    wanted = {}
    for carried in [item] + (value if q["type"] == "table" else []):
        shape(carried.get("evidence") or [], part("evidences"), q["id"])
        for e in carried.get("evidence") or []:
            as_date(e["date"], q["id"])
    if item.get("guess"):
        as_date(item["guess"]["by"], q["id"])
    if says_more(old["evidence"], old["guess"], item.get("evidence"), item.get("guess")):
        wanted[None] = (item.get("evidence") or [], item.get("guess"))
    if q["type"] == "table":
        held = {r["id"]: r for r in old["value"]}
        for row in value:
            if says_more(held[row["id"]].get("evidence"), None, row.get("evidence"), None):
                wanted[row["id"]] = (row["evidence"], None)
    if wanted and name == NOT_NAMED and "agent" not in q["who"]:
        raise Refused(say_who(data, q))
    if wanted and role not in q["who"] and name != NOT_NAMED:
        raise Refused("%s: %s cannot answer this; it is for %s" % (q["id"], role, " or ".join(q["who"])))
    waiting = data.setdefault("proposals", [])

    def stays(p):
        return p["field"] == EVIDENCE and wanted.get(p["line"]) == (p["value"], p["guess"])

    waiting[:] = [p for p in waiting if not (p["audience"] == where and p["q"] == q["id"] and p["by"] == name) or stays(p)]
    for line, (evidence, guess) in wanted.items():
        if any(p["audience"] == where and p["q"] == q["id"] and p["by"] == name and p["line"] == line for p in waiting):
            continue
        entry = {"audience": where, "q": q["id"], "line": line, "field": EVIDENCE, "value": evidence, "by": name, "role": role,
                 "when": today.isoformat(), "evidence": evidence, "guess": guess, "source": item.get("source") or "said by " + name}
        data["numbered"] = data.get("numbered", 0) + 1
        waiting.append(dict({"id": data["numbered"]}, **entry))


def approved_of(kind, answer):
    """The kinds of people the owner has said yes to. Kept on the answer, so that no later write to a line takes it away."""
    rows = answer["value"] if answer else []
    return set((answer or {}).get("approved_kinds", [])) | {r["cells"].get(kind) for r in rows if r.get("status") == "confirmed"}


def added(rows, before, approved, kind, role, name):
    """Who put each line of a list of people there, and whether that kind of person was approved at that moment."""
    # a kind is approved by confirming the list, never by adding one person of it
    for row in rows:
        prior = before.get(row["id"])
        if role == "owner" and (not prior or prior["cells"] != row["cells"]):
            row["added"] = {"by": name, "role": role, "approved": True}
        elif prior:
            if "added" in prior:
                row["added"] = prior["added"]
        else:
            row["added"] = {"by": name, "role": role, "approved": row["cells"].get(kind) in approved}


def keep(q, box, old, new, today):
    """The answer written into what is in force. Where what was decided is unchanged, who gave and confirmed it stays."""
    writer = new["given_by"]
    if old and writer["role"] != "owner":
        # what belongs to a confirmed answer is the owner's to touch; progress on a table moves its value only
        if old["status"] == "confirmed" and content(q, old["value"]) == content(q, new["value"]):
            return
        if q["type"] == "table" and (old["status"] == "confirmed" or old["evidence"]):
            new.update(evidence=old["evidence"], guess=old["guess"], source=old["source"])
    if q["type"] == "table" and (old or writer["role"] != "owner"):
        # a line added or changed says who wrote it, and nobody has confirmed it as it now stands
        held = {r["id"]: r for r in old["value"]} if old else {}
        for row in new["value"]:
            prior = held.get(row["id"])
            if not prior or prior["cells"] != row["cells"]:
                over = prior and (prior.get("status") == "confirmed" or prior.get("wrote", {}).get("over_yes"))
                row.pop("status", None)
                row.pop("confirmed_by", None)
                row["wrote"] = dict({"by": writer["name"], "role": writer["role"], "date": today.isoformat()}, **({"over_yes": True} if over else {}))
                if over and row.get("added", {}).get("approved") is False:
                    row["added"] = dict(row["added"], approved=True)
    if old and q.get("approved_kind"):
        kinds = approved_of(q["approved_kind"], old)
        if writer["role"] == "owner":
            # the owner takes a kind away by taking its people off the list
            # a line added without approval does not hold a kind up
            kinds &= {r["cells"].get(q["approved_kind"]) for r in new["value"]
                      if r.get("status") == "confirmed" or r.get("added", {}).get("approved") is not False}
        if kinds:
            new["approved_kinds"] = sorted(k for k in kinds if k)
    if "tell" in q and old:
        before = {r["id"]: r["cells"] for r in old["value"]}
        text = next(c["id"] for c in q["columns"] if c["type"] == "text")
        new["moved"] = [str(r["cells"].get(text, r["id"])) for r in new["value"] if before.get(r["id"]) != r["cells"]]
    if old and (value_hash(old) == value_hash(new) or q["type"] == "table" and content(q, old["value"]) == content(q, new["value"])):
        new.update(status=old["status"], confirmed_by=old["confirmed_by"], given_by=old["given_by"])
        if "moved" in old:
            new.update(moved=old["moved"], date=old["date"])
    elif old and (not q.get("progress") and decided(q, old["value"]) == decided(q, new["value"])
                  or q["type"] == "table" and q.get("progress") and old["status"] == "confirmed"):
        # a list that is progress stays confirmed whoever adds to it: what the owner decided in it holds, and each line
        # says whose it is. A single value that changed is whoever gave it
        new.update(status=old["status"], confirmed_by=old["confirmed_by"], given_by=old["given_by"])
    box["answers"][q["id"]] = new


def approved_part(q, row):
    """What of a line the owner's confirmation stands on."""
    if "approved_kind" in q:
        return row["cells"].get(q["approved_kind"])
    moving = {c["id"] for c in q["columns"] if c.get("progress")}
    return {k: v for k, v in row["cells"].items() if k not in moving}


def dropped_line(numbers):
    return ["Dropped, as what they were about has changed or gone: %s." % ", ".join("p%d" % n for n in sorted(numbers))] if numbers else []


def do_answer(track, data, audience, given, name, role, today):
    """A person's own answers: the owner, or one of the audience in their own words. Agents answer through start and finish.
    What the owner changes in their own name counts at once where the rules pass; returns what changed and what it affects."""
    before, dropped = snapshot(data, audience), []
    given = {qid: dict(item) for qid, item in given.items()}
    renamed = [words for lines in renumber(track, data, audience, given, name, role == "owner").values() for words in lines]
    for qid, item in given.items():
        item["evidence"] = item.get("evidence") or [{"kind": role + "_words", "source": item.get("source") or "said by " + name,
                                                     "date": today.isoformat(), "checked_by": None,
                                                     "quote": item["value"] if isinstance(item["value"], str) else ""}]
        dropped += put(track, data, audience, qid, item, role, name, today) or []
    said = ripple(track, data, audience, before, name, today) if role == "owner" else []
    if role == "owner" and not said:
        after, known = view(data, audience)["answers"], questions(track)
        new = [words for qid in given if qid in before for words in filled(known[qid], before[qid]["value"], after[qid]["value"])]
        said = ["Added: %s." % "; ".join(new)] if new else []
    return said + ["%s." % line for line in renamed] + dropped_line(dropped)


def snapshot(data, audience):
    """The answers in force, to compare with after a change."""
    return json.loads(json.dumps(view(data, audience)["answers"]))


def confirm_step(track, data, audience, what, name, today):
    """The owner's confirmation of a step: every answer and line in it as it stands now."""
    known, step = questions(track), step_of(track, what)
    box = keeper(data, audience, of_business(step))
    seen = view(data, audience, track)
    held = {"name": name, "date": today.isoformat()}
    marks = box["confirmations"].get(what, {}).get("stale", {})
    ids = [q["id"] for q in step["questions"] if q["id"] in seen["answers"] and applies(q, seen["path"])]
    for qid in ids:
        a = box_of(data, audience, known[qid])["answers"][qid]
        a.update(status="confirmed", confirmed_by=dict(held))
        for row in a["value"] if known[qid]["type"] == "table" else []:
            row.update(status="confirmed", confirmed_by=dict(held))
            row.pop("wrote", None)
    box["reopened"].pop(what, None)
    box["confirmations"][what] = {"by": name, "date": today.isoformat(), "used": used_by(track, view(data, audience, track), step)}
    if marks:
        box["confirmations"][what]["stale"] = marks
    box.setdefault("confirmed_once", {}).setdefault(what, today.isoformat())
    return ids


def takes(track, data, audience, record, step, qids, before, written=False):
    """A change carries over only what had the owner's yes right before it, and of a table only the lines it touched.
    With written, it is the owner's own writing in this step's answers: what they touched has their yes. Anything else
    the confirmation did not hold goes on waiting."""
    known, used = questions(track), used_by(track, view(data, audience, track), step)
    answers, held = view(data, audience, track)["answers"], record["used"]
    for qid in qids:
        if known[qid].get("progress"):
            continue
        was = decision_hashes(known[qid], before[qid]["value"]) if qid in before else {}
        now = decision_hashes(known[qid], answers[qid]["value"])
        for key in set(was) | set(now):
            if held.get(key) == was.get(key) or written and was.get(key) != now.get(key):
                if key in used:
                    held[key] = used[key]
                else:
                    held.pop(key, None)


def box_of(data, audience, q):
    return keeper(data, audience, q["scope"] == "business")


def figures(value):
    """How a figure is written in text, or nothing where it cannot be told."""
    if is_money(value):
        places = {"JPY": 0, "KRW": 0, "BHD": 3, "KWD": 3}.get(value["currency"], 2)
        amount = decimal.Decimal(value["amount"]).scaleb(-places)
        whole = amount == amount.to_integral_value()
        forms = ["{:.{}f}".format(amount, places), "{:,.{}f}".format(amount, places)]
        return forms + ([str(int(amount)), "{:,}".format(int(amount))] if whole else [])
    return [str(value)] if type(value) is int and value >= 10 else []


def says(text, value):
    """Whether a text carries this figure or these words."""
    forms = figures(value)
    if forms:
        if text == value:
            return True
        if is_money(value) and not value["amount"]:
            return False
        return isinstance(text, str) and any(re.search(r"(?<![0-9.,])%s(?![0-9]|[.,][0-9])" % re.escape(form), text) for form in forms)
    return isinstance(text, str) and isinstance(value, str) and len(value) >= 8 and value.casefold() in text.casefold()


def shown(value):
    if is_money(value):
        return money_text(value)
    text = value if isinstance(value, str) else json.dumps(value, ensure_ascii=False)
    return text if len(text) <= 60 else text[:57] + "..."


def filled(q, old, new):
    """What was put into a field of a line that had nothing."""
    if q["type"] != "table":
        return []
    held, names = {r["id"]: r["cells"] for r in old}, {c["id"]: c["name"] for c in q["columns"]}
    text = next((c["id"] for c in q["columns"] if c["type"] == "text"), None)
    return ["%s, %s: %s" % (row["cells"].get(text, row["id"]), names[column].lower(), shown(value))
            for row in new if row["id"] in held for column, value in row["cells"].items()
            if value not in ("", None) and held[row["id"]].get(column) in ("", None)]


def changes(known, qid, old, new):
    """What of a decision was replaced, as (line id or None, old cells, the old values replaced, words for the owner,
    the places replaced: question, or question#line#column)."""
    q = known[qid]
    if q["type"] != "table":
        return [(None, {}, [old], "%s: %s -> %s" % (q["ask"].rstrip("?"), shown(old), shown(new)), [qid])]
    held, now = {r["id"]: r["cells"] for r in decided(q, old)}, {r["id"]: r["cells"] for r in decided(q, new)}
    names = {c["id"]: c["name"] for c in q["columns"]}
    choices = {c["id"] for c in q["columns"] if c["type"] == "choice"}
    out = []
    for line, cells_before in held.items():
        after = now.get(line, {})
        # filling what was empty replaces nothing: what was built on the line still stands
        gone = {c: v for c, v in cells_before.items() if after.get(c) != v and v not in ("", None)}
        if gone:
            said = ", ".join("%s %s -> %s" % (names[c], shown(v), shown(after.get(c, "removed"))) for c, v in gone.items())
            values = [v for c, v in gone.items() if c not in choices]
            out.append((line, cells_before, values, said, ["%s#%s#%s" % (qid, line, c) for c in gone]))
    return out


def carriers(track, step, seen, qid, line, old, values, gone=()):
    """The lines and answers of a step that contain what was replaced, and whether that can be told at all. A forgotten
    person's line takes no new words, so it waits for none."""
    links = [r for r in step["rules"] if r["kind"] == "refers" and r["to"]["q"] == qid]
    found, alone = [], []
    for q in step["questions"]:
        a = seen["answers"].get(q["id"])
        if not a:
            continue
        if q["type"] != "table":
            if any(says(a["value"], v) for v in values):
                alone.append(q["id"])
            continue
        for row in [row for row in a["value"] if (q["id"], row["id"]) not in gone]:
            columns = {r["column"] for r in links if line is not None and r["q"] == q["id"]
                       and row["cells"].get(r["column"]) == (line if r["to"].get("column") == "id" else old.get(r["to"].get("column")))}
            columns |= {c for c, cell in row["cells"].items() if any(says(cell, v) for v in values)}
            if columns:
                found.append((q, row, columns))
    can_tell = bool(found) or bool(links and line is not None) or any(figures(v) for v in values)
    return found, alone, can_tell and not alone


def narrow(track, data, audience, step, record, moved_to, before, today):
    """A later step after an earlier decision was replaced: only what contains the old value waits. Where that cannot be
    told the step asks again. Returns words for the owner."""
    known, seen = questions(track), view(data, audience, track)
    own = [q for q in step["questions"] if q["id"] in seen["answers"] and not q.get("progress")]
    marks, carried, asks = {}, [], False
    held = record.get("stale", {})

    def standing_mark(key):
        """The mark held for this, where it is still about what is there."""
        old = held.get(key)
        return old if old and old["was"] in (mark_now(track, seen["answers"], key) or ()) else None

    def waited(key, places):
        # a 6.2.0 mark does not say what it waited on: any replaced place may be it, and asking once too often is fine
        old = standing_mark(key)
        return bool(old) and ("waited_on" not in old or bool(set(old["waited_on"]) & set(places)))

    def mark(key, places, why, columns=(), replaced=()):
        prior = marks.get(key) or standing_mark(key)
        marks[key] = {"was": mark_now(track, seen["answers"], key)[1], "why": why, "kept_by": None}
        # what a 6.2.0 mark never said stays unsaid: nothing is claimed about places or cells it did not name
        if not prior or "waited_on" in prior:
            marks[key]["waited_on"] = sorted(set((prior or {}).get("waited_on", [])) | set(places))
        if "#" in key and (not prior or "carried_in" in prior):
            marks[key]["carried_in"] = sorted(set((prior or {}).get("carried_in", [])) | set(columns))
        # what was replaced, as it was: a later writing of the line is read for it
        if "#" in key and (not prior or "replaced" in prior):
            held_before = (prior or {}).get("replaced", [])
            back = in_force_now(seen["answers"], marks[key].get("waited_on", []))
            marks[key]["replaced"] = [v for v in held_before + [v for v in replaced if v not in held_before] if v not in back]

    for qid in moved_to:
        for line, old, values, _, places in changes(known, qid, before[qid]["value"], seen["answers"][qid]["value"]):
            found, alone, can_tell = carriers(track, step, seen, qid, line, old, values, forgotten(track, data)[1])
            was = ", ".join(shown(v) for v in values) or "a line"
            carries, changed_again = "It still carries what was replaced (%s)." % was, "What it waited on changed again (%s)." % was
            # what waited on this place before asks again, even where it no longer carries the value just replaced
            carrying = {(q["id"], row["id"]) for q, row, _ in found}
            # and the id or name by which another line pointed to this one
            pointed = [line if r["to"].get("column") == "id" else old.get(r["to"].get("column"))
                       for r in step["rules"] if line is not None and r["kind"] == "refers" and r["to"]["q"] == qid]
            again = [(q, row, ()) for q in own if q["type"] == "table" for row in seen["answers"][q["id"]]["value"]
                     if waited("%s#%s" % (q["id"], row["id"]), places) and (q["id"], row["id"]) not in carrying]
            for q, row, columns in found + again:
                name = next((str(row["cells"][c["id"]]) for c in q["columns"] if c["type"] in ("text", "choice") and row["cells"].get(c["id"])), row["id"])
                carried.append((name, bool(q.get("progress"))))
                if not q.get("progress"):
                    mark("%s#%s" % (q["id"], row["id"]), places, carries if (q["id"], row["id"]) in carrying else changed_again, columns,
                         values + [v for v in pointed if v is not None and v not in values])
            # a single answer cannot be left out: it asks for its step, and keeps what it waited on
            singles = [q["id"] for q in own if q["type"] != "table" and q["id"] not in alone and waited(q["id"], places)]
            for key in [q["id"] for q in own if q["id"] in alone]:
                mark(key, places, carries)
            for key in singles:
                mark(key, places, changed_again)
            asks = asks or bool(own) and (not can_tell or bool(singles))
    if not asks:
        takes(track, data, audience, record, step, moved_to, before)
    for key in marks:
        record["used"].pop(key, None)
    if marks:
        record.setdefault("stale", {}).update(marks)
    waiting = ["%s waits for new words" % name for name, sent in carried if not sent]
    sent = [name for name, was_sent in carried if was_sent]
    return (([] if not waiting or asks else waiting) + (["%s asks to be confirmed again" % step["id"]] if asks else [])
            + (["already sent with the old value: %s" % ", ".join(sent)] if sent else []))


def elsewhere(track, data, audience, before, business, today):
    """A business-wide answer changed from one audience reaches the others the same way: only what carries the old value
    waits there. Returns words for the owner."""
    known, said = questions(track), []
    for other in sorted(set(data["audiences"]) - {audience}):
        box = data["audiences"][other]
        for step in track["steps"]:
            record = box["confirmations"].get(step["id"])
            if of_business(step) or not record:
                continue
            own = [q for q in business if known[q]["step"] == step["id"]]
            if own:
                if all(c["outcome"] in FINE for c in check_step(track, view(data, other, track), step["id"], today)):
                    takes(track, data, other, record, step, own, before, written=True)
                continue
            earlier = [q for q in business if q in before and known[q]["step"] in chain(track, step["id"])]
            if earlier:
                said += ["%s: %s" % (other, words) for words in narrow(track, data, other, step, record, earlier, before, today)]
    return said


def ripple(track, data, audience, before, name, today):
    """After the owner's own decision: confirm the step it is in, where its rules pass, and go through the steps after it.
    Returns two lines, what changed and what it affects, or a line for what is still missing."""
    known, seen = questions(track), view(data, audience, track)
    replaced = [q for q in before if q in known and q in seen["answers"] and not known[q].get("progress")
                and decided(known[q], before[q]["value"]) != decided(known[q], seen["answers"][q]["value"])]
    added = [q for q in seen["answers"] if q in known and q not in before]
    changed, affected, missing = [], [], []
    for step in track["steps"]:
        box = keeper(data, audience, of_business(step))
        record = box["confirmations"].get(step["id"])
        if not record:
            continue
        seen = view(data, audience, track)
        own = [q for q in replaced + added if known[q]["step"] == step["id"]]
        if own:
            failed = [c for c in check_step(track, seen, step["id"], today) if c["outcome"] not in FINE]
            if failed:
                missing.append("%s waits: %s" % (step["id"], failed[0]["why"]))
            else:
                takes(track, data, audience, record, step, own, before, written=True)
                for qid in own:
                    a = box_of(data, audience, known[qid])["answers"][qid]
                    held = {r["id"]: r.get("cells") for r in before[qid]["value"]} if qid in before and known[qid]["type"] == "table" else {}
                    a.update(status="confirmed", confirmed_by={"name": name, "date": today.isoformat()})
                    for row in a["value"] if known[qid]["type"] == "table" else []:
                        if held.get(row["id"]) != row["cells"]:
                            row.update(status="confirmed", confirmed_by={"name": name, "date": today.isoformat()})
                            row.pop("wrote", None)
            changed += [words for q in own if q in replaced for _, _, _, words, _ in changes(known, q, before[q]["value"], seen["answers"][q]["value"])]
            continue
        # a step for the whole business stands on the business's answers only
        earlier = [q for q in replaced if known[q]["step"] in chain(track, step["id"]) and (not of_business(step) or known[q]["scope"] == "business")]
        if earlier:
            affected += narrow(track, data, audience, step, record, earlier, before, today)
    affected += elsewhere(track, data, audience, before, [q for q in replaced + added if known[q]["scope"] == "business"], today)
    if not changed and not missing:
        return []
    said = (["Changed, and it counts from now: %s." % "; ".join(dict.fromkeys(changed))] if changed and not missing else
            ["Changed: %s." % "; ".join(dict.fromkeys(changed))] if changed else []) + missing + ["Affects: %s." % ("; ".join(dict.fromkeys(affected)) or "nothing else")]
    if affected or replaced:
        # what is affected was found by the old value as written
        said.append("Other wordings of %s aren't found." % ("the price" if "price.amount" in replaced else "the old value"))
    return said


def held_at(data, p):
    """What is in force at the place a proposal is for."""
    a = (data if p["audience"] is None else data["audiences"][p["audience"]])["answers"].get(p["q"])
    if not a:
        return None
    if p["line"] is None:
        return a["evidence" if p["field"] == EVIDENCE else "value"]
    row = next((r for r in a["value"] if r["id"] == p["line"]), None)
    if not row:
        return None
    if p["field"] == EVIDENCE:
        return row.get("evidence")
    return row["cells"] if p["field"] is None else row["cells"].get(p["field"])


def after_yes(track, data, items, held, today):
    """What a yes leaves of what it did not take. Another for the same place is out of date and takes its own number: no
    is only what the owner says. On a line, one for the whole line after a yes to a cell, or the other way round, likewise.
    What is already so goes. Returns those with nothing left to be about."""
    dropped = []
    for p in list(data["proposals"]):
        took = [t for t in items if competes(p, t)]
        if not took:
            continue
        now = held_at(data, p)
        if p["field"] not in (None, EVIDENCE) and p["line"] is not None:
            box = data if p["audience"] is None else data["audiences"][p["audience"]]
            line = next((r["cells"] for r in box["answers"][p["q"]]["value"] if r["id"] == p["line"]), None)
            if line is None:
                dropped.append(p["id"])
                data["proposals"].remove(p)
                continue
        # another guess for the same words is not "already so": a guess is its test and its date
        answer = (data if p["audience"] is None else data["audiences"][p["audience"]])["answers"].get(p["q"])
        guessed = p["line"] is None and p["guess"] and not p["evidence"] and p["guess"] != answer["guess"]
        if now == p["value"] and not guessed:
            data["proposals"].remove(p)
            continue
        # a cell that the whole line taken did not touch still stands on what it stood on
        if p["field"] not in (None, EVIDENCE) and all(t["field"] is None for t in took):
            before = next((r["cells"] for r in held[p["audience"], p["q"]]["value"] if r["id"] == p["line"]), {})
            if before.get(p["field"]) == now:
                continue
        p["out_of_date"] = True
    return dropped


def broken_pointers(track, data, audience):
    """(list, line, column, id) of every pointer that names a line which is not there."""
    known, out = questions(track), set()

    def rows(qid):
        return keeper(data, audience, known[qid]["scope"] == "business")["answers"].get(qid, {}).get("value", [])

    for target, source, column in pointing_columns(track):
        there = {r["id"] for r in rows(target)}
        out |= {(source, r["id"], column, r["cells"][column], target) for r in rows(source)
                if isinstance(r["cells"].get(column), str) and r["cells"][column] and r["cells"][column] not in there}
    return out


def no_new_broken(track, data, audience, items, before):
    """A yes is judged on what is there once everything it takes has been taken. It is refused where a line it writes would
    point to nothing, or where it takes away a line that a line of the same step still points to: the step would be stuck."""
    known = questions(track)
    for source, line, column, to, target in sorted(broken_pointers(track, data, audience) - before):
        mine = [p for p in items if (p["q"], p["line"]) in ((source, line), (source, None), (target, to), (target, None))]
        if not mine:
            continue
        written = any(p["q"] == source for p in mine)
        if written or known[source]["step"] == known[target]["step"]:
            raise Refused("%s %s would point to %s %s, and there would be no such line: take both together, or reject p%d"
                          % (source, line, target, to, mine[0]["id"]))


def do_confirm(track, data, audience, what, name, today, seen=None, dropped=None):
    """A confirmation takes exactly the proposals it names: a step's, a question's or one line's."""
    known = questions(track)
    stamp = {"name": name, "date": today.isoformat()}
    one = bool(re.fullmatch(r"p\d+", what))
    if not one and what.partition("#")[0] not in known:
        step_of(track, what)
        if not is_owner(data, name):
            raise Refused("only %s confirms a step" % data["owner"])
    items = named(track, data, audience, what, seen)
    if not one:
        # what has since been written over is taken only by its own number
        items = [p for p in items if not p.get("out_of_date")]
    if one:
        qid, row_id = items[0]["q"], items[0]["line"] or ""
    else:
        qid, _, row_id = what.partition("#")
        twice = competing(items)
        if twice:
            raise Refused("two things are proposed for one place: confirm the one you mean, p%d or p%d" % (twice[0][0]["id"], twice[0][1]["id"]))
    for p in items:
        if not is_owner(data, name) and ("agent" not in known[p["q"]]["confirm"] or name == p["by"]):
            raise Refused("%s: only %s confirms this" % (p["q"], data["owner"]))
    broken = broken_pointers(track, data, audience)
    before = snapshot(data, audience)
    touched = {(p["audience"], p["q"]) for p in items}
    held = {(where, q): json.loads(json.dumps((data if where is None else data["audiences"][where])["answers"].get(q))) for where, q in touched}
    # evidence for what is there goes in first: a change taken with it brings its own
    apply(data, sorted(items, key=lambda p: p["field"] != EVIDENCE), track)
    no_new_broken(track, data, audience, items, broken)
    data["proposals"] = [p for p in data.get("proposals", []) if not any(p is taken for taken in items)]
    for (where, q), old in held.items():
        drop_outdated(data, known[q], where, old, (data if where is None else data["audiences"][where])["answers"].get(q))
    gone = after_yes(track, data, items, held, today)
    if dropped is not None:
        dropped += gone
    marks_follow(track, data, items, held)
    seen = view(data, audience, track)
    if qid in known:
        if qid not in seen["answers"]:
            raise Refused("%s has no answer to confirm" % qid)
        a = seen["answers"][qid]
        if not is_owner(data, name) and ("agent" not in known[qid]["confirm"] or name == a["given_by"]["name"]):
            raise Refused("%s: only %s confirms this" % (qid, data["owner"]))
        targets = [r for r in a["value"] if isinstance(r, dict) and r["id"] == row_id] if row_id else [a]
        if not targets and not items:
            raise Refused("%s has no row %s" % (qid, row_id))
        # shown only cells of a line, or only lines of a list, the owner's yes is not to the rest: the line or list stays
        # confirmed if it was, and does not become so. A change of the kind of person is a yes to the kind
        kind = known[qid].get("approved_kind")
        if items and known[qid]["type"] == "table" and all(p["line"] is not None and (not row_id or p["field"] not in (None, kind)) for p in items):
            was = held[items[0]["audience"], qid] or {}
            if row_id:
                was = next((r for r in was.get("value", []) if r["id"] == row_id), {})
            if was.get("status") != "confirmed" and not was.get("wrote", {}).get("over_yes"):
                targets = []
        for target in [] if one and items[0]["field"] == EVIDENCE else targets:
            target.update(status="confirmed", confirmed_by=stamp)
            target.pop("wrote", None)
        if is_owner(data, name):
            if not items and (row_id or known[qid]["type"] != "table"):
                owner_keeps(track, data, audience, qid + ("#" + row_id if row_id else ""), stamp)
            ripple(track, data, audience, before, name, today)
        return [what]
    step = step_of(track, what)
    if not is_owner(data, name):
        raise Refused("only %s confirms a step" % data["owner"])
    # the step's confirmation is a yes to each line and answer as it stands: kept on their marks, before the step is checked
    for key, mark in keeper(data, audience, of_business(step))["confirmations"].get(what, {}).get("stale", {}).items():
        now = mark_now(track, seen["answers"], key)
        if not mark.get("kept_by") and now and mark["was"] in now:
            mark.update(kept_by=dict(stamp), was=now[1])
    failed = [c for c in check_step(track, seen, what, today, yes=True) if c["outcome"] not in FINE]
    if failed:
        raise Refused("%s is not ready: %s" % (what, failed[0]["why"]))
    open_needs = next(r["needs_open"] for r in status(track, data, audience, today) if r["step"] == what)
    if open_needs:
        raise Refused("confirm %s first" % open_needs[0])
    ids = confirm_step(track, data, audience, what, name, today)
    # a change somebody proposed and the owner has now taken replaces what later steps were built on
    ripple(track, data, audience, before, name, today)
    return ids


def do_waive(track, data, audience, rule, name, reason, today):
    """The owner lets a rule go, and the record says so. The owner's own limits are changed, not waived."""
    if not is_owner(data, name):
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
                                                              "covered": hashes(standing(data, audience, track, step["id"]), ids)}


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
                    kind = known[qid].get("approved_kind")
                    if kind and approved_of(kind, a):
                        a["approved_kinds"] = sorted(k for k in approved_of(kind, a) if k)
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
    if (data.get("format"), data.get("track")) in OLD_TRACKS:
        raise Refused("%s was made by an earlier growth track: run  python3 -I track.py upgrade %s NEW-FILE" % (file.name, file.name))
    track = load_track(data.get("track", {}).get("id"))
    check_answers(track, data)
    as_read(track, data)
    return track, data


def rendered(value, limit=None):
    """A file's text as it will be written, refused where it may not be."""
    text = json.dumps(value, indent=1, ensure_ascii=False) + "\n"
    if limit and len(text.encode("utf-8")) > limit:
        raise Refused("the file would be over %d bytes" % limit)
    return text


def write(path, value, limit=None):
    """Temporary file, then rename, so a reader sees the old file or the new one."""
    text = rendered(value, limit)
    handle, temporary = tempfile.mkstemp(dir=str(path.parent), prefix=".track-")
    try:
        with os.fdopen(handle, "w", encoding="utf-8") as out:
            out.write(text)
            out.flush()
            os.fsync(out.fileno())
        os.replace(temporary, str(path))
    finally:
        with contextlib.suppress(FileNotFoundError):
            os.unlink(temporary)  # where it was not renamed: it holds the whole content, names and all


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
    drop_marks(track, data)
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
    if reserved(args.owner):
        raise Refused('"%s" is what the program writes for somebody unnamed: give the owner\'s own name' % args.owner)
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
    rows = [dict(r, audience=name) for name in names for r in in_force(data["audiences"][name]["records"]) if r["stage"] in still]
    return sorted(rows, key=lambda r: r["since"])


def longest_wait(still, today):
    """The open record that has waited longest for us, or None: then nobody is waiting."""
    for r in still:
        if r["next_move"] == "us" and "erased" not in r:
            return dict({k: r[k] for k in ("audience", "id", "who", "since", "next_step", "next_step_by")}, days=(today - as_date(r["since"])).days)


def questions_to_us(track, data):
    """What somebody asked us and we have not answered, the oldest first; holds says whether new approaches wait for it."""
    block = track.get("questions_to_us")
    answer = block and data["answers"].get(block["q"])
    if not answer:
        return []
    gone = forgotten(track, data)[1]
    found = matching([cells(r) for r in answer["value"] if (block["q"], r["id"]) not in gone], {"where": block["open"]})
    return sorted(({"since": r.get("asked_on"), "who": r.get("who", ""), "question": r.get("question", ""),
                    "holds": bool(matching([r], {"where": block["holds"]}))} for r in found), key=lambda a: a["since"] or "")


def written_by_others(track, data, names, today, days=7):
    """Progress that somebody other than the owner wrote in the last days, by name: a single answer, or lines of a list."""
    out = []
    for name in names:
        for qid, q in questions(track).items():
            a = (data if q["scope"] == "business" else data["audiences"][name])["answers"].get(qid)
            if not a:
                continue
            found = {}
            if q["type"] == "table":
                for row in a["value"]:
                    wrote = row.get("wrote")
                    if wrote and wrote["role"] != "owner" and (today - as_date(wrote["date"], qid)).days <= days:
                        found[wrote["by"], wrote["date"]] = found.get((wrote["by"], wrote["date"]), 0) + 1
            elif q.get("progress") and a["given_by"]["role"] != "owner" and not a["confirmed_by"] and (today - as_date(a["date"], qid)).days <= days:
                found[a["given_by"]["name"], a["date"]] = None
            for (by, date), lines in found.items():
                line = "%s %s by %s, %s." % (q["ask"], "" if lines is None else "%d line%s" % (lines, "" if lines == 1 else "s"), by, date)
                if " ".join(line.split()) not in out:
                    out.append(" ".join(line.split()))
    return out


def changed_by_agents(track, data, names, today, days=7):
    """An amount on a list of people that somebody other than the owner moved by more than a tenth in the last days,
    measured from what it was before they began."""
    out, gone = [], forgotten(track, data)[1]
    for name in names:
        for qid, q in questions(track).items():
            a = (data if q["scope"] == "business" else data["audiences"][name])["answers"].get(qid)
            if not q.get("approved_kind") or not a:
                continue
            money = [c["id"] for c in q["columns"] if c["type"] == "money"]
            for row in [row for row in a["value"] if (qid, row["id"]) not in gone]:
                for column in money:
                    moves = []
                    for change in row.get("past", []):
                        if change["field"] == column:
                            moves = [] if change["role"] == "owner" else moves + [change]
                    moves = [m for m in moves if (today - as_date(m["when"], qid)).days <= days]
                    if not moves:
                        continue
                    was, now = moves[0]["from"], row["cells"].get(column)
                    if was and now and abs(now["amount"] - was["amount"]) * 10 > was["amount"]:
                        line = "%s: expected amount %s -> %s, changed by %s." % (row["cells"].get("name", row["id"]), money_text(was), money_text(now), moves[-1]["by"])
                        if line not in out:
                            out.append(line)
    return out


def since_last(track, data, names, today, days=7):
    """What happened that holds nothing and the owner should know, one line each."""
    lately = lambda day_: 0 <= (today - as_date(day_)).days <= days
    out = []
    gone = {s["id"] for s in track["stages"] if s.get("event") == "investor_out"}
    for name in names:
        out += ["%s said no on %s." % ("Record %s, of a forgotten person," % r["id"] if "erased" in r else r["who"], r["since"]) for r in in_force(data["audiences"][name]["records"]) if r["stage"] in gone and lately(r["since"])]
    for qid, q in questions(track).items():
        answer = data["answers"].get(qid)
        if "tell" in q and answer and answer.get("moved") and lately(answer["date"]):
            out.append("%s on %s: %s." % (q["tell"], answer["date"], ", ".join(answer["moved"])))
    sheet = data["sheet"]
    if sheet and 0 <= (as_date(sheet["expires"]) - today).days <= days:
        out.append("The start sheet runs out on %s: approve a new one with  track.py sheet" % sheet["expires"])
    return out


def counted_lately(track, records, today, days=7):
    """Money that counts and reached its stage in the last days, today included, by currency."""
    return counted(track, [r for r in records if 0 <= (today - as_date(r["since"])).days < days])  # counted reads what is in force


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
    for r in in_force(records):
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
    contact = [r for r in still if r["next_move"] == "us" and "erased" not in r]
    line = None
    if "round" in track:
        # the target is the business's, so every audience's records count towards it
        line = round_line(track["round"], data["answers"], record_rows(track, business_records(data)))
        if line:
            lines.append(round_text(line))
    told = notices(track, data, names, today)
    top = since_last(track, data, names, today)
    import records
    top += [records.claimed(track, r["who"], r["says"]) + "." for name in names for r in in_force(data["audiences"][name]["records"]) if "says" in r and "erased" not in r]
    top += changed_by_agents(track, data, names, today) + written_by_others(track, data, names, today)
    if told:
        top += ["Left out or short until fixed (everything else goes on):"] + [notice_text(n) for n in told]
    pending = [p for p in data.get("proposals", []) if p["audience"] is None or p["audience"] in names]
    if pending:
        top += ["Waits for your yes or no (nothing here counts until then):"] + waiting_lines(track, data, pending, args.file)
    top += declined_lines(track, data, today)
    if reserved(data["owner"]):
        top.insert(0, 'Nobody counts as the owner: the owner is written as "%s", which stands for somebody unnamed. Type at a terminal:  python3 -I TRACK/track.py owner "Your Name"' % data["owner"])
    lines[:0] = top
    if line and line["not_on_the_list"]:
        lines.append("Not on the list: %s." % ", ".join(r["who"] for r in line["not_on_the_list"]))
    wait = longest_wait(still, today)
    if not wait and any(in_force(own["records"]) for own in data["audiences"].values()):
        lines.append("Nobody is waiting for us.")
    asked = questions_to_us(track, data)
    if asked:
        lines.append("Questions waiting for our answer, oldest first:")
        lines += ["  since %s  %s: %s (%s)" % (a["since"] or "no day written", a["who"], a["question"],
                                              "new approaches wait for this answer" if a["holds"] else "new approaches go on") for a in asked]
    paste = records.next_line(track, data, args.file)
    if contact:
        lines.append("To contact next, waiting longest first:")
        lines += ["  since %s  %s: %s%s" % (r["since"], r["who"], r["next_step"] or "no next step written",
                                           ", by " + r["next_step_by"] if r["next_step_by"] else "") for r in contact]
    lines.append("Next line to paste: " + paste)
    waits, today = [], day(args, data)
    for name, r in runs.receipts(args.file, track["limits"]["file"]):
        if runs.unsettled(r, today):
            waits.append(name)
            why = "was never finished" if r["verdict"] == "open" else "was ended without a result" if r["result"] is None else "has an unclear effect"
            lines.append("Run %s (%s) %s: %s settles it." % (name, r["step"]["id"], why, data["owner"]))
        elif r["verdict"] == "open" and runs.may_act(r):
            lines.append("Run %s (%s) is in progress." % (name, r["step"]["id"]))
    return {"unsettled": waits, "motto": track["motto"], "open_records": still, "longest_wait": wait, "round": line, "notices": told,
            "proposals": [dict(zip(("what", "old", "new"), change_in_words(track, data, p)), id=p["id"], audience=p["audience"], by=p["by"], when=p["when"]) for p in pending],
            "counted_7_days": {n: counted_lately(track, data["audiences"][n]["records"], today) for n in names}, "by_stage": {n: by_stage(track, data["audiences"][n]["records"]) for n in names}, "counted": {n: counted(track, data["audiences"][n]["records"]) for n in names}, "audiences": out, "waiting": [{k: r[k] for k in ("audience", "step", "since", "waiting_for")} for r in waiting]}, "\n".join([track["motto"]] + lines)


def table(checks):
    return "\n".join("%-8s %-28s %s" % (c["outcome"].replace("_", " "), c["rule"], c["why"]) for c in checks)


def cmd_check(args):
    track, data = load(args.file)
    seen = standing(data, pick(data, args.audience), track, args.step)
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
        name, why = (args.by, None) if args.by else typing(args.file)
        by, role, today = name, args.role, day(args, data)
        if not by or reserved(by):
            # nobody is named: what would change a decision is a proposal, and the owner takes it or not
            by, role = NOT_NAMED, "agent"
            for item in given.values():
                item["evidence"] = item.get("evidence") or [{"kind": "record", "source": "typed by somebody not named", "date": today.isoformat(), "quote": "", "checked_by": None}]
        try:
            said = do_answer(track, data, pick(data, args.audience), given, by, role, today)
        except Refused as error:
            # why a saved name was not taken comes first: it is what to put right
            raise Refused("%s %s" % (why, error)) if why else error
        if reserved(by):
            said = ([why] if why else ['Say who you are once: python3 -I TRACK/track.py me "Name"']) + [
                "Nobody is named, so a change to a decision waits for the owner."] + said
    return {"answered": sorted(given), "affects": said}, "\n".join(["Recorded %d answer(s) from %s." % (len(given), by)] + said)


def read_first(track, data, audience, args, verb):
    """A step, question or line is taken or turned down only as far as it was shown: --seen is the last number read."""
    def offered(items):
        # what has been written over is taken only by its number, so a yes to more than that does not count it
        return [p for p in items if verb != "confirm" or re.fullmatch(r"p\d+", args.what) or not p.get("out_of_date")]

    items = offered(named(track, data, audience, args.what))
    if items and is_owner(data, args.by) and not re.fullmatch(r"p\d+", args.what) and args.seen is None:
        raise Refused("this waits; read it first:\n%s\nThen: %s" % ("\n".join(waiting_lines(track, data, items, args.file)),
                      typed(data, audience, args.file, "%s %s --seen %d" % (verb, args.what, max(p["id"] for p in items)))))
    return offered(named(track, data, audience, args.what, args.seen))


def kept_words(track, data, audience, key, mark):
    """A line a yes kept as it stood, in the owner's words. An old value is named only against a cell seen to hold it."""
    qid, line = key.split("#", 1)
    links = {r["column"] for s in track["steps"] for r in s["rules"] if r["kind"] == "refers" and r["q"] == qid and r["to"].get("column") == "id"}
    cells = next(r["cells"] for r in view(data, audience)["answers"][qid]["value"] if r["id"] == line)
    held = []
    for c in questions(track)[qid]["columns"]:
        if c["id"] in mark.get("carried_in", []) and c["id"] not in links:
            seen = [v for v in mark.get("replaced", []) if says(cells.get(c["id"]), v)]
            if seen:
                held.append('%s in "%s"' % (" and ".join(shown(v) for v in seen), c["name"].lower()))
    return "%s, %s" % (line, "still " + " and ".join(held) if held else "built on what was replaced")


def confirm_said(track, data, audience, what, name, today, seen=None, dropped=None):
    """do_confirm, and what the owner is to be told about what it left: the waiting lines a yes for a step kept, and what
    it put out of date."""
    business = any(s["id"] == what and of_business(s) for s in track["steps"])
    stale = lambda: keeper(data, audience, business)["confirmations"].get(what, {}).get("stale", {})
    waiting = {key for key, mark in stale().items() if "#" in key and not mark.get("kept_by")}
    dated = {p["id"] for p in data.get("proposals", []) if p.get("out_of_date")}
    do_confirm(track, data, audience, what, name, today, seen, dropped)
    kept = [kept_words(track, data, audience, key, mark) for key, mark in sorted(stale().items()) if key in waiting and mark.get("kept_by")]
    said = ["Kept as they stand: %s." % "; ".join(kept)] if kept else []
    return said + [out_of_date_line(p["id"]) for p in data.get("proposals", []) if p.get("out_of_date") and p["id"] not in dated]


def out_of_date_line(number):
    return "p%d is out of date. confirm p%d takes it, reject p%d clears it." % ((number,) * 3)


def cmd_confirm(args):
    with changing(args.file) as (track, data):
        audience = pick(data, args.audience)
        items = read_first(track, data, audience, args, "confirm")
        taken = ["  %s: %s -> %s (%s)" % (change_in_words(track, data, p) + (p["by"],)) for p in items]
        dropped = []
        said = confirm_said(track, data, audience, args.what, args.by, day(args, data), args.seen, dropped)
        left = named(track, data, audience, args.what) if not re.fullmatch(r"p\d+", args.what) else []
        later = [p for p in left if not p.get("out_of_date")]
        lines = ["%s confirmed %s." % (args.by, args.what)] + taken
        if later:
            lines += ["Still waiting, added since you looked:"] + waiting_lines(track, data, later, args.file)
        lines += said + [line for line in (out_of_date_line(p["id"]) for p in left if p.get("out_of_date")) if line not in said]
        lines += dropped_line(dropped)
    return {"confirmed": [args.what], "by": args.by}, "\n".join(lines)


def cmd_reject(args):
    with changing(args.file) as (track, data):
        audience = pick(data, args.audience)
        items = read_first(track, data, audience, args, "reject")
        gone = ["  %s: %s -> %s (%s)" % (change_in_words(track, data, p) + (p["by"],)) for p in items]
        do_reject(track, data, audience, args.what, args.by, day(args, data), args.reason, args.seen)
    return {"rejected": [args.what], "by": args.by}, "\n".join(["%s said no to %s." % (args.by, args.what)] + gone)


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
        if not is_owner(data, args.by):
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


# the answers files taken over: format 3 is GTM 6.0.0, format 4 is GTM 6.1.0
OLD_TRACKS = ((3, {"id": "gtm-growth", "version": "3.0.0"}), (4, {"id": "gtm-growth", "version": "4.0.0"}), (4, {"id": "raise", "version": "2.0.0"}),
              (4, {"id": "gtm-growth", "version": "4.1.0"}), (4, {"id": "raise", "version": "2.1.0"}))
DROPPED = ("scoreboard.longest_wait", "scoreboard.money_received")  # gone since 6.0.0: status works both out


def owner_confirmed(item, owner):
    return is_owner({"owner": owner}, (item.get("confirmed_by") or {}).get("name"))


def left_waiting(q, a, covered, owner):
    """What of an answer of an earlier track was in force without the owner's yes: (the answer that stays, or None, and
    [(line, value, the line's evidence, whether it was out of date)] to wait for the owner). Earlier tracks kept an agent's
    decisions straight in the answers. What was there before is not known, so the place stays open. Everything waits that is
    not progress, is not the owner's own, is not held by a confirmation and has none of the owner's on it, whatever its
    status is called."""
    if q.get("progress") or covered or a["given_by"]["role"] == "owner" or owner_confirmed(a, owner):
        return a, []

    def old(item):
        return "out_of_date" in (item.get("status"), a.get("status"))

    if q["type"] != "table" or not a["value"]:
        return None, [(None, a["value"], None, old(a))]
    # a line waits whole: which of its fields changed is not known, and without them it says nothing
    stays = [r for r in a["value"] if owner_confirmed(r, owner)]
    waits = [(r["id"], r["cells"], r.get("evidence"), old(r)) for r in a["value"] if not owner_confirmed(r, owner)]
    if not waits:
        return a, []
    return dict(a, value=stays) if stays else None, waits


def covered_by_owner(data):
    """The (audience, question) pairs that a confirmation of the owner's holds exactly as they are, in a file of an earlier
    track. An audience's answer is held by that audience's confirmations only; the business's own, audience None, by any."""
    boxes = [(None, data)] + list(data["audiences"].items())
    used = {audience: [held["used"] for held in box["confirmations"].values()] for audience, box in boxes}
    every = [x for held in used.values() for x in held]
    return {(audience, qid) for audience, box in boxes for qid, a in box["answers"].items()
            if any(x.get(qid) == value_hash(a) for x in (every if audience is None else used[audience]))}


def take_over(track, data):
    """An earlier answers file made into today's, in place. Each record starts with one version. Returns what had to go."""
    gone = set()
    # before the comparison below rewrites them: the answers a confirmation of the owner's holds exactly as they are
    covered = covered_by_owner(data)
    if data["format"] == 3:
        current = {r["id"] for s in track["steps"] for r in s["rules"]} | {"answered:" + q for q in questions(track)}
        for box in [data] + list(data["audiences"].values()):
            gone |= {q for q in DROPPED if box["answers"].pop(q, None) is not None}
            for held in box["confirmations"].values():
                for q in DROPPED:
                    held["used"].pop(q, None)
            box["waived"] = {rule: w for rule, w in box["waived"].items() if rule in current}
            box["confirmed_once"] = {step: held["date"] for step, held in box["confirmations"].items()}
    for audience in data["audiences"]:
        for box in (data, data["audiences"][audience]):
            for held in box["confirmations"].values():
                held["used"] = compared_today(track, view(data, audience), held["used"])
    # after the comparison above, which reads an old list in the order it had
    for box in [data] + list(data["audiences"].values()):
        for qid, a in box["answers"].items():
            if questions(track)[qid]["type"] == "table":
                a["value"] = arranged(track, qid, a["value"])
    data.setdefault("proposals", [])
    for audience, box in [(None, data)] + list(data["audiences"].items()):
        for qid in list(box["answers"]):
            a = box["answers"][qid]
            kept, waits = left_waiting(questions(track)[qid], a, (audience, qid) in covered, data["owner"])
            if not waits:
                continue
            if kept:
                box["answers"][qid] = kept
            else:
                del box["answers"][qid]
            for line, value, row_evidence, stale in waits:
                data["numbered"] = data.get("numbered", 0) + 1
                entry = {"id": data["numbered"], "audience": audience, "q": qid, "line": line, "field": None, "value": value, "by": a["given_by"]["name"],
                         "role": a["given_by"]["role"], "when": a["date"], "evidence": a["evidence"], "guess": a["guess"], "source": a["source"]}
                if row_evidence:
                    entry["row_evidence"] = row_evidence
                if stale:
                    entry["out_of_date"] = True
                data["proposals"].append(entry)
    mark_unsigned(track, data)
    for own in data["audiences"].values():
        for r in own["records"]:
            r["versions"] = [{"by": data["owner"], "at": moment(), "why": "taken over from an earlier track", "value": value_of(r)}]
    data.update(format=5, track={"id": track["id"], "version": track["track_version"]})
    return sorted(gone)


def compared_today(track, seen, used):
    """A confirmation of an earlier track, held by whole answers, said the way decisions are compared now. What had
    already changed stays changed."""
    known, out = questions(track), {}
    usable = sort_out(track, seen, None)[0]
    for q, h in used.items():
        answer = seen["answers"].get(q)
        if q not in known or not answer or value_hash(answer) != h:
            out[q] = h
        elif not known[q].get("progress"):
            out.update(decision_hashes(known[q], usable[q]["value"]))
    return out


def moment():
    return datetime.datetime.now(datetime.timezone.utc).strftime("%Y-%m-%dT%H:%M:%SZ")


def cmd_upgrade(args):
    old, new, track = Path(args.old), Path(args.new), load_track()
    if not inside(old.parent, old).is_file():
        raise Refused("%s does not exist" % old)
    if new.exists() or new.is_symlink():
        raise Refused("%s exists already" % new)
    if os.path.realpath(new.parent) != os.path.realpath(old.parent):
        raise Refused("write the new file in the same folder as the old one: the receipts stay there")
    data = read_json(old, track["limits"]["file"] + 1, "the answers file")
    if isinstance(data, dict) and (data.get("format"), data.get("track")) == (5, {"id": track["id"], "version": track["track_version"]}):
        raise Refused("%s needs no upgrade: use it as it is" % old.name)
    if not isinstance(data, dict) or (data.get("format"), data.get("track")) not in OLD_TRACKS:
        raise Refused("%s is not an answers file of the 6.0.0 or 6.1.0 growth track" % old)
    if reserved(data.get("owner")):
        raise Refused('the owner in %s is written as "%s", which now means somebody unnamed. Put the owner\'s name in these places only, then upgrade: owner; approved_by on the sheet; '
                      'by on confirmations and waived; name in confirmed_by; name in given_by where its role is owner.' % (old.name, data["owner"]))
    try:
        track = load_track(data["track"]["id"])
        gone = take_over(track, data)
        check_answers(track, data)
    except (Refused, ValueError, KeyError, TypeError, AttributeError) as error:
        raise Refused("%s is damaged and nothing was written: %s" % (old.name, error))
    with locked(new):
        save(track, new, data)

    left, unproven = [], []
    for name in sorted(data["audiences"]):
        left += [dict(row, audience=name) for row in status(track, data, name, day(args, data)) if row["state"] != "confirmed"]
        proved = {s["id"] for s in track["stages"] if s.get("needs_proof")}
        unproven += [r["id"] for r in in_force(data["audiences"][name]["records"]) if r["stage"] in proved and "proof" not in r]
    lines = ["Written %s. %s is unchanged." % (new.name, old.name)]
    if gone:
        lines.append("Not carried over, status works them out from the records: %s." % ", ".join(gone))
    if unproven:
        lines.append("Money received with no proof yet: %s. Add it with  track.py record change %s %s --proof bank \"statement line\" YYYY-MM-DD --why \"proof\"" % (", ".join(unproven), unproven[0], new.name))
    if data["proposals"]:
        lines.append("Decisions that you neither gave nor confirmed now wait for your yes or no:")
        lines += waiting_lines(track, data, data["proposals"], new)
    for row in left:
        lines.append("%-11s %-16s %s" % (row["step"], row["state"].replace("_", " "), row["why"]))
        if row["next_question"]:
            lines.append("%-11s ask %s: %s" % ("", " or ".join(row["next_question"]["who"]), row["next_question"]["ask"]))
    return {"file": str(new), "dropped": gone, "needs_proof": unproven, "waits": [p["id"] for p in data["proposals"]],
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
    command("upgrade", cmd_upgrade, "a new answers file from one made by an earlier track; the old one is not changed", "old", "new", file=False, audience=False)
    command("me", cmd_me, "say once who types on this computer", "name", audience=False)
    command("owner", cmd_owner, 'put a name where the owner is written as "not named"', "name", audience=False)
    command("status", cmd_status, "where each step stands and the next question")
    command("check", cmd_check, "the rules of one step", "step")
    p = command("answer", cmd_answer, 'record a person\'s own answers, as {"question id": {"value": ...}}', "input")
    p.add_argument("--by", help="who is answering; default: whoever  track.py me  named")
    p.add_argument("--role", default="owner", choices=["owner", "audience"])
    for name, run, help_text in (("confirm", cmd_confirm, "a person's yes to a step, a question, question#row or one proposal (p3)"),
                                 ("reject", cmd_reject, "the owner's no to what waits")):
        p = command(name, run, help_text, "what")
        p.add_argument("--by", required=True)
        p.add_argument("--seen", type=int, help="the last proposal number you read")
        if name == "reject":
            p.add_argument("--reason")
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
    import records
    records.add_commands(sub)
    return top


# after these, the last line names who to contact next
THEN_CONTACT = ("init", "audience", "upgrade", "status", "check", "answer", "confirm", "reject", "waive", "event", "sheet")


def short(argv, folder=Path(".")):
    """The short command: `track talking "Name"` and the like, turned into the long one. Anything else passes through."""
    argv = list(argv) or ["status"]
    file = next((argv[n + 1] for n, a in enumerate(argv[:-1]) if a == "--file"), None) or next((a for a in argv if a.endswith(".json")), None)
    if not file:
        file = "answers.json"
        if not (folder / file).is_file():
            held = []
            for p in sorted(folder.glob("*.json")):
                try:
                    if "audiences" in json.loads(p.read_text(encoding="utf-8")):
                        held.append(p.name)
                except (OSError, ValueError, TypeError):
                    pass
            if len(held) == 1:
                file = held[0]
                argv += ["--file", file]
    verb, rest = argv[0], argv[1:]
    try:
        made = load_track(json.loads((folder / file).read_text(encoding="utf-8"))["track"]["id"])
        stages = {s["id"] for s in made.get("stages", [])}
    except (Refused, OSError, ValueError, KeyError, TypeError):
        stages = set()
    if verb == "new" and rest:
        return ["record", "add", "--who", rest[0]] + rest[1:]
    if verb == "fix" and rest:
        return ["record", "change"] + rest
    if verb in stages and rest:
        return ["record", "change", rest[0], "--stage", verb] + rest[1:]
    if verb == "question" and len(rest) >= 3 and rest[0] not in ("add", "answer"):
        return ["question", "add", "--who", rest[0], "--asks", rest[1], "--changes", rest[2]] + rest[3:]
    if verb == "answered" and len(rest) >= 2:
        return ["question", "answer", "--who", rest[0], "--answer", rest[1]] + rest[2:]
    return argv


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
    if not args.json and args.command in THEN_CONTACT:
        import records
        file = args.new if args.command == "upgrade" else args.file
        track, held = load(file)
        print(records.contact_next(track, held, day(args, held), file))
    return result[2] if len(result) > 2 else 0


if __name__ == "__main__":
    sys.modules.setdefault("track", sys.modules[__name__])
    sys.exit(main())
