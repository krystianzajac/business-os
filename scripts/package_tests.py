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
    """Keeps every outcome unittest reports. A test method that ran is a pass, a failure, an error, an expected failure (ran,
    does not fail) or an unexpected success (ran, fails); one that did not run was skipped, as a whole or in every subtest.
    A skip in setUpClass and an error there are on a holder that is not a started test and are not part of the sum."""

    def __init__(self, *args, **kwargs):
        super().__init__(*args, **kwargs)
        self.passed, self.ran_by_subtest = set(), set()

    def addSuccess(self, test):
        super().addSuccess(test)
        self.passed.add(test.id())

    def addSubTest(self, test, subtest, err):
        super().addSubTest(test, subtest, err)
        self.ran_by_subtest.add(test.id())   # a passing subtest (err is None) or a failing one: the method ran

    def counts(self):
        def real(t):
            return hasattr(t, "_testMethodName")
        failed = {skip_name(t) for t, _ in self.failures if real(t)}
        errors = {skip_name(t) for t, _ in self.errors if real(t)} - failed
        expected = {skip_name(t) for t, _ in self.expectedFailures if real(t)}
        unexpected = {skip_name(t) for t in self.unexpectedSuccesses}
        passed = (self.passed | self.ran_by_subtest) - failed - errors - expected - unexpected
        ran = passed | failed | errors | expected | unexpected
        skipped_methods = {skip_name(t) for t, _ in self.skipped if real(t)} - ran
        return {"passed": len(passed), "failed": len(failed), "errors": len(errors), "expected_failures": len(expected),
                "unexpected_successes": len(unexpected), "skipped_methods": len(skipped_methods)}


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
    n = result.counts()
    executed = n["passed"] + n["failed"] + n["errors"] + n["expected_failures"] + n["unexpected_successes"]
    bad = n["failed"] + n["errors"] + n["unexpected_successes"]
    print(f"{executed} tests executed, {len(skipped)} skipped, {bad} failed (passed {n['passed']}, failed {n['failed']}, errors {n['errors']}, "
          f"expected failures {n['expected_failures']}, unexpected successes {n['unexpected_successes']})")
    if executed + n["skipped_methods"] != result.testsRun:
        print(f"RESULT FAIL (the outcomes add up to {executed + n['skipped_methods']}, unittest ran {result.testsRun})")
        return 1
    unlisted = []
    for name, reason in sorted(skipped):
        why = allowed.get(name)
        print(f"SKIPPED {name}: {reason} ({'allowed: ' + why if why else 'NOT ON THE LIST'})")
        if not why:
            unlisted.append(name)
    if not result.wasSuccessful():
        print("RESULT FAIL (a test failed or succeeded unexpectedly)")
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
