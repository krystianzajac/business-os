#!/usr/bin/env python3
"""The growth track: seven steps from who buys to what it earned, held as data, checked by rules.

Standard library only, Python 3.9+, on macOS or Linux. Every command takes --json. Exit status: 0 done, 1 refused
or failed, 2 wrong usage. The rules are in track.json, the shapes in schemas/, decision examples in vectors/.
"""
import argparse
import contextlib
import datetime
import fcntl
import hashlib
import json
import os
import secrets
import sys
import tempfile
from pathlib import Path

HERE = Path(__file__).resolve().parent
REPO = HERE.parents[2]
TYPES = {"object": dict, "array": list, "string": str, "boolean": bool, "null": type(None), "integer": int, "number": (int, float)}


class Refused(Exception):
    pass


def canonical(value):
    return json.dumps(value, sort_keys=True, separators=(",", ":"), ensure_ascii=False).encode("utf-8")


def sha(data):
    return hashlib.sha256(data).hexdigest()


def shape(value, schema, where):
    """The part of JSON Schema that schemas/ uses."""
    kinds = schema.get("type")
    if kinds:
        kinds = [kinds] if isinstance(kinds, str) else kinds
        if not any(isinstance(value, TYPES[k]) and not (isinstance(value, bool) and k != "boolean") for k in kinds):
            raise Refused("%s: expected %s" % (where, " or ".join(kinds)))
    if "enum" in schema and value not in schema["enum"]:
        raise Refused("%s: %r is not one of %s" % (where, value, ", ".join(schema["enum"])))
    if "anyOf" in schema:
        for option in schema["anyOf"]:
            with contextlib.suppress(Refused):
                shape(value, option, where)
                break
        else:
            raise Refused("%s: give evidence, or a guess with its test and date" % where)
    if isinstance(value, dict):
        props, rest = schema.get("properties", {}), schema.get("additionalProperties", True)
        for name in schema.get("required", []):
            if name not in value:
                raise Refused("%s: %s is missing" % (where, name))
        for name, item in value.items():
            if name in props:
                shape(item, props[name], "%s.%s" % (where, name))
            elif rest is False:
                raise Refused("%s: unknown field %s" % (where, name))
            elif isinstance(rest, dict):
                shape(item, rest, "%s.%s" % (where, name))
    if isinstance(value, list):
        if len(value) < schema.get("minItems", 0):
            raise Refused("%s: is empty" % where)
        for n, item in enumerate(value):
            shape(item, schema.get("items", {}), "%s[%d]" % (where, n))


def schema(name):
    return json.loads((HERE / "schemas" / (name + ".schema.json")).read_text(encoding="utf-8"))


def load_track():
    track = json.loads((HERE / "track.json").read_text(encoding="utf-8"))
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


def as_date(text, where="date"):
    try:
        return datetime.date.fromisoformat(text)
    except (ValueError, TypeError):
        raise Refused("%s: %r is not a date written YYYY-MM-DD" % (where, text))


def is_number(value):
    return isinstance(value, (int, float)) and not isinstance(value, bool) and value == value and abs(value) != float("inf")


