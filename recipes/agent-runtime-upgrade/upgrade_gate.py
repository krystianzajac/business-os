#!/usr/bin/env python3
"""Reference gate for the agent-runtime-upgrade recipe (steps 1 to 5 and 7).

Reads one JSON record of what was observed on the host, checks each reading against its field's type,
looks at the paths the record names on this host (read-only), and reports every problem.
Standard library only; it writes nothing and needs no credentials. Run it on the host being upgraded.
It proves the record is consistent and its paths are what they claim to be, not that the record is true.

Usage: python3 -I upgrade_gate.py RECORD.json
Exit: 0 no problem, 1 at least one problem, 2 the record could not be read.
"""
from __future__ import annotations

import json
import os
import stat
import sys
import unicodedata
from datetime import datetime
from pathlib import PurePosixPath

TOPOLOGY = ("supervisor_domain", "service_identity", "process_owner", "executable",
            "environment_source", "restart_command", "boot_behaviour")
# Each checkpoint item: a name inside the checkpoint folder, and the kind of object it must be.
CHECKPOINT = {"source_bundle": "file", "local_patches": "dir", "state_backup": "file",
              "migration_notes": "file", "checksums": "file"}
# R5 readings that prove the new runtime is the one running: never waived by an exception.
NEVER_WAIVED = ("process_id", "executable", "runtime_version", "supervisor_state")
# R5 readings that need a value to compare with, unless an item that may be waived carries an exception.
MUST_EXPECT = ("runtime_version", "repository_commit")
READ_BACK = ("process_id", "executable", "runtime_version", "supervisor_state", "platform_connections",
             "scheduled_jobs", "repository_commit", "rollback_artefacts")
# Field-specific readings. Everything not named here is an identifier: a non-blank string.
EXECUTABLES = {"executable", "installed_service_executable", "selected_runtime_executable"}
FOLDERS = {"rollback_artefacts"}
INVENTORIES = {"platform_connections", "scheduled_jobs"}


def _time(value: object) -> datetime | None:
    if not isinstance(value, str):
        return None
    try:
        return datetime.fromisoformat(value.replace("Z", "+00:00"))
    except ValueError:
        return None


def text_error(value: object) -> str | None:
    if isinstance(value, str) and value.strip():
        return None
    return "not a non-blank string"


def path_error(value: object) -> str | None:
    """An absolute, normalised POSIX path string: no '..', no '.', no doubled or trailing separators."""
    if not isinstance(value, str) or not value.strip():
        return "not a path string"
    if not value.startswith("/") or "\0" in value:
        return "not an absolute path"
    if str(PurePosixPath(value)) != value or ".." in PurePosixPath(value).parts:
        return "not a normalised absolute path"
    return None


def executable_error(value: object) -> str | None:
    """An absolute path whose resolved target is an existing regular file this user may execute."""
    err = path_error(value)
    if err:
        return err
    try:
        st = os.stat(value)  # follows links; a broken or looping link raises
    except (OSError, ValueError):
        return "does not exist on this host"
    if not stat.S_ISREG(st.st_mode):
        return "is not a regular file"
    if not os.access(value, os.X_OK):
        return "is not executable"
    return None


def folder_error(value: object) -> str | None:
    """An absolute path that is itself an existing folder, not a link to one."""
    err = path_error(value)
    if err:
        return err
    try:
        st = os.lstat(value)
    except OSError:
        return "does not exist on this host"
    return None if stat.S_ISDIR(st.st_mode) else "is not a folder (a link to one does not count)"


def child_name_error(value: object) -> str | None:
    """A plain relative name for something strictly inside a folder: a non-blank string, no control
    character (Unicode Cc: C0 and C1, NUL included) and no format character (Cf), not absolute, already normalised, at least one part, and no '.' or '..' part."""
    if not isinstance(value, str) or not value.strip():
        return "not a name"
    if any(unicodedata.category(ch) in ("Cc", "Cf") for ch in value):
        return "holds a control or format character"
    if value.startswith("/"):
        return "an absolute path, not a name inside the checkpoint"
    parts = PurePosixPath(value).parts
    if not parts or str(PurePosixPath(value)) != value or any(x in (".", "..") for x in parts):
        return "not a plain relative name inside the checkpoint"
    return None


def identity(path: str) -> tuple[int, int]:
    """What the file system says a path is (device and inode), whatever its spelling: on a case-insensitive
    volume two spellings that differ only in case have one identity. Raises OSError when it does not exist."""
    st = os.stat(path)
    return (st.st_dev, st.st_ino)


