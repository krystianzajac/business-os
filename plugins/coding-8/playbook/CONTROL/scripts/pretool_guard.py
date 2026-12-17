#!/usr/bin/env python3
"""Best-effort Claude Code PreToolUse guard for OBVIOUS mistakes.

Read one JSON event on stdin. Exit 0 to continue; exit 2 to deny.
This is NOT credential isolation, a shell parser or tamper-proof control.
Tools, paths and shell indirection can bypass string matching; agents sharing
an OS identity could also change the hook. Use isolated user/container and
independently protected CI for actual security boundaries.

Shell commands are read as text, never run. The guard reads quotes, escapes, ANSI-C quotes ($'\x67it'), brace lists, line
breaks and comments the way bash does, and also with every quote ignored; it follows an expansion, a glob, a substitution, an
alias or function defined in the same text, env/xargs/sh -c/eval and the text such a program runs. It refuses what it cannot read
(an expansion that could supply a force flag, a subcommand or a path; a shell that takes its commands from a pipe or a process
substitution; a control character; incomplete text: an unclosed quote, $(, backtick, ${, <( or heredoc, or a trailing pipe or &&,
which exits 2 with "incomplete shell text"). Still missed, among others: a script or another program that does the same (find -delete,
python, a copied or linked git, a configured git alias set in another call); a command, flag or path held in a variable, an
alias or a file made by an earlier call; text made at run time (printf or echo -e escapes, base64) unless it goes into a shell
by a pipe, which is refused; relative paths for rm (`..`, `.`, `*`); remote branches deleted or mirrored (git push --delete,
--mirror, :ref); other security and op subcommands; and a new form of a command in text that cannot be parsed.

Trade-off, stated plainly: when in doubt the guard refuses, so it also refuses some harmless text. Text with a pipe, a file, an
expansion or a substitution ($x, $(...), backticks), an ANSI-C quote, a backslash before a line break, a heredoc, an alias or
function definition, or a comment mark over several lines is judged with its quotes ignored: nothing in it is trusted as "only a
search or a message", so it may be refused if it merely names a refused command. Refused although harmless: git push or git
reset with an argument that is an expansion (git push origin "$(git branch --show-current)": write the branch, or HEAD); rm -rf
or rm with a path that starts with a variable or a substitution (rm -rf "$DIR/x": use a literal relative path); a word that
spells .env, .ssh, .aws or ~/.config/op, also inside a message, and a glob that could match one of them (.e*); a shell that reads
a pipe (cat x | bash); xargs with git push, git reset or rm -r; git -c alias.x or remote.x.push; a text with a NUL or another
control character; a multi-line call whose heredoc body contains punctuation, followed by a pipe in the same call. Send each command as its own single-line call (a file write and the command that uses it as separate calls), and write a commit message to a file (git commit -F FILE).

Connector (MCP) tools: `--connectors FILE` names the project's list of allowed
tools. Without a readable list, every connector call that arrives is denied.
"""
import json
import re
import sys
from fnmatch import fnmatchcase

# Narrow signals with a low false-positive rate; NOT comprehensive.
ENDS = r"(?=$|[\s'\";|&<>(),`\\])"                  # what may follow a name that is a whole word
HIDDEN_PATH = re.compile(                           # dot files and folders of credentials
    r"(?i)(?<![\w.-])(?:\.ssh(?:[/\\]|" + ENDS + r")|\.aws(?:[/\\]|" + ENDS + r")|"
    r"\.config[/\\]op(?:[/\\]|" + ENDS + r")|\.env(?:\.[\w-]+)?" + ENDS + r")"
)
PRIVATE_PATH = re.compile(
    HIDDEN_PATH.pattern + r"|[/\\]Library[/\\]Keychains(?:[/\\]|$)|(?:^|[/\\])1password(?:[/\\]|$)", re.I
)
PRIVATE_NAMES = (".ssh", ".aws", ".env")            # a glob that starts with a dot and could name one of these is refused
DANGEROUS_COMMANDS = (
    re.compile(r"\bgit\s+reset\s+--hard\b", re.I),
    re.compile(r"\bgit\s+push\s+(?:[^\n]{0,300}\s)?(?:--force(?:-with-lease)?|-f)(?:\s|$)", re.I),
    re.compile(r"\brm\s+-[a-zA-Z]*[rf][a-zA-Z]*\s+[/~]", re.I),
    re.compile(r"\b(?:op\s+(?:read|item|get)|security\s+find-(?:generic|internet)-password)\b", re.I),
)

