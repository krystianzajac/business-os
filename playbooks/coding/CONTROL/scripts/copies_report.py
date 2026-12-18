#!/usr/bin/env python3
"""Report, and optionally remove, the copies agents leave behind. Standard library only, Python 3.9+.

It lists the git worktrees of a repository (including those the platform makes for subagents under
`.claude/worktrees/agent-*`), and the sizes of named scratch folders, and compares the total with a budget.

    copies_report.py [--repo PATH] [--scratch PATH ...] [--budget-gb 5] [--clean] [--hook]

--scratch may be repeated; the environment variable PLAYBOOK_SCRATCH (paths separated by the OS path
separator) adds more. --clean removes ONLY a worktree that is clean, whose HEAD is contained in a
remote-tracking branch, and that is neither the main worktree, the current one, nor locked. It uses
`git worktree remove` without --force, one named path at a time: never a wildcard, never by age.
Scratch folders are measured and never removed by this script.

Exit: 0 ok, 2 a git or file error (nothing is removed after it), 3 over budget.
--hook always exits 0 (a Stop hook must not block the stop) and prints the same report.
"""
import argparse
import os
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
    for line in text.splitlines() + ['']:
        if not line:
            if cur:
                items.append(cur)
            cur = {}
            continue
        key, _, val = line.partition(' ')
        cur[key] = val or True
    return items


def inspect(repo):
    top = real(git(['rev-parse', '--show-toplevel'], repo).strip())
    rows = []
    for i, w in enumerate(parse_worktrees(git(['worktree', 'list', '--porcelain'], repo))):
        path = real(w['worktree'])
        row = {'path': path, 'main': i == 0, 'current': path == top, 'locked': 'locked' in w,
               'bare': 'bare' in w, 'missing': not os.path.isdir(path), 'pushed': None, 'clean': None, 'head': w.get('HEAD', '')}
        if not row['bare'] and not row['missing']:
            head = git(['rev-parse', 'HEAD'], path).strip()
            row['pushed'] = bool(git(['for-each-ref', '--contains', head, '--count=1', '--format=%(refname)', 'refs/remotes'], path).strip())
            row['clean'] = not git(['status', '--porcelain'], path).strip()
            row['size'], row['changed'] = folder_stats(path)
        else:
            row['size'], row['changed'] = 0, 0.0
        row['removable'] = bool(row['pushed'] and row['clean']) and not (row['main'] or row['current'] or row['locked'] or row['bare'] or row['missing'])
        rows.append(row)
    return top, rows


def when(ts):
    return time.strftime('%Y-%m-%d %H:%M', time.localtime(ts)) if ts else 'n/a'


def main(argv=None):
    ap = argparse.ArgumentParser(description=__doc__.split('\n')[0])
    ap.add_argument('--repo', default=os.environ.get('CLAUDE_PROJECT_DIR') or os.getcwd())
    ap.add_argument('--scratch', action='append', default=[])
    ap.add_argument('--budget-gb', type=float, default=5.0)
    ap.add_argument('--clean', action='store_true')
    ap.add_argument('--hook', action='store_true', help='always exit 0 (for Stop-type hooks)')
    a = ap.parse_args(argv)
    scratch = a.scratch + [p for p in os.environ.get('PLAYBOOK_SCRATCH', '').split(os.pathsep) if p]
    try:
        top, rows = inspect(a.repo)
    except GitError as e:
        print('ERROR (nothing removed): %s' % e)
        return 0 if a.hook else 2
    removed, code = [], 0
    if a.clean:
        for r in rows:
            if not r['removable']:
                continue
            try:
                git(['worktree', 'remove', r['path']], top)
            except GitError as e:
                print('ERROR (stopped, nothing more removed): %s' % e)
                code = 2
                break
            removed.append(r['path'])
            r['gone'] = True
    kept = [r for r in rows if r['path'] not in removed]
    print('Worktrees (%d, %d removed):' % (len(rows), len(removed)))
    for r in rows:
        if r['path'] in removed:
            state = 'REMOVED'
        else:
            state = ', '.join(x for x in (
                'main' if r['main'] else '', 'current' if r['current'] else '', 'locked' if r['locked'] else '',
                'missing' if r['missing'] else '',
                '' if r['pushed'] is None else ('pushed' if r['pushed'] else 'NOT PUSHED'),
                '' if r['clean'] is None else ('clean' if r['clean'] else 'DIRTY')) if x)
        print('  %8.1f MB  changed %s  %s  [%s]' % (r['size'] / 1e6, when(r['changed']), r['path'], state))
    total = sum(r['size'] for r in kept if not r['main'])
    print('Scratch folders:')
    for p in scratch:
        size = folder_stats(p)[0] if os.path.isdir(p) else 0
        total += size
        print('  %8.1f MB  %s%s' % (size / 1e6, p, '' if os.path.isdir(p) else '  [missing]'))
    print('Total outside the main worktree: %.2f GB, budget %.2f GB' % (total / GIB, a.budget_gb))
    if code == 0 and total > a.budget_gb * GIB:
        print('OVER BUDGET: stop making copies and remove what is yours before going on.')
        code = 3
    return 0 if a.hook else code


if __name__ == '__main__':
    sys.exit(main())
