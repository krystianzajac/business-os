"""Adding, changing and withdrawing a record by command, so that nobody edits the answers file by hand.

Nothing is overwritten: each change is a version with who, when and why, and the newest is the record. Every command
ends by naming who to contact next and why. Reading is track.in_force, here as everywhere."""
import datetime
import difflib
import decimal
import json
import os
import re
import shlex
import unicodedata
from pathlib import Path

import track as t
from rules import BIG, Named, Refused, as_date, name_key, value_hash

SEEN = ("bank", "payment_provider", "accounts")
DOCUMENT = ("document",)  # what shows a signature: the signed document, never a payment
PLACES = {"JPY": 0, "KRW": 0, "BHD": 3, "KWD": 3}


def command(args, *more, **put):
    """The command as it was typed, made into one that works: put replaces or adds an option."""
    words = ["python3", "-I", "TRACK/track.py", "record", args.verb]
    if getattr(args, "which", None):
        words.append(args.which)
    words.append(args.file)
    given = {name: getattr(args, name, None) for name in ("who", "stage", "amount", "row", "next", "move", "on", "since", "why", "by")}
    given.update(put)
    if given.get("by") == t.NOT_NAMED:
        del given["by"]
    for name, value in given.items():
        if value is not None:
            words += ["--" + name, value]
    if getattr(args, "proof", None) and "proof" not in put:
        words += ["--proof"] + args.proof
    return " ".join(shlex.quote(str(w)) for w in words + list(more))


def money(args, text):
    """ "GBP 80000" as (smallest units, currency), which is also how it is shown. """
    found = re.fullmatch(r"([A-Z]{3}) ?(\d{1,3}(?:,\d{3})+|\d+)(\.\d+)?", text.strip())
    if found:
        currency = found.group(1)
        units = decimal.Decimal(found.group(2).replace(",", "") + (found.group(3) or "")).scaleb(PLACES.get(currency, 2))
        if units == units.to_integral_value() and 0 < units <= BIG:
            return int(units), currency
    raise Refused('the amount is a currency and a figure over zero, as in "GBP 80000": %s' % command(args, amount="GBP 80000"))


def date(args, name, text):
    try:
        as_date(text)
    except Refused:
        raise Refused("--%s is a day as YYYY-MM-DD: %s" % (name, command(args, **{name: "2027-01-31"})))
    return text


def contact_next(track, data, today, file):
    """The last line of every answer: who to contact next, and why that one."""
    still = t.open_records(track, data, sorted(data["audiences"]))
    asked = t.questions_to_us(track, data)
    if asked:
        return "Contact next: %s, answer their question: %s (waiting for us since %s)." % (asked[0]["who"], asked[0]["question"], asked[0]["since"] or "no day written")
    wait = t.longest_wait(still, today)
    if wait:
        return "Contact next: %s, %s%s (waiting for us since %s)." % (
            wait["who"], wait["next_step"] or "no next step written", ", by " + wait["next_step_by"] if wait["next_step_by"] else "", wait["since"])
    theirs = sorted((r for r in still if "erased" not in r), key=lambda r: (r["next_step_by"] is None, r["next_step_by"] or "", r["since"]))
    if theirs:
        return "Contact next: nobody is waiting for us; the next move is %s's%s." % (theirs[0]["who"], ", due " + theirs[0]["next_step_by"] if theirs[0]["next_step_by"] else "")
    if any(t.in_force(own["records"]) for own in data["audiences"].values()):
        return "Contact next: nobody; no %s is open." % track.get("one", "record")
    return 'Contact next: nobody yet; add the first %s: python3 -I TRACK/track.py record add %s --who "name" --stage %s' % (
        track.get("one", "record"), shlex.quote(str(file)), track["stages"][0]["id"])


def find(args, data):
    """The record meant, by its id or else its name, and the audience that holds it."""
    names = [t.pick(data, args.audience)] if args.audience else sorted(data["audiences"])
    held = [(name, r) for name in names for r in data["audiences"][name]["records"]]
    if not args.which:
        raise Refused("say which record: %s" % command(args, which="ID"))
    found = [x for x in held if x[1]["id"] == args.which]
    if not found:
        found = [x for x in held if not x[1].get("withdrawn") and name_key(x[1].get("who", "")) == name_key(args.which)]
    if len(found) != 1:
        why = "no record is called %s" % args.which if not found else "%s is %d records (%s); use the id" % (args.which, len(found), ", ".join(r["id"] for _, r in found))
        raise Refused("%s; this lists them: python3 -I TRACK/track.py record list %s --all" % (why, shlex.quote(args.file)))
    return found[0]


def require(args, data):
    """Who is doing it is whoever was named, here or once with  track.py me ; why is asked for only where something is taken out."""
    args.unnamed = None
    if not args.by:
        name, args.unnamed = t.typing(args.file)
        args.by = name or t.NOT_NAMED
    if args.verb == "withdraw" and args.by == t.NOT_NAMED:
        unsaid = not (args.why or "").strip()
        raise Refused("%s%s: %s" % (args.unnamed + " So " if args.unnamed else "", "say why, and who is doing this" if unsaid else "say who is doing this",
                                    command(args, by="your name", **({"why": "what happened"} if unsaid else {}))))
    if args.verb == "withdraw" and not (args.why or "").strip():
        raise Refused("say why, in a few words: %s" % command(args, why="what happened"))


def worded(stage):
    """Money that counts with no payment behind it yet, such as signed: on the owner's word or a named document."""
    return stage["counts"] and not stage.get("needs_proof")


def claim(args, track, data, old):
    """A signature that somebody other than the owner reports, with no document: the record stays where it was, so
    nothing counts. Returns the stage they say, if that is the case."""
    stages = {s["id"]: s for s in track["stages"]}
    stage = stages.get(args.stage)
    if not stage or not worded(stage) or t.is_owner(data, args.by) or args.proof:
        return None
    if old and stages[old["stage"]]["counts"]:
        return None
    args.stage = old["stage"] if old else track["stages"][0]["id"]
    return stage["id"]


def claimed(track, who, says):
    name = next(s["name"] for s in track["stages"] if s["id"] == says["stage"])
    return "%s: %s, says %s, no document yet" % (who, name.lower(), says["by"])


