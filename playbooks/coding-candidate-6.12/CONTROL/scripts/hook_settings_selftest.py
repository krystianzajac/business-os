#!/usr/bin/env python3
"""Self-test of a project's Claude Code guard hooks and the settings file that installs them.

    hook_settings_selftest.py --settings .claude/settings.json --pins .playbook/hook_pins.json
                              [--project-dir DIR] [--host --claude-version X.Y.Z --host-settings FILE ...]

Scope: PreToolUse command hooks in exec form, on macOS and Linux. Other events, handler types and Windows behave
differently (see the hooks reference) and are refused by the pins check, not silently passed.

Phase 1, static. Nothing is started. Every check runs, and any problem ends the test here with exit 1:
  - the pins file has the exact documented shape, and every guarded event has at least one guard;
  - the settings file's top-level keys are pinned; "disableAllHooks" is never set; an "env" block holds only pinned
    keys, every value a string, and never a key that changes how a shell or interpreter starts (RISKY_ENV);
  - "hooks" holds only guarded events; each guarded event is a list of groups that maps one to one, in order, onto
    its pinned guards: each group is exactly {"matcher", "hooks"} with one handler; the matcher and handler match
    the pin exactly, plus "onFailure": "block" and a whole-number "timeout" from 1 to the pinned "max_timeout";
  - in --host mode: --claude-version is given and is at least 2.1.295, and every --host-settings file (user, local)
    exists and sets neither "disableAllHooks" nor a risky env variable.

Phase 2, probes. Only when phase 1 found nothing. Each guard is started as Claude Code starts an exec form hook,
with the settings' env block, a fresh empty HOME and no other environment, in the project folder:
  - every pinned deny probe is denied: exit 2, or exit 0 with JSON whose hookSpecificOutput names the event and
    sets "permissionDecision": "deny";
  - every pinned allow probe is allowed: exit 0 with no decision, or with "permissionDecision": "allow";
    "ask" and "defer" are neither, so they fail a deny probe and an allow probe alike;
  - every malformed payload in MALFORMED is denied, as above.
Run it only on a fixture or CI checkout with synthetic data and no credentials: phase 2 runs the project's scripts.

PASS needs a complete probe record for every pinned guard. The report lists each record and the counts of guards
pinned, matched and probed. Exit 0: PASS. Exit 1: anything else, including the test's own error (it fails closed).
It is a check of configuration, not a security boundary.
"""
from __future__ import annotations

import argparse
import json
import os
import subprocess
import sys
import tempfile
from pathlib import Path

MIN_VERSION = (2, 1, 295)
SUPPORTED_EVENTS = ("PreToolUse",)
RISKY_ENV = frozenset({
    "BASH_ENV", "ENV", "SHELLOPTS", "BASHOPTS", "PS4", "PROMPT_COMMAND", "ZDOTDIR", "IFS", "PATH", "SHELL", "HOME",
    "NODE_OPTIONS", "NODE_PATH", "PYTHONPATH", "PYTHONSTARTUP", "PYTHONHOME", "PYTHONINSPECT", "PYTHONWARNINGS",
    "PERL5OPT", "PERL5LIB", "RUBYOPT", "RUBYLIB", "LD_PRELOAD", "LD_LIBRARY_PATH", "DYLD_INSERT_LIBRARIES",
    "DYLD_LIBRARY_PATH", "GIT_CONFIG_PARAMETERS", "CLAUDE_PROJECT_DIR",
})
MALFORMED = (b"", b"not json", b"[]", b"null", b"{}", b'{"tool_name": "Bash"}',
             b'{"tool_name": "Bash", "tool_input": "x"}', b'{"tool_name": 7, "tool_input": {}}', b"\xff\xfe\x00")
PIN_KEYS = {"settings_keys", "env_keys", "guarded_events", "guards"}
GUARD_KEYS = {"event", "matcher", "handler", "max_timeout", "deny_probes", "allow_probes"}
GROUP_KEYS = {"matcher", "hooks"}
HANDLER_EXTRA = {"timeout", "onFailure"}


class Stop(Exception):
    pass


