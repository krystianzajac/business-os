#!/usr/bin/env python3
"""Report the copies agents leave behind, and remove one finished worktree on purpose. Standard library only, Python 3.9+.

    copies_report.py [--repo PATH] [--scratch PATH ...] [--budget-gb 5] [--hook]      report only
    copies_report.py [--repo PATH] --remove WORKTREE_PATH [--event-cwd PATH]          remove one worktree

The report lists the git worktrees of a repository (those the platform makes for subagents under
`.claude/worktrees/agent-*` included) with size, last change, whether HEAD is in a remote-tracking branch and whether
the tree is clean, and the size of each scratch folder (`--scratch`, repeatable, and PLAYBOOK_SCRATCH). It never
removes anything. Hooks run it with --hook, which always exits 0 so a hook never blocks a stop.

--remove is run by the lead or the implementer at task close, for one named worktree. It refuses (exit 2, nothing
removed) unless ALL hold: the path is a linked worktree (not the main checkout, not locked); it is not this process's
working directory, CLAUDE_PROJECT_DIR or --event-cwd, nor an ancestor of any of them (compared by device and inode, not by spelling);
there are no untracked or ignored files, no assume-unchanged or skip-worktree flag and no sparse checkout, whatever the git settings (local-only files mean keep); and
HEAD is in a branch on the remote now (fresh `git ls-remote` plus `git fetch --prune`; if that cannot be shown,
refuse). It writes `refs/recovery/NAME-DATE` at HEAD, then runs `git worktree remove` without --force.
Scratch folders are measured, never removed here.

Exit: 0 ok, 2 an error or a refusal (nothing removed), 3 over budget.
"""
import argparse
import os
import re
import subprocess
import sys
import time

GIB = 1024 ** 3


class GitError(Exception):
    pass


def git(args, cwd):
    env = dict(os.environ, GIT_TERMINAL_PROMPT='0')
    try:
        p = subprocess.run(['git'] + args, cwd=cwd, env=env, capture_output=True, text=True, timeout=120)
    except (OSError, subprocess.SubprocessError) as e:
        raise GitError('git %s: %s' % (' '.join(args[:2]), e))
    if p.returncode != 0:
        raise GitError('git %s failed (%d): %s' % (' '.join(args[:2]), p.returncode, p.stderr.strip()[:300]))
    return p.stdout


def real(path):
    return os.path.realpath(path)


