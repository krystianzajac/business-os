"""Priority class and maximum hold time of the heavy-job runner: a waiting normal job goes ahead of waiting low ones,
order of arrival holds inside a class, a running job is never stopped for a newer one, the hold limit ends only the
runner's own job and gives the lane back, and with no new option nothing changes."""
import importlib.util
import os
import subprocess
import time
import unittest
from pathlib import Path

spec = importlib.util.spec_from_file_location('heavy_run_tests', Path(__file__).resolve().parent / 'test_heavy_run.py')
base = importlib.util.module_from_spec(spec)
spec.loader.exec_module(base)
hr, until, alive = base.hr, base.until, base.alive


class Priority(base.Base):
    def tickets(self):
        q = self.root / 'queue'
        return sorted(n for n in os.listdir(q) if hr.TICKET.match(n)) if q.is_dir() else []

    def holding(self, *opts):
        """A job that runs until the file 'go' appears."""
        (self.top / 'p').unlink() if (self.top / 'p').exists() else None
        run = self.spawn(*opts, '--', '/bin/sh', '-c', 'echo $$ > %s; while [ ! -e %s ]; do sleep 0.05; done' % (self.top / 'p', self.top / 'go'))
        return run, self.pidfile('p')

    def queued(self, text, *opts):
        p = self.spawn(*opts, '--', '/bin/sh', '-c', text)
        self.assertIn('waiting', p.stderr.readline())
        return p

    def order(self, classes):
        """Start a holder, queue one job per class in the given order, release, and return the order they ran in."""
        log = self.top / 'log'
        holder, _ = self.holding()
        waiting = [self.queued('echo %s%d >> %s' % (c, i, log), *(['--priority', c] if c != 'default' else [])) for i, c in enumerate(classes)]
        (self.top / 'go').touch()
        self.assertEqual([w.wait(60) for w in [holder] + waiting], [0] * (len(classes) + 1))
        self.assertEqual(self.tickets(), [])
        return log.read_text().split()

    def test_a_waiting_normal_job_goes_ahead_of_waiting_low_ones(self):
        self.assertEqual(self.order(['low', 'low', 'normal']), ['normal2', 'low0', 'low1'])

    def test_order_of_arrival_holds_inside_a_class(self):
        self.assertEqual(self.order(['low', 'normal', 'low', 'default', 'normal', 'low']),
                         ['normal1', 'default3', 'normal4', 'low0', 'low2', 'low5'])

    def test_a_running_job_is_never_stopped_for_a_newer_one(self):
        low, pid = self.holding('--priority', 'low')
        normal = self.queued('touch %s' % (self.top / 'ran'))
        time.sleep(0.5)
        self.assertTrue(alive(pid))
        self.assertIsNone(low.poll())
        self.assertFalse((self.top / 'ran').exists())
        (self.top / 'go').touch()
        self.assertEqual((low.wait(60), normal.wait(60)), (0, 0))
        self.assertTrue((self.top / 'ran').exists())

    def test_the_class_is_in_the_ticket_and_no_option_leaves_it_as_before(self):
        a, b, c = self.store(), self.store(), self.store()
        t = (a.enqueue(), b.enqueue(low=True), c.enqueue())
        q = self.root / 'queue'
        self.assertEqual([(q / n).read_bytes() for n in t], [b'', hr.LOW, b''])
        self.assertEqual(a.ahead(), [])
        self.assertEqual(b.ahead(), [t[0], t[2]])       # a low job waits for every normal one, also a later one
        self.assertEqual(c.ahead(), [t[0]])             # a normal job waits for no low one
        for s in (a, b, c):
            s.leave()

    def test_a_stale_ticket_from_a_dead_process_is_ignored_and_goes(self):
        live = self.store()
        mine = live.enqueue(low=True)
        q = self.root / 'queue'
        later_normal = '%020d' % (int(mine) + 5)
        later_low = '%020d' % (int(mine) + 6)
        (q / later_normal).write_bytes(b'')             # nobody holds a lock on these: their processes died
        (q / later_low).write_bytes(hr.LOW)
        self.assertEqual(live.ahead(), [])
        self.assertEqual(self.tickets(), [mine])
        live.leave()

    def test_no_option_the_job_exit_code_is_unchanged(self):
        for code in (0, 3):
            r = self.sh('exit %d' % code)
            self.assertEqual(r.returncode, code, r.stderr)
        self.assertNotIn('capped', r.stderr)
        self.assertEqual(self.sh('exit 0', '--priority', 'normal').returncode, 0)

    def test_the_hold_limit_stops_its_own_job_and_gives_the_lane_back(self):
        bystander = subprocess.Popen(['sleep', '60'])
        self.addCleanup(bystander.kill)
        self.addCleanup(bystander.wait)
        r = self.sh("sh -c 'trap \"\" TERM; echo $$ > %s; sleep 60' & sleep 60" % (self.top / 'p'), '--max-hold-minutes', '0.03')
        self.assertEqual(r.returncode, hr.HELD, r.stderr)
        self.assertEqual(hr.HELD, 77)
        self.assertIn('--max-hold-minutes', r.stderr)
        self.assertFalse(alive(self.pidfile('p')))      # its own group, even one that ignores TERM
        self.assertIsNone(bystander.poll())             # nothing it did not start
        self.assertEqual(self.json('last')['code'], 77)
        self.assertEqual(self.tickets(), [])
        self.assertEqual(self.sh('exit 0', '--wait-minutes', '0').returncode, 0)   # the lane is free at once

    def test_the_hold_limit_gives_the_lane_to_the_next_job_in_order(self):
        long, _ = self.holding('--max-hold-minutes', '0.04')
        nxt = self.queued('touch %s' % (self.top / 'ran'), '--priority', 'low')
        self.assertEqual(long.wait(60), 77)
        self.assertEqual(nxt.wait(60), 0)
        self.assertTrue((self.top / 'ran').exists())

    def test_a_job_inside_its_hold_limit_is_not_touched(self):
        self.assertEqual(self.sh('exit 4', '--max-hold-minutes', '5').returncode, 4)
        self.assertEqual(self.sh('exit 0', '--max-hold-minutes', '5').returncode, 0)

    def test_the_shorter_of_the_two_limits_ends_the_job(self):
        self.assertEqual(self.sh('sleep 60', '--max-hold-minutes', '5', '--max-minutes', '0.02').returncode, 75)
        self.assertEqual(self.sh('sleep 60', '--max-hold-minutes', '0.02', '--max-minutes', '5').returncode, 77)

    def test_a_wait_above_the_limit_is_capped_out_loud(self):
        r = self.sh('exit 0', '--wait-minutes', '500')
        self.assertEqual(r.returncode, 0, r.stderr)
        self.assertIn('--wait-minutes 500 is capped at 120', r.stderr)
        for quiet in ('120', '5'):
            self.assertNotIn('capped', self.sh('exit 0', '--wait-minutes', quiet).stderr)
        self.assertNotIn('capped', self.sh('exit 0').stderr)

    def test_bad_options_are_refused(self):
        for opts in (('--priority', 'urgent', '--', 'true'), ('--max-hold-minutes', '0', '--', 'true'),
                     ('--max-hold-minutes', '-1', '--', 'true'), ('--priority', 'low', '--release'),
                     ('--max-hold-minutes', '5', '--release')):
            r = self.go(*opts)
            self.assertEqual(r.returncode, 2, (opts, r.stderr))
        self.assertEqual(self.tickets(), [])


if __name__ == '__main__':
    unittest.main()
