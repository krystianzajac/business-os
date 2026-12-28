#!/usr/bin/env python3
"""The carrier's program for quotes: it looks for each quote that a draft gives for a cited statement in the text of the named source, at the revision of its record. Test mode,
reference implementation. No model judges this step.

Usage (standard library only, no network):
  quotes.py make  --control CONTROL --id quotes[-NAME] --item ITEM --draft D-1.json --now TIME
  quotes.py check --control CONTROL --id quotes[-NAME] [--draft D-1.json]

The draft states its quotes on lines of the same kind as `Sources cited` and `Figure`: one line `Quotes: NAME, NAME` (`Quotes: none`), and for each name one line
    Quote NAME from SOURCE: "THE EXACT WORDS" for: THE STATEMENT THEY SUPPORT
A line that starts `Quote WORD from ` is a quote line and must be in this form; every other line is the draft's own text. SOURCE is on the draft's `Sources cited`. The STATEMENT is, word for
word in the one form below, a whole line or list item of the draft's own text. An omission is written as two quotes with the same statement, never with dots.

THE EXACT WORDS are one or more whole sentences in a row of one paragraph, or one whole table row. The text is read as units: a paragraph is the lines up to a blank line, joined by a space (a single
line break is no boundary, because texts taken from a PDF wrap inside sentences); a line with ' | ' is a table row and a unit of its own, of which only the whole row is a place (no sentence rule applies inside it). A sentence ends at . ! ? (and the marks of other
scripts) followed by a space, unless a lower-case letter or a digit follows (approx. 30, No. 5, e.g. the); at 。！？｡ । ॥ wherever they stand; closing marks (and the corner brackets of CJK) belong to it, so a quote cannot leave one out, and a straight mark after an end mark is taken as closing; and at the end of the unit.
A blank line in the middle of a sentence (a page break) is no boundary: where a paragraph stops without an end mark, colon or semicolon and the next goes on with a lower-case letter, or a number and a
lower-case word, neither half is a place and no quote can hold the sentence; the carrier joins it in the text, and removes page numbers and running headers. A capital after an abbreviation (Dr. Smith) is taken as a new sentence. A quote starts at a unit start or sentence start and ends at a sentence end or unit end, and stands in exactly one place.

The text comes from the record that already stands for a source: `sources/SOURCE.json` in CONTROL, with its `revision` and, where the carrier could take the text out, `text`. Outcomes for each quote:
FOUND (with the line where its paragraph or row starts), NOT FOUND (with the reason when the words are there but not as whole sentences), CANNOT CHECK (no record, revision or text, a text over the
limit, or a search that used up its near misses: only the reviewer can read it), and REFUSED for a badly formed quote (a statement that is not a whole line of the draft, a source that is not cited,
too short, too long, an invisible or control character, or several places).

The one rule for both sides: Unicode composition (NFC), typographic quotation marks straight, every run of white space one space. Nothing else is ignored: not case, a hyphen or dash, a minus sign,
a decimal point or comma, a word, a number, an invisible character or a look-alike letter. Length: 4 words and 20 characters, or 40 characters, or 10 characters where there is no space and no
letter has a case (Japanese), at most 3000. Limits: 100 quotes, 5 million characters of text, 2 million near misses in all, so that the search ends in seconds.

A number in the statement that its quotes do not hold is a WARNING that names it (and says whether the source has it elsewhere), never a refusal: dates and list numbers are such numbers too. A percent
sign and a currency sign (a symbol, or three capital letters) are part of the number, with or without a space: 30% and 30 days are different numbers. Not covered: a number or unit in words, another
order (EUR 30, 30 EUR). A value on a `Figure NAME: VALUE UNIT` line comes from the figures program and is not named. Statements count and pool numbers by their normalised form.

A statement for which the draft gives no quote is not noticed: the program cannot know which sentences are claims. The block says `quoted statements N`, which the reviewer compares with the draft.

`make` writes the sheet once as `sources/ID.json`, with a revision that this program forms from what it says (never the time), tied to the item and to the draft's fingerprint, and with the revision and the SHA-256 of
the text of each source it read. `check` compares each source once (its revision, then its text), whatever the order and the results of its quotes, and works every quote out again. The text of a source is never
repeated in the sheet or in the block that goes into a task.

Exit codes: 0 every quote FOUND (warnings allowed), 1 a quote NOT FOUND or REFUSED (also when another is CANNOT CHECK), or the draft or an argument is wrong, or something moved, or the ID is taken,
2 a record cannot be read or the sheet is damaged, 3 no quote stops the item and at least one CANNOT CHECK.
"""
from __future__ import annotations

