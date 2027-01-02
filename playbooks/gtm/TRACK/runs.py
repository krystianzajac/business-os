"""Skills, task packs and runs: what an agent is handed, what came back, and the receipt for both."""
import datetime
import json
import os
import re
import secrets
from pathlib import Path

import track as t
from rules import Refused, answer_hash, as_date, check_value, portable, sha, shape

LINK = re.compile(r"\[([^\]]*)\]\([^)]*\)")


def section(text, heading):
    """One "## heading" section of a form, without the rest."""
    return "## " + heading + text.split("\n## " + heading, 1)[1].split("\n## ", 1)[0]


def parts(step):
    return [step["skill"]["path"]] + step["skill"]["with"]


def skill_bundle(step):
    """The whole text an agent gets for a step, in one piece, with no link that has to be opened."""
    text = ""
    for part in parts(step):
        path, _, heading = part.partition("#")
        body = (t.REPO / path).read_text(encoding="utf-8")
        body = section(body, heading) if heading else body
        text += "===== %s =====\n%s\n" % (path, LINK.sub(r"\1", body).strip("\n"))
    name = step["skill"]["name"]
    title = (t.REPO / "recipes" / name / "RECIPE.md").read_text(encoding="utf-8").split("\n", 1)[0]
    version = title.rsplit("(", 1)[-1].rstrip(")") if "(" in title else "unversioned"
    return {"name": name, "version": version, "sha256": sha(text.encode("utf-8")), "text": text}


def build_pack(track, data, audience, step, today):
    seen, known, steps = t.view(data, audience), t.questions(track), t.chain(track, step["id"])
    sheet = data["sheet"] if step["needs_sheet"] else None
    limits = {k: sheet[k] for k in ("may", "money_cap", "per_day", "expires")} if sheet else {}
    if "strategy.end_date" in seen["answers"]:
        limits["end_date"] = seen["answers"]["strategy.end_date"]["value"]

    def plain(value):
        return [{"id": r["id"], "cells": r["cells"]} if isinstance(r, dict) else r for r in value] if isinstance(value, list) else value

    pack = {"format": 3, "track": {"version": track["track_version"], "sha256": file_hash(t.track_path(track["id"]))},
            "business": data["business"], "audience": audience, "path": seen["path"], "today": today.isoformat(),
            "step": step["id"], "purpose": step["purpose"], "number": step["number"],
            "questions": [{k: v for k, v in q.items() if k not in ("why", "weak", "confirm", "scope", "waivable")}
                          for q in step["questions"] if t.applies(q, seen["path"])],
            "rules": [x["say"] for x in step["rules"] if t.applies(x, seen["path"])],
            "records": data["audiences"][audience]["records"],
            "answers": {q: plain(a["value"]) for q, a in sorted(seen["answers"].items()) if q in known and known[q]["step"] in steps},
            "limits": limits, "skill": skill_bundle(step),
            "hand_back": {"answers": {"<question id>": {"value": "...", "source": "...", "guess": None, "evidence": [
                              {"kind": "record", "source": "...", "date": "YYYY-MM-DD", "quote": "...", "checked_by": None}]}},
                          "effects": [{"kind": "send", "what": "...", "count": 1, "amount": None, "record": "where it is logged"}]},
            "how": "Answer only questions an agent may answer, never for the owner. Money is in the smallest unit. "
                   "Each answer has evidence, or a guess with its test and date. A table row is {id, cells}."}
    size = len(json.dumps(pack, ensure_ascii=False).encode("utf-8"))
    if size >= track["limits"]["pack"]:
        raise Refused("the pack is %d bytes; the limit is %d" % (size, track["limits"]["pack"]))
    return dict(pack, bytes=size)


def file_hash(path):
    return sha(Path(path).read_bytes())


