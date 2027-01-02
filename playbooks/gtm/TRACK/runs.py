"""Skills, task packs and runs: what an agent is handed, what came back, and the receipt for both."""
import datetime
import json
import os
import re
import secrets
import shlex
from pathlib import Path

import track as t
from rules import BIG, Refused, answer_hash, as_date, decide, is_money, portable, sha, shape

KINDS = ("publish", "send", "answer", "follow_up", "run_ads", "spend")
MESSAGES = ("send", "follow_up")  # what counts towards the daily maximum; an answer to a buyer who wrote does not
LINK = re.compile(r"\[([^\]]*)\]\([^)]*\)")


def section(text, heading):
    """One "## heading" section of a form, without the rest."""
    return "## " + heading + text.split("\n## " + heading, 1)[1].split("\n## ", 1)[0]


def parts(step):
    return [step["skill"]["path"]] + step["skill"]["with"]


def in_repository():
    """A copy of the whole repository, as opposed to the release ZIP, which holds the skill files and not recipes/."""
    return t.HERE == t.REPO / "playbooks/gtm/TRACK" and (t.REPO / "recipes").is_dir()


def skills_file(track):
    path = t.track_path(track["id"])
    return t.HERE / "skills" / ("sales.json" if path == t.HERE / "track.json" else path.name)


def from_recipes(step):
    text = ""
    for part in parts(step):
        path, _, heading = part.partition("#")
        body = (t.REPO / path).read_text(encoding="utf-8")
        body = section(body, heading) if heading else body
        text += "===== %s =====\n%s\n" % (path, LINK.sub(r"\1", body).strip("\n"))
    if "sending" in step["skill"]:
        text += "===== Sending =====\n%s\n" % step["skill"]["sending"]
    if "no_web" in step["skill"]:
        text += "===== Without web access =====\n%s\n" % step["skill"]["no_web"]
    text += "===== Your name =====\nWhen you write with the record or question commands, always add --by and your own name.\n"
    name = step["skill"]["name"]
    title = (t.REPO / "recipes" / name / "RECIPE.md").read_text(encoding="utf-8").split("\n", 1)[0]
    version = title.rsplit("(", 1)[-1].rstrip(")") if "(" in title else "unversioned"
    return {"name": name, "version": version, "sha256": sha(text.encode("utf-8")), "text": text}


def skill_bundle(track, step):
    """The whole text an agent gets for a step, in one piece, with no link that has to be opened."""
    if in_repository():
        return from_recipes(step)
    file = skills_file(track)
    held = json.loads(file.read_text(encoding="utf-8"))["steps"] if file.is_file() else []
    item = next((x for x in held if x["id"] == step["id"]), None)
    if item is None:
        raise Refused("skills/%s has no text for the step %s" % (file.name, step["id"]))
    if sha(item["text"].encode("utf-8")) != item["sha256"]:
        raise Refused("skills/%s: the text for %s does not match its fingerprint" % (file.name, step["id"]))
    return {"name": item["skill"], "version": item["version"], "sha256": item["sha256"], "text": item["text"]}


def skill_file_texts():
    """Each track's skill file as the repository's recipes and forms give it."""
    out = {}
    for name in t.track_files():
        track = t.load_track(name)
        steps = []
        for step in track["steps"]:
            made = from_recipes(step)
            steps.append({"id": step["id"], "skill": made["name"], "version": made["version"], "sha256": made["sha256"], "text": made["text"]})
        held = {"format": 5, "track": track["id"], "track_version": track["track_version"], "steps": steps}
        out[skills_file(track)] = json.dumps(held, indent=1, ensure_ascii=False) + "\n"
    return out


def cmd_skill_files(args):
    if not in_repository():
        raise Refused("the skill files are made from recipes/, which is only in the repository")
    made = skill_file_texts()
    stale = sorted(f.name for f, text in made.items() if not f.is_file() or f.read_bytes() != text.encode("utf-8"))
    if args.check and stale:
        raise Refused("out of date: skills/%s. Make them again with the skill-files command" % ", skills/".join(stale))
    if not args.check:
        for file, text in made.items():
            file.parent.mkdir(exist_ok=True)
            file.write_bytes(text.encode("utf-8"))
    names = sorted(f.name for f in made)
    return {"files": names}, "%s: %s" % ("Up to date" if args.check else "Written", ", ".join(names))


def changed_files(file, files):
    """The files a receipt names that are no longer what it names. The release ZIP has no recipes/ to compare."""
    held = in_repository()
    return [f["path"] for f in files if (held or not f["path"].startswith("repo:")) and file_hash(place(file, f["path"])) != f["sha256"]]


def limits_of(data, audience, step):
    """What the sheet in force holds a step to; empty for a step that needs no sheet, or where there is no sheet."""
    sheet = data["sheet"] if step["needs_sheet"] else None
    limits = {k: sheet[k] for k in ("may", "money_cap", "per_day", "expires")} if sheet else {}
    end = t.view(data, audience)["answers"].get("strategy.end_date")
    if end:
        limits["end_date"] = end["value"]
    return limits


def held_back(data, audience, step, today):
    """The rule that holds this step's sending: one marked "holds" that fails and that the owner has not waived."""
    seen = t.view(data, audience, t.load_track(data["track"]["id"]))
    for rule in step["rules"]:
        if rule.get("holds") and decide(rule, seen["answers"], today)[0] == "failed" and not t.passes_without_forgotten(rule, seen, seen["answers"], today):
            waiver = seen["waived"].get(rule["id"])
            if not (waiver and t.still_covered(seen, waiver)):
                return rule


