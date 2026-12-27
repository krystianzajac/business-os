#!/usr/bin/env python3
"""The carrier's program for quotes: it looks for each quote that a draft gives for a cited statement in the text of the named source, at the revision of its record. Test mode,
reference implementation. No model judges this step.

Usage (standard library only, no network):
  quotes.py make  --control CONTROL --id quotes[-NAME] --item ITEM --draft D-1.json --now TIME
  quotes.py check --control CONTROL --id quotes[-NAME] [--draft D-1.json]

The draft states its quotes on lines of the same kind as `Sources cited` and `Figure`: one line `Quotes: NAME, NAME` (`Quotes: none`), and for each name one line
    Quote NAME from SOURCE: "THE EXACT WORDS" for: THE STATEMENT THEY SUPPORT
SOURCE must be on the draft's line `Sources cited`. The STATEMENT must be, word for word in the one form below, a whole line or list item of the draft's own text outside its quote lines
(not a part of a sentence), so a quote cannot be given for words that the draft does not say. An omission is written as two quotes with the same statement, never with dots.

The text comes from the record that already stands for a source: `sources/SOURCE.json` in CONTROL, with its `revision` and, where the carrier could take the text out, `text`. There is no register
of texts of its own. Outcomes for each quote: FOUND (with the line where it starts), NOT FOUND, CANNOT CHECK (no record, no revision, no text, a text over the limit, or a search that used up its near
misses: only the reviewer can read it), and REFUSED for a badly formed quote (a statement that is not a whole line of the draft, a source that is not cited, too short, too long, an invisible or
control character, or several places in the text).

The one rule for both sides: Unicode composition (NFC), typographic quotation marks and apostrophes made straight, and every run of white space one space. Nothing else is ignored: not case, a hyphen or
dash, a minus sign, a decimal point or comma, a word, a number or an invisible character in the text. A quote must start and end at a word edge, be at least 4 words and 20 characters long, and stand in
exactly one place. Limits: 100 quotes, 5 million characters of text, 2 million near misses (places where the words are there but the edge is not) in all, so that the search ends in seconds.

A number in the statement that its quotes do not hold is a WARNING that names it (and says whether the source has it elsewhere), never a refusal: dates and list numbers are such numbers too. A percent
sign and a currency sign (a symbol, or three capital letters) are part of the number, with or without a space (30%, 30 %, GBP 30, 30 EUR): 30% and 30 days are different numbers. Not covered: a number or
unit in words (percent, euros), a different order (EUR 30 and 30 EUR), per mille. A value on a `Figure NAME: VALUE UNIT` line comes from the figures program and is not named.

A statement for which the draft gives no quote is not noticed: the program cannot know which sentences are claims. The block says `quoted statements N`, which the reviewer compares with what the draft says.

`make` writes the sheet once as `sources/ID.json`, with a revision that this program forms from what it says (never the time), tied to the item and to the draft's fingerprint. `check` reads the
sheet again, works every quote out again from the records as they are now, and says what moved. The text of a source is never repeated in the sheet or in the block that goes into a task.

Exit codes: 0 every quote FOUND (warnings allowed), 1 a quote NOT FOUND or REFUSED (also when another is CANNOT CHECK), or the draft or an argument is wrong, or something moved, or the ID is taken,
2 a record cannot be read or the sheet is damaged, 3 no quote stops the item and at least one CANNOT CHECK.
"""
from __future__ import annotations

import argparse
import re
import sys
import unicodedata
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
import checked_actions as CA  # noqa: E402
import cited_sources as CS  # noqa: E402

