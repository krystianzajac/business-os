"""Shapes, values, hashes and rules: everything that decides, with no files and no clock.

vectors/ shows what each part decides, so another implementation can show it decides the same.
"""
import contextlib
import datetime
import decimal
import hashlib
import json

TYPES = {"object": dict, "array": list, "string": str, "boolean": bool, "null": type(None), "integer": int}
BIG = 2 ** 53


class Refused(Exception):
    pass


def portable(value, where):
    """What every language writes the same way: ASCII keys and whole numbers (a fraction is written as text)."""
    if isinstance(value, dict):
        for key, item in value.items():
            if not key.isascii():
                raise Refused("%s: the key %r is not ASCII" % (where, key))
            portable(item, "%s.%s" % (where, key))
    elif isinstance(value, list):
        for n, item in enumerate(value):
            portable(item, "%s[%d]" % (where, n))
    elif isinstance(value, float) or (type(value) is int and abs(value) > BIG):
        raise Refused("%s: write a whole number, or the decimal as text" % where)


def canonical(value):
    """JSON in the form of RFC 8785, for values that pass portable()."""
    portable(value, "value")
    return json.dumps(value, sort_keys=True, separators=(",", ":"), ensure_ascii=False).encode("utf-8")


def sha(data):
    return hashlib.sha256(data).hexdigest()


def shape(value, schema, where, root=None):
    """The part of JSON Schema that schemas/ uses."""
    root = root or schema
    if "$ref" in schema:
        return shape(value, root["$defs"][schema["$ref"].rsplit("/", 1)[1]], where, root)
    kinds = schema.get("type")
    if kinds:
        kinds = [kinds] if isinstance(kinds, str) else kinds
        if not any(isinstance(value, TYPES[k]) and not (isinstance(value, bool) and k != "boolean") for k in kinds):
            raise Refused("%s: expected %s" % (where, " or ".join(kinds)))
    if "enum" in schema and value not in schema["enum"]:
        raise Refused("%s: %r is not one of %s" % (where, value, ", ".join(map(str, schema["enum"]))))
    if "anyOf" in schema:
        errors = []
        for option in schema["anyOf"]:
            try:
                shape(value, option, where, root)
                break
            except Refused as error:
                errors.append(str(error))
        else:
            raise Refused(schema.get("because", "%s: %s") % ((where,) if "because" in schema else (where, "; ".join(errors[:2]))))
    if isinstance(value, str) and len(value) > schema.get("maxLength", len(value)):
        raise Refused("%s: longer than %d characters" % (where, schema["maxLength"]))
    if isinstance(value, dict):
        props, rest = schema.get("properties", {}), schema.get("additionalProperties", True)
        for name in schema.get("required", []):
            if name not in value:
                raise Refused("%s: %s is missing" % (where, name))
        for name, item in value.items():
            if name in props:
                shape(item, props[name], "%s.%s" % (where, name), root)
            elif rest is False:
                raise Refused("%s: unknown field %s" % (where, name))
            elif isinstance(rest, dict):
                shape(item, rest, "%s.%s" % (where, name), root)
    if isinstance(value, list):
        if len(value) < schema.get("minItems", 0):
            raise Refused("%s: is empty" % where)
        if len(value) > schema.get("maxItems", len(value)):
            raise Refused("%s: more than %d entries" % (where, schema["maxItems"]))
        for n, item in enumerate(value):
            shape(item, schema.get("items", {}), "%s[%d]" % (where, n), root)


def as_date(text, where="date"):
    try:
        if len(text) == 10:
            return datetime.date.fromisoformat(text)
    except (ValueError, TypeError):
        pass
    raise Refused("%s: %r is not a day written YYYY-MM-DD" % (where, text))


def number(value):
    """A whole number, or a decimal written as text."""
    if type(value) is int:
        return decimal.Decimal(value)
    if isinstance(value, str) and value.replace(".", "", 1).lstrip("-").isdigit():
        return decimal.Decimal(value)
    raise Refused("%r is not a whole number or a decimal written as text" % value)


