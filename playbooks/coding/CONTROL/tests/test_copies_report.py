"""copies_report.py: the report removes nothing; --remove refuses unless every condition holds."""
import contextlib
import json
import shutil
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


class Fixtures(unittest.TestCase):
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



class CopiesReportTests(Fixtures):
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


class RegenerableTests(Fixtures):
    """Ignored build output may go with a worktree; secrets and untracked files never."""

    def js_worktree(self, name):
        path = self.wt_dir / name
        git(self.repo, 'worktree', 'add', '-b', 'br-' + name, str(path), 'main')
        (path / '.gitignore').write_text('node_modules/\n.next/\n.env*\nnotes.txt\ncustom-out/\n*.tsbuildinfo\n')
        git(path, 'add', '.')
        git(path, 'commit', '-m', 'js')
        git(path, 'push', 'origin', 'br-' + name)
        (path / 'node_modules' / 'pkg').mkdir(parents=True)
        (path / 'node_modules' / 'pkg' / 'index.js').write_text('x')
        (path / '.next').mkdir()
        (path / '.next' / 'build.json').write_text('{}')
        (path / 'web.tsbuildinfo').write_text('{}')
        return path

    def rm(self, w, *extra):
        return run('--repo', str(self.repo), '--remove', str(w), *extra, cwd=self.repo)

    def test_build_output_only_is_removed(self):
        w = self.js_worktree('agent-js')
        code, out = self.rm(w)
        self.assertEqual(code, 0, out)
        self.assertFalse(w.exists())

    def test_an_ignored_env_file_is_refused(self):
        w = self.js_worktree('agent-env')
        (w / '.env.local').write_text('SECRET=1')
        code, out = self.rm(w)
        self.assertEqual(code, 2, out)
        self.assertEqual((w / '.env.local').read_text(), 'SECRET=1')

    def test_an_untracked_notes_file_is_refused(self):
        w = self.js_worktree('agent-un')
        (w / 'my-notes.md').write_text('keep')
        code, out = self.rm(w)
        self.assertEqual(code, 2, out)
        self.assertTrue((w / 'my-notes.md').exists())

    def test_an_ignored_notes_file_outside_the_list_is_refused(self):
        w = self.js_worktree('agent-ig')
        (w / 'notes.txt').write_text('keep')
        self.assertEqual(self.rm(w)[0], 2)
        self.assertTrue((w / 'notes.txt').exists())

    def test_a_configured_pattern_is_honoured_but_never_for_secrets(self):
        w = self.js_worktree('agent-cfg2')
        (w / 'custom-out').mkdir()
        (w / 'custom-out' / 'a').write_text('x')
        self.assertEqual(self.rm(w)[0], 2)
        cfg = self.repo / '.playbook'
        cfg.mkdir()
        (cfg / 'copies.json').write_text(json.dumps({'regenerable': ['custom-out']}))
        (w / '.env').write_text('S=1')
        code, out = self.rm(w)                        # .env is still there
        self.assertEqual(code, 2, out)
        (w / '.env').unlink()
        code, out = self.rm(w)
        self.assertEqual(code, 0, out)
        self.assertFalse(w.exists())

    def test_a_pattern_that_matches_dot_env_is_still_refused(self):
        w = self.js_worktree('agent-dotenv')
        (w / '.env').write_text('S=1')
        for pat in ('.env', '.env*', 'node_modules'):
            code, out = self.rm(w, '--regenerable', pat)
            self.assertEqual(code, 2, (pat, out))
            self.assertEqual((w / '.env').read_text(), 'S=1')

    def test_a_secret_inside_an_allowed_folder_is_refused(self):
        w = self.js_worktree('agent-pem')
        (w / '.next' / 'server.pem').write_text('k')
        self.assertEqual(self.rm(w)[0], 2)
        self.assertTrue((w / '.next' / 'server.pem').exists())

    def test_a_too_broad_pattern_is_refused(self):
        w = self.js_worktree('agent-broad')
        (w / 'notes.txt').write_text('keep')
        self.assertEqual(self.rm(w, '--regenerable', '*')[0], 2)
        self.assertTrue((w / 'notes.txt').exists())

    def test_report_labels(self):
        w = self.js_worktree('agent-rep')
        code, out = run('--repo', str(self.repo))
        self.assertEqual(code, 0, out)
        main_line = [l for l in out.split('\n') if '[main checkout' in l]
        self.assertEqual(len(main_line), 1, out)
        self.assertNotIn('clean', main_line[0])
        self.assertIn('pushed (as of last fetch)', out)
        self.assertIn('--remove does a fresh check', out)
        self.assertIn('clean]', out)          # regenerable output alone is not a local-file alarm

    def test_report_lists_largest_children_and_node_modules(self):
        scratch = self.base / 'scratch'
        for name, size in (('a', 10), ('b', 3000), ('c', 200)):
            (scratch / name).mkdir(parents=True)
            (scratch / name / 'f').write_bytes(b'x' * size)
        (scratch / 'b' / 'node_modules' / 'p').mkdir(parents=True)
        (scratch / 'b' / 'node_modules' / 'p' / 'f').write_bytes(b'y' * 5000)
        code, out = run('--repo', str(self.repo), '--scratch', str(scratch), '--top', '2')
        self.assertEqual(code, 0, out)
        lines = [l for l in out.split('\n') if str(scratch) in l]
        self.assertIn('node_modules', out)
        self.assertTrue(any(l.endswith('[node_modules]') for l in lines), out)
        kids = [l for l in lines if not l.endswith('[node_modules]') and not l.endswith(str(scratch))]
        self.assertEqual(len(kids), 2, out)
        self.assertIn(str(scratch / 'b'), kids[0])


