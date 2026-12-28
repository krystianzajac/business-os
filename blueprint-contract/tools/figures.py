#!/usr/bin/env python3
"""The carrier's program for figures: the sums, counts, dates, ages, scores and colours that a decision depends on are worked out here, from saved records, so that no
agent has to. Test mode, reference implementation.

Usage (standard library only, no network):
  figures.py make  --control CONTROL --id figures[-NAME] --item ITEM --spec SPEC.json --now TIME [--draft D-1.json] [--config CONFIG.json --capability CAP]
  figures.py check --control CONTROL --id figures[-NAME] [--draft D-1.json]

SPEC is the carrier's plan, one JSON object: `zone` (a time zone name, such as Europe/London) and `figures`, a list of figures, each with a `name`, an `op` from a
CLOSED list and only the keys that its operation knows (anything else is refused, never ignored). Nothing in a record or a plan is ever evaluated as code or as a pattern:
a filter compares text with text. The operations:
  sum, min, max   `source`, `field`, `unit`; optional `where`, `must_include`, `places`
  count           `source`; optional `where`, `must_include`, `unit`, `distinct` (a field: count the different devices, orders or cases, not the rows; the sheet says which)
  difference      `of`: [A, B], two earlier figures in one unit; optional `places`: A minus B
  share           `of`: [PART, WHOLE], two earlier figures in one unit; optional `places`: PART / WHOLE * 100 percent
  age             `source`, `field`, `in` (seconds, minutes, hours or calendar-days); optional `where`, `must_include`, `scope` (row or record), `places`: the age of an instant at the time of the sheet
  deadline        `source`, `field`, `policy`; optional `where`, `must_include`, `scope`: before, at or after the deadline, to the second
  score           `source`, `policy`; optional `where`, `must_include`, `unit`, `places`: the sum of weight times input over one row; an unknown input gives no score
  colour          `of`: [figures], `policy`: the worst band of its inputs, a boundary belonging to the better band
  smallest-group  `of`: ONE earlier figure; optional `group_by`: the number of DIFFERENT people behind that figure, in the smallest group. It has no source and no filter of its own: it covers
                  exactly the rows that figure used (a figure made from others, the rows of all of them), and the sheet says "behind NAME". Which field stands for a person is stated by the
                  SOURCE (its `person_field`); `unknown` (suppressed) where a source names none or a row names no person
  lines           `source`, `quantity`, `price` (fields), `unit`, `part` (net or tax); optional `where`, `must_include` (never places of its own: the SOURCE states them, as places, default 2); a tax has one
                  of `policy` (a rate row, which also states the field of each line that holds its tax date, which must lie within the rate's validity, and the rounding, per-line or total) or `rate_field`
                  with `rounding_policy` (a row of type rounding, whose value is per-line or total). Each line is rounded to the source's places as it stands on the invoice, and the net is the sum of those lines; the tax is rounded on each line
                  or once on the net of each rate
  gross           `of`: [figures], two or more, each a net or a tax of `lines`: the sum of their SHOWN values. Lines at the same exact rate that are rounded on the total must stand in ONE tax figure of a gross
                  (two tax figures with a rate in common, either rounded on the total, are refused: a split would change the tax); per-line rounding may be split any way, and lines of different rates may share a figure or not: each rate is rounded for itself, with the same result. It has no source, filter, rate or rounding of its own. Every net needs exactly one tax over
                  exactly the same lines (source, quantity, price, filter and rows used), and every tax one net; a row in two pairs is refused (it would be counted twice); exempt lines have a tax at
                  rate 0, which the business states. So the lines add up to the net and the net and the tax to the gross, credit notes included, and an invoice of several rates is several pairs
  date            `source`, `field` (a plain date YYYY-MM-DD), `add` (exactly one of days, weeks, months, years or working-days, a whole number, minus for before); optional `where`, `must_include`, `scope`:
                  a date derived from a start date. Months and years need `end_of_month` (clamp: the last day of a shorter month; refuse: an error); working days need `policy` (a
                  calendar: the weekend as day names and the holidays as dates, possibly an empty list): there is no built-in list of public holidays. Which rule applies, whether days are clear days and when a notice counts as received are not this program's to decide.
A record is `sources/NAME.json` in CONTROL: a `revision` and `rows`, each row with an `id` that is unique. Numbers are exact decimals (a JSON number or plain decimal text,
nothing else), rounded once at the end, half away from zero, to `places` (default 2). An instant is `YYYY-MM-DDTHH:MM:SSZ`, with a numeric offset, or `YYYY-MM-DD HH:MM:SS`
read in the sheet's zone (an hour that does not exist, or that happens twice, is refused); a fraction of a second is refused.

`policy` is `{source, row}`: what only the business decides (a tax rate, a deadline, a working calendar, colour bands, score weights) is never stated in the plan, which is refused if it does. It is a row of a
source record with `type` (rate, instant, calendar, bands or weights), `value` and `confirmed_by`, except for an instant `valid_from` and `valid_to` (the last day; a rate states valid_from), and for bands the `unit` of the figures that they band; a rate is below 1 (0.20, not 20); an instant has an offset or the record states its `zone`, which must be the plan's; the sheet names the row, who confirmed it and the record's revision, so the route check covers it.

`make` works every figure out and writes the figures sheet once, as `sources/ID.json`: per figure its name, value, unit, operation, source with its revision, the rows used AND
the rows left out (with their IDs), and the time; with the item, the draft's fingerprint (`none` before there is a draft) and a revision that this program forms from the
content (never the time). The sheet is a source with a revision like any other, so the form and the service treat it as one. A missing, doubled, non-numeric or
mixed-currency row is an error naming the row, never skipped. With `--draft` the draft must state exactly the plan's figures, on one line `Figures: NAME, NAME` (`Figures: none`)
and one line `Figure NAME: VALUE UNIT` for each; the sheet is made even where a stated value differs, so that the reviewer can say so. With `--config` and `--capability` every
source that a figure uses, and the sheet itself, must be among the route's sources. Inside, every number is an exact fraction, calculated and compared as one; only the text shown is rounded (half away from zero). Sums, smallest and largest values, products and weighted sums are also worked out a second way, in whole numbers of the smallest unit, and the rounding is checked with decimals: a difference stops the run. A share, a difference or an age in minutes has no second calculation, only tests.
`check` works the figures out again from the records as they are now, and says which have moved; with `--draft` it also compares the draft's lines with the sheet.

Exit codes: 0 done (or nothing moved), 1 refused (the plan, a row, the draft or an argument is wrong, something moved, or the ID is taken), 2 a record cannot be read or the program disagrees with itself.
"""
from __future__ import annotations

import argparse
import datetime
import json
import os
import re
import sys
from decimal import ROUND_HALF_UP, Decimal, InvalidOperation, localcontext
from fractions import Fraction
from pathlib import Path
from zoneinfo import ZoneInfo

sys.path.insert(0, str(Path(__file__).resolve().parent))
import checked_actions as CA  # noqa: E402
import cited_sources as CS  # noqa: E402

SHEET_ID = re.compile(r"figures(-[a-z0-9-]{1,24})?")
DECIMAL = re.compile(r"-?(0|[1-9][0-9]*)(\.[0-9]+)?", re.ASCII)
INSTANT = re.compile(r"([0-9]{4})-([0-9]{2})-([0-9]{2})[T ]([0-9]{2}):([0-9]{2}):([0-9]{2})(Z|[+-][0-9]{2}:[0-9]{2})?", re.ASCII)
FIGURES_LINE = re.compile(r"^Figures: (.*\S)[ \t]*$", re.M)
FIGURE_LINE = re.compile(r"^Figure ([a-z][a-z0-9-]{0,31}): (\S+) (\S.*?)[ \t]*$", re.M | re.ASCII)
WORD = re.compile(r"[a-z][a-z-]{0,23}")
DAYS = ("monday", "tuesday", "wednesday", "thursday", "friday", "saturday", "sunday")
PLAIN_DATE = re.compile(r"[0-9]{4}-[0-9]{2}-[0-9]{2}", re.ASCII)
ADD_UNITS = ("days", "weeks", "months", "years", "working-days")
AGE_UNITS = {"seconds": 1, "minutes": 60, "hours": 3600, "calendar-days": None}
SHEET_FIELDS = {"kind", "item", "draft", "draft_sha256", "capability", "time", "zone", "rounding", "spec", "figures", "revision"}
ENTRY_FIELDS = {"name", "value", "unit", "operation", "sources", "rows_used", "rows_left_out", "left_out", "time"}
PLAIN_UNITS = ("rows", "entries", "people", "items", "points", "percent", "days", "hours", "minutes", "seconds", "units", "orders", "devices", "cases")  # no evidence needed per row
ROWS = {"sum": ({"source", "field", "unit"}, {"where", "must_include", "places"}),
        "min": ({"source", "field", "unit"}, {"where", "must_include", "places"}),
        "max": ({"source", "field", "unit"}, {"where", "must_include", "places"}),
        "count": ({"source"}, {"where", "must_include", "unit", "distinct"}),
        "age": ({"source", "field", "in"}, {"where", "scope", "places", "must_include"}),
        "deadline": ({"source", "field", "policy"}, {"where", "scope", "must_include"}),
        "score": ({"source", "policy"}, {"where", "places", "unit", "must_include"}),
        "lines": ({"source", "quantity", "price", "unit", "part"}, {"where", "must_include", "policy", "rate_field", "rounding_policy"}),
        "date": ({"source", "field", "add"}, {"where", "scope", "must_include", "end_of_month", "policy"})}