def filled_in(args, track, value, today):
    """value with what the command gives written over it, and what follows from a new stage."""
    stages = {s["id"]: s for s in track["stages"]}
    new, before = dict(value), value.get("stage")
    paid = [s["id"] for s in track["stages"] if (worded(s) if args.proof and args.proof[0] in DOCUMENT else s.get("needs_proof"))]
    if args.proof and args.stage is None and len(paid) == 1:
        args.stage = paid[0]
    if args.stage is not None and args.stage not in stages:
        raise Refused("the stage is one of %s: %s" % (", ".join(stages), command(args, stage=track["stages"][0]["id"])))
    if args.move is not None and args.move not in ("us", "them"):
        raise Refused("--move is us or them, whoever moves next: %s" % command(args, move="us"))
    if args.stage is not None:
        new["stage"] = args.stage
    stage, moved = stages[new["stage"]], new["stage"] != before
    if moved:
        new["since"] = today.isoformat()
        # the next step written for the old stage is done or void
        if before is not None:
            new.update(next_step="", next_step_by=None)
        if not stage["open"]:
            new.update(next_move="them", next_step="", next_step_by=None)
        new.pop("says", None)
        # a signed document shows the signature, not the payment
        if not stage.get("needs_proof") or new.get("proof", {}).get("seen_in") in DOCUMENT:
            new.pop("proof", None)
    for key, given in (("who", args.who), ("next_step", args.next), ("next_move", args.move), ("row", args.row)):
        if given is not None:
            new[key] = given
    if args.amount is not None:
        new["amount"], new["currency"] = money(args, args.amount)
    if args.on is not None:
        new["next_step_by"] = date(args, "on", args.on)
    if args.since is not None:
        new["since"] = date(args, "since", args.since)
    if args.proof and not stage["counts"]:
        raise Refused("proof belongs to money that is signed or received, not to %s: %s" % (stage["name"].lower(), command(args, proof=None)))
    if args.proof:
        seen, reference, day = (list(args.proof) + [today.isoformat()] + ["", ""])[:3] if len(args.proof) == 2 else (list(args.proof) + ["", "", ""])[:3]
        places, example = (DOCUMENT, ("document", "which one")) if worded(stage) else (SEEN, ("bank", "statement line"))
        if len(args.proof) not in (2, 3) or seen not in places or not reference.strip():
            raise Refused("--proof is where it was seen (%s), its reference and the day: %s" % (", ".join(places), command(args, "--proof", *example, today.isoformat(), proof=None)))
        date(args, "since", day)
        new["proof"] = {"seen_in": seen, "reference": reference, "day": day}
    if stage.get("needs_proof") and (moved or "proof" in value) and "proof" not in new:
        raise Refused("%s needs proof, where it was seen, the reference and the day: %s" % (stage["name"], command(args, "--proof", "bank", "statement line", today.isoformat(), proof=None)))
    return new


def write_table(track, data, audience, qid, rows, by, today):
    """A list that is progress, written for whoever did it. What already waits for the owner on it goes on waiting, and the
    owner is told which proposals were dropped."""
    if t.is_owner(data, by):
        said = t.do_answer(track, data, audience, {qid: {"value": rows}}, by, "owner", today)
        return [line for line in said if line.startswith("Dropped, ")]
    else:
        answers = data["answers"] if t.questions(track)[qid]["scope"] == "business" else data["audiences"][audience]["answers"]
        if qid in answers and t.same_value(t.questions(track)[qid], answers[qid]["value"], rows):
            # nothing moved: the note that somebody wrote a record is no evidence for the list
            return []
        item = {"value": rows, "evidence": [{"kind": "record", "source": "written by " + by, "date": today.isoformat(), "quote": "", "checked_by": None}]}
        t.put(track, data, audience, qid, item, "agent", by, today, written=True)
    return []


def join_list(args, track, data, audience, sends, value, today):
    """The record's line in the round's list: found by name, or made, so that a message to them is like any other.
    Returns words for the owner when they were added."""
    block = track.get("round")
    if not block:
        return []
    qid = block["list"]
    held = (data["answers"] if t.questions(track)[qid]["scope"] == "business" else data["audiences"][audience]["answers"]).get(qid)
    rows = [{"id": r["id"], "cells": dict(r["cells"])} for r in held["value"]] if held else []
    same = [row["id"] for row in rows if name_key(row["cells"].get("name", "")) == name_key(value["who"])]
    if same:
        value["row"] = same[0] if len(same) == 1 else value.get("row")
        return []
    number = t.next_number(t.named_ids(track, data, audience, t.questions(track)[qid]), "i")
    cells = dict(sends.get("new_line", {}), name=value["who"])
    if value["amount"] is not None:
        cells["amount"] = {"amount": value["amount"], "currency": value["currency"]}
    value["row"] = "i%d" % number
    dropped = write_table(track, data, audience, qid, rows + [{"id": value["row"], "cells": cells}], args.by, today)
    return ["Added %s to the list%s." % (value["who"], "" if value["amount"] is not None else "; give --amount and they count in it")] + dropped


def sent(args, track, data, audience, stage, value, today):
    """What went out with this move: the message on the sheet and the price or open amount it quoted that day.
    Returns the message's line, if one was taken, and words for the owner."""
    sends, listed = stage["sends"], []
    if "for" in sends and not value.get("row"):
        listed = join_list(args, track, data, audience, sends, value, today)
    answer = t.view(data, audience)["answers"].get(sends["q"])
    # nothing goes out to somebody forgotten, whatever was drafted for them
    gone = t.forgotten(track, data)[1]
    rows = [r for r in answer["value"] if (sends["q"], r["id"]) not in gone] if answer else []
    # a message may name them by their line in the list or, written before they were on it, by name
    theirs = {value.get("row"), name_key(value["who"])} - {None}
    fit = [r for r in rows if ("kinds" not in sends or r["cells"].get("kind") in sends["kinds"])
           and ("for" not in sends or str(r["cells"].get(sends["for"], "")) in theirs or name_key(r["cells"].get(sends["for"], "")) in theirs)]
    if args.sent:
        fit = [r for r in rows if r["id"] == args.sent]
        if not fit:
            raise Refused("no message %s is on the sheet; it has %s" % (args.sent, ", ".join(r["id"] for r in rows) or "none"))
        to = str(fit[0]["cells"].get(sends.get("for"), ""))
        if "for" in sends and to not in theirs and name_key(to) not in theirs:
            raise Refused("message %s is to somebody else; it is not changed. Name one written to %s." % (args.sent, value["who"]))
    if sends["quotes"] == "open":
        line = t.round_line(track["round"], data["answers"], t.record_rows(track, t.business_records(data)))
        quoted, what = (line or {}).get("open"), "the open amount"
    else:
        price = t.view(data, audience)["answers"].get(sends["quotes"])
        if value["amount"] is None and price:
            value["amount"], value["currency"] = price["value"]["amount"], price["value"]["currency"]
        quoted = {"amount": value["amount"], "currency": value["currency"]} if value["amount"] is not None else None
        what = "the price"
    day, message = today.isoformat(), fit[0] if len(fit) == 1 else None
    # a message that went out earlier quoted what it quoted then, on the day it went
    before = value.get("sent") or {}
    if message and before.get("message") == message["id"]:
        quoted, day = before["quoted"], before["day"]
    elif message and message["cells"].get("status") in ("sent", "answered"):
        quoted, day = message["cells"].get("open_told", quoted), message["cells"].get("sent_on") or day
    told = "%s %s" % (what, t.money_text(quoted)) if quoted else "no amount, none is on the sheet"
    value["sent"] = {"message": message["id"] if message else None, "quoted": quoted, "day": day}
    if len(fit) == 1:
        return fit[0], listed + ["Sent: message %s, quoting %s." % (fit[0]["id"], told)]
    if fit:
        return None, listed + ["Noted %s. Several messages fit (%s): say which with  --sent %s" % (told, ", ".join(r["id"] for r in fit), fit[0]["id"])]
    return None, listed + ["Noted %s. No message for %s is on the sheet." % (told, value["who"])]