def check_value(q, value, where):
    """Refuses a value that does not fit the question's type and limits."""
    kind, limits = q["type"], q.get("limits", {})

    def bad(why):
        raise Refused("%s: %s" % (where, why))

    if kind in ("text", "choice", "date"):
        if not isinstance(value, str) or not value.strip():
            bad("expected words")
        if kind == "choice" and value not in q["choices"]:
            bad("choose one of " + ", ".join(q["choices"]))
        if kind == "date":
            as_date(value, where)
        if len(value) > limits.get("max_chars", len(value)):
            bad("longer than %d characters" % limits["max_chars"])
    elif kind in ("number", "money"):
        if kind == "money":
            if not (isinstance(value, dict) and set(value) == {"amount", "currency"} and isinstance(value["currency"], str)
                    and len(value["currency"]) == 3 and value["currency"].isupper()):
                bad('money is {"amount": 12.5, "currency": "GBP"}')
            value = value["amount"]
        if not is_number(value):
            bad("expected a number")
        if value < limits.get("min", value) or value > limits.get("max", value):
            bad("outside its limits")
    elif kind in ("list", "table"):
        if not isinstance(value, list):
            bad("expected a list")
        if len(value) > limits.get("max_items", len(value)):
            bad("more than %d entries" % limits["max_items"])
        for n, row in enumerate(value):
            if kind == "list":
                if not isinstance(row, str) or not row.strip():
                    bad("entry %d is not words" % (n + 1))
                continue
            columns = {c["id"]: c for c in q["columns"]}
            if not isinstance(row, dict) or set(row) - set(columns):
                bad("row %d has an unknown column; the columns are %s" % (n + 1, ", ".join(columns)))
            for name, cell in row.items():
                if cell not in ("", None):
                    check_value(columns[name], cell, "%s row %d %s" % (where, n + 1, name))
    elif kind == "score":
        if not (isinstance(value, dict) and set(value) == {"question", "asked", "answers"} and isinstance(value["question"], str)
                and type(value["asked"]) is int and isinstance(value["answers"], list)
                and all(type(a) is int and 0 <= a <= 5 for a in value["answers"]) and len(value["answers"]) <= value["asked"]):
            bad("a score is the question, how many were asked and each answer from 0 to 5; the average is worked out, never typed")


def score_summary(value):
    n = len(value["answers"])
    return {"asked": value["asked"], "answered": n, "average": round(sum(value["answers"]) / n, 1) if n else None}


# ---------------------------------------------------------------- rules

def filled(row, column):
    return row.get(column) not in (None, "", [])


def matching(rows, rule):
    return [row for row in rows if all(row.get(c) in allowed for c, allowed in rule.get("where", {}).items())]


def decide(rule, answers, today):
    """One rule against {question id: answer}. Returns passed, failed or not_run (something it reads is missing)."""
    kind, answer = rule["kind"], answers.get(rule["q"])
    if kind == "present":
        return "passed" if answer else "failed"
    if not answer:
        return "not_run"
    value = answer["value"]
    rows = value if isinstance(value, list) else []

    def verdict(ok):
        return "passed" if ok else "failed"

    if kind == "at_least":
        return verdict(len(matching(rows, rule) if "where" in rule else rows) >= rule["n"])
    if kind == "one_of":
        found = [row.get(rule["column"]) for row in matching(rows, rule)] if "column" in rule else [value]
        return verdict(all(v in rule["values"] for v in found))
    if kind == "not_older":
        return verdict((today - as_date(value)).days <= rule["days"])
    if kind == "evidence":
        return verdict(sum(e["kind"] in rule["of"] for e in answer["evidence"]) >= rule["n"])
    if kind == "filled":
        return verdict(all(filled(row, c) for row in matching(rows, rule) for c in rule["columns"]))
    if kind == "rows_are":
        return verdict([row.get(rule["column"]) for row in rows] == rule["values"])
    if kind == "sum_max":
        amounts = [row.get(rule["column"]) for row in matching(rows, rule) if filled(row, rule["column"])] if "column" in rule else [value]
        limit = rule.get("max")
        if "max_q" in rule:
            if rule["max_q"] not in answers:
                return "not_run"
            limit = answers[rule["max_q"]]["value"]
        if len({x["currency"] for x in amounts + [limit] if isinstance(x, dict)}) > 1:
            return "failed"
        plain = lambda x: x["amount"] if isinstance(x, dict) else x
        return verdict(round(sum(plain(x) for x in amounts), 2) <= plain(limit))
    if kind in ("refers", "has_entry"):
        other = answers.get(rule["to"]["q"])
        mine = [row.get(rule["column"]) for row in matching(rows, rule)]
        if not other:
            return "not_run" if mine else "passed"
        column = rule["to"].get("column")
        theirs = [row.get(column) for row in other["value"]] if column else [other["value"]]
        return verdict(all(v not in (None, "") and v in theirs for v in mine))
    raise Refused("unknown rule kind %r" % kind)