SHEET_ID = re.compile(r"quotes(-[a-z0-9-]{1,24})?")
QUOTES_LINE = re.compile(r"^Quotes: (.*\S)[ \t]*$", re.M)
QUOTE_HEAD = re.compile(r'^Quote ([a-z][a-z0-9-]{0,31}) from ([a-z][a-z0-9-]{0,31}): "(.*)$', re.ASCII)
FIGURE_VALUE = re.compile(r"^Figure [a-z][a-z0-9-]{0,31}: (\S+) \S", re.M | re.ASCII)
END = '" for: '
WHITE = re.compile(r"\s+")
MARKS = {0x2018: "'", 0x2019: "'", 0x201C: '"', 0x201D: '"'}
CURRENCY = "".join(re.escape(c) for c in map(chr, range(0x3000)) if unicodedata.category(c) == "Sc")
CODE = r"(?<![A-Za-z])[A-Z]{3}(?![A-Za-z])"  # three capital letters stand for a currency code
SIGN = f"(?:[{CURRENCY}]|{CODE})"
NUMBER = re.compile(rf"(?<![\w.,])[-+]?(?:{SIGN}\s?)?[-+]?\d+(?:[.,]\d+)*(?:\s?%|\s?{SIGN})?")
LIST_MARK = re.compile(r"^(?:[-*+]|\d+[.)])\s+")
MIN_WORDS, MIN_CHARS, MAX_QUOTE, MAX_QUOTES, MAX_TEXT, MAX_CANDIDATES = 4, 20, 1000, 100, 5_000_000, 2_000_000
RULES = (f"quotes-2: the statement is a whole line or list item of the draft; a percent or currency sign is part of a number;  NFC, typographic quotation marks straight, white space one space, nothing else ignored; at least {MIN_WORDS} words and {MIN_CHARS} characters, at most {MAX_QUOTE}; "
         f"exactly one place; at most {MAX_QUOTES} quotes, {MAX_TEXT} characters of text and {MAX_CANDIDATES} near misses in a search")
RESULTS = ("FOUND", "NOT FOUND", "CANNOT CHECK", "REFUSED")
SHEET_FIELDS = {"kind", "item", "draft", "draft_sha256", "time", "rules", "cited", "figures", "quotes", "without_quote", "revision"}
ENTRY_FIELDS = {"name", "source", "source_revision", "result", "reason", "line", "quote", "statement", "warnings"}
NOT_CITED = "the source is not on the line 'Sources cited'"
NOT_WHOLE = "the statement is not, word for word, a whole line or list item of the draft outside its quote lines"


class Refused(Exception):
    def __init__(self, *messages):
        super().__init__("; ".join(messages))
        self.messages = list(messages)


class OverBudget(Exception):
    """A text with too many near misses for the search."""


class Unreadable(Exception):
    """The draft or a sheet cannot be read, or is damaged (exit 2)."""


def normal(text) -> str:
    """The one rule, for the quote and for the text alike."""
    return WHITE.sub(" ", unicodedata.normalize("NFC", text).translate(MARKS))


def word(c) -> bool:
    return c.isalnum() or c == "_"


def at_edges(norm, p, quote) -> bool:
    """Whether the quote at place p starts and ends at the edge of a word or number."""
    first, last, end = quote[0], quote[-1], p + len(quote)
    before, before2 = norm[p - 1:p], norm[p - 2:p - 1] if p >= 2 else ""
    after, after2 = norm[end:end + 1], norm[end + 1:end + 2]
    if first.isalnum() and (word(before) or before == "-" or (before == "'" and word(before2))):
        return False
    if first.isdigit() and before and (before in ".,/+" or unicodedata.category(before) == "Sc"):
        return False
    if not first.isalnum() and first in "-+.," and word(before):
        return False
    if last.isalnum() and (word(after) or after == "-" or (after == "'" and word(after2))):
        return False
    return not (last.isdigit() and after and (after in "%/" or (after in ".," and after2.isdigit())))


class Budget:
    """The near misses that one run may look at, so that a hostile text cannot keep the program busy."""

    def __init__(self):
        self.left = MAX_CANDIDATES


def places(norm, quote, budget):
    """(the start of the first place, whether there is a second), or (None, False). None for the first and True for the second means the budget ran out."""
    found, start = [], 0
    while len(found) < 2:
        p = norm.find(quote, start)
        if p < 0:
            break
        budget.left -= 1
        if budget.left < 0:
            raise OverBudget
        if at_edges(norm, p, quote):
            found.append(p)
        start = p + 1
    return (found[0] if found else None), len(found) > 1


def numbers(text) -> list:
    """The numbers of a text as written, a sign, a percent sign or a currency sign being part of the number (with or without a space between)."""
    return list(dict.fromkeys(re.sub(r"\s", "", m.group()).replace("\u2212", "-") for m in NUMBER.finditer(text.replace("\u2212", "-"))))


