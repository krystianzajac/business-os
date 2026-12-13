#!/usr/bin/env python3
"""Checks one list of review requests: check_review_requests.py FILE.json. No network, and it sends nothing.

Exit 0: nothing found. 1: refused, one line for each reason. 2: the file could not be used. A pass is never permission.
"""
import datetime
import json
import re
import sys

ROW = ("customer", "order", "staff_or_family", "contact_allowed", "opted_out", "open_problem", "asked_before", "decision", "look_again")
LEADING = re.compile(r"\b(?:stars?|happy|unhappy|satisfied|love|loved|enjoyed|positive|great|discount|voucher|gift|free|reward|prize|refund|credit|coupon)\b|%", re.I)


def right(row):
    """The first rule that fits wins."""
    if row["opted_out"] == "yes" or row["contact_allowed"] == "no" or row["staff_or_family"] == "yes":
        return "never"
    if row["asked_before"] == "yes":
        return "done"
    if "unknown" in (row["staff_or_family"], row["contact_allowed"], row["opted_out"], row["open_problem"], row["asked_before"]):
        return "hold"
    return "wait" if row["open_problem"] == "yes" else "ask"


def check(data, today):
    rows, message = data["customers"], data["message"]
    if type(data["finished_total"]) is not int or data["finished_total"] != len(rows):
        yield "the sales record has %s finished orders and the list has %d: everyone is listed" % (data["finished_total"], len(rows))
    keys = [(r["customer"], r["order"]) for r in rows]
    for key in sorted({k for k in keys if keys.count(k) > 1}):
        yield "%s, order %s is listed twice" % key
    for r in rows:
        if set(r) != set(ROW):
            raise ValueError("each customer has exactly: %s" % ", ".join(ROW))
        for field in ROW[2:7]:
            if r[field] not in ("yes", "no", "unknown"):
                raise ValueError("%s: %s is yes, no or unknown" % (r["customer"], field))
        if r["decision"] != right(r):
            yield "%s: the decision is '%s', and the records say '%s'" % (r["customer"], r["decision"], right(r))
        if right(r) in ("hold", "wait"):
            if not r["look_again"]:
                yield "%s: write the date to look again, or the delay never ends" % r["customer"]
            elif datetime.date.fromisoformat(r["look_again"]) <= today:
                yield "%s: the date to look again has come" % r["customer"]
    for word in sorted({w.lower() for w in LEADING.findall(message["text"])}):
        yield "the message says '%s': ask for an honest review, and nothing else" % word
    if len(re.findall(r"https?://", message["text"])) != 1:
        yield "the message has one link, the same for everyone"
    if not message["says_how_to_stop"]:
        yield "the message does not say how to stop"


def main(argv):
    try:
        with open(argv[0], encoding="utf-8") as f:
            data = json.load(f)
        found = list(check(data, datetime.date.today()))
        counts = {d: sum(r["decision"] == d for r in data["customers"]) for d in ("ask", "wait", "hold", "done", "never")}
    except (OSError, ValueError, KeyError, TypeError, IndexError) as exc:
        print("check_review_requests: not usable: %s: %s" % (type(exc).__name__, exc), file=sys.stderr)
        return 2
    print("Finished %d: %s" % (len(data["customers"]), ", ".join("%s %d" % c for c in counts.items())))
    print("\n".join("REFUSED " + f for f in found) or "NOTHING FOUND. A person still approves and sends")
    return 1 if found else 0


if __name__ == "__main__":
    sys.exit(main(sys.argv[1:]))