def lineage(path: str) -> list[tuple[int, int]]:
    """The identities of a path and of every ancestor up to the file-system root, nearest first."""
    resolved, out = os.path.realpath(path), []
    while True:
        out.append(identity(resolved))
        parent = os.path.dirname(resolved)
        if parent == resolved:
            return out
        resolved = parent


def contains(outer: str, inner: str) -> bool:
    """True when inner is outer, or lies inside it, compared by identity, never by spelling."""
    return identity(os.path.realpath(outer)) in lineage(inner)


def strict_child(root: str, name: str) -> str | None:
    """The resolved path of root/name when it lies strictly inside root (never root itself); otherwise None.
    Compared by identity, so a case variant of the root counts as the root."""
    resolved = os.path.realpath(os.path.join(root, name))
    try:
        chain, root_id = lineage(resolved), identity(os.path.realpath(root))
    except (OSError, ValueError):
        return None
    return resolved if root_id in chain[1:] else None


def overlaps(a: str, b: str) -> bool:
    """True when two existing paths are the same, or one contains the other, by identity in both directions.
    Raises OSError when either cannot be read: the caller fails closed."""
    return contains(a, b) or contains(b, a)


class ScanError(OSError):
    """A file-tree scan could not read something. The scan stops and the gate fails, naming the path."""


def _raise_scan_error(err: OSError) -> None:
    raise ScanError(err.errno, err.strerror or type(err).__name__, err.filename)


def strict_walk(top: str):
    """os.walk that fails closed: an unreadable folder or a failed enumeration anywhere, the top included,
    raises ScanError instead of being skipped (os.walk ignores such errors unless given onerror)."""
    return os.walk(top, onerror=_raise_scan_error, followlinks=False)


def strict_lstat(path: str) -> os.stat_result:
    try:
        return os.lstat(path)
    except OSError as e:
        raise ScanError(e.errno, e.strerror or type(e).__name__, path) from e


def installation_files(install: str) -> set[tuple[int, int]]:
    """The identities of every regular file under the installation, links not followed. Fails closed."""
    found = set()
    for dirpath, _dirs, files in strict_walk(install):
        for f in files:
            st = strict_lstat(os.path.join(dirpath, f))
            if stat.S_ISREG(st.st_mode):
                found.add((st.st_dev, st.st_ino))
    return found


def copy_error(path: str, st: os.stat_result, install_ids: set[tuple[int, int]]) -> str | None:
    """A checkpoint file must be an independent copy: one name only, and not the same file as any in the installation."""
    if (st.st_dev, st.st_ino) in install_ids:
        return "the same file as one in the installation, not a copy"
    if st.st_nlink != 1:
        return "a hard link (it has other names that can change it), not an independent copy"
    return None


def copies_error(path: str, kind: str, install_ids: set[tuple[int, int]]) -> str | None:
    """Every file a checkpoint item holds is an independent copy; a folder holds no links of any kind."""
    st = strict_lstat(path)
    if kind == "file":
        return copy_error(path, st, install_ids)
    for dirpath, dirs, files in strict_walk(path):
        for name in dirs + files:
            inner = os.path.join(dirpath, name)
            ist = strict_lstat(inner)
            if stat.S_ISLNK(ist.st_mode):
                return f"holds a link ({os.path.relpath(inner, path)}), not a copy"
            if stat.S_ISREG(ist.st_mode):
                err = copy_error(inner, ist, install_ids)
                if err:
                    return f"holds {os.path.relpath(inner, path)}: {err}"
    return None


def reading_error(name: str, value: object) -> str | None:
    if name in EXECUTABLES:
        return executable_error(value)
    if name in FOLDERS:
        return folder_error(value)
    if name == "process_id":
        return None if isinstance(value, int) and not isinstance(value, bool) and value > 0 else "not a positive integer"
    if name in INVENTORIES:
        ok = isinstance(value, list) and value and all(text_error(v) is None for v in value)
        return None if ok else "not a non-empty list of non-blank strings"
    return text_error(value)


def usable(value: object, name: str = "") -> bool:
    return reading_error(name, value) is None


def paired(label: str, name: str, observed: object, wanted: object, what: str) -> list[str]:
    """Fail closed: two readings are compared only when both are valid for their field; never a match otherwise."""
    if reading_error(name, observed) or reading_error(name, wanted):
        return [f"{label} {what}: a reading is missing, unusable or of the wrong type, so they cannot be compared"]
    return [] if observed == wanted else [f"{label} {what}: {observed!r} differs from {wanted!r}"]


