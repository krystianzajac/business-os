"""Adding, changing and withdrawing a record by command, so that nobody edits the answers file by hand.

Nothing is overwritten: each change is a version with who, when and why, and the newest is the record. Every command
ends by naming who to contact next and why. Reading is track.in_force, here as everywhere."""
import datetime
import decimal
import json
import os
import re
import shlex
from pathlib import Path

import track as t
from rules import BIG, Refused, as_date, value_hash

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
        found = [x for x in held if not x[1].get("withdrawn") and x[1].get("who", "").casefold() == args.which.strip().casefold()]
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
    same = [row["id"] for row in rows if str(row["cells"].get("name", "")).casefold() == value["who"].casefold()]
    if same:
        value["row"] = same[0] if len(same) == 1 else value.get("row")
        return []
    number = 1
    while "i%d" % number in {r["id"] for r in rows}:
        number += 1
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
    rows = answer["value"] if answer else []
    # a message may name them by their line in the list or, written before they were on it, by name
    theirs = {value.get("row"), value["who"].casefold()} - {None}
    fit = [r for r in rows if ("kinds" not in sends or r["cells"].get("kind") in sends["kinds"])
           and ("for" not in sends or str(r["cells"].get(sends["for"], "")) in theirs or str(r["cells"].get(sends["for"], "")).casefold() in theirs)]
    if args.sent:
        fit = [r for r in rows if r["id"] == args.sent]
        if not fit:
            raise Refused("no message %s is on the sheet; it has %s" % (args.sent, ", ".join(r["id"] for r in rows) or "none"))
        to = str(fit[0]["cells"].get(sends.get("for"), ""))
        if "for" in sends and to not in theirs and to.casefold() not in theirs:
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
                    r["who"].casefold() == value["who"].casefold() or value.get("row") and r.get("row") == value["row"]):
                raise Refused('%s is already record %s; change that one: python3 -I TRACK/track.py record change %s %s --amount "GBP 80000"'
                              % (value["who"], r["id"], r["id"], shlex.quote(args.file)))


def on_the_list(track, data, audience, value):
    """A name already on the round's list is joined to its line."""
    block = track.get("round")
    held = block and (data["answers"].get(block["list"]) or data["audiences"][audience]["answers"].get(block["list"]))
    if held and not value.get("row"):
        same = [row["id"] for row in held["value"] if str(row["cells"].get("name", "")).casefold() == value["who"].casefold()]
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
    same = [row["id"] for row in held["value"] if str(row["cells"].get("name", "")).casefold() == record["who"].casefold()]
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


def cmd_change(args):
    with t.changing(args.file) as (track, data):
        require(args, data)
        audience, record = find(args, data)
        today = t.day(args, data)
        if "erased" in record or record.get("withdrawn"):
            raise Refused("record %s is %s and is not changed; add a new one: %s" % (record["id"], "of a forgotten person" if "erased" in record else "withdrawn",
                          'python3 -I TRACK/track.py record add %s --who "name" --stage %s --by %s' % (shlex.quote(args.file), record["stage"], shlex.quote(args.by))))
        old = t.value_of(record)
        says = claim(args, track, data, old)
        new = filled_in(args, track, old, today)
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
        if record.get("withdrawn") or "erased" in record:
            raise Refused("record %s is %s already; this shows it: python3 -I TRACK/track.py record list %s --all" % (record["id"], "withdrawn" if record.get("withdrawn") else "forgotten", shlex.quote(args.file)))
        old = t.value_of(record)
        before = record.get("versions") or [{"by": data["owner"], "at": t.moment(), "why": "as found", "value": old}]
        if counts(track, old) and not t.is_owner(data, args.by):
            raise Refused("only %s withdraws a record of money that counts. Ask %s." % (data["owner"], data["owner"]))
        if not t.is_owner(data, args.by) and args.by != before[0]["by"]:
            raise Refused("only %s, or whoever added it, withdraws a record. Ask %s." % (data["owner"], data["owner"]))
        new = dict(old, withdrawn=True)
        record.update(new, versions=before + [version(args, args.why, new)])
        today = t.day(args, data)
        result = finished(args, track, data, today, new, ["%s: withdrawn. It counts nowhere; record list --all still shows it." % new["who"]])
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
        if exact and value in ids or not pattern.search(value):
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
    fields = [(track["round"]["list"], "name")] if "round" in track else []
    fields += [(track["questions_to_us"]["q"], "who")] if "questions_to_us" in track else []
    fields += [(s["sends"]["q"], s["sends"]["for"]) for s in track["stages"] if "for" in s.get("sends", {})]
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
                mark = seen["confirmations"][key[2]]["stale"][key[3]]
                if was and mark["was"] in was and after.get(key):
                    mark["was"] = after[key][was.index(mark["was"])]
            else:
                covered = seen["waived"][key[2]]["covered"]
                covered.update({k: after[key][k][was[k].index(covered[k])] for k in list(covered) if covered[k] in was.get(k, ())})


