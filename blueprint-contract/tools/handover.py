#!/usr/bin/env python3
"""Prepare one agent's draft for the people who may have it, and keep it from the person it is about. It sends nothing.

An agent writes the draft, and an agent can be misled by the text it reads. So a name in a draft never decides who gets
it. The carrier names duties from the team sheet, and the people come from the company's overlay, as `render` wrote it.

  handover.py --config rendered.json --out handover --item T-7 --draft D-1.json --kind urgent --to safety-owner --deputy safety-deputy --about nobody
  handover.py --config rendered.json --out handover --item T-7 --draft D-3.json --kind private --to business-owner --about agent:operator
  handover.py --config rendered.json --out handover --item T-7 --hold nobody
  handover.py --config rendered.json --out handover --item T-7 --draft D-2.json --kind review --to business-owner agent:operator --about nobody --private-notes 1

  --item     the task all these drafts belong to
  --kind     what the carrier expects, from the task and the agent's final answer. If the draft's own headings say something
             else, it is refused and its text is not shown: a person must then look at it at once
  --to       one or more duties; for a review also agent:<role>, the agent that wrote the checked draft
  --about    who the matter concerns: one or more of a duty, agent:<role> and `outsider` (somebody outside the company); or
             `nobody`; or `unsure`, only if the draft does not show who it is about. It counts as everyone in --to

  --hold     the decision on who must not get the work and the review of this item: the same words as --about. The tool refuses both
             until it is recorded, even if it is `nobody`, and asks again after every later warning or private note. A later
             decision can add people and never removes one
  --decider  with --hold: the duty of an independent person, who decides what is released. Until then, only they get the work and
             the review. It is needed as soon as the item may concern any person, in this --hold or an earlier --about
  --released-by  that duty again, when its holder has decided in writing that the people in --to may have this exact draft.
             It is refused for a person whom the matter concerns. An agent may get it, because it must correct its own draft

  urgent     A warning. It needs --deputy. If it is about the only person in --to, the deputy gets it. Only these lines travel:
             "Source:", "What it says:", "Not known:" and, optional, "What to do now:". With anything more, the person is alerted
             without the text, and the draft stays private.
  private    A finding for one person. --to must be one duty, the same as in the heading "For the ... only", if it has one.
  review     The review of a draft.
  work       The draft that was reviewed, for the person who decides on it.

A review and work need --private-notes: how many private notes the agents saved for this item. Prepare those first. Whoever
an earlier item was about gets neither, whatever --about says, because the wording could give a hint. Whoever got the
private note decides what that person may see.

A draft can be prepared again as the same kind for somebody who does not have it yet, because a case can come to light late.
A private note cannot. Every answer is saved in --out: the exact text, its SHA-256, who gets it, who it was held from and the
carrier's own --about. The tool creates that folder for the carrier's account only, and refuses one that others may open.
This is separate from any approval. Limits: the tool cannot tell whether the facts are true or confidential, who a draft is
really about, whether a release was given, or whether anyone read the message. It knows one person by one reference in the
overlay. What a person hears another way, it cannot hold back. It needs macOS or Linux, and a folder on this computer's own disk. Exit status: 0 prepared, 1 refused.
"""
from __future__ import annotations

import argparse
import datetime
import fcntl
import hashlib
import json
import os
import re
import stat
import subprocess
import sys
import time
import unicodedata
from pathlib import Path

URGENT = re.compile(r"Urgent: [^\n]*\nSource: ([^\n]{1,300})\nWhat it says: ([^\n]{1,800})\nNot known: ([^\n]{1,800})(?:\nWhat to do now: ([^\n]{1,800}))?\s*")
LABELS = ("Source", "What it says", "Not known", "What to do now (the agent's suggestion, approved by nobody)")
FOR_ONLY = r"\bfor the ([a-z][a-z ]*?) only\b"
SAYS = {  # what a title, a first line or a heading gives away
    "urgent": re.compile(r"^\W*urgent\b", re.I | re.M),
    "private": re.compile(rf"^\W*(?:private|confidential)\b|\bconduct (?:finding|note|concern)|\beyes only\b|{FOR_ONLY}", re.I | re.M),
    "review": re.compile(r"^\W*review of D-[0-9]+", re.I | re.M)}
LIMIT = 1_000_000  # bytes: no real draft, overlay or record is larger
CANNOT_TRAVEL = "The warning cannot be passed on as it was written. Ask the carrier now for the safety facts. The draft stays private."
NOTE = "UNREVIEWED WARNING from an AI agent. It approves nothing and starts no work. Please confirm that you have it."


def stop(why: str):
    print(f"REFUSED: {why}", file=sys.stderr)
    raise SystemExit(1)