def follow(args, track, data, audience, old, value, today):
    """What goes with a new stage, without being typed: what was sent, and the usual next step and day."""
    stage = next(s for s in track["stages"] if s["id"] == value["stage"])
    moved, message, lines = old is None or old["stage"] != value["stage"], None, []
    if args.sent and "sends" not in stage:
        raise Refused("nothing is sent at the stage %s" % stage["name"])
    if "sends" in stage and (moved or args.sent):
        message, lines = sent(args, track, data, audience, stage, value, today)
        cells = dict(message["cells"]) if message else None
        if cells and "for" in stage["sends"] and value.get("row"):
            cells[stage["sends"]["for"]] = value["row"]
        if cells and cells.get("status") == "draft":
            # what was a draft has now gone out
            cells.update(status="sent", sent_on=today.isoformat())
            if value["sent"]["quoted"]:
                cells.setdefault("open_told", value["sent"]["quoted"])
        if cells and cells != message["cells"]:
            held = data["answers"][stage["sends"]["q"]]["value"]
            lines += write_table(track, data, audience, stage["sends"]["q"],
                        [{"id": r["id"], "cells": cells if r["id"] == message["id"] else dict(r["cells"])} for r in held], args.by, today)
    usual = stage.get("next")
    if moved and usual and args.next is None:
        value["next_step"] = message and message["cells"].get("next_step") or usual["do"]
        value["next_step_by"] = value["next_step_by"] if args.on else (today + datetime.timedelta(days=usual["days"])).isoformat()
        value["next_move"] = args.move or usual["move"]
        lines.append("Next: %s, by %s (the usual; --next changes it)." % (value["next_step"], value["next_step_by"]))
    return lines


def amounted(args, track, data, audience, value):
    """A record whose money counts says how much: the quoted price where there is one, and shown; otherwise it is asked for."""
    stage = next(s for s in track["stages"] if s["id"] == value["stage"])
    if not stage["counts"] or value["amount"] is not None:
        return []
    quoted = None
    if "round" not in track:
        price = t.view(data, audience)["answers"].get("price.amount")
        quoted = (value.get("sent") or {}).get("quoted") or (price["value"] if price else None)
    if not quoted:
        raise Refused("say how much: %s" % command(args, amount="GBP 80000"))
    value["amount"], value["currency"] = quoted["amount"], quoted["currency"]
    return ["No amount given: taken the quoted price %s. --amount changes it." % t.money_text(quoted)]


def one_line_each(args, track, data, value, this=None):
    """In a round a person is one record: a second would count their money twice."""
    if "round" not in track:
        return
    for own in data["audiences"].values():
        for r in own["records"]:
            if r["id"] != this and not r.get("withdrawn") and "erased" not in r and (
                    name_key(r["who"]) == name_key(value["who"]) or value.get("row") and r.get("row") == value["row"]):
                raise Refused('%s is already record %s; change that one: python3 -I TRACK/track.py record change %s %s --amount "GBP 80000"'
                              % (value["who"], r["id"], r["id"], shlex.quote(args.file)))


def not_forgotten(track, data, row):
    if row in t.forgotten(track, data)[0]:
        raise Refused("line %s is of a forgotten person and takes no record; give --who and no --row, and they are on the list as somebody new" % row)


def on_the_list(track, data, audience, value):
    """A name already on the round's list is joined to its line."""
    block = track.get("round")
    held = block and (data["answers"].get(block["list"]) or data["audiences"][audience]["answers"].get(block["list"]))
    if held and not value.get("row"):
        same = [row["id"] for row in held["value"] if name_key(row["cells"].get("name", "")) == name_key(value["who"])]
        if len(same) == 1:
            value["row"] = same[0]


def counts(track, record):
    """Money that counts, or has proof: only the owner lowers it or takes it back."""
    return "proof" in record or next(s for s in track["stages"] if s["id"] == record["stage"])["counts"]


def unproven(track, record):
    stage = next(s for s in track["stages"] if s["id"] == record["stage"])["name"]
    return "%s. It stays %s until the owner records it, or the document is named with  --proof document \"which one\" YYYY-MM-DD" % (claimed(track, record["who"], record["says"]), stage.lower())


def money_is_the_owners(args, track, data, old, new):
    """Money that counts is moved back, altered or taken out only by the owner, with a reason, whoever recorded it.
    Anybody may move it on, from signed to received."""
    if not counts(track, old):
        return
    stages = {s["id"]: s for s in track["stages"]}
    order = list(stages)
    back = order.index(new["stage"]) < order.index(old["stage"]) or stages[old["stage"]]["counts"] and not stages[new["stage"]]["counts"]
    money = (new["amount"], new["currency"]) != (old["amount"], old["currency"])
    swapped = "proof" in old and new["stage"] == old["stage"] and new.get("proof") != old["proof"]
    if (back or money or swapped) and not t.is_owner(data, args.by):
        raise Refused("only %s changes money that counts: ask %s." % (data["owner"], data["owner"]))
    if (back or "proof" in old and "proof" not in new) and not (args.why or "").strip():
        raise Refused("say why, in a few words: %s" % command(args, why="what happened"))


def how():
    """The short command as it can be typed from where we are."""
    path = os.path.relpath(t.HERE / "track")
    path = path if os.sep in path else "." + os.sep + path
    return shlex.quote(path) if os.access(t.HERE / "track", os.X_OK) else "python3 " + shlex.quote(path)


def next_line(track, data, file):
    """One line ready to paste for whoever is next, with the real name in it."""
    tail = "" if os.path.basename(str(file)) == "answers.json" else " --file " + shlex.quote(str(file))
    asked = t.questions_to_us(track, data)
    if asked:
        return '%s answered %s "our answer"%s' % (how(), shlex.quote(asked[0]["who"]), tail)
    still = [r for r in t.open_records(track, data, sorted(data["audiences"])) if "erased" not in r]
    if not still:
        return '%s new "name"%s' % (how(), tail)
    first = sorted(still, key=lambda r: (r["next_move"] != "us", r["since"] if r["next_move"] == "us" else r["next_step_by"] or "9999", r["since"]))[0]
    ids = [s["id"] for s in track["stages"]]
    after = next((s for s in track["stages"][ids.index(first["stage"]) + 1:] if s["open"] or s["counts"]), None)
    if after is None:
        return '%s fix %s --next "the next step"%s' % (how(), shlex.quote(first["who"]), tail)
    proof = ' --proof bank "reference"' if after.get("needs_proof") else ""
    return "%s %s %s%s%s" % (how(), after["id"], shlex.quote(first["who"]), proof, tail)