import argparse
import re
import sys
import unicodedata
from pathlib import Path
from bisect import bisect_right
import hashlib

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
GOES_ON = re.compile(r"(?:\d+(?:[.,]\d+)*\s+)?(\S)")
LIST_MARK = re.compile(r"^(?:[-*+]|\d+[.)])\s+")
QUOTE_LINE = re.compile(r"^Quote \S+ from ")  # a line that starts so is a quote line and must be in the form; any other line is the draft's own text
SPACED_ENDS = ".!?\u061f\u06d4\u1362"  # a sentence ends here when a space follows and no lower-case letter or digit comes after it (so "approx. 30" and "e.g. the" do not end one)
UNSPACED_ENDS = "\u3002\uff01\uff1f\uff61\u0964\u0965"  # these end a sentence wherever they stand
CLOSERS = "\"')]}\u00bb\u00ab\u203a\u2039\u300d\u300f\uff09\uff3d\uff5d\u3009\u300b\u3011"  # a closing mark belongs to the sentence that it closes (a straight mark after an end mark is taken as closing)
OPENERS = "\"'([{\u00ab\u00bb\u2039\u203a\u201e\u201a\u300c\u300e\uff08\uff3b\uff5b\u3008\u300a\u3010"
MIN_WORDS, MIN_CHARS, MIN_UNSPACED, MIN_ANY, MAX_QUOTE, MAX_QUOTES, MAX_TEXT, MAX_CANDIDATES = 4, 20, 10, 40, 3000, 100, 5_000_000, 2_000_000
RULES = (f"quotes-3: the quote is one or more whole sentences of one paragraph, or one whole table row (a line with ' | '); the statement is a whole line or list item of the draft; "
         f"a percent or currency sign is part of a number; NFC, typographic quotation marks straight, white space one space, nothing else ignored; at least {MIN_WORDS} words and {MIN_CHARS} characters "
         f"(or {MIN_UNSPACED} where there is no space and no letter has a case, or {MIN_ANY}), at most {MAX_QUOTE}; exactly one place; at most {MAX_QUOTES} quotes, {MAX_TEXT} characters of text "
         f"and {MAX_CANDIDATES} near misses in a search")
RESULTS = ("FOUND", "NOT FOUND", "CANNOT CHECK", "REFUSED")
SHEET_FIELDS = {"kind", "item", "draft", "draft_sha256", "time", "rules", "cited", "figures", "quotes", "without_quote", "texts", "revision"}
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


def broken_off(unit) -> bool:
    """Whether a paragraph stops without a sentence end, a colon or a semicolon (closing marks do not count)."""
    q = len(unit) - 1
    while q >= 0 and unit[q] in CLOSERS:
        q -= 1
    return q >= 0 and unit[q] not in SPACED_ENDS + UNSPACED_ENDS + ":;"


def goes_on(unit) -> bool:
    """Whether a paragraph goes on with a lower-case letter, or with a number and a lower-case word (30 days)."""
    m = GOES_ON.match(unit)
    return m is not None and m[1].islower()


def units(raw):
    """The text as the program reads it: (the units joined by a line break, the offset where each unit starts, the line of the original where it starts).
    A unit is a paragraph (lines up to a blank line, joined by a space: a line break inside a sentence is no boundary, as texts taken from a PDF wrap there) or a table row (a line with ' | ')."""
    text = unicodedata.normalize("NFC", raw).translate(MARKS).replace("\r\n", "\n").replace("\u2029", "\n\n")
    for c in "\r\u2028\x85\x0b\x0c":
        text = text.replace(c, "\n")
    out, starts, lines, held, first, size, joined, kinds = [], [], [], [], 0, 0, set(), []

    def flush(row=False):
        nonlocal size
        unit = WHITE.sub(" ", " ".join(held)).strip()
        if unit:
            if not row and kinds and kinds[-1] == "p" and broken_off(out[-1]) and goes_on(unit):
                joined.add(len(out))  # a page break in the middle of a sentence: no boundary here, in either direction
            kinds.append("r" if row else "p")
            out.append(unit)
            starts.append(size)
            lines.append(first)
            size += len(unit) + 1
        held.clear()
    for number, line in enumerate(text.split("\n"), 1):
        if not line.strip():
            flush()
        elif " | " in line:
            flush()
            held.append(line)
            first = number
            flush(True)
        else:
            if not held:
                first = number
            held.append(line)
    flush()
    return "\n".join(out), starts, lines, joined, kinds