# Options that take the next word as their value, so that the subcommand after them is found.
VALUED = {
    "git": {"-C", "-c", "--git-dir", "--work-tree", "--namespace", "--config-env", "--attr-source", "--super-prefix"},
    "op": {"--account", "--config", "--encoding", "--format", "--session"},
    "security": {"-p"},
    "rm": set(),
}
FAMILY = tuple(VALUED)                              # the programs that have a refused form
OP_SECRETS = {"read", "item", "items", "get", "document", "documents", "inject", "run"}
SECURITY_SECRETS = {"find-generic-password", "find-internet-password", "dump-keychain", "export"}
GIT_CONFIG = re.compile(r"(?i)^(?:alias\.|remote\.[^=\s]*\.push)")   # git -c alias.x=..., or a configured force refspec
SHELLS = {"sh", "bash", "zsh", "dash", "ksh", "eval"}
RG_RUNS = ("--pre", "--hostname-bin")               # options of rg that run a program
MAY_RUN_TEXT = re.compile(r"[|<>`$]")               # a pipe, a file, a substitution or an expansion can turn quoted text into a command
# Text that bash reads differently from the lexer below: an ANSI-C quote $'..', a backslash before a line break, a
# heredoc (<<, not <<<), or a comment mark in text of several lines. Its quotes cannot be trusted, so nothing in it is dropped.
LEXER_MAY_DIFFER = re.compile(r"\$'|\\[\r\n]|(?<!<)<<(?!<)|#[^\r\n]*[\r\n]|[\r\n][^\r\n]*#")
CONTROL = re.compile(r"[\x00-\x08\x0b-\x1f\x7f]")   # a NUL or another control character: a shell may drop it and join the text around it
LINES = "\n\u2028\u2029\u0085"                    # bash does not end a line at the last three, but a guard that reads them as one is safe
SEPARATORS = re.compile(r"[;&|()<>`\r\n\u2028\u2029\u0085]")
IFS = re.compile(r"\$\{IFS[^}]*\}|\$IFS(?![A-Za-z0-9_])")
EXPANSION = re.compile(r"\$\{[^}]*\}|\$[A-Za-z_]\w*|\$[0-9@*#?!$-]|\$|`")
BRACE = re.compile(r"\{[^{}]*(?:,|\.\.)[^{}]*\}")
GLOB = re.compile(r"[*?\[]")
DEFINES = re.compile(r"(?:^|[;&|\n({]|\bfunction)\s*([\w.:+-]+)\s*\(\s*\)|\bfunction\s+([\w.:+-]+)|\balias\b")
FORCE = re.compile(r"-[a-zA-Z]*f[a-zA-Z]*")           # a short option with f among its letters
RUNS_TEXT = re.compile(r"[\s{}$`;&|()<>*?\[\\'\"]")        # a word that is more than a plain name or path: a program may run it as commands
LIMIT = 256                                         # most words that might be a refused program, in one command


class Word(str):
    """One word of a command. `live`: it holds an expansion ($x, $(..), backticks) whose value is not known. `bare`: one of them
    is not in quotes, so it could also split into several words. `glob`: it holds a glob character outside quotes."""
    live = bare = glob = False


def word(text, live=False, bare=False, glob=False):
    made = Word(text)
    made.live, made.bare, made.glob = live, bare, glob
    return made


ANSI = {"n": "\n", "t": "\t", "r": "\r", "a": "\a", "b": "\b", "e": "\x1b", "E": "\x1b", "f": "\f", "v": "\v", "\\": "\\", "'": "'", '"': '"', "?": "?"}
ANSI_CODE = re.compile(r"x[0-9a-fA-F]{1,2}|u[0-9a-fA-F]{1,4}|U[0-9a-fA-F]{1,8}|[0-7]{1,3}|c.", re.S)


