#!/usr/bin/env python3
"""The last required job of a split test run. Read-only; it changes nothing.

It compares the test files that ran (one path per line, the lists of every job put together) with the
test files version control lists, and names each file that is on one side only. Exit 0: the same.
Exit 1: a difference. Exit 2: it could not check (nothing ran, no test file found, git failed).

    check_tests_ran.py --ran ran.txt [--root DIR] [--pattern GLOB ...] [--except PATH ...]

A file with no passed or failed test (skipped as a whole) must not be in the list of what ran.
--except names a tracked path that is deliberately not run by these jobs; keep that list with its reasons.
"""
import argparse
import fnmatch
import subprocess
import sys
from pathlib import Path

PATTERNS = ('test_*.py', '*_test.py', '*.test.*', '*.spec.*')


def tracked(root, patterns):
    out = subprocess.run(['git', '-C', root, 'ls-files', '-z'], capture_output=True, check=True).stdout.decode()
    return {p for p in out.split('\0') if p and any(fnmatch.fnmatch(p.rsplit('/', 1)[-1], g) for g in patterns)}


def compare(ran, files, allowed=()):
    """(tracked test files that did not run, files that ran and are not tracked)."""
    return sorted(files - ran - set(allowed)), sorted(ran - files)


def main(argv=None):
    ap = argparse.ArgumentParser()
    ap.add_argument('--ran', required=True)
    ap.add_argument('--root', default='.')
    ap.add_argument('--pattern', action='append')
    ap.add_argument('--except', dest='allowed', action='append', default=[])
    a = ap.parse_args(argv)
    try:
        lines = [x.strip() for x in Path(a.ran).read_text().splitlines() if x.strip()]
        ran = {x[2:] if x.startswith('./') else x for x in lines}
        files = tracked(a.root, a.pattern or PATTERNS)
    except (OSError, subprocess.SubprocessError) as exc:
        print(f'NOT CHECKED: {exc}')
        return 2
    if not ran or not files:
        print(f'NOT CHECKED: {len(ran)} files ran and {len(files)} test files are tracked; a run of nothing is a failed run')
        return 2
    missing, extra = compare(ran, files, a.allowed)
    for p in missing: print(f'NOT RUN: {p}')
    for p in extra: print(f'RAN BUT NOT IN VERSION CONTROL: {p}')
    print(f'{len(files)} tracked test files, {len(ran)} ran, {len(missing)} not run, {len(extra)} not tracked')
    return 1 if missing or extra else 0


if __name__ == '__main__':
    sys.exit(main())