def cmd_skill(args):
    bundle = skill_bundle(t.step_of(t.load_track(args.track), args.step))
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
    portable(receipt, "receipt")
    shape(receipt, t.schema("receipt"), "receipt")
    t.write(path, receipt)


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
        if states[step["id"]]["state"] == "blocked" or not t.of_business(step):
            for need in step["needs"]:
                if states[need]["state"] != "confirmed":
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
        files = [{"path": "repo:" + p, "sha256": file_hash(t.REPO / p)} for p in dict.fromkeys(x.partition("#")[0] for x in parts(step))]
        for item in args.use:
            real = t.inside(folder, folder / item)
            files.append({"path": "business:" + real.relative_to(folder).as_posix(), "sha256": file_hash(real)})
        seen = t.view(data, audience)
        run = now().replace(":", "").replace("-", "") + "-" + secrets.token_hex(4)
        receipt = {"format": 3, "run": run, "business": data["business"], "audience": audience, "track": pack["track"],
                   "step": {"id": step["id"], "version": step["version"]}, "agent": {"who": args.agent, "model": args.model},
                   "skill": {k: pack["skill"][k] for k in ("name", "version", "sha256")}, "files": files,
                   "answers": [{"id": q, "version": seen["answers"][q]["version"], "sha256": answer_hash(seen["answers"][q])} for q in pack["answers"]],
                   "limits": pack["limits"], "start": now(), "end": None, "result": None, "checks": [], "effects": [], "verdict": "open"}
        receipt_path(args.file, run).parent.mkdir(exist_ok=True)
        save_receipt(receipt_path(args.file, run), receipt)
    return dict(pack, run=run), "RUN %s\n%s" % (run, json.dumps(pack, indent=1, ensure_ascii=False))


def effect_checks(file, data, step, receipt, effects, today, limit):
    """What was sent, published or spent, against the start sheet's limits."""
    limits, checks = receipt["limits"], []

    def add(rule, outcome, why):
        checks.append({"rule": rule, "outcome": outcome, "why": why})

    if not effects:
        return checks
    if not step["needs_sheet"]:
        add("effect:allowed", "failed", "this step needs no start sheet, so it may send, publish and spend nothing")
        return checks
    sheet = data["sheet"]
    ends = [x for x in (limits.get("expires"), limits.get("end_date"), sheet and sheet["expires"]) if x]
    add("effect:in_time", "passed" if today <= min(map(as_date, ends)) else "failed", "nothing is done after the end date")
    for e in effects:
        add("effect:allowed", "passed" if e["kind"] in limits["may"] else "failed", "the start sheet allows %s" % e["kind"])
        add("effect:recorded", "passed" if e["record"].strip() else "not_run", "%s has a record: %s" % (e["kind"], e["what"]))
    earlier = []
    for path in sorted(receipt_path(file, receipt["run"]).parent.glob("*.json")):
        if path.stem != receipt["run"] and not path.name.endswith(".output.json"):
            other = t.read_json(path, limit, "a receipt")
            earlier += [(other["end"] or "", e) for e in other.get("effects", [])]
    if any(e.get("amount") for e in effects):
        cap = limits["money_cap"]
        spent = [e["amount"] for _, e in earlier if e.get("amount")] + [e["amount"] for e in effects if e.get("amount")]
        if not cap:
            add("effect:money_cap", "failed", "the start sheet sets no money cap")
        elif any(x["currency"] != cap["currency"] for x in spent):
            add("effect:money_cap", "not_run", "money in two currencies cannot be added together")
        else:
            add("effect:money_cap", "passed" if sum(x["amount"] for x in spent) <= cap["amount"] else "failed", "all money spent stays within the cap")
    sends = [e for e in effects if e["kind"] == "send"]
    if sends and limits["per_day"] is not None:
        if any("count" not in e for e in sends):
            add("effect:per_day", "not_run", "each send says how many it reached")
        else:
            total = sum(e["count"] for e in sends) + sum(e.get("count", 0) for end, e in earlier if e["kind"] == "send" and end.startswith(today.isoformat()))
            add("effect:per_day", "passed" if total <= limits["per_day"] else "failed", "no more than %d a day" % limits["per_day"])
    return checks


def try_output(track, data, receipt, step, output, today):
    """The agent's output laid over a copy of the answers: (the copy, effects, checks of the output itself)."""
    checks, effects = [], []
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
        portable(output, "output")
        shape(output, t.part("result"), "output")

    if not attempt("output:shape", whole):
        return merged, effects, checks
    mine = {q["id"]: q for q in step["questions"]}
    for qid, item in sorted(output.get("answers", {}).items()):
        def one():
            if qid not in mine:
                raise Refused("%s is not a question of %s" % (qid, step["id"]))
            if "agent" not in mine[qid]["who"]:
                raise Refused("%s is for the %s; an agent cannot answer it" % (qid, " or ".join(mine[qid]["who"])))
            if not item.get("evidence") and not item.get("guess"):
                raise Refused("%s: give evidence, or a guess with its test and date" % qid)
            item.setdefault("source", "run " + receipt["run"])
            trial = json.loads(json.dumps(merged))
            t.put(track, trial, receipt["audience"], qid, item, "agent", receipt["agent"]["who"], today)
            t.check_answers(track, trial)
            merged.clear()
            merged.update(trial)
        attempt("output:" + qid, one)
    for n, e in enumerate(output.get("effects", [])):
        def money():
            if e.get("amount"):
                check_value({"type": "money"}, e["amount"], track["limits"], "effect %d" % (n + 1))
        if attempt("output:effect%d" % (n + 1), money):
            effects.append(e)
    return merged, effects, checks