def ansi_c(text, i):
    """The text of an ANSI-C quote $'..' that starts at text[i], and where it ends. Raises ValueError when it does not close."""
    out = []
    while i < len(text):
        c = text[i]
        if c == "'":
            return "".join(out), i + 1
        if c == "\\" and i + 1 < len(text):
            d = text[i + 1]
            code = None if d in ANSI else ANSI_CODE.match(text, i + 1)
            if d in ANSI:
                out.append(ANSI[d])
                i += 2
            elif code:
                t = code.group(0)
                out.append(chr(int(t[1:], 16)) if t[0] in "xuU" else chr(ord(t[1]) & 31) if t[0] == "c" else chr(int(t, 8) & 255))
                i += 1 + len(t)
            else:
                out.append("\\" + d)
                i += 2
            continue
        out.append(c)
        i += 1
    raise ValueError("an ANSI-C quote does not close")


def braces(text, budget=LIMIT):
    """The words that bash makes of one word that holds a brace list, such as {git,push} or -{f,x}; [text] if it has none."""
    if text.count(",") > 10:
        return [text]                               # too many to expand; the caller treats the word as unknown
    start = 0
    while True:
        i = text.find("{", start)
        if i < 0:
            return [text]
        start = i + 1
        if i and text[i - 1] == "$":
            continue
        depth, commas, close = 0, [], -1
        for j in range(i, len(text)):
            if text[j] == "{":
                depth += 1
            elif text[j] == "}":
                depth -= 1
                if depth == 0:
                    close = j
                    break
            elif text[j] == "," and depth == 1:
                commas.append(j)
        if close < 0 or not commas:
            continue
        out, prev = [], i + 1
        for k in commas + [close]:
            out += braces(text[:i] + text[prev:k] + text[close + 1:], budget)
            prev = k + 1
            if len(out) > budget:
                return [text]
        return out


def simple_commands(text, comments=False):
    """The words of each simple command, read as bash reads quotes, escapes, ANSI-C quotes, brace lists and the words that
    stand in for a substitution. With `comments`, a # that starts a word also starts a comment, as it does in a script.
    Raises ValueError when a quote does not close."""
    commands, current, stack = [], [], []           # stack: where a $( or a backtick will return to, and a ( that is not one
    buf, plain, state = [], [], {"live": False, "bare": False, "started": False}

    def put(char, quoted=False, live=False, bare=False):
        buf.append(char)
        plain.append("\0" if quoted else char)
        state["started"] = True
        state["live"] |= live
        state["bare"] |= bare

    def flush():
        if state["started"]:
            joined, unquoted = "".join(buf), "".join(plain)
            parts = braces(joined) if BRACE.search(unquoted) else [joined]
            unknown = len(parts) == 1 and bool(BRACE.search(unquoted))
            for part in parts:
                current.append(word(part, state["live"] or unknown, state["bare"] or unknown, bool(GLOB.search(unquoted))))
        buf.clear(), plain.clear()
        state.update(live=False, bare=False, started=False)

    def cut():
        nonlocal current
        flush()
        if current:
            commands.append(current)
        current = []

    i, n = 0, len(text)
    while i < n:
        c = text[i]
        nxt = text[i + 1] if i + 1 < n else ""
        if c.isspace() and c not in LINES:
            flush()
        elif c == "#" and comments and not state["started"]:
            i = text.find("\n", i) if "\n" in text[i:] else n
            continue
        elif c == "\\":
            if nxt == "\n":
                pass
            elif nxt:
                put(nxt, quoted=True)
            else:
                put(c, quoted=True)
            i += 1 if nxt == "\n" or nxt else 0
        elif c == "'":
            end = text.find("'", i + 1)
            if end < 0:
                raise ValueError("a quote does not close")
            state["started"] = True
            for ch in text[i + 1:end]:
                put(ch, quoted=True)
            i = end
        elif c == '"' or (c == "$" and nxt == '"'):
            i += c == "$"
            state["started"] = True
            i += 1
            while True:
                if i >= n:
                    raise ValueError("a quote does not close")
                d = text[i]
                if d == '"':
                    break
                if d == "\\" and i + 1 < n and text[i + 1] in '$`"\\\n':
                    if text[i + 1] != "\n":
                        put(text[i + 1], quoted=True)
                    i += 2
                    continue
                put(d, quoted=True, live=d in "$`")
                i += 1
        elif c == "$" and nxt == "{":
            stack.append(("{", None))
            put("$", live=True, bare=True)
            put("{")
            i += 1
        elif c == "}" and stack and stack[-1][0] == "{":
            stack.pop()
            put(c)
        elif c == "$" and nxt == "'":
            decoded, i = ansi_c(text, i + 2)
            state["started"] = True
            for ch in decoded:
                put(ch, quoted=True)
            continue
        elif c == "`" and stack and stack[-1][0] == "`":
            cut()
            current = stack.pop()[1]
        elif c == "$" and nxt == "(" or c == "`":
            put("$", live=True, bare=True)          # the words of the substitution are separate commands; this stands in for its value
            flush()
            stack.append((c, current))
            current = []
            i += c == "$"
        elif c in ";&|<>" or c in LINES:
            cut()
        elif c == "(":
            cut()
            stack.append(("(", None))
        elif c == ")":
            cut()
            if stack:
                kind, outer = stack.pop()
                if kind == "$":
                    current = outer
        else:
            put(c, live=c == "$", bare=c == "$")
        i += 1
    cut()
    if stack:
        raise ValueError("a substitution, a group or ${ does not close")
    return commands