def version(args, why, value):
    return {"by": args.by, "at": t.moment(), "why": why, "value": value}


def raised(track, data, audience, stage, today):
    """What a move to this stage means for the steps."""
    event = next(s for s in track["stages"] if s["id"] == stage).get("event")
    if not event:
        return []
    due = [d["step"] for d in t.do_event(track, data, [audience], event, today) if d["step"]]
    return ["That is the event %s: %s %s due again." % (event, ", ".join(due), "is" if len(due) == 1 else "are")] if due else []


def described(track, record):
    stage = next(s for s in track["stages"] if s["id"] == record["stage"])["name"]
    return "%s%s" % (stage, ", " + t.money_text({"amount": record["amount"], "currency": record["currency"]}) if record["amount"] is not None else "")


def list_hint(track, data, audience, record):
    """A name that is on the round's list, though the record does not say so."""
    block = track.get("round")
    held = block and data["audiences"][audience]["answers"].get(block["list"])
    if not held or record.get("row"):
        return []
    same = [row["id"] for row in held["value"] if name_key(row["cells"].get("name", "")) == name_key(record["who"])]
    return ['%s is line %s of the list; link them: python3 -I TRACK/track.py record change %s --row %s --why "same one" --by "your name"'
            % (record["who"], same[0], record["id"], same[0])] if same else []


def finished(args, track, data, today, record, lines):
    if "round" in track:
        line = t.round_line(track["round"], data["answers"], t.record_rows(track, [r for own in data["audiences"].values() for r in own["records"]]))
        if line:
            lines.append(t.round_text(line))
    if args.by == t.NOT_NAMED:
        lines.append("Kept as not named. " + (args.unnamed or 'Say once who types here: python3 -I TRACK/track.py me "Name"'))
    last = contact_next(track, data, today, args.file)
    return {"record": record, "contact_next": last}, "\n".join(lines + [last])


def cmd_add(args):
    with t.changing(args.file) as (track, data):
        require(args, data)
        audience, today = t.pick(data, args.audience), t.day(args, data)
        if not (args.who or "").strip():
            raise Refused("say who it is: %s" % command(args, who="name"))
        if args.stage is None and not args.proof:
            args.stage = track["stages"][0]["id"]
        used = {r["id"] for own in data["audiences"].values() for r in own["records"]}
        number = 1
        while "r%d" % number in used:
            number += 1
        says = claim(args, track, data, None)
        stage = next((s for s in track["stages"] if s["id"] == args.stage), None)
        blank = {"id": "r%d" % number, "who": "", "amount": None, "currency": None, "stage": None, "since": today.isoformat(),
                 "next_move": "us" if stage and stage["open"] else "them", "next_step": "", "next_step_by": None}
        value = filled_in(args, track, blank, today)
        if value["stage"] is None:
            raise Refused("say the stage: %s" % command(args, stage=track["stages"][0]["id"]))
        on_the_list(track, data, audience, value)
        not_forgotten(track, data, value.get("row"))
        one_line_each(args, track, data, value)
        told = follow(args, track, data, audience, None, value, today)
        told += amounted(args, track, data, audience, value)
        if says:
            value["says"] = {"stage": says, "by": args.by, "day": today.isoformat()}
            told.append(unproven(track, value))
        record = dict(value, versions=[version(args, args.why or "added", value)])
        data["audiences"][audience]["records"].append(record)
        lines = ["Added %s: %s." % (value["who"], described(track, value))]
        lines += told + raised(track, data, audience, value["stage"], today) + list_hint(track, data, audience, value)
        result = finished(args, track, data, today, value, lines)
    return result


def change_forgotten(args, track, data, audience, record, today):
    """A forgotten person's deal has to stay true: the owner changes its stage, amount and day, and nothing is written about
    the person again. Where a stage asks for proof, the owner's word stands with its day."""
    if not t.is_owner(data, args.by):
        raise Refused("record %s is of a forgotten person: only %s changes it. Ask %s." % (record["id"], data["owner"], data["owner"]))
    said = [option for option, given in (("--who", args.who), ("--next", args.next), ("--move", args.move), ("--row", args.row),
                                         ("--on", args.on), ("--sent", args.sent)) if given is not None]
    if args.proof and len(args.proof) != 1:
        said.append("--proof with more than its day")
    if said:
        raise Refused("record %s is of a forgotten person: only its stage, amount and day change, not %s" % (record["id"], ", ".join(said)))
    stages = {s["id"]: s for s in track["stages"]}
    old = t.value_of(record)
    new = dict(old)
    if args.stage is not None and args.stage != old["stage"]:
        if args.stage not in stages:
            raise Refused("the stage is one of %s" % ", ".join(stages))
        new.update(stage=args.stage, since=today.isoformat(), next_move="them", next_step_by=None)
        new.pop("says", None)
        new.pop("proof", None)
    if args.amount is not None:
        new["amount"], new["currency"] = money(args, args.amount)
    if args.since is not None:
        new["since"] = date(args, "since", args.since)
    if stages[new["stage"]].get("needs_proof"):
        day = date(args, "proof", args.proof[0]) if args.proof else new.get("proof", {}).get("day", new["since"])
        new["proof"] = {"day": day}
    elif args.proof:
        raise Refused("proof belongs to money received, not to %s" % stages[new["stage"]]["name"].lower())
    if stages[new["stage"]]["counts"] and new["amount"] is None:
        raise Refused("say how much: %s" % command(args, amount="GBP 80000"))
    if new == old:
        raise Refused("say what changes: the stage, the amount or the day")
    before, stamp = record["versions"], record["erased"]
    record.clear()
    record.update(new, erased=stamp, versions=before + [{"by": args.by, "at": t.moment(), "value": new, "erased": stamp}])
    moved = new["stage"] != old["stage"]
    line = "Record %s, of a forgotten person: %s%s." % (record["id"], "%s -> %s" % (stages[old["stage"]]["name"], stages[new["stage"]]["name"]) if moved else stages[new["stage"]]["name"],
                                                        ", " + t.money_text({"amount": new["amount"], "currency": new["currency"]}) if new["amount"] is not None else "")
    return new, [line] + (raised(track, data, audience, new["stage"], today) if moved else [])


