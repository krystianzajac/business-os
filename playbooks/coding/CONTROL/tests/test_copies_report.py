"""copies_report.py: removes only clean, pushed, non-current worktrees; budget exit 3; git error exit 2."""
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


def run(*args):
    out = io.StringIO()
    old = os.environ.copy()
    os.environ.update(GIT_CONFIG_GLOBAL=os.devnull, GIT_CONFIG_NOSYSTEM='1')
    try:
        with contextlib.redirect_stdout(out):
            code = cr.main(list(args))
    finally:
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

    def make(self, name, push=True, dirty=False):
        path = self.wt_dir / name
        git(self.repo, 'worktree', 'add', '-b', name, str(path), 'main')
        (path / 'b.txt').write_text(name)
        git(path, 'add', '.')
        git(path, 'commit', '-m', name)
        if push:
            git(path, 'push', 'origin', name)
        if dirty:
            (path / 'untracked.txt').write_text('x')
        return path

    def test_clean_removes_only_pushed_clean_worktrees(self):
        ok = self.make('agent-ok')
        unpushed = self.make('agent-unpushed', push=False)
        dirty = self.make('agent-dirty', dirty=True)
        code, out = run('--repo', str(self.repo), '--clean')
        self.assertEqual(code, 0, out)
        self.assertFalse(ok.exists())
        self.assertTrue(unpushed.exists())
        self.assertTrue(dirty.exists())
        self.assertIn('NOT PUSHED', out)
        self.assertIn('DIRTY', out)

    def test_report_without_clean_removes_nothing(self):
        ok = self.make('agent-ok')
        code, _ = run('--repo', str(self.repo))
        self.assertEqual(code, 0)
        self.assertTrue(ok.exists())

    def test_current_worktree_is_kept(self):
        ok = self.make('agent-ok')
        code, out = run('--repo', str(ok), '--clean')
        self.assertEqual(code, 0, out)
        self.assertTrue(ok.exists())
        self.assertIn('current', out)

    def test_main_worktree_is_kept(self):
        code, _ = run('--repo', str(self.repo), '--clean')
        self.assertEqual(code, 0)
        self.assertTrue((self.repo / 'a.txt').exists())

    def test_over_budget_exits_3(self):
        scratch = self.base / 'scratch'
        scratch.mkdir()
        (scratch / 'big').write_bytes(b'x' * 3_000_000)
        code, out = run('--repo', str(self.repo), '--scratch', str(scratch), '--budget-gb', '0.001')
        self.assertEqual(code, 3, out)
        self.assertIn('OVER BUDGET', out)
        code, _ = run('--repo', str(self.repo), '--scratch', str(scratch), '--budget-gb', '5')
        self.assertEqual(code, 0)
        self.assertTrue((scratch / 'big').exists())

    def test_hook_mode_never_blocks(self):
        code, _ = run('--repo', str(self.base / 'nowhere'), '--hook')
        self.assertEqual(code, 0)

    def test_git_error_exits_2_and_removes_nothing(self):
        ok = self.make('agent-ok')
        code, out = run('--repo', str(self.base), '--clean')  # not a repository
        self.assertEqual(code, 2, out)
        self.assertTrue(ok.exists())
        broken = self.make('agent-broken')
        (broken / '.git').write_text('gitdir: /nonexistent\n')
        code, out = run('--repo', str(self.repo), '--clean')
        self.assertEqual(code, 2, out)
        self.assertTrue(ok.exists())
        self.assertTrue(broken.exists())


if __name__ == '__main__':
    unittest.main()
