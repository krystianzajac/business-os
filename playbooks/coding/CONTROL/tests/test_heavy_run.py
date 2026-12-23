"""The heavy-job runner: each guard has a test that fails without it, and every inspection is yes, no or unknown."""
import fcntl
import importlib.util
import json
import os
import random
import shutil
import signal
import subprocess
import sys
import tempfile
import time
import unittest
from pathlib import Path
from unittest import mock

SCRIPT = Path(__file__).resolve().parents[1] / 'scripts/heavy_run.py'
spec = importlib.util.spec_from_file_location('heavy_run', SCRIPT)
hr = importlib.util.module_from_spec(spec)
spec.loader.exec_module(hr)
# The real command line has no way to choose a folder; tests pass one in code. The volume is judged in its own tests.
START = ("import importlib.util as u,sys;s=u.spec_from_file_location('h',%r);m=u.module_from_spec(s);s.loader.exec_module(m);"
         "m.LIMITS['floor_share']=0.0;m.temp_area=lambda:sys.argv[1];m.volume_is_supported=lambda p:('yes','');%s;sys.exit(m.main(sys.argv[2:],root=sys.argv[1]))")


def alive(pid):
    try:
        os.kill(pid, 0)
        return True
    except ProcessLookupError:
        return False


def until(fn, seconds=15):
    end = time.monotonic() + seconds
    while time.monotonic() < end and not fn():
        time.sleep(0.05)
    return fn()


class Base(unittest.TestCase):
    def setUp(self):
        temp = tempfile.TemporaryDirectory()
        self.addCleanup(temp.cleanup)
        self.top = Path(os.path.realpath(temp.name))
        self.root = self.top / 'root'
        self.pids = []
        self.addCleanup(self.end_what_is_left)

    def end_what_is_left(self):
        for name in ('p', 'c'):                         # also when the test failed before it read them
            path = self.top / name
            if path.exists() and path.read_text().strip().isdigit():
                self.pids.append(int(path.read_text()))
        for p in set(self.pids):
            if alive(p):
                os.kill(p, signal.SIGKILL)

    @property
    def run_dir(self):
        """The one run folder in the store, or a name that does not exist."""
        found = [p for p in self.root.iterdir() if hr.NAME.match(p.name) and p.suffix == ''] if self.root.is_dir() else []
        self.assertLessEqual(len(found), 1)
        return found[0] if found else self.root / 'none'

    def args(self, *a, patch='pass'):
        return [sys.executable, '-I', '-B', '-c', START % (str(SCRIPT), patch), str(self.root), *map(str, a)]

    def go(self, *a, patch='pass', timeout=60, **kw):
        return subprocess.run(self.args(*a, patch=patch), stdout=subprocess.PIPE, stderr=subprocess.PIPE, universal_newlines=True, timeout=timeout, **kw)

    def spawn(self, *a, patch='pass', **kw):
        p = subprocess.Popen(self.args(*a, patch=patch), stdout=subprocess.DEVNULL, stderr=subprocess.PIPE, universal_newlines=True, **kw)
        for f in (p.stderr.close, p.wait, lambda: p.poll() is None and p.kill()):
            self.addCleanup(f)
        return p

    def sh(self, text, *opts, **kw):
        return self.go(*opts, '--', '/bin/sh', '-c', text, **kw)

    def pidfile(self, name):
        path = self.top / name
        until(lambda: path.exists() and path.read_text().strip())
        self.pids.append(int(path.read_text()))
        return self.pids[-1]

    def running(self, text='exec sleep 60', **kw):
        (self.top / 'p').unlink() if (self.top / 'p').exists() else None
        run = self.spawn('--', '/bin/sh', '-c', 'echo $$ > %s; %s' % (self.top / 'p', text), **kw)
        return run, self.pidfile('p')

    def json(self, name):
        try:
            return json.loads((self.root / name).read_text())
        except (FileNotFoundError, ValueError):
            return {}

    def record(self):
        return self.json(self.run_dir.name + '.json')

    def crashed(self, text='exec sleep 60'):
        run, pid = self.running(text)
        run.kill()
        run.wait()
        return pid

    def end(self, *pids):
        for p in pids:
            if alive(p):
                os.kill(p, signal.SIGKILL)
            until(lambda: not alive(p))

    def leftover(self, text='x'):
        """What a crash leaves, with its job ended."""
        pid = self.crashed('printf %s > "$TMPDIR/f"; exec sleep 60' % text)
        until(lambda: (self.run_dir / 'f').exists())
        self.end(pid)

    def accept(self, name=None, who='lead'):
        return self.go('--accept', name or self.run_dir.name, '--who', who)

    def stop(self, *a, **kw):
        return self.go('--stop', '--who', 'lead', '--why', 'disk alert', *a, **kw)

    def hold(self, who='lead', why='disk alert', **kw):
        return self.go('--hold', '--who', who, '--why', why, **kw)

    def line_with(self, p, word):
        """The first line p says that holds word; the lines before it are kept in self.before."""
        self.before = []
        for line in iter(p.stderr.readline, ''):
            if word in line:
                return line
            self.before.append(line)
        self.fail('%r was never said: %r' % (word, self.before))

    def assertGone(self):
        self.assertFalse(os.path.lexists(str(self.run_dir)))

    def store(self):
        return hr.Store(str(self.root))


class OneAtATime(Base):
    def test_they_never_overlap(self):
        log = self.top / 'log'
        runs = [self.spawn('--', '/bin/sh', '-c', 'echo + >> %s; sleep 1; echo - >> %s' % (log, log)) for _ in range(3)]
        self.assertEqual([r.wait(60) for r in runs], [0, 0, 0])
        self.assertEqual(log.read_text().split(), ['+', '-'] * 3)
        self.assertGone()

    def test_several_first_starts_at_once(self):
        for i in range(12):
            self.root = self.top / ('fresh%d' % i)
            runs = [self.spawn('--', 'true') for _ in range(5)]
            self.assertEqual([r.wait(60) for r in runs], [0] * 5)

    def test_waiting_has_a_limit(self):
        self.running()
        r = self.sh('true', '--wait-minutes', '0.01')
        self.assertEqual(r.returncode, 75)
        self.assertIn('BUSY', r.stderr)

    def test_inside_a_run_refuses_at_once(self):
        inner = ' '.join("'%s'" % x.replace("'", "'\\''") for x in self.args('--', 'true'))
        r = self.go('--', '/bin/sh', '-c', inner)
        self.assertEqual(r.returncode, 75)
        self.assertIn('do not nest', r.stderr)


