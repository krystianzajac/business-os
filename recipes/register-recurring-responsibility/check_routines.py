#!/usr/bin/env python3
"""Compares what was due with what ran, from outside the jobs. No network, and it changes nothing.

    python3 check_routines.py FILE.json

Exit 0: nothing new. 1: something new, one line each. 2: the file could not be used. The last line is the memory for the next run.
"""
import datetime as dt
import json
import sys
from zoneinfo import ZoneInfo

DAYS = ("mon", "tue", "wed", "thu", "fri", "sat", "sun")
ANSWERS = ("yes", "no", "silence", "failed delivery")


def moment(text):
    t = dt.datetime.fromisoformat(text)
    if t.tzinfo is None:
        raise ValueError("%s has no time zone" % text)
    return t


def whole(value):
    if type(value) is not int or value < 1:
        raise ValueError("%r is not a whole number above 0" % (value,))
    return value


def words(value):
    if type(value) is not str:
        raise ValueError("%r is not text" % (value,))
    return value.strip()


def due(job, now):
    """The dates whose time window has closed."""
    if bool(job.get("days")) == bool(job.get("day_of_month")) or not set(job.get("days") or ()) <= set(DAYS) or not 0 <= job.get("day_of_month", 0) <= 28:
        raise ValueError("%s: give either days (mon to sun) or a day_of_month from 1 to 28" % job["id"])
    zone, at, day = ZoneInfo(job["timezone"]), dt.time.fromisoformat(job["at"]), dt.date.fromisoformat(job["expect_from"])
    while day <= now.astimezone(zone).date():
        opens = dt.datetime.combine(day, at, zone).astimezone(dt.timezone.utc)
        if (DAYS[day.weekday()] in job["days"] if job.get("days") else day.day == job["day_of_month"]) and opens + dt.timedelta(minutes=whole(job["window_minutes"])) <= now:
            yield day.isoformat()
        day += dt.timedelta(1)


def findings(data, now):
    """Pairs of a lasting key and a line for the owner."""
    jobs, runs = {j["id"]: j for j in data["jobs"]}, {}
    if len(jobs) != len(data["jobs"]):
        raise ValueError("two jobs have the same id")
    for r in data["runs"]:
        runs.setdefault(r["job"], {}).setdefault(dt.date.fromisoformat(r["date"]).isoformat(), []).append(r)
    for unknown in sorted(set(runs) - set(jobs)):
        yield "unregistered:" + unknown, "%s runs, and nobody registered it" % unknown
    for name, job in jobs.items():
        mine, closed = runs.get(name, {}), list(due(job, now))
        kinds = {"missed": [d for d in closed if d not in mine], "unfinished": [], "empty": [], "failed": [], "twice": [d for d in mine if sum(r["result"] == "delivered" for r in mine[d]) > 1]}
        for day, tries in mine.items():
            last = tries[-1]
            if last["result"] not in ("", "delivered", "nothing today", "failed"):
                raise ValueError("%s: %r is not a result" % (name, last["result"]))
            if last["result"] == "" and day in closed:
                kinds["unfinished"].append(day)
            if last["result"] == "failed":
                kinds["failed"].append(day)
            if last["result"] == "delivered" and not words(last["evidence"]):
                kinds["empty"].append(day)
        for kind, text in (("missed", "did not run"), ("unfinished", "started and did not finish"), ("empty", "ran but delivered nothing"),
                           ("failed", "failed"), ("twice", "delivered twice for one date")):
            if kinds[kind]:
                yield "%s:%s" % (kind, name), "%s %s: %s. Tell %s" % (name, text, ", ".join(sorted(kinds[kind])), job["owner"])
        if not words(job["owner"]):
            yield "owner:" + name, "%s has no owner" % name
        if job["started_by"] == "timer":
            first = job["first_run"]
            if not first or not words(first["watched_by"]) or dt.date.fromisoformat(first["date"]) > dt.date.fromisoformat(job["expect_from"]):
                yield "first:" + name, "%s: switch the timer off until one run has been watched by a named person" % name
            elif job["monitor"] and first["acted_on"] != 0:
                yield "baseline:" + name, "%s acted on %s old items in its first run, which only sets the baseline" % (name, first["acted_on"])
        for feed in job["inputs"]:
            quiet = now - moment(feed["last_seen"]) if feed["last_seen"] else None
            if quiet is None or not dt.timedelta(0) <= quiet <= dt.timedelta(hours=whole(feed["quiet_after_hours"])):
                yield "input:%s:%s" % (name, feed["name"]), "%s: its input '%s' has gone quiet (last seen: %s)" % (name, feed["name"], feed["last_seen"] or "never")
    for sent in data["sent"]:
        if sent["closed"]:
            continue
        missing = [a for a in ANSWERS if not words(sent["if"].get(a, ""))]
        if missing or not words(sent["owner"]) or not sent["give_up_on"]:
            yield "plan:" + sent["id"], "%s was sent without a full plan (%s)" % (sent["id"], ", ".join(missing + ["owner"] * (not words(sent["owner"])) + ["give-up date"] * (not sent["give_up_on"])))
        if sent["give_up_on"] and dt.date.fromisoformat(sent["give_up_on"]) <= now.date():
            yield "giveup:" + sent["id"], "%s reached its give-up date %s: close it, and do not send it again" % (sent["id"], sent["give_up_on"])


def main(argv):
    try:
        with open(argv[0], encoding="utf-8") as f:
            data = json.load(f)
        now, before, remember, new = moment(data["now"]), data["raised"], {}, 0
        lines, wait = [], dt.timedelta(whole(data["remind_after_days"]))
        for key, text in findings(data, now):
            age = now - moment(before[key]) if key in before else None
            if age is not None and dt.timedelta(0) <= age < wait:
                remember[key] = before[key]
                lines.append("still open, raised %s: %s" % (before[key][:10], key))
            else:
                remember[key] = data["now"]
                new += 1
                lines.insert(new - 1, ("AGAIN " if key in before else "NEW ") + text)
        lines += ["solved: " + key for key in before if key not in remember]
    except (OSError, ValueError, KeyError, TypeError, AttributeError, IndexError) as exc:
        print("check_routines: not usable: %s: %s" % (type(exc).__name__, exc), file=sys.stderr)
        return 2
    print("\n".join(lines or ["NOTHING NEW"]))
    print("REMEMBER " + json.dumps(remember, sort_keys=True))
    return 1 if new else 0


if __name__ == "__main__":
    sys.exit(main(sys.argv[1:]))
