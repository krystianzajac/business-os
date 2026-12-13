"""Runs the released heavy_run tests, and the Coding v6.13 candidate's own, against the candidate's heavy_run.py.

The released tests are not copied: they are put beside the candidate's script in a temporary folder and run there, so the
candidate must keep every guard of the released runner.

Run: python3 -I -m unittest discover -s tests -v   (from the repository root)
"""
from __future__ import annotations

import atexit
import importlib.util
import shutil
import tempfile
import unittest
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
RELEASED = ROOT / "playbooks" / "coding" / "CONTROL" / "tests"
CANDIDATE = ROOT / "candidates" / "coding-6.13" / "CONTROL"

LIMITS = "{'floor_gb': 60.0, 'floor_share': 0.15, 'ceiling_gb': 10.0, 'max_minutes': 120.0, 'wait_minutes': 120.0}"


def load_tests(loader: unittest.TestLoader, standard: unittest.TestSuite, pattern: str | None) -> unittest.TestSuite:
    control = Path(tempfile.mkdtemp(prefix="coding-candidate-")).resolve() / "CONTROL"
    atexit.register(shutil.rmtree, control.parent, ignore_errors=True)
    (control / "scripts").mkdir(parents=True)
    (control / "tests").mkdir()
    shutil.copy(CANDIDATE / "scripts" / "heavy_run.py", control / "scripts")
    for name in ("test_heavy_run.py", "test_heavy_run_queue.py"):
        shutil.copy(RELEASED / name, control / "tests")
    shutil.copy(CANDIDATE / "tests" / "test_heavy_run_memory.py", control / "tests")
    (control.parent / "OPERATIONS").mkdir()
    shutil.copy(RELEASED.parents[1] / "OPERATIONS" / "DISK.md", control.parent / "OPERATIONS")
    # One released test pins the list of limits; the candidate adds exactly one.
    pinned = control / "tests" / "test_heavy_run.py"
    text = pinned.read_text(encoding="utf-8")
    if text.count(LIMITS) != 1:
        raise ImportError("the released test no longer pins the limits as expected")
    pinned.write_text(text.replace(LIMITS, LIMITS[:-1] + ", 'memory_share': 0.1}"), encoding="utf-8")
    suite = unittest.TestSuite()
    for name in ("test_heavy_run", "test_heavy_run_queue", "test_heavy_run_memory"):
        spec = importlib.util.spec_from_file_location("coding_candidate_" + name, control / "tests" / (name + ".py"))
        module = importlib.util.module_from_spec(spec)
        spec.loader.exec_module(module)
        suite.addTests(loader.loadTestsFromModule(module))
    if suite.countTestCases() < 105:
        raise ImportError("the heavy_run tests were not all found")
    return suite