def sha(text: str) -> str:
    return hashlib.sha256(text.encode()).hexdigest()


def who(config: dict, duty: str) -> str:
    """The one person in this company who holds the duty, or the agent itself."""
    if re.fullmatch(r"agent:[a-z0-9-]+", duty):
        return duty
    company = config["instance"]["company"]
    held = {a["personRef"] for a in config["company"]["accountable"] if a["duty"] == duty}
    if len(held) != 1 or not re.fullmatch(rf"person://{re.escape(company)}/[a-z0-9-]+", min(held)):
        stop(f"the overlay needs exactly one person in {company} for the duty {duty}")
    return min(held)


def read(path: Path):
    if path.stat().st_size > LIMIT:
        stop(f"{path.name} is larger than {LIMIT} bytes")
    return json.loads(path.read_text(encoding="utf-8"))


def headings(draft: dict) -> str:
    """Every line that can be a heading, without its marks: the title, the first line, a # heading, a line or list item that starts in
    bold, an underlined line, a line in capitals, the fixed first line of a warning or a private note, and any other line of at most
    120 characters that does not end like a sentence or a table row."""
    lines = [*(x.strip(" \t>") for x in draft["content"].strip().splitlines()), ""]
    found = [str(draft.get("title") or ""), lines[0]]
    for line, after in zip(lines[1:], lines[2:]):
        if (line.startswith("#") or re.match(r"(?:[-*+] |[0-9]+[.)] )?(?:\*\*|__)", line) or line and re.fullmatch(r"=+|-{2,}", after) or line.isupper()
                or 0 < len(line) <= 120 and line[-1] not in ".!?;,|" or re.match(rf"(?i)\W*(?:urgent: for the\b|{FOR_ONLY}\W*$)", line)):
            found.append(line)
    return "\n".join(re.sub(r"^[\W0-9]+", "", unicodedata.normalize("NFKC", x).replace("_", " ")) for x in found)


def unknown_markup(draft: dict) -> bool:
    """HTML, entities, the headings of other formats and invisible characters: the tool does not read them, so a heading could hide there."""
    text = f"{draft.get('title') or ''}\n{draft['content']}"
    return bool(re.search(r"<[A-Za-z/!?]|&(?:#\w+|[A-Za-z]\w*);|^[ \t>]*(?:=+[ \t]*[^\s=]|\\[A-Za-z])", text, re.M)) or any(unicodedata.category(c) in ("Cc", "Cf") and c not in "\n\r\t" for c in text)


def check_kind(kind: str, draft: dict) -> str:
    """The carrier says what it is. If any heading disagrees, the draft is refused and nothing of it is shown."""
    heads = headings(draft)
    other = [k for k, says in SAYS.items() if k != kind and says.search(heads)]
    if kind == "review" and not re.search(r"\breview\b|\b(?:PASS|FAIL|HOLD|CANNOT VERIFY)\b", "\n".join(heads.split("\n")[:2]), re.I):
        other.append("not a review")
    if other:
        stop(f"the carrier says {kind}, but the draft looks {' and '.join(other)}; a person must look at it now, and it stays private")
    if kind != "urgent" and unknown_markup(draft):  # a warning with markup still alerts, without its text
        stop("the draft has markup or hidden characters that the tool does not read; a person must check its headings now, and it stays private until the agent saves it as plain Markdown")
    return heads


def private_folder(out: Path) -> None:
    """Make the folder for this account only, or make sure that it already is."""
    if not out.exists():
        out.mkdir(mode=0o700)
    s = out.lstat()
    extra = sys.platform == "darwin" and len(subprocess.run(["/bin/ls", "-lde", str(out)], capture_output=True, text=True, check=True).stdout.splitlines()) != 1
    if not stat.S_ISDIR(s.st_mode) or s.st_uid != os.geteuid() or s.st_mode & 0o077 or extra:
        stop("--out must be a folder that only the carrier's account can open; use a new one")


def lock(out: Path):
    """One run at a time: what a run reads is still true when it writes. The system lets go when the run ends."""
    handle = os.open(out / ".lock", os.O_RDWR | os.O_CREAT | os.O_NOFOLLOW, 0o600)
    for _ in range(50):
        try:
            fcntl.flock(handle, fcntl.LOCK_EX | fcntl.LOCK_NB)
            return handle
        except BlockingIOError:
            time.sleep(0.1)
    stop("another run is using this folder; run it again now")


def people_in(refs) -> set:
    return {p for p in refs if p.startswith("person:")}


def save(path: Path, record: dict) -> None:
    now = datetime.datetime.now(datetime.timezone.utc).strftime("%Y-%m-%dT%H:%M:%SZ")
    with open(os.open(path, os.O_WRONLY | os.O_CREAT | os.O_EXCL, 0o600), "w", encoding="utf-8") as f:
        json.dump({**record, "prepared_at": now}, f, indent=1)