GROUPS = {"smallest-group": ({"of"}, {"group_by"})}  # protects one figure: it names it, and has no source and no filter of its own
DERIVED = {"difference": ({"of"}, {"places"}), "share": ({"of"}, {"places"}), "gross": ({"of"}, set()), "colour": ({"of", "policy"}, set())}
OPS = {**ROWS, **DERIVED, **GROUPS}
POLICY = {"lines": "rate", "deadline": "instant", "date": "calendar", "score": "weights", "colour": "bands", "rounding_policy": "rounding"}  # the type of the row that each operation takes its business value from
MOVED = {"rate": "rate", "date_field": "rate", "deadline": "instant", "weekend": "calendar", "holidays": "calendar", "bands": "bands", "weights": "weights"}  # old plan keys: a value that the business decides


class Refused(Exception):
    """The plan, a row or the draft is wrong: the messages name what."""

    def __init__(self, *messages):
        super().__init__("; ".join(messages))
        self.messages = list(messages)


class Unreadable(Exception):
    """A record cannot be read, or the program disagrees with itself (exit 2)."""


# ------------------------------------------------------------------ exact numbers: one kind inside, Fraction
def exact(value):
    """An exact Fraction from a JSON number or from text of digits with an optional minus and fraction, else None. Never a boolean, an exponent, a space or another script's digits."""
    if isinstance(value, bool):
        return None
    if isinstance(value, int):
        return Fraction(value)
    if isinstance(value, Decimal):
        return Fraction(value) if value.is_finite() and -30 <= value.as_tuple().exponent <= 30 and len(value.as_tuple().digits) <= 60 else None
    return Fraction(Decimal(value)) if isinstance(value, str) and len(value) <= 60 and DECIMAL.fullmatch(value) else None


def rounded(x: Fraction, places) -> Fraction:
    """x rounded to `places` decimal places, the half away from zero, by integer arithmetic."""
    scale = 10 ** places
    q = (abs(x) * scale + Fraction(1, 2)).__floor__()
    return Fraction(-q if x < 0 else q, scale)


def digits_of(r: Fraction, places) -> str:
    """The digits of an already rounded value, written with integers."""
    scale = 10 ** places
    n = r * scale
    assert n.denominator == 1
    n = n.numerator
    whole, frac = divmod(abs(n), scale)
    return ("-" if n < 0 else "") + str(whole) + (f".{frac:0{places}d}" if places else "")


def show(exacts, name, value: Fraction, places) -> str:
    """The text of a figure. Its exact value is kept for the figures that work from it and for every comparison: only this text is rounded. The rounding is checked
    a second way, with decimals, which is used for nothing else."""
    exacts[name] = value
    shown = digits_of(rounded(value, places), places)
    with localcontext() as c:
        c.prec = 400
        other = format((Decimal(value.numerator) / Decimal(value.denominator)).quantize(Decimal(1).scaleb(-places), rounding=ROUND_HALF_UP), "f")
    if set(other) <= set("-0."):  # no negative zero
        other = other.lstrip("-")
    if other != shown:
        raise Unreadable(f"the two ways of rounding {name} disagree ({shown} and {other}); nothing was written")
    return shown