def check_step(track, data, name, today):
    """Every rule of a step, and each required question, as [{rule, outcome, why}]."""
    step, answers, path = step_of(track, name), data["answers"], data["path"]
    checks = []
    for q in step["questions"]:
        if not applies(q, path) or not (q["required"] or q["id"] in answers):
            continue
        a = answers.get(q["id"])
        outcome = "failed" if not a else "passed"
        why = "answered" if a else "not answered: " + q["ask"]
        if a and q["evidence"] and not a["evidence"]:
            outcome, why = "failed", "needs evidence, a guess will not do: " + q["ask"]
        checks.append({"rule": "answered:" + q["id"], "outcome": outcome, "why": why})
    for rule in step["rules"]:
        if applies(rule, path):
            checks.append({"rule": rule["id"], "outcome": decide(rule, answers, today), "why": rule["say"]})
    return checks


# ---------------------------------------------------------------- the business's files

def inside(folder, path):
    """The real path of a file the business may hold; a link that leads elsewhere is refused."""
    real, root = Path(os.path.realpath(path)), Path(os.path.realpath(folder))
    if root != real and root not in real.parents:
        raise Refused("%s leads out of the business folder" % path)
    return real


def check_answers(track, data):
    shape(data, schema("answers"), "answers")
    if data["track"] != {"id": track["id"], "version": track["version"]}:
        raise Refused("answers were written for track %s and this is %s %s: migrate them first"
                      % (" ".join(data["track"].values()), track["id"], track["version"]))
    known = questions(track)
    for qid, a in data["answers"].items():
        if qid not in known:
            raise Refused("unknown question %s" % qid)
        q = known[qid]
        check_value(q, a["value"], qid)
        as_date(a["date"], qid)
        for e in a["evidence"]:
            as_date(e["date"], qid)
        if a["guess"]:
            as_date(a["guess"]["by"], qid)
        role, name = a["given_by"]["role"], a["given_by"]["name"]
        if role not in q["who"]:
            raise Refused("%s: %s cannot answer this; it is for %s" % (qid, role, " or ".join(q["who"])))
        if role == "owner" and name != data["owner"]:
            raise Refused("%s: the owner is %s, not %s" % (qid, data["owner"], name))
        if a["status"] == "confirmed":
            by = (a.get("confirmed_by") or {}).get("name")
            if not by or (by != data["owner"] and ("agent" not in q["confirm"] or by == name)):
                raise Refused("%s: only %s confirms this" % (qid, data["owner"]))


def load(file):
    file = Path(file)
    real = inside(file.parent, file)
    if not real.is_file():
        raise Refused("%s does not exist; run init first" % file)
    track = load_track()
    data = json.loads(real.read_text(encoding="utf-8"))
    check_answers(track, data)
    return track, data


def write(path, value):
    """Temporary file, then rename, so a reader sees the old file or the new one."""
    handle, temporary = tempfile.mkstemp(dir=str(path.parent), prefix=".track-")
    with os.fdopen(handle, "w", encoding="utf-8") as out:
        json.dump(value, out, indent=1, ensure_ascii=False)
        out.write("\n")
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


@contextlib.contextmanager
def changing(file):
    with locked(file):
        track, data = load(file)
        yield track, data
        check_answers(track, data)
        write(inside(Path(file).parent, file), data)


# ---------------------------------------------------------------- status and answers