def cmd_change(args):
    with t.changing(args.file) as (track, data):
        require(args, data)
        audience, record = find(args, data)
        today = t.day(args, data)
        if "erased" in record and not record.get("withdrawn"):
            new, lines = change_forgotten(args, track, data, audience, record, today)
            return finished(args, track, data, today, new, lines)
        if record.get("withdrawn"):
            raise Refused("record %s is %s and is not changed; add a new one: %s" % (record["id"], "withdrawn",
                          'python3 -I TRACK/track.py record add %s --who "name" --stage %s --by %s' % (shlex.quote(args.file), record["stage"], shlex.quote(args.by))))
        old = t.value_of(record)
        says = claim(args, track, data, old)
        new = filled_in(args, track, old, today)
        if args.row is not None and args.row != old.get("row"):
            not_forgotten(track, data, args.row)
        if args.who is not None or args.row is not None:
            one_line_each(args, track, data, new, record["id"])
        told = follow(args, track, data, audience, old, new, today)
        told += amounted(args, track, data, audience, new)
        money_is_the_owners(args, track, data, old, new)
        if says:
            new["says"] = {"stage": says, "by": args.by, "day": today.isoformat()}
            told.append(unproven(track, new))
        if new == old:
            raise Refused("say what changes, such as the stage or the next step: %s" % command(args, next="the next step"))
        before = record.get("versions") or [{"by": data["owner"], "at": t.moment(), "why": "as found", "value": old}]
        record.clear()
        what = ", ".join(sorted(k.replace("_", " ") for k in set(old) | set(new) if old.get(k) != new.get(k)))
        record.update(new, versions=before + [version(args, args.why or "changed " + what, new)])
        if new["stage"] != old["stage"]:
            names = {s["id"]: s["name"] for s in track["stages"]}
            lines = ["%s: %s -> %s." % (new["who"], names[old["stage"]], names[new["stage"]])] + told + raised(track, data, audience, new["stage"], today)
        else:
            lines = ([] if says else ["%s: changed %s." % (new["who"], what)]) + told
        result = finished(args, track, data, today, new, lines + list_hint(track, data, audience, new))
    return result


def cmd_withdraw(args):
    with t.changing(args.file) as (track, data):
        require(args, data)
        _, record = find(args, data)
        if record.get("withdrawn"):
            raise Refused("record %s is withdrawn already; this shows it: python3 -I TRACK/track.py record list %s --all" % (record["id"], shlex.quote(args.file)))
        if "erased" in record and not t.is_owner(data, args.by):
            raise Refused("record %s is of a forgotten person: only %s withdraws it. Ask %s." % (record["id"], data["owner"], data["owner"]))
        old = t.value_of(record)
        before = record.get("versions") or [{"by": data["owner"], "at": t.moment(), "why": "as found", "value": old}]
        if counts(track, old) and not t.is_owner(data, args.by):
            raise Refused("only %s withdraws a record of money that counts. Ask %s." % (data["owner"], data["owner"]))
        if not t.is_owner(data, args.by) and args.by != before[0]["by"]:
            raise Refused("only %s, or whoever added it, withdraws a record. Ask %s." % (data["owner"], data["owner"]))
        new = dict(old, withdrawn=True)
        said = version(args, args.why, new)
        if "erased" in record:
            # nothing is written about a forgotten person, the reason included
            del said["why"]
            said["erased"] = record["erased"]
        record.update(new, versions=before + [said])
        today = t.day(args, data)
        result = finished(args, track, data, today, new, ["%s: withdrawn. It counts nowhere; record list --all still shows it." % new.get("who", "Record %s, of a forgotten person" % new["id"])])
    return result


# what erasing a person leaves as it is: the business's own particulars. Everything else in the file is gone through
NOT_SCRUBBED = ("format", "track", "business", "owner", "zone", "created")
# what holds ids, stored choices and days, never words about a person
NOT_WORDS = ("id", "q", "line", "field", "asked_as", "row", "stage", "status", "role", "kind", "seen_in", "currency", "path",
             "next_move", "audience", "date", "when", "day", "at", "since")


def stored_ids(track, data):
    """Every choice and id: a field that holds exactly one of them is not words."""
    found = {s["id"] for s in track["stages"]} | set(t.questions(track))
    for q in t.questions(track).values():
        found.update(c["id"] for c in q.get("choices", []))
        found.update(c["id"] for column in q.get("columns", []) for c in column.get("choices", []))

    def lines(value):
        if isinstance(value, dict):
            found.update(v for k, v in value.items() if k in ("id", "line", "row") and isinstance(v, str))
            value = list(value.values())
        for v in value if isinstance(value, list) else []:
            lines(v)

    lines(data)
    return found


def scrub(value, pattern, word, ids, places, path="", exact=False):
    """A copy with the name replaced in words; places gets (where, the text) for each one."""
    if isinstance(value, str):
        if exact and value in ids or not pattern.spans(value):
            return value
        places.append((path, value))
        return pattern.sub(word, value)
    if isinstance(value, list):
        return [scrub(x, pattern, word, ids, places, "%s.%s" % (path, x.get("id", n) if isinstance(x, dict) else n), exact) for n, x in enumerate(value)]
    if isinstance(value, dict):
        # in a line's cells and in what is proposed, a field may hold a choice or a line's id
        return {k: x if not exact and k in NOT_WORDS and not isinstance(x, (dict, list))
                else scrub(x, pattern, word, ids, places, "%s.%s" % (path, k) if path else k, exact or k in ("cells", "value", "from", "to"))
                for k, x in value.items()}
    return value


def names_held(track, data):
    """What the fields that hold a person's name hold. A title or a message is not one of them."""
    fields = t.person_columns(track)
    names = [r["who"] for own in data["audiences"].values() for r in own["records"] if "erased" not in r]
    for qid, column in fields:
        lines = []
        for box in [data] + list(data["audiences"].values()):
            held = box["answers"].get(qid)
            lines += [row["cells"] for row in held["value"]] if held else []
        for p in data.get("proposals", []) + data.get("declined", []):
            if p["q"] == qid and p["field"] == column:
                lines.append({column: p["value"]})
            elif p["q"] == qid and p["field"] is None and isinstance(p["value"], dict):
                lines.append(p["value"])
        names += [cells[column] for cells in lines if isinstance(cells.get(column), str)]
    return names


