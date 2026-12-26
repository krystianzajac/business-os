#!/usr/bin/env python3
"""Run a package's offline tests and show what was skipped. Standard library only, read-only.

    package_tests.py TESTS_DIR [--allow TEST_ID=REASON ...]

It discovers and runs the tests of TESTS_DIR as `python3 -I -B -m unittest discover -s TESTS_DIR` does, then prints how
many tests ran and how many were skipped, and lists each skip with its reason. A skip passes only when its test id is on
the short list below (or given with --allow) with a reason (a skipped subtest is listed by its method); any other skip fails, and so does a run in which no test was
executed. Exit 0: every test passed and every skip is on the list. Exit 1: a test failed, a skip is not on the list, or
nothing was executed. Exit 2: bad usage.
"""
from __future__ import annotations

import argparse
import sys
import unittest

# test id -> why it may be skipped. A skip that depends on who runs the tests is never listed.
ALLOWED = {
    "test_copies_report.CopiesReportTests.test_project_dir_with_different_capitalisation_is_protected":
        "a case-sensitive volume cannot hold the same folder under two capitalisations",
}


class Counted(unittest.TextTestResult):
    """Counts the test methods that really ran. A method started and then skipped as a whole did not run, and a method whose
    every subtest was skipped did not run either: it has no pass, no failure and no passing subtest."""

    def __init__(self, *args, **kwargs):
        super().__init__(*args, **kwargs)
        self.ran = set()

    def addSuccess(self, test):
        super().addSuccess(test)
        self.ran.add(test.id())

    def addSubTest(self, test, subtest, err):
        super().addSubTest(test, subtest, err)
        self.ran.add(test.id())          # a passing subtest, or a failing one (which fails the run anyway)

    def addFailure(self, test, err):
        super().addFailure(test, err)
        self.ran.add(test.id())

    def addError(self, test, err):
        super().addError(test, err)
        self.ran.add(test.id())


def skip_name(test) -> str:
    """The id that the list uses: the method, also for a skipped subtest of it."""
    inner = getattr(test, "test_case", test)
    return inner.id() if hasattr(inner, "id") else str(inner)


def main(argv: list[str] | None = None) -> int:
    ap = argparse.ArgumentParser(description=__doc__.splitlines()[0])
    ap.add_argument("tests_dir")
    ap.add_argument("--allow", action="append", default=[], metavar="TEST_ID=REASON")
    args = ap.parse_args(argv)
    allowed = dict(ALLOWED)
    for item in args.allow:
        name, _, reason = item.partition("=")
        if not name or not reason.strip():
            ap.error("--allow needs TEST_ID=REASON, with a reason")
        allowed[name] = reason
    suite = unittest.defaultTestLoader.discover(args.tests_dir)
    result = unittest.TextTestRunner(stream=sys.stderr, verbosity=1, resultclass=Counted).run(suite)
    skipped = [(skip_name(t), reason) for t, reason in result.skipped]
    executed = len(result.ran)
    print(f"{executed} tests executed, {len(skipped)} skipped, {len(result.failures) + len(result.errors)} failed")
    unlisted = []
    for name, reason in sorted(skipped):
        why = allowed.get(name)
        print(f"SKIPPED {name}: {reason} ({'allowed: ' + why if why else 'NOT ON THE LIST'})")
        if not why:
            unlisted.append(name)
    if not result.wasSuccessful():
        print("RESULT FAIL (a test failed)")
        return 1
    if executed < 1:
        print("RESULT FAIL (no test was executed)")
        return 1
    if unlisted:
        print(f"RESULT FAIL ({len(unlisted)} skipped test(s) not on the list of allowed skips)")
        return 1
    print("RESULT PASS")
    return 0


if __name__ == "__main__":
    sys.exit(main())
