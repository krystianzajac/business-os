#!/usr/bin/env python3
"""Counts and checks one first-workflow file. No network, and it changes nothing.

    python3 check_first_workflow.py self-check|plan|raise FILE.json

Exit 0: nothing found. 1: refused, one line for each reason. 2: the file could not be used. A pass is never permission.
"""
import datetime
import json
import re
import sys

AREAS = (("Direction", "Executive management"), ("Written work", "Quality management"), ("Records", "Finance"),
         ("Promises", "Project management"), ("Access", "IT and cybersecurity"), ("Checks", "Customer experience"))
FIRST_CLASSES = ("INTERNAL_LOW", "ROUTINE_BOUNDED")
KINDS = ("one case", "lasting rule", "improvement")


def whole(value, least=0):
    if type(value) is not int or value < least:
        raise ValueError("%r is not a whole number of at least %d" % (value, least))
    return value


def words(value):
    if type(value) is not str:
        raise ValueError("%r is not text" % (value,))
    return value.strip()


def self_check(data):
    owner, doer = data["self_check"]["owner"], data["self_check"]["doer"]
    for answers in (owner, doer):
        if len(answers) != 12 or any(type(a) is not int or a not in (0, 1, 2) for a in answers):
            yield "each person answers all twelve questions with 0, 1 or 2"
            return
    scores = [sum(owner[i:i + 2] + doer[i:i + 2]) for i in range(0, 12, 2)]
    second = sorted(scores)[1]
    for (area, playbook), score in zip(AREAS, scores):
        print("%-13s %d of 8%s" % (area, score, "   weakest: start with the %s playbook" % playbook if score <= second else ""))
    if sum(s <= second for s in scores) > 2:
        print("More than two areas are equally weak: the owner chooses")
    apart = [str(i + 1) for i in range(12) if owner[i] != doer[i]]
    print("The two people disagree on: %s" % (", ".join(apart) or "nothing"))


def plan(data):
    flow, number, shadow = data["workflow"], data["starting_number"], data["shadow"]
    if flow["class"] not in FIRST_CLASSES:
        yield "a first workflow is INTERNAL_LOW or ROUTINE_BOUNDED, not %s" % flow["class"]
    if not words(flow["never_list_checked_by"]):
        yield "nobody checked the workflow against 'Never start with'"
    for need in ("often", "written_rules", "measurable", "easy_to_undo"):
        if flow[need] is not True:
            yield "'%s' is not true for this workflow" % need.replace("_", " ")
    if not all(words(number[k]) for k in ("what", "when", "source")) or whole(number["count"]) > whole(number["out_of"], 1):
        yield "the starting number needs what was counted, out of how many, when, and its source"
    if not 5 <= len(data["tasks"]) <= 8:
        yield "split the workflow into 5 to 8 tasks, not %d" % len(data["tasks"])
    for task in data["tasks"]:
        if task["may_earn"] not in ("L0", "L1", "L2", "L3"):
            yield "%s: give it the highest level it may earn, L0 to L3" % task["task"]
        if not words(task["checked_by"]) or re.search(r"\b(?:agent|assistant|AI|bot)\b", task["checked_by"], re.I):
            yield "%s: name the person who checks it" % task["task"]
    if not shadow["success"] or not all(words(s) for s in shadow["success"]):
        yield "say what counts as success"
    if shadow["starts"] and not datetime.date.fromisoformat(shadow["success_fixed"]) < datetime.date.fromisoformat(shadow["starts"]):
        yield "what counts as success was not fixed before the run"
    if whole(shadow["running_now"]) > whole(shadow["most_at_once"], 1):
        yield "%d workflows run in shadow, and the limit is %d" % (shadow["running_now"], shadow["most_at_once"])
    if not words(shadow["old_way_retired_by"]):
        yield "nobody is named to retire the old way"
    if whole(shadow["smallest_round"], 1) and whole(shadow["highest_rate_percent"]) >= 100:
        yield "the highest correction rate is below 100 percent"


def rate(r):
    return 100 * r["corrected"] / r["checked"]


def may_raise(data):
    yield from plan(data)
    rounds, shadow = data["rounds"], data["shadow"]
    for i, r in enumerate(rounds, 1):
        if whole(r["corrected"]) > whole(r["checked"], 1):
            yield "round %d: more corrections than checked cases" % i
        if i > len(rounds) - 2 and r["checked"] < shadow["smallest_round"]:
            yield "round %d: %d cases are too few, the smallest round is %d" % (i, r["checked"], shadow["smallest_round"])
        if any(not words(x["reason"]) or x["kind"] not in KINDS for x in r["reasons"]) or sum(whole(x["cases"], 1) for x in r["reasons"]) != r["corrected"]:
            yield "round %d: every correction needs a reason and its kind" % i
        print("Round %d: %d of %d corrected, %.1f percent" % (i, r["corrected"], r["checked"], rate(r)))
    if whole(data["serious_errors_open"]):
        yield "a serious error is open: every raised task goes down one level now"
    if len(rounds) < 2:
        yield "one round shows no direction: run at least two"
        return
    before, last = rounds[-2:]
    if last["corrected"] * before["checked"] > before["corrected"] * last["checked"]:
        yield "the correction rate rose"
    if last["corrected"] * 100 > shadow["highest_rate_percent"] * last["checked"]:
        yield "the correction rate is above the highest rate of %d percent: every raised task goes down one level now" % shadow["highest_rate_percent"]


CHECKS = {"self-check": self_check, "plan": plan, "raise": may_raise}


def main(argv):
    try:
        check, path = argv
        with open(path, encoding="utf-8") as f:
            found = list(CHECKS[check](json.load(f)))
    except (OSError, ValueError, KeyError, TypeError, AttributeError) as exc:
        print("check_first_workflow: not usable: %s: %s" % (type(exc).__name__, exc), file=sys.stderr)
        return 2
    print("\n".join("REFUSED " + f for f in found) or "NOTHING FOUND. The owner still decides")
    return 1 if found else 0


if __name__ == "__main__":
    sys.exit(main(sys.argv[1:]))