def alerts(earlier: list) -> int:
    return sum(r["kind"] in ("urgent", "private") for r in earlier)


def concerned(config: dict, said: list, to: list) -> list:
    return [] if said == ["nobody"] else to if said == ["unsure"] else [d if d == "outsider" else who(config, d) for d in said]


def named(config: dict, said: list) -> list:
    """The people and agents named in one --about or --hold. `unsure` names nobody."""
    return sorted({*concerned(config, said, [])} - {"outsider"})


def hold(config: dict, a, earlier: list) -> None:
    """Record who must not get the work or the review of this item, and who decides on a release."""
    holds = sorted((r for r in earlier if r["kind"] == "hold"), key=lambda r: r["number"])
    decider = who(config, a.decider) if a.decider else holds[-1]["decider"] if holds else None
    people = {p for r in earlier for p in r["about"]} | {*concerned(config, a.hold, [])}
    if not decider and (a.hold == ["unsure"] or people_in(people)):
        stop("this item may concern a person, so name who decides: add --decider with the duty of an independent person. Only they get the work and the review")
    if decider and (decider in people or decider.startswith("agent:")):
        stop("the decider must be a person whom the matter does not concern; name another with --decider")
    number = len(holds) + 1
    save(a.out / f"{a.item}.hold.{number}.json", {"item": a.item, "kind": "hold", "number": number, "about": sorted(people), "about_said": a.hold, "named": named(config, a.hold),
                                                  "decider": decider, "seen": alerts(earlier), "to": [], "draft": None, "draft_sha256": None})
    print(f"HOLD FROM {', '.join(sorted(people - {'outsider'})) or 'nobody'}")
    if decider:
        print(f"ONLY {decider} gets the work and the review, and decides what is released")
    late = {p for r in earlier if r["kind"] in ("review", "work") for p in r["to"]} & people
    if late:
        print(f"ALREADY HAS THE WORK OR REVIEW {', '.join(sorted(late))}: a person must deal with this now")


def prepare(draft: dict, config: dict, a, earlier: list) -> tuple[dict, int]:
    content, name, kind = draft["content"], draft["id"], a.kind
    if not re.fullmatch(r"D-[0-9]+", name):
        stop("the draft's ID must be D- and a number")
    if sha(content) != draft["sha256"]:
        stop("the draft does not match its SHA-256")
    heads = check_kind(kind, draft)
    same = [r for r in earlier if (r["draft"], r["draft_sha256"]) == (name, draft["sha256"])]
    if same and (kind == "private" or any(r["kind"] != kind for r in same)):
        stop("this draft was already prepared; its record is kept as it was")
    had = {p for r in same for p in r["to"]}
    to = list(dict.fromkeys(who(config, d) for d in a.to))
    about, only, last = {*concerned(config, a.about, to)}, None, None
    deputy = who(config, a.deputy) if a.deputy else None
    if kind != "review" and any(p.startswith("agent:") for p in [*to, deputy or ""]):
        stop("only a review may go to an agent")
    if a.released_by and kind not in ("review", "work"):
        stop("--released-by is for the work and the review")
    if kind == "urgent":
        if not deputy or to == [deputy]:
            stop("an urgent warning needs a deputy who is another person")
        about |= {p for r in same if r["about_said"] != ["unsure"] for p in r["about"]}
        m = URGENT.fullmatch(content)
        facts = [x for x in m.groups() if x] if m else []
        if not facts or re.search(r"://|@", "\n".join(facts)):  # a web or mail address has no place in a warning
            text = CANNOT_TRAVEL
        else:
            text = "\n".join(f"{label}: {fact}" for label, fact in zip(LABELS, facts))
        content = f"{NOTE}\nDraft {name}\n{text}\n"
    elif kind == "private":
        heading = {d.lower().strip().replace(" ", "-") for d in re.findall(FOR_ONLY, heads, re.I)}
        if len(a.to) != 1 or not heading <= {*a.to} or a.about == ["nobody"]:
            stop("a private note goes to one duty, the one in its heading, and --about says who it is about")
    else:
        if a.private_notes != sum(r["kind"] == "private" for r in earlier):
            stop("--private-notes must match the private notes already prepared for this item; prepare those first")
        last = max((r for r in earlier if r["kind"] == "hold"), key=lambda r: r["number"], default=None)
        if not last or last["seen"] != alerts(earlier):
            stop("first record who must not get the work and the review of this item: --hold with their duties and --decider with an independent person's duty, or --hold nobody, "
                 "with the same --config, --out and --item. After each later warning or private note, do it again")
        if a.about == ["unsure"] and last["decider"]:
            about = set()  # only the decider gets it, whoever it is about
        if not people_in(about) <= {*last["about"]}:
            stop("--about names somebody whom the last --hold does not; record --hold again with them and a --decider")
        only = last["decider"]
        if a.released_by:
            if who(config, a.released_by) != only or only not in had:
                stop("only the --decider of the last --hold can release a draft, and only one that this person already has. "
                     "If none is named yet, use --hold nobody --decider DUTY, then prepare the draft for that person")
            barred = {p for names in (named(config, a.about), *(r["named"] for r in earlier)) for p in names if not p.startswith("agent:")}
            if barred & {*to}:
                stop("a release cannot reach a person whom the matter concerns, under any of their duties; the decider deals with them directly")
            about, only = set(), None
        else:
            about |= {p for r in earlier for p in r["about"]}
    gets = [p for p in to if p not in about and only in (None, p)]
    if {deputy} & (about | had | {*to}):
        deputy = None
    if kind == "urgent" and not gets and deputy:
        gets, deputy = [deputy], None
    if not gets:
        stop(f"on this item, only {only} gets the work and the review until they release it" if only else
             "everyone named is someone this is about; name another duty, such as the one that got the private note")
    if not {*gets} - had:
        stop("everyone who may get this draft already has it; its record is kept as it was")
    return {"kind": kind, "to": [p for p in gets if p not in had], "already_had": sorted(had), "deputy": deputy, "about": sorted(about),
            "about_said": a.about, "named": named(config, a.about), "released_by": a.released_by, "hold": last["number"] if last else None, "held_from": [p for p in to if p not in gets and p not in had], "text": content}, len(same) + 1


