#!/usr/bin/env python3
"""Split the tests/ folder over parallel jobs, and prove that every file ran. Standard library only.

    split_tests.py list   --part N --of M          print the test files of part N (one path per line)
    split_tests.py run    --part N --of M --out F  run them, one process per file; write the record F
    split_tests.py verify --of M --records DIR     compare the records of all M parts with version control
    split_tests.py ids    --of M                   print the test ids of undivided discovery and of each part (loads only)

The parts come from the files themselves at run time: every test file that unittest discovery finds in
tests/ (importable subfolders included, named by full path) goes to exactly one part, so a new file needs no list. A short table of known slow
files is spread first; every other file weighs 1 and is placed by name order, so an unknown file never fails
the split and the same files always give the same parts. The table only evens out the times; it is never a
list of which files exist.

A record is JSON: {"part": N, "of": M, "files": {"tests/x.py": {"tests": 12, "skipped": 0,
"expected_failures": 0, "seconds": 3.1}}}, the numbers taken from unittest's own result: "tests" counts the tests
that were executed (not skipped, not expected failures). `verify` fails (exit 1) on a missing, unreadable, doubled
or foreign record, a file with no executed test (a skipped file is not a run file), and on any
difference between the files that ran and the test files version control lists (check_tests_ran.py, the
Coding playbook's last-job script, makes that comparison). Exit 2: it could not check.
"""
import argparse
import json
import os
import subprocess
import sys
import tempfile
import time
import unittest
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
TESTS = "tests"
PATTERN = "test*.py"
# The seconds that the slowest files take on the hosted runner, rounded; every other file weighs 1 (most take one or two seconds).
# Out-of-date numbers do no harm to the result, but they pile slow files into one part until it reaches its time limit.
SLOW = {
    "tests/test_validate.py": 171,
    "tests/test_validate_packages.py": 60,
    "tests/test_finance_rehearsal.py": 211,
    "tests/test_checked_actions.py": 155,
    "tests/test_figures_safeguards.py": 560,
    "tests/test_quotes_safeguards.py": 110,
    "tests/test_figures.py": 112,
    "tests/test_test_connector_operations.py": 71,
    "tests/test_quotes.py": 31,
    "tests/test_cited_rehearsal.py": 37,
    "tests/test_onboard_codex_agent.py": 44,
    "tests/test_decision_table_safeguards.py": 40,
    "tests/test_person_records.py": 43,
    "tests/test_figures_rehearsal.py": 31,
    "tests/test_department_shared_rules.py": 26,
    "tests/test_shared_memory.py": 23,
    "tests/test_department_packages.py": 21,
    "tests/test_invoice_rehearsal.py": 20,
    "tests/test_agent_github_app_auth.py": 143,
    "tests/test_check_versions.py": 17,
    "tests/test_operations_blueprints.py": 16,
}


def find_files(root=ROOT):
    """Every test file unittest discovery finds under tests/: the folder itself and each importable subfolder (one with an
    __init__.py), as full paths with forward slashes. Two files of one name in different folders are two files."""
    base = Path(root) / TESTS
    found = []
    for d, dirs, names in os.walk(base):
        dirs[:] = sorted(x for x in dirs if (Path(d) / x / "__init__.py").is_file() and x.isidentifier())
        rel = Path(d).relative_to(base).as_posix()
        for n in names:
            if Path(n).match(PATTERN) and n.endswith(".py") and (Path(d) / n).is_file():
                found.append("/".join(x for x in (TESTS, rel if rel != "." else "", n) if x))
    return sorted(found)


def module_name(path):
    """tests/pkg/test_x.py -> pkg.test_x, the name discovery gives it with tests/ as the top-level folder."""
    return path[len(TESTS) + 1:-3].replace("/", ".")


def load_ids(path):
    """Test ids of one file, loaded the way discovery loads it (nothing is run)."""
    def ids(suite):
        for t in suite:
            if isinstance(t, unittest.TestSuite):
                yield from ids(t)
            else:
                yield t.id()
    return sorted(ids(unittest.defaultTestLoader.loadTestsFromName(module_name(path))))


