#!/usr/bin/env python3
"""Replay recorded inputs through two versions of a rule that can block work, and list every verdict that changed.

    replay_rule.py OLD.py NEW.py INPUTS [--bash] [--function decide] [--explained FILE]

OLD.py and NEW.py are the two versions of the rule, for example `git show REV:path > old.py`. Each defines a function
(`decide` by default) that takes one recorded input and returns None or "" to allow it, or a reason text to refuse it. A
function that raises counts as a refusal. INPUTS is a JSON Lines file, one recorded input per line (any JSON value; with
--bash a line that is a plain string is wrapped as a Bash tool event, which is what pretool_guard.py's `decide` reads). Each
rule gets its own deep copy of every input, so a rule that changes its argument cannot affect the other.

The inputs are only read as text and handed to the rule. This script runs no input, starts no program and opens no network
connection; it does load and run the two rule files, so give it only rules the team has reviewed, never a file from an
unknown source.

This script itself prints no recorded text: not the input, not the reason a rule gave. For each changed input it prints the
line number in INPUTS, a short id, the old and the new verdict ("allow", "refuse" or "refuse, other reason") and the reviewed
explanation. Everything that the command prints stays on the machine that holds the recording, as the rules it loads can print
too; the recorded inputs are never copied or published. In the change, write in your own words how many verdicts changed and why.

--explained FILE is a JSON object from an id in the report to a one-line reason why the change is intended. The id is a hash
of the input and of both verdicts, reasons included, so an explanation written for another input, for the opposite change or
for an earlier version of the rule no longer fits. An explanation is a non-empty string; anything else counts as none.
Exit 0: no verdict changed, or each change has an explanation. Exit 1: a change has no explanation (the rule is corrected, or
the change is explained and the replay repeated). Exit 2: an error. Standard library only.
"""
import argparse
import copy
import hashlib
import importlib.util
import json
import sys


def load(path, name):
    spec = importlib.util.spec_from_file_location("rule_" + hashlib.sha256(path.encode()).hexdigest()[:12], path)
    module = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(module)
    func = getattr(module, name, None)
    if not callable(func):
        raise ValueError("a rule file has no function " + name)
    return func


def verdict(func, value):
    """The reason text, "" for allowed. A rule that raises refuses; only the error's type is kept."""
    try:
        return str(func(copy.deepcopy(value)) or "")
    except Exception as exc:
        return "error: " + type(exc).__name__


def inputs(path, bash):
    with open(path, encoding="utf-8") as handle:
        for number, line in enumerate(handle, 1):
            if not line.strip():
                continue
            try:
                value = json.loads(line)
            except ValueError:
                raise ValueError("line %d of the inputs is not JSON" % number)
            if bash and isinstance(value, str):
                value = {"tool_name": "Bash", "tool_input": {"command": value}}
            yield number, value


def name(reason):
    return "refuse" if reason else "allow"


def replay(old, new, items):
    """(inputs replayed, [(line, id, old verdict, new verdict)]) for the changed ones. Nothing is executed."""
    changed, total = [], 0
    for number, value in items:
        total += 1
        before, after = verdict(old, value), verdict(new, value)
        if before == after:
            continue
        ident = hashlib.sha256(json.dumps([value, before, after], sort_keys=True, ensure_ascii=False).encode()).hexdigest()[:12]
        changed.append((number, ident, name(before), "refuse, other reason" if before and after else name(after)))
    return total, changed


def explained_text(explained, ident):
    value = explained.get(ident)
    return value.strip() if isinstance(value, str) else ""


def main(argv):
    ap = argparse.ArgumentParser(description=__doc__.split("\n")[0])
    ap.add_argument("old")
    ap.add_argument("new")
    ap.add_argument("inputs")
    ap.add_argument("--bash", action="store_true")
    ap.add_argument("--function", default="decide")
    ap.add_argument("--explained")
    args = ap.parse_args(argv)
    try:
        old, new = load(args.old, args.function), load(args.new, args.function)
        explained = json.load(open(args.explained, encoding="utf-8")) if args.explained else {}
        if not isinstance(explained, dict):
            raise ValueError("--explained must be a JSON object")
        total, changed = replay(old, new, inputs(args.inputs, args.bash))
    except (OSError, ValueError, SyntaxError, ImportError) as exc:
        print("replay_rule: could not replay (%s)" % type(exc).__name__)
        return 2
    open_ = [c for c in changed if not explained_text(explained, c[1])]
    print("replayed %d recorded inputs: %d changed verdict(s), %d without an explanation" % (total, len(changed), len(open_)))
    for number, ident, before, after in changed:
        print("line %d id %s: %s -> %s; why: %s" % (number, ident, before, after, explained_text(explained, ident) or "NOT EXPLAINED"))
    return 1 if open_ else 0


if __name__ == "__main__":
    sys.exit(main(sys.argv[1:]))
