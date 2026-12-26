#!/usr/bin/env python3
"""Run a package's offline tests and show what was skipped. Standard library only, read-only.

    package_tests.py TESTS_DIR [--allow TEST_ID=REASON ...]

It discovers and runs the tests of TESTS_DIR as `python3 -I -B -m unittest discover -s TESTS_DIR` does, then prints how
many tests ran and how many were skipped, and lists each skip with its reason. A skip passes only when its test id is on
the short list below (or given with --allow) with a reason; any other skip fails, and so does a run in which no test was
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


def test_id(test) -> str:
    return test.id() if hasattr(test, "id") else str(test)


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
    result = unittest.TextTestRunner(stream=sys.stderr, verbosity=1, resultclass=unittest.TextTestResult).run(suite)
    skipped = [(test_id(t), reason) for t, reason in result.skipped]
    # A skip in setUpClass is reported on a holder, not on a started test: only skipped test methods were counted in testsRun.
    executed = result.testsRun - sum(1 for t, _ in result.skipped if hasattr(t, "_testMethodName"))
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
