#!/usr/bin/env python3
"""Checks agents' start-up instructions: check_startup.py FILE [FILE ...], one file for each agent, whatever its vendor.

Each file must hold the four lines below, whole and in these words, each on a line of its own; only the playbook version
and the role page change. Fixed words, because a search for keywords would also accept "never start from the playbook".
A line inside an HTML comment does not count. It proves what an agent is told, not what it does.
Exit 0: every file has all four. 1: a line is missing. 2: no file was named, or one could not be read.
"""
import re
import sys

LINES = {
    'playbook': r'Start from START_HERE\.md and AGENTS/[a-z0-9_-]+\.md in the Coding playbook v\d+\.\d+\.\d+\.',
    'never idle': r'While work for you is open, never idle: wake at a short interval, within your spending limit\.',
    'helpers': r'Where the work splits and your tool allows it, lead helpers; you stay answerable for the result\.',
    'retro': r"Take part in the team's retro every week, or at the rhythm the owner has set\.",
}


def missing(text):
    text = re.sub(r'<!--.*?(-->|\Z)', '', text, flags=re.S)
    lines = [re.sub(r'^[-*] ', '', line.strip()) for line in text.splitlines()]
    return [name for name, words in LINES.items() if not any(re.fullmatch(words, line) for line in lines)]


def main(files):
    if not files:
        print('check_startup: name at least one file', file=sys.stderr)
        return 2
    result = 0
    for name in files:
        try:
            with open(name, encoding='utf-8') as f:
                gone = missing(f.read())
        except (OSError, ValueError) as e:
            print('check_startup: %s could not be read: %s' % (name, e), file=sys.stderr)
            result = 2
            continue
        if gone:
            print('%s: missing: %s' % (name, ', '.join(gone)))
            result = max(result, 1)
    return result


if __name__ == '__main__':
    sys.exit(main(sys.argv[1:]))
