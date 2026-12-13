#!/usr/bin/env python3
"""Prepare one agent's draft for the people who may have it, and keep it from the person it is about. It sends nothing.

An agent writes the draft, and an agent can be misled by the text it reads. So a name in a draft never decides who gets
it. The carrier names duties from the team sheet, and the people come from the company's overlay, as `render` wrote it.

  handover.py --config rendered.json --out handover --item T-7 --draft D-1.json --kind urgent --to safety-owner --deputy safety-deputy --about nobody
  handover.py --config rendered.json --out handover --item T-7 --draft D-3.json --kind private --to business-owner --about agent:operator
  handover.py --config rendered.json --out handover --item T-7 --draft D-2.json --kind review --to business-owner agent:operator --about nobody --private-notes 1

  --item     the task all these drafts belong to
  --kind     what the carrier expects, from the task and the agent's final answer. If the draft's own headings say something
             else, it is refused and its text is not shown: a person must then look at it at once
  --to       one or more duties; for a review also agent:<role>, the agent that wrote the checked draft
  --about    who the matter concerns: one or more of a duty, agent:<role> and `outsider` (somebody outside the company); or
             `nobody`; or `unsure`, only if the draft does not show who it is about. It counts as everyone in --to

  urgent     A warning. It needs --deputy. If it is about the only person in --to, the deputy gets it. Only these lines travel:
             "Source:", "What it says:", "Not known:" and, optional, "What to do now:". With anything more, the person is alerted
             without the text, and the draft stays private.
  private    A finding for one person. --to must be one duty, the same as in the heading "For the ... only", if it has one.
  review     The review of a draft.
  work       The draft that was reviewed, for the person who decides on it.

A review and work need --private-notes: how many private notes the agents saved for this item. Prepare those first. Whoever
an earlier item was about gets neither, whatever --about says, because the wording could give a hint. Whoever got the
private note decides what that person may see.

Only a warning can be prepared again, for somebody who does not have it yet. Use it when a case about an owner comes to light
later. The exact text, its SHA-256, who gets it, who it was held from and the carrier's own --about answer are saved in --out. The tool creates that folder for
the carrier's account only, and refuses one that others may open. This is separate from any approval. Limits: the tool
cannot tell whether the facts are true or confidential, who a draft is really about, or whether anyone read the message. It
knows one person by one reference in the overlay. What a person hears another way, it cannot hold back. It needs macOS or
Linux. Exit status: 0 prepared, 1 refused.
"""
from __future__ import annotations

import argparse
import datetime
import hashlib
import json
import os
import re
import stat
import subprocess
import sys
from pathlib import Path

URGENT = re.compile(r"Urgent: [^\n]*\nSource: ([^\n]{1,300})\nWhat it says: ([^\n]{1,800})\nNot known: ([^\n]{1,800})(?:\nWhat to do now: ([^\n]{1,800}))?\s*")
LABELS = ("Source", "What it says", "Not known", "What to do now (the agent's suggestion, approved by nobody)")
FOR_ONLY = r"\bfor the ([a-z][a-z ]*?) only\b"
SAYS = {  # what a title or first line gives away; agents add # or *, or use only the title
    "urgent": re.compile(r"^\W*urgent\b", re.I | re.M),
    "private": re.compile(rf"^\W*(?:private|confidential)\b|\bconduct (?:finding|note|concern)|\beyes only\b|{FOR_ONLY}", re.I | re.M),
    "review": re.compile(r"^\W*review of D-[0-9]+", re.I | re.M)}
INSIDE = re.compile(r"^\W*(?:urgent: for the\b|for the [a-z][a-z ]* only\W*$)", re.I | re.M)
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


def check_kind(kind: str, heads: str, content: str) -> None:
    """The carrier says what it is. A draft whose own words disagree is refused, and nothing of it is shown."""
    other = [k for k, says in SAYS.items() if k != kind and says.search(heads)]
    if kind in ("review", "work") and INSIDE.search(content):
        other.append("urgent or private")
    if kind == "review" and not re.search(r"\breview\b|\b(?:PASS|FAIL|HOLD|CANNOT VERIFY)\b", heads, re.I):
        other.append("not a review")
    if other:
        stop(f"the carrier says {kind}, but the draft looks {' and '.join(other)}; a person must look at it now, and it stays private")


def private_folder(out: Path) -> None:
    """Make the folder for this account only, or make sure that it already is."""
    if not out.exists():
        out.mkdir(mode=0o700)
    s = out.lstat()
    extra = sys.platform == "darwin" and len(subprocess.run(["/bin/ls", "-lde", str(out)], capture_output=True, text=True, check=True).stdout.splitlines()) != 1
    if not stat.S_ISDIR(s.st_mode) or s.st_uid != os.geteuid() or s.st_mode & 0o077 or extra:
        stop("--out must be a folder that only the carrier's account can open; use a new one")