class Exits(Base):
    def test_codes(self):
        for text, want in (('exit 0', 0), ('exit 7', 7), ('kill -9 $$', 137), ('kill -TERM $$', 143)):
            self.assertEqual(self.sh(text).returncode, want, text)
            self.assertGone()
        self.assertEqual(self.go('--', '/no/such/command').returncode, 127)
        self.assertEqual(self.go('--', str(SCRIPT.parent)).returncode, 126)
        self.assertGone()

    def test_signals_end_the_job_and_remove_the_folder(self):
        for n in hr.SIGNALS:
            (self.top / 'p').unlink() if (self.top / 'p').exists() else None
            run, pid = self.running('echo x > "$TMPDIR/f"; sleep 60')
            run.send_signal(n)
            self.assertEqual(run.wait(30), 128 + n)
            self.assertFalse(alive(pid))
            self.assertGone()

    def test_the_whole_group_ends_also_when_it_ignores_term(self):
        r = self.sh("sh -c 'trap \"\" TERM; echo $$ > %s; i=0; while [ $i -lt 60 ]; do sleep 1; i=$((i+1)); done' & sleep 60" % (self.top / 'p'), '--max-minutes', '0.04')
        self.assertEqual(r.returncode, 75)
        self.assertFalse(alive(self.pidfile('p')))
        self.assertGone()

    def test_background_child_after_a_normal_end(self):
        r = self.sh('sleep 60 & echo $! > %s; exit 0' % (self.top / 'p'))
        self.assertEqual(r.returncode, 0, r.stderr)
        self.assertFalse(alive(self.pidfile('p')))

    def test_a_daemon_of_the_job_cannot_hold_the_lane(self):
        job = "import os,time\nif os.fork()==0:\n os.setsid()\n os.close(1);os.close(2)\n open(%r,'w').write(str(os.getpid()))\n time.sleep(60)\nfor _ in range(1200):\n if os.path.exists(%r): break\n time.sleep(.05)" % (str(self.top / 'p'), str(self.top / 'p'))
        self.assertEqual(self.go('--', sys.executable, '-c', job).returncode, 0)
        self.assertTrue(alive(self.pidfile('p')))       # it left the group: the declared gap
        self.assertEqual(self.sh('true', '--wait-minutes', '0').returncode, 0)

    def test_no_child_has_the_locks(self):
        job = "import os\nfor n in range(3,256):\n try: print('open', n, os.fstat(n).st_ino)\n except OSError: pass"
        r = self.go('--', sys.executable, '-c', job)
        self.assertEqual((r.returncode, r.stdout), (0, ''))

    def test_the_child_never_returns_into_the_runner(self):
        for error in ("m.os.open('/no/such',0)", '1/0'):
            r = self.go('--', 'true', patch="m.os.setsid=lambda:%s" % error)
            self.assertEqual(r.returncode, 127 if 'open' in error else 126)
            self.assertLessEqual(r.stderr.count('heavy_run:'), 1)
            self.assertGone()

    def test_an_ignored_sigchld_is_set_back(self):
        patch = "m.signal.signal(m.signal.SIGCHLD,m.signal.SIG_IGN)"
        for text, want in (('exit 0', 0), ('exit 7', 7), ('sleep 60 & exit 3', 3)):
            r = self.sh(text, patch=patch)
            self.assertEqual((r.returncode, r.stderr), (want, ''))
        r = self.sh('touch %s' % (self.top / 'ran'), patch="m.signal.signal=lambda n,h,o=m.signal.signal:o(n,h) if n!=m.signal.SIGCHLD else None;m.signal.getsignal=lambda n:m.signal.SIG_IGN")
        self.assertEqual(r.returncode, 76)
        self.assertIn('SIGCHLD', r.stderr)
        self.assertFalse((self.top / 'ran').exists())

    def test_the_end_is_seen_without_reaping(self):
        child = os.fork()
        if child == 0:
            os._exit(5)
        queue = None if hasattr(os, 'waitid') else hr.select.kqueue()
        self.assertTrue(until(lambda: hr.has_ended(child, queue)))
        self.assertTrue(hr.has_ended(child, queue) or queue is not None)
        os.kill(child, 0)                               # its number is still taken
        self.assertEqual(os.WEXITSTATUS(os.waitpid(child, 0)[1]), 5)
        late = os.fork()
        if late == 0:
            os._exit(0)
        time.sleep(0.3)
        self.assertTrue(hr.has_ended(late, None if hasattr(os, 'waitid') else hr.select.kqueue()))
        os.waitpid(late, 0)
        gone = mock.Mock(control=mock.Mock(side_effect=ProcessLookupError(3, 'x')))
        with mock.patch.object(hr.select, 'kevent', create=True), mock.patch.multiple(hr.select, create=True, KQ_FILTER_PROC=0, KQ_EV_ADD=0, KQ_NOTE_EXIT=0):
            self.assertTrue(hr.has_ended(1, gone))
        live = subprocess.Popen(['sleep', '60'])
        self.assertFalse(hr.has_ended(live.pid, None if hasattr(os, 'waitid') else hr.select.kqueue()))
        live.kill()
        live.wait()

    def test_environment(self):
        env = {'PATH': '/usr/bin:/bin', 'TMPDIR': '/nowhere', 'KEEP': 'me'}
        got = dict(line.split('=', 1) for line in self.go('--', '/usr/bin/env', env=env).stdout.splitlines())
        self.assertEqual({got[k].rstrip('/') for k in ('TMPDIR', 'TMP', 'TEMP')}, {got['TMP']})
        self.assertRegex(got['TMP'], r'^%s/run-[0-9a-f]{16}$' % self.root)
        self.assertEqual((got['KEEP'], got['PATH']), ('me', env['PATH']))
        self.assertLessEqual(set(got) - set(env), {'TMP', 'TEMP', 'PLAYBOOK_HEAVY_RUN', 'NODE_DISABLE_COMPILE_CACHE', 'PWTEST_CACHE_DIR', '__CF_USER_TEXT_ENCODING', 'LC_CTYPE'})

    def test_no_process_of_these_tests_can_outlive_a_minute(self):
        source = Path(__file__).read_text()             # a killed run ends no process: each must end by itself
        for word in ('while ' + ':', 'while ' + 'true', 'while ' + 'True', 'while ' + 'not os.path', 'while [ ' + '! -e'):
            self.assertNotIn(word, source)
        self.assertLessEqual({int(n) for n in __import__('re').findall(r'sleep[ (](\d+)', source)} - set(range(61)), set())

    def test_nothing_is_skipped(self):
        source = Path(__file__).read_text()
        self.assertNotIn('unittest.' + 'skip', source)
        self.assertNotIn('self.' + 'skipTest', source)

    def test_usage(self):
        for a in ([], ['--clean', '--', 'true'], ['--floor-gb', 'nan', '--', 'true'], ['--ceiling-gb', '-1', '--', 'true'], ['--root', '/x', '--', 'true'], ['--hold'], ['--stop', '--who', 'x'],
                  ['--hold', '--who', ' ', '--why', 'y'], ['--stop', '--release'], ['--clean'], ['--accept', 'x'], ['--stop', '--who', 'x', '--why', 'y', '--', 'true']):
            self.assertEqual(self.go(*a).returncode, 2, a)
        self.assertFalse(self.root.exists())

    def test_links_inside_go_and_their_targets_stay(self):
        out = self.top / 'out'
        out.mkdir()
        (out / 'f').write_text('keep')
        self.sh('ln -s %s "$TMPDIR/d"; ln -s %s/f "$TMPDIR/f"; mkdir "$TMPDIR/x"; ln -s ../../.. "$TMPDIR/x/up"; ln %s/f "$TMPDIR/hard"' % ((out,) * 3))
        self.assertEqual((out / 'f').read_text(), 'keep')
        self.assertGone()

    def test_what_the_job_locked_stays_locked_and_is_named(self):
        hard = self.top / 'hard'
        hard.write_text('keep')
        os.chmod(hard, 0o400)
        for mode in ('0', '500', '300'):
            r = self.sh('mkdir -p "$TMPDIR/a/b"; echo x > "$TMPDIR/a/b/f"; ln %s "$TMPDIR/a/b/hard"; chmod %s "$TMPDIR/a/b"' % (hard, mode))
            self.assertEqual(r.returncode, 74, r.stderr)
            self.assertIn('LEFT OVER, look before you remove anything', r.stderr)
            self.assertIn("'b': " if mode != '500' else "'f': ", r.stderr)
            left = self.run_dir / 'a' / 'b'
            self.assertEqual(os.stat(left).st_mode & 0o777, int(mode, 8))
            self.assertEqual((hard.read_text(), os.stat(hard).st_mode & 0o777), ('keep', 0o400))
            self.assertEqual(self.sh('true').returncode, 0 if mode == '500' else 76)
            os.chmod(left, 0o700)
            self.assertTrue((left / 'f').exists())
            self.assertEqual(self.sh('true').returncode, 0)
            for p in list(self.root.glob('run-*')):
                subprocess.run(['rm', '-rf', str(p)])
        r = self.sh('chmod 0 "$TMPDIR"')
        self.assertEqual(r.returncode, 0 if not self.run_dir.exists() else 74)

    def test_it_changes_no_mode(self):
        source = SCRIPT.read_text()
        for word in ('chmod', 'chown', 'chflags', 'umask'):
            self.assertNotIn(word, source)

    def test_an_honest_job_that_spoils_its_folder_does_not_lock_the_account_out(self):
        out = self.top / 'out'
        for text in ('rm -rf "$TMPDIR"; mkdir "$TMPDIR"; echo x > "$TMPDIR/f"', 'p="${TMPDIR%/}"; mv "$p" "$p.moved"; mkdir "$p"'):
            r = self.sh(text)
            self.assertEqual(r.returncode, 74, r.stderr)
            self.assertIn('LEFT OVER, look before you remove anything', r.stderr)
            again = self.sh('true')
            self.assertEqual(again.returncode, 0, again.stderr)
            self.assertIn('left over: %s: 0.00 GB. Look before you remove anything' % self.run_dir, again.stderr)
            for p in list(self.root.glob('run-*')):
                subprocess.run(['rm', '-r', str(p)])
            self.assertEqual(self.sh('true').stderr, '')
        for text in ('p="${TMPDIR%%/}"; mv "$p" "$p.moved"; ln -s %s "$p"' % out, 'p="${TMPDIR%%/}"; mv "$p" "$p.moved"; mv %s "$p"' % out):
            out.mkdir(mode=0o700, exist_ok=True)
            (out / 'keep').write_text('keep')
            self.assertEqual(self.sh(text).returncode, 74)
            self.assertEqual((out if (out / 'keep').exists() else self.run_dir).joinpath('keep').read_text(), 'keep')
            for p in list(self.root.glob('run-*')):
                p.unlink() if p.is_symlink() or p.is_file() else subprocess.run(['rm', '-r', str(p)])

    def test_no_command_is_printed_for_a_person_to_paste(self):
        d = self.root / ('run-' + 'a' * 16)
        self.store().write(d.name + '.json', {'closed': False, 'child': None})     # its runner died before its job started
        (d / 'locked').mkdir(parents=True)
        os.chmod(d / 'locked', 0)
        texts = [self.sh('true').stderr, self.accept(d.name).stderr, self.stop().stderr]
        self.go('--release')
        texts += [self.sh('true').stderr, self.accept(d.name).stderr]
        os.chmod(d / 'locked', 0o700)
        texts.append(self.sh('rm -rf "$TMPDIR"; mkdir "$TMPDIR"').stderr)
        for text in texts:
            for word in ('by hand', 'remove it', 'rm -', 'chmod', 'chflags', 'find ', 'rm /', ' ; '):
                self.assertNotIn(word, text)
        self.assertIn('size unknown, at least 0.00 GB', texts[0])
        self.assertIn('of unknown size. Look inside first: a disk may be mounted there', texts[3])
        self.assertIn("Seen: 'locked' is locked or unreadable", texts[0])
        source = SCRIPT.read_text()
        for word in ("'rm", "'chmod", "'find", 'chflags', 'rmtree', 'removedirs'):
            self.assertNotIn(word, source)

    def test_it_deletes_one_thing(self):
        source = SCRIPT.read_text()                     # its folder; its closed record; the hold somebody lifts; entries of its folder;
        self.assertEqual((source.count('os.rmdir('), source.count('os.unlink(')), (2, 7))   # its own ticket; a ticket nobody holds; its own holder record;
        # a draft ticket nobody holds (B37: left by a process that died before renaming it)
        self.assertEqual(source.count('empty('), 3)     # defined, called for the folder, calling itself

    def test_a_suite_that_unlocks_what_it_locked_is_unaffected(self):
        r = self.sh('mkdir -p "$TMPDIR/a/b"; chmod 0 "$TMPDIR/a/b" "$TMPDIR/a"; sleep 1; chmod 700 "$TMPDIR/a"; chmod 700 "$TMPDIR/a/b"; rm -r "$TMPDIR/a"')
        self.assertEqual((r.returncode, r.stderr), (0, ''))

    def test_a_folder_that_was_swapped_or_is_locked_is_not_opened_and_keeps_its_mode(self):
        d = self.top / 'd'
        (d / 'x').mkdir(parents=True)
        fd = os.open(str(d), os.O_RDONLY)
        self.addCleanup(os.close, fd)
        info, mount = os.stat(d / 'x'), hr.mount_of(fd)
        os.close(hr.enter('x', fd, info, mount))
        for other in (None, -7, '7'):
            self.assertRaises(OSError, hr.enter, 'x', fd, info, other)
        with mock.patch.object(hr, 'mount_of', return_value=None):      # unknown on both sides is not the same mount
            self.assertRaises(OSError, hr.enter, 'x', fd, info, None)
        os.rename(d / 'x', d / 'y')
        for mode in (0o700, 0o500, 0):                  # the replacement keeps its mode
            (d / 'x').mkdir()
            os.chmod(d / 'x', mode)
            self.assertRaises(OSError, hr.enter, 'x', fd, info, mount)
            self.assertEqual(os.stat(d / 'x').st_mode & 0o777, mode)
            os.chmod(d / 'x', 0o700)
            (d / 'x').rmdir()
        os.symlink(d / 'y', d / 'x')
        self.assertRaises(OSError, hr.enter, 'x', fd, info, mount)
        os.chmod(d / 'y', 0)
        self.assertRaises(OSError, hr.enter, 'y', fd, info, mount)
        self.assertEqual(os.stat(d / 'y').st_mode & 0o777, 0)
        os.chmod(d / 'y', 0o700)

    def test_an_empty_folder_in_its_place_is_not_removed(self):
        r = self.sh('p="${TMPDIR%/}"; mv "$p" "$p.moved"; mkdir "$p"')
        self.assertEqual(r.returncode, 74)
        self.assertTrue(self.run_dir.exists())

    def test_only_a_closed_record_can_go(self):
        store, name = self.store(), 'run-' + 'a' * 16
        for record, can in (({'closed': True}, True), ({'closed': False}, False), ({}, False), ({'closed': 1}, False), ({'closed': 'true'}, False), (None, False)):
            (self.root / (name + '.json')).write_text('junk' if record is None else json.dumps(record))
            r = self.sh('true')
            self.assertEqual(r.returncode, 0 if can else 75)
            self.assertIn('only its record is left', r.stderr)
            self.assertEqual('it can go' in r.stderr, can, record)
        store.write(name + '.json', {'closed': False, 'child': None})
        self.assertIn('it can go too', self.accept(name).stderr)    # closed by now: its job never started

    def test_what_was_seen_is_named(self):
        self.store()
        d = self.root / ('run-' + 'a' * 16)
        (d / 'm').mkdir(parents=True)
        store, real = self.store(), os.stat

        def other(path, *a, **k):
            info = real(path, *a, **k)
            return mock.Mock(st_dev=-7, st_mode=info.st_mode) if path == 'm' else info
        with mock.patch.object(hr.os, 'stat', other):
            self.assertIn("size unknown, at least 0.00 GB. Seen: another disk is mounted at 'm'", store.describe(d.name)[2])
        with mock.patch.object(hr, 'DEPTH', 0):
            self.assertIn('Seen: nested over 0 deep', store.describe(d.name)[2])
        self.assertNotIn('Seen', store.describe(d.name)[2])

    def test_background_writers_leave_nothing_over(self):
        writers = ('for k in 1 2 3 4; do (trap "" TERM; i=0; while [ $i -lt 60000 ]; do mkdir -p "$TMPDIR/$k"; : > "$TMPDIR/$k/$i"; i=$((i+1)); done) & done; '
                   'for n in 1 2 3 4 5 6 7 8 9; do [ "$(ls -A "$TMPDIR")" ] && break; sleep 0.1; done; exit 0')
        for _ in range(40):
            r = self.sh(writers)
            self.assertEqual(r.returncode, 74)
            self.assertNotIn('LEFT OVER', r.stderr)
            self.assertGone()

    def test_the_group_is_yes_no_or_unknown(self):
        p = subprocess.Popen(['sleep', '60'], start_new_session=True)
        self.pids.append(p.pid)
        self.assertEqual(hr.group_lives(p.pid, 10), 'yes')
        p.kill()
        self.assertTrue(until(lambda: hr.group_lives(p.pid, 10) == 'no'))   # not reaped: only its zombie is left
        os.kill(p.pid, 0)
        p.wait()
        self.assertEqual(hr.group_lives(p.pid, 10), 'unknown')              # it is not in the list any more
        for text, want in (('', 'unknown'), ('5 5 S\n', 'unknown'), ('9 9 S\n', 'yes'), ('9 9 Z\n', 'no'), ('9 9 Z+\n5 5 S\n', 'no'), ('9 9 Z\n12 9 R\n', 'yes'), ('9 9 Z\n12 9 Z\n', 'no'),
                           ('9 0 Z\n12 9 R\n', 'yes'), ('12 9 Z\n', 'unknown'), ('9 9 Z\n12\n', 'unknown'), ('9 9\n', 'unknown'), ('x\n', 'unknown')):
            with mock.patch.object(hr, 'output', return_value=text):
                self.assertEqual(hr.group_lives(9, 1), want, text)
        with mock.patch.object(hr, 'output', return_value='9 9 Z\n') as listed:
            hr.group_lives(9, 1.5)
            self.assertEqual(listed.call_args[1]['seconds'], 1.5)
        for error in (subprocess.TimeoutExpired('ps', 1), subprocess.CalledProcessError(1, 'ps'), OSError(2, 'no ps')):
            with mock.patch.object(hr.subprocess, 'run', side_effect=error) as call:
                self.assertEqual(hr.group_lives(9, 0.7), 'unknown')
                self.assertEqual(call.call_args[1]['timeout'], 0.7)

    def test_a_group_that_did_not_end_keeps_the_folder_and_the_open_record(self):
        for state, words in (('yes', 'still has a live process'), ('unknown', 'is unknown')):
            for text, code in (('echo x > "$TMPDIR/f"', 76), ('echo x > "$TMPDIR/f"; exit 5', 5), ('true', 76)):
                self.root = self.top / (state + str(len(text)))
                began = time.monotonic()
                r = self.sh(text, patch='m.group_lives=lambda c,s:%r' % state)
                self.assertTrue(1.9 < time.monotonic() - began < 8)
                self.assertEqual(r.returncode, code)
                self.assertIn('LEFT OVER, look before you remove anything', r.stderr)
                self.assertIn(words, r.stderr)
                self.assertEqual((self.run_dir / 'f').exists(), text != 'true')
                self.assertTrue(self.run_dir.is_dir())
                self.assertIs(self.record()['closed'], False)
                look = 'm.job_lives=lambda c,t,s:%r' % state              # what a later look sees, as the runner saw it
                self.assertEqual(self.sh('touch %s' % (self.top / 'ran'), patch=look).returncode, 75)
                s = self.stop()
                self.assertEqual(s.returncode, 76)
                self.assertIn('UNKNOWN', s.stderr)
                self.assertNotIn('STOPPED', s.stderr)
                self.go('--release')
                self.assertFalse((self.top / 'ran').exists())
                self.assertEqual(self.go('--accept', self.run_dir.name, '--who', 'lead', patch=look).returncode, 0)
                self.assertIs(self.record()['closed'], False)              # accepted, but not proven ended
                self.assertTrue(self.run_dir.is_dir())

    def test_a_running_stop_is_unknown_when_the_group_did_not_end(self):
        run, pid = self.running(patch="m.group_lives=lambda c,s:'unknown'")
        r = self.stop()
        self.assertEqual(r.returncode, 76)
        self.assertNotIn('STOPPED', r.stderr)
        self.assertEqual(run.wait(20), 75)
        self.assertTrue(self.run_dir.is_dir())

    def test_every_look_has_only_the_time_that_is_left(self):
        patch = "m.group_lives=lambda c,s:(m.say('look %.3f' % s),m.time.sleep(0.5),'yes')[2]"
        r = self.sh('true', patch=patch)
        looks = [float(x) for x in __import__('re').findall(r'look ([0-9.]+)', r.stderr)]
        self.assertEqual(looks[0], hr.LISTING)                       # no list has answered yet: its own limit
        looks = looks[1:]                                            # a group seen alive: only the time that is left of its 2 seconds
        self.assertLessEqual(looks[0], hr.SEEN_ALIVE)
        self.assertEqual(looks, sorted(looks, reverse=True))
        self.assertLessEqual(len(looks), 5)
        self.assertLess(looks[-1], 0.6)

    def test_a_confirmed_empty_group_is_emptied_at_once(self):
        began = time.monotonic()
        r = self.sh('true')
        self.assertEqual((r.returncode, r.stderr), (0, ''))
        self.assertLess(time.monotonic() - began, 1.9)
        self.assertGone()
        patch = "m.group_lives=lambda c,s,n=[0]:(n.__setitem__(0,n[0]+1),'no' if n[0]>3 else 'unknown' if n[0]==2 else 'yes')[1]"
        self.assertEqual(self.sh('true', patch=patch).returncode, 0)
        self.assertGone()

    def test_emptying_is_tried_again_for_a_second(self):
        path = "m.empty=lambda fd,mt,d,e,f=m.empty,n=[0]:(n.__setitem__(0,n[0]+1),e.append('late') if n[0]<%d and d==0 else f(fd,mt,d,e))[1]"
        self.assertEqual(self.sh('true', patch=path % 5).returncode, 0)
        self.assertGone()
        began = time.monotonic()
        r = self.sh('true', patch=path % 10000)
        self.assertEqual(r.returncode, 74)
        self.assertIn('late', r.stderr)
        self.assertLess(time.monotonic() - began, 8)

    def test_a_job_that_removes_its_folder_is_told(self):
        r = self.sh('rmdir "$TMPDIR"')
        self.assertEqual(r.returncode, 74)
        self.assertIn('moved or removed it', r.stderr)
        self.assertEqual(self.sh('true').returncode, 0)

    def test_another_mount_inside_is_not_entered(self):
        d = self.top / 'd'
        (d / 'm').mkdir(parents=True)
        (d / 'm' / 'f').write_text('keep')
        fd = os.open(str(d), os.O_RDONLY)
        self.addCleanup(os.close, fd)
        for mount in (None, -7, '7'):
            errors = []
            hr.empty(fd, mount, 0, errors)
            self.assertIn('another mount, or unknown', errors[0])
            self.assertEqual((d / 'm' / 'f').read_text(), 'keep')
        errors = []
        hr.empty(fd, hr.mount_of(fd), 0, errors)
        self.assertEqual((errors, os.listdir(d)), ([], []))

    @mock.patch.object(hr.sys, 'platform', 'linux')
    def test_mount_identity_on_linux(self):
        real = open
        for text, want in (('pos:\t0\nflags:\t0\nmnt_id:\t31\n', '31'), ('pos:\t0\n', None), ('', None)):
            (self.top / 'i').write_text(text)
            with mock.patch('builtins.open', lambda p, *a: real(self.top / 'i')):
                self.assertEqual(hr.mount_of(5), want)
        with mock.patch('builtins.open', side_effect=PermissionError(13, 'no')):
            self.assertIsNone(hr.mount_of(5))

    def test_an_unknown_mount_keeps_the_folder(self):
        r = self.sh('mkdir "$TMPDIR/a"', patch="m.mount_of=lambda fd:None")
        self.assertEqual(r.returncode, 74)
        self.assertIn('LEFT OVER', r.stderr)
        self.assertTrue((self.run_dir / 'a').exists())


