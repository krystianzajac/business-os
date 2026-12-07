"""Runs the Coding v6.12 candidate's heavy_run tests (playbooks/coding-candidate-6.12/CONTROL/tests) with the repository tests.

Run: python3 -I -m unittest discover -s tests -v   (from the repository root)
"""
from __future__ import annotations

import importlib.util
import unittest
from pathlib import Path

TESTS = Path(__file__).resolve().parent.parent / "playbooks" / "coding-candidate-6.12" / "CONTROL" / "tests"


def load_tests(loader: unittest.TestLoader, standard: unittest.TestSuite, pattern: str | None) -> unittest.TestSuite:
    suite = unittest.TestSuite()
    for name in ("test_heavy_run", "test_heavy_run_queue"):
        spec = importlib.util.spec_from_file_location("coding_candidate_" + name, TESTS / (name + ".py"))
        module = importlib.util.module_from_spec(spec)
        spec.loader.exec_module(module)
        suite.addTests(loader.loadTestsFromModule(module))
    if suite.countTestCases() < 100:
        raise ImportError("the candidate's heavy_run tests were not found in %s" % TESTS)
    return suite
