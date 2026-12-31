"""The read-only housekeeping probe: copies nobody uses any more, and recurring drills that are overdue. Fake folders only."""
import datetime
import importlib.util
import json
import os
import subprocess
import sys
import tempfile
import time
import signal
import unittest
from pathlib import Path
from unittest import mock

SCRIPT = Path(__file__).resolve().parents[1] / 'scripts/housekeeping_probe.py'
spec = importlib.util.spec_from_file_location('housekeeping_probe', SCRIPT)
hp = importlib.util.module_from_spec(spec)
spec.loader.exec_module(hp)
TODAY = datetime.date(2030, 3, 31)


class Base(unittest.TestCase):
    def setUp(self):
        temp = tempfile.TemporaryDirectory()
        self.addCleanup(temp.cleanup)
        self.top = Path(os.path.realpath(temp.name))
        self.main, self.root = self.top / 'main', self.top / 'copies'
        (self.main / '.git' / 'worktrees').mkdir(parents=True)
        self.root.mkdir()

    def age(self, folder, hours):
        then = time.time() - hours * 3600
        for path in [*folder.rglob('*'), folder]:
            if not path.is_symlink():
                os.utime(path, (then, then))

    def worktree(self, name, hours=48, project=None):
        folder = self.root / name
        folder.mkdir()
        (folder / '.git').write_text('gitdir: %s/.git/worktrees/%s\n' % (project or self.main, name))
        (folder / 'file').write_text('x' * 100)
        self.age(folder, hours)
        return folder

    def copies(self, **more):
        return hp.copies({'roots': [str(self.root)], 'projects': [str(self.main)], **more})

    def drill(self, *lines, **more):
        log = self.top / 'drill.log'
        if lines != (None,):
            log.write_text('\n'.join(lines))
        return hp.drills([{'name': 'restore', 'log': str(log), 'period_days': 30, **more}], TODAY)


class Copies(Base):
    def test_an_old_worktree_is_flagged_with_name_age_and_size_only(self):
        self.worktree('old')
        self.assertEqual(self.copies(), ['copy untouched: old: 48 h, 0.0 GB'])

    def pointed(self, name, project, relative, hours=72):
        """A worktree whose .git file names the project by an absolute path or by one relative to the worktree itself."""
        folder = self.root / name
        folder.mkdir()
        where = os.path.relpath(project, folder) if relative else str(project)
        (folder / '.git').write_text('gitdir: %s/.git/worktrees/%s\n' % (where, name))
        (folder / 'file').write_text('x' * 100)
        self.age(folder, hours)

    def look_from_elsewhere(self):
        elsewhere = self.top / 'elsewhere'
        elsewhere.mkdir()
        before = os.getcwd()
        os.chdir(elsewhere)
        try:
            return self.copies()
        finally:
            os.chdir(before)

    def test_an_old_worktree_with_an_absolute_pointer_is_flagged_from_any_directory(self):
        self.pointed('abs', self.main, relative=False)
        self.assertEqual(self.look_from_elsewhere(), ['copy untouched: abs: 72 h, 0.0 GB'])

    def test_an_old_worktree_with_a_relative_pointer_is_flagged_from_any_directory(self):
        self.pointed('rel', self.main, relative=True)
        self.assertEqual(self.look_from_elsewhere(), ['copy untouched: rel: 72 h, 0.0 GB'])

    def test_a_relative_pointer_to_another_project_is_not_flagged(self):
        other = self.top / 'main-two'
        (other / '.git' / 'worktrees').mkdir(parents=True)
        self.pointed('theirs', other, relative=True)
        self.assertEqual(self.look_from_elsewhere(), [])

    def test_a_fresh_one_an_allowed_one_and_another_projects_are_not(self):
        self.worktree('fresh', hours=1)
        kept = self.worktree('kept')
        self.worktree('theirs', project=self.top / 'main-two')      # a name that only starts the same
        (self.root / 'plain').mkdir()
        self.assertEqual(self.copies(allow=[str(kept)]), [])

    def test_one_fresh_file_deep_inside_keeps_it(self):
        folder = self.worktree('deep')
        (folder / 'a' / 'b').mkdir(parents=True)
        self.age(folder, 48)
        (folder / 'a' / 'b' / 'new').write_text('x')
        for part in ('a/b', 'a', '.'):
            os.utime(folder / part, (time.time() - 48 * 3600,) * 2)
        self.assertEqual(self.copies(), [])

    def test_a_full_checkout_is_known_by_its_remote(self):
        folder = self.root / 'clone'
        (folder / '.git').mkdir(parents=True)
        (folder / '.git' / 'config').write_text('[remote "origin"]\n\turl = https://example.invalid/team/app.git\n')
        self.age(folder, 72)
        self.assertEqual(self.copies(), [])
        self.assertEqual(self.copies(projects=['https://example.invalid/team/app.git']), ['copy untouched: clone: 72 h, 0.0 GB'])

    def test_a_fifo_never_hangs_it_and_is_said(self):
        folder = self.root / 'odd'
        folder.mkdir()
        os.mkfifo(folder / '.git')
        started = time.monotonic()
        self.assertEqual(self.copies(), ['NOT_CHECKED: odd: its .git is not a file or a folder'])
        self.assertLess(time.monotonic() - started, 5)

    def test_a_link_out_of_the_root_is_not_followed(self):
        outside = self.top / 'outside'
        (outside / '.git').mkdir(parents=True)
        (outside / '.git' / 'config').write_text('[remote "origin"]\n\turl = https://example.invalid/a.git\n')
        self.age(outside, 48)
        (self.root / 'link').symlink_to(outside)
        os.utime(self.root / 'link', (time.time() - 48 * 3600,) * 2, follow_symlinks=False)
        self.assertEqual(self.copies(projects=['https://example.invalid/a.git']), [])

    def test_a_missing_root_is_not_silence(self):
        self.assertEqual(hp.copies({'roots': [str(self.top / 'gone')], 'projects': [str(self.main)]}), ['NOT_CHECKED: %s: FileNotFoundError' % (self.top / 'gone')])

    def test_it_deletes_and_changes_nothing(self):
        folder = self.worktree('old')
        before = [(p, p.lstat().st_mtime_ns) for p in sorted(folder.rglob('*'))]
        self.copies()
        self.assertEqual([(p, p.lstat().st_mtime_ns) for p in sorted(folder.rglob('*'))], before)