class Limits(Base):
    def test_arguments_only_tighten(self):
        self.store()
        for own in (None, {'floor_gb': 5, 'floor_share': 0.5, 'ceiling_gb': 3, 'max_minutes': 7, 'wait_minutes': 9}):
            if own:
                (self.root / 'limits.json').write_text(json.dumps(own))
            w = own or hr.LIMITS
            with mock.patch.object(hr, 'run', return_value=0) as run, mock.patch.object(hr.Store, 'take', return_value=True):
                hr.main(['--floor-gb', '1', '--ceiling-gb', '999', '--max-minutes', '9999', '--', 'x'], root=str(self.root))
                self.assertEqual(run.call_args[0][2:], ((w['floor_gb'], w['floor_share'], 1.0), w['ceiling_gb'], w['max_minutes']))
                hr.main(['--floor-gb', '50', '--ceiling-gb', '0', '--max-minutes', '1', '--', 'x'], root=str(self.root))
                self.assertEqual(run.call_args[0][2:], ((w['floor_gb'], w['floor_share'], 50.0), 0.0, 1.0))

    def test_the_limits_are_separate_as_the_help_says(self):
        store = self.store()
        d = self.root / ('run-' + 'a' * 16)
        d.mkdir()
        (d / 'f').write_bytes(b'x' * 3145728)
        store.write(d.name + '.json', {'closed': True})
        r = self.sh('dd if=/dev/zero of="$TMPDIR/f" bs=1048576 count=3 2>/dev/null; mkdir -p "$PWTEST_CACHE_DIR"; dd if=/dev/zero of="$PWTEST_CACHE_DIR/f" bs=1048576 count=3 2>/dev/null; sleep 1.5; rm "$TMPDIR/f"', '--ceiling-gb', '0.00390625')
        self.assertEqual(r.returncode, 0, r.stderr)
        for text in (self.go('--help').stdout, (SCRIPT.parents[2] / "OPERATIONS/DISK.md").read_text()):
            text = ' '.join(text.split())
            for word in ('retained folders together', 'the live folder', 'the tool cache', '1 GiB', 'not a total'):
                self.assertIn(word, text)

    def test_numbers(self):
        self.assertEqual(hr.LIMITS, {'floor_gb': 60.0, 'floor_share': 0.15, 'ceiling_gb': 10.0, 'max_minutes': 120.0, 'wait_minutes': 120.0, 'memory_share': 0.1})

    def test_a_limits_file_that_is_not_right_is_unknown(self):
        self.store()
        path = self.root / 'limits.json'
        for text in ('', '[]', '{"ceiling_gb": -1}', '{"ceiling_gb": "1"}', '{"ceiling_gb": true}', '{"ceiling_gb": NaN}', '{"ceiling": 1}'):
            path.write_text(text)
            self.assertEqual(self.sh('true').returncode, 76, text)
        path.write_text('{}')
        self.assertEqual(self.sh('true').returncode, 0)
        os.chmod(path, 0o666)
        self.assertEqual(self.sh('true').returncode, 76)

    def test_floor_stops_a_running_job_and_unknown_does_too(self):
        for state, want in (('yes', 75), ('unknown', 76)):
            for f in ('p', 'low'):
                (self.top / f).unlink() if (self.top / f).exists() else None
            patch = "m.space_is_low=lambda fd,f:(%r,'the floor') if __import__('os').path.exists(%r) else ('no','')" % (state, str(self.top / 'low'))
            r = self.sh('echo $$ > %s; touch %s; sleep 60' % (self.top / 'p', self.top / 'low'), patch=patch)
            self.assertEqual(r.returncode, want)
            self.assertFalse(alive(self.pidfile('p')))
            self.assertGone()

    def test_ceiling_counts_blocks(self):
        big = 'dd if=/dev/zero of="$TMPDIR/f" bs=1048576 count=4 2>/dev/null; sync; '
        for text, gb, want in ((big + 'sleep 60', 0.002, 75), (big + 'rm "$TMPDIR/f"', 0.02, 0), (big, 0.002, 75),
                               ('i=0; while [ $i -lt 600 ]; do echo x > "$TMPDIR/$i"; i=$((i+1)); done; sleep 60', 0.001, 75),
                               ('dd if=/dev/zero of="$TMPDIR/s" bs=1 count=1 seek=1073741824 2>/dev/null; sleep 1; rm "$TMPDIR/s"', 0.003, 0)):
            r = self.sh(text, '--ceiling-gb', gb)
            self.assertEqual(r.returncode, want, (text, r.stderr))
            self.assertGone()

    def test_time_limit(self):
        self.assertEqual(self.sh('sleep 60', '--max-minutes', '0.02').returncode, 75)

    def test_the_run_fails_when_its_folder_is_not_empty(self):
        r = self.sh('mkdir "$TMPDIR/a"')
        self.assertEqual(r.returncode, 74)
        self.assertIn("left 1 things in its temporary folder: 'a'", r.stderr)
        self.assertEqual(self.sh('mkdir "$TMPDIR/a"; exit 5').returncode, 5)
        self.assertEqual(self.sh('mkdir "$TMPDIR/a"; rmdir "$TMPDIR/a"').returncode, 0)
        self.assertGone()