def is_money(value):
    return (isinstance(value, dict) and set(value) == {"amount", "currency"} and type(value["amount"]) is int and 0 <= value["amount"] <= BIG
            and isinstance(value["currency"], str) and len(value["currency"]) == 3 and value["currency"].isupper())


def check_value(q, value, limits, where):
    """Refuses a value that does not fit the question's type and the limits."""
    kind = q["type"]

    def bad(why):
        raise Refused("%s: %s" % (where, why))

    if kind in ("text", "choice", "date"):
        if not isinstance(value, str) or not value.strip():
            bad("expected words")
        if kind == "choice" and value not in [c["id"] for c in q["choices"]]:
            bad("choose one of " + ", ".join(c["id"] for c in q["choices"]))
        if kind == "date":
            as_date(value, where)
        if len(value) > limits["cell" if q.get("cell") else "text"]:
            bad("longer than %d characters" % limits["cell" if q.get("cell") else "text"])
    elif kind == "number":
        if number(value) < q.get("limits", {}).get("min", number(value)):
            bad("below its lowest value")
    elif kind == "money":
        if not is_money(value):
            bad('money is {"amount": 1250, "currency": "GBP"}, the amount in the smallest unit')
        low = q.get("limits", {}).get("min")
        if low and value["currency"] != low["currency"]:
            bad("its lowest value is in %s" % low["currency"])
        if low and value["amount"] < low["amount"]:
            bad("below its lowest value")
    elif kind in ("list", "table"):
        if not isinstance(value, list):
            bad("expected a list")
        if len(value) > limits["rows"]:
            bad("more than %d rows" % limits["rows"])
        if kind == "list":
            for row in value:
                check_value({"type": "text", "cell": True}, row, limits, where)
            return
        columns = {c["id"]: dict(c, cell=True) for c in q["columns"]}
        seen = set()
        for row in value:
            if not (isinstance(row, dict) and {"id", "cells"} <= set(row) <= {"id", "cells", "evidence", "status", "confirmed_by"}
                    and isinstance(row["id"], str) and row["id"] and row["id"] not in seen):
                bad('each row is {"id": its own id, "cells": {column id: value}}')
            seen.add(row["id"])
            if not isinstance(row["cells"], dict) or set(row["cells"]) - set(columns):
                bad("row %s has an unknown column; the columns are %s" % (row["id"], ", ".join(columns)))
            for name, cell in row["cells"].items():
                if cell != "":
                    check_value(columns[name], cell, limits, "%s row %s %s" % (where, row["id"], name))
    elif kind == "score":
        if not (isinstance(value, dict) and set(value) == {"question", "asked", "answers"} and isinstance(value["question"], str)
                and type(value["asked"]) is int and isinstance(value["answers"], list) and len(value["answers"]) <= value["asked"]
                and all(type(a) is int and 0 <= a <= 5 for a in value["answers"])):
            bad("a score is the question, how many were asked and each answer from 0 to 5; the average is worked out, never typed")


def score_summary(value):
    n = len(value["answers"])
    mean = decimal.Decimal(sum(value["answers"])) / n if n else None
    return {"asked": value["asked"], "answered": n,
            "average": str(mean.quantize(decimal.Decimal("0.1"), rounding=decimal.ROUND_HALF_UP)) if n else None}


# ---------------------------------------------------------------- rules

def cells(row):
    return dict(row["cells"], id=row["id"]) if isinstance(row, dict) else {}


def filled(row, column):
    return row.get(column) not in (None, "", [])


def matching(rows, rule):
    return [row for row in rows if all(row.get(c) in allowed for c, allowed in rule.get("where", {}).items())]


