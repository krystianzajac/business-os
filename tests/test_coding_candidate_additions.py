"""Checks the Coding v6.13.0 candidate's additions: its two small scripts' own tests, the examples in its pages, the
released guards with no home folder, and that every line of its gap list points at something that is there.

Run: python3 -I -m unittest discover -s tests -v   (from the repository root)
"""
from __future__ import annotations

import importlib.util
import json
import os
import re
import select
import subprocess
import sys
import tempfile
import time
import unittest
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
CANDIDATE = ROOT / "candidates" / "coding-6.13"
GUARDS = ROOT / "playbooks" / "coding" / "CONTROL" / "scripts"


def page(name: str) -> str:
    return (CANDIDATE / name).read_text(encoding="utf-8")


class Pages(unittest.TestCase):
    def rows(self):
        return [[c.strip() for c in line.strip("|\n").split("|")] for line in page("GAPS.md").splitlines()
                if line.startswith("| ") and not line.startswith("| ID ")]

    def test_every_gap_is_listed_once_with_a_place_and_a_check(self):
        rows = self.rows()
        self.assertGreater(len(rows), 40)
        ids = [i.strip() for row in rows for i in row[0].split(",")]
        self.assertEqual(sorted(ids), sorted(set(ids)))
        for row in rows:
            self.assertTrue(all(row), row)

    def test_every_place_exists(self):
        seen = 0
        for row in self.rows():
            for cell in row:
                for name, part in re.findall(r"^(\w+\.md), (.+)$", cell):
                    text, seen = page(name), seen + 1
                    for mark in ["**%s. " % p for p in part.split(" to ")] if re.match(r"[TRS]\d", part) else [part]:
                        self.assertTrue(mark in text if mark.startswith("**") or name == "README.md" else "\n## %s\n" % mark in text, row)
                for name in re.findall(r"`(CONTROL/\S+)`", cell):
                    self.assertTrue((CANDIDATE / name).is_file(), name)
        self.assertGreater(seen, 30)

    def test_every_page_a_section_joins_is_released(self):
        for name in ("TESTING_AND_REVIEW.md", "OPERATIONS_ADDITIONS.md"):
            joins = re.findall(r"`((?:BOOTSTRAP|OPERATIONS|SECURITY|CONTROL|AGENTS|TEMPLATES)/\w+\.md|PLAYBOOK\.md)`", page(name))
            self.assertGreater(len(joins), 5)
            for path in joins:
                self.assertTrue((ROOT / "playbooks" / "coding" / path).is_file(), path)


class StartAndAlert(unittest.TestCase):
    def test_every_way_to_start_work_gets_the_same_guard_and_the_same_test(self):
        part = page("OPERATIONS_ADDITIONS.md").split("## Every tool that can start work")[1].split("\n## ")[0]
        self.assertEqual(part.count("- [ ] "), 3)
        for words in ("scheduler, task board", "the same guard on the same fields", "through each tool, and each refused it"):
            self.assertIn(words, part)

    def test_an_owner_alert_carries_no_chosen_text(self):
        part = page("OPERATIONS_ADDITIONS.md").split("## Owner alerts use fixed wording")[1].split("\n## ")[0]
        self.assertIn("only with counts, times and names from a fixed list", part)
        self.assertIn("never through the alert sender", part)


