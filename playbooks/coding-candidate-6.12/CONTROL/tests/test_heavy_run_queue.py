"""The in-order queue: later jobs never overtake earlier ones; a dead waiter or holder gives up its place; a signal ends
only the wait; waiting names the holder; every project of the account shares one store."""
import fcntl
import importlib.util
import os
import signal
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
        for sabotage in (True, False):                  # without the look the waiter refuses, as at f3e037b
            self.root = self.top / ('r%d' % sabotage)
            (self.top / 'go').unlink() if (self.top / 'go').exists() else None
            holder, job = self.holding()
            waiter = self.queued('touch %s' % (self.top / 'ran'), patch="m.Store.close_if_ended=lambda s,n,t:('unnamed','off',None)" if sabotage else 'pass')
            holder.send_signal(signal.SIGSTOP)          # so that it cannot close its own record
            os.kill(job, signal.SIGKILL)                # left a zombie until its runner is gone
            holder.kill()
            holder.wait()
            self.assertEqual(waiter.wait(30), 75 if sabotage else 0)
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


if __name__ == '__main__':
    unittest.main()
