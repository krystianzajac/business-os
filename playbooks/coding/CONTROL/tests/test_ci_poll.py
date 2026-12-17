"""Tests for ci_poll.py with a fake gh on PATH. Negative controls: failure, timeout, no gh, damaged JSON, a second poller of
the same run, a lock folder that is not private, bad arguments."""
from __future__ import annotations

import json
import os
import signal
import subprocess
import unittest

import fakes
from fakes import entry, run_view_entry

POLL = fakes.CI_POLL
KEY = "run view 123*"


class Base(unittest.TestCase):
    def setUp(self):
        self.sb = fakes.Sandbox(tools=("gh",))
        self.addCleanup(self.sb.close)
        self.locks = self.sb.root / "locks"

    def gh(self, *sequence, run="123"):
        self.sb.scenario({"gh": {f"run view {run}*": list(sequence)}})

    def poll(self, *args, run="123", timeout=60):
        return self.sb.run(POLL, "--interval", "0.05", "--lock-dir", str(self.locks), *args, run, timeout=timeout)

    def start(self, *args, run="123"):
        p = self.sb.popen(POLL, "--interval", "0.1", "--lock-dir", str(self.locks), *args, run)
        self.addCleanup(lambda: p.poll() is None and p.kill())
        return p


class Outcome(Base):
    def test_success_is_zero(self):
        self.gh(run_view_entry("in_progress", jobs=(("a", "in_progress"),)), run_view_entry("completed", "success"))
        r = self.poll()
        self.assertEqual(0, r.returncode, r.stderr)
        self.assertIn("completed success", r.stdout)

    def test_every_conclusion_but_success_is_one(self):
        for conclusion in ("failure", "cancelled", "skipped", "timed_out", "neutral", "startup_failure", None):
            with self.subTest(conclusion):
                self.gh(run_view_entry("completed", conclusion))
                self.assertEqual(1, self.poll().returncode)

    def test_a_line_only_when_the_state_changes(self):
        busy = run_view_entry("in_progress", jobs=(("a", "in_progress"), ("b", "queued")))
        self.gh(busy, busy, busy, busy,
                run_view_entry("in_progress", jobs=(("a", "completed"), ("b", "in_progress"))),
                run_view_entry("completed", "success", jobs=(("a", "completed"), ("b", "completed"))))
        r = self.poll()
        lines = r.stdout.strip().splitlines()
        self.assertEqual(0, r.returncode)
        self.assertEqual(3, len(lines), lines)
        self.assertIn("0 of 2 jobs done", lines[0])
        self.assertIn("1 of 2 jobs done", lines[1])
        self.assertIn("completed success", lines[2])

    def test_it_polls_the_run_at_least_until_it_completes(self):
        self.gh(run_view_entry("queued", jobs=()), run_view_entry("completed", "success"))
        self.poll()
        self.assertEqual(2, len(self.sb.calls("gh")))

    def test_the_gh_call_names_the_run_and_the_repo(self):
        self.gh(run_view_entry("completed", "success"))
        self.poll("--repo", "example/repo")
        call = self.sb.calls("gh")[0]
        self.assertEqual(["gh", "run", "view", "123", "--json"], call[:5])
        self.assertEqual(["--repo", "example/repo"], call[-2:])

    def test_the_time_limit_gives_75(self):
        self.gh(run_view_entry("in_progress", jobs=(("a", "in_progress"),)))
        r = self.poll("--max-minutes", "0.02")
        self.assertEqual(75, r.returncode)
        self.assertIn("watch ended", r.stdout)

    def test_a_signal_gives_128_plus_the_number(self):
        for signum, code in ((signal.SIGINT, 130), (signal.SIGTERM, 143)):
            with self.subTest(signum):
                self.gh(run_view_entry("in_progress", jobs=(("a", "in_progress"),)))
                p = self.start()
                p.stdout.readline()
                p.send_signal(signum)
                p.communicate(timeout=30)
                self.assertEqual(code, p.returncode)


