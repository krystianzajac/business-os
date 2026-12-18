"""copies_report.py: the report removes nothing; --remove refuses unless every condition holds."""
import contextlib
import importlib.util
import io
import os
from pathlib import Path
import subprocess
import tempfile
import unittest

ROOT = Path(__file__).resolve().parents[2]
spec = importlib.util.spec_from_file_location('copies_report', ROOT / 'CONTROL/scripts/copies_report.py')
cr = importlib.util.module_from_spec(spec)
spec.loader.exec_module(cr)

ENV = dict(os.environ, GIT_CONFIG_GLOBAL=os.devnull, GIT_CONFIG_NOSYSTEM='1', GIT_TERMINAL_PROMPT='0',
           GIT_AUTHOR_NAME='t', GIT_AUTHOR_EMAIL='t@example.invalid', GIT_COMMITTER_NAME='t', GIT_COMMITTER_EMAIL='t@example.invalid')


def git(cwd, *args):
    subprocess.run(['git', *args], cwd=cwd, env=ENV, check=True, capture_output=True)


def run(*args, cwd=None, project=None):
    out = io.StringIO()
    old = os.environ.copy()
    oldcwd = os.getcwd()
    os.environ.update(GIT_CONFIG_GLOBAL=os.devnull, GIT_CONFIG_NOSYSTEM='1')
    os.environ.pop('CLAUDE_PROJECT_DIR', None)
    if project:
        os.environ['CLAUDE_PROJECT_DIR'] = str(project)
    if cwd:
        os.chdir(cwd)
    try:
        with contextlib.redirect_stdout(out):
            code = cr.main(list(args))
    finally:
        os.chdir(oldcwd)
        os.environ.clear()
        os.environ.update(old)
    return code, out.getvalue()