def forget_replaced(track, data, word):
    """What a mark keeps of a replaced value goes where it came from a forgotten person's line, or named them: it could
    hold what was written about them. The line then waits as it does where what was replaced was never kept."""
    people, lines = t.forgotten(track, data)
    lists = {qid for qid, _ in t.person_columns(track)}
    for box in [data] + list(data["audiences"].values()):
        held = {(qid, r["id"]) for qid in lists for r in box["answers"].get(qid, {}).get("value", [])}
        for record in box["confirmations"].values():
            for mark in record.get("stale", {}).values():
                places = [tuple(place.split("#")[:2]) for place in mark.get("waited_on", []) if "#" in place]
                theirs = any(qid in lists and ((qid, line) in lines or line in people or held and (qid, line) not in held) for qid, line in places)
                if "replaced" in mark and (theirs or word in json.dumps(mark["replaced"])):
                    del mark["replaced"]
                    mark["why"] = mark["why"].partition(" (")[0] + "."


def clear_old_words(track, data):
    """A file an earlier version erased somebody in still holds the words: they go on reading, and that is no change."""
    if not t.forgotten(track, data)[1]:
        return
    trial = json.loads(json.dumps(data))
    clear_words(track, trial)
    if trial != data:
        before = standing_on(track, data)
        clear_words(track, data)
        carry_over(track, data, before)


def clear_words(track, data):
    """Forgotten means the words go too: the free text on a forgotten person's own lines, and on messages to them, is
    cleared, with what was quoted there. Numbers, dates and choices stay."""
    lines = t.forgotten(track, data)[1]
    links = {(r["q"], r["column"]) for s in track["steps"] for r in s["rules"] if r["kind"] == "refers"}
    links |= set(t.person_columns(track))
    for qid, q in t.questions(track).items():
        words = [c["id"] for c in q.get("columns", []) if c["type"] == "text" and "row_of" not in c and (qid, c["id"]) not in links]
        for box in [data] + list(data["audiences"].values()):
            for row in box["answers"].get(qid, {}).get("value", []) if words else []:
                if (qid, row["id"]) in lines:
                    for column in words:
                        row["cells"].pop(column, None)
                    if "past" in row:
                        row["past"] = [h for h in row["past"] if h["field"] not in words]
                    for item in row.get("evidence", []):
                        item["quote"] = ""


def strings(value, path=""):
    """(where, the text) of everything written in a file, the names of fields too."""
    if isinstance(value, str):
        yield path, value
    elif isinstance(value, dict):
        for k, x in value.items():
            yield path, k
            yield from strings(x, "%s.%s" % (path, k) if path else k)
    elif isinstance(value, list):
        for n, x in enumerate(value):
            yield from strings(x, "%s.%s" % (path, x.get("id", n) if isinstance(x, dict) else n))


def where_named(named, data):
    """Where the answers file still holds the name. The business's own particulars are not a person's, and an id is no name."""
    found = [path for path, text in strings({k: v for k, v in data.items() if k not in NOT_SCRUBBED}) if named.spans(text)]
    return list(dict.fromkeys(path for path in found if ".versions." not in path))


def names_them(named, path):
    """Whether a file beside the answers file holds the name, however it is written there."""
    text = path.read_text(encoding="utf-8", errors="replace")
    try:
        return any(named.spans(x) for _, x in strings(json.loads(text)))
    except (ValueError, RecursionError):
        return bool(named.spans(text))


def beside(named, folder, answers):
    """(the files beside the answers file that name them, the ones that could not be read), by where they are in the folder."""
    found, unread = [], []
    for sub in ("", "receipts"):
        try:
            names = sorted(os.listdir(str(folder / sub)))
        except FileNotFoundError:
            continue
        except OSError:
            unread.append(sub or ".")
            continue
        for path in (folder / sub / name for name in names if name.endswith(".json") or name.startswith(".track-")):
            try:
                if path == answers:
                    continue
                if not path.is_file():
                    raise OSError("not a file")
                if names_them(named, path):
                    found.append(path.relative_to(folder).as_posix())
            except OSError:
                unread.append(path.relative_to(folder).as_posix())
    return found, unread


def closest(who, names):
    """The names most like this one, for the owner to choose from: by spelling without accents, or by a word they share."""
    def plain(name):
        return "".join(c for c in unicodedata.normalize("NFKD", name_key(name)) if not unicodedata.combining(c))

    held = {plain(n): n for n in sorted(names) if not re.fullmatch(r"forgotten person \d+", n)}
    wanted = set(plain(who).split())
    shared = [n for key, n in held.items() if wanted & set(key.split())]
    alike = [held[key] for key in difflib.get_close_matches(plain(who), held, n=3)]
    return list(dict.fromkeys(alike + shared))[:5]


def to_read(data, who):
    """Where a part of the name is still written: nobody but the owner can tell whether it means this person."""
    parts = [part for part in name_key(who).split() if len(part) > 2]
    if not parts:
        return []
    found = []
    scrub({k: v for k, v in data.items() if k not in NOT_SCRUBBED}, Named(parts), "", (), found)
    places = []
    for path, _ in found:
        answer = re.search(r"answers\.(.+?)\.(value|evidence|guess|source)(?:\.([^.]+))?(\.|$)", path)
        record = re.search(r"records\.([^.]+)", path)
        if record:
            path = record[1]
        elif answer:
            line = answer[3] if answer[2] == "value" and answer[4] else None
            path = answer[1] + ("#" + line if line else "")
        if ".versions." not in path and path not in places:
            places.append(path)
    return places


def standing_on(track, data):
    """What every confirmation and waiver stands on now, to carry them over a change of words only."""
    out = {}
    for name in data["audiences"]:
        seen = t.view(data, name, track)
        for step in track["steps"]:
            record = seen["confirmations"].get(step["id"])
            if record:
                out[name, "step", step["id"]] = t.used_by(track, seen, step)
                out.update({(name, "stale", step["id"], key): t.mark_now(track, seen["answers"], key) for key in record.get("stale", {})})
        for rule, waiver in seen["waived"].items():
            out[name, "waiver", rule] = {q: (h, value_hash(seen["answers"][q]) if q in seen["answers"] else "") for q, h in t.hashes(seen, waiver["covered"]).items()}
    return out


def carry_over(track, data, before):
    after = standing_on(track, data)
    for name in data["audiences"]:
        seen = t.view(data, name, track)
        for key, was in before.items():
            if key[0] != name:
                continue
            if key[1] == "step":
                used, now = seen["confirmations"][key[2]]["used"], after.get(key, {})
                used.update({k: now[k] for k in list(used) if k in now and used[k] == was.get(k)})
            elif key[1] == "stale":
                mark = seen["confirmations"][key[2]].get("stale", {}).get(key[3])
                if mark and was and mark["was"] in was and after.get(key):
                    mark["was"] = after[key][was.index(mark["was"])]
            else:
                covered = seen["waived"][key[2]]["covered"]
                covered.update({k: after[key][k][was[k].index(covered[k])] for k in list(covered) if covered[k] in was.get(k, ())})


