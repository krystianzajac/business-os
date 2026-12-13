"""Coding v6.13 candidate: a job's temporary folder is in the system temporary area, outside the home folder.

The released tests run with the folder in the store, as in v6.12. Here the two are apart, as they are in real use, so
everything that finds a run's folder again (a crash, a leftover, --accept, the ceiling) is tested across both places.
Loaded by tests/test_coding_candidate_heavy_run.py.
"""
import importlib.util
import os
import pwd
import stat
import subprocess
import unittest
from pathlib import Path
from unittest import mock

spec = importlib.util.spec_from_file_location('heavy_run_temp_base', Path(__file__).resolve().parent / 'test_heavy_run.py')
base = importlib.util.module_from_spec(spec)
spec.loader.exec_module(base)
hr = base.hr


class Apart(base.Base):
    def setUp(self):
        super().setUp()
        self.area = self.top / 'area'
        self.area.mkdir(mode=0o700)

    def args(self, *a, patch='pass'):
        return super().args(*a, patch='m.temp_area=lambda:%r;%s' % (str(self.area), patch))

    def folders(self):
        return sorted(self.area.iterdir())

    def test_each_job_gets_its_own_private_folder_there_and_it_goes(self):
        seen = set()
        for _ in range(2):
            r = self.sh('cd "$TMPDIR" && pwd -P && ls -ldn . && echo "$TMP $TEMP"')
            self.assertEqual(r.returncode, 0, r.stderr)
            path, listed, others = r.stdout.splitlines()
            self.assertEqual(Path(path).parent, self.area)
            self.assertTrue(listed.startswith('drwx------'), listed)
            self.assertEqual(listed.split()[2], str(os.geteuid()))
            self.assertEqual(others, '%s %s' % (path, path))
            seen.add(path)
        self.assertEqual(len(seen), 2)
        self.assertEqual(self.folders(), [])
        self.assertEqual(list(self.root.glob('run-*')), [])

    def test_a_crashed_job_is_found_again_and_refuses_the_next_start(self):
        pid = self.crashed('echo x > "$TMPDIR/f"; exec sleep 60')
        folder, = self.folders()
        r = self.sh('true')
        self.assertEqual(r.returncode, 75, r.stderr)
        self.assertIn(str(folder), r.stderr)
        self.end(pid)
        r = self.go('--accept', folder.name, '--who', 'me')
        self.assertEqual(r.returncode, 0, r.stderr)
        self.assertIn(str(folder), r.stderr)
        self.assertEqual((folder / 'f').read_text(), 'x\n')
        self.assertEqual(self.sh('true').returncode, 0)

    def test_what_a_job_locked_stays_is_named_and_counts(self):
        r = self.sh('mkdir "$TMPDIR/a"; echo x > "$TMPDIR/a/f"; chmod 0 "$TMPDIR/a"')
        folder, = self.folders()
        self.addCleanup(os.chmod, folder / 'a', 0o700)
        self.assertEqual(r.returncode, 74, r.stderr)
        self.assertIn('LEFT OVER, look before you remove anything: %s' % folder, r.stderr)
        r = self.sh('true')
        self.assertEqual(r.returncode, 76, r.stderr)      # of unknown size
        self.assertIn('left over: %s' % folder, r.stderr)

    def test_leftovers_there_count_against_the_ceiling(self):
        pid = self.crashed('dd if=/dev/zero of="$TMPDIR/f" bs=1048576 count=4 2>/dev/null; sync; echo > "$TMPDIR/ready"; exec sleep 60')
        base.until(lambda: list(self.area.glob('*/ready')))
        self.end(pid)
        r = self.sh('true', '--ceiling-gb', '0.002')
        self.assertEqual(r.returncode, 75, r.stderr)
        self.assertIn('together over the ceiling', r.stderr)

    def test_a_folder_that_v612_left_in_the_store_is_still_seen(self):
        old = self.root / ('run-' + 'a' * 16)
        store = self.store()
        store.write(old.name + '.json', {'closed': True, 'ended': 'confirmed'})
        old.mkdir(mode=0o700)
        r = self.sh('true')
        self.assertEqual(r.returncode, 0, r.stderr)
        self.assertIn('left over: %s' % old, r.stderr)

    def test_a_record_cannot_point_at_a_folder_of_another_name(self):
        name = 'run-' + 'b' * 16
        for folder in (str(self.top), 'area/' + name, 7, None):
            self.store().write(name + '.json', {'closed': True, 'ended': 'confirmed', 'folder': folder})
            self.assertEqual(self.store().folder_of(name), str(self.root / name))

    def low(self, place, when):
        """A patch: the disk of the store, or of the job's folder, is under the floor once the condition holds."""
        self.store()
        return ("m.space_is_low=lambda fd,f:('yes','under the floor') if (m.os.fstat(fd).st_ino==m.os.stat(%r).st_ino)==%r and %s else ('no','')"
                % (str(self.root), place == 'store', when))

    def test_both_disks_keep_the_floor_at_the_start(self):
        for place in ('store', 'area'):
            r = self.sh('touch %s' % (self.top / 'ran'), patch=self.low(place, 'True'))
            self.assertEqual(r.returncode, 75, (place, r.stderr))
            self.assertIn('under the floor; not starting', r.stderr)
            self.assertFalse((self.top / 'ran').exists())

    def test_both_disks_keep_the_floor_while_it_runs(self):
        for place in ('store', 'area'):
            started = self.top / ('started-' + place)
            r = self.sh('touch %s; exec sleep 20' % started, patch=self.low(place, 'm.os.path.exists(%r)' % str(started)))
            self.assertEqual(r.returncode, 75, (place, r.stderr))
            self.assertIn('under the floor; stopped', r.stderr)


class TheRealArea(unittest.TestCase):
    def test_it_is_outside_home_and_nobody_else_can_take_a_folder_there(self):
        for value in ('/nowhere', os.path.expanduser('~')):
            with mock.patch.dict(os.environ, {'TMPDIR': value, 'TMP': value, 'TEMP': value, 'HOME': '/nowhere'}):
                area = hr.temp_area()
            home = os.path.realpath(pwd.getpwuid(os.geteuid()).pw_dir)
            self.assertNotEqual(os.path.commonpath([area, home]), home)
            self.assertEqual(area, os.path.realpath(area))
            info = os.stat(area)
            mine = info.st_uid == os.geteuid() and not info.st_mode & 0o077
            self.assertTrue(mine or info.st_uid == 0 and info.st_mode & stat.S_ISVTX, oct(info.st_mode))

    def test_an_area_in_home_open_to_others_or_unreadable_refuses(self):
        import tempfile
        with tempfile.TemporaryDirectory() as top:
            top = os.path.realpath(top)
            for mode, home, where, why in ((0o700, top, top + '/a', 'is in the home folder'), (0o777, '/nowhere', top + '/a', 'not safe'),
                                           (0o700, '/nowhere', top + '/none', 'cannot be used'), (0o700, '/nowhere', '', 'is not known')):
                os.makedirs(top + '/a', exist_ok=True)
                os.chmod(top + '/a', mode)
                with mock.patch.object(hr, 'system_temp', lambda: where), mock.patch.object(hr, 'home', lambda: home):
                    with self.assertRaises(hr.End, msg=(mode, where)) as caught:
                        hr.temp_area()
                    self.assertIn(why, str(caught.exception))
            os.chmod(top + '/a', 0o700)
            with mock.patch.object(hr, 'system_temp', lambda: top + '/a'), mock.patch.object(hr, 'home', lambda: '/nowhere'):
                self.assertEqual(hr.temp_area(), top + '/a')
