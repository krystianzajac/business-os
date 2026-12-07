#!/usr/bin/env python3
"""Reference gate for the agent-runtime-upgrade recipe (steps 1 to 5 and 7).

Reads one JSON record of what was observed on the host and reports every problem.
Standard library only; it reads nothing else, writes nothing and needs no credentials.
It proves the record is consistent, not that the record is true.

Usage: python3 -I upgrade_gate.py RECORD.json
Exit: 0 no problem, 1 at least one problem, 2 the record could not be read.
"""
from __future__ import annotations

import json
import sys
from datetime import datetime
from pathlib import PurePosixPath

TOPOLOGY = ("supervisor_domain", "service_identity", "process_owner", "executable",
            "environment_source", "restart_command", "boot_behaviour")
CHECKPOINT = ("source_bundle", "local_patches", "state_backup", "migration_notes", "checksums")
READ_BACK = ("process_id", "executable", "runtime_version", "supervisor_state", "platform_connections",
             "scheduled_jobs", "repository_commit", "rollback_artefacts")


def _time(value: object) -> datetime | None:
    try:
        return datetime.fromisoformat(str(value).replace("Z", "+00:00"))
    except ValueError:
        return None


def usable(value: object) -> bool:
    """A reading identifies something: a non-blank string, a positive integer, or a non-empty list of usable
    readings. A boolean, a blank or whitespace string, zero, a float, None or any other shape is not a reading."""
    if isinstance(value, bool):
        return False
    if isinstance(value, str):
        return value.strip() != ""
    if isinstance(value, int):
        return value > 0
    if isinstance(value, list):
        return bool(value) and all(usable(v) for v in value)
    return False


def _missing(value: object) -> bool:
    return not usable(value)


def paired(label: str, observed: object, wanted: object, what: str) -> list[str]:
    """Fail closed: two readings are compared only when both are usable; a missing or unusable one is a problem, never a match."""
    if _missing(observed) or _missing(wanted):
        return [f"{label} {what}: a reading is missing or unusable, so they cannot be compared"]
    return [] if observed == wanted else [f"{label} {what}: {observed!r} differs from {wanted!r}"]


def preflight(t: dict) -> list[str]:
    """R1: every topology fact read from the OS; the agent's own claim must agree with it."""
    errs = [f"R1 {k} unknown" for k in TOPOLOGY if not usable(t.get(k))]
    if paired("R1", t.get("agent_reported_supervisor"), t.get("supervisor_domain"), "agent-reported and observed supervisor"):
        errs.append(f"R1 conflict: the agent reports {t.get('agent_reported_supervisor')!r}, the OS shows {t.get('supervisor_domain')!r}; no restart path selected")
    if paired("R1", t.get("restart_command_domain"), t.get("supervisor_domain"), "restart domain"):
        errs.append("R1 the restart command does not control the observed supervisor, or its domain is unknown")
    return errs


def handoff(h: dict) -> list[str]:
    """R2: an external restart mechanism, set up before the upgrade, independent of the old agent."""
    errs = []
    if not h.get("mechanism"):
        errs.append("R2 no external restart mechanism named")
    if h.get("survives_old_process") is not True:
        errs.append("R2 the restart mechanism does not survive the old process")
    if h.get("needs_old_agent_turn") is not False:
        errs.append("R2 the restart depends on the old agent completing another turn")
    return errs


def checkpoint(c: dict, install_path: str) -> list[str]:
    """R4: recovery material outside the installation, verified."""
    errs = [f"R4 checkpoint lacks {k}" for k in CHECKPOINT if not usable(c.get(k))]
    loc = c.get("location")
    if not usable(loc) or not usable(install_path) or not install_path or PurePosixPath(loc).is_relative_to(PurePosixPath(install_path)):
        errs.append("R4 checkpoint is not outside the installation")
    if c.get("verified") is not True:
        errs.append("R4 checkpoint checksums not verified")
    if c.get("contains_secret_values"):
        errs.append("R4 checkpoint or transcript holds secret values")
    return errs


def migration_gate(m: dict) -> list[str]:
    """R3 and adapter contracts: checked before the old process stops."""
    errs = []
    if paired("R3", m.get("installed_service_executable"), m.get("selected_runtime_executable"), "executable"):
        errs.append("R3 the installed service still names another executable than the selected runtime, or one is unread")
    if paired("R3", m.get("installed_service_environment"), m.get("selected_runtime_environment"), "environment"):
        errs.append("R3 the installed service environment differs from the selected runtime's, or one is unread")
    if m.get("config_schema_valid") is not True:
        errs.append("R3 configuration not validated against the new schema")
    if m.get("boot_credentials_readable") is not True:
        errs.append("R3 boot credentials not readable in the supervisor's context")
    for name, a in sorted((m.get("adapters") or {}).items()):
        extra = sorted(set(a.get("emitted_fields", [])) - set(a.get("declared_fields", [])))
        if extra:
            errs.append(f"R3 adapter {name} emits undeclared fields {extra}")
        if paired("R3", a.get("tested_against"), m.get("selected_runtime_version"), "adapter version"):
            errs.append(f"R3 adapter {name} has no contract test at the selected version")
    return errs


def verifier(v: dict, stop_at: object) -> list[str]:
    """R6: persisted, independent, scheduled before the old process stops; no result is a failure."""
    errs = []
    created, stop = _time(v.get("scheduled_at")), _time(stop_at)
    if not (created and stop and created < stop):
        errs.append("R6 verifier not scheduled before the old process stopped")
    if v.get("persisted") is not True or v.get("runs_in_old_process") is not False:
        errs.append("R6 verifier is not persisted and independent of the old process")
    if v.get("result") != "healthy":
        errs.append(f"R6 verifier result is {v.get('result') or 'missing'}: failure")
    return errs


def read_back(r: dict, started_at: object, expected: dict) -> list[str]:
    """R5: completion is a fresh reading of the live system."""
    errs = []
    begin, proc = _time(started_at), _time(r.get("process_start_time"))
    if not (begin and proc and proc > begin):
        errs.append("R5 the running process did not start after the upgrade began")
    exceptions = r.get("exceptions") or {}
    for k in READ_BACK:
        if k in exceptions:
            continue
        if _missing(r.get(k)):
            errs.append(f"R5 {k} not read back and no exception named")
        elif k in expected:
            errs += paired("R5", r[k], expected[k], k)
    return errs


def evaluate(rec: dict) -> list[str]:
    return (preflight(rec.get("topology") or {}) + handoff(rec.get("handoff") or {})
            + checkpoint(rec.get("checkpoint") or {}, rec.get("install_path", ""))
            + migration_gate(rec.get("migration") or {})
            + verifier(rec.get("verifier") or {}, rec.get("old_process_stopped_at"))
            + read_back(rec.get("read_back") or {}, rec.get("upgrade_started_at"), rec.get("expected") or {}))


def main(argv: list[str]) -> int:
    if len(argv) != 2:
        print(__doc__.strip().splitlines()[-2], file=sys.stderr)
        return 2
    try:
        with open(argv[1], encoding="utf-8") as f:
            rec = json.load(f)
        if not isinstance(rec, dict):
            raise ValueError("not an object")
    except (OSError, ValueError) as e:
        print(f"upgrade_gate: cannot read the record: {e}", file=sys.stderr)
        return 2
    errs = evaluate(rec)
    for e in errs:
        print(f"FAIL {e}")
    print("PASS upgrade record: consistent (not proof that it is true)" if not errs else f"{len(errs)} problem(s): the upgrade is not complete")
    return 1 if errs else 0


if __name__ == "__main__":
    sys.exit(main(sys.argv))