def ansi_decoded(text):
    """The text with each ANSI-C quote $'..' replaced by what it spells."""
    def spell(match):
        try:
            return ansi_c(match.group(1) + "'", 0)[0].replace("'", "").replace('"', "")
        except ValueError:
            return match.group(0)
    return re.sub(r"\$'((?:[^'\\]|\\.)*)'", spell, text, flags=re.S)


def loose_commands(text):
    """Every simple command that the text could hold under any reading of its quotes: quote and backslash characters are
    dropped (also with a backslash and line break read as a join), and the text is split at each separator and line break."""
    found = []
    joined = re.sub(r"\\\r?\n", "", text)
    for variant in (text, joined, ansi_decoded(text), ansi_decoded(joined)):
        for part in SEPARATORS.split(variant):
            words = []
            for raw in part.split():
                words += [word(w, live="$" in raw, bare="$" in raw, glob=bool(GLOB.search(raw)))
                          for w in braces(re.sub(r"[\\'\"$]", "", raw))]
            if words:
                found.append(words)
    return found


def names_of(candidate, aliases):
    """The refused programs that this word may name: it is one, or it is a defined alias or function, or it holds an expansion or a
    glob that could make one (a word such as $a, g?t or git${x}push; in zsh =git too)."""
    name = candidate.lstrip("=")
    if candidate in aliases:
        return list(FAMILY)
    if not (candidate.live or candidate.glob):
        name = name.rsplit("/", 1)[-1].lower()
        return [name] if name in FAMILY else []
    pattern = EXPANSION.sub("*", name).rsplit("/", 1)[-1].lower()
    return [f for f in FAMILY if fnmatchcase(f, pattern) or candidate.bare and pattern.startswith(f)]   # git${x}push: x may be a space


def risky_word(a):
    """An argument whose value is not known and could be an option or a path: it starts with an expansion, or with - or +."""
    return (a.live or a.glob) and a.startswith(("-", "+", "$", "`"))


def stops(program, args, unknown=False, appended=False, known=True):
    """Whether program with these arguments is a refused command. `unknown`: the program word is an expansion that may also
    supply the subcommand, so a force or a --hard flag anywhere after it is enough. `appended`: xargs or parallel adds
    arguments that are read from input, so a push, a reset or a recursive rm cannot be judged. `known`: the program word is spelled
    out. If it is an expansion or a glob, only a literal refused subcommand or flag counts: an expansion among its arguments is just data."""
    if any(GIT_CONFIG.match(a) for a in args) and program == "git":
        return True
    if program == "rm":
        flags = args[:args.index("--")] if "--" in args else args
        risky = any(re.fullmatch(r"-[a-z]*[rf][a-z]*", a, re.I) or len(a) > 2 and ("--recursive".startswith(a) or "--force".startswith(a))
                    or (known and a.bare and a.startswith(("$", "`"))) for a in flags)
        if appended and any(re.fullmatch(r"-[a-zA-Z]*[rR][a-zA-Z]*", a) or len(a) > 2 and "--recursive".startswith(a) for a in flags):
            return True
        return risky and any(a.startswith(("/", "~")) or (known and a.live and a.startswith(("$", "`"))) for a in args)
    if program == "op":
        return any(a in OP_SECRETS or known and (a.live or a.glob) for a in args)
    if program == "security":
        return any(a in SECURITY_SECRETS or known and (a.live or a.glob) for a in args)
    if unknown and any(a in ("--hard", "--har", "--ha", "--h") or FORCE.fullmatch(a) or a.startswith(("--force", "+")) for a in args):
        return True
    i = 0
    while i < len(args) and args[i].startswith("-"):
        if known and (args[i].live or args[i].glob):
            return True
        i += 2 if args[i] in VALUED[program] else 1
    sub, rest = "".join(args[i:i + 1]), args[i + 1:]
    if known and i < len(args) and (args[i].live or args[i].glob):
        return True                                 # the subcommand is not known
    if appended and sub in ("push", "reset"):
        return True
    if sub == "reset":
        return any(a in ("--hard", "--har", "--ha", "--h") or known and (a.live or a.glob) for a in rest)
    if sub == "push":
        return any(a.startswith(("--force", "+")) or len(a) > 2 and a.startswith("--") and "--force".startswith(a)
                   or FORCE.fullmatch(a) or known and risky_word(a) for a in rest)
    return False


