#!/usr/bin/env python3
"""Replay recorded inputs through two versions of a rule that can block work, and list every verdict that changed.

    replay_rule.py OLD.py NEW.py INPUTS [--bash] [--function decide] [--explained FILE]

OLD.py and NEW.py are the two versions of the rule, for example `git show REV:path > old.py`. Each defines a function
(`decide` by default) that takes one recorded input and returns None or "" to allow it, or a reason text to refuse it. A
function that raises counts as a refusal. INPUTS is a JSON Lines file, one recorded input per line (any JSON value; with
--bash a line that is a plain string is wrapped as a Bash tool event, which is what pretool_guard.py's `decide` reads).

The inputs are only read as text and handed to the rule. This script runs no input, starts no program and opens no network
connection; it does load and run the two rule files, so give it only rules the team has reviewed, never a file from an
unknown source. The report lists each input whose
verdict changed (a new refusal, no longer refused, or another reason) with a short id and the reasons. An input that looks
like a secret is masked in the report, in the reasons too; the recorded inputs stay on the machine where they were recorded: never copy, attach or publish the inputs file.

--explained FILE is a JSON object from an id in the report to a one-line reason why the change is intended. Exit 0: no
verdict changed, or each change has an explanation. Exit 1: a change has no explanation (the rule is corrected, or the change
is explained and the replay repeated). Exit 2: an error. Standard library only.
"""
import argparse
import hashlib
import importlib.util
import json
import re
import sys

SECRET = re.compile(
    r"-----BEGIN [A-Z ]*PRIVATE KEY-----[\s\S]*?(?:-----END [A-Z ]*PRIVATE KEY-----|$)"
    r"|\b(?:AKIA|ASIA)[0-9A-Z]{12,}\b|\bgh[pousr]_[A-Za-z0-9]{20,}|\bgithub_pat_[A-Za-z0-9_]{20,}"
    r"|\bsk-[A-Za-z0-9_-]{16,}|\bxox[abprs]-[A-Za-z0-9-]{10,}|\beyJ[A-Za-z0-9_-]{10,}\.[A-Za-z0-9_-]{10,}\.[A-Za-z0-9_-]*"
    r"|(?i:\bbearer\s+)[A-Za-z0-9._~+/=-]{16,}|://[^\s/@:]+:[^\s/@]+@"
    r"|(?i:\b[\w.-]*(?:password|passwd|secret|token|api[_-]?key|credential)[\w.-]*\s*[=:]\s*)(?:\"[^\"]*\"|'[^']*'|\S+)"
    r"|\b[0-9a-fA-F]{40,}\b|\b[A-Za-z0-9+/_-]{48,}={0,2}")
MASK = "[MASKED]"


def mask(text):
    return SECRET.sub(MASK, text)


def load(path, name):
    spec = importlib.util.spec_from_file_location("rule_" + hashlib.sha256(path.encode()).hexdigest()[:12], path)
    module = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(module)
    func = getattr(module, name, None)
    if not callable(func):
        raise ValueError("%s has no function %s" % (path, name))
    return func


def verdict(func, value):
    try:
        return str(func(value) or "")
    except Exception as exc:       # a rule that cannot read an input refuses it
        return "error: " + type(exc).__name__


def inputs(path, bash):
    with open(path, encoding="utf-8") as handle:
        for number, line in enumerate(handle, 1):
            if not line.strip():
                continue
            value = json.loads(line)
            if bash and isinstance(value, str):
                value = {"tool_name": "Bash", "tool_input": {"command": value}}
            yield number, value


def shown(value):
    text = value["tool_input"].get("command") if isinstance(value, dict) and isinstance(value.get("tool_input"), dict) \
        and isinstance(value["tool_input"].get("command"), str) else json.dumps(value, ensure_ascii=False)
    return mask(" ".join(text.split()))[:200]


def replay(old, new, items):
    """The changed verdicts: (id, kind, shown input, old reason, new reason). Nothing is executed."""
    changed, total = [], 0
    for number, value in items:
        total += 1
        before, after = verdict(old, value), verdict(new, value)
        if before == after:
            continue
        kind = "new refusal" if not before else "no longer refused" if not after else "other reason"
        ident = hashlib.sha256(json.dumps(value, sort_keys=True).encode()).hexdigest()[:10]
        changed.append((ident, kind, shown(value), mask(before), mask(after), number))
    return total, changed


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
        print("replay_rule: %s" % mask(str(exc)))
        return 2
    open_ = [c for c in changed if not str(explained.get(c[0], "")).strip()]
    print("replayed %d recorded inputs: %d changed verdict(s), %d without an explanation" % (total, len(changed), len(open_)))
    for ident, kind, text, before, after, number in changed:
        why = str(explained.get(ident, "")).strip() or "NOT EXPLAINED"
        print("%s line %d [%s] %s\n    old: %s\n    new: %s\n    why: %s" % (ident, number, kind, text, before or "allowed", after or "allowed", mask(why)))
    return 1 if open_ else 0


if __name__ == "__main__":
    sys.exit(main(sys.argv[1:]))