class Counted(unittest.TextTestResult):
    """Counts test methods, not events: a skip in setUpClass, setUpModule or a subtest is an event with no started test of its own."""

    def __init__(self, *args, **kwargs):
        super().__init__(*args, **kwargs)
        self.started, self.not_run, self.expected = {}, set(), set()  # started keeps each test object, so that no two share an id()

    def startTest(self, test):
        super().startTest(test)
        self.started[id(test)] = test

    def addSkip(self, test, reason):
        super().addSkip(test, reason)
        self.not_run.add(id(test))

    def addExpectedFailure(self, test, err):
        super().addExpectedFailure(test, err)
        self.expected.add(id(test))

    def counts(self):
        started = set(self.started)
        skipped, expected = started & self.not_run, started & self.expected
        return {"tests": len(started - skipped - expected), "skipped": len(skipped), "expected_failures": len(expected),
                "other_skips": len(self.skipped) - len(skipped)}


def child(path, numbers):
    """Runs in the child process: run one file, write executed, skipped and expected-failure counts from unittest's result."""
    sys.path.insert(0, str(Path(TESTS).resolve()))
    suite = unittest.defaultTestLoader.loadTestsFromName(module_name(path))
    result = unittest.TextTestRunner(stream=sys.stderr, verbosity=1, resultclass=Counted).run(suite)
    Path(numbers).write_text(json.dumps(result.counts()), encoding="utf-8")
    return 0 if result.wasSuccessful() else 1


def split(files, parts, slow=SLOW):
    """parts lists of files. Heaviest first, each to the lightest part (ties: the lowest); every file once."""
    if parts < 1:
        raise ValueError("the number of parts must be at least 1")
    out = [[] for _ in range(parts)]
    load = [0] * parts
    for f in sorted(set(files), key=lambda f: (-slow.get(f, 1), f)):
        i = min(range(parts), key=lambda k: (load[k], k))
        out[i].append(f)
        load[i] += slow.get(f, 1)
    return [sorted(p) for p in out]


def part_files(part, parts, root=ROOT):
    if not 1 <= part <= parts:
        raise ValueError(f"part {part} is not between 1 and {parts}")
    return split(find_files(root), parts)[part - 1]


def run_file(path, root=ROOT):
    """(counts, seconds, exit code, output) of one test file in its own process. counts is None if the child wrote none."""
    start = time.monotonic()
    with tempfile.TemporaryDirectory() as d:
        numbers = Path(d) / "numbers.json"
        r = subprocess.run([sys.executable, "-I", "-B", str(Path(__file__).resolve()), "child", "--file", path, "--numbers", str(numbers)],
                           cwd=root, capture_output=True, text=True, errors="replace")
        try:
            counts = json.loads(numbers.read_text(encoding="utf-8"))
        except (OSError, ValueError):
            counts = None
    return counts, time.monotonic() - start, r.returncode, r.stdout + r.stderr


def run(part, parts, out, root=ROOT):
    files = part_files(part, parts, root)
    record = {"part": part, "of": parts, "files": {}}
    failed = []
    for f in files:
        counts, secs, rc, text = run_file(f, root)
        n = counts["tests"] if counts else 0
        print(f"{f}: {n} executed, {counts['skipped'] if counts else '?'} skipped, {secs:.1f} s, exit {rc}", flush=True)
        if rc != 0 or n < 1:
            failed.append(f)
            print(text[-6000:], flush=True)
        else:
            record["files"][f] = {**counts, "seconds": round(secs, 2)}
    # The record holds the files that passed with at least one test; a failed file is absent and so fails the comparison too.
    Path(out).parent.mkdir(parents=True, exist_ok=True)
    tmp = Path(str(out) + ".part")
    tmp.write_text(json.dumps(record, indent=1, sort_keys=True) + "\n", encoding="utf-8")
    os.replace(tmp, out)
    total = sum(v["tests"] for v in record["files"].values())
    skipped = sum(v["skipped"] for v in record["files"].values())
    print(f"part {part} of {parts}: {len(record['files'])} of {len(files)} files passed, {total} tests executed, {skipped} skipped")
    if failed:
        print("FAILED OR RAN NOTHING: " + ", ".join(failed))
    return 1 if failed else 0