def decide(rule, answers, today):
    """One rule against {question id: answer}, on the day given. Returns (passed, failed or not_run; why or None)."""
    kind, answer = rule["kind"], answers.get(rule["q"])

    def verdict(ok):
        return ("passed" if ok else "failed"), None

    if kind == "present":
        return verdict(bool(answer))
    if not answer:
        return "not_run", "%s has no answer" % rule["q"]
    value = answer["value"]
    rows = [cells(r) for r in value] if isinstance(value, list) else []
    if kind == "at_least":
        return verdict(len(matching(rows, rule) if "where" in rule else value) >= rule["n"])
    if kind == "one_of":
        found = [row.get(rule["column"]) for row in matching(rows, rule)] if "column" in rule else [value]
        return verdict(all(v in rule["values"] for v in found))
    if kind == "not_older":
        return verdict((today - as_date(value)).days <= rule["days"])
    if kind == "evidence":
        held = list(answer.get("evidence", []))
        for row in value if isinstance(value, list) else []:
            held += row.get("evidence", []) if isinstance(row, dict) else []
        return verdict(sum(e["kind"] in rule["of"] for e in held) >= rule["n"])
    if kind == "in_order":
        found = [row.get(rule["column"]) for row in matching(rows, rule)]
        order = rule.get("values")
        if any(v not in order if order else not (isinstance(v, str) and v) for v in found):
            return verdict(False)
        keys = [order.index(v) for v in found] if order else found
        return verdict(keys == sorted(keys))
    if kind == "once":
        found = [row.get(rule["column"]) for row in matching(rows, rule)]
        return verdict(all(v not in (None, "") and found.count(v) == 1 for v in found))
    if kind == "filled":
        return verdict(all(filled(row, c) for row in matching(rows, rule) for c in rule["columns"]))
    if kind == "rows_are":
        return verdict([row.get(rule["column"]) for row in rows] == rule["values"])
    if kind in ("sum_max", "sum_min"):
        amounts = [row[rule["column"]] for row in matching(rows, rule) if filled(row, rule["column"])] if "column" in rule else [value]
        bound = kind[4:]
        other = rule.get(bound + "_q")
        if other and other not in answers:
            return "not_run", "%s has no answer" % other
        limit = answers[other]["value"] if other else rule[bound]
        currencies = sorted({x["currency"] for x in amounts + [limit] if isinstance(x, dict)})
        if len(currencies) > 1:
            return "not_run", "%s cannot be added together" % " and ".join(currencies)
        if len({isinstance(x, dict) for x in amounts + [limit]}) > 1:
            return "not_run", "a bare number cannot be held against money"
        plain = lambda x: number(x["amount"] if isinstance(x, dict) else x)
        total = sum(map(plain, amounts))
        return verdict(total <= plain(limit) if kind == "sum_max" else total >= plain(limit))
    if kind in ("refers", "has_entry"):
        other = answers.get(rule["to"]["q"])
        mine = [row.get(rule["column"]) for row in matching(rows, rule)]
        if not other:
            return ("not_run", "%s has no answer" % rule["to"]["q"]) if mine else ("passed", None)
        column = rule["to"].get("column")
        theirs = [cells(row).get(column) for row in other["value"]] if column else [other["value"]]
        return verdict(all(v not in (None, "") and v in theirs for v in mine))
    return "not_run", "unknown kind of rule: %s" % kind


def value_hash(answer):
    """The content of an answer, apart from who confirmed which part of it."""
    value = answer["value"]
    if isinstance(value, list):
        value = [{"id": r["id"], "cells": r["cells"]} if isinstance(r, dict) else r for r in value]
    return sha(canonical(value))


def answer_hash(answer):
    """The whole answer as handed over, apart from status and confirmation."""
    def bare(item):
        return {k: v for k, v in item.items() if k not in ("status", "confirmed_by")}
    whole = bare(answer)
    if isinstance(whole["value"], list):
        whole["value"] = [bare(r) if isinstance(r, dict) else r for r in whole["value"]]
    return sha(canonical(whole))