def step_status(track, data, step, today, done):
    path, answers = data["path"], data["answers"]
    mine = [q for q in step["questions"] if applies(q, path)]
    held = [answers[q["id"]] for q in mine if q["id"] in answers]
    checks = check_step(track, data, step["id"], today) if mine else []
    wrong = [c for c in checks if c["outcome"] != "passed"]
    missing = [q for q in mine if q["required"] and q["id"] not in answers]
    ready = [q for q in missing if all(n in answers or n not in [m["id"] for m in missing] for n in q["needs"])]
    question = (ready or missing or [None])[0]
    open_needs = [n for n in step["needs"] if n not in done]
    required = [answers.get(q["id"]) for q in mine if q["required"]]
    confirmed = bool(required) and all(a and a["status"] == "confirmed" for a in required) and all(a["status"] == "confirmed" for a in held)
    if step["id"] in data["reopened"]:
        state, why = "out_of_date", "reopened by " + ", ".join(data["reopened"][step["id"]])
    elif any(a["status"] == "out_of_date" for a in held):
        state, why = "out_of_date", "an answer is marked out of date"
    elif confirmed and wrong:
        state, why = "out_of_date", wrong[0]["why"]
    elif open_needs:
        state, why = "blocked", "%s is not confirmed" % open_needs[0]
    elif not held:
        state, why = "empty", "no answers yet"
    elif wrong:
        state, why = "in_work", wrong[0]["why"]
    elif not confirmed:
        state, why = "ready_for_owner", "every check passes; %s confirms" % data["owner"]
    else:
        state, why = "confirmed", "confirmed by %s" % data["owner"]
    ask = None
    if question and state != "blocked":
        ask = {"id": question["id"], "ask": question["ask"], "who": question["who"], "paste": question["paste"]}
    return {"step": step["id"], "state": state, "why": why, "next_question": ask}


def status(track, data, today):
    done, out = [], []
    for step in track["steps"]:
        row = step_status(track, data, step, today, done)
        if row["state"] == "confirmed":
            done.append(step["id"])
        out.append(row)
    return out


def put(data, qid, value, evidence, guess, source, role, name, today):
    old = data["answers"].get(qid)
    data["answers"][qid] = {"version": old["version"] + 1 if old else 1, "value": value, "status": "proposed", "evidence": evidence,
                            "guess": guess, "source": source, "date": today.isoformat(), "given_by": {"role": role, "name": name},
                            "confirmed_by": None}


def read_json(path):
    try:
        return json.loads(Path(path).read_text(encoding="utf-8"))
    except (OSError, ValueError) as error:
        raise Refused("cannot read %s: %s" % (path, error))


GIVEN = {"type": "object", "required": ["value"], "additionalProperties": False,
         "properties": {"value": {}, "evidence": {"type": "array"}, "guess": {"type": ["object", "null"]}, "source": {"type": "string"}}}


def cmd_init(args, today):
    file, track = Path(args.file), load_track()
    if file.exists() or file.is_symlink():
        raise Refused("%s exists already" % file)
    data = {"track": {"id": track["id"], "version": track["version"]}, "business": args.business, "owner": args.owner,
            "path": args.path, "sheet": None, "answers": {}, "reopened": {}}
    file.parent.mkdir(parents=True, exist_ok=True)
    with locked(file):
        check_answers(track, data)
        write(file, data)
    return {"file": str(file), "path": args.path}, "Started %s on path %s. Next: status." % (args.business, args.path)


def cmd_status(args, today):
    track, data = load(args.file)
    rows = status(track, data, today)
    lines = []
    for row in rows:
        lines.append("%-11s %-16s %s" % (row["step"], row["state"].replace("_", " "), row["why"]))
        if row["next_question"]:
            lines.append("%-11s ask %s: %s" % ("", " or ".join(row["next_question"]["who"]), row["next_question"]["ask"]))
    return {"steps": rows}, "\n".join(lines)


def cmd_check(args, today):
    track, data = load(args.file)
    checks = check_step(track, data, args.step, today)
    if not checks:
        raise Refused("%s has no questions or rules yet" % args.step)
    ok = all(c["outcome"] == "passed" for c in checks)
    extra = {}
    score = data["answers"].get("offer.score")
    if args.step == "offer" and score:
        extra["score"] = score_summary(score["value"])
    text = "\n".join("%-8s %-28s %s" % (c["outcome"].replace("_", " "), c["rule"], c["why"]) for c in checks)
    return dict(extra, step=args.step, passed=ok, checks=checks), text, 0 if ok else 1