def load_json(path: Path, what: str):
    try:
        return json.loads(path.read_text(encoding="utf-8"))
    except (OSError, ValueError) as exc:
        raise Stop(f"{what} {path.name} cannot be read as JSON ({exc.__class__.__name__})")


def is_str_list(x) -> bool:
    return isinstance(x, list) and all(isinstance(i, str) for i in x)


def probe_ok(p) -> bool:
    return isinstance(p, dict) and isinstance(p.get("tool_name"), str) and isinstance(p.get("tool_input"), dict)


def pin_problems(pins) -> list:
    if not isinstance(pins, dict) or set(pins) != PIN_KEYS:
        return [f"pins: keys must be exactly {sorted(PIN_KEYS)}"]
    out = []
    if not is_str_list(pins["settings_keys"]) or not is_str_list(pins["env_keys"]):
        out.append("pins: settings_keys and env_keys must be lists of strings")
    for key in set(pins["env_keys"] if is_str_list(pins["env_keys"]) else []) & RISKY_ENV:
        out.append(f"pins: env key {key} can never be pinned")
    ev = pins["guarded_events"]
    if not is_str_list(ev) or not ev or len(set(ev)) != len(ev):
        return out + ["pins: guarded_events must be a non-empty list of distinct events"]
    for e in ev:
        if e not in SUPPORTED_EVENTS:
            out.append(f"pins: event {e} is not supported by this self-test")
    guards = pins["guards"]
    if not isinstance(guards, list) or not guards:
        return out + ["pins: no guard is pinned; a self-test with nothing to test cannot pass"]
    for i, g in enumerate(guards):
        tag = f"pins guard {i}"
        if not isinstance(g, dict) or set(g) != GUARD_KEYS:
            out.append(f"{tag}: keys must be exactly {sorted(GUARD_KEYS)}")
            continue
        if g["event"] not in ev:
            out.append(f"{tag}: event {g['event']!r} is not a guarded event")
        if not isinstance(g["matcher"], str) or not g["matcher"]:
            out.append(f"{tag}: matcher must be a non-empty string")
        h = g["handler"]
        if not (isinstance(h, dict) and set(h) == {"type", "command", "args"} and h["type"] == "command"
                and isinstance(h["command"], str) and h["command"] and is_str_list(h["args"])):
            out.append(f"{tag}: handler must be an exec form command hook: exactly type, command and args")
        if not (type(g["max_timeout"]) is int and 1 <= g["max_timeout"] <= 60):
            out.append(f"{tag}: max_timeout must be a whole number from 1 to 60")
        for kind in ("deny_probes", "allow_probes"):
            if not (isinstance(g[kind], list) and g[kind] and all(probe_ok(p) for p in g[kind])):
                out.append(f"{tag}: {kind} must be a non-empty list of objects with tool_name and tool_input")
    for e in ev:
        if not any(isinstance(g, dict) and g.get("event") == e for g in guards):
            out.append(f"pins: guarded event {e} has no guard")
    return out


def env_problems(where: str, settings: dict, allowed) -> list:
    """allowed: the pinned env keys, or None where env keys are not pinned (host files)."""
    out = []
    if "disableAllHooks" in settings:
        out.append(f"{where}: disableAllHooks is set; it must be absent")
    env = settings.get("env", {})
    if not isinstance(env, dict):
        return out + [f"{where}: env is not an object"]
    for key in sorted(env):
        if not isinstance(env[key], str):
            out.append(f"{where}: env value of {key} is not a string")
        if key in RISKY_ENV:
            out.append(f"{where}: env sets {key}, which changes how a hook starts")
        elif allowed is not None and key not in allowed:
            out.append(f"{where}: env key {key} is not pinned")
    return out


