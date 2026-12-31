"""The in-order queue: later jobs never overtake earlier ones; a dead waiter or holder gives up its place; a signal ends
only the wait; waiting names the holder; every project of the account shares one store."""
import fcntl
import importlib.util
import os
import signal
import subprocess
import sys
import time
import unittest
from pathlib import Path
from unittest import mock

spec = importlib.util.spec_from_file_location('heavy_run_tests', Path(__file__).resolve().parent / 'test_heavy_run.py')
base = importlib.util.module_from_spec(spec)
spec.loader.exec_module(base)
hr, until = base.hr, base.until


class Queue(base.Base):
    def tickets(self):
        q = self.root / 'queue'
        return sorted(n for n in os.listdir(q) if hr.TICKET.match(n)) if q.is_dir() else []

    def holding(self, **kw):
        """A job that runs until the file 'go' appears."""
        return self.running('while [ ! -e %s ]; do sleep 0.05; done' % (self.top / 'go'), **kw)

    def queued(self, text, *opts, **kw):
        """A job that has taken its ticket and said it waits; the line it said is kept in self.said."""
        p = self.spawn(*opts, '--', '/bin/sh', '-c', text, **kw)
        self.said = p.stderr.readline()
        self.assertIn('waiting', self.said)
        return p

    def test_jobs_start_in_the_order_they_arrived(self):
        log = self.top / 'log'
        for _ in range(3):
            log.write_text('')
            (self.top / 'go').unlink() if (self.top / 'go').exists() else None
            holder, _ = self.holding()
            waiting = [self.queued('echo %d >> %s' % (i, log)) for i in range(6)]
            time.sleep(0.5)
            (self.top / 'go').touch()
            self.assertEqual([w.wait(60) for w in [holder] + waiting], [0] * 7)
            self.assertEqual(log.read_text().split(), [str(i) for i in range(6)])
            self.assertEqual(self.tickets(), [])

    def test_a_dead_waiter_gives_up_its_place(self):
        holder, _ = self.holding()
        dead = self.queued('touch %s' % (self.top / 'dead-ran'))
        dead.kill()
        dead.wait()
        self.assertEqual(len(self.tickets()), 2)        # its ticket is still there, but nobody holds it
        newcomer = self.store()
        newcomer.enqueue()
        self.assertEqual(len(newcomer.ahead()), 1)      # it sees only the holder, and the dead ticket goes
        newcomer.leave()
        self.assertEqual(len(self.tickets()), 1)
        after = self.queued('touch %s' % (self.top / 'ran'))
        (self.top / 'go').touch()
        self.assertEqual((holder.wait(60), after.wait(60)), (0, 0))
        self.assertTrue((self.top / 'ran').exists())
        self.assertFalse((self.top / 'dead-ran').exists())
        self.assertEqual(self.tickets(), [])

    def test_a_ticket_that_leaves_between_the_open_and_the_lock_is_gone(self):
        first, second = self.store(), self.store()
        first.enqueue()
        second.enqueue()
        real = fcntl.flock

        def flock(fd, how):
            if how & fcntl.LOCK_SH:                     # second has opened the ticket of first, and first ends just now
                first.leave()
            return real(fd, how)
        with mock.patch.object(hr.fcntl, 'flock', flock):
            self.assertEqual(second.ahead(), [])
        self.assertEqual(self.tickets(), [second.ticket])
        second.leave()

    def test_a_signal_while_waiting_ends_only_the_wait(self):
        for n, code in ((signal.SIGINT, 130), (signal.SIGTERM, 143), (signal.SIGHUP, 129)):
            holder, _ = self.holding()
            waiter = self.queued('touch %s' % (self.top / 'ran'))
            waiter.send_signal(n)
            self.assertEqual(waiter.wait(20), code, n)
            self.assertIn('nothing ran', waiter.stderr.read())
            self.assertEqual(len(self.tickets()), 1)    # only the holder's
            self.assertIsNone(holder.poll())
            (self.top / 'go').touch()
            self.assertEqual(holder.wait(60), 0)
            (self.top / 'go').unlink()
            self.assertFalse((self.top / 'ran').exists())
            self.assertEqual(self.tickets(), [])

    def test_waiting_names_the_holder(self):
        holder, _ = self.holding(env=dict(os.environ, PLAYBOOK_HEAVY_PROJECT='alpha'))
        waiter = self.queued('true', env=dict(os.environ, PLAYBOOK_HEAVY_PROJECT='beta'))
        self.assertIn('held by project alpha, process %d, since ' % holder.pid, self.said)
        (self.top / 'go').touch()
        self.assertEqual((holder.wait(60), waiter.wait(60)), (0, 0))
        self.assertFalse((self.root / 'holder').exists())

    def test_a_holder_past_its_own_limit_is_called_overdue(self):
        store = self.store()
        store.write('holder', {'project': 'alpha', 'pid': os.getpid(), 'since': 'then', 'started': time.time() - 3600, 'max_minutes': 1})
        self.assertIn('OVERDUE', store.holder())
        store.write('holder', {'project': 'alpha', 'pid': os.getpid(), 'since': 'now', 'started': time.time(), 'max_minutes': 1})
        self.assertNotIn('OVERDUE', store.holder())
        os.unlink(str(self.root / 'holder'))
        self.assertEqual(store.holder(), 'holder not known')

    def test_a_dead_holder_with_a_live_job_refuses_until_the_job_ends(self):
        holder, job = self.holding()
        waiter = self.queued('touch %s' % (self.top / 'ran'))
        holder.kill()                                   # the runner dies; its job is still alive
        holder.wait()
        self.assertEqual(waiter.wait(20), 75)           # at once, not after the wait limit
        self.assertIn('its job (process %d or its group) is alive' % job, waiter.stderr.read())
        self.assertFalse((self.top / 'ran').exists())
        self.end(job)
        self.assertEqual(self.sh('true').returncode, 0)  # no --accept: its end is proven
        self.assertEqual(self.tickets(), [])

    def test_a_waiter_reclaims_a_dead_holder_whose_job_ended(self):
        for sabotage in (True, False):                  # without the look the waiter refuses
            self.root = self.top / ('r%d' % sabotage)
            (self.top / 'go').unlink() if (self.top / 'go').exists() else None
            holder, job = self.holding()
            waiter = self.queued('touch %s' % (self.top / 'ran'), patch="m.Store.close_if_ended=lambda s,n,t:('unnamed','off',None)" if sabotage else 'pass')
            holder.send_signal(signal.SIGSTOP)          # so that it cannot close its own record
            os.kill(job, signal.SIGKILL)                # left a zombie until its runner is gone
            until(lambda: hr.group_lives(job, 10) == 'no')   # its last 'sleep' can outlive the shell for a moment
            holder.kill()
            holder.wait()
            code = waiter.wait(30)
            self.assertEqual(code, 75 if sabotage else 0, waiter.stderr.read())
            self.assertEqual((self.top / 'ran').exists(), not sabotage)
            if not sabotage:
                record = self.record()
                self.assertEqual((record['closed'], record['ended']), (True, 'proven'))
            self.assertEqual(self.tickets(), [])

    def test_one_deadline_covers_a_queue_that_stays_locked(self):
        counter = self.store().file('queue.lock')
        late = "m.Store.take=lambda s,fd,sec,*a,t=m.Store.take:t(s,fd,max(sec,8),*a)"     # a lock wait with its own clock
        fcntl.flock(counter, fcntl.LOCK_EX)             # locked before the request takes its ticket
        try:
            for patch, low, high in (('pass', 2.5, 6), (late, 7.5, 20)):
                began = time.monotonic()
                r = self.sh('touch %s' % (self.top / 'ran'), '--wait-minutes', '0.05', patch=patch)
                took = time.monotonic() - began
                self.assertEqual(r.returncode, 75, r.stderr)
                self.assertTrue(low < took < high, (patch, took))
                self.assertIn('BUSY', r.stderr)
        finally:
            fcntl.flock(counter, fcntl.LOCK_UN)
        self.assertFalse((self.top / 'ran').exists())
        holder, _ = self.holding()                      # locked while it waits: its look at the queue must not block
        blocking = "m.Store.ahead=lambda s,d=None,o=m.Store.ahead:(m.fcntl.flock(s.counter,m.fcntl.LOCK_EX),o(s,d))[1]"
        for patch, on_time in (('pass', True), (blocking, False)):
            began = time.monotonic()
            waiter = self.queued('touch %s' % (self.top / 'ran'), '--wait-minutes', '0.05', patch=patch)
            fcntl.flock(counter, fcntl.LOCK_EX)
            until(lambda: waiter.poll() is not None, 8)
            ended = waiter.poll() is not None
            fcntl.flock(counter, fcntl.LOCK_UN)
            self.assertEqual(waiter.wait(30), 75)
            self.assertEqual(ended, on_time, patch)
            self.assertEqual(time.monotonic() - began < 7, on_time, patch)
        self.assertFalse((self.top / 'ran').exists())
        (self.top / 'go').touch()
        self.assertEqual(holder.wait(60), 0)
        self.assertEqual(self.tickets(), [])

    def clocked(self, module, release_at, each_costs=0.0):
        """A controlled monotonic clock: sleeping moves it on; another holder keeps the queue lock until release_at."""
        clock = [1000.0]
        other = os.open(str(self.root / 'queue.lock'), os.O_RDWR | os.O_CREAT, 0o600)
        self.addCleanup(os.close, other)
        fcntl.flock(other, fcntl.LOCK_EX)

        def sleep(seconds):
            clock[0] += seconds
            if clock[0] >= 1000.0 + release_at:
                fcntl.flock(other, fcntl.LOCK_UN)

        def each():
            clock[0] += each_costs
        if release_at <= 0:
            fcntl.flock(other, fcntl.LOCK_UN)
        self.release = lambda: fcntl.flock(other, fcntl.LOCK_UN)
        return clock, mock.patch.multiple(module.time, monotonic=lambda: clock[0], sleep=sleep), each

    def turn(self, module, budget, release_at, each_costs=0.0, once=False):
        """(granted, clock when it answered, whether the lane lock is free for others afterwards)."""
        store = module.Store(str(self.root))
        store.enqueue()
        clock, patched, each = self.clocked(module, release_at, each_costs)
        try:
            with patched:
                granted = store.wait_turn(clock[0] + budget, each, once=once)
                at = round(clock[0] - 1000.0, 6)
        finally:
            self.release()
            store.leave()
        probe = self.store()
        free = probe.take(probe.lock, 0)
        if free:
            fcntl.flock(probe.lock, fcntl.LOCK_UN)
        if granted:
            fcntl.flock(store.lock, fcntl.LOCK_UN)
        return granted, at, free

    def mutant(self, *pairs):
        """The script with fixes taken out: (old, new) pairs, each found once."""
        text = base.SCRIPT.read_text()
        for old, new in pairs:
            self.assertEqual(text.count(old), 1, old)
            text = text.replace(old, new)
        module = type(hr)('heavy_run_mutant')
        exec(compile(text, str(base.SCRIPT), 'exec'), module.__dict__)
        return module

    def test_a_turn_after_the_deadline_is_refused_on_a_controlled_clock(self):
        # A 20 ms budget, the queue locked until 60 ms; the turn came at 100 ms.
        granted, at, free = self.turn(hr, 0.02, 0.06)
        self.assertFalse(granted)
        self.assertLessEqual(at, 0.02)                  # it answered at its deadline, not a polling interval later
        self.assertTrue(free)
        retry = ("                time.sleep(min(0.1, left))\n                if time.monotonic() >= end:\n                    return False\n",
                 "                time.sleep(0.1)\n")
        check = ("                if once or time.monotonic() <= deadline:\n", "                if True:\n")
        self.assertEqual(self.turn(self.mutant(retry), 0.02, 0.06)[:2], (False, 0.1))         # without the bounded retry: it answers at 100 ms
        self.assertEqual(self.turn(self.mutant(retry, check), 0.02, 0.06)[:2], (True, 0.1))  # without both: the turn at 100 ms
        # The lock is free at once, but the look itself ends past the deadline: the turn is given back.
        granted, at, free = self.turn(hr, 0.02, 0, each_costs=0.03)
        self.assertEqual((granted, free), (False, True))
        self.assertTrue(self.turn(self.mutant(check), 0.02, 0, each_costs=0.03)[0])          # without the check at the turn
        # A zero budget keeps its one immediate attempt, and only that.
        self.assertEqual(self.turn(hr, 0, 0, once=True)[:2], (True, 0))
        self.assertEqual(self.turn(hr, 0, 0.001, once=True)[:2], (False, 0))

    def test_a_queue_released_just_after_the_deadline_is_busy_and_starts_nothing(self):
        self.store()
        clock, patched, _ = self.clocked(hr, 0.0201)
        signals = {n: signal.getsignal(n) for n in hr.SIGNALS}
        try:
            with patched, mock.patch.object(hr.os, 'fork', side_effect=AssertionError('a job was started')):
                code = hr.main(['--wait-minutes', str(0.02 / 60), '--', 'touch', str(self.top / 'ran')], root=str(self.root))
        finally:
            for n, h in signals.items():
                signal.signal(n, h)
        self.assertEqual(code, 75)
        self.assertLessEqual(round(clock[0] - 1000.0, 6), 0.02)
        self.assertFalse((self.top / 'ran').exists())
        self.assertFalse((self.root / 'holder').exists())
        self.assertEqual(self.tickets(), [])

    def admission(self, budget, admit=None, look=None, mutant=None):
        """hr.main on a controlled clock with one open run record: (code, clock at the end, seconds each look was given, forked)."""
        module = mutant or hr
        self.calls = getattr(self, 'calls', 0) + 1
        self.root = self.top / ('admission%d' % self.calls)    # in this process the lane lock stays with each call's store
        store = self.store()
        store.write('run-' + 'c' * 16 + '.json', {'closed': False, 'child': 999999, 'start': None})
        clock, patched, _ = self.clocked(module, 0)
        given, forked = [], []
        def close_if_ended(s, n, seconds):
            given.append(seconds)
            return ('yes', 'alive', {'accepted': {'who': 'lead'}}) if admit is None else ('no', 'ended', None)
        # The host's own free disk and memory are not what is tested here: with little of either, no variant would start.
        patches = [mock.patch.object(module.Store, 'close_if_ended', close_if_ended),
                   mock.patch.multiple(module, space_is_low=lambda *_: ('no', ''), memory_is_low=lambda *_: ('no', '')),
                   mock.patch.object(module.os, 'fork', side_effect=lambda: forked.append(1) or (_ for _ in ()).throw(module.End(75, 'x')))]
        if admit is not None:
            patches.append(mock.patch.object(module.Store, 'admit', lambda s, c, d=None, quiet=False, o=module.Store.admit: admit(clock, o, s, c, d, quiet)))
        signals = {n: signal.getsignal(n) for n in hr.SIGNALS}
        try:
            with patched, patches[0], patches[1], patches[2], (patches[3] if admit is not None else mock.patch.object(module, 'GRACE', module.GRACE)):
                code = module.main(['--wait-minutes', str(budget / 60), '--', 'touch', str(self.top / 'ran')], root=str(self.root))
        finally:
            for n, h in signals.items():
                signal.signal(n, h)
        return code, round(clock[0] - 1000.0, 6), given, bool(forked)

    def test_the_wait_for_accepted_work_keeps_the_one_deadline_on_a_controlled_clock(self):
        # An end proven only after the deadline gives the turn back.
        def late(clock, real, s, c, d, quiet):
            clock[0] += 0.05                            # the look took 50 ms; the budget was 20 ms
            return None
        code, at, _, forked = self.admission(0.02, admit=late)
        self.assertEqual((code, forked), (75, False))
        self.assertFalse((self.top / 'ran').exists())
        check = ("                    if waiting is None and budget and time.monotonic() > deadline:\n", "                    if False:\n")
        self.assertTrue(self.admission(0.02, admit=late, mutant=self.mutant(check))[3])     # without the check: it starts
        # Each look is bounded by the time left, with no minimum of its own.
        code, at, given, forked = self.admission(0.02)
        self.assertEqual((code, forked), (75, False))
        self.assertTrue(given and all(0 <= g <= 0.02 for g in given), given)
        floor = ("close_if_ended(name, min(30, left_of(deadline)))", "close_if_ended(name, min(30, max(1, left_of(deadline))))")
        self.assertTrue(all(g == 1 for g in self.admission(0.02, mutant=self.mutant(floor))[2]))
        # A zero budget keeps one immediate attempt: its looks share one second, and nothing waits.
        code, at, given, forked = self.admission(0)
        self.assertEqual((code, forked), (75, False))
        self.assertEqual(len(given), 1)
        self.assertTrue(0 < given[0] <= hr.ONCE_LOOK, given)

    def test_numbers_are_never_reused_while_a_ticket_is_there(self):
        store = self.store()
        first = store.enqueue()
        other = self.store()
        second = other.enqueue()
        self.assertLess(first, second)
        self.assertEqual(other.ahead(), [first])
        store.leave()
        self.assertEqual(other.ahead(), [])
        other.leave()

    def test_a_crashed_draft_is_swept_and_a_live_one_kept(self):
        # B37: a process that died between creating its draft ticket and renaming it leaves .new-<hex>.
        store = self.store()
        store.enqueue(); store.leave()
        q = self.root / 'queue'
        for n in range(3):
            (q / ('.new-%016x' % n)).write_bytes(b'')
        live = os.open(q / '.new-ffffffffffffffff', os.O_RDWR | os.O_CREAT, 0o600)
        fcntl.flock(live, fcntl.LOCK_EX | fcntl.LOCK_NB)
        try:
            other = self.store()
            other.enqueue()
            left = sorted(n for n in os.listdir(q) if n.startswith('.new-'))
            self.assertEqual(left, ['.new-ffffffffffffffff'])
            other.leave()
        finally:
            os.close(live)

    def test_one_store_for_every_project_of_the_account(self):
        import pwd
        seen = []
        home = os.path.join(os.path.realpath(pwd.getpwuid(os.geteuid()).pw_dir), '.playbook-heavy')
        for project, cwd in (('alpha', str(self.top)), ('beta', '/')):
            old = os.getcwd()
            os.chdir(cwd)
            try:
                with mock.patch.dict(os.environ, {'PLAYBOOK_HEAVY_PROJECT': project}), \
                        mock.patch.object(hr, 'Store', side_effect=lambda p: seen.append(p) or (_ for _ in ()).throw(hr.End(75, 'x'))):
                    hr.main(['--', 'true'])
            finally:
                os.chdir(old)
        self.assertEqual(seen, [home, home])