class ToolCache(Base):
    FILL = 'mkdir -p "$PWTEST_CACHE_DIR"; dd if=/dev/zero of="$PWTEST_CACHE_DIR/f" bs=1048576 count=%d 2>/dev/null'

    def test_it_outlives_the_run_and_is_not_a_leak(self):
        self.assertEqual(self.sh(self.FILL % 1).returncode, 0)
        r = self.sh('test -f "$PWTEST_CACHE_DIR/f"')
        self.assertEqual((r.returncode, r.stderr), (0, ''))
        self.assertTrue((self.root / 'cache' / 'playwright' / 'f').exists())

    def test_it_refuses_over_its_ceiling_or_when_it_cannot_be_measured(self):
        small = 'm.CACHE_GB=0.002'
        self.assertEqual(self.sh(self.FILL % 1, patch=small).stderr, '')
        self.assertEqual(self.sh(self.FILL % 4, patch=small).returncode, 0)
        r = self.sh('touch %s' % (self.top / 'ran'), patch=small)
        self.assertEqual(r.returncode, 75)
        self.assertIn('the tool cache %s is over 0.00 GB. Look inside first' % (self.root / 'cache'), r.stderr)
        self.assertEqual((self.root / 'cache' / 'playwright' / 'f').stat().st_size, 4194304)
        self.assertEqual(self.sh('mkdir -p "$PWTEST_CACHE_DIR/x"; chmod 0 "$PWTEST_CACHE_DIR/x"').returncode, 0)
        self.assertEqual(self.sh('touch %s' % (self.top / 'ran')).returncode, 76)
        os.chmod(self.root / 'cache' / 'playwright' / 'x', 0o700)
        self.assertFalse((self.top / 'ran').exists())
        self.assertGone()

    def test_a_job_that_floods_it_is_stopped(self):
        r = self.sh(self.FILL % 4 + '; sleep 60', '--ceiling-gb', '0.002')
        self.assertEqual(r.returncode, 75)
        self.assertIn('tool cache', r.stderr)

    def test_a_link_in_its_place_is_refused(self):
        out = self.top / 'out'
        out.mkdir()
        (out / 'f').write_bytes(b'x' * 4000000)
        self.store()
        os.symlink(out, self.root / 'cache')
        r = self.sh('touch %s' % (self.top / 'ran'), patch='m.CACHE_GB=0.002')
        self.assertEqual(r.returncode, 76)
        self.assertTrue((out / 'f').exists())
        self.assertFalse((self.top / 'ran').exists())


class YesNoUnknown(Base):
    def fd(self, path=None):
        fd = os.open(str(path or self.top), os.O_RDONLY)
        self.addCleanup(os.close, fd)
        return fd

    def test_space(self):
        fd = self.fd()
        for free, total, extra, want in ((16, 100, 0, 'no'), (14, 100, 0, 'yes'), (61, 4000, 0, 'no'), (59, 4000, 0, 'yes'), (61, 4000, 70, 'yes'), (14, 100, 1, 'yes'), (0, 0, 0, 'unknown')):
            with mock.patch.object(hr.os, 'fstatvfs', return_value=mock.Mock(f_bavail=free * hr.GB, f_blocks=total * hr.GB, f_frsize=1)):
                self.assertEqual(hr.space_is_low(fd, (60.0, 0.15, extra))[0], want, (free, total, extra))
        with mock.patch.object(hr.os, 'fstatvfs', side_effect=OSError(5, 'gone')):
            self.assertEqual(hr.space_is_low(fd, (0, 0, 0))[0], 'unknown')

    def test_space_is_measured_on_the_run_folder(self):
        r = self.sh('true', patch="m.space_is_low=lambda fd,f,o=m.os:('no','') if o.fstat(fd).st_ino in [o.stat(sys.argv[1]).st_ino] + [p.stat().st_ino for p in __import__('pathlib').Path(%r).glob('run-*[0-9a-f]')] else ('yes','another folder')" % str(self.root))
        self.assertEqual(r.returncode, 0, r.stderr)

    def test_size(self):
        d = self.top / 'd'
        (d / 'sub').mkdir(parents=True)
        (d / 'sub' / 'f').write_bytes(b'x' * 100000)
        os.link(d / 'sub' / 'f', d / 'hard')
        fd = self.fd(d)
        state, total = hr.size(fd)
        self.assertEqual(state, 'no')
        self.assertTrue(98304 <= total < 160000, total)
        self.assertEqual(hr.size(fd, 50000)[0], 'yes')
        os.chmod(d / 'sub', 0)
        self.assertEqual(hr.size(fd)[0], 'unknown')
        os.chmod(d / 'sub', 0o700)
        with mock.patch.object(hr, 'DEPTH', 0):
            self.assertEqual(hr.size(fd)[0], 'unknown')
        with mock.patch.object(hr.os, 'listdir', side_effect=PermissionError(13, 'no')):
            self.assertEqual(hr.size(fd)[0], 'unknown')
        with mock.patch.object(hr.os, 'fstat', return_value=mock.Mock(st_dev=-1)):
            self.assertEqual(hr.size(fd)[0], 'unknown')

    def test_size_checks_the_floor_while_it_counts(self):
        for i in range(1100):
            (self.top / str(i)).touch()
        called = []
        hr.size(self.fd(), check=lambda: called.append(1))
        self.assertTrue(called)

    def test_a_locked_folder_does_not_end_an_honest_run(self):
        r = self.sh('mkdir "$TMPDIR/a"; echo x > "$TMPDIR/a/f"; chmod 0 "$TMPDIR/a"; sleep 2; chmod 700 "$TMPDIR/a"; rm -r "$TMPDIR/a"; exit 0')
        self.assertEqual((r.returncode, r.stderr), (0, ''))

    def test_the_known_size_still_counts_next_to_a_locked_folder(self):
        r = self.sh('mkdir "$TMPDIR/a"; chmod 0 "$TMPDIR/a"; dd if=/dev/zero of="$TMPDIR/f" bs=1048576 count=4 2>/dev/null; sleep 60', '--ceiling-gb', '0.002')
        self.assertEqual(r.returncode, 75)
        self.assertIn('ceiling', r.stderr)

    def test_a_leftover_that_cannot_be_measured_refuses_as_unknown(self):
        d = self.root / ('run-' + 'a' * 16)
        self.store().write(d.name + '.json', {'closed': True})
        (d / 'x').mkdir(parents=True)
        os.chmod(d / 'x', 0)
        r = self.sh('true')
        os.chmod(d / 'x', 0o700)
        self.assertEqual(r.returncode, 76)
        self.assertEqual(self.sh('true').returncode, 0)

    def test_a_listing_that_fails_at_the_end_keeps_the_folder(self):
        patch = "m.size=lambda *a,**k:('no',0);m.os.listdir=lambda fd,o=m.os.listdir,s=m.sys:o(fd) if s._getframe(1).f_code.co_name != 'run' else (_ for _ in ()).throw(PermissionError(13,'no'))"
        r = self.sh('echo x > "$TMPDIR/f"', patch=patch)
        self.assertEqual(r.returncode, 74)
        self.assertTrue((self.run_dir / 'f').exists())

    def test_volume_of_this_test_is_known_or_refused(self):
        state, why = hr.volume_is_supported(str(self.top))
        self.assertIn(state, ('yes', 'no', 'unknown'))
        self.assertEqual(state == 'yes', why == '')

    def test_volume_that_is_not_yes_refuses(self):
        for state, want in (('no', 75), ('unknown', 76)):
            r = self.sh('touch %s' % (self.top / 'ran'), patch="m.volume_is_supported=lambda p:(%r,'the volume')" % state)
            self.assertEqual(r.returncode, want)
            self.assertFalse((self.top / 'ran').exists())
            self.assertGone()

    @mock.patch.object(hr.sys, 'platform', 'darwin')
    def test_volumes_on_macos(self):
        df = lambda device: 'Filesystem x\n%s 1 1 1 1%% /\n' % device
        for device, row, want in (('/dev/disk3s5', '/dev/disk3s5 on /x y (apfs, local, journaled)', 'yes'), ('/dev/disk3s5', '/dev/disk3s5 on /x (a) (hfs, local)', 'yes'), ('/dev/disk3s5', '/dev/disk3s5 on /x (apfs, journaled)', 'no'),
                                  ('//me@server/share', '//me@server/share on /x (smbfs, nodev)', 'no'), ('map', 'map on /x (autofs, automounted)', 'no'), ('/dev/disk9', '/dev/disk9 on /x (msdos, local)', 'no'),
                                  ('/dev/disk3', '/dev/disk3s5 on /x (apfs, local)', 'unknown'), ('/dev/disk3', '', 'unknown'), ('/dev/disk3', '/dev/disk3 on /x', 'unknown')):
            with mock.patch.object(hr, 'output', side_effect=[df(device), row + '\n']):
                self.assertEqual(hr.volume_is_supported('/x')[0], want, (device, row))
        with mock.patch.object(hr, 'output', return_value=''):
            self.assertEqual(hr.volume_is_supported('/x')[0], 'unknown')

    @mock.patch.object(hr.sys, 'platform', 'linux')
    def test_volumes_on_linux(self):
        for kind, want in (('ext2/ext3', 'yes'), ('xfs', 'yes'), ('tmpfs', 'yes'), ('btrfs', 'yes'), ('zfs', 'no'), ('f2fs', 'no'), ('overlayfs', 'no'), ('nfs', 'no'), ('fuseblk', 'no'), ('cifs', 'no'), ('UNKNOWN (0x1)', 'no'), ('', 'unknown')):
            with mock.patch.object(hr, 'output', return_value=kind + '\n'):
                self.assertEqual(hr.volume_is_supported('/')[0], want, kind)


