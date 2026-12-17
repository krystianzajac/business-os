#!/usr/bin/env python3
"""Best-effort Claude Code PreToolUse guard for OBVIOUS mistakes.

Read one JSON event on stdin. Exit 0 to continue; exit 2 to deny.
This is NOT credential isolation, a shell parser or tamper-proof control.
Tools, paths and shell indirection can bypass string matching; agents sharing
an OS identity could also change the hook. Use isolated user/container and
independently protected CI for actual security boundaries.

Shell commands are read as text, never run. Still missed, among others: a
script or another program that does the same (find -delete, python, an alias,
also one set with git -c alias.x=...);
a path, a flag or a command held in a variable; `..` and other relative paths;
encoded text (also `$'\\x67it'`); remote branches deleted or mirrored;
and a new form of a command in text that cannot be parsed.

Text with a pipe, a file or a substitution ($(...), backticks), an ANSI-C quote $'..', a backslash before a line break, a
heredoc, or a comment mark over several lines is also judged with its quotes ignored: nothing in it is trusted as "only
a search or a message". So the guard may refuse such text that merely names a refused command; send each command as its
own single-line call, and write a commit message to a file (git commit -F FILE).

Connector (MCP) tools: `--connectors FILE` names the project's list of allowed
tools. Without a readable list, every connector call that arrives is denied.
"""
import json
import re
import shlex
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

# Options that take the next word as their value, so that the subcommand after them is found.
VALUED = {
    "git": {"-C", "-c", "--git-dir", "--work-tree", "--namespace", "--config-env", "--attr-source"},
    "op": {"--account", "--config", "--encoding", "--format", "--session"},
    "security": {"-p"},
}
SHELLS = {"sh", "bash", "zsh", "dash", "ksh", "eval"}
RG_RUNS = ("--pre", "--hostname-bin")               # options of rg that run a program
MAY_RUN_TEXT = re.compile(r"[|<>`]|\$\(")           # a pipe, a file or a substitution can turn quoted text into a command
# Text that bash reads differently from the lexer below: an ANSI-C quote $'..', a backslash before a line break, a
# heredoc (<<, not <<<), or a comment mark in text of several lines. Its quotes cannot be trusted, so nothing in it is dropped.
LEXER_MAY_DIFFER = re.compile(r"\$'|\\[\r\n]|(?<!<)<<(?!<)|#[^\r\n]*[\r\n]|[\r\n][^\r\n]*#")
SEPARATORS = re.compile(r"[;&|()<>`{}\r\n]")


def simple_commands(text):
    """The words of each simple command. Raises ValueError when the quotes do not close."""
    lexer = shlex.shlex(text.replace("\\\n", ""), posix=True, punctuation_chars=";&|()<>`\n")
    lexer.whitespace, lexer.whitespace_split, lexer.commenters = " \t\r", True, ""
    found = [[]]
    for word in lexer:
        if word and not word.strip(";&|()<>`\n"):
            found.append([])
        else:
            found[-1].append(word)
    return [words for words in found if words]


def loose_commands(text):
    """Every simple command that the text could hold under any reading of its quotes: quote and backslash characters are
    dropped (also with a backslash and line break read as a join), and the text is split at each separator and line break."""
    found = []
    for variant in (text, re.sub(r"\\\r?\n", "", text)):
        for part in SEPARATORS.split(re.sub(r"[\\'\"$]", "", variant)):
            if part.split():
                found.append(part.split())
    return found


def stops(program, args):
    if program == "rm":
        flags = args[:args.index("--")] if "--" in args else args
        risky = any(re.fullmatch(r"-[a-z]*[rf][a-z]*", a, re.I) or len(a) > 2 and ("--recursive".startswith(a) or "--force".startswith(a)) for a in flags)
        return risky and any(a.startswith(("/", "~")) for a in args)
    if program not in VALUED:
        return False
    i = 0
    while i < len(args) and args[i].startswith("-"):
        i += 2 if args[i] in VALUED[program] else 1
    sub, rest = "".join(args[i:i + 1]), args[i + 1:]
    if program == "op":
        return sub in ("read", "item", "get")
    if program == "security":
        return sub in ("find-generic-password", "find-internet-password")
    return (sub == "reset" and any(a in ("--hard", "--har", "--ha") for a in rest)
            or sub == "push" and any(a.startswith(("--force", "+")) or re.fullmatch(r"-[a-zA-Z]*f[a-zA-Z]*", a) for a in rest))


