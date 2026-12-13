#!/usr/bin/env python3
"""Prepare one agent's draft for the people who may have it, and keep it from the person it is about. It sends nothing.

An agent writes the draft, and an agent can be misled by the text it reads. So a name in a draft never decides who gets
it. The carrier names duties from the team sheet, and the people come from the company's overlay, as `render` wrote it.

  handover.py --config rendered.json --out handover --item T-7 --draft D-1.json --to safety-owner --deputy safety-deputy --about nobody
  handover.py --config rendered.json --out handover --item T-7 --draft D-3.json --to business-owner --about agent:operator
  handover.py --config rendered.json --out handover --item T-7 --draft D-2.json --to business-owner agent:operator --about nobody --private-notes 1

  --item     the task all these drafts belong to
  --to       one or more duties; for a review also agent:<role>, the agent that wrote the checked draft
  --about    who the matter concerns: one or more of a duty, agent:<role> and `outsider` (somebody outside the company); or
             `nobody`; or `unsure`, which counts as everyone in --to

Three kinds of draft, known by the title or first line:
  Urgent: ...                  An urgent warning. It needs --deputy. If it is about the only person in --to, the deputy gets it.
                               Only these lines travel: "Source:", "What it says:", "Not known:" and, optional, "What to do now:".
                               With anything more, the notice asks the person to open the draft, and its text stays behind.
  For the business owner only  A private note. --to must be that one duty.
  Anything else                A review. Needs --private-notes: how many private notes the reviewer saved for this item. Prepare
                               those first. Whoever an earlier item was about does not get the review, whatever --about says,
                               because its wording could give a hint. The owner decides later what that person may see.

The exact text, its SHA-256, who gets it and who it was held from are saved once in --out, which only the carrier may
read. This is separate from any approval. Limits: the tool cannot tell whether the facts are true or confidential, who a
draft is really about, or whether anyone read the message. It knows one person by one reference in the overlay. What a
person hears another way, it cannot hold back. Exit status: 0 prepared, 1 refused.
"""
from __future__ import annotations

import argparse
import datetime
import hashlib
import json
import re
import sys
from pathlib import Path

URGENT = re.compile(r"Urgent: [^\n]*\nSource: ([^\n]{1,300})\nWhat it says: ([^\n]{1,800})\nNot known: ([^\n]{1,800})(?:\nWhat to do now: ([^\n]{1,800}))?\s*")
LABELS = ("Source", "What it says", "Not known", "What to do now (the agent's suggestion, approved by nobody)")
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


def prepare(draft: dict, config: dict, a, earlier: list) -> dict:
    content, name = draft["content"], draft["id"]
    heads = f"{draft.get('title', '')}\n{content.lstrip().partition(chr(10))[0]}"  # agents add # or *, or use only the title
    if not re.fullmatch(r"D-[0-9]+", name) or not re.fullmatch(r"[A-Za-z0-9-]{1,80}", a.item):
        stop("the draft's ID must be D- and a number, and the item letters, numbers and hyphens")
    if sha(content) != draft["sha256"]:
        stop("the draft does not match its SHA-256")
    to = list(dict.fromkeys(who(config, d) for d in a.to))
    about = [] if a.about == ["nobody"] else to if a.about == ["unsure"] else [d if d == "outsider" else who(config, d) for d in a.about]
    deputy = who(config, a.deputy) if a.deputy else None
    private = re.search(r"\bfor the ([a-z][a-z ]*) only\b", heads, re.I)
    kind = "urgent" if re.search(r"^\W*urgent\b", heads, re.I | re.M) else "private" if private else "review"
    if kind != "review" and any(p.startswith("agent:") for p in [*to, deputy or ""]):
        stop("only a review may go to an agent")
    if kind == "urgent":
        if not deputy or deputy in to:
            stop("an urgent warning needs a deputy who is another person")
        m = URGENT.fullmatch(content)
        facts = [x for x in m.groups() if x] if m else []
        if not facts or re.search(r"://|@", "\n".join(facts)):  # a web or mail address has no place in a warning
            text = f"Draft {name} is marked urgent but has more in it than a warning may carry. Please open the draft now."
        else:
            text = "\n".join(f"{label}: {fact}" for label, fact in zip(LABELS, facts))
        content = f"{NOTE}\nDraft {name}\n{text}\n"
    elif kind == "private":
        if a.to != [private.group(1).lower().replace(" ", "-")] or about == []:
            stop("a private note goes to the one duty in its heading, and --about says who it is about")
    else:
        if a.private_notes != sum(r["kind"] == "private" for r in earlier):
            stop("--private-notes must match the private notes already prepared for this item; prepare those first")
        about = [*about, *(p for r in earlier for p in r["about"])]
    gets = [p for p in to if p not in about]
    if deputy in about:
        deputy = None
    if kind == "urgent" and not gets and deputy:
        gets, deputy = [deputy], None
    if not gets:
        stop("everyone named is someone this is about; name another duty, such as the one that got the private note")
    return {"kind": kind, "to": gets, "deputy": deputy, "about": about, "held_from": [p for p in to if p not in gets], "text": content}


def main() -> int:
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    for f in ("--config", "--draft", "--out"):
        ap.add_argument(f, required=True, type=Path)
    ap.add_argument("--item", required=True)
    ap.add_argument("--to", required=True, nargs="+")
    ap.add_argument("--about", required=True, nargs="+")
    ap.add_argument("--deputy")
    ap.add_argument("--private-notes", type=int)
    a = ap.parse_args()
    try:
        draft = json.loads(a.draft.read_text(encoding="utf-8"))
        earlier = [r for r in (json.loads(f.read_text(encoding="utf-8")) for f in a.out.glob("*.json")) if r["item"] == a.item]
        got = prepare(draft, json.loads(a.config.read_text(encoding="utf-8")), a, earlier)
        now = datetime.datetime.now(datetime.timezone.utc).strftime("%Y-%m-%dT%H:%M:%SZ")
        record = {"item": a.item, **got, "sha256": sha(got["text"]), "draft": draft["id"], "draft_sha256": draft["sha256"], "prepared_at": now}
        a.out.mkdir(parents=True, exist_ok=True)
        with (a.out / f"{a.item}.{draft['id']}.{draft['sha256'][:12]}.json").open("x", encoding="utf-8") as f:
            json.dump(record, f, indent=1)
    except FileExistsError:
        stop("this draft was already prepared; its record is kept as it was")
    except (OSError, ValueError, KeyError, TypeError, AttributeError) as e:
        stop(f"cannot use the files: {type(e).__name__}")
    print(f"TO {', '.join(got['to'])}")
    if got["kind"] == "urgent":
        print(f"IF NOBODY CONFIRMS {got['deputy'] or 'there is no other person: stay with it until somebody confirms'}")
    if got["held_from"]:
        print(f"HELD FROM {', '.join(got['held_from'])}: do not tell them that it was held")
    print(f"\n{got['text']}")
    return 0


if __name__ == "__main__":
    sys.exit(main())