class Crash(Base):
    def test_a_dead_runner_s_live_job_refuses_and_its_proven_end_closes_the_record(self):
        pid = self.crashed('printf x > "$TMPDIR/f"; exec sleep 60')
        until(lambda: (self.run_dir / 'f').exists())
        name = self.run_dir.name
        for _ in range(2):
            r = self.sh('touch %s' % (self.top / 'ran'))
            self.assertEqual(r.returncode, 75)
            self.assertIn('left over: %s: 0.00 GB' % self.run_dir, r.stderr)
            self.assertIn('may still be alive: %s (its job (process %d or its group) is alive). Look, then give --accept' % (name, pid), r.stderr)
        r = self.stop()
        self.assertEqual(r.returncode, 76)
        self.assertIn(name, r.stderr)
        self.assertNotIn('STOPPED', r.stderr)
        self.go('--release')
        self.assertTrue(alive(pid))                     # nothing signals it
        self.end(pid)
        self.assertFalse((self.top / 'ran').exists())
        off = "m.Store.close_if_ended=lambda s,n,t:('unnamed','off',None)"   # without the look, it still refuses
        self.assertEqual(self.sh('touch %s' % (self.top / 'ran'), patch=off).returncode, 75)
        self.assertIs(self.record()['closed'], False)
        r = self.sh('touch %s' % (self.top / 'ran'))
        self.assertEqual(r.returncode, 0, r.stderr)     # no --accept: the end was proven
        record = self.record()
        self.assertEqual((record['closed'], record['ended'], record['how']), (True, 'proven', 'no process of its job (%d) is alive' % pid))
        self.assertNotIn('looked_at_by', record)
        self.assertTrue((self.run_dir / 'f').exists())  # the folder stays
        self.assertEqual(self.sh('true').returncode, 0)
        self.assertIn('Earlier accepted jobs: not known', self.stop().stderr)

    OLD_ACCEPT = ("m.Store.accept=lambda s,n,w:(s.write(n+'.json',{'closed':True,'outcome':'accepted, outcome unknown',"
                  "'looked_at_by':w,'when':m.now()}),(0,'closed'))[1]")    # what the v6.11 --accept wrote

    def test_a_v611_acceptance_holds_every_start_until_a_person_reconciles_it(self):
        # An upgrade leaves v6.11 records that name no process.
        for sabotage in (True, False):                  # without the hold, a job starts beside a live one
            self.root = self.top / ('upgrade%d' % sabotage)
            (self.top / 'beside').unlink() if (self.top / 'beside').exists() else None
            other = self.crashed()
            name = self.run_dir.name
            self.assertEqual(self.go('--accept', name, '--who', 'lead', patch=self.OLD_ACCEPT).returncode, 0)
            r = self.sh('touch %s' % (self.top / 'beside'), patch="m.Store.legacy=lambda s:[]" if sabotage else 'pass')
            self.assertEqual(r.returncode, 0 if sabotage else 75, r.stderr)
            self.assertEqual((self.top / 'beside').exists(), sabotage)
            self.assertTrue(alive(other))
            if sabotage:
                self.end(other)
                continue
            self.assertIn('closed by a v6.11 --accept, which recorded no process, so their jobs may still be alive: %s' % name, r.stderr)
            self.assertIn('give --reconcile RUNID --who NAME', r.stderr)
            r = self.accept(name)
            self.assertEqual(r.returncode, 75)
            self.assertIn('give --reconcile', r.stderr)
            self.assertEqual(self.go('--reconcile', name).returncode, 2)            # --who is required
            self.assertEqual(self.go('--reconcile', 'run-' + 'b' * 16, '--who', 'lead').returncode, 75)
            self.end(other)
            r = self.go('--reconcile', name, '--who', 'lead')
            self.assertEqual(r.returncode, 0, r.stderr)
            self.assertIn('reconciled: lead states that the job of run %s has ended. Nothing was checked, removed or signalled' % name, r.stderr)
            self.assertEqual(self.record()['reconciled']['who'], 'lead')
            self.assertEqual(self.go('--reconcile', name, '--who', 'lead').returncode, 75)  # once only
            self.assertEqual(self.sh('touch %s' % (self.top / 'ran')).returncode, 0)    # the first admission after it
            self.assertTrue((self.top / 'ran').exists())

    def test_accepting_a_live_job_keeps_every_start_waiting_until_it_ends(self):
        pid = self.crashed()
        name = self.run_dir.name
        r = self.accept()
        self.assertEqual(r.returncode, 0, r.stderr)
        self.assertIn('accepted, still open: its job (process %d or its group) is alive. Nothing new starts until it has ended' % pid, r.stderr)
        record = self.record()
        self.assertEqual((record['closed'], record['accepted']['who']), (False, 'lead'))
        self.assertEqual(self.accept(who='other').returncode, 75)
        self.assertEqual(self.record(), record)
        began = time.monotonic()
        r = self.sh('touch %s' % (self.top / 'ran'), '--wait-minutes', '0.03')
        self.assertEqual(r.returncode, 75)
        self.assertLess(time.monotonic() - began, 10)
        self.assertIn('waiting for the end of an accepted job: %s' % name, r.stderr)
        self.assertTrue(r.stderr.rstrip().endswith(hr.EXPIRED), r.stderr)      # the last line names no job
        r = self.sh('true', '--priority', 'low', '--wait-minutes', '0.0005')  # expires inside the look at the accepted job
        self.assertEqual(r.returncode, 75)
        self.assertTrue(r.stderr.rstrip().endswith(hr.EXPIRED), r.stderr)
        waiter = self.spawn('--', '/bin/sh', '-c', 'touch %s' % (self.top / 'ran'))
        self.line_with(waiter, 'waiting for the end of an accepted job')
        time.sleep(1)
        self.assertIsNone(waiter.poll())
        self.assertFalse((self.top / 'ran').exists())
        self.assertTrue(alive(pid))                     # nothing signals it
        self.end(pid)
        self.assertEqual(waiter.wait(30), 0)
        self.assertTrue((self.top / 'ran').exists())
        record = self.record()
        self.assertEqual((record['closed'], record['ended'], record['accepted']['who']), (True, 'proven', 'lead'))

    def test_accept_closes_only_on_a_proven_end(self):
        pid = self.crashed()
        self.end(pid)
        r = self.accept()
        self.assertEqual(r.returncode, 0)
        self.assertIn('closed: no process of its job (%d) is alive. Nothing was removed or signalled' % pid, r.stderr)
        record = self.record()
        self.assertEqual((record['closed'], record['ended'], record['looked_at_by']), (True, 'proven', 'lead'))
        self.assertRegex(record['when'], r'^\d{4}-\d\d-\d\dT')
        self.root = self.top / 'unknown'
        pid = self.crashed()
        self.end(pid)
        r = self.go('--accept', self.run_dir.name, '--who', 'lead', patch="m.job_lives=lambda c,t,s:'unknown'")
        self.assertEqual(r.returncode, 0)
        self.assertIn('accepted, still open: whether its job (process %d) is alive is unknown' % pid, r.stderr)
        self.assertEqual(self.sh('true', '--wait-minutes', '0.01', patch="m.job_lives=lambda c,t,s:'unknown'").returncode, 75)
        self.assertEqual(self.sh('true').returncode, 0)

    def test_a_job_whose_runner_dies_before_its_word_never_runs(self):
        die = "m.started_at=lambda p:m.os.kill(m.os.getpid(),9)"  # the runner dies after it forked, before it said go
        skip = ";m.job=lambda c,e,g,j=m.job:(lambda p:(m.os.write(p[1],b'g'),j(c,e,p)))(m.os.pipe())"
        mark = self.top / 'ran'
        for sabotage in (False, True):                  # a child that does not wait for the word runs without its runner
            self.root = self.top / ('r%d' % sabotage)
            r = self.sh('touch %s' % mark, patch=die + (skip if sabotage else ''))
            self.assertEqual(r.returncode, -9)
            child = self.record()['child']
            self.assertIsInstance(child, int)
            self.assertTrue(until(lambda: hr.job_lives(child, None, 10) == 'no'))
            time.sleep(0.5)
            self.assertEqual(mark.exists(), sabotage)
            if not sabotage:
                self.assertEqual(self.sh('true').returncode, 0)
                self.assertEqual(self.record()['ended'], 'proven')

    def test_a_job_is_alive_by_number_start_time_and_group(self):
        me, at, other = os.getpid(), 'Mon Dec  7 10:00:00 2026', 'Tue Dec  8 11:00:00 2026'
        mine = '%d 1 S %s\n' % (me, other)
        for text, start, want in (('', at, 'unknown'), ('9 9 S %s\n' % at, at, 'unknown'), (mine + '9 9\n', at, 'unknown'),
                                  (mine + '9 9 S %s\n' % at, at, 'yes'), (mine + '9 9 Z %s\n' % at, at, 'no'),
                                  (mine + '9 3 S %s\n' % at, ' '.join(at.split()), 'yes'), (mine + '9 3 S %s\n' % other, ' '.join(at.split()), 'no'),
                                  (mine + '9 3 S %s\n' % other, None, 'yes'), (mine + '12 9 R %s\n' % other, at, 'yes'),
                                  (mine + '12 9 Z %s\n' % other, at, 'no'), (mine + '19 3 S %s\n' % at, at, 'no')):
            with mock.patch.object(hr, 'output', return_value=text):
                self.assertEqual(hr.job_lives(9, start, 1), want, (text, start))
        for record, want in (({'child': None}, 'no'), ({}, 'unnamed'), ({'child': 'x'}, 'unnamed'), ({'child': 1}, 'unnamed'), ({'child': True}, 'unnamed'),
                             ({'child': 9, 'start': 3}, 'unnamed'), ({'child': None, 'start': None}, 'unnamed')):
            self.assertEqual(hr.inspect(record, 1)[0], want, record)
        p = subprocess.Popen(['sleep', '60'], start_new_session=True)
        self.pids.append(p.pid)
        start = hr.started_at(p.pid)
        self.assertTrue(start)
        self.assertEqual((hr.job_lives(p.pid, start, 10), hr.job_lives(p.pid, 'never', 10)), ('yes', 'yes'))   # its group lives
        p.kill()
        p.wait()
        self.assertEqual(hr.job_lives(p.pid, start, 10), 'no')

    def test_background_work_of_a_dead_runner(self):
        # The direct command has ended, its group lives, the runner is dead and every lock is free.
        run, pid = self.running('sleep 60 & echo $! > %s; exec sleep 60' % (self.top / 'c'))
        child = self.pidfile('c')
        run.send_signal(signal.SIGSTOP)
        os.kill(pid, signal.SIGKILL)
        run.kill()
        run.wait()
        self.assertTrue(alive(child))
        r = self.stop()
        self.assertEqual(r.returncode, 76)
        self.assertNotIn('STOPPED', r.stderr)
        self.go('--release')
        self.assertEqual(self.sh('touch %s' % (self.top / 'ran')).returncode, 75)
        self.assertFalse((self.top / 'ran').exists())
        self.assertTrue(alive(child))

    def test_accept_only_what_is_open_and_only_while_nothing_runs(self):
        self.store()
        for name in ('run-' + 'a' * 16, 'x', '../x', 'run-' + 'A' * 16, 'lock', ''):
            self.assertIn(self.accept(name or 'run-').returncode, (75, 2), name)
        self.assertEqual(self.go('--accept', 'run-' + 'a' * 16).returncode, 2)
        run, pid = self.running()
        r = self.accept()
        self.assertEqual(r.returncode, 75)
        self.assertIn('BUSY', r.stderr)
        self.assertIs(self.record()['closed'], False)
        run.terminate()
        run.wait()
        self.leftover()
        self.assertEqual(self.accept().returncode, 0)
        before = self.record()
        self.assertEqual(self.accept(who='other').returncode, 75)
        self.assertEqual(self.record(), before)

    def test_every_record_that_is_not_closed_refuses(self):
        name = 'run-' + 'a' * 16
        for n, text in enumerate((None, '', 'junk', '[]', '{}', '{"closed": false}', '{"closed": 1}', '{"closed": "true"}', 'link', 'fifo', 'folder')):
            self.root = self.top / ('r%d' % n)
            self.store()
            (self.root / name).mkdir()
            record = self.root / (name + '.json')
            if text == 'link':
                (self.root / 'real').write_text('{"closed": true}')
                os.symlink(self.root / 'real', record)
            elif text == 'fifo':
                os.mkfifo(record)
            elif text == 'folder':
                record.mkdir()
            elif text is not None:
                record.write_text(text)
            self.assertEqual(self.sh('true', timeout=30).returncode, 75, text)
            self.assertEqual(self.stop().returncode, 76, text)
            self.go('--release')
            r = self.accept(name)                       # it names no process: its end cannot be proven, so it stays open
            self.assertEqual(r.returncode, 76, text)
            self.assertIn('stays open', r.stderr)
            for word in ('by hand', 'remove it', 'rm -'):
                self.assertNotIn(word, r.stderr)
            self.assertEqual(self.sh('true').returncode, 75, text)
            self.assertTrue((self.root / name).exists())

    def test_leftovers_together_over_the_ceiling_refuse(self):
        store = self.store()
        for n in ('a', 'b', 'c'):
            d = self.root / ('run-' + n * 16)
            d.mkdir()
            (d / 'f').write_bytes(b'x' * 1000000)
            store.write(d.name + '.json', {'closed': True})
        for gb, want in ((0.0025, 75), (0.0035, 0)):
            r = self.sh('touch %s' % (self.top / 'ran'), '--ceiling-gb', gb)
            self.assertEqual(r.returncode, want, r.stderr)
            self.assertEqual((self.top / 'ran').exists(), want == 0)
            self.assertEqual(r.stderr.count('left over: /'), 3)
        self.assertEqual(len([p for p in self.root.glob('run-*') if p.is_dir()]), 3)

    def test_a_crash_at_every_step_refuses_and_keeps_everything(self):
        patch = ("import os;k=[%d]\n"
                 "def w(f):\n"
                 " def g(*a,**b):\n"
                 "  k[0]-=1\n"
                 "  if k[0]==0: os.kill(os.getpid(),9)\n"
                 "  return f(*a,**b)\n"
                 " return g\n"
                 "for n in ('mkdir','rename','open','fork','unlink','rmdir','killpg','waitpid'): setattr(os,n,w(getattr(os,n)))\n")
        steps = 0
        for n in range(1, 80):
            self.root = self.top / ('r%d' % n)
            first = self.sh('true', patch='exec(%r)' % (patch % n))
            records = [p for p in self.root.glob('run-*.json')] if self.root.exists() else []
            for child in [json.loads(p.read_text()).get('child') for p in records]:
                self.assertTrue(child is None or until(lambda: hr.job_lives(child, None, 10) == 'no'))
            again = self.sh('touch %s' % (self.top / 'ran'))
            self.assertEqual(again.returncode, 0, (n, again.stderr))     # every crash is reclaimed without --accept
            self.assertTrue((self.top / 'ran').exists(), (n, again.stderr))
            (self.top / 'ran').unlink()
            for p in records:
                self.assertFalse(p.exists() and json.loads(p.read_text()).get('closed') is not True, (n, p.name))
            steps += first.returncode == -9
            if first.returncode == 0:
                break
        self.assertEqual(first.returncode, 0, first.stderr)
        self.assertGreater(steps, 12)

    def test_nothing_is_signalled_on_the_word_of_a_file(self):
        p = subprocess.Popen(['sleep', '60'], start_new_session=True)
        self.pids.append(p.pid)
        self.leftover()
        path = self.root / (self.run_dir.name + '.json')
        path.write_text(json.dumps(dict(json.loads(path.read_text()), group=p.pid, pid=p.pid, child=p.pid)))
        self.sh('true')
        self.stop()
        self.accept()
        self.assertIsNone(p.poll())
        p.kill()
        p.wait()
        source = SCRIPT.read_text()
        self.assertEqual((source.count('os.kill'), source.count('os.killpg(child'), source.count('os.kill(child')), (2, 1, 1))


