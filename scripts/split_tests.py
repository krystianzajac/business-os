#!/usr/bin/env python3
"""Split the tests/ folder over parallel jobs, and prove that every file ran. Standard library only.

    split_tests.py list   --part N --of M          print the test files of part N (one path per line)
    split_tests.py run    --part N --of M --out F  run them, one process per file; write the record F
    split_tests.py verify --of M --records DIR     compare the records of all M parts with version control

The parts come from the files themselves at run time: every test file directly in tests/ (what unittest
discovery finds there) goes to exactly one part, so a new file needs no list. A short table of known slow
files is spread first; every other file weighs 1 and is placed by name order, so an unknown file never fails
the split and the same files always give the same parts. The table only evens out the times; it is never a
list of which files exist.

A record is JSON: {"part": N, "of": M, "files": {"tests/x.py": {"tests": 12, "seconds": 3.1}}}. `verify`
fails (exit 1) on a missing, unreadable, doubled or foreign record, a file with zero tests, and on any
difference between the files that ran and the test files version control lists (check_tests_ran.py, the
Coding playbook's last-job script, makes that comparison). Exit 2: it could not check.
"""
import argparse
import json
import os
import re
import subprocess
import sys
import tempfile
import time
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
TESTS = "tests"
PATTERN = "test*.py"
# Rough weights of the slowest files (about a tenth of their seconds in one measured run); every other file weighs 1.
SLOW = {
    "tests/test_validate.py": 42,
    "tests/test_test_connector_operations.py": 17,
    "tests/test_department_packages.py": 12,
    "tests/test_department_shared_rules.py": 4,
    "tests/test_check_versions.py": 4,
    "tests/test_gtm_next_preflight.py": 4,
    "tests/test_build_plugin.py": 3,
    "tests/test_playbook_templates.py": 3,
    "tests/test_operations_blueprints.py": 3,
    "tests/test_test_connector.py": 2,
    "tests/test_department_release_builds.py": 2,
}


def find_files(root=ROOT):
    """Every test file that unittest discovery finds directly in tests/, as paths with forward slashes."""
    return sorted(f"{TESTS}/{p.name}" for p in (Path(root) / TESTS).glob(PATTERN) if p.is_file())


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
    """(tests run, seconds, output) of one test file in its own process, as the undivided run discovers it."""
    name = Path(path).name
    start = time.monotonic()
    r = subprocess.run([sys.executable, "-I", "-B", "-m", "unittest", "discover", "-s", TESTS, "-p", name],
                       cwd=root, capture_output=True, text=True, errors="replace")
    m = re.search(r"^Ran (\d+) tests? in", r.stderr, re.M)
    return (int(m.group(1)) if m else 0), time.monotonic() - start, r.returncode, r.stdout + r.stderr


def run(part, parts, out, root=ROOT):
    files = part_files(part, parts, root)
    record = {"part": part, "of": parts, "files": {}}
    failed = []
    for f in files:
        n, secs, rc, text = run_file(f, root)
        print(f"{f}: {n} tests, {secs:.1f} s, exit {rc}", flush=True)
        if rc != 0 or n == 0:
            failed.append(f)
            print(text[-6000:], flush=True)
        else:
            record["files"][f] = {"tests": n, "seconds": round(secs, 2)}
    # The record holds the files that passed with at least one test; a failed file is absent and so fails the comparison too.
    Path(out).parent.mkdir(parents=True, exist_ok=True)
    tmp = Path(str(out) + ".part")
    tmp.write_text(json.dumps(record, indent=1, sort_keys=True) + "\n", encoding="utf-8")
    os.replace(tmp, out)
    total = sum(v["tests"] for v in record["files"].values())
    print(f"part {part} of {parts}: {len(record['files'])} of {len(files)} files passed, {total} tests")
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
                if not (isinstance(name, str) and isinstance(v, dict) and isinstance(v.get("tests"), int)):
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
                problems.append(f"ZERO TESTS in {name!r} (part {k})")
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
    total = sum(v["tests"] for k in by_part for v in by_part[k][1]["files"].values())
    print(f"{len(ran)} files and {total} tests recorded over {len(by_part)} of {parts} parts")
    if r.returncode == 2:
        return 2
    return 1 if problems or r.returncode else 0


def main(argv=None):
    ap = argparse.ArgumentParser()
    sub = ap.add_subparsers(dest="cmd", required=True)
    for name in ("list", "run", "verify"):
        s = sub.add_parser(name)
        s.add_argument("--of", type=int, required=True)
        s.add_argument("--root", default=str(ROOT))
        if name != "verify":
            s.add_argument("--part", type=int, required=True)
        if name == "run":
            s.add_argument("--out", required=True)
        if name == "verify":
            s.add_argument("--records", required=True)
    a = ap.parse_args(argv)
    try:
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