class Drills(Base):
    def test_on_time_says_nothing(self):
        self.assertEqual(self.drill('2030-01-01 | backup 1 | PASS', '2030-03-05 | backup 2 | PASS'), [])

    def test_overdue_warns_and_names_the_last_pass(self):
        self.assertEqual(self.drill('2030-02-01 | backup 1 | PASS'), ['drill overdue: restore: last PASS 2030-02-01, 58 days ago, period 30'])

    def test_the_margin_is_part_of_the_period(self):
        self.assertEqual(self.drill('2030-02-26 | b | PASS'), [])                       # 33 days: 30 and a margin of 3
        self.assertEqual(len(self.drill('2030-02-25 | b | PASS')), 1)
        self.assertEqual(len(self.drill('2030-02-26 | b | PASS', margin_days=0)), 1)

    def test_a_failed_run_is_not_a_run(self):
        self.assertEqual(self.drill('2030-03-01 | b | PASS', '2030-03-30 | b | FAIL'), ['drill failed: restore: last run 2030-03-30'])

    def test_an_empty_or_missing_log_warns(self):
        self.assertEqual(self.drill(''), ['drill overdue: restore: no run on record'])
        (self.top / 'drill.log').unlink()
        self.assertEqual(self.drill(None), ['drill overdue: restore: no run on record'])

    def test_a_line_it_cannot_read_is_said(self):
        for line in ('last month | b | PASS', '2030-03-01 PASS', '2031-01-01 | b | PASS', '2030-03-01 | | PASS', '2030-03-01 | b | fine'):
            self.assertEqual(self.drill('2030-03-20 | b | PASS', line), ['NOT_CHECKED: drill restore: its last line is not "date | object | PASS or FAIL"'], line)

    def test_a_log_too_long_to_read_whole_is_never_clear(self):
        start, end = '2030-03-20 | b | PASS\n', '2030-03-30 | b | FAIL\n'
        room = hp.LIMIT - len(start) - len(end)
        filler = '\n' * room
        self.assertEqual(self.drill(start + filler + end), ['drill failed: restore: last run 2030-03-30'])      # exactly at the limit
        self.assertEqual(self.drill(start + filler + '\n' + end), ['NOT_CHECKED: drill restore: TooLarge'])

    def test_a_fifo_log_never_hangs_it(self):
        os.mkfifo(self.top / 'drill.log')
        self.assertEqual(self.drill(None), ['NOT_CHECKED: drill restore: its log is not a plain file'])


