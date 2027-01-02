"""Shapes, values, hashes and rules: everything that decides, with no files and no clock.

vectors/ shows what each part decides, so another implementation can show it decides the same.
"""
import datetime
import decimal
import hashlib
import json
import re
import unicodedata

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
            if not (isinstance(row, dict) and {"id", "cells"} <= set(row) <= {"id", "cells", "evidence", "status", "confirmed_by", "added", "past", "wrote"}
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


def in_range(rule):
    """The rule with its records named by its range: the audience's own, or with "range": "business" the whole business's.
    Everything that reads what a rule reads comes through here."""
    if rule.get("range") != "business":
        return rule
    def named(q):
        return "@business_records" if q == "@records" else q
    rule = dict(rule, q=named(rule["q"]))
    if "plus" in rule:
        rule["plus"] = dict(rule["plus"], q=named(rule["plus"]["q"]))
    return rule


def faulty(rule, answers):
    """The lines of a rule's table that are at fault, as {line id: the columns it is about}. Rules about a number,
    an order or a whole list name no line."""
    answer, kind = answers.get(rule["q"]), rule["kind"]
    if not answer or not isinstance(answer["value"], list) or kind not in ("filled", "blank", "once", "one_of", "refers", "same_by"):
        return {}
    rows = matching([cells(r) for r in answer["value"] if isinstance(r, dict)], rule)
    column, out, first = rule.get("column"), {}, {}
    theirs = None
    if kind == "refers":
        other = answers.get(rule["to"]["q"])
        key = rule["to"].get("column")
        theirs = [] if not other else [cells(r).get(key) for r in other["value"]] if key else [other["value"]]
    for row in rows:
        if kind == "filled":
            wrong = [c for c in rule["columns"] if not filled(row, c)]
        elif kind == "blank":
            wrong = [c for c in rule["columns"] if filled(row, c)]
        elif kind == "once":
            wrong = [column] if not filled(row, column) or row[column] in first else []
            first.setdefault(row.get(column), row["id"])
        elif kind == "one_of":
            wrong = [column] if column and row.get(column) not in rule["values"] else []
        elif kind == "refers":
            wrong = [column] if row.get(column) in (None, "") or row.get(column) not in theirs else []
        else:
            wrong = [column] if filled(row, rule["by"]) and first.setdefault(row[rule["by"]], row.get(column)) != row.get(column) else []
        if wrong:
            out[row["id"]] = wrong
    return out


def decided(q, value):
    """The part of an answer the owner decides on. The rest is progress: it changes without a new confirmation."""
    if q.get("progress"):
        return None
    if q["type"] != "table" or not isinstance(value, list):
        return value
    moving = {c["id"] for c in q["columns"] if c.get("progress")}
    return [{"id": r["id"], "cells": {k: v for k, v in r["cells"].items() if k not in moving}} for r in sorted(value, key=lambda r: r["id"])]


# every kind of rule there is; a step with any other kind is held, whatever the rule says about lines
KINDS = ("present", "at_least", "one_of", "not_older", "evidence", "in_order", "once", "same_by", "filled", "blank", "rows_are", "sum_max", "sum_min", "refers", "has_entry")


def decide(rule, answers, today):
    """One rule against {question id: answer}, on the day given. Returns (passed, failed or not_run; why or None)."""
    rule = in_range(rule)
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
    if kind == "same_by":
        first = {}
        return verdict(all(first.setdefault(row[rule["by"]], row.get(rule["column"])) == row.get(rule["column"]) for row in matching(rows, rule) if filled(row, rule["by"])))
    if kind == "filled":
        return verdict(all(filled(row, c) for row in matching(rows, rule) for c in rule["columns"]))
    if kind == "blank":
        return verdict(not any(filled(row, c) for row in matching(rows, rule) for c in rule["columns"]))
    if kind == "rows_are":
        return verdict([row.get(rule["column"]) for row in rows] == rule["values"])
    if kind in ("sum_max", "sum_min"):
        why, total, limit = added_up(rule, answers)
        if why:
            return "not_run", why
        return verdict(total <= limit if kind == "sum_max" else total >= limit)
    if kind in ("refers", "has_entry"):
        other = answers.get(rule["to"]["q"])
        mine = [row.get(rule["column"]) for row in matching(rows, rule)]
        if not other:
            return ("not_run", "%s has no answer" % rule["to"]["q"]) if mine else ("passed", None)
        column = rule["to"].get("column")
        theirs = [cells(row).get(column) for row in other["value"]] if column else [other["value"]]
        return verdict(all(v not in (None, "") and v in theirs for v in mine))
    return "not_run", "unknown kind of rule: %s" % kind


def round_line(block, answers, records):
    """A round's figures from its answers and its records (rows), so that nobody types a sum. None until there is a target."""
    target = answers.get(block["target"])
    if not target:
        return None
    currency = target["value"]["currency"]
    held = [cells(r) for r in records]

    def money(amount):
        return {"amount": amount, "currency": currency}

    def at(stages):
        return sum(row["amount"]["amount"] for row in held if row["stage"] in stages and filled(row, "amount") and row["amount"]["currency"] == currency)

    goal, signed = target["value"]["amount"], at(block["signed"])
    listed = {r["id"] for r in answers[block["list"]]["value"]} if block["list"] in answers else set()
    over = max(0, signed - goal)
    most, documents = answers.get(block["maximum"]), answers.get(block["documents"]["q"])
    allowed = None
    if over and most and documents and most["value"]["currency"] == currency:
        allowed = signed <= most["value"]["amount"] and documents["value"] in block["documents"]["allow_over"]
    return {"target": money(goal), "signed": money(signed), "received": money(at(block["received"])), "open": money(max(0, goal - signed)),
            "yes_in_words": money(at(block["words"])), "oversubscribed_by": money(over), "oversubscription_allowed": allowed,
            "not_on_the_list": [{"id": row["id"], "who": row.get("who", "")} for row in held if row.get("row") not in listed and row.get("stage") not in block["gone"] and row.get("who") != "erased"],
            "other_currencies": sorted({row["amount"]["currency"] for row in held if filled(row, "amount")} - {currency})}


def added_up(rule, answers):
    """A sum rule's two sides as (why it cannot be added or None, total, limit)."""
    value = answers[rule["q"]]["value"]
    summed = matching([cells(r) for r in value] if isinstance(value, list) else [], rule)
    added = []
    if "plus" in rule:
        # a second list; a row of the first that the second already has (by id), or has dropped, is not counted
        plus = rule["plus"]
        if plus["q"] not in answers:
            return "%s has no answer" % plus["q"], None, None
        mine, theirs = plus["same"]
        second = [cells(r) for r in answers[plus["q"]]["value"]]
        held = matching(second, plus)
        known = held + (matching(second, {"where": plus["drop"]}) if "drop" in plus else [])
        taken = {row[theirs] for row in known if filled(row, theirs)}
        summed = [row for row in summed if row.get(mine) not in taken]
        added = [row[plus["column"]] for row in held if filled(row, plus["column"])]
    amounts = added + ([row[rule["column"]] for row in summed if filled(row, rule["column"])] if "column" in rule else [value])
    bound = rule["kind"][4:]
    other = rule.get(bound + "_q")
    if other and other not in answers:
        return "%s has no answer" % other, None, None
    limit = answers[other]["value"] if other else rule[bound]
    currencies = sorted({x["currency"] for x in amounts + [limit] if isinstance(x, dict)})
    if len(currencies) > 1:
        return "%s cannot be added together" % " and ".join(currencies), None, None
    if len({isinstance(x, dict) for x in amounts + [limit]}) > 1:
        return "a bare number cannot be held against money", None, None
    plain = lambda x: number(x["amount"] if isinstance(x, dict) else x)
    return None, sum(map(plain, amounts)), plain(limit)


def short_by(rule, answers):
    """How far a sum_min is from its limit, as money where the limit is money; None where it cannot be added."""
    rule = in_range(rule)
    if rule["q"] not in answers:
        return None
    why, total, limit = added_up(rule, answers)
    if why:
        return None
    bound = answers[rule["min_q"]]["value"] if "min_q" in rule else rule["min"]
    gap = int(max(0, limit - total))
    return {"amount": gap, "currency": bound["currency"]} if isinstance(bound, dict) else gap


def value_hash(answer):
    """The content of an answer, apart from who confirmed which part of it."""
    value = answer["value"]
    if isinstance(value, list):
        value = [{"id": r["id"], "cells": r["cells"]} if isinstance(r, dict) else r for r in value]
    return sha(canonical(value))


def answer_hash(answer):
    """The whole answer as handed over, apart from status and confirmation."""
    def bare(item):
        return {k: v for k, v in item.items() if k not in ("status", "confirmed_by", "wrote")}
    whole = bare(answer)
    if isinstance(whole["value"], list):
        whole["value"] = [bare(r) if isinstance(r, dict) else r for r in whole["value"]]
    return sha(canonical(whole))


# ---------------------------------------------------------------- names: the one place where they are compared

# what is typed where a plain mark was meant
PLAIN = dict.fromkeys("\u2018\u2019\u201a\u201b\u2032\u02bc\u00b4", "'")
PLAIN.update(dict.fromkeys("\u201c\u201d\u201e\u201f\u00ab\u00bb\u2033", '"'))
PLAIN.update(dict.fromkeys("\u2010\u2011", "-"))
ESCAPE = re.compile(r'\\(u[dD][89abAB][0-9a-fA-F]{2}\\u[dD][c-fC-F][0-9a-fA-F]{2}|u[0-9a-fA-F]{4}|["\\/bfnrt])')  # the first: one letter in two halves


def unescaped(marks):
    """One round of reading what JSON writes as an escape; each character keeps where it stood."""
    text, out, i = "".join(c for c, _, _ in marks), [], 0
    for found in ESCAPE.finditer(text):
        code = found[1]
        c = bytes.fromhex(code.replace("\\u", "")[1:]).decode("utf-16-be", "surrogatepass") if len(code) > 1 else code if code in '"\\/' else " "
        out += marks[i:found.start()] + [(c, marks[found.start()][1], marks[found.end() - 1][2])]
        i = found.end()
    return out + marks[i:]


def reading(text, cased=False):
    """(the text as a person reads it, where each of its characters stands in the original). Escapes are undone as often as
    there are any, letters and their marks are brought to one form, any run of white space is one space, invisible
    characters are not there, typographic quotation marks are plain ones, and unless cased, capitals are small letters."""
    marks = [(c, n, n + 1) for n, c in enumerate(text)]
    for _ in range(32):  # escaped text escaped again, far deeper than any program writes it
        if not ESCAPE.search("".join(c for c, _, _ in marks)):
            break
        marks = unescaped(marks)
    letters = []
    for c, start, end in marks:
        if unicodedata.category(c) == "Cf" or c == "\u034f" or "\ufe00" <= c <= "\ufe0f":
            continue
        if unicodedata.category(c) == "Cs":
            c = "\ufffd"  # half a letter: something stands there, though not what
        # a mark, or the second or third part of a Korean syllable, belongs to the letter before it
        if letters and (unicodedata.category(c)[0] == "M" or "\u1160" <= c <= "\u11ff"):
            letters[-1] = (letters[-1][0] + c, letters[-1][1], end)
        else:
            letters.append((c, start, end))
    out, spans = [], []
    for letter, start, end in letters:
        letter = unicodedata.normalize("NFC", letter)
        letter = " " if letter.isspace() else PLAIN.get(letter, letter if cased else unicodedata.normalize("NFC", letter.casefold()))
        if letter == " " and out and out[-1] == " ":
            spans[-1] = (spans[-1][0], end)
            continue
        out += letter
        spans += [(start, end)] * len(letter)
    return "".join(out), spans


def name_key(name, cased=False):
    """Two spellings of a name a person reads as one have one key."""
    return reading(str(name), cased)[0].strip()


class Named:
    """Finds these names, as whole words, in any way of writing them. With cased, capitals count."""

    def __init__(self, names, cased=False):
        self.cased, self.keys = cased, {name_key(n, cased) for n in names} - {""}
        longest = sorted(self.keys, key=lambda k: (-len(k), k))
        self.pattern = re.compile(r"(?<!\w)(?:%s)(?!\w)" % "|".join(map(re.escape, longest))) if longest else None

    def spans(self, text):
        """Where they stand in the original text."""
        if not self.pattern:
            return []
        read, at = reading(text, self.cased)
        # never half a letter: a name that ends before a vowel sign is somebody else's
        return [(at[m.start()][0], at[m.end() - 1][1]) for m in self.pattern.finditer(read) if m.end() == len(at) or at[m.end()] != at[m.end() - 1]]

    def sub(self, word, text):
        """The text with each of them replaced; a field that holds nothing but the name holds nothing but the word."""
        if name_key(text, self.cased) in self.keys:
            return word
        for start, end in reversed(self.spans(text)):
            text = text[:start] + word + text[end:]
        return text