class HoldAndStop(Base):
    def test_hold_refuses_every_new_run_and_says_who_why_when(self):
        self.assertEqual(self.hold().returncode, 0)
        r = self.sh('touch %s' % (self.top / 'ran'))
        self.assertEqual(r.returncode, 75)
        self.assertRegex(r.stderr, r'ON HOLD since \d{4}-\d\d-\d\dT\d\d:\d\d:\d\dZ by lead: disk alert')
        self.assertFalse((self.top / 'ran').exists())
        self.assertEqual(self.hold('other').returncode, 75)
        self.assertEqual(self.json('hold')['who'], 'lead')
        self.assertEqual(self.go('--release').returncode, 0)
        self.assertEqual(self.sh('true').returncode, 0)

    def test_hold_does_not_end_what_runs(self):
        run, _ = self.running()
        self.assertEqual(self.hold().returncode, 0)
        time.sleep(2)
        self.assertIsNone(run.poll())

    def test_hold_turns_away_a_run_that_is_waiting(self):
        self.running()
        second = self.spawn('--', '/bin/sh', '-c', 'touch %s' % (self.top / 'ran'))
        self.assertIn('waiting', second.stderr.readline())
        self.hold()
        self.assertEqual(second.wait(20), 75)
        self.assertFalse((self.top / 'ran').exists())

    def test_hold_placed_at_the_last_moment(self):
        patch = "m.space_is_low=lambda fd,x:(__import__('pathlib').Path(%r).write_text('{}') and 'no','')" % str(self.root / 'hold')
        r = self.sh('touch %s' % (self.top / 'ran'), patch=patch)
        self.assertEqual(r.returncode, 75)
        self.assertIn('ON HOLD', r.stderr)
        self.assertFalse((self.top / 'ran').exists())
        self.assertGone()

    def test_hold_and_admission_exclude_each_other(self):
        # While a hold is being written no job starts; while a job is being admitted no hold returns.
        store = self.store()
        fcntl.flock(store.gate, fcntl.LOCK_EX)
        run = self.spawn('--', '/bin/sh', '-c', 'touch %s' % (self.top / 'ran'))
        time.sleep(1.5)
        self.assertIsNone(run.poll())
        self.assertFalse((self.top / 'ran').exists())
        store.write('hold', {'who': 'a', 'why': 'b', 'when': 'c'})
        fcntl.flock(store.gate, fcntl.LOCK_UN)
        self.assertEqual(run.wait(20), 75)
        self.assertFalse((self.top / 'ran').exists())
        self.go('--release')
        slow = self.spawn('--', '/bin/sh', '-c', 'touch %s; sleep 5' % (self.top / 'ran'), patch="m.os.write=lambda fd,b,w=m.os.write:(w(fd,b),b==b'g' and m.time.sleep(2))[0]")   # slow after its word, still in the gate
        self.assertTrue(until(lambda: (self.top / 'ran').exists()))
        began = time.monotonic()
        self.assertEqual(self.hold().returncode, 0)
        self.assertGreater(time.monotonic() - began, 1)
        self.assertEqual(slow.wait(30), 0)

    def test_a_gate_that_stays_held_is_unknown(self):
        store = self.store()
        fcntl.flock(store.gate, fcntl.LOCK_EX)
        quick = "m.Store.take=lambda s,fd,sec,*a,t=m.Store.take:t(s,fd,min(sec,0.3),*a)"
        for r in (self.hold(patch=quick), self.stop(patch=quick), self.go('--release', patch=quick), self.sh('touch %s' % (self.top / 'ran'), patch=quick)):
            self.assertEqual(r.returncode, 76, r.stderr)
        self.assertFalse((self.top / 'ran').exists() or (self.root / 'hold').exists())

    def test_anything_in_the_place_of_the_hold_is_unknown(self):
        self.store()
        path, other = self.root / 'hold', self.top / 'other'
        other.write_text('{}')
        for make in (lambda: path.write_text(''), lambda: path.write_text('[]'), lambda: os.symlink(other, path), lambda: os.link(other, path), lambda: os.symlink('/nowhere', path), lambda: os.mkfifo(path), lambda: os.mkdir(path)):
            make()
            self.assertEqual(self.sh('true', timeout=30).returncode, 76)
            path.rmdir() if path.is_dir() and not path.is_symlink() else path.unlink()

    def test_a_hold_that_becomes_unreadable_ends_the_job(self):
        run, pid = self.running()
        (self.root / 'hold').write_text('junk')
        self.assertEqual(run.wait(20), 76)
        self.assertFalse(alive(pid))

    def test_text_cannot_write_on_the_terminal(self):
        self.hold('x\x1b[2J', 'a\nb' + 'c' * 5000)
        text = self.sh('true').stderr
        self.assertNotIn('\x1b', text)
        self.assertEqual(len(text.splitlines()), 1)
        self.assertLess(len(text), 700)

    def test_stop_ends_the_job_by_its_own_runner_and_reports_its_word(self):
        run, pid = self.running("sh -c 'trap \"\" TERM; echo $$ > %s; i=0; while [ $i -lt 60 ]; do sleep 1; i=$((i+1)); done' & echo x > \"$TMPDIR/f\"; sleep 60" % (self.top / 'c'))
        child = self.pidfile('c')
        r = self.stop()
        self.assertEqual(r.returncode, 0, r.stderr)
        self.assertIn('STOPPED. Last word of the runner: stopped for lead: disk alert', r.stderr)
        self.assertEqual(run.wait(20), 75)
        self.assertFalse(alive(pid) or alive(child))
        self.assertGone()
        self.assertEqual(self.sh('true').returncode, 75)        # on hold until the release

    def test_stop_and_accept_interleaved(self):
        store, name = self.store(), 'run-' + 'a' * 16
        # accept comes between stop's look and its lock: the run is closed, but its runner confirmed nothing
        fcntl.flock(store.lock, fcntl.LOCK_EX)
        store.write(name + '.json', {'closed': False})
        store.write('last', {'run': name, 'ended': 'confirmed', 'code': 0, 'what': 'an older word'})
        p = self.spawn('--stop', '--who', 'a', '--why', 'b')
        until(lambda: (self.root / 'hold').exists())
        time.sleep(0.5)
        store.write(name + '.json', {'closed': True, 'outcome': 'accepted, outcome unknown'})
        fcntl.flock(store.lock, fcntl.LOCK_UN)
        self.assertEqual(p.wait(30), 76)
        self.assertNotIn('STOPPED', p.stderr.read())
        self.go('--release')
        # stop first, then accept: stop is unknown, accept then closes, and nothing says the job ended
        other = 'run-' + 'b' * 16
        store.write(other + '.json', {'closed': False, 'child': None})
        r = self.stop()
        self.assertEqual(r.returncode, 76)
        self.assertNotIn('STOPPED', r.stderr)
        self.go('--release')
        self.assertEqual(self.accept(other).returncode, 0)
        record = json.loads((self.root / (other + '.json')).read_text())
        self.assertEqual((record['ended'], record['looked_at_by']), ('proven', 'lead'))       # proven by a look, never 'confirmed' by its runner
        self.assertIn('Earlier accepted jobs: not known', self.stop().stderr)

    def test_stopped_only_on_a_confirmed_end(self):
        run, pid = self.running()
        name = self.run_dir.name
        r = self.stop()
        self.assertEqual(r.returncode, 0, r.stderr)
        self.assertIn('STOPPED. Last word of the runner', r.stderr)
        self.assertEqual((self.json('last')['run'], self.json('last')['ended']), (name, 'confirmed'))
        self.go('--release')
        run, pid = self.running('mkdir "$TMPDIR/a"; chmod 0 "$TMPDIR/a"; exec sleep 60')   # a confirmed end that leaves something
        name = self.run_dir.name
        r = self.stop()
        self.assertEqual(r.returncode, 0, r.stderr)
        self.assertIn('STOPPED', r.stderr)
        self.assertEqual(self.record()['ended'], 'confirmed')
        os.chmod(self.run_dir / 'a', 0o700)
        subprocess.run(['rm', '-r', str(self.run_dir), str(self.root / (name + '.json'))])
        self.go('--release')
        run, pid = self.running(patch="m.group_lives=lambda c,s:'unknown'")
        before = self.json('last')
        r = self.stop()
        self.assertEqual(r.returncode, 76)
        self.assertEqual(self.json('last'), before)            # nothing is written as a last word then
        self.assertNotIn('ended', self.record())

    def test_stop_with_nothing_running(self):
        r = self.stop()
        self.assertEqual(r.returncode, 0)
        self.assertEqual(r.stderr, 'heavy_run: On hold. No open run record. Earlier accepted jobs: not known.\n')

    def test_stop_is_busy_while_the_lock_is_held(self):
        run, pid = self.running()
        run.send_signal(signal.SIGSTOP)
        r = self.stop(patch="m.Store.take=lambda s,fd,sec,*a,t=m.Store.take:t(s,fd,min(sec,2),*a)")
        self.assertEqual(r.returncode, 75)
        self.assertIn('BUSY', r.stderr)
        self.assertNotIn('STOPPED', r.stderr)
        self.assertTrue(alive(pid))
        run.send_signal(signal.SIGCONT)
        self.assertEqual(run.wait(20), 75)
        self.assertFalse(alive(pid))

    def test_stop_is_unknown_when_the_runner_dies_instead_of_reporting(self):
        run, pid = self.running()
        run.send_signal(signal.SIGSTOP)
        p = self.spawn('--stop', '--who', 'a', '--why', 'b')
        time.sleep(1)
        run.kill()
        run.wait()
        self.assertEqual(p.wait(30), 76)
        self.assertNotIn('STOPPED', p.stderr.read())
        self.assertTrue(alive(pid))

    def test_stop_is_unknown_when_the_word_is_about_another_run(self):
        store, name = self.store(), 'run-' + 'a' * 16
        fcntl.flock(store.lock, fcntl.LOCK_EX)
        store.write(name + '.json', {'closed': False})
        store.write('last', {'run': 'run-' + 'b' * 16, 'what': 'x'})
        p = self.spawn('--stop', '--who', 'a', '--why', 'b')
        until(lambda: (self.root / 'hold').exists())
        time.sleep(0.5)
        store.write(name + '.json', {'closed': True})
        fcntl.flock(store.lock, fcntl.LOCK_UN)
        self.assertEqual(p.wait(30), 76)
        self.assertNotIn('STOPPED', p.stderr.read())

    def test_stop_is_unknown_when_the_runner_died_after_its_last_word(self):
        store, name = self.store(), 'run-' + 'a' * 16
        store.write(name + '.json', {'closed': False})
        store.write('last', {'run': name, 'what': 'x'})
        r = self.stop()
        self.assertEqual(r.returncode, 76)
        self.assertNotIn('STOPPED', r.stderr)

    def test_stop_reports_what_the_runner_left(self):
        self.running('rm -rf "$TMPDIR"; mkdir "$TMPDIR"; exec sleep 60')
        time.sleep(1)
        r = self.stop()
        self.assertEqual(r.returncode, 0)
        self.assertIn('LEFT OVER, look before', r.stderr)

    def test_accept_works_on_hold(self):
        self.leftover()
        self.hold()
        self.assertEqual(self.accept().returncode, 0)