def opens(text, p) -> bool:
    """Whether the sentence that begins at p (after any opening mark) is no continuation: not a lower-case letter or a digit."""
    while p < len(text) and text[p] in OPENERS:
        p += 1
    return not (p < len(text) and (text[p].islower() or text[p].isdigit()))


def sentence_start(doc, p) -> bool:
    text, starts, _, joined, kinds = doc
    i = bisect_right(starts, p) - 1
    if kinds[i] == "r":  # in a table row only the whole row counts: sentence rules never apply there
        return p == starts[i]
    if p == 0 or text[p - 1] == "\n":
        return i not in joined
    q = p - 1
    spaced = text[q] == " "
    if text[p] in CLOSERS and not (spaced and text[p] in OPENERS):  # it closes the sentence before (a mark that can do both, such as a straight one or a guillemet, opens one after a space)
        return False
    q -= spaced
    while q >= 0 and text[q] in CLOSERS:
        q -= 1
    if q < 0:
        return False
    return text[q] in UNSPACED_ENDS or (spaced and text[q] in SPACED_ENDS and opens(text, p))


def sentence_end(doc, end) -> bool:
    text, starts, _, joined, kinds = doc
    i = bisect_right(starts, end - 1) - 1  # the unit that holds the last character
    unit_end = starts[i + 1] - 1 if i + 1 < len(starts) else len(text)
    if kinds[i] == "r" or end >= unit_end:
        return end >= unit_end and (kinds[i] == "r" or i + 1 not in joined)
    if text[end] in CLOSERS:  # the closing mark belongs to the sentence
        return False
    q = end - 1
    while q >= 0 and text[q] in CLOSERS:
        q -= 1
    if q < 0:
        return False
    return text[q] in UNSPACED_ENDS or (text[q] in SPACED_ENDS and text[end] == " " and opens(text, end + 1))


class Budget:
    """The near misses that one run may look at, so that a hostile text cannot keep the program busy."""

    def __init__(self):
        self.left = MAX_CANDIDATES


def places(doc, quote, budget):
    """(the start of the first place, whether there is a second, whether the words are there at all). A place is the words as whole sentences of one paragraph or a whole table row."""
    text = doc[0]
    found, start, near = [], 0, False
    while len(found) < 2:
        p = text.find(quote, start)
        if p < 0:
            break
        near = True
        budget.left -= 1
        if budget.left < 0:
            raise OverBudget
        if sentence_start(doc, p) and sentence_end(doc, p + len(quote)):
            found.append(p)
        start = p + 1
    return (found[0] if found else None), len(found) > 1, near


def numbers(text) -> list:
    """The numbers of a text as written, a sign, a percent sign or a currency sign being part of the number (with or without a space between)."""
    return list(dict.fromkeys(re.sub(r"\s", "", m.group()).replace("\u2212", "-") for m in NUMBER.finditer(text.replace("\u2212", "-"))))


class Texts:
    """The text of each source at its record's revision, read once and put in the one form, or the reason why the program has none."""

    def __init__(self, control: Path):
        self.control, self.known, self.nums, self.sha = control, {}, {}, {}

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
        self.sha[name] = hashlib.sha256(doc["text"].encode("utf-8")).hexdigest()
        return revision, None, units(doc["text"])

    def line(self, name, start) -> int:
        """The line of the original text on which the unit (paragraph or row) of the place starts."""
        _, starts, lines, _, _ = self.known[name][2]
        return lines[bisect_right(starts, start) - 1]

    def numbers(self, name) -> set:
        if name not in self.nums:
            self.nums[name] = set(numbers(self.known[name][2][0]))
        return self.nums[name]


def key(statement) -> str:
    """One key for a statement, for the count and for the numbers that its quotes hold together."""
    return normal(statement).strip()