def open_questions(track, data, audience, step, today):
    """The questions that hold approaching somebody new in this step, as their names and words; empty where none do."""
    if not held_back(data, audience, step, today):
        return []
    return ["%s (%s)" % (a["who"], a["question"]) for a in t.questions_to_us(track, data) if a["holds"]]


def draft_only(data, audience, step, today):
    """Why a run of this step may not act on this day, or None where the start sheet lets it."""
    sheet, name, limits = data["sheet"], step["skill"]["name"], limits_of(data, audience, step)
    end = min((limits[key] for key in ("expires", "end_date") if key in limits), key=as_date, default=None)
    return ("this step needs no start sheet" if not step["needs_sheet"] else
           "there is no start sheet" if not sheet else
           "the time allowed ended on %s" % end if today > as_date(end) else
           "the start sheet does not name the skill %s" % name if name not in sheet["skills"] else
           "the start sheet allows no action" if not sheet["may"] else
           "an open question holds new approaches and the start sheet allows no follow-ups" if "follow_up" not in sheet["may"] and held_back(data, audience, step, today) else None)


def authority(data, audience, step, today):
    """In words, from the sheet: what this run may do. The attached skills are parts of longer texts, so this says it."""
    why = draft_only(data, audience, step, today)
    if why:
        return "Draft only: %s. This run sends, publishes and spends nothing, whatever a skill below says. Keeping the business's own lists and records is always allowed." % why
    sheet, limits = data["sheet"], limits_of(data, audience, step)
    held = held_back(data, audience, step, today)
    if held:
        limits["may"] = ["follow_up"]
    end = min((limits[key] for key in ("expires", "end_date") if key in limits), key=as_date)
    said = ["This run may: %s." % ", ".join(limits["may"]),
            "Everything else a skill below tells you to do, switching an ad on or spending included, is draft only.",
            "Draft only is about sending, publishing and spending. Keeping the business's own lists and records is always allowed.",
            "Writing and sending are two jobs: %s." % ("send what you write yourself, inside these limits, once the verifier has checked it against the sheet" if "send" in limits["may"] or held
                                                      else "hand each message to the message owner to send")]
    if sheet["per_day"] is not None:
        said.append("Messages sent and followed up: at most %d a day." % sheet["per_day"])
    cap = sheet["money_cap"]
    said.append("Money: at most %d %s in the smallest unit, all runs together." % (cap["amount"], cap["currency"]) if cap else "No money may be spent.")
    said.append("Until %s." % end)
    others = [p.split("/")[1] for p in step["skill"]["with"] if p.startswith("recipes/")]
    unnamed = [other for other in others if other not in sheet["skills"]]
    if unnamed:
        said.append("Not named on the sheet, so draft only: %s." % ", ".join(unnamed))
    return " ".join(said)


def build_pack(track, data, audience, step, today):
    seen, known, steps = t.view(data, audience), t.questions(track), t.chain(track, step["id"])
    limits = limits_of(data, audience, step)
    usable, aside = t.sort_out(track, t.view(data, audience, track), today)
    # a forgotten person's lines and deals are handed to nobody
    gone = t.forgotten(track, data)[1]
    held = open_questions(track, data, audience, step, today)
    if held and "may" in limits:
        limits["may"] = [kind for kind in limits["may"] if kind == "follow_up"]

    def plain(qid, value):
        return [{"id": r["id"], "cells": r["cells"]} if isinstance(r, dict) else r for r in value
                if not isinstance(r, dict) or (qid, r["id"]) not in gone] if isinstance(value, list) else value

    pack = {"format": 5, "track": {"version": track["track_version"], "sha256": file_hash(t.track_path(track["id"]))},
            "business": data["business"], "audience": audience, "path": seen["path"], "today": today.isoformat(),
            "step": step["id"], "purpose": step["purpose"], "number": step["number"],
            "questions": [{k: v for k, v in q.items() if k not in ("why", "weak", "confirm", "scope", "waivable")}
                          for q in step["questions"] if t.applies(q, seen["path"])],
            "rules": [x["say"] for x in step["rules"] if t.applies(x, seen["path"])],
            "records": [r for r in (t.business_records(data) if t.of_business(step)
                                                                  else t.in_force(data["audiences"][audience]["records"])) if "erased" not in r],
            # the step's own lines are all here, to be put right; lines of earlier steps that are at fault are left out
            "answers": {q: plain(q, (a if known[q]["step"] == step["id"] else usable[q])["value"]) for q, a in sorted(seen["answers"].items()) if q in known and known[q]["step"] in steps},
            "set_aside": [x for x in aside if x["step"] in steps],
            "limits": limits, "authority": authority(data, audience, step, today) + (
                " Only follow-ups to people already approached, until the question from %s is answered." % " and ".join(held)
                if held and not draft_only(data, audience, step, today) else ""),
            "skill": skill_bundle(track, step),
            "hand_back": {"answers": {"<question id>": {"value": "...", "source": "...", "guess": None, "evidence": [
                              {"kind": "record", "source": "...", "date": "YYYY-MM-DD", "quote": "...", "checked_by": None}]}},
                          "effects": [{"kind": "send", "what": "...", "count": 1, "amount": None, "record": "where it is logged"}]},
            "how": "Answer only questions an agent may answer, never for the owner. Money is in the smallest unit. "
                   "Each answer has evidence, or a guess with its test and date. A table row is {id, cells}. "
                   "Leave out an answer you would not change. "
                   "A record of money names one payment: part payments on one invoice each need their own reference, such as INV-7 payment 2."
                   + ("" if draft_only(data, audience, step, today) else " Always give effects: an empty list if nothing was sent, published or spent.")}
    # the last 30 days, 20 at most, newest first; the file keeps all
    lately = [d for d in reversed(t.refusals(data)) if d["audience"] in (None, audience) and known[d["q"]]["step"] == step["id"]
              and (today - t.as_date(d["when"], d["q"])).days <= 30]
    refused = [dict({k: d[k] for k in ("q", "line", "field", "value", "reason")}, **({"guess": d["guess"]} if d.get("guess") and d["field"] == t.EVIDENCE else {})) for d in sorted(lately, key=lambda d: d["when"], reverse=True)[:20]]
    if refused:
        # the owner said no: not to be proposed again
        pack["declined"] = refused
    waiting = [{k: p[k] for k in ("id", "q", "line", "field", "value", "by", "when", "out_of_date") if k in p} for p in t.waiting_for_owner(data, audience)
               if known[p["q"]]["step"] == step["id"]]
    if waiting:
        # not in force: nothing counts or goes out on these
        pack["waiting_for_owner"] = waiting
    size = len(json.dumps(pack, ensure_ascii=False).encode("utf-8"))
    if size >= track["limits"]["pack"]:
        raise Refused("the pack is %d bytes; the limit is %d" % (size, track["limits"]["pack"]))
    return dict(pack, bytes=size)