def scaled(fractions):
    """The values as whole numbers of the smallest unit, (integers, scale): a second way of adding, which uses no Fraction arithmetic. Finite decimals only (rows are)."""
    k = 0
    for f in fractions:
        while (10 ** k) % f.denominator:
            k += 1
            if k > 80:
                raise Unreadable("a value is not a finite decimal")
    return [f.numerator * (10 ** k // f.denominator) for f in fractions], k


def scaled_products(rows):
    """Whole numbers of the smallest unit for the sum of products: each product of a row is made from integers, then all are brought to one scale."""
    parts = []
    for factors in rows:
        whole, scale = 1, 0
        for f in factors:
            (i,), k = scaled([f])
            whole, scale = whole * i, scale + k
        parts.append((whole, scale))
    k = max((s for _, s in parts), default=0)
    return [i * 10 ** (k - s) for i, s in parts], k


def rounded_whole(q, price, places):
    """A line's amount, quantity times price rounded to `places` (half away from zero), worked out a second way: with whole numbers of the smallest unit and no Fraction arithmetic."""
    (qi,), kq = scaled([q])
    (pi,), kp = scaled([price])
    n, k = qi * pi, kq + kp
    if k <= places:
        return Fraction(n * 10 ** (places - k), 10 ** places)
    d = 10 ** (k - places)
    return Fraction((abs(n) + d // 2) // d * (1 if n >= 0 else -1), 10 ** places)


def agree(value: Fraction, integers, scale, what):
    """The exact result and the integer one must be the same number, or the program stops."""
    if Fraction(sum(integers), 10 ** scale) != value:
        raise Unreadable(f"the two ways of adding up {what} disagree; nothing was written")
    return value


def total(values, what):
    ints, k = scaled(values)
    return agree(sum(values, Fraction(0)), ints, k, what)


# ------------------------------------------------------------------ instants and zones
def instant(text, zone, what):
    """An aware UTC time from `text`, or Refused naming `what`."""
    m = INSTANT.fullmatch(text) if isinstance(text, str) else None
    if not m:
        raise Refused(f"{what}: {text!r} is not a time to the second, as YYYY-MM-DDTHH:MM:SSZ, with an offset, or as YYYY-MM-DD HH:MM:SS in the zone")
    y, mo, d, h, mi, s, tz = m.groups()
    try:
        naive = datetime.datetime(int(y), int(mo), int(d), int(h), int(mi), int(s))
        if tz == "Z":
            return naive.replace(tzinfo=datetime.timezone.utc)
        if tz:
            offset = datetime.timedelta(hours=int(tz[1:3]), minutes=int(tz[4:6]))
            if offset >= datetime.timedelta(hours=24) or int(tz[4:6]) > 59:
                raise ValueError
            return naive.replace(tzinfo=datetime.timezone(offset if tz[0] == "+" else -offset)).astimezone(datetime.timezone.utc)
    except ValueError:
        raise Refused(f"{what}: {text!r} is not a real date and time") from None
    first = naive.replace(tzinfo=zone, fold=0)
    utc = first.astimezone(datetime.timezone.utc)
    if utc.astimezone(zone).replace(tzinfo=None) != naive:
        raise Refused(f"{what}: {text!r} does not exist in {zone.key}: the clocks went forward over it")
    if first.utcoffset() != naive.replace(tzinfo=zone, fold=1).utcoffset():
        raise Refused(f"{what}: {text!r} happens twice in {zone.key}: the clocks went back over it; give an offset")
    return utc


# ------------------------------------------------------------------ records
def strict_load(path: Path):
    """A JSON object from a file that is not a link: no key twice, no NaN or Infinity, numbers as exact decimals."""
    def pairs(items):
        keys = [k for k, _ in items]
        if len(keys) != len(set(keys)):
            raise ValueError("a key twice")
        return dict(items)

    def refuse(_):
        raise ValueError("not a number")
    try:
        fd = os.open(path, os.O_RDONLY | os.O_NOFOLLOW)
        with os.fdopen(fd, "rb") as f:
            doc = json.loads(f.read().decode("utf-8"), object_pairs_hook=pairs, parse_float=Decimal, parse_constant=refuse)
    except (OSError, ValueError, UnicodeError, RecursionError, InvalidOperation):
        raise Unreadable(f"the record {path.stem} cannot be read or is damaged") from None
    if not isinstance(doc, dict):
        raise Unreadable(f"the record {path.stem} cannot be read or is damaged")
    return doc


class Source:
    """One record of the control store: its revision and its rows, each with an ID that is there once."""

    def __init__(self, control: Path, name):
        if not isinstance(name, str) or not CA.NAME.fullmatch(name):
            raise Unreadable(f"{name!r} is not the name of a record")
        self.name, doc = name, strict_load(control / "sources" / f"{name}.json")
        try:
            self.revision = CA.revision_of(doc)
        except CA.Unreadable:
            self.revision = None
        if not CA.revision_value(self.revision) or not isinstance(doc.get("rows"), list) or not all(isinstance(r, dict) for r in doc["rows"]):
            raise Unreadable(f"the record {name} has no revision or no list of rows")
        self.doc, self.rows, self.problems, seen = doc, doc["rows"], [], set()
        # what only the keeper of the record can know: which column is a person, which a currency, which another unit. The plan cannot say; it may not contradict.
        field = doc.get("person_field")
        self.person_field = field if isinstance(field, str) and CA.line_text(field) else None  # none stated, or not a field name: nobody can be counted
        for key in ("currency_field", "unit_field"):
            value = doc.get(key)
            if value is not None and not (isinstance(value, str) and CA.line_text(value)):
                self.problems.append(f"{name}: {key} is {value!r}, which is not a field name")
                value = None
            setattr(self, key, value)
        self.places = doc.get("places", 2)  # the decimal places of the amounts that a `lines` figure shows: one for the whole source, so that an invoice has one precision
        if not (isinstance(self.places, int) and not isinstance(self.places, bool) and 0 <= self.places <= 12):
            self.problems.append(f"{name}: places is a whole number from 0 to 12")
            self.places = 2
        if self.currency_field is not None and self.currency_field == self.unit_field:
            self.problems.append(f"{name}: currency_field and unit_field both name the column {self.currency_field}; a column is the currency or another unit, never both")
        for place, row in enumerate(self.rows, 1):
            ident = row.get("id")
            if not CA.line_text(ident):  # an ID goes into the sheet that is put into a task: it cannot hold a line break, a bar, `<<` or a control character
                self.problems.append(f"{name}: row {place} has no id, or an id that is not one plain line (no '|', no '<<', no control character)")
            elif ident in seen:
                self.problems.append(f"{name}: row {ident} appears twice")
            else:
                seen.add(ident)


def group_behind(fig, covers, exacts, now_text):
    """The smallest number of different people behind one figure: exactly the rows that figure (or the figures it is made from) used, grouped as the plan says, the people
    named by each source's own person_field. `unknown` (no number) where a source names none or a row names no person."""
    name, target = fig["name"], fig["of"]
    parts = covers.get(target, [])  # a source of which no row was selected stays: the sheet names it, with its rows left out
    if not any(used for _, used, _ in parts):
        raise Refused(f"{target} rests on no rows, so there is nobody to protect")
    groups, unknown, seen, fields = {}, False, set(), []
    for src, used, _ in parts:
        field = src.person_field
        if used:
            fields.append((field, src.name))
        for row in used:
            if (src.name, row.get("id")) in seen:
                continue
            seen.add((src.name, row.get("id")))
            key = ""
            if "group_by" in fig:
                key = text_of(row, fig["group_by"])
                if key is None:
                    raise Refused(f"{src.name}: row {label(src.name, row)}: no field {fig['group_by']!r} to group by")
            groups.setdefault(key, set())
            who = text_of(row, field) if field else None
            if who is None or not who.strip() or who.strip().lower() == "unknown":
                unknown = True
            else:
                groups[key].add(who)
    within = f", within {fig['group_by']}" if "group_by" in fig else ""
    named = " and ".join(f"{f} (the person_field of the source {s})" for f, s in dict.fromkeys(fields) if f)
    how = f"smallest group of different {named} behind {target}{within}" if all(f for f, _ in fields) else f"smallest group of different people behind {target}{within}: the source names no person field"
    sources_ = [{"name": s.name, "revision": s.revision} for s, _, _ in parts]
    if len(parts) == 1:
        used, left = parts[0][1], parts[0][2]
    else:  # rows of several sources: each is named with its source, as the IDs of two sources may be the same
        used = [{"id": f"{s.name}:{r['id']}"} for s, u, _ in parts for r in u]
        left = [{"id": f"{s.name}:{r['id']}"} for s, _, l in parts for r in l]
    if unknown:
        return entry(name, "unknown", "people", how, sources_, None, used, left, now_text)
    smallest = min(len(people) for people in groups.values())
    exacts[name] = Fraction(smallest)
    return entry(name, str(smallest), "people", how, sources_, None, used, left, now_text)


def merged(lists):
    """The rows behind several figures: first the union of all the rows that they used, each row once, then what is left of each source. [(source, used, left)]"""
    out, seen = {}, set()
    for parts in lists:
        for src, used, _ in parts:
            have = out.setdefault(src.name, (src, []))
            for row in used:
                if (src.name, row.get("id")) not in seen:
                    seen.add((src.name, row.get("id")))
                    have[1].append(row)
    return [(src, used, [r for r in src.rows if (src.name, r.get("id")) not in seen]) for src, used in out.values()]


def unit_field_for(src, unit):
    """The column of each row that must state this figure's unit, or None where no evidence is needed (a plain unit from a source that states none). The source decides:
    a three-letter code is a currency, and needs the source's currency_field; with only a currency_field every amount is money; another unit needs the unit_field."""
    code = re.fullmatch(r"[A-Z]{3}", unit) is not None
    if code:
        if not src.currency_field:
            raise Refused(f"record {src.name}: it states no currency_field, so {unit!r}, a three-letter code, cannot be checked: a code is a currency")
        return src.currency_field
    if src.currency_field and not src.unit_field:
        raise Refused(f"record {src.name}: it states currency_field {src.currency_field!r}, so its amounts are money, and the unit of the figure must be a three-letter code, not {unit!r}")
    if src.unit_field:
        return src.unit_field
    if unit in PLAIN_UNITS:
        return None
    raise Refused(f"record {src.name}: it states no currency_field or unit_field, so the unit {unit!r} cannot be checked; only the plain units ({', '.join(PLAIN_UNITS)}) need no evidence")


def row_unit(src, row, field, unit):
    """A row whose own statement of the unit is not the figure's, or that makes none, is an error naming the row."""
    if field not in row:
        raise Refused(f"{src.name}: row {label(src.name, row)}: no field {field!r}, which the record states to hold the unit of this figure ({unit})")
    if row[field] != unit:
        raise Refused(f"{src.name}: row {label(src.name, row)}: {field} is {row[field]}, but this figure is in {unit}")


def label(source, row):
    return row.get("id") if isinstance(row.get("id"), str) and row.get("id") else "?"


def number_of(source, row, field, what):
    if field not in row:
        raise Refused(f"{source}: row {label(source, row)}: no field {field!r} for {what}")
    value = exact(row[field])
    if value is None:
        raise Refused(f"{source}: row {label(source, row)}: {field} is {row[field]!r}, which is not a plain decimal number")
    return value


def text_of(row, field):
    value = row.get(field)
    return None if isinstance(value, bool) or not isinstance(value, (str, int)) else str(value)


def select(src: Source, fig):
    """(rows used, rows left out): the rows that every `where` condition holds for. A row that lacks a field of a condition cannot be decided, so it is an error."""
    problems = list(src.problems)
    used, left = [], []
    for row in src.rows:
        keep = True
        for cond in fig.get("where", []):
            have = text_of(row, cond["field"])
            if have is None:
                problems.append(f"{src.name}: row {label(src.name, row)}: no field {cond['field']!r} (or not text) to decide whether it belongs")
                keep = False
            elif have != cond["equals"]:
                keep = False
        (used if keep else left).append(row)
    ids = {r["id"] for r in src.rows if isinstance(r.get("id"), str)}
    problems += [f"{src.name}: row {m} is missing, and it must be there" for m in fig.get("must_include", []) if m not in ids]
    if problems:
        raise Refused(*problems[:6])
    return used, left


def where_text(fig):
    return "".join((" where " if i == 0 else " and ") + f"{c['field']} = {c['equals']}" for i, c in enumerate(fig.get("where", [])))


# ------------------------------------------------------------------ the plan
def plain(x):
    return isinstance(x, str) and bool(x.strip()) and x == x.strip() and "|" not in x and "<<" not in x and "\n" not in x and "\r" not in x and "\x00" not in x


def check_plan(spec) -> list:
    """The plan's problems, as messages: the closed list of operations, the keys each knows, and the shape of every value."""
    if not (isinstance(spec, dict) and set(spec) == {"zone", "figures"} and isinstance(spec["figures"], list)):
        return ["the plan is not one object with exactly 'zone' and 'figures' (a list)"]
    out, names = [], []
    for place, fig in enumerate(spec["figures"], 1):
        name = fig.get("name") if isinstance(fig, dict) else None
        who = f"figure {name}" if isinstance(name, str) and CA.NAME.fullmatch(name) else f"figure #{place}"
        if not isinstance(fig, dict) or not (isinstance(name, str) and CA.NAME.fullmatch(name)):
            out.append(f"{who}: its name is not a name of lower-case letters, digits and hyphens")
            continue
        if name in names:
            out.append(f"{who}: the name {name} is used twice")
        names.append(name)
        op = fig.get("op")
        if not (isinstance(op, str) and op in OPS):
            out.append(f"{who}: its op {op!r} is not one of the closed list: {', '.join(sorted(OPS))}")
            continue
        need, may = OPS[op]
        for key in sorted(set(fig) - need - may - {"name", "op"}):
            out.append(f"{who}: tax_rounding is a rule that the business decides, so a plan cannot state it: with policy it is the rounding of the rate row, and with rate_field name a row of type rounding "
                       "(value per-line or total, with confirmed_by) as rounding_policy {source, row}" if key == "tax_rounding" and op == "lines"
                       else f"{who}: {key} is a value that the business decides, so a plan cannot state it: put it in a row of a source record (type {MOVED[key]}, with value and confirmed_by) and name the row with policy {{source, row}}"
                       if key in MOVED else f"{who}: the places of an invoice are stated by its source, beside its currency_field, so that every figure of one invoice has the same: a plan cannot state them" if key == "places" and op == "lines" else f"{who}: an age is always taken at the time of the sheet, so a plan cannot state `at`" if key == "at" and op == "age" else f"{who}: {op} has no key {key!r}")
        for key in sorted(need - set(fig)):
            out.append(f"{who}: {op} needs the key {key!r}")
        places = fig.get("places", 0)
        if "places" in fig and not (isinstance(places, int) and not isinstance(places, bool) and 0 <= places <= 20):
            out.append(f"{who}: places is a whole number from 0 to 20")
        for key in ("unit", "source", "field", "group_by", "distinct", "currency_field", "unit_field"):
            if key in fig and not (plain(fig[key]) and (key not in ("source",) or CA.NAME.fullmatch(fig[key]))):
                out.append(f"{who}: {key} is one plain line")
        for cond in fig.get("where", []) if isinstance(fig.get("where", []), list) else [None]:
            if not (isinstance(cond, dict) and set(cond) == {"field", "equals"} and plain(cond["field"]) and plain(cond["equals"])):
                out.append(f"{who}: each condition of where is {{field, equals}} with plain text")
        if not isinstance(fig.get("must_include", []), list) or not all(plain(x) for x in fig.get("must_include", [])):
            out.append(f"{who}: must_include is a list of row IDs")
        if "scope" in fig and (fig["scope"] not in ("row", "record") or (fig["scope"] == "record" and "where" in fig)):
            out.append(f"{who}: scope is row, or record without a where")
        if op == "age" and not (isinstance(fig.get("in"), str) and fig["in"] in AGE_UNITS):
            out.append(f"{who}: 'in' is one of {', '.join(AGE_UNITS)}")
        if op == "age" and "places" in fig and fig.get("in") in ("seconds", "calendar-days"):
            out.append(f"{who}: places does not apply to an age in {fig['in']}")
        for key in ("policy", "rounding_policy"):
            ref = fig.get(key)
            if key in fig and not (isinstance(ref, dict) and set(ref) == {"source", "row"} and isinstance(ref["source"], str) and CA.NAME.fullmatch(ref["source"]) and plain(ref["row"])):
                out.append(f"{who}: {key} is {{source, row}}: a row of a source record")
        if op in ("difference", "share") and not (isinstance(fig.get("of"), list) and len(fig["of"]) == 2 and all(isinstance(x, str) for x in fig["of"])):
            out.append(f"{who}: of names two figures")
        if op == "date":
            out += date_problems(who, fig)
        if op == "lines":
            out += lines_problems(who, fig)
        if op == "colour":
            out += colour_problems(who, fig)
        if op == "gross" and not (isinstance(fig.get("of"), list) and len(fig["of"]) >= 2 and all(isinstance(x, str) for x in fig["of"]) and len(set(fig["of"])) == len(fig["of"])):
            out.append(f"{who}: of names the net and the tax figures of the invoice, two or more, each once")
        if op in ("count", "score") and isinstance(fig.get("unit"), str) and fig["unit"] not in PLAIN_UNITS:
            out.append(f"{who}: the unit of a {op} is one of the plain units ({', '.join(PLAIN_UNITS)}), not {fig['unit']!r}")
        if op == "smallest-group" and "of" in fig:
            ref = fig["of"]
            if not (isinstance(ref, str) and CA.NAME.fullmatch(ref)):
                out.append(f"{who}: of names one earlier figure, whose rows it protects")
            elif ref not in names[:-1]:
                out.append(f"{who}: it works from {ref}, which is no figure before it")
        for ref in fig.get("of", []) if isinstance(fig.get("of"), list) else []:
            if ref not in names[:-1]:
                out.append(f"{who}: it works from {ref}, which is no figure before it")
    return out


def date_problems(who, fig):
    add = fig.get("add")
    if not (isinstance(add, dict) and len(add) == 1 and next(iter(add)) in ADD_UNITS and all(isinstance(v, int) and not isinstance(v, bool) and abs(v) <= 100000 for v in add.values())):
        return [f"{who}: add is exactly one of {', '.join(ADD_UNITS)} with a whole number (minus for before)"]
    unit, out = next(iter(add)), []
    if unit in ("months", "years") and fig.get("end_of_month") not in ("clamp", "refuse"):
        out.append(f"{who}: adding {unit} needs end_of_month, clamp or refuse")
    if unit not in ("months", "years") and "end_of_month" in fig:
        out.append(f"{who}: end_of_month applies to months and years only")
    if unit == "working-days":
        if add[unit] == 0:
            out.append(f"{who}: add working-days needs a number other than zero")
        if "policy" not in fig:
            out.append(f"{who}: working days need policy, a row of type calendar with the weekend and the holidays: there is no built-in list")
    elif "policy" in fig:
        out.append(f"{who}: policy applies to working days only")
    return out


def lines_problems(who, fig):
    out = []
    if fig.get("part") == "gross":
        out.append(f"{who}: the gross is its own figure now: op gross, of: the net and the tax figures of the invoice, each net with exactly one tax over the same lines (a rate of 0 for exempt lines)")
    elif fig.get("part") not in ("net", "tax"):
        out.append(f"{who}: part is net or tax")
    taxed = fig.get("part") == "tax"
    if taxed and "rate_field" in fig and "rounding_policy" not in fig:
        out.append(f"{who}: a rate in each row needs rounding_policy, a row of type rounding (per-line or total) that the business confirmed")
    if "policy" in fig and "rounding_policy" in fig:
        out.append(f"{who}: the rounding comes from one place only: the rate row of policy, so rounding_policy is not used with it")
    if not taxed and ("rounding_policy" in fig or "policy" in fig or "rate_field" in fig):
        out.append(f"{who}: the rate and its rounding apply to tax only (the rate is not for the net)")
    if taxed and (("policy" in fig) == ("rate_field" in fig)):
        out.append(f"{who}: tax needs exactly one of policy (a row of type rate) and rate_field")
    for key in ("quantity", "price", "rate_field"):
        if key in fig and not plain(fig[key]):
            out.append(f"{who}: {key} is the name of a field")
    return out


def rate_ok(v):
    return isinstance(v, str) and exact(v) is not None


def calendar_ok(v):
    week, holidays = (v.get("weekend"), v.get("holidays")) if isinstance(v, dict) and set(v) == {"weekend", "holidays"} else (None, None)
    return (isinstance(week, list) and all(d in DAYS for d in week) and len(set(week)) == len(week) and len(week) < 7
            and isinstance(holidays, list) and all(isinstance(h, str) and PLAIN_DATE.fullmatch(h) and valid_date(h) for h in holidays))


def valid_date(text):
    try:
        datetime.date.fromisoformat(text)
        return True
    except ValueError:
        return False


def colour_problems(who, fig):
    of = fig.get("of")
    return [] if isinstance(of, list) and of and all(isinstance(x, str) for x in of) else [f"{who}: of names at least one figure"]


def bands_ok(bands):
    if not (isinstance(bands, list) and len(bands) >= 2 and all(isinstance(b, dict) for b in bands)):
        return False
    last, limits = bands[-1], [b.get("up_to") for b in bands[:-1]]
    return (all(set(b) == {"up_to", "colour"} for b in bands[:-1]) and set(last) == {"colour"} and all(isinstance(b["colour"], str) and WORD.fullmatch(b["colour"]) for b in bands)
            and all(isinstance(x, str) and exact(x) is not None for x in limits) and all(exact(a) < exact(b) for a, b in zip(limits, limits[1:])))


def rate_in_bounds(x):
    """One rule for every rate that a line is taxed at, the business's and the one in each row: from 0 up to but not including 1 (20 percent is 0.20)."""
    return 0 <= x < 1


VALUE_OK = {"rate": rate_ok, "weights": lambda v: isinstance(v, dict) and bool(v) and all(plain(k) and rate_ok(w) for k, w in v.items()), "calendar": calendar_ok, "bands": bands_ok, "instant": lambda v: isinstance(v, str) and INSTANT.fullmatch(v) is not None, "rounding": lambda v: v in ("per-line", "total")}


def day_of(text):
    """The date of a plain date as text, else None."""
    return datetime.date.fromisoformat(text) if isinstance(text, str) and PLAIN_DATE.fullmatch(text) and valid_date(text) else None


def inside(span, day):
    return (span[0] is None or span[0] <= day) and (span[1] is None or day <= span[1])


ROW_KEYS = {"id", "type", "value", "confirmed_by", "note"}  # what every row of the business may have; `note` is for people
TYPE_KEYS = {"rate": {"valid_from", "valid_to", "date_field", "rounding"}, "instant": set(), "calendar": {"valid_from", "valid_to"}, "bands": {"unit", "valid_from", "valid_to"}, "weights": {"valid_from", "valid_to"}, "rounding": {"valid_from", "valid_to"}}


def policy_of(fig, sources, zone, now, units=(), key="policy"):
    """(the value, how the sheet shows it, the record as {name, revision}): the business's value that this figure rests on, from the row of the record that the plan names. The row must
    be of the type that the operation needs, say who confirmed it, and hold a value of that type: a rate from 0 up to but not including 1, an instant that has an
    offset or Z, or else the record states its zone, and bands in the unit of every figure that they band. A record that states another zone than the plan is refused. Only the fields of its type are allowed. A row other than an instant may state valid_from and valid_to (the last day), and a rate must state valid_from: bands and
    weights must be valid on the day of the sheet. Returns the span as the last item, for the checks that run on the rows or days of a figure."""
    ref, kind = fig[key], POLICY[key if key != "policy" else fig["op"]]
    src = sources(ref["source"])
    row = next((r for r in src.rows if r.get("id") == ref["row"]), None)
    problems = list(src.problems)
    if "zone" in src.doc and src.doc["zone"] != zone.key:
        problems.append(f"record {src.name}: it states the time zone {src.doc['zone']!r}, and the plan reads its times in {zone.key}")
    if row is None:
        problems.append(f"{src.name}: no row {ref['row']!r}, which the plan names as the {kind} of {fig['name']}")
    elif row.get("type") != kind:
        problems.append(f"{src.name}: row {ref['row']} is of type {row.get('type')!r}, and {fig['name']} needs a row of type {kind}")
    elif not CA.line_text(row.get("confirmed_by")):
        problems.append(f"{src.name}: row {ref['row']} does not say, in one plain line, who confirmed it (confirmed_by)")
    elif set(row) - ROW_KEYS - TYPE_KEYS[kind]:
        problems.append(f"{src.name}: row {ref['row']} has {', '.join(sorted(set(row) - ROW_KEYS - TYPE_KEYS[kind]))}, which a row of type {kind} does not use: it is refused, never ignored")
    elif "unit" in row and not CA.line_text(row["unit"]):
        problems.append(f"{src.name}: row {ref['row']}: its unit is one plain line of text")
    elif not VALUE_OK[kind](row.get("value")):
        problems.append(f"{src.name}: the value of row {ref['row']} is not a valid {kind}")
    elif kind == "rate" and not rate_in_bounds(exact(row["value"])):
        problems.append(f"{src.name}: row {ref['row']}: a rate is from 0 up to but not including 1 (20 percent is 0.20), and this is {row['value']}")
    elif kind == "instant" and not (INSTANT.fullmatch(row["value"]).group(7) or "zone" in src.doc):
        problems.append(f"{src.name}: the value of row {ref['row']} has no offset and the record states no zone, so the business has not said which zone it is in: give an offset or Z, or a zone in the record")
    elif kind == "rate" and not (CA.line_text(row.get("date_field")) and row.get("rounding") in ("per-line", "total")):
        problems.append(f"{src.name}: row {ref['row']} states no date_field (the field of each line that holds its tax date) or no rounding (per-line or total)")
    elif any(k in row and day_of(row[k]) is None for k in ("valid_from", "valid_to")) or (kind == "rate" and "valid_from" not in row):
        problems.append(f"{src.name}: row {ref['row']}: valid_from and valid_to are plain dates YYYY-MM-DD (valid_to the last day), and a rate states valid_from")
    elif span_of(row)[0] and span_of(row)[1] and span_of(row)[0] > span_of(row)[1]:
        problems.append(f"{src.name}: row {ref['row']} is valid {valid_text(span_of(row))}, which ends before it begins")
    elif kind in ("bands", "weights", "rounding") and not inside(span_of(row), now.astimezone(zone).date()):
        problems.append(f"{src.name}: row {ref['row']} is valid {valid_text(span_of(row))}, and the sheet is made on {now.astimezone(zone).date()}")
    elif kind == "bands" and {row.get("unit")} != set(units):
        problems.append(f"{src.name}: row {ref['row']} bands in the unit {row.get('unit')!r}, but {fig['name']} bands figures in {', '.join(sorted(set(units)))}")
    if problems:
        raise Refused(*problems[:6])
    return row["value"], f"row {ref['row']} of {src.name}, confirmed by {row['confirmed_by']}" + (f", valid {valid_text(span_of(row))}" if span_of(row) != (None, None) else ""), \
        {"name": src.name, "revision": src.revision}, span_of(row), row


def span_of(row):
    return day_of(row.get("valid_from")), day_of(row.get("valid_to"))


def valid_text(span):
    return " ".join(f"{word} {day}" for word, day in zip(("from", "to"), span) if day)


# ------------------------------------------------------------------ one figure
def entry(name, value, unit, operation, source, revision, used, left, now):
    """A figure's entry. The sources are data: a list of name and revision (`source` is one name, or already such a list); every check reads that list, and the text
    that shows it is made from it, never the other way round."""
    sources = source if isinstance(source, list) else [{"name": source, "revision": revision}]
    return {"name": name, "value": value, "unit": unit, "operation": operation, "sources": sources, "rows_used": len(used), "rows_left_out": len(left),
            "left_out": [r["id"] for r in left], "time": now}


def sources_of(entries):
    """The sources behind the entries, each once, in order: [{name, revision}]."""
    out = {}
    for e in entries:
        for s in e["sources"]:
            out.setdefault(s["name"], s)
    return list(out.values())


def sources_text(sources):
    """How the sources are shown: made from the list."""
    if not sources:
        return "no source"
    parts = ", ".join(f"{s['name']} revision {s['revision']}" for s in sources)
    return ("source " if len(sources) == 1 else "sources ") + parts


def route_missing(entries, relies_on):
    """The sources that the route does not rely on, by their names: those of every figure's `sources`, and the figures sheet itself."""
    return sorted(({s["name"] for e in entries for s in e["sources"]} | {"figures"}) - set(relies_on))


def one_row(fig, used, src):
    if not used:
        raise Refused(f"no rows match, so there is nothing to work out ({src.name}{where_text(fig)})")
    if len(used) != 1:
        raise Refused(f"where selects {len(used)} rows, and exactly one is needed")
    return used[0]


def invoice(fig, done, exacts, covers, meta, now_text):
    """The gross: the sum of the SHOWN values of the nets and taxes that it names. Every net must have exactly one tax over exactly the same lines (source, quantity, price, filter and rows
    used), and every tax exactly one net; no row may be in two pairs, or it would be counted twice. Raises Refused naming the figures."""
    name, names = fig["name"], fig["of"]
    problems = [f"{n} is not a net or a tax figure of `lines`" for n in names if n not in meta]
    if problems:
        raise Refused(*problems)
    pairs = {}
    for n in names:
        pairs.setdefault(meta[n]["key"], {}).setdefault(meta[n]["part"], []).append(n)
    for parts in pairs.values():
        for part, other in (("net", "tax"), ("tax", "net")):
            for n in parts.get(part, []):
                if len(parts.get(part, [])) != 1 or len(parts.get(other, [])) != 1:
                    raise Refused(f"{n} is a {part} that has not exactly one {other} over exactly the same lines (source, quantity, price, filter and rows used): the gross would count something twice or not at all")
    taken = {}
    for number, parts in enumerate(pairs.values()):
        first = parts["net"][0]
        for row in meta[first]["rows"]:
            if taken.setdefault(row, (number, first))[0] != number:
                raise Refused(f"{meta[first]['source']}: row {row[1]} is in two pairs, {taken[row][1]} and {first}: the gross would count it twice")
    taxes = [n for n in names if meta[n]["part"] == "tax"]
    for i, a in enumerate(taxes):  # lines at one rate that are rounded on the total stand in one tax figure, or a split would change the tax
        for b in taxes[i + 1:]:
            shared = meta[a]["rates"] & meta[b]["rates"]
            if shared and "total" in (meta[a]["rounding"], meta[b]["rounding"]):
                raise Refused(f"{a} and {b} both hold lines at the rate {digits_of(min(shared), scaled([min(shared)])[1])} and one of them is rounded on the total: put those lines in one figure, since splitting them changes the tax"
                              + (" (and one rounding is for the lines of one gross)" if meta[a]["rounding"] != meta[b]["rounding"] else ""))
    units = sorted({done[n]["unit"] for n in names})
    if len(units) != 1:
        raise Refused(f"the figures {', '.join(names)} are in {' and '.join(units)}: a gross is in one unit, so each currency has a gross of its own")
    places = max(meta[n]["places"] for n in names)
    value = total([exacts[n] for n in names], name)  # a net and a tax are kept exactly as they are shown, already rounded
    cover = covers[name] = merged([covers.get(n, []) for n in names])
    several = len(cover) > 1
    used = [{"id": f"{s.name}:{r['id']}" if several else r["id"]} for s, u, _ in cover for r in u]
    left = [{"id": f"{s.name}:{r['id']}" if several else r["id"]} for s, _, l in cover for r in l]
    text = f"gross: the sum of the shown values of {', '.join(names)}, each net with its tax over the same lines, to {places} places"
    return entry(name, show(exacts, name, value, places), done[names[0]]["unit"], text, sources_of([done[n] for n in names]), None, used, left, now_text)


def work(fig, sources, done, exacts, covers, meta, zone, now, now_text):
    """One figure's entry. Raises Refused naming the row or the plan's fault."""
    op, name = fig["op"], fig["name"]
    unit = fig.get("unit")
    places = fig.get("places", 2)
    if op in DERIVED:
        parts = [done[n] for n in fig["of"]]
        ref = ", ".join(fig["of"])
        covers[name] = merged([covers.get(n, []) for n in fig["of"]])  # a figure made from others rests on the rows of all of them
        numbers = [exacts.get(n) for n in fig["of"]]  # the exact values, never the rounded text that the sheet shows
        if op == "gross":
            return invoice(fig, done, exacts, covers, meta, now_text)
        if op == "colour":
            bands, note, held, _, _ = policy_of(fig, sources, zone, now, [done[n]["unit"] for n in fig["of"]])
            limits = [exact(b["up_to"]) for b in bands[:-1]]
            worst = 0
            for n, v in zip(fig["of"], numbers):
                if v is None:
                    raise Refused(f"{n} is {done[n]['value']!r}, which is not a number to put into a band")
                worst = max(worst, next((i for i, lim in enumerate(limits) if v <= lim), len(limits)))
            text = ", ".join(f"up to {b['up_to']} {b['colour']}" for b in bands[:-1]) + f", else {bands[-1]['colour']}"
            return entry(name, bands[worst]["colour"], "colour", f"colour: worst of {ref} by bands {text} ({note})", [*sources_of(parts), held], None, [], [], now_text)
        if None in numbers or parts[0]["unit"] != parts[1]["unit"]:
            raise Refused(f"{ref}: both must be numbers in one unit, and are {parts[0]['unit']!r} ({parts[0]['value']}) and {parts[1]['unit']!r} ({parts[1]['value']})")
        a, b = numbers
        if op == "difference":
            value, unit, text = show(exacts, name, a - b, places), parts[0]["unit"], f"difference: {fig['of'][0]} minus {fig['of'][1]}"
        else:
            if b == 0:
                raise Refused(f"{fig['of'][1]} is zero, so there is no share of it")
            value, unit, text = show(exacts, name, a / b * 100, places), "percent", f"share: {fig['of'][0]} of {fig['of'][1]}"
        return entry(name, value, unit, text, sources_of(parts), None, [], [], now_text)
    if op == "smallest-group":
        covers[name] = covers.get(fig["of"], [])  # so that a figure made from this one still rests on the rows behind it
        return group_behind(fig, covers, exacts, now_text)
    src = sources(fig["source"])
    if op in ("age", "deadline", "date") and "zone" in src.doc and src.doc["zone"] != zone.key:
        raise Refused(f"record {src.name}: it states the time zone {src.doc['zone']!r}, and the plan reads its times in {zone.key}")
    used, left = select(src, fig)
    value, note, held, span, prow = policy_of(fig, sources, zone, now) if "policy" in fig else (None,) * 5
    date_field, rounding = (prow["date_field"], prow["rounding"]) if op == "lines" and prow else (None, None)  # from the business's rate row
    if op == "lines" and "rounding_policy" in fig:  # each row has its own rate: the rounding is a row of its own, which the business confirmed
        rvalue, rnote, rheld, _, _ = policy_of(fig, sources, zone, now, key="rounding_policy")
        rounding = rvalue
    refs = [{"name": src.name, "revision": src.revision}] + ([held] if held else [])  # the record and the business's rule that the figure rests on, each with its revision
    if op == "lines" and "rounding_policy" in fig and rheld not in refs:
        refs.append(rheld)
    record = fig.get("scope") == "record"
    what = f"{src.name}{where_text(fig)}"
    if op == "count":
        if "distinct" in fig:  # not the rows but the different devices, orders or cases that they name: the sheet says which was counted
            seen = set()
            for row in used:
                value = text_of(row, fig["distinct"])
                if value is None or not value.strip():
                    raise Refused(f"{src.name}: row {label(src.name, row)}: no {fig['distinct']} to count (it is missing or empty)")
                seen.add(value)
            exacts[name] = Fraction(len(seen))
            covers[name] = [(src, used, left)]
            return entry(name, str(len(seen)), unit or fig["distinct"], f"count of different {fig['distinct']} in {what}", src.name, src.revision, used, left, now_text)
        exacts[name] = Fraction(len(used))
        covers[name] = [(src, used, left)]
        return entry(name, str(len(used)), unit or "rows", f"count of rows in {what}", src.name, src.revision, used, left, now_text)
    if op == "lines":
        field = unit_field_for(src, unit)  # the source says which column holds the unit of its amounts
        covers[name] = [(src, used, left)]
        problems, rows_ = [], []
        for row in used:
            try:
                q, price = number_of(src.name, row, fig["quantity"], "quantity"), number_of(src.name, row, fig["price"], "price")
                rate = exact(value) if "policy" in fig else number_of(src.name, row, fig["rate_field"], "rate") if "rate_field" in fig else Fraction(0)
                if field:
                    row_unit(src, row, field, unit)
                if not rate_in_bounds(rate):
                    raise Refused(f"{src.name}: row {label(src.name, row)}: the rate {row.get(fig.get('rate_field'), value)} is not from 0 up to but not including 1 (20 percent is 0.20)")
                if "policy" in fig:  # the date that decides comes from the line, and the business's rate must be valid on it
                    taxed_on = day_of(row.get(date_field))
                    if taxed_on is None:
                        raise Refused(f"{src.name}: row {label(src.name, row)}: {date_field} is {row.get(date_field)!r}, which is not a plain date YYYY-MM-DD, the tax date")
                    if not inside(span, taxed_on):
                        raise Refused(f"{src.name}: row {label(src.name, row)}: {date_field} {taxed_on} is outside the rate, which is valid {valid_text(span)}")
                rows_.append((q, price, rate))
            except Refused as exc:
                problems += exc.messages
        if problems:
            raise Refused(*problems[:6])
        places = src.places  # one precision for every figure over this source
        shown = [rounded(q * price, places) for q, price, _ in rows_]  # each line as it stands on the invoice, so that the lines add up to the net and the net and the tax to the gross
        if shown != [rounded_whole(q, price, places) for q, price, _ in rows_]:  # each line again from its own quantity and price in whole numbers, before anything is added
            raise Unreadable(f"the two ways of working out the lines of {name} disagree; nothing was written")
        net = total(shown, name)  # exact, and added a second way in whole numbers of the smallest unit
        if fig["part"] != "net":
            by_rate = {}  # rounded on the total means once for each rate, so the tax is the same however a plan groups lines of different rates
            for x, (_, _, rate) in zip(shown, rows_):
                by_rate[rate] = by_rate.get(rate, Fraction(0)) + x * rate
            tax = total([rounded(x * rate, places) for x, (_, _, rate) in zip(shown, rows_)] if rounding == "per-line" else [rounded(t, places) for t in by_rate.values()], name)
        value_ = net if fig["part"] == "net" else tax
        meta[name] = {"part": fig["part"], "source": src.name, "places": places, "rounding": rounding if fig["part"] == "tax" else None, "rates": {rate for _, _, rate in rows_},  # exact rates of the lines used
                       "rows": {(src.name, r["id"]) for r in used},  # what the gross needs to know to pair a net with its tax
                      "key": (src.name, fig["quantity"], fig["price"], json.dumps(fig.get("where", []), sort_keys=True), tuple(sorted(r["id"] for r in used)))}
        how = ("" if fig["part"] == "net" else f", tax at {value + ' (' + note + ')' if 'policy' in fig else 'the rate in ' + fig['rate_field']} rounded {rounding}{' of each rate' if rounding == 'total' else ''}{' (' + rnote + ')' if 'rounding_policy' in fig else ''}" + (f", rate validity checked against the date in {date_field}" if "policy" in fig else "")) + f", to {places} places"
        return entry(name, show(exacts, name, value_, places), unit, f"lines: {fig['part']} of {fig['quantity']} x {fig['price']} in {what}{how}", refs, None, used, left, now_text)
    if op in ("sum", "min", "max"):
        if op != "sum" and not used:
            raise Refused(f"no rows match, so there is no {op} ({what})")
        field = unit_field_for(src, unit)
        covers[name] = [(src, used, left)]
        problems, values = [], []
        for row in used:
            try:
                values.append(number_of(src.name, row, fig["field"], op))
                if field:
                    row_unit(src, row, field, unit)
            except Refused as exc:
                problems += exc.messages
        if problems:
            raise Refused(*problems[:6])
        if op == "sum":
            result = total(values, name)  # exact, and added a second way in whole numbers of the smallest unit
        else:
            ints, k = scaled(values)
            result = (min if op == "min" else max)(values)
            if Fraction((min if op == "min" else max)(ints), 10 ** k) != result:
                raise Unreadable(f"the two ways of finding the {op} of {name} disagree; nothing was written")
        return entry(name, show(exacts, name, result, places), unit, f"{op} of {fig['field']} in {what}", src.name, src.revision, used, left, now_text)
    if op == "score":
        row = one_row(fig, used, src)
        covers[name] = [(src, used, left)]
        pairs, text = [], []
        for field, weight in value.items():
            if field not in row or exact(row[field]) is None:
                raise Refused(f"{src.name}: row {label(src.name, row)}: {field} is {row.get(field, 'missing')!r}: an unknown input gives no score, and is not zero")
            pairs.append((exact(weight), exact(row[field])))
            text.append(f"{field} x {weight}")
        result = sum((w * x for w, x in pairs), Fraction(0))
        ints, k = scaled_products(pairs)
        agree(result, ints, k, name)
        return entry(name, show(exacts, name, result, places), unit or "points", f"weighted score of {what}: " + " + ".join(text) + f" ({note})", refs, None, used, left, now_text)
    if op == "date":
        row = one_row(fig, used, src) if fig.get("scope") != "record" else None
        if row is not None:
            covers[name] = [(src, used, left)]
        owner = f"{src.name}: row {label(src.name, row)}" if row is not None else f"record {src.name}"
        have = (row if row is not None else src.doc).get(fig["field"])
        if not (isinstance(have, str) and PLAIN_DATE.fullmatch(have) and valid_date(have)):
            raise Refused(f"{owner}: {fig['field']} (the start) is {have!r}, which is not a plain date YYYY-MM-DD")
        unit_name, amount = next(iter(fig["add"].items()))
        start = datetime.date.fromisoformat(have)
        try:
            if unit_name in ("days", "weeks"):
                end = start + datetime.timedelta(days=amount * (7 if unit_name == "weeks" else 1))
            elif unit_name in ("months", "years"):
                total_months = start.year * 12 + start.month - 1 + amount * (12 if unit_name == "years" else 1)
                year, month = divmod(total_months, 12)
                month += 1
                if not 1 <= year <= 9998:
                    raise Refused(f"{owner}: the date is out of range")
                last = (datetime.date(year + (month == 12), month % 12 + 1, 1) - datetime.timedelta(days=1)).day
                if start.day > last and fig["end_of_month"] == "refuse":
                    raise Refused(f"{owner}: {year:04d}-{month:02d}-{start.day:02d} does not exist, and the plan says refuse")
                end = datetime.date(year, month, min(start.day, last))
            else:
                off = {DAYS.index(d) for d in value["weekend"]}
                holidays = {datetime.date.fromisoformat(h) for h in value["holidays"]}
                step, end, todo = (1 if amount > 0 else -1), start, abs(amount)
                while todo:
                    end += datetime.timedelta(days=step)
                    if end.weekday() not in off and end not in holidays:
                        todo -= 1
        except OverflowError:
            raise Refused(f"{owner}: the date is out of range") from None
        if held and not (inside(span, min(start, end)) and inside(span, max(start, end))):
            raise Refused(f"{owner}: the days from {min(start, end)} to {max(start, end)} are not all within the calendar, which is valid {valid_text(span)}")
        sign = "plus" if amount > 0 else "minus"
        rule = ", end of month: " + fig["end_of_month"] if unit_name in ("months", "years") else ""
        if unit_name == "working-days":
            rule = ", non-working: " + " and ".join([", ".join(value["weekend"])] + ([", ".join(value["holidays"])] if value["holidays"] else [])) + f" ({note})"
        where_part = where_text(fig).strip()
        start_at = f"row {label(src.name, row)}" + (", " + where_part if where_part else "") if row is not None else "record"
        return entry(name, end.isoformat(), "date", f"date: {src.name}.{fig['field']} = {have} ({start_at}), {sign} {abs(amount)} {unit_name.replace('-', ' ')}{rule}", refs, None, used if row is not None else [], left, now_text)
    # age and deadline: one instant, from one row or from the record itself
    if record:
        have, used, left = src.doc.get(fig["field"]), [], []
        owner = f"record {src.name}"
    else:
        row = one_row(fig, used, src)
        covers[name] = [(src, used, left)]
        have, owner = row.get(fig["field"], None), f"{src.name}: row {label(src.name, row)}"
    if fig["field"] not in (src.doc if record else row):
        raise Refused(f"{owner}: no field {fig['field']!r}")
    if isinstance(have, str) and INSTANT.fullmatch(have) and not (INSTANT.fullmatch(have).group(7) or "zone" in src.doc):
        raise Refused(f"{owner}: {fig['field']} {have!r} has no offset and the record states no zone, so the business has not said which zone it is in: give an offset or Z, or a zone in the record")
    stamp = instant(have, zone, f"{owner}: {fig['field']}")
    if op == "deadline":
        limit = instant(value, zone, f"{name}: deadline")
        verdict = "before" if stamp < limit else "at" if stamp == limit else "after"
        return entry(name, verdict, "verdict", f"{fig['field']} in {what} against the deadline {value} ({zone.key}; {note})", refs, None, used, left, now_text)
    if now < stamp:
        raise Refused(f"{owner}: {fig['field']} {have} is after the time {now_text} that the age is taken at")
    unit_name = fig["in"]
    if unit_name == "calendar-days":
        days = (now.astimezone(zone).date() - stamp.astimezone(zone).date()).days
        exacts[name] = Fraction(days)
        value = str(days)
    else:
        delta = now - stamp
        seconds = delta.days * 86400 + delta.seconds
        scale = AGE_UNITS[unit_name]
        if scale == 1:
            exacts[name] = Fraction(seconds)
            value = str(seconds)
        else:
            value = show(exacts, name, Fraction(seconds, scale), places)  # minutes and hours are not finite decimals: kept as the exact fraction
    return entry(name, value, unit_name, f"age in {unit_name} of {fig['field']} in {what} at {now_text} ({zone.key})", src.name, src.revision, used, left, now_text)


def _share(a, b):
    with localcontext() as c:
        c.prec = 200
        return a / b * 100


def compute(spec, control: Path, now_text):
    """Every figure of the plan worked out from the records as they are now: a list of entries. Refused with every message if any figure cannot be."""
    zone, cache = ZoneInfo(spec["zone"]), {}
    now = instant(now_text, zone, "the time")

    def sources(name):
        if name not in cache:
            cache[name] = Source(control, name)
        return cache[name]
    done, exacts, covers, meta, entries, problems = {}, {}, {}, {}, [], []
    for fig in spec["figures"]:
        try:
            if any(n not in done for n in ([fig["of"]] if isinstance(fig.get("of"), str) else fig.get("of", []))):
                raise Refused("it works from a figure that could not be worked out")
            done[fig["name"]] = work(fig, sources, done, exacts, covers, meta, zone, now, now_text)
            entries.append(done[fig["name"]])
        except Refused as exc:
            problems += [f"figure {fig['name']}: {m}" for m in exc.messages]
    if problems:
        raise Refused(*dict.fromkeys(problems))
    return entries


def sheet_revision(body) -> str:
    return CA.sha(CA.canon(body))


def block(sheet_id, doc) -> str:
    """The sheet as it goes into a task: plain lines between two markers, one line for each figure."""
    lines = [f"<<figures {sheet_id}>>", f"item {doc['item']}", f"draft {doc['draft_sha256']}", f"revision {doc['revision']}", f"time {doc['time']}", f"rounding {doc['rounding']}; zone {doc['zone']}"]
    for e in doc["figures"]:
        ids = e["left_out"][:20]
        left = f"left out {e['rows_left_out']}" + (f" ({', '.join(ids)}" + (f" and {len(e['left_out']) - 20} more" if len(e["left_out"]) > 20 else "") + ")" if ids else "")
        lines.append(f"{e['name']} | {e['value']} {e['unit']} | {e['operation']} | {sources_text(e['sources'])} | rows used {e['rows_used']}, {left} | time {e['time']}")
    return "\n".join(lines + ["<<end figures>>"])


# ------------------------------------------------------------------ the draft
def draft_lines(content):
    """(the names the draft states, {name: (value, unit)}), or Refused saying what is wrong with the draft's two kinds of line."""
    found = FIGURES_LINE.findall(content)
    if len(found) != 1:
        raise Refused("the draft has not exactly one line 'Figures: NAME, NAME' (or 'Figures: none')")
    names = [] if found[0] == "none" else found[0].split(", ")
    if not all(CA.NAME.fullmatch(n) for n in names) or len(set(names)) != len(names):
        raise Refused("the draft's line 'Figures:' is not names of figures, each once, separated by a comma and a space")
    lines, problems = {}, []
    for name, value, unit in FIGURE_LINE.findall(content):
        if name in lines:
            problems.append(f"figure {name}: the draft has the line 'Figure {name}:' twice")
        lines[name] = (value, unit)
    problems += [f"figure {n}: the draft names it on its line 'Figures:' and has no line 'Figure {n}: VALUE UNIT'" for n in names if n not in lines]
    problems += [f"figure {n}: the draft has a line for it and does not name it on its line 'Figures:'" for n in lines if n not in names]
    if problems:
        raise Refused(*problems)
    return names, lines


def read_draft(path):
    try:
        found = CS.draft_of(path)
    except (OSError, ValueError):
        raise Unreadable("the draft cannot be read") from None
    if found is None:
        raise Refused("the draft is damaged: its own sha256 does not match its text, or a field is missing")
    return found


# ------------------------------------------------------------------ commands
def load_spec(path):
    def pairs(items):
        keys = [k for k, _ in items]
        if len(keys) != len(set(keys)):
            raise ValueError("a key twice")
        return dict(items)

    def refuse(_):
        raise ValueError("a number that is not an integer")
    try:
        raw = Path(path).read_text(encoding="utf-8")
    except (OSError, UnicodeError):
        raise Unreadable("the plan cannot be read") from None
    try:
        spec = json.loads(raw, object_pairs_hook=pairs, parse_float=refuse, parse_constant=refuse)
    except (ValueError, RecursionError):
        raise Refused("the plan is not JSON, or has a key twice, or a number with a fraction (decimals go in as text)") from None
    problems = check_plan(spec)
    try:
        ZoneInfo(spec["zone"])
    except Exception:  # noqa: BLE001  a zone that is missing, malformed or unknown
        problems.append(f"the zone {spec.get('zone') if isinstance(spec, dict) else None!r} is not a time zone name that this machine knows")
    if problems:
        raise Refused(*problems)
    return spec


def make(args) -> int:
    control = Path(args.control)
    try:
        if not SHEET_ID.fullmatch(args.id) or not CA.line_text(args.item) or not CA.TIME.fullmatch(args.now) or not CA.CAP.fullmatch(args.capability):
            raise Refused("the ID is `figures` or `figures-` and a name, the item is one plain line, the time is YYYY-MM-DDTHH:MM:SSZ, and the capability is the act that the sheet is for, as `system.verb`")
        spec = load_spec(args.spec)
        entries = compute(spec, control, args.now)
        draft, fingerprint = ({"id": "none"}, "none")
        if args.draft:
            found = read_draft(args.draft)
            draft, fingerprint = found[0], found[1]
            stated, _ = draft_lines(draft["content"])
            planned = [f["name"] for f in spec["figures"]]
            problems = ([f"stated in the draft and not in the plan: {', '.join(sorted(set(stated) - set(planned)))}"] if set(stated) - set(planned) else []) \
                + ([f"in the plan and not stated in the draft: {', '.join(sorted(set(planned) - set(stated)))}"] if set(planned) - set(stated) else [])
            if problems:
                raise Refused(*problems)
        if args.config:
            route = CA.configuration(Path(args.config))["routes"].get(args.capability)  # the sheet is for this act
            if route is None or (args.draft and not route.get("draft")):
                raise Refused("the route is not one of the configuration, or it is not bound to a draft")
            if "figures" not in route.get("records", []):
                raise Refused("the route does not name `figures` as an item record, so the approval could not name this sheet")
            missing = route_missing(entries, route["relies_on"])
            if missing:
                raise Refused("the route does not rely on " + ", ".join(missing) + ", so a change there would not void an approval")
    except Refused as exc:
        print("REFUSED:\n" + "\n".join("- " + m for m in exc.messages))
        return 1
    except (Unreadable, CA.Unreadable, CA.Broken, OSError, ValueError, KeyError) as exc:
        print(f"REFUSED: {exc if isinstance(exc, Unreadable) else 'a record or the configuration cannot be read'}")
        return 2
    body = {"item": args.item, "draft": draft["id"], "draft_sha256": fingerprint, "capability": args.capability, "zone": spec["zone"], "rounding": "half-up", "spec": spec,
            "figures": [{k: v for k, v in e.items() if k != "time"} for e in entries]}
    doc = {"kind": "figures", **{k: body[k] for k in ("item", "draft", "draft_sha256", "capability")}, "time": args.now, **{k: body[k] for k in ("zone", "rounding", "spec")},
           "figures": entries, "revision": sheet_revision(body)}
    try:
        CA.create(control / "sources" / f"{args.id}.json", doc)
    except FileExistsError:
        print(f"REFUSED: the sheet {args.id} exists already, and a sheet is never overwritten: make a new one under a new ID.")
        return 1
    except OSError as exc:
        print(f"REFUSED: the sheet could not be written ({exc.__class__.__name__}).")
        return 2
    print(block(args.id, doc))
    return 0


def check_sheet(doc, sheet_id):
    """The one integrity check of a figures sheet, used by this program, by the approval form and by the service: the shape, the plan, and the revision that the
    content gives. Raises Unreadable if the sheet is damaged or was edited. Returns the sheet."""
    ok = isinstance(doc, dict) and set(doc) == SHEET_FIELDS and doc["kind"] == "figures"
    entries = doc.get("figures") if isinstance(doc, dict) else None
    ok = ok and isinstance(entries, list) and all(isinstance(e, dict) and set(e) == ENTRY_FIELDS for e in entries) and isinstance(doc["revision"], str) \
        and isinstance(doc["capability"], str) and CA.CAP.fullmatch(doc["capability"]) is not None and isinstance(doc["spec"], dict) and not check_plan(doc["spec"])
    if ok:
        body = {k: doc[k] for k in ("item", "draft", "draft_sha256", "capability", "zone", "rounding", "spec")}
        body["figures"] = [{k: v for k, v in e.items() if k != "time"} for e in entries]
        ok = doc["revision"] == sheet_revision(body)
    if not ok:
        raise Unreadable(f"the sheet {sheet_id} is damaged: its content does not give its revision")
    return doc


def read_sheet(control: Path, sheet_id):
    """The sheet as stored, through the check, else Unreadable (damaged)."""
    return check_sheet(strict_load(control / "sources" / f"{sheet_id}.json"), sheet_id)


def check(args) -> int:
    control = Path(args.control)
    try:
        if not SHEET_ID.fullmatch(args.id):
            raise Refused("the ID is `figures` or `figures-` and a name")
        doc = read_sheet(control, args.id)
        now = compute(doc["spec"], control, doc["time"])
        problems = []
        for old, new in zip(doc["figures"], now):
            was, now_ = {s["name"]: s["revision"] for s in old["sources"]}, {s["name"]: s["revision"] for s in new["sources"]}
            for source in dict.fromkeys([*was, *now_]):
                if was.get(source) != now_.get(source):
                    problems.append(f"figure {old['name']}: the source {source} was at revision {was.get(source)} and is now at {now_.get(source)}")
            for key in sorted(old.keys() - {"time", "sources"}):  # everything that a fresh sheet says, so that a new key cannot be forgotten; the sources are named above
                if old[key] != new[key]:
                    problems.append(f"figure {old['name']}: {key} was {old[key]} and is now {new[key]}")
        if args.draft:
            found = read_draft(args.draft)
            if found[1] != doc["draft_sha256"]:
                problems.append("this is another draft than the one that the sheet was made for")
            names, lines = draft_lines(found[0]["content"])
            for e in doc["figures"]:
                if e["name"] not in lines:
                    problems.append(f"figure {e['name']}: the draft does not state it")
                elif lines[e["name"]] != (e["value"], e["unit"]):
                    problems.append(f"figure {e['name']}: the draft says {' '.join(lines[e['name']])}, the sheet says {e['value']} {e['unit']}")
            problems += [f"figure {n}: the draft states it and the sheet has none" for n in names if n not in {e["name"] for e in doc["figures"]}]
    except Refused as exc:
        print("REFUSED:\n" + "\n".join("- " + m for m in exc.messages))
        return 1
    except Unreadable as exc:
        print(f"REFUSED: {exc}.")
        return 2
    if problems:
        print(f"MOVED: the sheet {args.id} is not as it was made (revision {doc['revision']}):\n" + "\n".join("- " + p for p in problems))
        return 1
    print(f"UNCHANGED: the sheet {args.id} is as it was made (revision {doc['revision']}).")
    return 0


def main(argv=None) -> int:
    ap = argparse.ArgumentParser(description="Work out the figures that a decision depends on, and check them again")
    sub = ap.add_subparsers(dest="command", required=True)
    m = sub.add_parser("make")
    for name in ("control", "id", "item", "spec", "now", "capability"):
        m.add_argument("--" + name, required=True)
    for name in ("draft", "config"):
        m.add_argument("--" + name)
    c = sub.add_parser("check")
    for name in ("control", "id"):
        c.add_argument("--" + name, required=True)
    c.add_argument("--draft")
    args = ap.parse_args(argv)
    return make(args) if args.command == "make" else check(args)


if __name__ == "__main__":
    sys.exit(main())
