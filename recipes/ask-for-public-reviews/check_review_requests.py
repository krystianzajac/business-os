#!/usr/bin/env python3
"""Checks one list of review requests: check_review_requests.py FILE.json [--today DATE]. No network, and it sends nothing.

It uses this computer's date; --today is only for trying the example.

Exit 0: nothing found. 1: refused, one line for each reason. 2: the file could not be used. A pass is never permission.
"""
import datetime
import json
import re
import sys

ROW = ("customer", "order", "staff", "friend_or_family", "contact_allowed", "opted_out", "open_problem", "asked_before", "decision", "waiting_since", "look_again")
LEADING = re.compile(r"\b(?:stars?|happy|unhappy|satisfied|love|loved|enjoyed|positive|great|discount|voucher|gift|free|reward|prize|refund|credit|coupon)\b|%", re.I)


def right(row, today, longest, friends):
    """The first rule that fits wins. `friends` is the owner's setting: are friends and family asked too?"""
    left_out = row["staff"] if friends == "yes" else "yes" if "yes" in (row["staff"], row["friend_or_family"]) else "unknown" if "unknown" in (row["staff"], row["friend_or_family"]) else "no"
    if row["opted_out"] == "yes" or row["contact_allowed"] == "no" or left_out == "yes":
        return "never"
    if row["asked_before"] == "yes":
        return "done"
    if "unknown" in (left_out, row["contact_allowed"], row["opted_out"], row["open_problem"], row["asked_before"]):
        return "hold"
    if row["open_problem"] == "yes":
        since = datetime.date.fromisoformat(row["waiting_since"])
        if since > today:
            raise ValueError("%s: waiting_since is in the future" % row["customer"])
        return "wait" if (today - since).days < longest else "ask"
    return "ask"


def check(data, today):
    rows, message, longest = data["customers"], data["message"], data["longest_wait_days"]
    if type(longest) is not int or longest < 1 or not data["waiting_rule_confirmed_by"].strip():
        yield "the owner sets the longest wait, and a qualified person confirms the waiting rule"
        return
    friends = data["ask_friends_and_family"]
    if friends not in ("yes", "no"):
        yield "the owner sets ask_friends_and_family to yes or no"
        return
    if not rows:
        yield "nobody is listed: an empty list proves nothing"
    if type(data["finished_total"]) is not int or data["finished_total"] != len(rows):
        yield "the sales record has %s customers and the list has %d: everyone is listed" % (data["finished_total"], len(rows))
    names = [r["customer"] for r in rows]
    for name in sorted({n for n in names if names.count(n) > 1}):
        yield "%s is listed twice, and is asked once" % name
    for r in rows:
        if set(r) != set(ROW):
            raise ValueError("each customer has exactly: %s" % ", ".join(ROW))
        for field in ROW[2:8]:
            if r[field] not in ("yes", "no", "unknown"):
                raise ValueError("%s: %s is yes, no or unknown" % (r["customer"], field))
        best = right(r, today, longest, friends)
        if r["decision"] != best:
            yield "%s: the decision is '%s', and the records say '%s'" % (r["customer"], r["decision"], best)
        if best in ("hold", "wait"):
            if not r["look_again"]:
                yield "%s: write the date to look again, or the delay never ends" % r["customer"]
            elif datetime.date.fromisoformat(r["look_again"]) <= today:
                yield "%s: the date to look again has come" % r["customer"]
            elif best == "wait" and datetime.date.fromisoformat(r["look_again"]) > datetime.date.fromisoformat(r["waiting_since"]) + datetime.timedelta(days=longest):
                yield "%s: look again on or before the day the wait ends" % r["customer"]
    for word in sorted({w.lower() for w in LEADING.findall(message["text"])}):
        yield "the message says '%s': ask for an honest review, and nothing else" % word
    if len(re.findall(r"https?://", message["text"])) != 1:
        yield "the message has one link, the same for everyone"
    if not message["says_how_to_stop"]:
        yield "the message does not say how to stop"


def main(argv):
    try:
        today = datetime.date.today()
        if "--today" in argv:
            at = argv.index("--today")
            today, argv = datetime.date.fromisoformat(argv[at + 1]), argv[:at] + argv[at + 2:]
        with open(argv[0], encoding="utf-8") as f:
            data = json.load(f)
        found = list(check(data, today))
        counts = {d: sum(r["decision"] == d for r in data["customers"]) for d in ("ask", "wait", "hold", "done", "never")}
    except (OSError, ValueError, KeyError, TypeError, IndexError) as exc:
        print("check_review_requests: not usable: %s: %s" % (type(exc).__name__, exc), file=sys.stderr)
        return 2
    print("Finished %d: %s" % (len(data["customers"]), ", ".join("%s %d" % c for c in counts.items())))
    print("\n".join("REFUSED " + f for f in found) or "NOTHING FOUND. A person still approves and sends")
    return 1 if found else 0


if __name__ == "__main__":
    sys.exit(main(sys.argv[1:]))