def cmd_answer(args, today):
    """A person's own answer: the owner, or a buyer in their own words. Agents answer through start and finish."""
    given = read_json(args.input)
    shape(given, {"type": "object", "additionalProperties": GIVEN}, "input")
    with changing(args.file) as (track, data):
        name = args.by
        for qid, item in given.items():
            if qid not in questions(track):
                raise Refused("unknown question %s" % qid)
            evidence = item.get("evidence") or [{"kind": args.role + "_words", "source": item.get("source", "said by " + name),
                                                 "date": today.isoformat(), "quote": item["value"] if isinstance(item["value"], str) else "",
                                                 "checked_by": None}]
            put(data, qid, item["value"], evidence, item.get("guess"), item.get("source", "said by " + name), args.role, name, today)
    return {"answered": sorted(given)}, "Recorded %d answer(s) from %s." % (len(given), name)


def cmd_confirm(args, today):
    with changing(args.file) as (track, data):
        known = questions(track)
        if args.what in known:
            ids, step = [args.what], None
            if args.what not in data["answers"]:
                raise Refused("%s has no answer to confirm" % args.what)
        else:
            step = step_of(track, args.what)
            if args.by != data["owner"]:
                raise Refused("only %s confirms a step" % data["owner"])
            failed = [c for c in check_step(track, data, args.what, today) if c["outcome"] != "passed"]
            if failed or not step["questions"]:
                raise Refused("%s is not ready: %s" % (args.what, failed[0]["why"] if failed else "no questions yet"))
            open_needs = [r["step"] for r in status(track, data, today) if r["step"] in step["needs"] and r["state"] != "confirmed"]
            if open_needs:
                raise Refused("confirm %s first" % open_needs[0])
            ids = [q["id"] for q in step["questions"] if q["id"] in data["answers"] and applies(q, data["path"])]
        for qid in ids:
            a, q = data["answers"][qid], known[qid]
            if args.by != data["owner"] and ("agent" not in q["confirm"] or args.by == a["given_by"]["name"]):
                raise Refused("%s: only %s confirms this" % (qid, data["owner"]))
            a["status"], a["confirmed_by"] = "confirmed", {"name": args.by, "date": today.isoformat()}
        if step:
            data["reopened"].pop(step["id"], None)
    return {"confirmed": ids, "by": args.by}, "%s confirmed %s." % (args.by, args.what)


def cmd_version(args, today):
    track = load_track()
    digest = sha((HERE / "track.json").read_bytes())
    return {"id": track["id"], "version": track["version"], "sha256": digest}, "%s %s %s" % (track["id"], track["version"], digest)


def parser():
    top = argparse.ArgumentParser(prog="track.py", description=__doc__.split("\n")[0])
    sub = top.add_subparsers(dest="command", required=True)

    def command(name, run, help_text, file=True):
        p = sub.add_parser(name, help=help_text)
        p.set_defaults(run=run)
        p.add_argument("--json", action="store_true")
        if file:
            p.add_argument("--file", default="answers.json", help="the business's answers file")
        return p

    p = command("init", cmd_init, "an empty answers file")
    p.add_argument("--business", required=True)
    p.add_argument("--owner", required=True, help="the person who confirms")
    p.add_argument("--path", required=True, choices=["A", "B", "C"])
    command("status", cmd_status, "where each step stands and the next question")
    command("check", cmd_check, "the rules of one step").add_argument("step")
    p = command("answer", cmd_answer, "record a person's own answers")
    p.add_argument("input", help='JSON: {"question id": {"value": ...}}')
    p.add_argument("--by", required=True)
    p.add_argument("--role", default="owner", choices=["owner", "buyer"])
    p = command("confirm", cmd_confirm, "a person's confirmation of a step or a question")
    p.add_argument("what")
    p.add_argument("--by", required=True)
    command("version", cmd_version, "the track's version and hash", file=False)
    return top


def main(argv=None):
    args = parser().parse_args(argv)
    try:
        result = args.run(args, datetime.date.today())
    except (Refused, OSError, ValueError) as error:
        print(json.dumps({"refused": str(error)}) if args.json else "Refused: %s" % error)
        return 1
    data, text = result[0], result[1]
    print(json.dumps(data, indent=1, ensure_ascii=False) if args.json else text)
    return result[2] if len(result) > 2 else 0


if __name__ == "__main__":
    sys.exit(main())