def cmd_erase(args):
    """A person is forgotten: the sums stay, the name and the free text about them go. Everything is read and made ready
    before anything is written; the receipts go first, so that where a write fails the same command finishes the job."""
    import runs
    with t.locked(args.file):
        track, data = t.load(args.file)
        name, why = (args.by, None) if args.by else t.typing(args.file)
        who = args.who.strip()
        if not t.is_owner(data, name):
            raise Refused("%sonly %s has a person forgotten: ask %s." % (why + " And " if why else "", data["owner"], data["owner"]))
        if not name_key(who) or Named([who]).spans(data["owner"]):
            raise Refused("say whose name, other than the owner's: python3 -I TRACK/track.py record erase \"name\" %s" % shlex.quote(args.file))
        names = names_held(track, data)
        longer = sorted({n for n in names if name_key(n) != name_key(who) and Named([who]).spans(n)})
        if longer:
            raise Refused("%s is also part of another name (%s): say the whole name of the one person." % (who, ", ".join(longer)))
        # one word only in the spelling their name is written in, so that "will" survives a person called Will; a name of
        # several words in any spelling
        spellings = sorted({n for n in names if name_key(n) == name_key(who)}) or [who]
        one = len(name_key(who).split()) == 1
        pattern = Named(spellings, cased=one)
        alike = Named(spellings)  # for finding the person, and for saying where the name may still stand
        # never a number again: above the highest in the file, and above the erasures its records remember
        erasures = {r["erased"]["at"] for own in data["audiences"].values() for r in own["records"] if "erased" in r}
        number = 1 + max([len(erasures)] + [int(n) for n in re.findall(r"forgotten person (\d+)", json.dumps(data))])
        word = "forgotten person %d" % number
        places, ids = [], stored_ids(track, data)
        scrub({k: v for k, v in data.items() if k not in NOT_SCRUBBED}, pattern, word, ids, places)
        here = len([where for where, _ in places if ".versions." not in where])
        folder, answers = Path(args.file).resolve().parent, Path(args.file).resolve()
        still, unread = beside(alike, folder, answers)
        nowhere, written = not places and not still, []
        if not places:
            close = closest(who, names)
            close = " The closest names here: %s. Say which one you mean." % ", ".join(close) if close else ""
            if not args.yes:
                raise Refused('nothing here is called "%s", so nothing is forgotten.%s%s%s' % (
                    who, close, " Files beside this one name them: %s. If that is the name, add --yes." % ", ".join(still) if still else
                    " If that is the name, and only a run still open holds it, add --yes.",
                    " These could not be read, please look yourself: %s." % ", ".join(unread) if unread else ""))
        if one and not args.yes:
            lines = []
            for where, text in places:
                start, end = pattern.spans(text)[0]
                if ".versions." not in where:
                    lines.append("  %s: %s" % (where, " ".join(text[max(0, start - 30):end + 30].split())))
            raise Refused("%s is one word, so look first. These places change:\n%s\nThen: python3 -I TRACK/track.py record erase %s %s%s --yes" % (
                who, "\n".join(lines), shlex.quote(who), shlex.quote(args.file), " --by " + shlex.quote(args.by) if args.by else ""))
        records, gone, receipts = 0, [], []
        if places:
            before = standing_on(track, data)
            gone = [p["id"] for p in data.get("proposals", []) if pattern.spans(json.dumps(p["value"], ensure_ascii=False))]
            data["proposals"] = [p for p in data.get("proposals", []) if p["id"] not in gone]
            stamp = {"by": name, "at": t.moment()}
            for own in data["audiences"].values():
                for r in own["records"]:
                    versions = r.get("versions") or [{"by": data["owner"], "at": t.moment(), "why": "as found", "value": t.value_of(r)}]
                    if "erased" in r or not any(name_key(v["value"].get("who", "")) == name_key(who) for v in versions):
                        continue
                    records += 1
                    for held in [r] + [v["value"] for v in versions]:
                        for key in ("who", "next_step"):
                            held.pop(key, None)
                        if "proof" in held:
                            held["proof"] = {"day": held["proof"]["day"]}
                    for v in versions:
                        v.pop("why", None)
                        v["erased"] = stamp
                    r.update(erased=stamp, versions=versions)
            data.update(scrub({k: v for k, v in data.items() if k not in NOT_SCRUBBED}, pattern, word, ids, []))
            gone = sorted(gone + t.clear_forgotten(track, data))
            forget_replaced(track, data, word)
            clear_words(track, data)
            carry_over(track, data, before)
        if not nowhere:
            receipts = runs.forget_in_open_runs(track, data, folder)
        if places:
            trial = json.loads(json.dumps(data))  # what cannot be saved is refused before any receipt is touched
            t.check_answers(track, trial)
            t.drop_marks(track, trial)
            t.rendered(trial, track["limits"]["file"])
        for path, receipt in receipts:
            runs.save_receipt(path, receipt)
            written.append(path.relative_to(folder).as_posix())
        if places:
            t.save(track, args.file, data)
        # everything said is formed here, after the last write, from the files as they now are and what was really written
        if not nowhere:
            still, unread = beside(alike, folder, answers)
        if nowhere:
            lines = ['Found nowhere: nobody called "%s" is written in this file or in the files beside it%s, so nothing is changed. '
                     'If you erased them before, that is good news.%s' % (who, " that could be read" if unread else "", close)]
        elif not places:
            lines = ['"%s" is not written in the answers file, which is unchanged.' % who]
        else:
            lines = ["%s is forgotten: %d record(s), the words on their own lines, and the name everywhere else in the file (%d place%s). The sums stay."
                     % (who, records, here, "" if here == 1 else "s")]
            # the file itself, read once more as it was saved
            left = where_named(alike, data)
            if left:
                lines.append("The name, or a word spelled like it, still stands in this file at: %s. Read these and change them yourself." % ", ".join(left))
            read = to_read(data, who)
            if read:
                lines.append("Please read these yourself: %s." % ", ".join(read))
        if written:
            lines.append("Rewritten, so that a run keeps nothing of what it was given: %s." % ", ".join(written))
        if still:
            lines.append("These files still name them: %s. You can delete them." % ", ".join(still))
        if unread:
            lines.append("These could not be read, please look yourself: %s." % ", ".join(unread))
        if places:
            if gone:
                lines.append("Dropped, as they were about this person: %s." % ", ".join("p%d" % number for number in gone))
            lines.append("Text that calls them something else is not found.")
    return {"records": records, "files": still}, "\n".join(lines)