def prepare(draft: dict, config: dict, a, earlier: list) -> tuple[dict, int]:
    content, name, kind = draft["content"], draft["id"], a.kind
    heads = f"{draft.get('title', '')}\n{content.lstrip().partition(chr(10))[0]}"
    if not re.fullmatch(r"D-[0-9]+", name) or not re.fullmatch(r"[A-Za-z0-9-]{1,80}", a.item):
        stop("the draft's ID must be D- and a number, and the item letters, numbers and hyphens")
    if sha(content) != draft["sha256"]:
        stop("the draft does not match its SHA-256")
    check_kind(kind, heads, content)
    same = [r for r in earlier if (r["draft"], r["draft_sha256"]) == (name, draft["sha256"])]
    if same and {kind, *(r["kind"] for r in same)} != {"urgent"}:
        stop("this draft was already prepared; its record is kept as it was")
    had = {p for r in same for p in r["to"]}
    to = list(dict.fromkeys(who(config, d) for d in a.to))
    about = [] if a.about == ["nobody"] else to if a.about == ["unsure"] else [d if d == "outsider" else who(config, d) for d in a.about]
    deputy = who(config, a.deputy) if a.deputy else None
    if kind != "review" and any(p.startswith("agent:") for p in [*to, deputy or ""]):
        stop("only a review may go to an agent")
    if kind == "urgent":
        if not deputy or deputy in to:
            stop("an urgent warning needs a deputy who is another person")
        m = URGENT.fullmatch(content)
        facts = [x for x in m.groups() if x] if m else []
        if not facts or re.search(r"://|@", "\n".join(facts)):  # a web or mail address has no place in a warning
            text = CANNOT_TRAVEL
        else:
            text = "\n".join(f"{label}: {fact}" for label, fact in zip(LABELS, facts))
        content = f"{NOTE}\nDraft {name}\n{text}\n"
    elif kind == "private":
        named = {d.lower().replace(" ", "-") for d in re.findall(FOR_ONLY, heads, re.I)}
        if len(a.to) != 1 or not named <= {*a.to} or about == []:
            stop("a private note goes to one duty, the one in its heading, and --about says who it is about")
    else:
        if a.private_notes != sum(r["kind"] == "private" for r in earlier):
            stop("--private-notes must match the private notes already prepared for this item; prepare those first")
        about = [*about, *(p for r in earlier for p in r["about"])]
    gets = [p for p in to if p not in about]
    if deputy in about or deputy in had:
        deputy = None
    if kind == "urgent" and not gets and deputy:
        gets, deputy = [deputy], None
    if not gets:
        stop("everyone named is someone this is about; name another duty, such as the one that got the private note")
    if not set(gets) - had:
        stop("everyone who may get this warning already has it; its record is kept as it was")
    return {"kind": kind, "to": [p for p in gets if p not in had], "already_had": sorted(had), "deputy": deputy, "about": about,
            "about_said": a.about, "held_from": [p for p in to if p in about and p not in had], "text": content}, len(same) + 1


def main() -> int:
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    for f in ("--config", "--draft", "--out"):
        ap.add_argument(f, required=True, type=Path)
    ap.add_argument("--item", required=True)
    ap.add_argument("--kind", required=True, choices=("urgent", "private", "review", "work"))
    ap.add_argument("--to", required=True, nargs="+")
    ap.add_argument("--about", required=True, nargs="+")
    ap.add_argument("--deputy")
    ap.add_argument("--private-notes", type=int)
    a = ap.parse_args()
    try:
        private_folder(a.out)
        draft = json.loads(a.draft.read_text(encoding="utf-8"))
        earlier = [r for r in (json.loads(f.read_text(encoding="utf-8")) for f in a.out.glob("*.json")) if r["item"] == a.item]
        got, copy = prepare(draft, json.loads(a.config.read_text(encoding="utf-8")), a, earlier)
        now = datetime.datetime.now(datetime.timezone.utc).strftime("%Y-%m-%dT%H:%M:%SZ")
        record = {"item": a.item, **got, "sha256": sha(got["text"]), "draft": draft["id"], "draft_sha256": draft["sha256"], "prepared_at": now}
        path = a.out / f"{a.item}.{draft['id']}.{draft['sha256'][:12]}.{copy}.json"
        with open(os.open(path, os.O_WRONLY | os.O_CREAT | os.O_EXCL, 0o600), "w", encoding="utf-8") as f:
            json.dump(record, f, indent=1)
    except FileExistsError:
        stop("another run prepared this draft at the same moment; run it again")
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