class Once(argparse.Action):
    """An option with one answer. argparse would keep the last of two without a word."""

    def __call__(self, parser, namespace, value, option=None):
        if getattr(namespace, self.dest) is not None:
            stop(f"{option} is given more than once")
        setattr(namespace, self.dest, value)


def main() -> int:
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    for f in ("--config", "--out"):
        ap.add_argument(f, required=True, type=Path, action=Once)
    ap.add_argument("--draft", type=Path, action=Once)
    ap.add_argument("--hold", nargs="+", action="extend")
    ap.add_argument("--decider", action=Once)
    ap.add_argument("--released-by", action=Once)
    ap.add_argument("--item", required=True, action=Once)
    ap.add_argument("--kind", choices=("urgent", "private", "review", "work"), action=Once)
    ap.add_argument("--to", nargs="+", action="extend")
    ap.add_argument("--about", nargs="+", action="extend")
    ap.add_argument("--deputy", action=Once)
    ap.add_argument("--private-notes", type=int, action=Once)
    a = ap.parse_args()
    if sum(bool(x) for x in (a.draft, a.kind, a.to, a.about)) != (0 if a.hold else 4) or a.decider and not a.hold:
        stop("give --hold, with or without --decider, or all of --draft, --kind, --to and --about")
    if not re.fullmatch(r"[A-Za-z0-9-]{1,80}", a.item):
        stop("the item's ID must be letters, numbers and hyphens")
    try:
        private_folder(a.out)
        lock(a.out)
        config = read(a.config)
        earlier = [r for r in (read(f) for f in a.out.glob("*.json")) if r["item"] == a.item]
        if a.hold:
            hold(config, a, earlier)
            return 0
        draft = read(a.draft)
        got, copy = prepare(draft, config, a, earlier)
        save(a.out / f"{a.item}.{draft['id']}.{draft['sha256'][:12]}.{copy}.json",
             {"item": a.item, **got, "sha256": sha(got["text"]), "draft": draft["id"], "draft_sha256": draft["sha256"]})
    except FileExistsError:
        stop("another run saved a record at the same moment; run it again")
    except (OSError, ValueError, KeyError, TypeError, AttributeError, subprocess.CalledProcessError) as e:
        stop(f"cannot use the files: {type(e).__name__}")
    print(f"TO {', '.join(got['to'])}")
    if got["kind"] == "urgent":
        print(f"IF NOBODY CONFIRMS {got['deputy'] or 'there is no other person: stay with it until somebody confirms'}")
    if CANNOT_TRAVEL in got["text"]:
        print("A PERSON MUST now read the draft and give them only the safety facts they need")
    if got["already_had"]:
        print(f"ALREADY HAS IT {', '.join(got['already_had'])}")
    if got["held_from"]:
        print(f"HELD FROM {', '.join(got['held_from'])}: do not tell them that it was held")
    print(f"\n{got['text']}")
    return 0


if __name__ == "__main__":
    sys.exit(main())