def file_hash(path):
    return sha(Path(path).read_bytes())


def cmd_skill(args):
    track = t.load_track(args.track)
    bundle = skill_bundle(track, t.step_of(track, args.step))
    return bundle, bundle["text"]


def cmd_pack(args):
    track, data = t.load(args.file)
    pack = build_pack(track, data, t.pick(data, args.audience), t.step_of(track, args.step), t.day(args, data))
    return pack, json.dumps(pack, indent=1, ensure_ascii=False)


# ---------------------------------------------------------------- receipts

def receipt_path(file, run, ending=".json"):
    if not run or not all(c.isascii() and (c.isalnum() or c == "-") for c in run):
        raise Refused("%r is not a run id" % run)
    folder = Path(file).parent
    return t.inside(folder, folder / "receipts" / (run + ending))


def load_receipt(file, run, limit):
    path = receipt_path(file, run)
    if not path.is_file():
        raise Refused("no receipt for run %s" % run)
    receipt = t.read_json(path, limit, "the receipt")
    shape(receipt, t.schema("receipt"), "receipt")
    return path, receipt


def save_receipt(path, receipt):
    """The one way a receipt is written, by whichever command."""
    sealed(receipt)
    t.write(path, receipt)


def sealed(receipt):
    """The receipt as it may be written, refused here if it may not be: to be asked before anything else is written. Of a run that was not closed for good when somebody was
    forgotten, no words are kept: not what it said it did, nor why it ended, nor what the owner said happened."""
    if receipt.get("erased_meanwhile"):
        receipt["effects"] = wordless(receipt["run"], receipt.get("effects", []))
        if "settled" in receipt:
            receipt["settled"] = dict(receipt["settled"], effects=wordless(receipt["run"], receipt["settled"]["effects"]))
        receipt["checks"] = [dict(c, why="the reason is not kept: somebody was forgotten") if c["rule"] == "run:ended" else c
                             for c in receipt.get("checks", [])]
    portable(receipt, "receipt")
    shape(receipt, t.schema("receipt"), "receipt")


def now():
    return datetime.datetime.now(datetime.timezone.utc).strftime("%Y-%m-%dT%H:%M:%SZ")


def place(file, name):
    """Where a path named in a receipt lives now."""
    root, _, rest = name.partition(":")
    base = t.REPO if root == "repo" else Path(file).parent
    real = t.inside(base, base / rest)
    return real if real.is_file() else Path(os.devnull)


def cmd_start(args):
    with t.locked(args.file):
        track, data = t.load(args.file)
        step, audience, today = t.step_of(track, args.step), t.pick(data, args.audience), t.day(args, data)
        states = {r["step"]: r for r in t.status(track, data, audience, today)}
        for need in states[step["id"]]["needs_open"]:
            raise Refused("%s needs %s, which is %s: %s" % (step["id"], need, states[need]["state"].replace("_", " "), states[need]["why"]))
        sheet, name = data["sheet"], step["skill"]["name"]
        # a step that sends and spends nothing needs no approval to start; finish refuses any effect it reports
        if step["needs_sheet"]:
            if not sheet:
                raise Refused("no start sheet: %s approves one with the sheet command" % data["owner"])
            if today > as_date(sheet["expires"]):
                raise Refused("the start sheet expired on %s" % sheet["expires"])
            if name not in sheet["skills"]:
                raise Refused("the start sheet does not name the skill %s" % name)
        if args.agent == data["owner"]:
            raise Refused("an agent cannot run under the owner's name")
        pack = build_pack(track, data, audience, step, today)
        folder = Path(os.path.realpath(Path(args.file).parent))
        files = [{"path": "repo:" + p, "sha256": file_hash(t.REPO / p)} for p in dict.fromkeys(x.partition("#")[0] for x in parts(step)) if in_repository()]
        for item in args.use:
            real = t.inside(folder, folder / item)
            files.append({"path": "business:" + real.relative_to(folder).as_posix(), "sha256": file_hash(real)})
        seen = t.view(data, audience)
        run = now().replace(":", "").replace("-", "") + "-" + secrets.token_hex(4)
        salt = secrets.token_hex(16)
        receipt = {"format": 5, "run": run, "business": data["business"], "audience": audience, "track": pack["track"],
                   "step": {"id": step["id"], "version": step["version"]}, "agent": {"who": args.agent, "model": args.model},
                   "skill": {k: pack["skill"][k] for k in ("name", "version", "sha256")}, "files": files,
                   "answers": [{"id": q, "version": seen["answers"][q]["version"], "sha256": answer_hash(seen["answers"][q])} for q in pack["answers"]],
                   "given": {"salt": salt, "answers": {q: fingerprint(salt, t.questions(track)[q], v) for q, v in pack["answers"].items()}},
                   "limits": pack["limits"], "may_act": draft_only(data, audience, step, today) is None, "day": today.isoformat(), "start": now(), "end": None, "result": None, "checks": [], "effects": [], "verdict": "open"}
        receipt_path(args.file, run).parent.mkdir(exist_ok=True)
        save_receipt(receipt_path(args.file, run), receipt)
    return dict(pack, run=run), "RUN %s\n%s" % (run, json.dumps(pack, indent=1, ensure_ascii=False))