class Load(base.Base):
    """The load average is recorded at the start and the end of each hold; a rise of more than one load per core is
    reported as a signal to look. The readings are injected: a one-minute average cannot name a source or prove a short
    burst, so these tests prove the threshold and the bookkeeping, not detection."""
    def loads(self, *values):
        return "m.LOAD_MARGIN=4.0;it=iter(%r);m.load=lambda:next(it)" % (list(values),)

    def test_a_quiet_hold_records_both_readings_and_says_nothing(self):
        r = self.go('--', 'true', patch=self.loads(2.0, 5.5))
        self.assertEqual(r.returncode, 0)
        self.assertNotIn('LOAD', r.stderr)
        last = self.json('last')
        self.assertEqual((last['load_start'], last['load_end'], last['load_rose']), (2.0, 5.5, 'no'))

    def test_injected_readings_above_the_margin_are_reported_as_load_rose(self):
        r = self.go('--', 'true', patch=self.loads(6.0, 29.0))
        self.assertEqual(r.returncode, 0)               # reported, not judged: the job's own code stands
        self.assertIn('LOAD ROSE: load average 6.00 at the start of this hold, 29.00 at its end', r.stderr)
        last = self.json('last')
        self.assertEqual((last['load_start'], last['load_end'], last['load_rose']), (6.0, 29.0, 'yes'))

    def test_an_unreadable_load_is_unknown_never_quiet(self):
        r = self.go('--', 'true', patch=self.loads(None, 3.0))
        self.assertIn('LOAD UNKNOWN', r.stderr)
        self.assertEqual(self.json('last')['load_rose'], 'unknown')

    def test_a_closed_stderr_reader_never_changes_the_exit_code(self):
        for readings in ((None, None), (6.0, 29.0), (6.0, None)):
            self.root = self.top / ('closed%d' % len(os.listdir(self.top)))
            for code in (0, 5):
                p = subprocess.Popen(self.args('--', '/bin/sh', '-c', 'exit %d' % code, patch=self.loads(*readings)),
                                     stdout=subprocess.DEVNULL, stderr=subprocess.PIPE)
                p.stderr.close()
                self.assertEqual(p.wait(60), code, readings)
                self.assertEqual(self.json('last')['code'], code, readings)
                self.assertGone()

    def test_an_unconfirmed_end_is_unknown_never_a_rise(self):
        r = self.go('--', 'true', patch=self.loads(1.0, 99.0) + ";m.group_lives=lambda c,s:'unknown'")
        self.assertEqual(r.returncode, 76)
        self.assertNotIn('LOAD ROSE', r.stderr)
        self.assertIn('LOAD UNKNOWN: the end of this hold is not confirmed', r.stderr)
        self.assertIs(self.record()['closed'], False)

    def test_a_refusal_before_the_job_ran_is_not_a_quiet_run(self):
        r = self.go('--', 'true', patch=self.loads(None, None) + ";m.volume_is_supported=lambda p:('no','not this disk')")
        self.assertEqual(r.returncode, 75)
        self.assertNotIn('LOAD', r.stderr)
        last = self.json('last')
        self.assertEqual((last['load_end'], last['load_rose']), (None, 'not started'))

    def test_the_start_reading_is_in_the_open_record(self):
        run, _ = self.running(patch="m.load=lambda:1.25")
        until(lambda: self.record().get('child'))
        self.assertEqual(self.record()['load_start'], 1.25)
        run.kill()

    def test_the_reading(self):
        self.assertIsInstance(hr.load(), float)
        for broken in (OSError, AttributeError):
            with mock.patch.object(hr.os, 'getloadavg', side_effect=broken):
                self.assertIsNone(hr.load())
        with mock.patch.object(hr.os, 'getloadavg', return_value=(float('nan'), 0.0, 0.0)):
            self.assertIsNone(hr.load())
        self.assertEqual(hr.load_rose(1.0, 1.0 + hr.LOAD_MARGIN)[0], 'no')
        self.assertEqual(hr.load_rose(1.0, 1.1 + hr.LOAD_MARGIN)[0], 'yes')
        self.assertEqual(hr.load_rose(0.0, hr.LOAD_MARGIN + 0.0009765625)[0], 'yes')   # compared unrounded
        with mock.patch.object(hr.os, 'getloadavg', return_value=(1.23456, 0.0, 0.0)):
            self.assertEqual(hr.load(), 1.23456)


if __name__ == '__main__':
    unittest.main()