def folder_stats(path):
    """(bytes on disk, newest mtime) of a folder; symlinks are counted, not followed."""
    total, newest = 0, 0.0
    stack = [path]
    while stack:
        cur = stack.pop()
        try:
            st = os.lstat(cur)
            total += getattr(st, 'st_blocks', st.st_size // 512) * 512
            newest = max(newest, st.st_mtime)
            if os.path.isdir(cur) and not os.path.islink(cur):
                with os.scandir(cur) as it:
                    stack.extend(e.path for e in it)
        except OSError:
            continue
    return total, newest


def parse_worktrees(text):
    items, cur = [], {}
    for line in text.split('\n'):
        if not line:
            if cur:
                items.append(cur)
            cur = {}
            continue
        key, _, val = line.partition(' ')
        cur[key] = val or True
    return items


def inspect(repo):
    top = real(git(['rev-parse', '--show-toplevel'], repo).rstrip('\n'))
    rows = []
    for i, w in enumerate(parse_worktrees(git(['worktree', 'list', '--porcelain'], repo))):
        path = real(w['worktree'])
        row = {'path': path, 'main': i == 0, 'current': path == top, 'locked': 'locked' in w,
               'bare': 'bare' in w, 'missing': not os.path.isdir(path), 'pushed': None, 'clean': None, 'head': w.get('HEAD', '')}
        if not row['bare'] and not row['missing']:
            head = git(['rev-parse', 'HEAD'], path).strip()
            row['pushed'] = bool(git(['for-each-ref', '--contains', head, '--count=1', '--format=%(refname)', 'refs/remotes'], path).strip())
            row['clean'] = not local_state(path)
            row['size'], row['changed'] = folder_stats(path)
        else:
            row['size'], row['changed'] = 0, 0.0
        rows.append(row)
    return top, rows


def when(ts):
    return time.strftime('%Y-%m-%d %H:%M', time.localtime(ts)) if ts else 'n/a'


def identity(path):
    try:
        st = os.stat(path)
    except OSError:
        return None
    return (st.st_dev, st.st_ino)


def holds(protected, target):
    """True if `protected`, or any ancestor of it, is the same directory as `target` (by device and inode)."""
    want = identity(target)
    cur = os.path.realpath(protected)   # resolve links first: the ancestors that matter are the real ones
    while want is not None:
        if identity(cur) == want:
            return True
        parent = os.path.dirname(cur)
        if parent == cur:
            return False
        cur = parent
    return False


def local_state(path):
    """Reasons this checkout may hold work that is not in git, whatever the git settings say."""
    why = []
    if git(['-c', 'status.showUntrackedFiles=all', 'status', '--porcelain', '--ignored', '-uall'], path):
        why.append('untracked, ignored or changed files')
    for line in git(['ls-files', '-v'], path).split('\n'):
        if line and (line[0].islower() or line[0] == 'S'):
            why.append('an index flag (assume-unchanged or skip-worktree) can hide edits: %s' % line[2:])
            break
    sparse = subprocess.run(['git', 'config', '--bool', '--get', 'core.sparseCheckout'], cwd=path, capture_output=True, text=True)
    if sparse.stdout.strip() == 'true':
        why.append('a sparse checkout cannot be verified')
    return why


def remove_one(repo, target, event_cwd):
    """Remove one worktree after every check; raises GitError with the reason on any refusal."""
    top, rows = inspect(repo)
    path = real(target)
    row = next((r for r in rows if r['path'] == path), None)
    if row is None:
        raise GitError('refused: %r is not a worktree of this repository' % target)
    if row['main'] or row['bare']:
        raise GitError('refused: the main checkout is never removed')
    if row['locked']:
        raise GitError('refused: the worktree is locked')
    if row['missing']:
        raise GitError('refused: the worktree folder is missing; run git worktree prune after looking')
    in_use = [os.getcwd(), os.environ.get('CLAUDE_PROJECT_DIR'), event_cwd]
    for p in in_use:
        if p and holds(p, path):
            raise GitError('refused: it is, or holds, a working directory in use (%r)' % p)
    why = local_state(path)
    if why:
        raise GitError('refused: %s; keep it, or record and remove them first' % '; '.join(why))
    main = next(r['path'] for r in rows if r['main'])
    head = git(['rev-parse', 'HEAD'], path).strip()
    remotes = git(['remote'], path).split('\n')
    remotes = [r for r in remotes if r]
    if not remotes:
        raise GitError('refused: no remote, so HEAD cannot be shown to be on it')
    tips = set()
    for r in remotes:
        tips.update(l.split('\t')[0] for l in git(['ls-remote', '--heads', r], path).split('\n') if l)
        git(['fetch', '--prune', '--quiet', r], path)
    contained = git(['for-each-ref', '--contains', head, '--format=%(objectname) %(refname)', 'refs/remotes'], path).split('\n')
    if not any(l and l.split(' ', 1)[0] in tips for l in contained):
        raise GitError('refused: HEAD %s is not shown to be in a branch on the remote now' % head[:12])
    name = re.sub(r'[^A-Za-z0-9._-]', '_', os.path.basename(path)).strip('._') or 'worktree'
    ref = 'refs/recovery/%s-%s' % (name, time.strftime('%Y%m%d'))
    if subprocess.run(['git', 'show-ref', '--verify', '--quiet', ref], cwd=main).returncode == 0:
        ref += '-' + head[:8]
    git(['update-ref', ref, head], main)
    git(['worktree', 'remove', path], main)
    return ref


def main(argv=None):
    ap = argparse.ArgumentParser(description=__doc__.split('\n')[0])
    ap.add_argument('--repo', default=os.environ.get('CLAUDE_PROJECT_DIR') or os.getcwd())
    ap.add_argument('--scratch', action='append', default=[])
    ap.add_argument('--budget-gb', type=float, default=5.0)
    ap.add_argument('--remove', metavar='WORKTREE_PATH')
    ap.add_argument('--event-cwd', help='the working directory a hook event reported; it is protected too')
    ap.add_argument('--hook', action='store_true', help='report only, always exit 0 (for hooks)')
    a = ap.parse_args(argv)
    if a.remove is not None:
        if a.hook:
            print('ERROR: --remove is deliberate and never runs from a hook')
            return 2
        try:
            ref = remove_one(a.repo, a.remove, a.event_cwd)
        except (GitError, OSError) as e:
            print('%s (nothing removed)' % e)
            return 2
        print('REMOVED %s; recovery ref %s' % (a.remove, ref))
        return 0
    scratch = a.scratch + [p for p in os.environ.get('PLAYBOOK_SCRATCH', '').split(os.pathsep) if p]
    try:
        top, rows = inspect(a.repo)
    except GitError as e:
        print('ERROR: %s' % e)
        return 0 if a.hook else 2
    print('Worktrees (%d):' % len(rows))
    for r in rows:
        state = ', '.join(x for x in (
            'main' if r['main'] else '', 'current' if r['current'] else '', 'locked' if r['locked'] else '',
            'missing' if r['missing'] else '',
            '' if r['pushed'] is None else ('pushed' if r['pushed'] else 'NOT PUSHED'),
            '' if r['clean'] is None else ('clean' if r['clean'] else 'LOCAL FILES OR CHANGES')) if x)
        print('  %8.1f MB  changed %s  %s  [%s]' % (r['size'] / 1e6, when(r['changed']), r['path'], state))
    total = sum(r['size'] for r in rows if not r['main'])
    print('Scratch folders:')
    for p in scratch:
        size = folder_stats(p)[0] if os.path.isdir(p) else 0
        total += size
        print('  %8.1f MB  %s%s' % (size / 1e6, p, '' if os.path.isdir(p) else '  [missing]'))
    print('Total outside the main worktree: %.2f GB, budget %.2f GB' % (total / GIB, a.budget_gb))
    code = 0
    if total > a.budget_gb * GIB:
        print('OVER BUDGET: stop making copies; at task close remove your own with --remove PATH.')
        code = 3
    return 0 if a.hook else code


if __name__ == '__main__':
    sys.exit(main())