class SharedGuard(unittest.TestCase):
    """A guard for a whole machine protects its project's live assets from every session, and runs only reviewed code."""

    def part(self):
        return page("OPERATIONS_ADDITIONS.md").split("## Guards on a shared machine")[1].split("\n## ")[0]

    def test_live_assets_are_protected_from_every_session(self):
        cases = dict(re.findall(r"^  \| (.+?) \| (\w+) \|$", self.part(), re.M))
        cases.pop("Call")
        self.assertEqual(sorted(cases.values()), ["act"] * 4 + ["block"] * 6 + ["ignore"] * 2)
        for words, result in (("names the live database", "block"), ("reads the project's credentials folder", "block"), ("names no target", "block"),
                              ("folder that cannot be told", "block"), ("target cannot be read from the call", "block"), ("a copy of the hook", "block"), ("near namesake", "ignore"), ("another project's own file", "ignore")):
            self.assertEqual([r for c, r in cases.items() if words in c], [result], words)
        self.assertIn("only after the target has been ruled out", self.part())

    def test_a_pass_is_a_fresh_session_stopped_by_this_guard(self):
        for words in ("a new session", "names this guard", "Any other refusal", "NOT CHECKED"):
            self.assertIn(words, self.part())

    def test_the_hook_check_accepts_only_the_reviewed_files(self):
        record, check = re.findall(r"```sh\n(  .*?)  ```", self.part(), re.S)
        with tempfile.TemporaryDirectory() as top:
            hooks, listed = Path(top) / "hooks", Path(top) / "reviewed.txt"
            (hooks / "lib").mkdir(parents=True)
            (hooks / "guard.py").write_text("one\n", encoding="utf-8")
            (hooks / "lib" / "rules.py").write_text("two\n", encoding="utf-8")

            def run(block, folder=hooks, reviewed=listed):
                return subprocess.run(["/bin/sh", "-c", block], capture_output=True, text=True,
                                      env={"PATH": os.environ["PATH"], "HOOKS": str(folder), "REVIEWED": str(reviewed)})

            def accepted(**where):
                r = run(check, **where)
                self.assertEqual(r.returncode == 0, "REPORT" not in r.stdout, r)
                return r.returncode == 0
            self.assertFalse(accepted(), "no reviewed list")
            self.assertEqual(run(record).returncode, 0)
            self.assertTrue(accepted())
            for name, text in (("guard.py", "edited\n"), ("lib/rules.py", "edited\n"), (".gitignore", "cache/\n"), ("lib/extra.py", "x\n")):
                path = hooks / name
                before = path.read_bytes() if path.exists() else None
                path.write_text(text, encoding="utf-8")
                self.assertFalse(accepted(), name)
                path.unlink()
                self.assertEqual(accepted(), before is None, name)          # a missing file is reported too
                if before is not None:
                    path.write_bytes(before)
            (hooks / "linked").symlink_to(top)
            self.assertFalse(accepted(), "a link leads to files nobody listed")
            (hooks / "linked").unlink()
            self.assertTrue(accepted())
            self.assertFalse(accepted(folder=Path(top) / "missing"))
            (Path(top) / "empty.txt").touch()
            self.assertFalse(accepted(folder=Path(top) / "missing", reviewed=Path(top) / "empty.txt"), "nothing equals nothing")

    def test_the_hook_check_says_what_it_cannot_show(self):
        for words in ("no agent can write to", "every file that it loads", "at that moment", "not that the hook ran"):
            self.assertIn(words, self.part())


class ContainerCleanUp(unittest.TestCase):
    def test_a_job_removes_only_what_is_its_own(self):
        part = page("OPERATIONS_ADDITIONS.md").split("*Clean up what you brought.*")[1].split("\n  - ")[0]
        for words in ("its own label", "only what carries that label", "Images are shared", "even one that this job pulled", "until its owners have released it"):
            self.assertIn(words, part)


class WhatRan(unittest.TestCase):
    def test_a_pass_names_what_ran_and_a_refused_run_is_not_one(self):
        part = page("TESTING_AND_REVIEW.md").split("**S9. ")[1].split("\n- **")[0]
        for words in ("its scope and its exit code", "refused, exit 75", "never as a pass", "same commit", "not yet verified"):
            self.assertIn(words, part)

    def test_a_wait_for_ci_stops_on_an_error(self):
        part = page("OPERATIONS_ADDITIONS.md").split("**End what you started.**")[1].split("\n- **")[0]
        for words in ("Try the status command once", "an error", "is reported at once", "no run at all", "time limit"):
            self.assertIn(words, part)


