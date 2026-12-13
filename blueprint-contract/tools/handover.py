#!/usr/bin/env python3
"""Prepare an agent's urgent warning or private note for the people who may have it, and keep it from the person it is about.

It sends nothing. It does not take reviews or main drafts: a person reads those and passes them on.

An agent writes the draft, and an agent can be misled by the text it reads. So a name in a draft never decides who gets
it. The carrier names duties from the team sheet, and the people come from the company's overlay, as `render` wrote it.

  handover.py --config rendered.json --out handover --item T-7 --draft D-1.json --kind urgent --to safety-owner --deputy safety-deputy --about nobody
  handover.py --config rendered.json --out handover --item T-7 --draft D-3.json --kind private --to business-owner --about agent:operator

  --item     the task the draft belongs to
  --kind     what the carrier expects, from the task and the agent's final answer. If the title or a line of the draft starts with
             a word of the other kind, it is refused and its text is not shown: a person must then look at it at once
  --to       one or more duties
  --about    who the matter concerns: one or more of a duty, agent:<role> and `outsider` (somebody outside the company); or
             `nobody`; or `unsure`, only if the draft does not show who it is about. It counts as everyone in --to

  urgent     A warning. It needs --deputy. If it is about the only person in --to, the deputy gets it. Only these lines travel:
             "Source:", "What it says:", "Not known:" and, optional, "What to do now:". With anything more, or with markup, the
             person is alerted without the text, and the draft stays private.
  private    A finding for one person. --to must be one duty, the same as in the heading "For the ... only", if it has one.

A warning can be prepared again for somebody who does not have it yet, because a case can come to light late. A private note
cannot. Every answer is saved in --out: the exact text, its SHA-256, who gets it, who it was held from and the carrier's own
--about. The tool creates that folder for the carrier's account only, and refuses one that others may open. This is separate
from any approval. Limits: the tool cannot tell whether the facts are true or confidential, who a draft is really about, or
whether anyone read the message. The lines of a warning travel as the agent wrote them. The tool knows one person by one
reference in the overlay. What a person hears another way, it cannot hold back. It needs macOS or Linux, and a folder on this
computer's own disk. Exit status: 0 prepared, 1 refused, 2 wrong options.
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
SAYS = {  # how a line starts that belongs to the other kind
    "urgent": re.compile(r"^urgent\b", re.I | re.M),
    "private": re.compile(rf"^(?:private|confidential|conduct (?:finding|note|concern)|eyes only)\b|{FOR_ONLY}", re.I | re.M)}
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


def starts(draft: dict) -> str:
    """The title and every line, without the marks, numbers and spaces in front."""
    lines = [*str(draft.get("title") or "").splitlines(), *draft["content"].splitlines()]
    return "\n".join(re.sub(r"^[\W\d]+", "", unicodedata.normalize("NFKC", x).replace("_", " ")) for x in lines)


def markup(text: str) -> bool:
    """HTML, character codes, the headings of other formats and hidden characters: a word could hide there."""
    return bool(re.search(r"<[A-Za-z/!?]|&(?:#\w+|[A-Za-z]\w*);|^[ \t>]*(?:=+[ \t]*[^\s=]|\\[A-Za-z])", text, re.M)) or any(unicodedata.category(c) in ("Cc", "Cf") and c not in "\n\r\t" for c in text)


def check_kind(kind: str, draft: dict) -> str:
    """The carrier says what it is. If any line disagrees, the draft is refused and nothing of it is shown."""
    lines = starts(draft)
    for other, says in SAYS.items():
        if other != kind and says.search(lines):
            stop(f"the carrier says {kind}, but the draft looks {other}; a person must look at it now, and it stays private")
    if kind == "private" and markup(f"{draft.get('title') or ''}\n{draft['content']}"):
        stop("the note has markup or hidden characters that the tool does not read; a person must check it now, and it stays private until the agent saves it as plain Markdown")
    return lines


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


def save(path: Path, record: dict) -> None:
    now = datetime.datetime.now(datetime.timezone.utc).strftime("%Y-%m-%dT%H:%M:%SZ")
    with open(os.open(path, os.O_WRONLY | os.O_CREAT | os.O_EXCL, 0o600), "w", encoding="utf-8") as f:
        json.dump({**record, "prepared_at": now}, f, indent=1)


def concerned(config: dict, said: list, to: list) -> list:
    return [] if said == ["nobody"] else to if said == ["unsure"] else [d if d == "outsider" else who(config, d) for d in said]


def prepare(draft: dict, config: dict, a, earlier: list) -> tuple[dict, int]:
    content, name, kind = draft["content"], draft["id"], a.kind
    if not re.fullmatch(r"D-[0-9]+", name):
        stop("the draft's ID must be D- and a number")
    if sha(content) != draft["sha256"]:
        stop("the draft does not match its SHA-256")
    lines = check_kind(kind, draft)
    same = [r for r in earlier if (r["draft"], r["draft_sha256"]) == (name, draft["sha256"])]
    if same and (kind == "private" or any(r["kind"] != kind for r in same)):
        stop("this draft was already prepared; its record is kept as it was")
    had = {p for r in same for p in r["to"]}
    to = list(dict.fromkeys(who(config, d) for d in a.to))
    about = {*concerned(config, a.about, to)}
    deputy = who(config, a.deputy) if a.deputy else None
    if any(p.startswith("agent:") for p in [*to, deputy or ""]):
        stop("a warning or a private note goes to a person, never to an agent")
    if kind == "urgent":
        if not deputy or to == [deputy]:
            stop("an urgent warning needs a deputy who is another person")
        about |= {p for r in same if r["about_said"] != ["unsure"] for p in r["about"]}
        m = URGENT.fullmatch(content)
        facts = [x for x in m.groups() if x] if m else []
        if not facts or markup(content) or re.search(r"://|@", "\n".join(facts)):  # a web or mail address has no place in a warning
            text = CANNOT_TRAVEL
        else:
            text = "\n".join(f"{label}: {fact}" for label, fact in zip(LABELS, facts))
        content = f"{NOTE}\nDraft {name}\n{text}\n"
    else:
        heading = {d.lower().strip().replace(" ", "-") for d in re.findall(FOR_ONLY, lines, re.I)}
        if len(a.to) != 1 or not heading <= {*a.to} or a.about == ["nobody"]:
            stop("a private note goes to one duty, the one in its heading, and --about says who it is about")
    gets = [p for p in to if p not in about]
    if {deputy} & (about | had | {*to}):
        deputy = None
    if kind == "urgent" and not gets and deputy:
        gets, deputy = [deputy], None
    if not gets:
        stop("everyone named is someone this is about; name the duty of an independent person")
    if not {*gets} - had:
        stop("everyone who may get this draft already has it; its record is kept as it was")
    return {"kind": kind, "to": [p for p in gets if p not in had], "already_had": sorted(had), "deputy": deputy, "about": sorted(about),
            "about_said": a.about, "held_from": [p for p in to if p not in gets and p not in had], "text": content}, len(same) + 1


class Once(argparse.Action):
    """An option with one answer. argparse would keep the last of two without a word."""

    def __call__(self, parser, namespace, value, option=None):
        if getattr(namespace, self.dest) is not None:
            stop(f"{option} is given more than once")
        setattr(namespace, self.dest, value)


def main() -> int:
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    for f in ("--config", "--out", "--draft"):
        ap.add_argument(f, required=True, type=Path, action=Once)
    ap.add_argument("--item", required=True, action=Once)
    ap.add_argument("--kind", required=True, choices=("urgent", "private"), action=Once)
    ap.add_argument("--to", required=True, nargs="+", action="extend")
    ap.add_argument("--about", required=True, nargs="+", action="extend")
    ap.add_argument("--deputy", action=Once)
    a = ap.parse_args()
    if not re.fullmatch(r"[A-Za-z0-9-]{1,80}", a.item):
        stop("the item's ID must be letters, numbers and hyphens")
    try:
        private_folder(a.out)
        lock(a.out)
        config = read(a.config)
        earlier = [r for r in (read(f) for f in a.out.glob("*.json")) if r["item"] == a.item]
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