def dangerous_command(text):
    """The patterns above, plus the same commands in other forms. Only a search or a commit message may name one."""
    try:
        commands = simple_commands(text)
    except ValueError:
        commands = []
    if MAY_RUN_TEXT.search(text) or LEXER_MAY_DIFFER.search(text):
        commands += loose_commands(text)    # judged as well as the lexed commands, and nothing is dropped
    else:
        rest = [w for w in commands if w[0] != "grep" and w[:2] != ["git", "commit"]
                and (w[0] != "rg" or any(a.startswith(RG_RUNS) for a in w))]
        if len(rest) < len(commands):
            commands, text = rest, " ; ".join(" ".join(w) for w in rest)
    if any(pattern.search(text) for pattern in DANGEROUS_COMMANDS):
        return True
    for words in commands:
        names = [w.rsplit("/", 1)[-1].lower() for w in words]
        if any(stops(name, words[i + 1:]) for i, name in enumerate(names)):     # anywhere: after sudo, env, A=1, then, xargs
            return True
        runs_text = SHELLS & set(names) or any(w.startswith(RG_RUNS) for w in words)
        if runs_text and any(dangerous_command(re.sub(r"^--[a-z-]+=", "", w)) for w in words if " " in w):
            return True
    return False


CONNECTOR_TOOL = re.compile(r"mcp__[A-Za-z0-9_.-]+__[A-Za-z0-9_.-]+")   # a full name: no wildcard
# Read as written: removing comments first would also remove what follows a quoted '--'. A comment may stand where a space may.
GAP = r"(?:\s|/\*(?:[^*]|\*(?!/))*\*/|--[^\n]*\n)"
COLUMN = r"""(?:[\w.$]|"[^"]*"|`[^`]*`|\[[^\]]*\]|\([^()]*\))+"""
SQL_CHANGE = re.compile((
    r"\b(?:insert_+into|delete_+from|merge_+into|truncate_+table|update\b[^;]{1,300}?\bset_*COLUMN_*=|"
    r"(?:create|alter|drop)_+(?:or_+replace_+)?(?:table|schema|database|view|index|function|role|user|policy|trigger|extension)\b|"
    r"(?:grant|revoke)_+(?:all|select|insert|update|delete|truncate|references|trigger|usage|execute|create|connect)\b[^;]{0,300}?\bon\b)"
).replace("_", GAP).replace("COLUMN", COLUMN), re.I)


def allowed_connectors(path):
    with open(path, encoding="utf-8") as handle:
        data = json.load(handle)
    names = data.get("allowed") if isinstance(data, dict) else None
    if not isinstance(names, list) or not all(isinstance(n, str) and CONNECTOR_TOOL.fullmatch(n) for n in names):
        raise ValueError("'allowed' must be a list of full connector tool names")
    return names


def texts(value):
    if isinstance(value, str):
        yield value
    elif isinstance(value, (dict, list)):
        for item in value.values() if isinstance(value, dict) else value:
            yield from texts(item)


def decide_connector(tool, arg, path):
    if path is None:
        return f"refusing connector tool {tool}: no list of allowed connector tools is set"
    try:
        names = allowed_connectors(path)
    except (OSError, ValueError) as exc:
        return f"refusing connector tool {tool}: cannot use the list of allowed connector tools ({exc})"
    if tool not in names:
        return f"refusing connector tool {tool}: it is not on this project's list of allowed connector tools"
    if any(SQL_CHANGE.search(text) for text in texts(arg)):
        return f"refusing an obvious database change through connector tool {tool}"
    return None


def contains_private_path(value):
    # Public template examples are intentionally readable during normal setup.
    value = re.sub(r"\.env\.(?:example|sample|template)\b", ".public_env_template", value, flags=re.I)
    return bool(PRIVATE_PATH.search(value))


def decide(event, connectors=None):
    # Malformed known-tool events must not silently fall through as "allowed".
    if not isinstance(event, dict):
        raise ValueError("hook event must be a JSON object")
    tool = event.get("tool_name")
    arg = event.get("tool_input")
    if not isinstance(tool, str) or not tool or not isinstance(arg, dict):
        raise ValueError("tool_name and object tool_input are required")
    if tool.startswith("mcp__"):
        return decide_connector(tool, arg, connectors)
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
        if dangerous_command(cmd):
            return "refusing obvious destructive/privileged shell action"
    return None


def main():
    try:
        args = sys.argv[1:]
        if args and (len(args) != 2 or args[0] != "--connectors"):
            raise ValueError("the only option is --connectors FILE")
        event = json.load(sys.stdin)
        reason = decide(event, args[1] if args else None)
    except Exception as exc:
        print(f"pretool_guard could not parse event: {exc}", file=sys.stderr)
        return 2
    if reason:
        print(reason, file=sys.stderr)
        return 2
    return 0


if __name__ == "__main__":
    sys.exit(main())