def mark_of(salt, value):
    """A fingerprint that says whether something is the same, and nothing about it: a name cannot be guessed back from it."""
    return t.sha(t.canonical([salt, value]))


def fingerprint(salt, q, value):
    """What a run was handed, as fingerprints only: of each line of a table, or of the whole of anything else."""
    if q["type"] == "table" and isinstance(value, list):
        return {r["id"]: mark_of(salt, r["cells"]) for r in value if isinstance(r, dict) and "cells" in r}
    return mark_of(salt, value)


def forget_in_open_runs(track, data, folder):
    """After a person is forgotten, a run that is still open keeps nothing of what it was given, and none of its answers
    will be taken: its words can no longer be recognised, so none of them can be trusted to be free of them.
    Writes nothing: returns (path, receipt) for each, ready to be saved."""
    ready = []
    for path in sorted(Path(folder).glob("receipts/*.json")):
        if path.name.endswith(".output.json"):
            continue
        try:
            receipt = t.read_json(path, track["limits"]["file"], "the receipt")
            shape(receipt, t.schema("receipt"), "receipt")
        except (Refused, ValueError):
            continue  # no run can be finished from it either
        # a run that can still be written to: open, or closed and waiting for the owner to say what happened
        waits = receipt["verdict"] != "open" and "settled" not in receipt and unsettled(receipt, datetime.date.max)
        if receipt["verdict"] != "open" and not waits or receipt.get("business") != data["business"]:
            continue
        receipt.pop("given", None)
        receipt["erased_meanwhile"] = True
        sealed(receipt)
        ready.append((path, receipt))
    return ready


# what an erased run's receipt holds for an effect that did not pass its check: nothing of the report, and never a valid effect
UNREADABLE = {"unreadable": True}


def wordless(run, effects):
    """Where somebody has been forgotten meanwhile: of an effect that passes its check as it came, the kind, the number and
    the sum are kept, and no words, as the record's reference too may name them. Of any other, nothing is kept."""
    return [dict({k: e[k] for k in ("kind", "count", "amount") if k in e}, what="words not kept: somebody was forgotten",
                 record="run %s, effect %d" % (run, n)) if not fault(e) else dict(UNREADABLE) for n, e in enumerate(effects, 1)]


def nameless(receipt, output):
    """The output of a run that was open when somebody was forgotten: its effects without words, and nothing else."""
    if isinstance(output, dict) and "effects" not in output:
        return {}
    items = output["effects"] if isinstance(output, dict) else None
    return {"effects": wordless(receipt["run"], items) if isinstance(items, list) else [dict(UNREADABLE)]}


def since_start(track, data, receipt, mine, handed_in):
    """A run writes only what it changed itself, and only where the file still holds what the run was given: what the
    owner has since changed, removed, erased or marked sent stays as it is now. handed_in is changed to that; returns,
    by question, the lines (or the answer) left out."""
    known, audience, left = t.questions(track), receipt["audience"], {}
    given, salt = (receipt.get("given") or {}).get("answers"), (receipt.get("given") or {}).get("salt")
    forgotten = t.forgotten(track, data)[1]

    def now(qid):
        return t.keeper(data, audience, known[qid]["scope"] == "business")["answers"].get(qid)

    # lines a run could see then and that are not there for it now
    gone = {qid: set(lines) - {r["id"] for r in (now(qid) or {}).get("value", []) if (qid, r["id"]) not in forgotten}
            for qid, lines in (given or {}).items() if qid in known and isinstance(lines, dict)}
    for qid, item in list(handed_in.items()):
        held, value, q = now(qid), item["value"], known[qid]
        if given is None:
            # a run started by an earlier version kept nothing to compare with: where the file holds something, it stays
            if held and not t.same_value(q, held["value"], value):
                del handed_in[qid]
                left[qid] = []
            continue
        if q["type"] != "table" or not isinstance(value, list) \
                or not all(isinstance(r, dict) and isinstance(r.get("id"), str) and isinstance(r.get("cells"), dict) for r in value):
            same = (mark_of(salt, held["value"]) if held else None) == given.get(qid)
            if not same and not (held and t.same_value(q, held["value"], value)):
                del handed_in[qid]
                # named only where the run changed it: what it hands back as it got it is no loss
                left[qid] = None if fingerprint(salt, q, value) == given.get(qid) else []
            continue
        had, rows, out = given.get(qid, {}), {r["id"]: r for r in held["value"]} if held else {}, []
        for row in value:
            line, said = row["id"], mark_of(salt, row["cells"])
            current = rows.get(line)
            untouched = current is not None and mark_of(salt, current["cells"]) == had.get(line)
            points = any(row["cells"].get(column) in gone.get(target, ()) for target, source, column in t.pointing_columns(track) if source == qid)
            if line not in had:
                if current is not None and current["cells"] == row["cells"]:
                    continue  # it is there already, and is added below
                if points:
                    left.setdefault(qid, []).append(line)
                else:
                    out.append(row)
            elif untouched and (said == had[line] or not points):
                out.append(row)
            else:
                # changed or gone since: the owner's stands; what the run did to it is named
                if current is not None:
                    out.append({"id": line, "cells": current["cells"]})
                if said != had[line] and (current is None or said != mark_of(salt, current["cells"])):
                    left.setdefault(qid, []).append(line)
        # a line of the run's own under the id of one it never saw does not stand in that one's place
        back = {r["id"] for r in value if r["id"] in had}
        for line, current in rows.items():
            # a line the run never had stays, and so does one it left out that has changed since
            if line not in back and (qid, line) not in forgotten and (line not in had or mark_of(salt, current["cells"]) != had[line]):
                out.append({"id": line, "cells": current["cells"]})
        if left.get(qid) and held and t.same_value(q, held["value"], out):
            del handed_in[qid]  # nothing of the run's change goes in, so neither does what it gave as evidence for it
            continue
        item["value"] = out
    return left