def refuses(words, aliases, depth=0):
    """Whether a refused command stands anywhere in this one: after sudo, env, A=1, then, xargs, a function or an alias. A word that
    only might be a program (an expansion, a glob, an alias) counts only in command position: first, after A=1 or a wrapper."""
    count, appended, lead = 0, False, True
    for i, candidate in enumerate(words):
        base = candidate.rsplit("/", 1)[-1]
        appended = appended or base in ("xargs", "parallel")
        literal = not (candidate.live or candidate.glob or candidate in aliases)
        if literal or lead:
            for name in names_of(candidate, aliases):
                count += 1
                if count > LIMIT or stops(name, words[i + 1:], candidate.bare, appended, literal):  # too many words that might be a program is itself refused
                    return True
            if depth < 4 and candidate in aliases and refuses(aliases[candidate] + words[i + 1:], aliases, depth + 1):
                return True
        lead = lead and (candidate in LEADS or candidate.startswith("-") or bool(re.fullmatch(r"[A-Za-z_]\w*=.*|\d+", candidate)))
    return False


def alias_table(commands):
    """alias NAME=VALUE, read from the commands: NAME -> the words of VALUE."""
    table = {}
    for words in commands:
        for i, w in enumerate(words):
            if w == "alias":
                for a in words[i + 1:]:
                    name, _, value = a.partition("=")
                    if value and re.fullmatch(r"[\w.:+-]+", name):
                        try:
                            table[name] = [x for c in simple_commands(value) for x in c]
                        except ValueError:
                            table[name] = loose_commands(value)[0] if loose_commands(value) else []
    return table


def dangerous_command(text, nested=0):
    """The patterns above, plus the same commands in other forms. Only a search or a commit message may name one."""
    variants = [text]
    if "$" in text:
        variants += [IFS.sub(" ", text), EXPANSION.sub("", text), assigned(text)]   # ${IFS} for a space, an empty expansion, a variable set in the text
    return any(judged(v, nested) for v in dict.fromkeys(variants))


ASSIGN = re.compile(r"(?:^|[;&|(\n]|\bexport\s|\blocal\s)\s*([A-Za-z_]\w*)=('[^']*'|\"[^\"$`\\\\]*\"|[^\s;&|$`'\"()<>\\\\]*)")


def assigned(text):
    """The text with each variable that the text itself sets to a plain value replaced by that value."""
    values = {m.group(1): m.group(2).strip("'\"") for m in ASSIGN.finditer(text)}
    return re.sub(r"\$\{(\w+)\}|\$(\w+)", lambda m: values.get(m.group(1) or m.group(2), m.group(0)), text) if values else text


def judged(text, nested):
    if nested > 6:
        return False
    commands, failed = [], False
    for comments in (False, True) if "#" in text else (False,):
        try:
            commands += simple_commands(text, comments)
        except ValueError:
            failed = True
    defined = bool(DEFINES.search(text))
    aliases = alias_table(commands) if defined else {}      # from the lexed commands: the loose ones cut an alias value at its spaces
    if failed or defined or nested or MAY_RUN_TEXT.search(text) or LEXER_MAY_DIFFER.search(text):
        commands += loose_commands(text)    # judged as well as the lexed commands, and nothing is dropped
    else:
        rest = [w for w in commands if w[0] != "grep" and w[:2] != ["git", "commit"]
                and (w[0] != "rg" or any(a.startswith(RG_RUNS) for a in w))]
        if len(rest) < len(commands):
            commands, text = rest, " ; ".join(" ".join(w) for w in rest)
    if any(pattern.search(text) for pattern in DANGEROUS_COMMANDS):
        return True
    functions = {g for m in DEFINES.findall(text) for g in m if g} if defined else set()
    aliases = {**{f: [] for f in functions}, **aliases}
    for words in commands:
        if refuses(words, aliases) or reads_stdin_script(words, text):
            return True
        if any(RUNS_TEXT.search(w) and dangerous_command(re.sub(r"^(?:-{0,2}[\w.-]+=)?!?", "", w), nested + 1) for w in words
               if w != text):
            return True                         # a program that runs its text (eval, sh -c, env -S, watch, trap, an alias or an assignment)
    return False