def preflight(t: dict) -> list[str]:
    """R1: every topology fact read from the OS; the agent's own claim must agree with it."""
    errs = [f"R1 {k} unknown or invalid: {e}" for k in TOPOLOGY if (e := reading_error(k, t.get(k)))]
    if reading_error("supervisor", t.get("agent_reported_supervisor")):
        errs.append("R1 the agent's own report of its supervisor is missing or unusable; no restart path selected")
    elif reading_error("supervisor_domain", t.get("supervisor_domain")):
        pass   # already reported above as unknown: nothing to compare with
    elif paired("R1", "supervisor", t.get("agent_reported_supervisor"), t.get("supervisor_domain"), "agent-reported and observed supervisor"):
        errs.append(f"R1 conflict: the agent reports {t.get('agent_reported_supervisor')!r}, the OS shows {t.get('supervisor_domain')!r}; no restart path selected")
    if paired("R1", "supervisor", t.get("restart_command_domain"), t.get("supervisor_domain"), "restart domain"):
        errs.append("R1 the restart command does not control the observed supervisor, or its domain is unknown")
    return errs


def handoff(h: dict) -> list[str]:
    """R2: an external restart mechanism, set up before the upgrade, independent of the old agent."""
    errs = []
    if text_error(h.get("mechanism")):
        errs.append("R2 no external restart mechanism named")
    if h.get("survives_old_process") is not True:
        errs.append("R2 the restart mechanism does not survive the old process")
    if h.get("needs_old_agent_turn") is not False:
        errs.append("R2 the restart depends on the old agent completing another turn")
    return errs


def checkpoint(c: dict, install_path: object) -> list[str]:
    """R4: recovery material in a real folder outside the installation, each item of its kind, no link escaping."""
    errs = []
    loc, install = c.get("location"), install_path
    loc_err, install_err = folder_error(loc), path_error(install)
    if loc_err or install_err:
        errs.append(f"R4 checkpoint is not outside the installation: location {loc_err or 'ok'}, installation {install_err or 'ok'}")
        root = real_install = None
    else:
        root = os.path.realpath(loc)
        real_install = os.path.realpath(install)
        try:
            if contains(real_install, root):
                errs.append("R4 checkpoint is not outside the installation")
        except (OSError, ValueError):
            errs.append("R4 checkpoint is not outside the installation: the installation cannot be read, so they cannot be compared")
            root = real_install = None
    install_ids = None
    for k, kind in CHECKPOINT.items():
        v = c.get(k)
        bad = child_name_error(v)
        if bad:
            errs.append(f"R4 checkpoint lacks {k}: {bad}")
            continue
        if root is None:
            continue
        p = os.path.join(root, v)
        try:
            st = os.lstat(p)
        except (OSError, ValueError):
            errs.append(f"R4 checkpoint lacks {k}: not found")
            continue
        resolved = strict_child(root, v)
        if stat.S_ISLNK(st.st_mode) or resolved is None:
            errs.append(f"R4 checkpoint lacks {k}: a link, which may lead outside the checkpoint, or not strictly inside it")
            continue
        if not (stat.S_ISREG(st.st_mode) if kind == "file" else stat.S_ISDIR(st.st_mode)):
            errs.append(f"R4 checkpoint lacks {k}: not a {kind}")
            continue
        try:
            if overlaps(resolved, real_install):
                errs.append(f"R4 checkpoint lacks {k}: it is, contains or sits inside the installation, so the upgrade can change it")
                continue
            if install_ids is None:
                install_ids = installation_files(real_install)
            err = copies_error(resolved, kind, install_ids)
            if err:
                errs.append(f"R4 checkpoint lacks {k}: {err}")
        except ScanError as e:
            errs.append(f"R4 checkpoint lacks {k}: could not read {e.filename} ({e.strerror}), so it cannot be checked")
        except (OSError, ValueError):
            errs.append(f"R4 checkpoint lacks {k}: it cannot be compared with the installation")
    if c.get("verified") is not True:
        errs.append("R4 checkpoint checksums not verified")
    if c.get("contains_secret_values") is not False:
        errs.append("R4 checkpoint or transcript may hold secret values (record false only after checking)")
    return errs