def load_records(records, parts):
    """(record by part, problems). A problem is any file that is unreadable, doubled, foreign or missing."""
    problems, by_part = [], {}
    paths = sorted(Path(records).glob("*.json")) if Path(records).is_dir() else []
    for p in paths:
        try:
            rec = json.loads(p.read_text(encoding="utf-8"))
            part, of, files = rec["part"], rec["of"], rec["files"]
            if not (isinstance(part, int) and isinstance(of, int) and isinstance(files, dict)):
                raise ValueError("wrong field types")
            for name, v in files.items():
                if not (isinstance(name, str) and isinstance(v, dict) and isinstance(v.get("tests"), int)
                        and all(isinstance(v.get(k, 0), int) for k in ("skipped", "expected_failures"))):
                    raise ValueError(f"bad entry for {name!r}")
        except (OSError, ValueError, KeyError, TypeError) as exc:
            problems.append(f"UNREADABLE RECORD {p.name}: {exc}")
            continue
        if of != parts or not 1 <= part <= parts:
            problems.append(f"FOREIGN RECORD {p.name}: part {part} of {of}, expected a part of {parts}")
        elif part in by_part:
            problems.append(f"RECORD TWICE for part {part}: {by_part[part][0]} and {p.name}")
        else:
            by_part[part] = (p.name, rec)
    for k in range(1, parts + 1):
        if k not in by_part and not any(f"part {k}" in x for x in problems):
            problems.append(f"MISSING RECORD for part {k}")
    return by_part, problems


def verify(records, parts, root=ROOT, checker=None):
    by_part, problems = load_records(records, parts)
    ran = []
    for k in sorted(by_part):
        for name, v in by_part[k][1]["files"].items():
            if v["tests"] < 1:
                problems.append(f"NO EXECUTED TEST in {name!r} (part {k}): a skipped file is not a run file")
            ran.append(name)
    for p in problems:
        print(p)
    checker = checker or ROOT / "playbooks/coding/CONTROL/scripts/check_tests_ran.py"
    if not ran:
        print("NOT CHECKED: no file is recorded as run" if not problems else "no file is recorded as run")
        return 2 if not problems else 1
    # The comparison is the Coding playbook's own script, limited to this folder: names are relative to tests/.
    with tempfile.TemporaryDirectory() as d:
        lst = Path(d) / "ran.txt"
        lst.write_text("".join(n[len(TESTS) + 1:] + "\n" if n.startswith(TESTS + "/") else n + "\n" for n in ran), encoding="utf-8")
        r = subprocess.run([sys.executable, "-I", "-B", str(checker), "--ran", str(lst), "--root", str(Path(root) / TESTS),
                            "--pattern", PATTERN], capture_output=True, text=True)
    print(r.stdout, end="")
    if r.stderr:
        print(r.stderr, end="")
    every = [v for k in by_part for v in by_part[k][1]["files"].values()]
    print(f"{len(ran)} files, {sum(v['tests'] for v in every)} tests executed, {sum(v.get('skipped', 0) for v in every)} skipped, "
          f"{sum(v.get('expected_failures', 0) for v in every)} expected failures, recorded over {len(by_part)} of {parts} parts")
    if r.returncode == 2:
        return 2
    return 1 if problems or r.returncode else 0


def ids(parts, root=ROOT):
    """{"undivided": ids of unittest discovery, "parts": [ids of each part]}; nothing is run."""
    sys.path.insert(0, str(Path(root, TESTS).resolve()))
    suite = unittest.defaultTestLoader.discover(str(Path(root, TESTS)), top_level_dir=str(Path(root, TESTS)))

    def walk(s):
        for t in s:
            if isinstance(t, unittest.TestSuite):
                yield from walk(t)
            else:
                yield t.id()
    return {"undivided": sorted(walk(suite)),
            "parts": [sorted(i for f in p for i in load_ids(f)) for p in split(find_files(root), parts)]}


def main(argv=None):
    ap = argparse.ArgumentParser()
    sub = ap.add_subparsers(dest="cmd", required=True)
    c = sub.add_parser("child")
    c.add_argument("--file", required=True)
    c.add_argument("--numbers", required=True)
    for name in ("list", "run", "verify", "ids"):
        s = sub.add_parser(name)
        s.add_argument("--of", type=int, required=True)
        s.add_argument("--root", default=str(ROOT))
        if name in ("list", "run"):
            s.add_argument("--part", type=int, required=True)
        if name == "run":
            s.add_argument("--out", required=True)
        if name == "verify":
            s.add_argument("--records", required=True)
    a = ap.parse_args(argv)
    try:
        if a.cmd == "child":
            return child(a.file, a.numbers)
        if a.cmd == "ids":
            print(json.dumps(ids(a.of, a.root)))
            return 0
        if a.cmd == "list":
            print("\n".join(part_files(a.part, a.of, a.root)))
            return 0
        if a.cmd == "run":
            return run(a.part, a.of, a.out, a.root)
        return verify(a.records, a.of, a.root)
    except (OSError, ValueError, subprocess.SubprocessError) as exc:
        print(f"NOT CHECKED: {exc}")
        return 2


if __name__ == "__main__":
    sys.exit(main())