class CopiesReportTests(unittest.TestCase):
    def setUp(self):
        self.tmp = tempfile.TemporaryDirectory()
        self.addCleanup(self.tmp.cleanup)
        base = Path(self.tmp.name).resolve()
        self.base = base
        git(base, 'init', '--bare', '-b', 'main', 'remote.git')
        git(base, 'init', '-b', 'main', 'repo')
        self.repo = base / 'repo'
        git(self.repo, 'remote', 'add', 'origin', str(base / 'remote.git'))
        (self.repo / 'a.txt').write_text('a')
        git(self.repo, 'add', '.')
        git(self.repo, 'commit', '-m', 'one')
        git(self.repo, 'push', 'origin', 'main')
        self.wt_dir = self.repo / '.claude' / 'worktrees'
        self.wt_dir.mkdir(parents=True)
        (self.repo / '.git' / 'info' / 'exclude').write_text('.claude/\n')

    def make(self, name, push=True, detach=False):
        path = self.wt_dir / name
        git(self.repo, 'worktree', 'add', '-b', 'br-' + name.strip() or 'x', str(path), 'main')
        (path / 'b.txt').write_text(name)
        git(path, 'add', '.')
        git(path, 'commit', '-m', 'w')
        if push:
            git(path, 'push', 'origin', 'br-' + name.strip())
        if detach:
            git(path, 'checkout', '--detach')
        return path

    def refs(self):
        return subprocess.run(['git', 'for-each-ref', 'refs/recovery'], cwd=self.repo, env=ENV, capture_output=True, text=True).stdout

    def test_report_removes_nothing_and_exits_0(self):
        ok = self.make('agent-ok')
        code, out = run('--repo', str(self.repo))
        self.assertEqual(code, 0, out)
        self.assertTrue(ok.exists())
        self.assertIn('pushed', out)

    def test_valid_case_is_removed_with_a_recovery_ref(self):
        ok = self.make('agent-ok')
        code, out = run('--repo', str(self.repo), '--remove', str(ok), cwd=self.repo)
        self.assertEqual(code, 0, out)
        self.assertFalse(ok.exists())
        self.assertIn('refs/recovery/agent-ok-', self.refs())

    def test_unpushed_is_refused(self):
        w = self.make('agent-unpushed', push=False)
        code, out = run('--repo', str(self.repo), '--remove', str(w), cwd=self.repo)
        self.assertEqual(code, 2, out)
        self.assertTrue(w.exists())
        self.assertEqual(self.refs(), '')

    def test_untracked_is_refused(self):
        w = self.make('agent-dirty')
        (w / 'untracked.txt').write_text('x')
        code, out = run('--repo', str(self.repo), '--remove', str(w), cwd=self.repo)
        self.assertEqual(code, 2, out)
        self.assertTrue((w / 'untracked.txt').exists())

    def test_an_ignored_notes_file_is_refused_and_survives(self):
        w = self.make('agent-notes', detach=True)
        (w / '.gitignore').write_text('notes.txt\n')
        git(w, 'add', '.gitignore')
        git(w, 'commit', '-m', 'ignore')
        git(w, 'push', 'origin', 'HEAD:refs/heads/br-notes2')
        (w / 'notes.txt').write_text('local only')
        code, out = run('--repo', str(self.repo), '--remove', str(w), cwd=self.repo)
        self.assertEqual(code, 2, out)
        self.assertEqual((w / 'notes.txt').read_text(), 'local only')

    def test_showuntracked_no_with_an_ignored_file_is_refused_and_survives(self):
        w = self.make('agent-cfg', detach=True)
        (w / '.gitignore').write_text('notes.txt\n')
        git(w, 'add', '.gitignore')
        git(w, 'commit', '-m', 'ignore')
        git(w, 'push', 'origin', 'HEAD:refs/heads/br-cfg2')
        (w / 'notes.txt').write_text('local only')
        (w / 'loose.txt').write_text('loose')
        git(self.repo, 'config', 'status.showUntrackedFiles', 'no')
        code, out = run('--repo', str(self.repo), '--remove', str(w), cwd=self.repo)
        self.assertEqual(code, 2, out)
        self.assertEqual((w / 'notes.txt').read_text(), 'local only')
        self.assertEqual((w / 'loose.txt').read_text(), 'loose')

    def test_an_assume_unchanged_edit_is_refused_and_survives(self):
        w = self.make('agent-au')
        git(w, 'update-index', '--assume-unchanged', 'b.txt')
        (w / 'b.txt').write_text('edited')
        code, out = run('--repo', str(self.repo), '--remove', str(w), cwd=self.repo)
        self.assertEqual(code, 2, out)
        self.assertEqual((w / 'b.txt').read_text(), 'edited')

    def test_skip_worktree_and_sparse_are_refused(self):
        w = self.make('agent-sw')
        git(w, 'update-index', '--skip-worktree', 'b.txt')
        self.assertEqual(run('--repo', str(self.repo), '--remove', str(w), cwd=self.repo)[0], 2)
        git(w, 'update-index', '--no-skip-worktree', 'b.txt')
        git(w, 'config', 'extensions.worktreeConfig', 'true')
        git(w, 'config', '--worktree', 'core.sparseCheckout', 'true')
        self.assertEqual(run('--repo', str(self.repo), '--remove', str(w), cwd=self.repo)[0], 2)
        self.assertTrue(w.exists())

    def test_protected_path_is_matched_by_inode_not_spelling(self):
        w = self.make('agent-link')
        link = self.base / 'alias'
        link.symlink_to(w)
        real_path = cr.real
        cr.real = os.path.abspath      # no normalisation: only the inode comparison can catch it
        try:
            code, out = run('--repo', str(self.repo), '--remove', str(w), cwd=self.repo, project=link)
        finally:
            cr.real = real_path
        self.assertEqual(code, 2, out)
        self.assertTrue(w.exists())

    def test_a_symlink_into_a_subdirectory_of_the_worktree_protects_it(self):
        w = self.make('agent-sub')
        (w / 'deep' / 'er').mkdir(parents=True)
        link = self.base / 'into-sub'
        link.symlink_to(w / 'deep' / 'er')
        code, out = run('--repo', str(self.repo), '--remove', str(w), cwd=self.repo, project=link)
        self.assertEqual(code, 2, out)
        self.assertTrue(w.exists())
        code, out = run('--repo', str(self.repo), '--remove', str(w), '--event-cwd', str(link), cwd=self.repo)
        self.assertEqual(code, 2, out)
        self.assertTrue(w.exists())

    def test_project_dir_with_different_capitalisation_is_protected(self):
        w = self.make('agent-case')
        swapped = Path(str(w).swapcase())
        if not swapped.exists() or not os.path.samefile(swapped, w):
            self.skipTest('this volume is case-sensitive')
        code, out = run('--repo', str(self.repo), '--remove', str(w), cwd=self.repo, project=swapped)
        self.assertEqual(code, 2, out)
        self.assertTrue(w.exists())

    def test_running_inside_the_linked_checkout_is_refused_with_project_dir_at_main(self):
        w = self.make('agent-here')
        code, out = run('--repo', str(self.repo), '--remove', str(w), cwd=w, project=self.repo)
        self.assertEqual(code, 2, out)
        self.assertTrue(w.exists())

    def test_a_subfolder_cwd_event_cwd_and_project_dir_protect_it(self):
        w = self.make('agent-deep')
        (w / 'sub').mkdir()
        self.assertEqual(run('--repo', str(self.repo), '--remove', str(w), cwd=w / 'sub')[0], 2)
        self.assertEqual(run('--repo', str(self.repo), '--remove', str(w), cwd=self.repo, project=w)[0], 2)
        code, out = run('--repo', str(self.repo), '--remove', str(w), '--event-cwd', str(w / 'sub'), cwd=self.repo)
        self.assertEqual(code, 2, out)
        self.assertTrue(w.exists())

    def test_deleted_upstream_with_a_stale_tracking_ref_is_refused(self):
        w = self.make('agent-stale', detach=True)
        git(self.repo, 'fetch', 'origin')
        git(self.base / 'remote.git', 'branch', '-D', 'br-agent-stale')
        self.assertIn('br-agent-stale', subprocess.run(['git', 'branch', '-r'], cwd=self.repo, env=ENV, capture_output=True, text=True).stdout)
        code, out = run('--repo', str(self.repo), '--remove', str(w), cwd=self.repo)
        self.assertEqual(code, 2, out)
        self.assertTrue(w.exists())

    def test_a_name_with_a_trailing_space_is_handled_exactly(self):
        w = self.make('agent-space ')
        self.assertTrue(str(w).endswith(' '))
        code, out = run('--repo', str(self.repo))
        self.assertEqual(code, 0, out)
        self.assertIn(str(w) + '  [', out)
        code, out = run('--repo', str(self.repo), '--remove', str(w), cwd=w, project=self.repo)
        self.assertEqual(code, 2, out)
        self.assertTrue(w.exists())
        code, out = run('--repo', str(self.repo), '--remove', str(w), cwd=self.repo)
        self.assertEqual(code, 0, out)
        self.assertFalse(w.exists())

    def test_main_checkout_and_locked_and_foreign_paths_are_refused(self):
        self.assertEqual(run('--repo', str(self.repo), '--remove', str(self.repo), cwd=self.base)[0], 2)
        w = self.make('agent-locked')
        git(self.repo, 'worktree', 'lock', str(w))
        self.assertEqual(run('--repo', str(self.repo), '--remove', str(w), cwd=self.base)[0], 2)
        self.assertTrue(w.exists())
        self.assertEqual(run('--repo', str(self.repo), '--remove', str(self.base), cwd=self.base)[0], 2)

    def test_remove_never_runs_from_a_hook(self):
        w = self.make('agent-ok')
        self.assertEqual(run('--repo', str(self.repo), '--hook', '--remove', str(w))[0], 2)
        self.assertTrue(w.exists())

    def test_no_remote_is_refused(self):
        git(self.repo, 'remote', 'remove', 'origin')
        w = self.wt_dir / 'agent-nr'
        git(self.repo, 'worktree', 'add', '--detach', str(w), 'main')
        code, out = run('--repo', str(self.repo), '--remove', str(w), cwd=self.base)
        self.assertEqual(code, 2, out)
        self.assertTrue(w.exists())

    def test_over_budget_exits_3(self):
        scratch = self.base / 'scratch'
        scratch.mkdir()
        (scratch / 'big').write_bytes(b'x' * 3_000_000)
        code, out = run('--repo', str(self.repo), '--scratch', str(scratch), '--budget-gb', '0.001')
        self.assertEqual(code, 3, out)
        self.assertIn('OVER BUDGET', out)
        self.assertEqual(run('--repo', str(self.repo), '--scratch', str(scratch), '--budget-gb', '0.001', '--hook')[0], 0)
        self.assertEqual(run('--repo', str(self.repo), '--scratch', str(scratch), '--budget-gb', '5')[0], 0)
        self.assertTrue((scratch / 'big').exists())

    def test_git_error_exits_2_in_report_but_0_as_hook(self):
        self.assertEqual(run('--repo', str(self.base))[0], 2)
        self.assertEqual(run('--repo', str(self.base), '--hook')[0], 0)


if __name__ == '__main__':
    unittest.main()