def migration_gate(m: dict) -> list[str]:
    """R3 and adapter contracts: checked before the old process stops."""
    errs = []
    if paired("R3", "executable", m.get("installed_service_executable"), m.get("selected_runtime_executable"), "executable"):
        errs.append("R3 the installed service still names another executable than the selected runtime, or one is invalid")
    if paired("R3", "environment", m.get("installed_service_environment"), m.get("selected_runtime_environment"), "environment"):
        errs.append("R3 the installed service environment differs from the selected runtime's, or one is invalid")
    if m.get("config_schema_valid") is not True:
        errs.append("R3 configuration not validated against the new schema")
    if m.get("boot_credentials_readable") is not True:
        errs.append("R3 boot credentials not readable in the supervisor's context")
    adapters = m.get("adapters", {})
    if not isinstance(adapters, dict):
        return errs + ["R3 adapters is not a mapping of adapter name to contract"]
    for name, a in sorted(adapters.items()):
        if not isinstance(a, dict):
            errs.append(f"R3 adapter {name} has no contract record")
            continue
        declared, emitted = a.get("declared_fields"), a.get("emitted_fields")
        if not all(isinstance(x, list) and all(text_error(f) is None for f in x) for x in (declared, emitted)):
            errs.append(f"R3 adapter {name} fields are not lists of names")
        else:
            extra = sorted(set(emitted) - set(declared))
            if extra:
                errs.append(f"R3 adapter {name} emits undeclared fields {extra}")
        if paired("R3", "version", a.get("tested_against"), m.get("selected_runtime_version"), "adapter version"):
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


def read_back(r: dict, started_at: object, expected: dict, selected: object = None) -> list[str]:
    """R5: completion is a fresh reading of the live system, against the version the migration selected."""
    errs = []
    want = expected.get("runtime_version")
    if reading_error("runtime_version", want) or reading_error("runtime_version", selected) or want != selected:
        errs.append(f"R5 the expected runtime_version {want!r} is not the version the migration selected ({selected!r})")
    begin, proc = _time(started_at), _time(r.get("process_start_time"))
    if not (begin and proc and proc > begin):
        errs.append("R5 the running process did not start after the upgrade began")
    exceptions = r.get("exceptions") or {}
    if not isinstance(exceptions, dict) or any(text_error(v) for v in exceptions.values()):
        return errs + ["R5 exceptions must map each item to a stated reason"]
    for k in sorted(set(exceptions) - set(READ_BACK), key=str):
        errs.append(f"R5 exception for {k!r}: not a read-back item")
    for k in NEVER_WAIVED:
        if k in exceptions:
            errs.append(f"R5 {k} cannot be waived: it is the proof that the new runtime is running")
    for k in MUST_EXPECT:
        if (k in NEVER_WAIVED or k not in exceptions) and reading_error(k, expected.get(k)):
            errs.append(f"R5 no expected {k} to compare the read-back with")
    for k in READ_BACK:
        if k in exceptions and k not in NEVER_WAIVED:
            continue
        err = reading_error(k, r.get(k))
        if err:
            errs.append(f"R5 {k} not read back and no exception named ({err})")
        elif k in expected or k in MUST_EXPECT:
            errs += paired("R5", k, r[k], expected.get(k), k)
    return errs


def evaluate(rec: dict) -> list[str]:
    def part(key):
        v = rec.get(key)
        return v if isinstance(v, dict) else {}
    stages = (
        ("R1", lambda: preflight(part("topology"))),
        ("R2", lambda: handoff(part("handoff"))),
        ("R4", lambda: checkpoint(part("checkpoint"), rec.get("install_path"))),
        ("R3", lambda: migration_gate(part("migration"))),
        ("R6", lambda: verifier(part("verifier"), rec.get("old_process_stopped_at"))),
        ("R5", lambda: read_back(part("read_back"), rec.get("upgrade_started_at"), part("expected"),
                                 part("migration").get("selected_runtime_version"))),
    )
    errs: list[str] = []
    for label, stage in stages:
        # A malformed reading is a failed reading: it never cuts off the rest of the report.
        try:
            errs += stage()
        except Exception as e:  # noqa: BLE001
            errs.append(f"{label} could not be checked: a reading is malformed ({type(e).__name__})")
    return errs


def main(argv: list[str]) -> int:
    if len(argv) != 2:
        print("Usage: python3 -I upgrade_gate.py RECORD.json", file=sys.stderr)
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
    print("PASS upgrade record: consistent, paths checked on this host (not proof that it is true)" if not errs else f"{len(errs)} problem(s): the upgrade is not complete")
    return 1 if errs else 0


if __name__ == "__main__":
    sys.exit(main(sys.argv))