class Errors(Base):
    def test_no_gh_is_an_error(self):
        sb = fakes.Sandbox(tools=())
        self.addCleanup(sb.close)
        r = sb.run(POLL, "--interval", "0.05", "--max-errors", "1", "--lock-dir", str(sb.root / "locks"), "123")
        self.assertEqual(2, r.returncode)
        self.assertIn("not installed", r.stdout)

    def test_damaged_json_is_an_error(self):
        for bad in ("{oops", "[]", '{"conclusion": "success"}', '{"status": "completed", "jobs": "x"}', ""):
            with self.subTest(bad):
                self.gh(entry(bad))
                r = self.poll("--max-errors", "1")
                self.assertEqual(2, r.returncode, r.stdout)
                self.assertNotIn("success", r.stdout)

    def test_a_failing_gh_is_an_error_after_the_allowed_number_of_reads(self):
        self.gh(entry(rc=1, err="HTTP 502"))
        r = self.poll("--max-errors", "3")
        self.assertEqual(2, r.returncode)
        self.assertEqual(3, len(self.sb.calls("gh")))

    def test_one_failed_read_between_good_ones_is_tolerated_and_silent(self):
        self.gh(entry(rc=1, err="HTTP 502"), run_view_entry("completed", "success"))
        r = self.poll()
        self.assertEqual(0, r.returncode)
        self.assertEqual(1, len(r.stdout.strip().splitlines()))

    def test_a_slow_gh_is_an_error_not_a_hang(self):
        self.gh(entry("{}", sleep=15))
        r = self.poll("--max-errors", "1", "--call-timeout", "1")
        self.assertEqual(2, r.returncode)
        self.assertIn("did not answer", r.stdout)

    def test_bad_run_ids_never_reach_gh(self):
        self.gh(run_view_entry("completed", "success"))
        for bad in ("abc", "12;ls", "", "1 2", "-1", "1" * 30):
            with self.subTest(bad):
                self.assertEqual(2, self.poll(run=bad).returncode)
        self.assertEqual([], self.sb.calls("gh"))

    def test_bad_options_are_refused(self):
        self.gh(run_view_entry("completed", "success"))
        for opts in (["--interval", "0"], ["--interval", "-1"], ["--max-minutes", "0"], ["--max-errors", "0"], ["--repo", "a b"],
                     ["--repo", "noslash"], ["--call-timeout", "0"]):
            with self.subTest(opts):
                r = self.sb.run(POLL, *opts, "--lock-dir", str(self.locks), "123")
                self.assertEqual(2, r.returncode)
        self.assertEqual([], self.sb.calls("gh"))

    def test_a_lock_folder_that_is_not_private_is_refused(self):
        self.gh(run_view_entry("completed", "success"))
        self.locks.mkdir(mode=0o755)
        os.chmod(self.locks, 0o755)
        r = self.poll()
        self.assertEqual(2, r.returncode)
        self.assertIn("not private", r.stderr)
        self.assertEqual([], self.sb.calls("gh"))

    def test_a_symlinked_lock_folder_is_refused(self):
        self.gh(run_view_entry("completed", "success"))
        real = self.sb.root / "real"
        real.mkdir(mode=0o700)
        self.locks.symlink_to(real)
        self.assertEqual(2, self.poll().returncode)


class OnePollerPerRun(Base):
    def test_a_second_poller_of_the_same_run_refuses_to_start(self):
        self.gh(run_view_entry("in_progress", jobs=(("a", "in_progress"),)))
        first = self.start()
        first.stdout.readline()                      # the first poller holds the lock once it has printed
        second = self.poll()
        self.assertEqual(2, second.returncode)
        self.assertIn("REFUSED", second.stderr)
        self.assertEqual("", second.stdout)
        # the refused poller never called gh itself: every call so far is the first poller's
        self.assertIsNone(first.poll())
        first.terminate()
        first.communicate(timeout=30)

    def test_another_run_is_not_blocked(self):
        self.sb.scenario({"gh": {"run view 123*": [run_view_entry("in_progress", jobs=(("a", "in_progress"),))],
                                 "run view 456*": [run_view_entry("completed", "success")]}})
        first = self.start()
        first.stdout.readline()
        other = self.poll(run="456")
        self.assertEqual(0, other.returncode, other.stderr)
        first.terminate()
        first.communicate(timeout=30)

    def test_the_lock_is_free_after_the_first_poller_dies(self):
        self.gh(run_view_entry("in_progress", jobs=(("a", "in_progress"),)))
        first = self.start()
        first.stdout.readline()
        first.kill()                                 # no clean-up runs; the system frees the lock
        first.communicate(timeout=30)
        self.gh(run_view_entry("completed", "success"))
        self.assertEqual(0, self.poll().returncode)

    def refused_while_held(self, held, later=(), later_run="123"):
        """Start a poller with the options `held`, then a second with `later`: the second must be refused."""
        self.gh(run_view_entry("in_progress", jobs=(("a", "in_progress"),)))
        first = self.start(*held)
        first.stdout.readline()
        second = self.poll(*later, run=later_run)
        self.assertEqual(2, second.returncode, second.stdout)
        self.assertIn("REFUSED", second.stderr)
        first.kill()
        first.communicate(timeout=30)

    def test_the_implicit_repository_and_an_explicit_one_take_the_same_lock(self):
        self.refused_while_held((), ("--repo", "example/repo"))
        self.refused_while_held(("--repo", "example/repo"), ())

    def test_every_spelling_of_the_repository_takes_the_same_lock_for_a_run_id(self):
        """A run id is unique on its own, so the lock is keyed on it alone: no spelling of the repository gets a second poller."""
        self.refused_while_held(("--repo", "example/one"), ("--repo", "example/two"))
        self.refused_while_held(("--repo", "Example/Repo"), ("--repo", "example/repo"))

    def test_a_run_id_with_leading_zeros_is_the_same_run(self):
        self.refused_while_held((), later_run="0123")


if __name__ == "__main__":
    unittest.main()