def try_output(track, data, receipt, step, output, today):
    """The agent's output laid over a copy of the answers: (the copy, effects, checks of the output itself)."""
    checks = []
    merged = json.loads(json.dumps(data))

    def attempt(rule, work):
        try:
            work()
            checks.append({"rule": rule, "outcome": "passed", "why": "fits"})
            return True
        except (Refused, ValueError) as error:
            checks.append({"rule": rule, "outcome": "failed", "why": str(error)[:500]})
            return False

    def whole():
        rest = {k: v for k, v in output.items() if k != "effects"} if isinstance(output, dict) else output
        portable(rest, "output")
        shape(rest, t.part("result"), "output")
        if isinstance(output, dict):
            shape(output.get("effects", []), {"type": "array", "maxItems": 200}, "output.effects")

    effects = reported(output, may_act(receipt))
    if not attempt("output:shape", whole):
        return merged, effects, checks
    if receipt.get("erased_meanwhile"):
        checks.append({"rule": "inputs:forgotten", "outcome": "not_run",
                       "why": "somebody was forgotten since this run started, so none of its answers are kept: start the step again"})
    mine = {q["id"]: q for q in step["questions"]}
    handed_in = {qid: item for qid, item in output.get("answers", {}).items() if qid in mine and "agent" in mine[qid]["who"] and "value" in item}
    left = since_start(track, data, receipt, mine, handed_in)
    renamed = t.renumber(track, merged, receipt["audience"], handed_in, receipt.get("agent", {}).get("who"), given=(receipt.get("given") or {}).get("answers"))
    # what is kept of the output holds nothing that was left out
    for qid in [qid for qid in output.get("answers", {}) if qid in left and qid not in handed_in]:
        del output["answers"][qid]
    for qid, item in handed_in.items():
        output["answers"][qid] = item
    for qid, lines in sorted((qid, lines) for qid, lines in left.items() if lines is not None):
        why = "changed or removed since this run started, so it stays as it is now" + (": " + ", ".join(lines) if lines else "")
        checks.append({"rule": "output:" + qid, "outcome": "not_run", "why": why})
    for qid, item in sorted(output.get("answers", {}).items()):
        def one():
            if qid not in mine:
                raise Refused("%s is not a question of %s" % (qid, step["id"]))
            if "agent" not in mine[qid]["who"]:
                raise Refused("%s is for the %s; an agent cannot answer it" % (qid, " or ".join(mine[qid]["who"])))
            held = (merged if mine[qid]["scope"] == "business" else merged["audiences"][receipt["audience"]])["answers"].get(qid)
            # an unchanged value needs nothing said for it: it is the answer in force, with the lines the run was not shown
            handed = item.get("value")
            if held and mine[qid]["type"] == "table" and isinstance(handed, list) and all(isinstance(r, dict) and isinstance(r.get("id"), str) for r in handed):
                handed = t.hold_forgotten(track, merged, mine[qid], {r["id"]: r for r in held["value"]}, handed, "agent")
            if not item.get("evidence") and not item.get("guess") and not (held and t.same_value(mine[qid], held["value"], handed)):
                raise Refused("%s: give evidence, or a guess with its test and date" % qid)
            item.setdefault("source", "run " + receipt["run"])
            trial = json.loads(json.dumps(merged))
            t.put(track, trial, receipt["audience"], qid, item, "agent", receipt["agent"]["who"], today)
            t.check_answers(track, trial)
            merged.clear()
            merged.update(trial)
        if attempt("output:" + qid, one) and qid in renamed:
            checks[-1]["why"] = "fits. " + ". ".join(renamed[qid])
    return merged, effects, checks


def fault(effect):
    """The one rule for every effect: None where it is valid, and otherwise what is unclear about it."""
    if not isinstance(effect, dict) or set(effect) - {"kind", "what", "record", "count", "amount"}:
        return "an effect is kind, what and record, with count and amount where they apply"
    if effect.get("kind") not in KINDS:
        return "the kind is one of %s" % ", ".join(KINDS)
    if not all(isinstance(effect.get(key), str) and effect[key].strip() for key in ("what", "record")):
        return "it says what it did and where that is recorded, neither blank"
    money, count = effect.get("amount"), effect.get("count")
    if money is None and effect["kind"] == "spend" or money is not None and not (
            is_money(money) and money["amount"] > 0 and re.fullmatch("[A-Z]{3}", money["currency"])):
        return "money is an amount over zero in the smallest unit with a currency, and a spend has it"
    if count is None and effect["kind"] in MESSAGES or count is not None and not (type(count) is int and 1 <= count <= BIG):
        return "a count is a whole number of 1 or more, and a send or follow-up has it"
    return None