def long_enough(quote) -> bool:
    unspaced = " " not in quote and not any(c.isupper() or c.islower() for c in quote)  # a script that is written without spaces and without letter case
    return len(quote) >= MIN_ANY or (len(quote.split(" ")) >= MIN_WORDS and len(quote) >= MIN_CHARS) or (unspaced and len(quote) >= MIN_UNSPACED)


def judge(item, texts, cited, whole, budget):
    """(result, reason, line, revision) of one quote line of the draft. `item` holds the forms that are used from here on: "q", the quote, and "s", the statement, both normalised."""
    source, quote = item["source"], item["q"]
    if source not in cited:
        return "REFUSED", NOT_CITED, None, None
    revision, why, text = texts.get(source)
    if item["s"] not in whole:
        return "REFUSED", NOT_WHOLE, None, revision
    if len(quote) > MAX_QUOTE:
        return "REFUSED", f"the quote is longer than {MAX_QUOTE} characters: give the whole sentences that the statement rests on", None, revision
    if any(unicodedata.category(c)[0] == "C" for c in quote):
        return "REFUSED", "the quote has an invisible, control or unassigned character", None, revision
    if not long_enough(quote):
        return "REFUSED", f"the quote is too short: {MIN_WORDS} words and {MIN_CHARS} characters, or {MIN_ANY} characters, or {MIN_UNSPACED} where no space and no letter case is used", None, revision
    if text is None:
        return "CANNOT CHECK", why, None, revision
    try:
        start, several, near = places(text, quote, budget)
    except OverBudget:
        return "CANNOT CHECK", "the text has too many near misses for the program to search it", None, revision
    if several:
        return "REFUSED", "the quote stands in several places of the text: add the sentence before or after it that tells them apart", None, revision
    if start is None:
        say = ("the words are in the text but not as whole sentences of one paragraph or as a whole table row" if near else "the quote is not in the text of the source")
        if text[3]:
            say += "; the text has a sentence that a blank line (a page break) splits, and the carrier joins it in the text"
        return "NOT FOUND", say, None, revision
    return "FOUND", None, texts.line(source, start), revision


def evaluate(control: Path, quotes, cited, figures, whole):
    """(one entry for each quote line, in the draft's order, the revision and the SHA-256 of the text of each source that was read). `whole` holds the draft's own lines and list items in the one form.
    The raw words of the draft are kept only to be written in the entry; everything else is worked out from the normalised form."""
    texts, entries, budget = Texts(control), [], Budget()
    forms = [{**item, "q": normal(item["quote"]).strip(" "), "s": key(item["statement"])} for item in quotes]
    for item in forms:
        result, reason, line, revision = judge(item, texts, cited, whole, budget)
        entries.append({"name": item["name"], "source": item["source"], "source_revision": revision, "result": result, "reason": reason, "line": line,
                        "quote": item["quote"], "statement": item["statement"], "warnings": []})
    held = {}  # the numbers that the FOUND quotes of one statement hold together
    for e, item in zip(entries, forms):
        if e["result"] == "FOUND":
            held.setdefault(item["s"], set()).update(numbers(item["q"]))
    for e, item in zip(entries, forms):
        if e["result"] == "FOUND":
            elsewhere = texts.numbers(e["source"])
            e["warnings"] = [{"number": n, "elsewhere": n in elsewhere} for n in numbers(item["s"]) if n not in held[item["s"]] and n not in figures]
    return entries, {n: {"revision": texts.known[n][0], "sha256": texts.sha.get(n)} for n in sorted(texts.known)}


