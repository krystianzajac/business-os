#!/usr/bin/env python3
"""Best-effort Claude Code PreToolUse guard for OBVIOUS mistakes.

Read one JSON event on stdin. Exit 0 to continue; exit 2 to deny.
This is NOT credential isolation, a shell parser or tamper-proof control.
Tools, paths and shell indirection can bypass string matching; agents sharing
an OS identity could also change the hook. Use isolated user/container and
independently protected CI for actual security boundaries.
"""
import json
import re
import sys

# Narrow signals with a low false-positive rate; NOT comprehensive.
PRIVATE_PATH = re.compile(
    r"(?i)(?:^|[/\\\s'\"])(?:\.ssh(?:[/\\]|$)|\.aws(?:[/\\]|$)|"
    r"\.config[/\\]op(?:[/\\]|$)|\.env(?:\.[\w-]+)?(?:$|[\\\s'\";]))|"
    r"[/\\]Library[/\\]Keychains(?:[/\\]|$)|"
    r"(?:^|[/\\])1password(?:[/\\]|$)"
)
DANGEROUS_COMMANDS = (
    re.compile(r"\bgit\s+reset\s+--hard\b", re.I),
    re.compile(r"\bgit\s+push\s+(?:[^\n]*\s)?(?:--force(?:-with-lease)?|-f)(?:\s|$)", re.I),
    re.compile(r"\brm\s+-[a-zA-Z]*[rf][a-zA-Z]*\s+[/~]", re.I),
    re.compile(r"\b(?:op\s+(?:read|item|get)|security\s+find-(?:generic|internet)-password)\b", re.I),
)


def contains_private_path(value):
    # Public template examples are intentionally readable during normal setup.
    value = re.sub(r"\.env\.(?:example|sample|template)\b", ".public_env_template", value, flags=re.I)
    return bool(PRIVATE_PATH.search(value))


def decide(event):
    # Malformed known-tool events must not silently fall through as "allowed".
    if not isinstance(event, dict):
        raise ValueError("hook event must be a JSON object")
    tool = event.get("tool_name")
    arg = event.get("tool_input")
    if not isinstance(tool, str) or not tool or not isinstance(arg, dict):
        raise ValueError("tool_name and object tool_input are required")
    if tool in ("Read", "Write", "Edit", "MultiEdit"):
        value = arg.get("file_path")
        if not isinstance(value, str) or not value:
            raise ValueError(f"{tool} event missing file_path")
        if contains_private_path(value):
            return f"refusing obvious private-path access via {tool}"
    if tool in ("Glob", "Grep"):
        value = arg.get("path")
        if value is not None and not isinstance(value, str):
            raise ValueError(f"{tool} event has invalid search path")
        if value and contains_private_path(value):
            return f"refusing obvious private-path search via {tool}"
    if tool == "Bash":
        cmd = arg.get("command")
        if not isinstance(cmd, str) or not cmd:
            raise ValueError("Bash event missing command")
        if contains_private_path(cmd):
            return "refusing obvious credential access in shell command"
        if any(pattern.search(cmd) for pattern in DANGEROUS_COMMANDS):
            return "refusing obvious destructive/privileged shell action"
    return None


def main():
    try:
        event = json.load(sys.stdin)
        reason = decide(event)
    except Exception as exc:
        print(f"pretool_guard could not parse event: {exc}", file=sys.stderr)
        return 2
    if reason:
        print(reason, file=sys.stderr)
        return 2
    return 0


if __name__ == "__main__":
    sys.exit(main())