def settings_problems(settings, pins: dict) -> list:
    if not isinstance(settings, dict):
        return ["settings: not a JSON object"]
    out = [f"settings: top-level key {k} is not pinned" for k in sorted(set(settings) - set(pins["settings_keys"]))]
    out += env_problems("settings", settings, set(pins["env_keys"]))
    hooks = settings.get("hooks")
    if not isinstance(hooks, dict):
        return out + ["settings: hooks is missing or not an object"]
    for event in sorted(set(hooks) - set(pins["guarded_events"])):
        out.append(f"settings: hooks event {event} is not pinned")
    for event in pins["guarded_events"]:
        want = [g for g in pins["guards"] if g["event"] == event]
        groups = hooks.get(event)
        if not isinstance(groups, list):
            out.append(f"{event}: missing or not a list; {len(want)} guard(s) pinned")
            continue
        if len(groups) != len(want):
            out.append(f"{event}: {len(groups)} group(s) in settings, {len(want)} pinned")
        for i, (grp, pin) in enumerate(zip(groups, want)):
            tag = f"{event}[{i}]"
            if not isinstance(grp, dict) or set(grp) != GROUP_KEYS:
                out.append(f"{tag}: group keys must be exactly matcher and hooks")
                continue
            if grp["matcher"] != pin["matcher"]:
                out.append(f"{tag}: matcher {grp['matcher']!r} is not the pinned {pin['matcher']!r}")
            if not isinstance(grp["hooks"], list) or len(grp["hooks"]) != 1:
                out.append(f"{tag}: group must hold exactly one handler")
                continue
            h = grp["hooks"][0]
            if not isinstance(h, dict):
                out.append(f"{tag}: handler is not an object")
                continue
            for key in sorted(set(h) - set(pin["handler"]) - HANDLER_EXTRA):
                out.append(f"{tag}: field {key} is not pinned")
            for key, value in pin["handler"].items():
                if h.get(key) != value:
                    out.append(f"{tag}: {key} does not match the pinned value exactly")
            if h.get("onFailure") != "block":
                out.append(f"{tag}: onFailure is not \"block\"; a crash or timeout lets the call through")
            t = h.get("timeout")
            if not (type(t) is int and 1 <= t <= pin["max_timeout"]):
                out.append(f"{tag}: timeout must be a whole number from 1 to {pin['max_timeout']}")
    return out


def version_problem(text) -> list:
    if text is None:
        return ["host: --claude-version is required; give the output of `claude --version`"]
    try:
        parts = tuple(int(p) for p in text.strip().split()[0].split(".")[:3])
    except (ValueError, IndexError):
        return [f"host: cannot read version {text!r}"]
    return [] if parts >= MIN_VERSION else [f"host: version {text.strip()} is older than 2.1.295; onFailure is ignored"]


def host_problems(files: list, version) -> list:
    out = version_problem(version)
    if not files:
        out.append("host: list every settings file in use with --host-settings (user, local)")
    for f in files:
        if not f.is_file():
            out.append(f"host: settings file {f.name} not found")
            continue
        try:
            data = load_json(f, "host settings")
        except Stop as exc:
            out.append(f"host: {exc}")
            continue
        out += env_problems(f.name, data, None) if isinstance(data, dict) else [f"host: {f.name} is not an object"]
    return out


def run(handler: dict, payload: bytes, project: Path, env_block: dict, home: str, timeout: int):
    env = {"PATH": "/usr/bin:/bin:/usr/local/bin:/opt/homebrew/bin", "HOME": home, "CLAUDE_PROJECT_DIR": str(project)}
    env.update({k: str(v) for k, v in env_block.items()})
    sub = lambda s: s.replace("${CLAUDE_PROJECT_DIR}", str(project))
    argv = [sub(handler["command"])] + [sub(a) for a in handler["args"]]
    try:
        r = subprocess.run(argv, input=payload, capture_output=True, cwd=str(project), env=env,
                           timeout=timeout, start_new_session=True)
    except subprocess.TimeoutExpired:
        return None, b""
    except OSError:
        return 127, b""
    return r.returncode, r.stdout


def verdict(rc, stdout: bytes, event: str) -> str:
    """deny, allow, or a reason it is neither."""
    if rc is None:
        return "timed out"
    if rc == 2:
        return "deny"
    if rc != 0:
        return f"exit {rc}"
    text = stdout.decode("utf-8", "replace").strip()
    if not text.startswith("{"):
        return "allow"
    try:
        out = json.loads(text)
    except ValueError:
        return "invalid JSON"
    hso = out.get("hookSpecificOutput") if isinstance(out, dict) else None
    if hso is None:
        return "allow"
    if not isinstance(hso, dict) or hso.get("hookEventName") != event:
        return "JSON names the wrong event"
    decision = hso.get("permissionDecision")
    if decision is None or decision == "allow":
        return "allow"
    if decision in ("deny", "ask", "defer"):
        return decision  # only an explicit deny denies; ask and defer are neither deny nor allow
    return f"unknown permissionDecision {decision!r}"