class Sent(float):
    """A number with a fraction or an exponent, which remembers how it was written."""
    def __new__(cls, text):
        number = float.__new__(cls, text)
        number.text = text
        return number


def as_sent(value):
    """Canonical JSON: keys sorted, no spaces, text not escaped, every number as it was sent."""
    if isinstance(value, dict):
        return "{%s}" % ",".join("%s:%s" % (as_sent(key), as_sent(value[key])) for key in sorted(value))
    if isinstance(value, list):
        return "[%s]" % ",".join(map(as_sent, value))
    return value.text if isinstance(value, Sent) else json.dumps(value, ensure_ascii=False)


def values(effects):
    """Two reports are compared as values: neither the order nor the way of writing counts."""
    def one(item):
        if isinstance(item, str):
            try:
                item = json.loads(item, parse_float=Sent)
            except ValueError:
                pass
        return as_sent(item)
    return sorted(map(one, effects))


def reported(output, acting=False):
    """The effects exactly as reported. What a receipt cannot hold, such as a fraction, is held as canonical text. A run
    that may act and hands back no effects field has not said what it did: that is held as one empty, unclear effect."""
    items = output.get("effects", [{}] if acting else []) if isinstance(output, dict) else [output]
    kept = []
    for item in items if isinstance(items, list) else [items]:
        try:
            portable(item, "effect")
            kept.append(item)
        except Refused:
            kept.append(as_sent(item))
    return kept


def may_act(receipt):
    """Decided once, at the start. A receipt from before that value says it by its frozen limits."""
    return receipt.get("may_act", bool(receipt["limits"].get("may")))


def unsettled(receipt, today):
    """Waits for the owner, by what the receipt holds: an unclear effect, a run ended without a result that could act,
    or one left open since an earlier day."""
    if "settled" in receipt:
        return False
    if receipt["verdict"] != "open":
        return any(map(fault, receipt["effects"])) or receipt["result"] is None and may_act(receipt)
    return may_act(receipt) and (receipt.get("day") or receipt["start"][:10]) < today.isoformat()


def receipts(file, limit, but=None):
    for path in sorted(receipt_path(file, "any").parent.glob("*.json")):
        if path.stem != but and not path.name.endswith(".output.json"):
            yield path.stem, t.read_json(path, limit, "a receipt")


def withdrawn_authority(frozen, now, sheet, step):
    """What the owner took back between the start of a run and its end."""
    if not step["needs_sheet"]:
        return []
    if not sheet:
        return ["the start sheet"]
    gone = [] if step["skill"]["name"] in sheet["skills"] else ["the skill %s" % step["skill"]["name"]]
    gone += ["the action %s" % kind for kind in frozen["may"] if kind not in now["may"]]
    old, new = frozen["money_cap"], now["money_cap"]
    if old and (not new or new["currency"] != old["currency"] or new["amount"] < old["amount"]):
        gone.append("part of the money cap")
    if now["per_day"] is not None and (frozen["per_day"] is None or now["per_day"] < frozen["per_day"]):
        gone.append("part of the daily maximum")
    gone += ["time, by an earlier %s" % key.replace("_", " ") for key in ("expires", "end_date")
             if key in now and (key not in frozen or as_date(now[key]) < as_date(frozen[key]))]
    return gone


def effect_checks(file, data, step, receipt, effects, today, limit):
    """What was sent, published or spent, held to the limits frozen at the start and to the sheet in force now."""
    frozen, checks, valid = receipt["limits"], [], []

    def add(rule, outcome, why):
        checks.append({"rule": rule, "outcome": outcome, "why": why})

    if not effects:
        return checks
    for n, effect in enumerate(effects):
        why = ("the result says nothing: it has no effects field. Always give it; an empty list means nothing was done"
               if effect == {} else fault(effect))
        if why:
            add("effect:valid", "failed", "effect %d: %s" % (n + 1, why))
        else:
            valid.append(effect)
    earlier, waiting = [], []
    for name, other in receipts(file, limit, receipt["run"]):
        if unsettled(other, today):
            waiting.append(name)
        # the owner's list, where there is one, is what happened
        counted = other["settled"]["effects"] if "settled" in other else [e for e in other.get("effects", []) if not fault(e)]
        earlier += [(other.get("day") or (other["end"] or "")[:10], e) for e in counted]
    if waiting:
        add("effect:settled", "not_run", "not settled: run %s; %s settles it first" % (", ".join(waiting), data["owner"]))
    if not step["needs_sheet"]:
        add("effect:allowed", "failed", "this step needs no start sheet, so it may send, publish and spend nothing")
        return checks
    if not may_act(receipt):
        add("effect:may_act", "failed", "this run was draft only at its start")
    sheet, now = data["sheet"], limits_of(data, receipt["audience"], step)
    both = (frozen, now)
    add("effect:skill", "passed" if sheet and step["skill"]["name"] in sheet["skills"] else "failed", "the start sheet names the skill")
    ends = [x[key] for x in both for key in ("expires", "end_date") if x.get(key)]
    add("effect:in_time", "passed" if today <= min(map(as_date, ends)) else "failed", "nothing is done after the end date")
    for e in valid:
        add("effect:allowed", "passed" if all(e["kind"] in x.get("may", []) for x in both) else "failed", "the start sheet allows %s" % e["kind"])

    def reference(e):
        return e["record"].strip().casefold()

    # Money is told apart by its record, over the history the cap adds up; anything else by its whole text, per day.
    costs = [e for e in valid if e.get("amount")]
    paid, mine = [e for _, e in earlier if e.get("amount")], [reference(e) for e in costs]
    said = [as_sent(e) for e in valid if not e.get("amount")]
    today_said = {as_sent(e) for day, e in earlier if day == today.isoformat()}
    if set(mine) & set(map(reference, paid)) or len(set(mine)) < len(mine) or len(set(said)) < len(said) or today_said & set(said):
        add("effect:once", "not_run", "the same effect or record of money is reported twice; it counts twice until each is told apart")
    if costs:
        caps, spent = [x.get("money_cap") for x in both], [e["amount"] for e in paid + costs]
        if not all(caps):
            add("effect:money_cap", "failed", "the start sheet sets no money cap")
        elif len({x["currency"] for x in spent + caps}) > 1:
            add("effect:money_cap", "not_run", "money in two currencies cannot be added together")
        else:
            within = sum(x["amount"] for x in spent) <= min(c["amount"] for c in caps)
            add("effect:money_cap", "passed" if within else "failed", "all money spent stays within the cap")
    maximums = [x["per_day"] for x in both if x.get("per_day") is not None]
    if maximums and any(e["kind"] in MESSAGES for e in valid):
        total = sum(e["count"] for e in valid + [e for day, e in earlier if day == today.isoformat()] if e["kind"] in MESSAGES)
        add("effect:per_day", "passed" if total <= min(maximums) else "failed", "no more than %d a day" % min(maximums))
    return checks


