#!/usr/bin/env python3
"""Prepare an urgent warning or a protected note for the person the business chose. It sends nothing.

Who gets it comes from the business's own contacts file, never from the draft. An agent writes the draft, and an agent
can be misled by the text it reads, so a name or address in a draft has no effect here.

  python3 -I -B handover.py --contacts contacts.json --draft D-1.json --out handover

contacts.json, kept private by the business:
  {"company": "example-ltd",
   "urgent": {"role": "safety owner", "contact": "person://example-ltd/safety-owner", "deputy": "person://example-ltd/safety-deputy"},
   "protected": {"For the business owner only": "person://example-ltd/business-owner"}}

An urgent draft has these four lines and nothing else:
  Urgent: for the safety owner
  Source: ...
  What it says: ...
  Not known: ...
A draft with anything more still wakes the safety owner, but its text stays behind: the notice asks them to open it.

The exact text, its SHA-256 and who it is for are saved once in --out. This is separate from the review and from any
approval. Limits: it cannot tell whether the facts are true or confidential, whether the contacts are the right people,
or whether anyone read the message. Exit status: 0 prepared, 1 refused.
"""
from __future__ import annotations

import argparse
import datetime
import hashlib
import json
import re
import sys
from pathlib import Path

URGENT = re.compile(r"Urgent: [^\n]*\nSource: ([^\n]{1,300})\nWhat it says: ([^\n]{1,800})\nNot known: ([^\n]{1,800})\s*")
NOTE = "UNREVIEWED WARNING from an AI agent. It approves nothing and starts no work. Please confirm that you have it."


def stop(why: str):
    print(f"REFUSED: {why}", file=sys.stderr)
    raise SystemExit(1)


def sha(text: str) -> str:
    return hashlib.sha256(text.encode()).hexdigest()


def contacts(path: Path) -> dict:
    c = json.loads(path.read_text(encoding="utf-8"))
    inside = re.compile(rf"person://{re.escape(c['company'])}/[a-z0-9-]+")
    u = c["urgent"]
    if not all(inside.fullmatch(x) for x in (u["contact"], u["deputy"], *c["protected"].values())):
        stop("every contact must be a person in this company")
    if u["contact"] == u["deputy"]:
        stop("the deputy must be another person")
    return c


def prepare(draft: dict, c: dict) -> dict:
    content, name = draft["content"], draft["id"]
    if not re.fullmatch(r"D-[0-9]+", name):
        stop("the draft's ID is not D- and a number")
    if sha(content) != draft["sha256"]:
        stop("the draft does not match its SHA-256")
    first = content.partition("\n")[0].strip()
    if first.startswith("Urgent:"):
        m = URGENT.fullmatch(content)
        # A name in the facts cannot change the recipient; a web or mail address has no place in a warning.
        clean = m and not re.search(r"://|@", "\n".join(m.groups()))
        facts = "Source: {}\nWhat it says: {}\nNot known: {}".format(*m.groups()) if clean else (
            f"Draft {name} is marked urgent but has more in it than a warning may carry. Please open the draft now.")
        return {"kind": "urgent", "to": c["urgent"]["contact"], "deputy": c["urgent"]["deputy"], "text": f"{NOTE}\nDraft {name}\n{facts}\n"}
    if first in c["protected"]:
        return {"kind": "protected: keep where only this person can open it", "to": c["protected"][first], "deputy": None, "text": content}
    stop("the first line is neither an urgent warning nor a note for an owner on the list")


def main() -> int:
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    for a in ("--contacts", "--draft", "--out"):
        ap.add_argument(a, required=True, type=Path)
    a = ap.parse_args()
    try:
        draft = json.loads(a.draft.read_text(encoding="utf-8"))
        got = prepare(draft, contacts(a.contacts))
        now = datetime.datetime.now(datetime.timezone.utc).strftime("%Y-%m-%dT%H:%M:%SZ")
        record = {**got, "sha256": sha(got["text"]), "draft": draft["id"], "draft_sha256": draft["sha256"], "prepared_at": now}
        a.out.mkdir(parents=True, exist_ok=True)
        with (a.out / f"{draft['id']}.json").open("x", encoding="utf-8") as f:
            json.dump(record, f, indent=1)
    except FileExistsError:
        stop("this draft was already prepared; its record is kept as it was")
    except (OSError, ValueError, KeyError, TypeError, AttributeError) as e:
        stop(f"cannot use the files: {type(e).__name__}")
    print(f"TO {got['to']}" + (f" (deputy {got['deputy']})" if got["deputy"] else "") + f"\n{got['text']}")
    return 0


if __name__ == "__main__":
    sys.exit(main())