LEADS = {"{", "!", "time", "command", "builtin", "exec", "nohup", "sudo", "doas", "env", "xargs", "then", "do", "else", "elif", "if", "while", "until",
         "nice", "stdbuf", "setsid", "timeout", "coproc"}     # words that may stand before a command and are not it


def reads_stdin_script(words, text):
    """A shell that takes its commands from a pipe or a file the text does not show: the commands cannot be checked."""
    i = 0
    while i < len(words) and (words[i] in LEADS or words[i].startswith("-") or re.fullmatch(r"[A-Za-z_]\w*=.*|\d+", words[i])):
        i += 1                                      # leading A=1, env, sudo, time, ...
    return (i < len(words) and ("|" in text or "<(" in text) and words[i].rsplit("/", 1)[-1] in (SHELLS - {"eval"}) | {"source", "."}
            and all(re.fullmatch(r"-[sexuvilo]*", a) for a in words[i + 1:]))


HEREDOC = re.compile(r"(?<!<)<<(?!<)-?[ \t]*(?:'([^'\n]+)'|\"([^\"\n]+)\"|\\?([A-Za-z_]\w*))")


def incomplete(text):
    """Why the text is not a complete shell command (an open quote, substitution, group, ${, heredoc or a trailing pipe or &&), or None."""
    try:
        simple_commands(text, "#" in text)
    except ValueError as exc:
        return "unclosed quote" if "quote" in str(exc) else "unclosed substitution, group or ${"
    lines = text.split("\n")
    for match in HEREDOC.finditer(text):
        end = match.group(1) or match.group(2) or match.group(3)
        after = text[match.end():].split("\n")[1:]
        if not any(line.strip("\t") == end or line == end for line in after):
            return "heredoc with no terminator line"
    last = lines[-1].rstrip() if lines[-1].strip() else next((l.rstrip() for l in reversed(lines) if l.strip()), "")
    if "#" not in last and re.search(r"(?:\|\||&&|\||\|&|\\)$", last):
        return "a trailing pipe, && or backslash"
    return None


def private_in_shell(cmd):
    """Credential locations named anywhere in a shell command, however its quotes, escapes, brace lists, globs or
    ANSI-C quotes spell them."""
    views, hidden = [], []
    for text in (cmd, ansi_decoded(cmd)):
        views += [text, re.sub(r"[\\'\"]", "", text), re.sub(r"[\\'\"]|\$\(\s*\)|``", "", text)]
    try:
        words = [w for c in simple_commands(cmd) for w in c]
    except ValueError:
        words = [w for c in loose_commands(cmd) for w in c]
    for w in words:
        hidden += [w, w.partition("=")[2]]
        if re.search(r"\s", w) and w != cmd and private_in_shell(w):
            return True                             # text that eval, sh -c or env -S runs
        if w.glob:
            parts = w.split("/")
            if any(p.startswith(".") and any(fnmatchcase(n, p) for n in PRIVATE_NAMES) for p in parts):
                return True
            if any(fnmatchcase(".config", a) and fnmatchcase("op", b) for a, b in zip(parts, parts[1:])):
                return True
    return any(contains_private_path(v) for v in views if v) or any(HIDDEN_PATH.search(re.sub(r"\.env\.(?:example|sample|template)\b", "", v, flags=re.I)) for v in hidden if v)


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
        if CONTROL.search(cmd):
            return "refusing obvious destructive/privileged shell action (a control character in the text)"
        if private_in_shell(cmd):
            return "refusing obvious credential access in shell command"
        if dangerous_command(cmd):
            return "refusing obvious destructive/privileged shell action"
        why = incomplete(cmd)
        if why:
            return f"refusing incomplete shell text: {why}; send the complete command"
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