class Texts:
    """The text of each source at its record's revision, read once and put in the one form, or the reason why the program has none."""

    def __init__(self, control: Path):
        self.control, self.known, self.cum, self.nums = control, {}, {}, {}

    def get(self, name):
        if name not in self.known:
            self.known[name] = self.read(name)
        return self.known[name]

    def read(self, name):
        path = self.control / "sources" / f"{name}.json"
        try:
            if path.lstat().st_size > 4 * MAX_TEXT:
                return None, "the record is larger than the program reads", None
            doc = CA.load(path)
            revision = CA.revision_of(doc)
        except (OSError, CA.Unreadable):
            return None, "the program has no readable record of the source", None
        if not CA.revision_value(revision) or not CA.line_text(str(revision)):
            return None, "the record has no revision", None
        if not isinstance(doc.get("text"), str) or not doc["text"].strip():
            return revision, "the record holds no text of the source, so only the reviewer can read it", None
        if len(doc["text"]) > MAX_TEXT:
            return revision, "the text of the source is larger than the program reads", None
        return revision, None, (doc["text"], normal(doc["text"]))


    def line(self, name, start) -> int:
        """The line of the original text on which the place starts: one, and the newlines in the runs of white space before it (counted once for the text)."""
        text, norm = self.known[name][2]
        if name not in self.cum:
            total, self.cum[name] = 0, []
            for run in WHITE.findall(unicodedata.normalize("NFC", text)):
                total += run.count("\n")
                self.cum[name].append(total)
        before = norm.count(" ", 0, start)
        return 1 + (self.cum[name][before - 1] if before else 0)

    def numbers(self, name) -> set:
        if name not in self.nums:
            self.nums[name] = set(numbers(self.known[name][2][1]))
        return self.nums[name]


def judge(item, texts, cited, whole, budget):
    """(result, reason, line, revision) of one quote line of the draft."""
    source, raw = item["source"], item["quote"]
    if source not in cited:
        return "REFUSED", NOT_CITED, None, None
    if normal(item["statement"]).strip() not in whole:
        return "REFUSED", NOT_WHOLE, None, None
    revision, why, text = texts.get(source)
    if len(raw) > MAX_QUOTE:
        return "REFUSED", f"the quote is longer than {MAX_QUOTE} characters: give the part that the statement rests on", None, revision
    if any(unicodedata.category(c)[0] == "C" and not c.isspace() for c in raw):
        return "REFUSED", "the quote has an invisible, control or unassigned character", None, revision
    quote = normal(raw).strip(" ")
    if len(quote.split(" ")) < MIN_WORDS or len(quote) < MIN_CHARS:
        return "REFUSED", f"the quote is shorter than {MIN_WORDS} words and {MIN_CHARS} characters", None, revision
    if text is None:
        return "CANNOT CHECK", why, None, revision
    try:
        start, several = places(text[1], quote, budget)
    except OverBudget:
        return "CANNOT CHECK", "the text has too many near misses for the program to search it", None, revision
    if several:
        return "REFUSED", "the quote stands in several places of the text: add the words that tell them apart", None, revision
    if start is None:
        return "NOT FOUND", "the quote is not in the text of the source", None, revision
    return "FOUND", None, texts.line(source, start), revision


def evaluate(control: Path, quotes, cited, figures, whole):
    """One entry for each quote line, in the draft's order. `whole` holds the lines and list items of the draft outside its quote lines, in the one form."""
    texts, entries, budget = Texts(control), [], Budget()
    for item in quotes:
        result, reason, line, revision = judge(item, texts, cited, whole, budget)
        entries.append({"name": item["name"], "source": item["source"], "source_revision": revision, "result": result, "reason": reason, "line": line,
                        "quote": item["quote"], "statement": item["statement"], "warnings": []})
    held = {}  # the numbers that the FOUND quotes of one statement hold together
    for e in entries:
        if e["result"] == "FOUND":
            held.setdefault(e["statement"], set()).update(numbers(normal(e["quote"])))
    for e in entries:
        if e["result"] == "FOUND":
            elsewhere = texts.numbers(e["source"])
            e["warnings"] = [{"number": n, "elsewhere": n in elsewhere} for n in numbers(e["statement"]) if n not in held[e["statement"]] and n not in figures]
    return entries