def cmd_list(args):
    track, data = t.load(args.file)
    today = t.day(args, data)
    rows, lines = [], []
    for name in [t.pick(data, args.audience)] if args.audience else sorted(data["audiences"]):
        for r in data["audiences"][name]["records"]:
            if r.get("withdrawn") and not args.all:
                continue
            shown = t.in_force([{k: v for k, v in r.items() if k != "withdrawn"}])[0]
            rows.append(dict(shown, audience=name, withdrawn=bool(r.get("withdrawn"))))
            then = "; next: %s%s" % (shown["next_step"], " by " + shown["next_step_by"] if shown["next_step_by"] else "") if shown["next_step"] else ""
            lines.append("%-5s %-24s %s, since %s%s%s" % (shown["id"], shown["who"], described(track, shown), shown["since"], then, " (withdrawn)" if r.get("withdrawn") else ""))
    last = contact_next(track, data, today, args.file)
    return {"records": rows, "contact_next": last}, "\n".join((lines or ["No records yet."]) + [last])


def questions_command(args):
    """A question somebody asked us, and our answer to it, without editing a table."""
    with t.changing(args.file) as (track, data):
        block = track.get("questions_to_us")
        if not block:
            raise Refused("the track %s keeps no list of questions to us" % track["id"])
        name, why = (args.by, None) if args.by else t.typing(args.file)
        today, by, qid = t.day(args, data), name or t.NOT_NAMED, block["q"]
        audience = t.pick(data, args.audience or sorted(data["audiences"])[0])
        held = data["answers"].get(qid)
        rows = [{"id": r["id"], "cells": dict(r["cells"])} for r in held["value"]] if held else []
        again = "python3 -I TRACK/track.py question %s %s --who %s " % (args.verb, shlex.quote(args.file), shlex.quote(args.who or "name"))
        if not (args.who or "").strip():
            raise Refused('say who it is: %s' % again)
        if args.verb == "add":
            if not (args.asks or "").strip() or args.changes not in ("yes", "no"):
                raise Refused('say what they ask, and whether the answer changes what others may be told: %s--asks "their question" --changes no' % again)
            number = t.next_number(t.named_ids(track, data, audience, t.questions(track)[qid]), "q")
            rows.append({"id": "q%d" % number, "cells": {"asked_on": today.isoformat(), "who": args.who, "question": args.asks, "status": "waiting", "changes": args.changes}})
            lines = ["Question from %s written down." % args.who] + (["New approaches wait until it is answered."] if args.changes == "yes" else [])
        else:
            waiting = [r for r in rows if r["cells"].get("status") != "answered" and name_key(r["cells"].get("who", "")) == name_key(args.who)]
            if not waiting:
                raise Refused("no question from %s is waiting; status lists them: python3 -I TRACK/track.py status %s" % (args.who, shlex.quote(args.file)))
            if not (args.answer or "").strip():
                raise Refused('say what we answered: %s--answer "our answer"' % again)
            cells, theirs = waiting[0]["cells"], (qid, waiting[0]["id"]) in t.forgotten(track, data)[1]
            # of a forgotten person's question it is noted that it was answered, and no words
            cells.update(status="answered", answered_on=today.isoformat(), **({} if theirs else {"answer": args.answer}))
            lines = ["%s: answered%s" % (cells["who"], ". No words are written about them, so your answer is not kept" if theirs
                                         else " " + cells.get("question", waiting[0]["id"]))]
        lines += write_table(track, data, audience, qid, rows, by, today)
        if why:
            lines.append("Kept as not named. " + why)
        last = contact_next(track, data, today, args.file)
    return {"contact_next": last}, "\n".join(lines + [last])


def add_erase(verbs):
    p = verbs.add_parser("erase", help="forget a person: the sums stay, the name goes")
    p.set_defaults(run=cmd_erase)
    p.add_argument("who", help="their name")
    p.add_argument("answers_file", nargs="?", help="the answers file, or give it as --file")
    p.add_argument("--file", default="answers.json")
    p.add_argument("--json", action="store_true")
    p.add_argument("--today", help="the day to work with, YYYY-MM-DD; default: today where the business is")
    p.add_argument("--by", help="the owner")
    p.add_argument("--yes", action="store_true", help="for a name of one word, after reading the places it changes")


def add_commands(sub):
    asked = sub.add_parser("question", help="a question somebody asked us, and our answer").add_subparsers(dest="verb", required=True)
    for verb, help_text in (("add", "write it down"), ("answer", "the oldest one from this person")):
        p = asked.add_parser(verb, help=help_text)
        p.set_defaults(run=questions_command)
        p.add_argument("answers_file", nargs="?", help="the answers file, or give it as --file")
        p.add_argument("--file", default="answers.json")
        p.add_argument("--json", action="store_true")
        p.add_argument("--today", help="the day to work with, YYYY-MM-DD; default: today where the business is")
        p.add_argument("--audience", help="which audience, when there are several")
        p.add_argument("--who", help="who asked")
        p.add_argument("--by", help="who is writing this; default: whoever  track.py me  named")
        if verb == "add":
            p.add_argument("--asks", help="their question")
            p.add_argument("--changes", help="yes or no: does the answer change what others may be told")
        else:
            p.add_argument("--answer", help="what we answered")
    top = sub.add_parser("record", help="add, change, withdraw or list records")
    verbs = top.add_subparsers(dest="verb", required=True)
    add_erase(verbs)
    for verb, run, help_text in (("add", cmd_add, "a new record"), ("change", cmd_change, "a new version of a record"),
                                 ("withdraw", cmd_withdraw, "a record written by mistake"), ("list", cmd_list, "the records")):
        p = verbs.add_parser(verb, help=help_text)
        p.set_defaults(run=run)
        p.add_argument("--json", action="store_true")
        p.add_argument("--today", help="the day to work with, YYYY-MM-DD; default: today where the business is")
        if verb in ("change", "withdraw"):
            p.add_argument("which", help="the record's id, or its name")
        p.add_argument("answers_file", nargs="?", help="the answers file, or give it as --file")
        p.add_argument("--file", default="answers.json")
        p.add_argument("--audience", help="which audience, when there are several")
        if verb == "list":
            p.add_argument("--all", action="store_true", help="withdrawn ones too")
            continue
        p.add_argument("--by", help="who is doing this; default: whoever  track.py me  named. An agent gives its own name")
        p.add_argument("--why", help="in a few words; needed to withdraw")
        if verb == "withdraw":
            continue
        p.add_argument("--who", help="who it is")
        p.add_argument("--stage", help="one of the track's stages")
        p.add_argument("--amount", help='as "GBP 80000"')
        p.add_argument("--row", help="its line in the round's list")
        p.add_argument("--next", help="the next step")
        p.add_argument("--move", help="us or them: who moves next")
        p.add_argument("--on", help="the day of the next step")
        p.add_argument("--sent", help="the id of the message that went out, when several fit")
        p.add_argument("--since", help="the day it reached this stage; default: today")
        p.add_argument("--proof", nargs="+", metavar="WHERE REFERENCE [DAY]", help="for money received: where it was seen (%s), its reference, and the day if not today; for a signature: document and which one" % ", ".join(SEEN))