def probe(settings: dict, pins: dict, project: Path):
    """Phase 2. Returns (problems, records); one record per pinned guard."""
    problems, records = [], []
    env_block = settings.get("env", {})
    with tempfile.TemporaryDirectory(prefix="hookselftest-home-") as home:
        for event in pins["guarded_events"]:
            want = [g for g in pins["guards"] if g["event"] == event]
            for j, pin in enumerate(want):
                h = settings["hooks"][event][j]["hooks"][0]
                tag = f"{event}[{j}]"
                ran = lambda payload: verdict(*run(h, payload, project, env_block, home, h["timeout"]), event)
                counts = {"deny": 0, "allow": 0, "malformed": 0}
                for n, p in enumerate(pin["deny_probes"]):
                    v = ran(json.dumps(dict(p, hook_event_name=event, session_id="selftest", cwd=str(project))).encode())
                    if v == "deny":
                        counts["deny"] += 1
                    else:
                        problems.append(f"{tag}: deny probe {n} ({p['tool_name']}) was not denied: {v}")
                for n, p in enumerate(pin["allow_probes"]):
                    v = ran(json.dumps(dict(p, hook_event_name=event, session_id="selftest", cwd=str(project))).encode())
                    if v == "allow":
                        counts["allow"] += 1
                    else:
                        problems.append(f"{tag}: allow probe {n} ({p['tool_name']}) was not allowed: {v}")
                for n, bad in enumerate(MALFORMED):
                    v = ran(bad)
                    if v == "deny":
                        counts["malformed"] += 1
                    else:
                        problems.append(f"{tag}: malformed payload {n} was not denied: {v}")
                records.append((tag, pin["matcher"], counts, len(pin["deny_probes"]), len(pin["allow_probes"])))
    return problems, records


def main(argv=None) -> int:
    ap = argparse.ArgumentParser(description="Self-test of Claude Code guard hooks and their settings file.")
    ap.add_argument("--settings", required=True, type=Path)
    ap.add_argument("--pins", required=True, type=Path)
    ap.add_argument("--project-dir", type=Path, default=Path.cwd())
    ap.add_argument("--host", action="store_true", help="host qualification: version and host files required")
    ap.add_argument("--host-settings", type=Path, action="append", default=[])
    ap.add_argument("--claude-version")
    a = ap.parse_args(argv)
    try:
        pins = load_json(a.pins, "pins")
        settings = load_json(a.settings, "settings")
        static = pin_problems(pins)
        if not static:
            static = settings_problems(settings, pins)
        if a.host or a.claude_version is not None or a.host_settings:
            static += host_problems(a.host_settings, a.claude_version)
        if static:
            for p in static:
                print("FAIL: " + p)
            print(f"FAIL: {len(static)} static problem(s); no handler was started")
            return 1
        problems, records = probe(settings, pins, a.project_dir.resolve())
    except Stop as exc:
        print(f"FAIL: {exc}; no handler was started")
        return 1
    except Exception as exc:  # the self-test fails closed
        print(f"FAIL: self-test error ({exc.__class__.__name__}: {exc})")
        return 1
    pinned = len(pins["guards"])
    complete = [r for r in records if r[2] == {"deny": r[3], "allow": r[4], "malformed": len(MALFORMED)}]
    for tag, matcher, c, nd, na in records:
        print(f"PROBED {tag} matcher={matcher}: deny {c['deny']}/{nd}, allow {c['allow']}/{na}, "
              f"malformed denied {c['malformed']}/{len(MALFORMED)}")
    for p in problems:
        print("FAIL: " + p)
    counts = f"guards pinned {pinned}, matched {pinned}, probed {len(records)}, complete {len(complete)}"
    if problems or len(records) != pinned or len(complete) != pinned or pinned == 0:
        print(f"FAIL: {counts}")
        return 1
    print(f"PASS: {counts}")
    return 0


if __name__ == "__main__":
    sys.exit(main())