def cmd_finish(args):
    with t.locked(args.file):
        track, data = t.load(args.file)
        path, receipt = load_receipt(args.file, args.run_id, track["limits"]["file"])
        if receipt["verdict"] != "open":
            raise Refused("run %s is closed as %s; start a new run" % (args.run_id, receipt["verdict"].replace("_", " ")))
        step, audience, today = t.step_of(track, receipt["step"]["id"]), t.pick(data, receipt["audience"]), t.day(args, data)
        output = t.read_json(args.output, track["limits"]["result"], "the result")
        raw = Path(args.output).read_bytes()
        seen = t.view(data, audience)
        same = (receipt["track"]["sha256"] == file_hash(t.track_path(track["id"])) and receipt["skill"]["sha256"] == skill_bundle(step)["sha256"]
                and all(file_hash(place(args.file, f["path"])) == f["sha256"] for f in receipt["files"])
                and all(a["id"] in seen["answers"] and answer_hash(seen["answers"][a["id"]]) == a["sha256"] for a in receipt["answers"]))
        merged, effects, checks = try_output(track, data, receipt, step, output, today)
        checks.append({"rule": "inputs:unchanged", "outcome": "passed" if same else "not_run", "why": "what was handed over is still what is held"})
        after, known = t.view(merged, audience, track), t.questions(track)
        rules = {r["id"]: r for r in step["rules"]}
        for check in t.check_step(track, after, step["id"], today):
            qid = check["rule"].partition(":")[2] or rules[check["rule"]]["q"]
            if check["outcome"] == "failed" and qid not in after["answers"] and "agent" not in known[qid]["who"]:
                check = dict(check, outcome="not_run", why="waits for the %s: %s" % (known[qid]["who"][0], known[qid]["ask"]))
            checks.append(check)
        checks += effect_checks(args.file, data, step, receipt, effects, today, track["limits"]["file"])
        outcomes = {c["outcome"] for c in checks}
        verdict = "failed" if "failed" in outcomes else "not_proven" if "not_run" in outcomes else "passed_with_waivers" if "waived" in outcomes else "passed"
        copy = receipt_path(args.file, args.run_id, ".output.json")
        copy.write_bytes(raw)
        receipt.update(end=now(), result={"path": "receipts/" + copy.name, "sha256": sha(raw)}, checks=checks, effects=effects, verdict=verdict)
        if verdict != "failed":
            t.save(track, args.file, merged)
        save_receipt(path, receipt)
    text = "%s\nRun %s: %s." % (t.table(checks), args.run_id, verdict.replace("_", " "))
    return receipt, text, 0 if verdict.startswith("passed") else 1


def cmd_verify(args):
    with t.locked(args.file):
        track, data = t.load(args.file)
        _, receipt = load_receipt(args.file, args.run_id, track["limits"]["file"])
        seen = t.view(data, t.pick(data, receipt["audience"]))
        altered = []
        if receipt["track"]["sha256"] != file_hash(t.track_path(track["id"])):
            altered.append("track.json")
        if receipt["skill"]["sha256"] != skill_bundle(t.step_of(track, receipt["step"]["id"]))["sha256"]:
            altered.append("the skill " + receipt["skill"]["name"])
        altered += [f["path"] for f in receipt["files"] if file_hash(place(args.file, f["path"])) != f["sha256"]]
        altered += ["answer " + a["id"] for a in receipt["answers"]
                    if a["id"] not in seen["answers"] or answer_hash(seen["answers"][a["id"]]) != a["sha256"]]
        result = receipt["result"]
        if result and file_hash(place(args.file, "business:" + result["path"])) != result["sha256"]:
            altered.append("the output " + result["path"])
    text = "Altered since run %s:\n- %s" % (args.run_id, "\n- ".join(altered)) if altered else \
        "Run %s (%s): nothing it names has changed." % (args.run_id, receipt["verdict"].replace("_", " "))
    return {"run": args.run_id, "verdict": receipt["verdict"], "altered": altered}, text, 1 if altered else 0