class TheStore(Base):
    def test_links_in_place_of_the_store_are_refused(self):
        out = self.top / 'out'
        out.mkdir(mode=0o700)
        (out / 'f').write_text('keep')
        for part in ('', 'lock', 'gate'):
            self.root = self.top / ('root-' + (part or 'top'))
            if part:
                self.root.mkdir(0o700)
            os.symlink(out / 'f' if part in ('lock', 'gate') else out, self.root / part if part else self.root)
            self.assertIn(self.sh('true').returncode, (75, 76), part)
            self.assertEqual(os.listdir(out), ['f'])
            self.assertEqual((out / 'f').read_text(), 'keep')

    def test_a_shared_store_is_refused(self):
        self.store()
        for mode in (0o770, 0o707, 0o750, 0o701):
            os.chmod(self.root, mode)
            self.assertEqual(self.sh('true').returncode, 75, oct(mode))
        os.chmod(self.root, 0o700)
        with mock.patch.object(hr.os, 'geteuid', return_value=os.geteuid() + 1):
            self.assertRaises(hr.End, self.store)

    def test_no_path_comes_from_a_variable(self):
        import pwd
        seen = []
        with mock.patch.dict(os.environ, {k: str(self.top) for k in ('HOME', 'TMPDIR', 'PWD', 'XDG_CACHE_HOME', 'USER', 'LOGNAME')}), mock.patch.object(hr, 'Store', side_effect=lambda p: seen.append(p) or (_ for _ in ()).throw(hr.End(75, 'x'))):
            hr.main(['--release'])
        self.assertEqual(seen, [os.path.join(os.path.realpath(pwd.getpwuid(os.geteuid()).pw_dir), '.playbook-heavy')])


class RepeatedCopies(Base):
    """The repeated-copy scenario: every test copies a folder into the temporary folder and forgets it; the suite is run again and again."""
    SUITE = ("import os,sys,tempfile,unittest\n"
             "def test(self):\n"
             "    d = tempfile.mkdtemp(prefix='site-')\n"
             "    open(os.path.join(d, 'copy'), 'wb').write(b'x' * 65536)\n"
             "T = type('T', (unittest.TestCase,), {'test_%d' % i: test for i in range(20)})\n"
             "unittest.main()\n")

    def loop(self, *opts, runs=3, patch='pass', outside=None):
        suite = self.top / 'suite.py'
        suite.write_text(self.SUITE)
        env = dict(os.environ, TMPDIR=str(outside or self.out()))
        text = 'i=0; while [ $i -lt %d ]; do %s %s >/dev/null 2>&1 || exit 9; echo . >> %s; i=$((i+1)); done' % (runs, sys.executable, suite, self.top / 'log')
        return self.sh(text, *opts, patch=patch, env=env, timeout=120)

    def out(self):
        path = self.top / 'usual-temp'
        path.mkdir(exist_ok=True)
        return path

    def done(self):
        path = self.top / 'log'
        return path.read_text().count('.') if path.exists() else 0

    def copies(self, where):
        return sum(1 for _, dirs, _f in os.walk(where) for d in dirs if d.startswith('site-'))

    def test_every_leaked_folder_goes_with_the_run_and_the_run_fails(self):
        r = self.loop()
        self.assertEqual((r.returncode, self.done()), (74, 3), r.stderr)
        self.assertIn('left 60 things in its temporary folder', r.stderr)
        self.assertEqual(self.copies(self.top), 0)
        self.assertGone()

    def test_without_the_private_folder_they_stay(self):
        r = self.loop(patch="m.job=lambda c,e,w,g=m.job:g(c,m.os.environ,w)")
        self.assertEqual(r.returncode, 0, r.stderr)
        self.assertEqual(self.copies(self.out()), 60)

    def test_without_the_removal_they_stay(self):
        self.loop(patch="m.empty=lambda *a:a[3].append('off')")
        self.assertEqual(self.copies(self.root), 60)

    def test_without_the_suite_check_the_run_passes(self):
        r = self.loop(patch="m.os.listdir=lambda fd,o=m.os.listdir,s=m.sys:[] if s._getframe(1).f_code.co_name=='run' else o(fd)")
        self.assertEqual(r.returncode, 0, r.stderr)
        self.assertEqual(self.copies(self.top), 0)

    def test_the_ceiling_stops_the_loop_early(self):
        r = self.loop('--ceiling-gb', '0.004', runs=40)
        self.assertEqual(r.returncode, 75)
        self.assertIn('ceiling', r.stderr)
        self.assertLess(self.done(), 25)
        self.assertEqual(self.copies(self.top), 0)

    def test_without_the_ceiling_it_runs_on(self):
        self.loop('--ceiling-gb', '0.004', runs=12, patch="m.size=lambda *a,**k:('no',0)")
        self.assertEqual(self.done(), 12)

    def test_the_floor_refuses_to_start(self):
        r = self.loop('--floor-gb', '1e9')
        self.assertEqual((r.returncode, self.done(), self.copies(self.top)), (75, 0, 0))

    def test_without_the_floor_it_starts(self):
        self.loop('--floor-gb', '1e9', patch="m.space_is_low=lambda *a:('no','')")
        self.assertEqual(self.done(), 3)

    def test_what_is_written_elsewhere_escapes(self):
        self.sh('mkdir %s/elsewhere' % self.out())
        self.assertTrue((self.out() / 'elsewhere').exists())