def parse(content):
    """(the names that the draft cites, the values of its Figure lines, its quote lines), or Refused naming what is wrong."""
    cited = CA.cited_names(content)
    if cited is None:
        raise Refused("the draft has not exactly one well formed line 'Sources cited (N): NAME, NAME', so a quote has no source to be checked against")
    found = QUOTES_LINE.findall(content)
    if len(found) != 1:
        raise Refused("the draft has not exactly one line 'Quotes: NAME, NAME' (or 'Quotes: none')")
    names = [] if found[0] == "none" else found[0].split(", ")
    if len(set(names)) != len(names):
        raise Refused("the draft's line 'Quotes:' is not names, each once, separated by a comma and a space")
    problems, quotes = [], []
    for place, line in enumerate(content.split("\n"), 1):
        if not line.startswith("Quote "):
            continue
        head = QUOTE_HEAD.match(line.rstrip(" \t\r"))
        rest = head[3] if head else ""
        if head is None or rest.count(END) != 1:
            problems.append(f"line {place} is not in the form: Quote NAME from SOURCE: \"WORDS\" for: STATEMENT (the words and the statement cannot hold the text '{END}')")
        elif head[1] in {q["name"] for q in quotes}:
            problems.append(f"line {place}: the quote {head[1]} is given twice")
        else:
            quotes.append({"name": head[1], "source": head[2], "quote": rest.split(END)[0], "statement": rest.split(END)[1].strip()})
    problems += [f"the quote {n}: the draft names it on its line 'Quotes:' and has no line 'Quote {n} from SOURCE: ...'" for n in names if n not in {q["name"] for q in quotes}]
    problems += [f"the quote {q['name']}: the draft has a line for it and does not name it on its line 'Quotes:'" for q in quotes if q["name"] not in names]
    if len(quotes) > MAX_QUOTES:
        problems.append(f"the draft has more than {MAX_QUOTES} quotes")
    if problems:
        raise Refused(*problems)
    lines = (LIST_MARK.sub("", line.strip(" \t\r")) for line in content.split("\n") if not line.startswith("Quote"))
    return cited, FIGURE_VALUE.findall(content), quotes, {normal(line).strip() for line in lines} - {""}


def body_of(doc):
    return {k: doc[k] for k in SHEET_FIELDS - {"time", "revision"}}


def revision_of(body) -> str:
    return CA.sha(CA.canon(body))


def block(sheet_id, doc) -> str:
    """The sheet as it goes into a task: plain lines between two markers, one line for each quote. No quote, statement or text of a source stands in it."""
    lines = [f"<<quotes {sheet_id}>>", f"item {doc['item']}", f"draft {doc['draft_sha256']}", f"revision {doc['revision']}", f"time {doc['time']}",
             f"quoted statements {len({e['statement'] for e in doc['quotes']})}, quotes {len(doc['quotes'])}"]
    for e in doc["quotes"]:
        revision = "-" if e["source_revision"] is None else e["source_revision"]
        lines.append(f"{e['name']} | {e['source']} | revision {revision} | {e['result']}" + (f" | line {e['line']}" if e["line"] else f" | {e['reason']}"))
        lines += [f"{e['name']} | warning: the statement has {w['number']}, which the quote does not hold, and "
                  + ("the source has it elsewhere" if w["elsewhere"] else "no text of the source has it") for w in e["warnings"]]
    if doc["without_quote"]:
        lines.append("cited and not quoted: " + ", ".join(doc["without_quote"]) + " (the reviewer reads it)")
    return "\n".join(lines + ["<<end quotes>>"])


def check_sheet(doc, sheet_id):
    """The one integrity check of a sheet: its shape, and the revision that its content gives. Unreadable if it is damaged or was edited."""
    ok = isinstance(doc, dict) and set(doc) == SHEET_FIELDS and doc["kind"] == "quotes" and isinstance(doc["quotes"], list) and isinstance(doc["revision"], str)
    ok = ok and all(isinstance(e, dict) and set(e) == ENTRY_FIELDS and e["result"] in RESULTS and isinstance(e["warnings"], list) for e in doc["quotes"])
    ok = ok and all(isinstance(doc[k], list) and all(isinstance(x, str) for x in doc[k]) for k in ("cited", "figures", "without_quote"))
    if not (ok and doc["revision"] == revision_of(body_of(doc))):
        raise Unreadable(f"the sheet {sheet_id} is damaged: its content does not give its revision")
    return doc


