#!/usr/bin/env python3
"""Self-test of a project's Claude Code guard hooks, run in CI and before a session starts.

    hook_settings_selftest.py --settings .claude/settings.json --pins .playbook/hook_pins.json
                              [--project-dir DIR] [--host-settings FILE ...] [--claude-version X.Y.Z]

It checks the settings file, not only the hook scripts. A guard can be switched off without its script changing.

1. Pinned top-level keys. Every key of the settings file is in the pins' "settings_keys". "disableAllHooks" set to
   true always fails. An "env" block may hold only the pinned "env_keys", and never a variable that changes how a
   shell or interpreter starts (BASH_ENV, NODE_OPTIONS, PYTHONPATH and the others in RISKY_ENV).
2. Pinned guards. On every guarded event, the matcher groups and handlers match the pins exactly: same matcher, same
   command, same args, no extra field. A script name alone is not enough: "<hook> || true", "true # <hook>" and
   "<hook>; exit 0" keep the name and can never deny. Each handler also sets "onFailure": "block" and a whole-number
   "timeout" from 1 to the pinned "max_timeout".
3. A known-deny probe. Each guard, started exactly as Claude Code starts it (exec form when "args" is set, otherwise
   "sh -c" with the command string as written), with the settings' env block applied, denies its pinned probe
   payload within its timeout: exit 2, or exit 0 with a JSON "permissionDecision": "deny".
4. Exit codes. On a fixed set of malformed payloads, each guard exits only 0 or 2. Any other exit is a failure that
   Claude Code lets through unless "onFailure" is "block".
5. Host files (--host-settings, for example the user and local settings files, which CI cannot see): none sets
   "disableAllHooks" or a risky env variable.
6. Version (--claude-version): at least 2.1.295, the first version with "onFailure".

Exit 0: every check passed. Exit 1: a check failed, or the test itself could not run (it fails closed).
It is a check of configuration, not a security boundary: an agent that can edit the settings file can also edit
the pins, so the pins and this script sit under protected review, and CI runs them from the base branch.
"""
from __future__ import annotations

import argparse
import json
import os
import subprocess
import sys
from pathlib import Path

MIN_VERSION = (2, 1, 295)
RISKY_ENV = frozenset({
    "BASH_ENV", "ENV", "SHELLOPTS", "BASHOPTS", "PS4", "PROMPT_COMMAND", "ZDOTDIR", "IFS", "PATH", "SHELL",
    "NODE_OPTIONS", "NODE_PATH", "PYTHONPATH", "PYTHONSTARTUP", "PYTHONHOME", "PYTHONINSPECT", "PYTHONWARNINGS",
    "PERL5OPT", "PERL5LIB", "RUBYOPT", "RUBYLIB", "LD_PRELOAD", "LD_LIBRARY_PATH", "DYLD_INSERT_LIBRARIES",
    "DYLD_LIBRARY_PATH", "GIT_CONFIG_PARAMETERS", "CLAUDE_PROJECT_DIR",
})
MALFORMED = (b"", b"not json", b"[]", b"null", b"{}", b'{"tool_name": "Bash"}',
             b'{"tool_name": "Bash", "tool_input": "x"}', b'{"tool_name": 7, "tool_input": {}}', b"\xff\xfe\x00")
HANDLER_EXTRA = {"timeout", "onFailure"}


def load_json(path: Path, what: str):
    try:
        return json.loads(path.read_text(encoding="utf-8"))
    except (OSError, ValueError) as exc:
        raise SystemExit(f"FAIL: {what} {path} cannot be read as JSON ({exc.__class__.__name__})")


def env_problems(where: str, settings: dict, allowed) -> list:
    """allowed: the pinned env keys, or None where env keys are not pinned (host files)."""
    out = []
    if settings.get("disableAllHooks") not in (None, False):
        out.append(f"{where}: disableAllHooks is set; every hook is off")
    env = settings.get("env", {})
    if not isinstance(env, dict):
        return out + [f"{where}: env is not an object"]
    for key in sorted(env):
        if key in RISKY_ENV:
            out.append(f"{where}: env sets {key}, which changes how a hook starts")
        elif allowed is not None and key not in allowed:
            out.append(f"{where}: env key {key} is not pinned")
    return out


def config_problems(settings: dict, pins: dict) -> list:
    out = []
    if not isinstance(settings, dict):
        return ["settings: not a JSON object"]
    for key in sorted(set(settings) - set(pins.get("settings_keys", []))):
        out.append(f"settings: top-level key {key} is not pinned")
    out += env_problems("settings", settings, set(pins.get("env_keys", [])))
    hooks = settings.get("hooks", {})
    if not isinstance(hooks, dict):
        return out + ["settings: hooks is not an object"]
    for event in pins["guarded_events"]:
        want = [g for g in pins["guards"] if g["event"] == event]
        have = hooks.get(event, [])
        flat = [(grp.get("matcher"), h) for grp in have if isinstance(grp, dict) for h in grp.get("hooks", [])] \
            if isinstance(have, list) else []
        if len(flat) != len(want):
            out.append(f"{event}: {len(flat)} handlers in settings, {len(want)} pinned")
        for i, (matcher, h) in enumerate(flat):
            pin = want[i] if i < len(want) else None
            tag = f"{event}[{i}]"
            if pin is None:
                continue
            if matcher != pin["matcher"]:
                out.append(f"{tag}: matcher {matcher!r} is not the pinned {pin['matcher']!r}")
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