def cmd_erase(args):
    """A person is forgotten: the sums stay, the name and the free text about them go."""
    with t.changing(args.file) as (track, data):
        name, why = (args.by, None) if args.by else t.typing(args.file)
        who = args.who.strip()
        if not t.is_owner(data, name):
            raise Refused("%sonly %s has a person forgotten: ask %s." % (why + " And " if why else "", data["owner"], data["owner"]))
        if not who or re.search(r"(?<!\w)%s(?!\w)" % re.escape(who), data["owner"], re.IGNORECASE):
            raise Refused("say whose name, other than the owner's: python3 -I TRACK/track.py record erase \"name\" %s" % shlex.quote(args.file))
        whole = r"(?<!\w)(?:%s)(?!\w)"
        names = names_held(track, data)
        longer = sorted({n for n in names if n.casefold() != who.casefold() and re.search(whole % re.escape(who), n, re.IGNORECASE)})
        if longer:
            raise Refused("%s is also part of another name (%s): say the whole name of the one person." % (who, ", ".join(longer)))
        # one word only in the spelling their name is written in, so that "will" survives a person called Will; a name of
        # several words in any spelling
        spellings = sorted({n for n in names if n.casefold() == who.casefold()}) or [who]
        pattern = re.compile(whole % "|".join(re.escape(n) for n in spellings), re.IGNORECASE if len(who.split()) > 1 else 0)
        number = 1 + len(set(re.findall(r"forgotten person (\d+)", json.dumps(data))))
        word = "forgotten person %d" % number
        places, ids = [], stored_ids(track, data)
        scrub({k: v for k, v in data.items() if k not in NOT_SCRUBBED}, pattern, word, ids, places)
        if len(who.split()) == 1 and not args.yes:
            lines = []
            for where, text in places:
                found = pattern.search(text)
                if ".versions." not in where:
                    lines.append("  %s: %s" % (where, " ".join(text[max(0, found.start() - 30):found.end() + 30].split())))
            raise Refused("%s is one word, so look first. These places change:\n%s\nThen: python3 -I TRACK/track.py record erase %s %s%s --yes" % (
                who, "\n".join(lines), shlex.quote(who), shlex.quote(args.file), " --by " + shlex.quote(args.by) if args.by else ""))
        before = standing_on(track, data)
        stamp = {"by": name, "at": t.moment()}
        records = 0
        for own in data["audiences"].values():
            for r in own["records"]:
                versions = r.get("versions") or [{"by": data["owner"], "at": t.moment(), "why": "as found", "value": t.value_of(r)}]
                if "erased" in r or not any(v["value"].get("who", "").casefold() == who.casefold() for v in versions):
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
        carry_over(track, data, before)
        folder = Path(args.file).resolve().parent
        still = sorted(p.relative_to(folder).as_posix() for p in list(folder.glob("*.json")) + list(folder.glob("receipts/*.json"))
                       if p != Path(args.file).resolve() and pattern.search(p.read_text(encoding="utf-8", errors="replace")))
        lines = ["%s is forgotten: %d record(s), and the name everywhere else in the file. The sums stay." % (who, records)]
        if still:
            lines.append("These files still name them and are not changed; you can delete them: %s." % ", ".join(still))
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
            number = 1
            while "q%d" % number in {r["id"] for r in rows}:
                number += 1
            rows.append({"id": "q%d" % number, "cells": {"asked_on": today.isoformat(), "who": args.who, "question": args.asks, "status": "waiting", "changes": args.changes}})
            lines = ["Question from %s written down." % args.who] + (["New approaches wait until it is answered."] if args.changes == "yes" else [])
        else:
            waiting = [r for r in rows if r["cells"].get("status") != "answered" and str(r["cells"].get("who", "")).casefold() == args.who.strip().casefold()]
            if not waiting:
                raise Refused("no question from %s is waiting; status lists them: python3 -I TRACK/track.py status %s" % (args.who, shlex.quote(args.file)))
            if not (args.answer or "").strip():
                raise Refused('say what we answered: %s--answer "our answer"' % again)
            waiting[0]["cells"].update(status="answered", answer=args.answer, answered_on=today.isoformat())
            lines = ["%s: answered %s" % (waiting[0]["cells"]["who"], waiting[0]["cells"]["question"])]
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
