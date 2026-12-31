#!/usr/bin/env python3
"""Read-only monitoring snapshot probe, NOT a durable supervisor or auto-restart.

A malformed/incomplete snapshot must not be reported as healthy. All state is
untrusted until backed by a real board/watcher adapter. Do not restart or kill
an agent without checking process identity, live tests, locks and worktrees.
"""
import argparse
from datetime import datetime, timezone
import json
from pathlib import Path
import sys


def when(value):
    if not isinstance(value, str) or not value.strip():
        raise ValueError("timestamps must be ISO-8601 strings with timezone")
    parsed = datetime.fromisoformat(value.replace("Z", "+00:00"))
    if parsed.tzinfo is None or parsed.utcoffset() is None:
        raise ValueError("timestamps must include UTC offset")
    return parsed.astimezone(timezone.utc)


def inspect(snapshot, now, stale_minutes=60, pr_minutes=90):
    if not isinstance(snapshot, dict):
        raise ValueError("snapshot must be a JSON object")
    for key in ("agents", "watchers", "prs"):
        if not isinstance(snapshot.get(key), list):
            raise ValueError(f"snapshot must have array field {key}")
    ready = snapshot.get("ready_tasks")
    if type(ready) is not int or ready < 0:
        raise ValueError("ready_tasks must be a nonnegative integer")
    complete = snapshot.get("all_work_complete")
    if type(complete) is not bool:
        raise ValueError("all_work_complete must be a boolean")
    if stale_minutes <= 0 or pr_minutes <= 0:
        raise ValueError("thresholds must be positive")
    captured = when(snapshot.get("captured_at"))
    if not isinstance(now, datetime) or now.tzinfo is None:
        raise ValueError("now must be timezone aware")
    now = now.astimezone(timezone.utc)
    if (captured - now).total_seconds() > 300:
        raise ValueError("snapshot timestamp is substantially in the future")

    if complete and ready:
        raise ValueError("all_work_complete conflicts with ready_tasks")
    # Do not accept incomplete row objects as evidence that a project is
    # healthy. The top-level schema alone cannot establish that workers and
    # PRs are in known states. An adapter must normalise values before use.
    agent_states = {"READY", "RUNNING", "IDLE", "PAUSED", "BLOCKED",
                    "FAILED", "DONE", "COMPLETED", "STOPPED",
                    "VERIFIED", "LIMIT_REACHED"}
    pr_states = {"OPEN", "DRAFT", "CLOSED", "MERGED"}
    for field in ("agents", "watchers", "prs"):
        for item in snapshot[field]:
            if not isinstance(item, dict):
                raise ValueError(f"{field} entries must be objects")
            if not isinstance(item.get("id"), str) or not item["id"].strip():
                raise ValueError(f"{field} entries must have a non-empty id")
            if field == "agents" and item.get("status") not in agent_states:
                raise ValueError("agent has an unknown or missing status")
            if field == "prs":
                if item.get("state") not in pr_states:
                    raise ValueError("PR has an unknown or missing state")
                if item["state"] in ("OPEN", "DRAFT") and not item.get("opened_at"):
                    raise ValueError("open PR has no opened_at timestamp")
    if complete and (any(a["status"] == "RUNNING" for a in snapshot["agents"])
                     or any(p["state"] in ("OPEN", "DRAFT") for p in snapshot["prs"])):
        raise ValueError("all_work_complete conflicts with active agents or open PRs")

    alerts = []
    if (now - captured).total_seconds() > stale_minutes * 60:
        alerts.append({"kind": "SNAPSHOT_STALE", "id": "adapter"})
    if not complete and not snapshot["watchers"]:
        alerts.append({"kind": "WATCHER_ABSENT", "id": "supervisor"})
    if ready > 0 and not complete and not any(a.get("status") == "RUNNING" for a in snapshot["agents"]):
        alerts.append({"kind": "READY_WITHOUT_RUNNING_AGENT", "id": "queue"})
    for a in snapshot["agents"]:
        if not isinstance(a, dict):
            raise ValueError("agent entries must be objects")
        if a.get("status") == "RUNNING":
            progress = a.get("last_progress_at")
            if not progress:
                alerts.append({"kind": "AGENT_NO_PROGRESS_RECORD", "id": a.get("id")})
            else:
                seen = when(progress)
                if (now - seen).total_seconds() > stale_minutes * 60:
                    alerts.append({"kind": "AGENT_STALE", "id": a.get("id")})
                if (seen - now).total_seconds() > 300:
                    alerts.append({"kind": "AGENT_FUTURE_PROGRESS", "id": a.get("id")})
        finished = a.get("test_completed_at")
        read = a.get("test_read_at")
        if finished:
            if not read:
                alerts.append({"kind": "TEST_FINISHED_UNREAD", "id": a.get("id")})
            elif when(read) < when(finished):
                alerts.append({"kind": "TEST_READ_BEFORE_COMPLETION", "id": a.get("id")})
    for w in snapshot["watchers"]:
        if not isinstance(w, dict):
            raise ValueError("watcher entries must be objects")
        last = w.get("last_heartbeat_at")
        if not last or (now - when(last)).total_seconds() > stale_minutes * 60:
            alerts.append({"kind": "WATCHER_STALE", "id": w.get("id")})
        elif (when(last) - now).total_seconds() > 300:
            alerts.append({"kind": "WATCHER_FUTURE_HEARTBEAT", "id": w["id"]})
    for pr in snapshot["prs"]:
        if not isinstance(pr, dict):
            raise ValueError("PR entries must be objects")
        if pr["state"] in ("OPEN", "DRAFT"):
            opened = when(pr["opened_at"])
            if (now - opened).total_seconds() > pr_minutes * 60:
                alerts.append({"kind": "PR_STALE", "id": pr["id"]})
            if (opened - now).total_seconds() > 300:
                alerts.append({"kind": "PR_FUTURE_OPEN", "id": pr["id"]})
    if ready == 0 and not complete:
        alerts.append({"kind": "NO_READY_TASKS", "id": "queue"})
    return alerts


def main():
    ap = argparse.ArgumentParser(description=__doc__)
    ap.add_argument("--snapshot", required=True)
    ap.add_argument("--now", default=datetime.now(timezone.utc).isoformat())
    ap.add_argument("--stale-minutes", type=int, default=60)
    ap.add_argument("--pr-minutes", type=int, default=90)
    args = ap.parse_args()
    try:
        data = json.loads(Path(args.snapshot).read_text())
        alerts = inspect(data, when(args.now), args.stale_minutes, args.pr_minutes)
    except (ValueError, KeyError, OSError, TypeError) as exc:
        print(json.dumps({"result": "ERROR", "reason": str(exc), "self_attested_only": True}), file=sys.stderr)
        return 2
    print(json.dumps({"result": "ALERT" if alerts else "CLEAR", "alerts": alerts, "self_attested_only": True, "warning": "A supplied snapshot is not authenticated proof of supervisor or alerting health."}, indent=2))
    return 1 if alerts else 0


if __name__ == "__main__":
    sys.exit(main())