def make(args) -> int:
    control = Path(args.control)
    try:
        if not SHEET_ID.fullmatch(args.id) or not CA.line_text(args.item) or not CA.TIME.fullmatch(args.now):
            raise Refused("the ID is `quotes` or `quotes-` and a name, the item is one plain line, and the time is YYYY-MM-DDTHH:MM:SSZ")
        try:
            found = CS.draft_of(args.draft)
        except (OSError, ValueError):
            raise Unreadable("the draft cannot be read") from None
        if found is None:
            raise Refused("the draft is damaged: its own sha256 does not match its text, or a field is missing")
        draft, fingerprint = found
        cited, figures, quotes, whole = parse(draft["content"])
        entries = evaluate(control, quotes, set(cited), figures, whole)
    except Refused as exc:
        print("REFUSED:\n" + "\n".join("- " + m for m in exc.messages))
        return 1
    except Unreadable as exc:
        print(f"REFUSED: {exc}.")
        return 2
    quoted = {q["source"] for q in quotes}
    doc = {"kind": "quotes", "item": args.item, "draft": draft["id"], "draft_sha256": fingerprint, "rules": RULES, "cited": cited, "figures": figures, "quotes": entries,
           "without_quote": [n for n in cited if n not in quoted]}
    doc = {**doc, "time": args.now, "revision": revision_of(body_of({**doc, "time": args.now, "revision": ""}))}
    try:
        CA.create(control / "sources" / f"{args.id}.json", doc)
    except FileExistsError:
        print(f"REFUSED: the sheet {args.id} exists already, and a sheet is never overwritten: make a new one under a new ID.")
        return 1
    except OSError as exc:
        print(f"REFUSED: the sheet could not be written ({exc.__class__.__name__}).")
        return 2
    print(block(args.id, doc))
    results = {e["result"] for e in entries}
    return 1 if results & {"NOT FOUND", "REFUSED"} else 3 if "CANNOT CHECK" in results else 0


def check(args) -> int:
    control = Path(args.control)
    try:
        if not SHEET_ID.fullmatch(args.id):
            raise Refused("the ID is `quotes` or `quotes-` and a name")
        try:
            doc = check_sheet(CA.load(control / "sources" / f"{args.id}.json"), args.id)
        except CA.Unreadable:
            raise Unreadable(f"the sheet {args.id} cannot be read") from None
        whole = {normal(e["statement"]).strip() for e in doc["quotes"] if e["reason"] != NOT_WHOLE}  # the draft's own lines are not kept: a statement that passed stays passed
        now = evaluate(control, [{k: e[k] for k in ("name", "source", "quote", "statement")} for e in doc["quotes"]], set(doc["cited"]), doc["figures"], whole)
        problems = []
        for old, new in zip(doc["quotes"], now):
            if old["source_revision"] != new["source_revision"]:
                problems.append(f"the source {old['source']} was at revision {old['source_revision']} and is now at {new['source_revision']}")
            problems += [f"quote {old['name']}: {k} was {old[k]} and is now {new[k]}" for k in sorted(ENTRY_FIELDS - {"source_revision"}) if old[k] != new[k]]
        if args.draft:
            try:
                found = CS.draft_of(args.draft)
            except (OSError, ValueError):
                raise Unreadable("the draft cannot be read") from None
            if found is None or found[1] != doc["draft_sha256"]:
                problems.append("this is another draft than the one that the sheet was made for")
    except Refused as exc:
        print("REFUSED:\n" + "\n".join("- " + m for m in exc.messages))
        return 1
    except Unreadable as exc:
        print(f"REFUSED: {exc}.")
        return 2
    if problems:
        print(f"MOVED: the sheet {args.id} is not as it was made (revision {doc['revision']}):\n" + "\n".join("- " + p for p in dict.fromkeys(problems)))
        return 1
    print(f"UNCHANGED: the sheet {args.id} is as it was made (revision {doc['revision']}).")
    return 0


def main(argv=None) -> int:
    ap = argparse.ArgumentParser(description="Look for each quote of a draft in the text of its source, and check again")
    sub = ap.add_subparsers(dest="command", required=True)
    m = sub.add_parser("make")
    for name in ("control", "id", "item", "draft", "now"):
        m.add_argument("--" + name, required=True)
    c = sub.add_parser("check")
    for name in ("control", "id"):
        c.add_argument("--" + name, required=True)
    c.add_argument("--draft")
    args = ap.parse_args(argv)
    return make(args) if args.command == "make" else check(args)


if __name__ == "__main__":
    sys.exit(main())