class SlowListing(Base):
    """The check of the job's group asks for the process list, which can answer slowly when a machine is busy. The delays
    here are made up: a fake list that waits a set number of seconds."""

    def listing(self, delay, limit=None, reply=None):
        """A patch: the group check's process list takes `delay` seconds, as long as the runner will wait for it, then
        answers with the real list, or with `reply`. Any other command is not touched."""
        answer = 'o(*c,seconds=seconds)' if reply is None else repr(reply)
        if reply == 'alive':                                                         # the real list, and a live process in the child's group
            answer = ("(lambda t:t+''.join('999999 %s S\\n'%r.split()[1] for r in t.splitlines() if r.split()[2][0]=='Z' and r.split()[0]==r.split()[1]))"
                      "(o(*c,seconds=seconds))")
        return ('%sm.output=lambda *c,seconds=30,o=m.output:((m.time.sleep(min(%r,seconds)),%s if %r<=seconds else "")[1]'
                ' if c[1:3]==("-axo","pid=,pgid=,stat=") else o(*c,seconds=seconds))'
                % ('m.LISTING=%r;' % limit if limit else '', delay, answer, delay))

    def unfinished(self, r, state='unknown', code=76):
        """The runner said unknown, kept the folder and left its record open: the next start refuses."""
        self.assertEqual(r.returncode, code, r.stderr)
        self.assertIn('LEFT OVER, look before you remove anything', r.stderr)
        self.assertTrue(self.run_dir.is_dir())
        self.assertIs(self.record()['closed'], False)
        look = 'm.job_lives=lambda c,t,s:%r' % state                   # what a later look sees, as the runner saw it
        self.assertEqual(self.sh('touch %s' % (self.top / 'ran'), patch=look).returncode, 75)
        self.assertFalse((self.top / 'ran').exists())

    def fresh(self):
        shutil.rmtree(str(self.root))

    def test_a_slow_but_complete_list_does_not_make_an_ended_job_unknown(self):
        began = time.monotonic()
        r = self.sh('echo x > "$TMPDIR/f"; rm "$TMPDIR/f"', patch=self.listing(3))
        self.assertEqual((r.returncode, r.stderr), (0, ''))
        self.assertGone()
        self.assertTrue(3 <= time.monotonic() - began < 15)
        self.assertEqual(self.sh('exit 5', patch=self.listing(3)).returncode, 5)      # the job's own code is kept
        self.assertGone()

    def test_a_list_that_never_answers_stays_unknown_after_its_own_limit(self):
        began = time.monotonic()
        r = self.sh('echo x > "$TMPDIR/f"', patch=self.listing(1000, limit=4))
        took = time.monotonic() - began
        self.assertTrue(4 <= took < 12, took)
        self.assertIn('is unknown', r.stderr)
        self.assertTrue((self.run_dir / 'f').exists())
        self.unfinished(r)

    def test_the_two_limits_have_different_meanings(self):
        self.assertEqual(hr.SEEN_ALIVE, 2)                                             # a group seen alive: as before
        self.assertGreater(hr.LISTING, 5 * hr.SEEN_ALIVE)                              # an unanswered list may take much longer

    def test_an_incomplete_or_failed_list_is_never_read_as_no(self):
        for reply in ('', '1 1 S\n', '1 1 S\n2\n', 'x\n'):                          # failed, without the child, torn, nonsense
            for delay in (0, 3):
                r = self.sh('echo x > "$TMPDIR/f"', patch=self.listing(delay, reply=reply))
                self.assertIn('is unknown', r.stderr, (reply, delay))
                self.assertTrue((self.run_dir / 'f').exists())
                self.unfinished(r)
                self.fresh()

    def test_a_group_that_is_really_alive_is_never_reported_as_ended(self):
        for delay in (0, 3):
            r = self.sh('echo x > "$TMPDIR/f"', patch=self.listing(delay, reply='alive'))
            self.assertRegex(r.stderr, 'still has a live process|is unknown', delay)   # never 'ended': a later look that times out in its short window says unknown
            self.assertTrue((self.run_dir / 'f').exists())
            self.unfinished(r, 'yes')
            self.fresh()

    def test_a_signal_is_kept_during_the_longer_wait(self):
        run, pid = self.running(patch=self.listing(4))
        os.kill(run.pid, signal.SIGTERM)
        self.assertEqual(run.wait(40), 143)
        self.assertFalse(alive(pid))
        self.assertGone()

    def listed(self, text, delay, *opts, patch=None, signum=signal.SIGTERM, after=1.0):
        """Starts a runner whose process list takes `delay` seconds, sends `signum` once it is inside that list, and returns it."""
        marker = self.top / 'inside'
        look = self.listing(delay, **(patch or {}))
        patch_text = look + ';m.group_lives=lambda c,s,g=m.group_lives:(open(%r,"w").close(),g(c,s))[1]' % str(marker)
        run = self.spawn(*opts, '--', '/bin/sh', '-c', text, patch=patch_text)
        self.assertTrue(until(marker.exists), 'the runner never reached the list')
        time.sleep(after)
        os.kill(run.pid, signum)
        return run

    def test_a_signal_sent_inside_the_final_list_is_not_lost(self):
        for signum in (signal.SIGTERM, signal.SIGINT, signal.SIGHUP):
            self.fresh() if self.root.exists() else None
            (self.top / 'inside').unlink() if (self.top / 'inside').exists() else None
            run = self.listed('true', 4, signum=signum)
            self.assertEqual(run.wait(40), 128 + signum, signum)         # the clean-up is finished first, then the signal's code
            self.assertGone()
            self.assertEqual(self.sh('true').returncode, 0)              # nothing is left open

    def test_a_signal_inside_the_list_does_not_hide_an_unknown_group(self):
        run = self.listed('echo x > "$TMPDIR/f"', 1000, patch={'limit': 4})
        self.assertEqual(run.wait(40), 76)                               # unknown stays 76, the record open, the folder kept
        self.assertTrue((self.run_dir / 'f').exists())
        self.assertIs(self.record()['closed'], False)

    def test_a_signal_does_not_turn_a_stricter_outcome_into_a_signal_code(self):
        run = self.listed('echo x > "$TMPDIR/f"; echo y > "$TMPDIR/g"', 3)       # the job leaves two files: 74
        self.assertEqual(run.wait(40), 74)

    def test_a_jobs_own_failure_code_is_kept_beside_an_unknown_group_and_beside_left_files(self):
        run = self.listed('echo x > "$TMPDIR/f"; exit 5', 1000, patch={'limit': 4})
        self.assertEqual(run.wait(40), 5)                                # the open record and the folder say that the group is unknown
        self.assertTrue((self.run_dir / 'f').exists())
        self.assertIs(self.record()['closed'], False)
        self.fresh()
        (self.top / 'inside').unlink()
        run = self.listed('echo x > "$TMPDIR/g"; exit 5', 3)
        self.assertEqual(run.wait(40), 5)
        self.assertIn('left 1 things in its temporary folder', run.stderr.read())

    def test_a_stop_works_during_the_longer_wait(self):
        run, pid = self.running(patch=self.listing(4))
        r = self.stop(timeout=60)
        self.assertEqual(r.returncode, 0, r.stderr)
        self.assertIn('STOPPED', r.stderr + r.stdout)
        self.assertEqual(run.wait(20), 75)
        self.assertFalse(alive(pid))
        self.assertGone()

    def test_a_hold_is_still_kept_during_the_longer_wait(self):
        run, pid = self.running('exec sleep 2', patch=self.listing(4))
        self.assertEqual(self.hold().returncode, 0)
        self.assertEqual(run.wait(40), 0)
        self.assertEqual(self.sh('touch %s' % (self.top / 'ran')).returncode, 75)
        self.assertFalse((self.top / 'ran').exists())


class OuterDeadline(unittest.TestCase):
    """The group check has one budget for its waits and sleeps; a fake clock and a fake list show that it asks for no more."""
    MAX = hr.SEEN_ALIVE + hr.LISTING + hr.SEEN_ALIVE

    def check(self, looks):
        """looks: (seconds the list takes, its answer) in order, the last one repeated. Returns (answer, fake seconds, calls)."""
        clock, calls = [0.0], []

        def look(child, seconds):
            takes, answer = looks[min(len(calls), len(looks) - 1)]
            calls.append((clock[0], seconds))
            clock[0] += min(takes, seconds)
            return answer if takes <= seconds else 'unknown'
        with mock.patch.object(hr.time, 'monotonic', lambda: clock[0]), mock.patch.object(hr.time, 'sleep', lambda t: clock.__setitem__(0, clock[0] + t)), \
                mock.patch.object(hr, 'group_lives', look):
            return hr.group_ended(1), clock[0], calls

    def test_the_longest_case_ends_at_the_deadline_and_not_after(self):
        for looks in ([(1000, 'yes')], [(0, 'unknown'), (1000, 'yes')], [(1.97, 'unknown'), (14.9, 'yes'), (1000, 'yes')],
                      [(1.97, 'unknown'), (15, 'yes'), (3, 'yes')], [(16, 'yes')], [(0, 'yes')] * 5, [(0.5, 'yes'), (1.4, 'yes'), (1000, 'no')]):
            answer, took, calls = self.check(looks)
            self.assertLessEqual(took, self.MAX, looks)
            self.assertNotEqual(answer, 'no' if looks[-1][1] != 'no' else 'yes', looks)

    def test_the_seen_alive_window_keeps_its_two_seconds(self):
        answer, took, calls = self.check([(0, 'yes')])
        self.assertEqual(answer, 'yes')
        self.assertTrue(hr.SEEN_ALIVE <= took < hr.SEEN_ALIVE + 0.1, took)
        answer, took, _ = self.check([(5, 'yes'), (0, 'yes')])          # seen only after a slow list: 2 more seconds, no more
        self.assertEqual(answer, 'yes')
        self.assertTrue(5 + hr.SEEN_ALIVE <= took < 5 + hr.SEEN_ALIVE + 0.1, took)

    def test_an_unanswered_list_is_unknown_after_its_own_limit(self):
        answer, took, calls = self.check([(1000, 'no')])
        self.assertEqual((answer, took), ('unknown', hr.LISTING))
        self.assertEqual(calls, [(0.0, hr.LISTING)])

    def test_a_no_is_given_only_when_a_list_says_no(self):
        for seed in range(3000):                                          # the seed names the case when one fails
            rng = random.Random(seed)
            looks = [(rng.choice((0, 0.01, 0.03, 0.04, 1, 1.99, 2, 5, 14.9, 14.97, 14.99, 15, 20)), rng.choice(('yes', 'unknown', 'no', 'unknown'))) for _ in range(rng.randint(1, 6))]
            answer, took, calls = self.check(looks)
            self.assertLessEqual(took, self.MAX, (seed, looks))
            self.assertTrue(answer != 'no' or any(a == 'no' and t <= s for (t, a), (_, s) in zip(looks, calls)), (seed, looks, answer))
            self.assertTrue(all(seconds > 0 for _, seconds in calls), (seed, calls))


if __name__ == '__main__':
    unittest.main()