def parse(content):
    """(the names that the draft cites, the values of its Figure lines, its quote lines, its own lines in the one form), or Refused naming what is wrong. The cap is applied as lines are read."""
    cited = CA.cited_names(content)
    if cited is None:
        raise Refused("the draft has not exactly one well formed line 'Sources cited (N): NAME, NAME', so a quote has no source to be checked against")
    found = QUOTES_LINE.findall(content)
    if len(found) != 1:
        raise Refused("the draft has not exactly one line 'Quotes: NAME, NAME' (or 'Quotes: none')")
    if found[0].count(", ") >= MAX_QUOTES:
        raise Refused(f"the draft has more than {MAX_QUOTES} quotes")
    names = [] if found[0] == "none" else found[0].split(", ")
    if len(set(names)) != len(names):
        raise Refused("the draft's line 'Quotes:' is not names, each once, separated by a comma and a space")
    problems, quotes, seen, own = [], [], set(), set()
    for place, line in enumerate(content.split("\n"), 1):
        if not QUOTE_LINE.match(line):
            if not QUOTES_LINE.match(line):
                own.add(key(LIST_MARK.sub("", line.strip(" \t\r"))))
            continue
        head = QUOTE_HEAD.match(line.rstrip(" \t\r"))
        rest = head[3] if head else ""
        if head is None or rest.count(END) != 1:
            problems.append(f"line {place} is not in the form: Quote NAME from SOURCE: \"WORDS\" for: STATEMENT (the words and the statement cannot hold the text '{END}')")
        elif head[1] in seen:
            problems.append(f"line {place}: the quote {head[1]} is given twice")
        elif len(quotes) >= MAX_QUOTES:
            raise Refused(f"the draft has more than {MAX_QUOTES} quotes")
        else:
            seen.add(head[1])
            quotes.append({"name": head[1], "source": head[2], "quote": rest.split(END)[0], "statement": rest.split(END)[1].strip()})
        if len(problems) > 20:
            raise Refused(*problems, "and more lines that are wrong")
    wanted = set(names)
    problems += [f"the quote {n}: the draft names it on its line 'Quotes:' and has no line 'Quote {n} from SOURCE: ...'" for n in names if n not in seen]
    problems += [f"the quote {q['name']}: the draft has a line for it and does not name it on its line 'Quotes:'" for q in quotes if q["name"] not in wanted]
    if problems:
        raise Refused(*problems)
    return cited, FIGURE_VALUE.findall(content), quotes, own - {""}


def body_of(doc):
    return {k: doc[k] for k in SHEET_FIELDS - {"time", "revision"}}


def revision_of(body) -> str:
    return CA.sha(CA.canon(body))


def block(sheet_id, doc) -> str:
    """The sheet as it goes into a task: plain lines between two markers, one line for each quote. No quote, statement or text of a source stands in it."""
    lines = [f"<<quotes {sheet_id}>>", f"item {doc['item']}", f"draft {doc['draft_sha256']}", f"revision {doc['revision']}", f"time {doc['time']}",
             f"quoted statements {len({key(e['statement']) for e in doc['quotes']})}, quotes {len(doc['quotes'])}"]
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
    ok = ok and isinstance(doc["texts"], dict) and all(isinstance(k, str) and isinstance(v, dict) and set(v) == {"revision", "sha256"} and (v["revision"] is None or CA.revision_value(v["revision"]))
                                                       and (v["sha256"] is None or (isinstance(v["sha256"], str) and re.fullmatch(r"[0-9a-f]{64}", v["sha256"]) is not None)) for k, v in doc["texts"].items())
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
        entries, hashes = evaluate(control, quotes, set(cited), figures, whole)
    except Refused as exc:
        print("REFUSED:\n" + "\n".join("- " + m for m in exc.messages))
        return 1
    except Unreadable as exc:
        print(f"REFUSED: {exc}.")
        return 2
    quoted = {q["source"] for q in quotes}
    doc = {"kind": "quotes", "item": args.item, "draft": draft["id"], "draft_sha256": fingerprint, "rules": RULES, "cited": cited, "figures": figures, "quotes": entries,
           "texts": hashes, "without_quote": [n for n in cited if n not in quoted]}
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
        whole = {key(e["statement"]) for e in doc["quotes"] if e["reason"] != NOT_WHOLE}  # the draft's own lines are not kept: a statement that passed stays passed
        now, hashes = evaluate(control, [{k: e[k] for k in ("name", "source", "quote", "statement")} for e in doc["quotes"]], set(doc["cited"]), doc["figures"], whole)
        problems = []
        for n in sorted({*doc["texts"], *hashes}):  # every source that was read, once, whatever the order and the results of its quotes
            was, is_ = doc["texts"].get(n, {"revision": None, "sha256": None}), hashes.get(n, {"revision": None, "sha256": None})
            if was["revision"] != is_["revision"]:
                problems.append(f"the source {n} was at revision {was['revision']} and is now at {is_['revision']}")
            elif was["sha256"] != is_["sha256"]:
                problems.append(f"the text of the source {n} changed under its revision {was['revision']}")
        for old, new in zip(doc["quotes"], now):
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