def cmd_finish(args):
    with t.locked(args.file):
        track, data = t.load(args.file)
        path, receipt = load_receipt(args.file, args.run_id, track["limits"]["file"])
        if receipt["verdict"] != "open":
            # the first report counts; a second one changes nothing, and other effects in it are worth a look
            record = receipt.get("settled", receipt)["effects"] if receipt["result"] is None else receipt["effects"]
            second = t.read_json(args.output, track["limits"]["result"], "the result", Sent)
            second = reported(nameless(receipt, second) if receipt.get("erased_meanwhile") else second, may_act(receipt))
            raise Refused("run %s is closed as %s; start a new run%s" % (args.run_id, receipt["verdict"].replace("_", " "),
                          ". This report says other effects than the record: have somebody look" if values(second) != values(record) else ""))
        step, audience, today = t.step_of(track, receipt["step"]["id"]), t.pick(data, receipt["audience"]), t.day(args, data)
        output = t.read_json(args.output, track["limits"]["result"], "the result", Sent)
        raw = Path(args.output).read_bytes()
        forgot = receipt.get("erased_meanwhile")
        if forgot:
            # its answers are not taken; what it says it did is checked as it came and kept without words
            listed = isinstance(output, dict) and isinstance(output.get("effects", []), list)
            output = {k: v for k, v in output.items() if k == "effects"} if listed else nameless(receipt, output)
            raw = (json.dumps(nameless(receipt, output), ensure_ascii=False, indent=1) + "\n").encode()
        reported_output = json.loads(json.dumps(output))
        seen = t.view(data, audience)
        same = (receipt["track"]["sha256"] == file_hash(t.track_path(track["id"])) and receipt["skill"]["sha256"] == skill_bundle(track, step)["sha256"]
                and not changed_files(args.file, receipt["files"])
                and all(a["id"] in seen["answers"] and answer_hash(seen["answers"][a["id"]]) == a["sha256"] for a in receipt["answers"]))
        merged, effects, checks = try_output(track, data, receipt, step, output, today)
        if not forgot and (any(c["rule"].startswith("output:") and c["outcome"] == "not_run" for c in checks) or not same and output != reported_output):
            raw = (json.dumps(output, ensure_ascii=False, indent=1) + "\n").encode()
        checks.append({"rule": "inputs:unchanged", "outcome": "passed" if same else "not_run", "why": "what was handed over is still what is held"})
        after, known = t.view(merged, audience, track, proposed=step["id"], by=receipt["agent"]["who"]), t.questions(track)
        rules = {r["id"]: r for r in step["rules"]}
        for check in t.check_step(track, after, step["id"], today):
            qid = check["rule"].partition(":")[2] or rules[check["rule"]]["q"]
            if check["outcome"] == "failed" and qid not in after["answers"] and "agent" not in known[qid]["who"]:
                check = dict(check, outcome="not_run", why="waits for the %s: %s" % (known[qid]["who"][0], known[qid]["ask"]))
            # nor does a place two others propose for: the owner takes one first
            pairs = [pair for pair in after["rivals"] if pair[0]["q"] == qid]
            if check["outcome"] == "failed" and pairs:
                check = dict(check, outcome="not_run", why=t.two_for_one(pairs, data["owner"]))
            # a question that came up never fails the run: what was sent stays recorded and counts
            if rules.get(check["rule"], {}).get("holds") and check["outcome"] == "failed":
                check = dict(check, outcome="notice")
            checks.append(check)
        # a run that started without the question keeps its limits; the receipt notes what came up
        came = open_questions(track, data, audience, step, today) if "send" in receipt["limits"].get("may", []) else []
        if came:
            receipt["question_meanwhile"] = came
        checks += effect_checks(args.file, data, step, receipt, effects, today, track["limits"]["file"])
        gone = withdrawn_authority(receipt["limits"], limits_of(data, receipt["audience"], step), data["sheet"], step)
        if gone:
            receipt["withdrawn"] = gone
        receipt["day"] = today.isoformat()
        if any(map(fault, effects)):
            receipt["unsettled"] = True
        outcomes = {c["outcome"] for c in checks}
        verdict = "failed" if "failed" in outcomes else "not_proven" if "not_run" in outcomes else "passed_with_waivers" if "waived" in outcomes else "passed"
        copy = receipt_path(args.file, args.run_id, ".output.json")
        receipt.pop("given", None)  # it was for this comparison only
        receipt.update(end=now(), result={"path": "receipts/" + copy.name, "sha256": sha(raw)}, checks=checks, effects=effects, verdict=verdict)
        sealed(receipt)  # nothing is written where the receipt could not be
        copy.write_bytes(raw)
        if verdict != "failed":
            t.save(track, args.file, merged)
        save_receipt(path, receipt)
    text = "%s\nRun %s: %s." % (t.table(checks), args.run_id, verdict.replace("_", " "))
    if receipt.get("erased_meanwhile"):
        text += " Nothing of its answers was taken over, because somebody was forgotten in the meantime: start the step again."
        if UNREADABLE in receipt["effects"]:
            text += " This report could not be read, please say what happened: python3 -I TRACK/track.py settle %s effects.json %s --by \"your name\"" % (args.run_id, shlex.quote(args.file))
    return receipt, text, 0 if verdict.startswith("passed") else 1