class Examples(unittest.TestCase):
    def test_a_new_alert_beside_a_known_one_arrives_at_once(self):
        block = re.search(r"```sh\n(python3 -u.*?)```", page("OPERATIONS_ADDITIONS.md"), re.S).group(1)
        p = subprocess.Popen(["/bin/sh", "-c", block], stdin=subprocess.PIPE, stdout=subprocess.PIPE)
        self.addCleanup(p.stdout.close)
        self.addCleanup(p.wait)
        self.addCleanup(p.stdin.close)
        p.stdin.write(b"disk low: cache\ndisk low: cache; watcher stale\n")
        p.stdin.flush()                                 # the pipe stays open: a step that buffers would say nothing yet
        self.assertTrue(select.select([p.stdout], [], [], 20)[0], "the new alert was held back")
        self.assertEqual(p.stdout.readline(), b"watcher stale\n")

    def test_the_time_limit_example_ends_a_long_command(self):
        line = re.search(r"`(perl -e 'alarm.*?') 600 command`", page("OPERATIONS_ADDITIONS.md")).group(1)
        started = time.monotonic()
        self.assertNotEqual(subprocess.run(["/bin/sh", "-c", line + " 1 sleep 30"], stderr=subprocess.DEVNULL).returncode, 0)
        self.assertLess(time.monotonic() - started, 20)


class NoHome(unittest.TestCase):
    """The released guards match key paths by name or allow one folder; neither may open up when HOME is empty or unset."""

    def refused(self, script, event, *args):
        for home in ({}, {"HOME": ""}):
            r = subprocess.run([sys.executable, "-I", "-B", str(GUARDS / script), *args], input=json.dumps(event), text=True,
                               env={"PATH": "/usr/bin:/bin", **home}, capture_output=True)
            self.assertEqual(r.returncode, 2, (script, event, home, r.stderr))

    def test_key_paths_stay_refused(self):
        for path in ("~/.ssh/id_ed25519", "/.ssh/id_ed25519", "~/.aws/credentials"):
            self.refused("pretool_guard.py", {"tool_name": "Read", "tool_input": {"file_path": path}})
            self.refused("pretool_guard.py", {"tool_name": "Bash", "tool_input": {"command": "cat " + path}})

    def test_the_released_disk_watch_sees_what_a_container_vm_really_uses(self):
        """The VM's disk image is a sparse file: its nominal size says nothing, its allocated blocks do."""
        with tempfile.TemporaryDirectory() as top:
            folder = Path(os.path.realpath(top)) / "vm-disks"
            folder.mkdir()
            policy = {"path": top, "min_free_gb": 0, "max_growth_gb_per_hour": 10 ** 6, "state_file": str(Path(os.path.realpath(top)) / "state.json"),
                      "folders": [{"path": str(folder), "max_gb": 0.02}]}
            (Path(top) / "inventory.json").write_text(json.dumps(
                {"schema_version": 1, "agents": [], "watchers": [], "locks": [], "disk": policy}), encoding="utf-8")

            def watch():
                run = subprocess.run([sys.executable, "-I", "-B", str(GUARDS / "watchdog_probe.py"), "--inventory", str(Path(top) / "inventory.json")],
                                     capture_output=True, text=True, timeout=60)
                return [alert for alert in json.loads(run.stdout)["alerts"] if alert.startswith("folder")]
            with open(folder / "datadisk", "wb") as disk:
                disk.truncate(2 ** 30)
                disk.write(b"x" * 2 ** 20)
                disk.flush()
                os.fsync(disk.fileno())
                self.assertEqual(watch(), [])
                disk.write(b"x" * 40 * 2 ** 20)
                disk.flush()
                os.fsync(disk.fileno())
                alerts = watch()
                self.assertEqual(len(alerts), 1, alerts)
                self.assertIn("folder too large: %s: 0.0 GB" % folder, alerts[0])

    def test_a_reviewer_still_writes_only_its_folder(self):
        self.refused("role_write_guard.py", {"tool_name": "Write", "tool_input": {"file_path": "~/.ssh/authorized_keys"}},
                     "--role", "independent-verifier", "--root", os.path.realpath(ROOT))


def load_tests(loader: unittest.TestLoader, standard: unittest.TestSuite, pattern: str | None) -> unittest.TestSuite:
    for name in ("test_check_asks", "test_check_startup", "test_housekeeping_probe"):
        spec = importlib.util.spec_from_file_location("coding_candidate_" + name, CANDIDATE / "CONTROL" / "tests" / (name + ".py"))
        module = importlib.util.module_from_spec(spec)
        spec.loader.exec_module(module)
        standard.addTests(loader.loadTestsFromModule(module))
    return standard