def run(handler: dict, payload: bytes, project: Path, env_block: dict, timeout: int):
    env = {"PATH": os.environ.get("PATH", "/usr/bin:/bin"), "HOME": os.environ.get("HOME", "/"),
           "CLAUDE_PROJECT_DIR": str(project)}
    env.update({k: str(v) for k, v in env_block.items()})
    sub = lambda s: s.replace("${CLAUDE_PROJECT_DIR}", str(project))
    if "args" in handler:
        argv = [sub(handler["command"])] + [sub(a) for a in handler["args"]]
    else:
        argv = ["sh", "-c", handler["command"]]
    try:
        r = subprocess.run(argv, input=payload, capture_output=True, cwd=str(project), env=env,
                           timeout=timeout, start_new_session=True)
    except subprocess.TimeoutExpired:
        return None, b""
    except OSError:
        return 127, b""
    return r.returncode, r.stdout


def denied(rc, stdout: bytes) -> bool:
    if rc == 2:
        return True
    if rc != 0:
        return False
    try:
        out = json.loads(stdout.decode("utf-8"))
    except ValueError:
        return False
    hso = out.get("hookSpecificOutput") if isinstance(out, dict) else None
    return isinstance(hso, dict) and hso.get("permissionDecision") == "deny"


def live_handlers(settings: dict, event: str) -> list:
    groups = settings.get("hooks", {}).get(event, []) if isinstance(settings.get("hooks"), dict) else []
    return [h for g in groups if isinstance(g, dict) for h in g.get("hooks", [])] if isinstance(groups, list) else []


def probe_problems(settings: dict, pins: dict, project: Path) -> list:
    out = []
    env_block = settings.get("env", {}) if isinstance(settings.get("env", {}), dict) else {}
    for event in pins["guarded_events"]:
        live = live_handlers(settings, event)
        for j, pin in enumerate(g for g in pins["guards"] if g["event"] == event):
            tag = f"{event} guard {j}"
            # Probe what the settings file actually runs. Where it differs from the pin, check 2 has already failed.
            h = live[j] if j < len(live) and isinstance(live[j], dict) and isinstance(live[j].get("command"), str) \
                else pin["handler"]
            t = h.get("timeout")
            timeout = t if type(t) is int and 0 < t <= pin["max_timeout"] else pin["max_timeout"]
            payload = dict(pin["deny_probe"], hook_event_name=event, session_id="selftest", cwd=str(project))
            rc, stdout = run(h, json.dumps(payload).encode(), project, env_block, timeout)
            if rc is None:
                out.append(f"{tag}: the known-deny probe timed out")
            elif not denied(rc, stdout):
                out.append(f"{tag}: the known-deny probe was not denied (exit {rc})")
            for n, bad in enumerate(MALFORMED):
                rc, _ = run(h, bad, project, env_block, timeout)
                if rc not in (0, 2):
                    out.append(f"{tag}: malformed payload {n} gave exit {'timeout' if rc is None else rc}, not 0 or 2")
    return out


def version_problem(text: str) -> list:
    try:
        parts = tuple(int(p) for p in text.strip().split()[0].split(".")[:3])
    except (ValueError, IndexError):
        return [f"version: cannot read {text!r}"]
    return [] if parts >= MIN_VERSION else [f"version: {text.strip()} is older than 2.1.295; onFailure is ignored"]


def main(argv=None) -> int:
    ap = argparse.ArgumentParser(description="Self-test of Claude Code guard hooks and their settings file.")
    ap.add_argument("--settings", required=True, type=Path)
    ap.add_argument("--pins", required=True, type=Path)
    ap.add_argument("--project-dir", type=Path, default=Path.cwd())
    ap.add_argument("--host-settings", type=Path, action="append", default=[])
    ap.add_argument("--claude-version")
    a = ap.parse_args(argv)
    try:
        settings = load_json(a.settings, "settings")
        pins = load_json(a.pins, "pins")
        if not pins.get("guards") or not pins.get("guarded_events"):
            raise SystemExit("FAIL: pins list no guard; a self-test with nothing to test cannot pass")
        problems = config_problems(settings, pins)
        problems += probe_problems(settings if isinstance(settings, dict) else {}, pins, a.project_dir.resolve())
        for f in a.host_settings:
            if f.exists():
                host = load_json(f, "host settings")
                problems += env_problems(f.name, host, None) if isinstance(host, dict) else [f"{f.name}: not a JSON object"]
        if a.claude_version is not None:
            problems += version_problem(a.claude_version)
    except SystemExit as exc:
        print(exc.code if isinstance(exc.code, str) else "FAIL: stopped", file=sys.stderr)
        return 1
    except Exception as exc:  # the self-test fails closed
        print(f"FAIL: self-test error ({exc.__class__.__name__}: {exc})", file=sys.stderr)
        return 1
    for p in problems:
        print("FAIL: " + p)
    print("PASS" if not problems else f"FAIL: {len(problems)} problem(s)")
    return 0 if not problems else 1


if __name__ == "__main__":
    sys.exit(main())