def cmd_end(args):
    """Closes a run that is over without a result. One that was allowed to act waits for the owner from now on."""
    with t.locked(args.file):
        track, data = t.load(args.file)
        path, receipt = load_receipt(args.file, args.run_id, track["limits"]["file"])
        if receipt["verdict"] != "open":
            raise Refused("run %s is closed as %s; there is nothing to end" % (args.run_id, receipt["verdict"].replace("_", " ")))
        if not args.reason.strip():
            raise Refused("--reason says why the run is over")
        receipt.pop("given", None)
        receipt.update(end=now(), day=t.day(args, data).isoformat(), verdict="not_proven",
                       checks=[{"rule": "run:ended", "outcome": "not_run", "why": args.reason}])
        waits = may_act(receipt)
        if waits:
            receipt["unsettled"] = True  # for a reader; unsettled() goes by what the receipt holds
        save_receipt(path, receipt)
    return receipt, "Run %s ended with no result: %s.%s" % (args.run_id, args.reason, " %s settles it." % data["owner"] if waits else ""), 0


def cmd_settle(args):
    """The owner says what really happened. The report stays as it was; from here on the owner's list is counted."""
    with t.locked(args.file):
        track, data = t.load(args.file)
        path, receipt = load_receipt(args.file, args.run_id, track["limits"]["file"])
        still_open, no_result = receipt["verdict"] == "open", receipt["result"] is None
        if not t.is_owner(data, args.by):
            raise Refused("only %s settles a run" % data["owner"])
        if "settled" in receipt:
            raise Refused("run %s is already settled" % args.run_id)
        if still_open and not may_act(receipt):
            raise Refused("run %s was draft only, so there is nothing to settle: it can simply be ended" % args.run_id)
        if not (still_open or unsettled(receipt, t.day(args, data))):
            raise Refused("run %s is not unsettled: there is nothing to settle" % args.run_id)
        effects = t.read_json(args.effects, track["limits"]["result"], "the effects")
        if not isinstance(effects, list):
            raise Refused("the effects are a list; an empty one says that nothing was sent or spent")
        wrong = ["effect %d: %s" % (n + 1, fault(e)) for n, e in enumerate(effects) if fault(e)]
        if wrong:
            raise Refused("; ".join(wrong[:5]))
        today = t.day(args, data)
        day = today if no_result else as_date(receipt["day"])
        checks = effect_checks(args.file, data, t.step_of(track, receipt["step"]["id"]), receipt, effects, day, track["limits"]["file"])
        receipt["settled"] = {"by": args.by, "day": today.isoformat(), "effects": effects, "checks": checks}
        if no_result:
            receipt["day"] = today.isoformat()  # the owner's list counts on the day it is given
        if still_open:
            receipt.pop("given", None)
            receipt.update(end=now(), verdict="not_proven",
                           checks=[{"rule": "run:finished", "outcome": "not_run", "why": "never finished; the owner said what happened"}])
        save_receipt(path, receipt)
    text = "%s\nRun %s settled by %s; its verdict stays %s." % (t.table(checks), args.run_id, args.by, receipt["verdict"].replace("_", " "))
    return receipt, text, 0


def cmd_verify(args):
    with t.locked(args.file):
        track, data = t.load(args.file)
        _, receipt = load_receipt(args.file, args.run_id, track["limits"]["file"])
        seen = t.view(data, t.pick(data, receipt["audience"]))
        altered = []
        if receipt["track"]["sha256"] != file_hash(t.track_path(track["id"])):
            altered.append("track.json")
        if receipt["skill"]["sha256"] != skill_bundle(track, t.step_of(track, receipt["step"]["id"]))["sha256"]:
            altered.append("the skill " + receipt["skill"]["name"])
        altered += changed_files(args.file, receipt["files"])
        altered += ["answer " + a["id"] for a in receipt["answers"]
                    if a["id"] not in seen["answers"] or answer_hash(seen["answers"][a["id"]]) != a["sha256"]]
        result = receipt["result"]
        if result and file_hash(place(args.file, "business:" + result["path"])) != result["sha256"]:
            altered.append("the output " + result["path"])
    text = "Altered since run %s:\n- %s" % (args.run_id, "\n- ".join(altered)) if altered else \
        "Run %s (%s): nothing it names has changed." % (args.run_id, receipt["verdict"].replace("_", " "))
    return {"run": args.run_id, "verdict": receipt["verdict"], "altered": altered}, text, 1 if altered else 0
