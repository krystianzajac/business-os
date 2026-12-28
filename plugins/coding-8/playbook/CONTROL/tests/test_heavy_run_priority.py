"""Priority class and maximum hold time of the heavy-job runner: a waiting normal job goes ahead of waiting low ones,
order of arrival holds inside a class, a running job is never stopped for a newer one, a low job never waits in a cycle
with a runner that follows the previous ordering rule, the choice to admit a low job and the taking of the lane are one
step, the earlier deadline of the two time limits is the one reported, the hold limit ends only the runner's own job and
gives the lane back, and without the new options scheduling, limits and exit codes are unchanged."""
import fcntl
import importlib.util
import os
import subprocess
import sys
import time
import unittest
from pathlib import Path
from unittest import mock

spec = importlib.util.spec_from_file_location('heavy_run_tests', Path(__file__).resolve().parent / 'test_heavy_run.py')
base = importlib.util.module_from_spec(spec)
spec.loader.exec_module(base)
hr, until, alive = base.hr, base.until, base.alive


class Priority(base.Base):
    def tickets(self, folder='queue'):
        q = self.root / folder
        return sorted(n for n in os.listdir(q) if hr.TICKET.match(n)) if q.is_dir() else []

    def everyone_gone(self):
        self.assertEqual((self.tickets(), self.tickets('queue-low')), ([], []))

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
        self.everyone_gone()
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

    def test_a_low_ticket_is_in_its_own_folder_and_a_normal_one_never_sees_it(self):
        a, b, c = self.store(), self.store(), self.store()
        t = (a.enqueue(), b.enqueue(low=True), c.enqueue())
        self.assertEqual(self.tickets(), [t[0], t[2]])  # the folder an older runner lists holds normal tickets only
        self.assertEqual(self.tickets('queue-low'), [t[1]])
        self.assertEqual(a.ahead(), [])
        self.assertEqual(c.ahead(), [t[0]])             # as before: a normal job waits for the earlier normal ones, and for no low one
        for s_ in (a, b, c):
            s_.leave()
        self.everyone_gone()

    def test_a_stale_ticket_from_a_dead_process_is_ignored_and_goes(self):
        low = self.store()
        mine = low.enqueue(low=True)
        later_normal, earlier_low, later_low = ('%020d' % n for n in (5, 0, 9))
        low.private_dir('queue')
        (self.root / 'queue' / later_normal).write_bytes(b'')   # nobody holds a lock on these: their processes died
        (self.root / 'queue-low' / earlier_low).write_bytes(b'')
        (self.root / 'queue-low' / later_low).write_bytes(b'')
        self.addCleanup(lambda: fcntl.flock(low.lock, fcntl.LOCK_UN))
        self.assertTrue(low.my_turn(time.monotonic() + 5))      # it is not kept waiting by any of them
        self.assertEqual((self.tickets(), self.tickets('queue-low')), ([], [mine, later_low]))   # dead ones before it and in front of it go
        low.leave()

    def test_no_option_the_job_exit_code_is_unchanged(self):
        for code in (0, 3):
            r = self.sh('exit %d' % code)
            self.assertEqual(r.returncode, code, r.stderr)
        self.assertNotIn('capped', r.stderr)
        self.assertEqual(self.sh('exit 0', '--priority', 'normal').returncode, 0)

    def test_the_hold_limit_stops_its_own_job_and_gives_the_lane_back(self):
        bystander = subprocess.Popen(['sleep', '60'])
        self.addCleanup(bystander.wait)                 # cleanups run in reverse order: it is killed first, then reaped
        self.addCleanup(bystander.kill)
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


    # ---- a low job and a runner that follows the previous ordering rule never wait for each other
    def test_a_low_job_and_a_runner_with_the_previous_rule_do_not_wait_in_a_cycle(self):
        low, old = self.store(), self.store()
        low.enqueue(low=True)
        old.enqueue()                                   # the previous rule: wait for every earlier ticket of queue/ only
        d = time.monotonic() + 5
        self.assertFalse(low.my_turn(d))                # the lane is free, but a normal ticket is alive
        self.assertTrue(old.ahead(d) == [] and old.take(old.lock, 0))   # the previous rule's own test: it goes
        fcntl.flock(old.lock, fcntl.LOCK_UN)
        old.leave()
        self.assertTrue(low.my_turn(d))
        fcntl.flock(low.lock, fcntl.LOCK_UN)
        low.leave()
        self.everyone_gone()

    def old_script(self):
        """The runner of the revision before this one, from Git; the test is skipped where that history is absent."""
        here = Path(__file__).resolve()
        try:
            text = subprocess.run(['git', '-C', str(here.parent), 'show', '8d55664:playbooks/coding/CONTROL/scripts/heavy_run.py'],
                                  stdout=subprocess.PIPE, stderr=subprocess.DEVNULL, check=True, timeout=30).stdout
        except (OSError, subprocess.SubprocessError):
            self.skipTest('the previous revision is not in this checkout')
        path = self.top / 'old_heavy_run.py'
        path.write_bytes(text)
        return path

    def test_a_real_previous_runner_and_a_low_job_both_finish_and_the_old_one_goes_first(self):
        old = self.old_script()
        log = self.top / 'log'
        holder, _ = self.holding()
        low = self.queued('echo low >> %s' % log, '--priority', 'low')
        args = [sys.executable, '-I', '-B', '-c', base.START % (str(old), 'pass'), str(self.root), '--', '/bin/sh', '-c', 'echo old >> %s' % log]
        previous = subprocess.Popen(args, stdout=subprocess.DEVNULL, stderr=subprocess.PIPE, universal_newlines=True)
        for f in (previous.stderr.close, previous.wait, lambda: previous.poll() is None and previous.kill()):
            self.addCleanup(f)
        self.assertIn('waiting', previous.stderr.readline())
        (self.top / 'go').touch()
        self.assertEqual([holder.wait(60), previous.wait(60), low.wait(60)], [0, 0, 0])   # no stall
        self.assertEqual(log.read_text().split(), ['old', 'low'])
        self.everyone_gone()

    # ---- choosing and taking the lane are one step
    def test_a_normal_ticket_already_there_keeps_a_low_job_out(self):
        low, normal = self.store(), self.store()
        low.enqueue(low=True)
        normal.enqueue()
        self.assertFalse(low.my_turn(time.monotonic() + 5))
        other = self.store()
        self.assertTrue(other.take(other.lock, 0))      # the lane lock was not taken by the low job
        fcntl.flock(other.lock, fcntl.LOCK_UN)
        low.leave()
        normal.leave()

    def test_no_normal_ticket_can_be_registered_between_the_check_and_the_lane_lock(self):
        low, late = self.store(), self.store()
        low.enqueue(low=True)
        real, seen = hr.Store.take, []

        def take(store, fd, seconds, each=lambda: None):
            if store is low and fd == low.lock and not seen:      # between the look at the queues and the lane lock
                seen.append('between')
                with self.assertRaises(hr.End) as cm:
                    late.enqueue(time.monotonic() + 0.3)            # a normal job arriving just now has to wait for the queue lock
                self.assertIn('BUSY', str(cm.exception))
            return real(store, fd, seconds, each)
        with mock.patch.object(hr.Store, 'take', take):
            self.assertTrue(low.my_turn(time.monotonic() + 5))
        self.assertEqual(seen, ['between'])
        self.addCleanup(lambda: fcntl.flock(low.lock, fcntl.LOCK_UN))
        late.enqueue(time.monotonic() + 5)                          # once the step is over it registers, and waits behind the running low job
        self.assertEqual(late.ahead(), [])
        self.assertFalse(late.take(late.lock, 0))
        low.leave()
        late.leave()

    # ---- the earlier of the two deadlines is reported
    def which_limit(self, minutes, hold):
        clock = [1000.0]
        fd = os.open(str(self.top), os.O_RDONLY)
        self.addCleanup(os.close, fd)
        store = self.store()

        def sleep(_seconds):
            clock[0] += 500.0                           # one poll later both deadlines are past
        with mock.patch.object(hr.time, 'monotonic', lambda: clock[0]), mock.patch.object(hr.time, 'sleep', sleep), \
                mock.patch.object(hr, 'has_ended', lambda *a: False), mock.patch.object(hr, 'space_is_low', lambda *a: ('no', '')), \
                mock.patch.object(hr, 'size', lambda *a, **k: ('no', 0)):
            with self.assertRaises(hr.End) as cm:
                hr.watch(store, 0, fd, fd, (0, 0, 0), 1.0, minutes, [], hold)
        return cm.exception.code

    def test_the_earlier_deadline_wins_also_when_both_are_past_in_one_poll(self):
        gap = 0.01 / 60                                 # ten milliseconds, far below one polling interval
        self.assertEqual(self.which_limit(0.5, 0.5 - gap), hr.HELD)       # the hold limit is earlier: 77
        self.assertEqual(self.which_limit(0.5 - gap, 0.5), hr.REFUSED)    # the account limit is earlier: 75
        self.assertEqual(self.which_limit(0.5, 0.5), hr.REFUSED)          # a tie goes to the account limit
        self.assertEqual(self.which_limit(0.5, 0.5 + gap), hr.REFUSED)
        self.assertEqual(self.which_limit(0.5, None), hr.REFUSED)

    # ---- what a waiting low job says
    def test_progress_tells_a_queue_wait_from_a_held_lane_and_the_last_line_names_no_job(self):
        holder, _ = self.holding()
        held = self.go('--priority', 'low', '--wait-minutes', '0.03', '--', 'true')
        self.assertEqual(held.returncode, 75, held.stderr)
        self.assertIn('no job is queued ahead of this one; waiting for the running job, held by project', held.stderr)
        self.assertTrue(held.stderr.rstrip().endswith(hr.EXPIRED), held.stderr)
        normal = self.queued('true')
        overtaken = self.go('--priority', 'low', '--wait-minutes', '0.03', '--', 'true')
        self.assertEqual(overtaken.returncode, 75, overtaken.stderr)
        self.assertIn('waiting in the queue behind 1 normal and 0 earlier low job(s)', overtaken.stderr)
        self.assertTrue(overtaken.stderr.rstrip().endswith(hr.EXPIRED), overtaken.stderr)
        self.assertIn('can be overtaken until its wait limit', overtaken.stderr)
        (self.top / 'go').touch()
        codes = (holder.wait(60), normal.wait(60))
        self.assertEqual(codes, (0, 0), 'holder said: %s; second said: %s' % (holder.stderr.read(), normal.stderr.read()))
        self.everyone_gone()


if __name__ == '__main__':
    unittest.main()