class ScratchTests(Fixtures):
    def setUp(self):
        super().setUp()
        self.root = self.base / 'scratch'
        self.root.mkdir()

    def rs(self, target, *extra, **kw):
        return run('--repo', str(self.repo), '--scratch', str(self.root), '--remove-scratch', str(target), *extra, **kw)

    def need_lsof(self):
        if not (shutil.which('lsof') or os.access('/usr/sbin/lsof', os.X_OK) or os.access('/usr/bin/lsof', os.X_OK)):
            self.skipTest('no lsof on this host')

    def test_a_plain_subfolder_is_removed(self):
        self.need_lsof()
        d = self.root / 'review-1'
        (d / 'x').mkdir(parents=True)
        (d / 'x' / 'f').write_text('x')
        code, out = self.rs(d, cwd=self.base)
        self.assertEqual(code, 0, out)
        self.assertFalse(d.exists())
        self.assertTrue(self.root.exists())

    def test_outside_the_root_the_root_itself_and_no_root_are_refused(self):
        other = self.base / 'other'
        other.mkdir()
        self.assertEqual(self.rs(other, '--no-process-check', cwd=self.base)[0], 2)
        self.assertEqual(self.rs(self.root, '--no-process-check', cwd=self.base)[0], 2)
        self.assertEqual(run('--remove-scratch', str(other), cwd=self.base)[0], 2)
        self.assertTrue(other.exists() and self.root.exists())

    def test_symlinks_are_not_followed_out_of_the_root(self):
        outside = self.base / 'outside'
        outside.mkdir()
        (outside / 'precious').write_text('keep')
        (self.root / 'link').symlink_to(outside)
        self.assertEqual(self.rs(self.root / 'link', '--no-process-check', cwd=self.base)[0], 2)
        (self.root / 'd').mkdir()
        (self.root / 'd' / 'inner').symlink_to(outside)
        self.assertEqual(self.rs(self.root / 'd' / 'inner' / '.', '--no-process-check', cwd=self.base)[0], 2)
        self.assertEqual(self.rs(self.root / 'd', '--no-process-check', cwd=self.base)[0], 0)   # the link is removed, not followed
        self.assertEqual((outside / 'precious').read_text(), 'keep')

    def test_a_folder_in_use_by_cwd_project_or_event_is_refused(self):
        d = self.root / 'busy'
        (d / 'sub').mkdir(parents=True)
        self.assertEqual(self.rs(d, '--no-process-check', cwd=d / 'sub')[0], 2)
        self.assertEqual(self.rs(d, '--no-process-check', cwd=self.base, project=d / 'sub')[0], 2)
        self.assertEqual(self.rs(d, '--no-process-check', '--event-cwd', str(d / 'sub'), cwd=self.base)[0], 2)
        self.assertTrue(d.exists())

    def test_another_process_with_its_cwd_inside_is_refused(self):
        self.need_lsof()
        d = self.root / 'proc'
        d.mkdir()
        p = subprocess.Popen(['sleep', '30'], cwd=d)
        self.addCleanup(p.wait)
        self.addCleanup(p.kill)
        code, out = self.rs(d, cwd=self.base)
        self.assertEqual(code, 2, out)
        self.assertTrue(d.exists())

    def test_without_lsof_it_refuses_unless_told_not_to_check(self):
        d = self.root / 'nolsof'
        d.mkdir()
        original, access = cr.shutil.which, cr.os.access
        cr.shutil.which = lambda name, *a, **k: None
        cr.os.access = lambda *a, **k: False
        try:
            code, out = self.rs(d, cwd=self.base)
            self.assertEqual(code, 2, out)
            self.assertIn('lsof', out)
            self.assertTrue(d.exists())
            code, out = self.rs(d, '--no-process-check', cwd=self.base)
            self.assertEqual(code, 0, out)
        finally:
            cr.shutil.which, cr.os.access = original, access
        self.assertFalse(d.exists())

    def test_a_git_repo_must_be_pushed_and_clean(self):
        clone = self.root / 'clone'
        git(self.base, 'clone', str(self.base / 'remote.git'), str(clone))
        self.assertEqual(self.rs(clone, '--no-process-check', cwd=self.base)[0], 0)
        git(self.base, 'clone', str(self.base / 'remote.git'), str(clone))
        (clone / 'new.txt').write_text('mine')
        self.assertEqual(self.rs(clone, '--no-process-check', cwd=self.base)[0], 2)
        (clone / 'new.txt').unlink()
        (clone / 'c.txt').write_text('c')
        git(clone, 'add', '.')
        git(clone, 'commit', '-m', 'unpushed')
        code, out = self.rs(clone, '--no-process-check', cwd=self.base)
        self.assertEqual(code, 2, out)
        self.assertTrue((clone / 'c.txt').exists())
        git(clone, 'push', 'origin', 'HEAD:refs/heads/work')
        self.assertEqual(self.rs(clone, '--no-process-check', cwd=self.base)[0], 0)

    def test_a_repo_nested_deeper_is_checked_too(self):
        nest = self.root / 'job'
        nest.mkdir()
        git(self.base, 'clone', str(self.base / 'remote.git'), str(nest / 'repo'))
        (nest / 'repo' / 'wip.txt').write_text('mine')
        self.assertEqual(self.rs(nest, '--no-process-check', cwd=self.base)[0], 2)
        self.assertTrue((nest / 'repo' / 'wip.txt').exists())

    def test_never_from_a_hook(self):
        d = self.root / 'h'
        d.mkdir()
        self.assertEqual(self.rs(d, '--hook', cwd=self.base)[0], 2)
        self.assertTrue(d.exists())


if __name__ == '__main__':
    unittest.main()