class Command(Base):
    def run_it(self, data):
        (self.top / 'inventory.json').write_text(data if isinstance(data, str) else json.dumps(data))
        return subprocess.run([sys.executable, '-I', '-B', str(SCRIPT), '--inventory', str(self.top / 'inventory.json')],
                              stdout=subprocess.PIPE, stderr=subprocess.PIPE, universal_newlines=True, timeout=30)

    def test_exit_codes(self):
        copies = {'roots': [str(self.root)], 'projects': [str(self.main)]}
        clear = self.run_it({'copies': copies, 'drills': []})
        self.assertEqual((clear.returncode, clear.stdout), (0, 'HOUSEKEEPING_CLEAR\n'), clear.stderr)
        self.worktree('old')
        self.assertEqual(self.run_it({'copies': copies}).returncode, 1)

    def test_a_failure_past_the_read_limit_is_not_clear(self):
        log = self.top / 'long.log'
        log.write_text('%s | b | PASS\n' % datetime.date.today() + '\n' * hp.LIMIT + '%s | b | FAIL\n' % datetime.date.today())
        r = self.run_it({'drills': [{'name': 'restore', 'log': str(log), 'period_days': 30}]})
        self.assertEqual((r.returncode, r.stdout), (1, 'NOT_CHECKED: drill restore: TooLarge\n'), r.stderr)

    def test_an_inventory_past_the_read_limit_is_not_usable(self):
        r = self.run_it('{"drills": []}' + ' ' * hp.LIMIT)
        self.assertEqual((r.returncode, r.stdout), (2, ''))

    def test_an_unusable_inventory_is_never_clear(self):
        ok = {'roots': [str(self.root)], 'projects': [str(self.main)]}
        for bad in ('', '[]', {}, {'copys': {}}, {'copies': {}}, {'copies': {**ok, 'roots': ['relative']}}, {'copies': {**ok, 'max_age_hours': 0}},
                    {'copies': {**ok, 'alow': []}}, {'drills': [{'name': 'x', 'log': '/x'}]}, {'drills': [{'name': 'x', 'log': '/x', 'period_days': True}]}):
            r = self.run_it(bad)
            self.assertEqual((r.returncode, r.stdout), (2, ''), bad)

    def test_the_time_limit_covers_everything_and_is_said(self):
        self.worktree('old')
        self.drill('2030-01-31 | x | PASS')
        (self.top / 'i.json').write_text(json.dumps({
            'copies': {'roots': [str(self.root)], 'projects': [str(self.main)]},
            'drills': [{'name': 'restore', 'log': str(self.top / 'drill.log'), 'period_days': 30}], 'time_limit_seconds': 0.05}))
        self.addCleanup(signal.signal, signal.SIGALRM, signal.getsignal(signal.SIGALRM))

        def stuck(*_):                                  # only the limit can end this: a short look may finish before the alarm
            time.sleep(20)
            raise AssertionError('the time limit did not end the look')
        for part in ('run_of', 'newest_and_size'):
            said = []
            with self.subTest(part), mock.patch.object(hp, part, stuck), mock.patch.object(hp, 'print', said.append, create=True), \
                    mock.patch.object(sys, 'argv', ['probe', '--inventory', str(self.top / 'i.json')]):
                self.assertEqual(hp.main(), 1)
                self.assertIn('NOT_CHECKED: the time limit', said[0])

    def test_an_alarm_after_the_look_has_ended_does_not_crash_it(self):
        (self.top / 'i.json').write_text('{"drills": []}')
        self.addCleanup(signal.signal, signal.SIGALRM, signal.getsignal(signal.SIGALRM))
        said = []

        def late_alarm(*words):
            os.kill(os.getpid(), signal.SIGALRM)
            said.append(words)
        with mock.patch.object(sys, 'argv', ['probe', '--inventory', str(self.top / 'i.json')]), mock.patch.object(hp, 'print', late_alarm, create=True):
            self.assertEqual(hp.main(), 0)
        self.assertEqual(said, [('HOUSEKEEPING_CLEAR',)])


if __name__ == '__main__':
    unittest.main()
