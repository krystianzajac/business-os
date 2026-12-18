#!/usr/bin/env python3
"""Report the copies agents leave behind, and remove one finished worktree on purpose. Standard library only, Python 3.9+.

    copies_report.py [--repo PATH] [--scratch PATH ...] [--budget-gb 5] [--hook]      report only
    copies_report.py [--repo PATH] --remove WORKTREE_PATH [--event-cwd PATH]          remove one worktree
    copies_report.py --scratch ROOT --remove-scratch PATH [--no-process-check]         remove one scratch subfolder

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
Ignored files are allowed only if they are regenerable build output: a default list (node_modules, .next, .turbo,
dist, *.tsbuildinfo, next-env.d.ts and similar), plus `--regenerable PATTERN` (repeatable) and the "regenerable" list in
`.playbook/copies.json` of the main checkout. Secrets (.env*, keys, *.pem and the like) are never allowed, even if
configured, and no untracked file is ever allowed.

--remove-scratch PATH removes one folder inside a scratch root (--scratch or PLAYBOOK_SCRATCH). It refuses a symlink,
a path that resolves outside the root, the root itself, a folder in use (cwd, CLAUDE_PROJECT_DIR, --event-cwd, or
a process found by `lsof +D`; without lsof it refuses unless --no-process-check), and any git repository inside it
that is not pushed and clean by the same checks as --remove.

Exit: 0 ok, 2 an error or a refusal (nothing removed), 3 over budget.
"""
import argparse
import fnmatch
import json
import os
import re
import shutil
import subprocess
import sys
import time

GIB = 1024 ** 3


DEFAULT_REGENERABLE = ['node_modules', '.next', '.turbo', 'dist', 'build', 'coverage', '__pycache__', '.pytest_cache',
                       '*.tsbuildinfo', 'next-env.d.ts', '*.pyc']
# never allowed, whatever is configured: matched against every path component, and inside allowed folders
NEVER_ALLOWED = ['.env', '.env.*', '*.pem', '*.key', '*.p12', '*.pfx', '*.jks', '*.keystore', 'id_rsa*', 'id_ed25519*', 'id_ecdsa*',
                 '.npmrc', '.netrc', 'credentials*', '*.kdbx']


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


def inspect(repo, cli_allow=()):
    top = real(git(['rev-parse', '--show-toplevel'], repo).rstrip('\n'))
    rows = []
    items = parse_worktrees(git(['worktree', 'list', '--porcelain'], repo))
    allow = load_allow(real(items[0]['worktree']), list(cli_allow))
    for i, w in enumerate(items):
        path = real(w['worktree'])
        row = {'path': path, 'main': i == 0, 'current': path == top, 'locked': 'locked' in w,
               'bare': 'bare' in w, 'missing': not os.path.isdir(path), 'pushed': None, 'clean': None, 'head': w.get('HEAD', '')}
        if row['main']:
            row['size'], row['changed'] = folder_stats(path) if not row['missing'] else (0, 0.0)
        elif not row['bare'] and not row['missing']:
            head = git(['rev-parse', 'HEAD'], path).strip()
            row['pushed'] = bool(git(['for-each-ref', '--contains', head, '--count=1', '--format=%(refname)', 'refs/remotes'], path).strip())
            row['clean'] = not local_state(path, allow)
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


def matches(name, pats):
    return any(fnmatch.fnmatchcase(name.lower(), p.lower()) for p in pats)


def denied(relpath):
    return any(matches(c, NEVER_ALLOWED) for c in relpath.strip('/').split('/'))


def allowed_ignored(relpath, allow):
    """An ignored path is regenerable if some prefix of it matches a pattern (by name, or by path if it has a slash)."""
    parts = relpath.strip('/').split('/')
    for n in range(1, len(parts) + 1):
        prefix = '/'.join(parts[:n])
        for pat in allow:
            if fnmatch.fnmatchcase(prefix, pat) or ('/' not in pat and fnmatch.fnmatchcase(parts[n - 1], pat)):
                return True
    return False


def secret_inside(root, rel):
    """A secret-named file inside an allowed ignored folder (dependency folders are not searched)."""
    base = os.path.join(root, rel.strip('/'))
    if not os.path.isdir(base) or os.path.islink(base):
        return None
    for d, dirs, files in os.walk(base):
        dirs[:] = [x for x in dirs if x != 'node_modules']
        for n in dirs + files:
            if matches(n, NEVER_ALLOWED):
                return os.path.relpath(os.path.join(d, n), root)
    return None


def local_state(path, allow=DEFAULT_REGENERABLE):
    """Reasons this checkout may hold work that is not in git, whatever the git settings say.
    Only ignored paths on the regenerable list are let through; untracked and changed files never are."""
    why = []
    out = git(['-c', 'status.showUntrackedFiles=normal', 'status', '--porcelain', '--ignored', '-unormal', '-z'], path)
    toks = out.split('\0')
    k = 0
    while k < len(toks):
        e = toks[k]
        k += 1
        if not e:
            continue
        code, p = e[:2], e[3:]
        if code[0] in 'RC' or code[1] in 'RC':
            k += 1
        if code == '!!':
            if denied(p):
                why.append('a secret-like ignored file: %s' % p)
            elif not allowed_ignored(p, allow):
                why.append('an ignored file not on the regenerable list: %s' % p)
            else:
                s = secret_inside(path, p)
                if s:
                    why.append('a secret-like file inside an ignored folder: %s' % s)
        elif code == '??':
            why.append('an untracked file: %s' % p)
        else:
            why.append('a changed file: %s' % p)
    for line in git(['ls-files', '-v'], path).split('\n'):
        if line and (line[0].islower() or line[0] == 'S'):
            why.append('an index flag (assume-unchanged or skip-worktree) can hide edits: %s' % line[2:])
            break
    sparse = subprocess.run(['git', 'config', '--bool', '--get', 'core.sparseCheckout'], cwd=path, capture_output=True, text=True)
    if sparse.stdout.strip() == 'true':
        why.append('a sparse checkout cannot be verified')
    return why[:6]


def load_allow(main_path, cli):
    """Default list + .playbook/copies.json of the main checkout + --regenerable; refuses over-broad patterns."""
    pats = list(DEFAULT_REGENERABLE)
    cfg = os.path.join(main_path, '.playbook', 'copies.json')
    if os.path.isfile(cfg):
        try:
            with open(cfg, encoding='utf-8') as f:
                extra = json.load(f).get('regenerable', [])
        except (OSError, ValueError, AttributeError) as e:
            raise GitError('cannot read %s: %s' % (cfg, e))
        if not isinstance(extra, list) or not all(isinstance(x, str) for x in extra):
            raise GitError('%s: "regenerable" must be a list of strings' % cfg)
        pats += extra
    pats += cli
    for x in pats:
        if not x.replace('*', '').replace('?', '').replace('/', '').strip():
            raise GitError('refused: the pattern %r is too broad' % x)
    return pats


def check_remote(path):
    """Fresh evidence that HEAD of the repository at `path` is in a branch on a remote now; raises GitError otherwise."""
    head = git(['rev-parse', 'HEAD'], path).strip()
    remotes = [r for r in git(['remote'], path).split('\n') if r]
    if not remotes:
        raise GitError('refused: no remote, so HEAD cannot be shown to be on it')
    tips = set()
    for r in remotes:
        tips.update(l.split('\t')[0] for l in git(['ls-remote', '--heads', r], path).split('\n') if l)
        git(['fetch', '--prune', '--quiet', r], path)
    contained = git(['for-each-ref', '--contains', head, '--format=%(objectname) %(refname)', 'refs/remotes'], path).split('\n')
    if not any(l and l.split(' ', 1)[0] in tips for l in contained):
        raise GitError('refused: HEAD %s is not shown to be in a branch on the remote now' % head[:12])
    return head


def remove_one(repo, target, event_cwd, cli_allow=()):
    """Remove one worktree after every check; raises GitError with the reason on any refusal."""
    top, rows = inspect(repo, cli_allow)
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
    for p in (os.getcwd(), os.environ.get('CLAUDE_PROJECT_DIR'), event_cwd):
        if p and holds(p, path):
            raise GitError('refused: it is, or holds, a working directory in use (%r)' % p)
    main = next(r['path'] for r in rows if r['main'])
    why = local_state(path, load_allow(main, list(cli_allow)))
    if why:
        raise GitError('refused: %s; keep it, or record and remove them first' % '; '.join(why))
    head = check_remote(path)
    name = re.sub(r'[^A-Za-z0-9._-]', '_', os.path.basename(path)).strip('._') or 'worktree'
    ref = 'refs/recovery/%s-%s' % (name, time.strftime('%Y%m%d'))
    if subprocess.run(['git', 'show-ref', '--verify', '--quiet', ref], cwd=main).returncode == 0:
        ref += '-' + head[:8]
    git(['update-ref', ref, head], main)
    git(['worktree', 'remove', path], main)
    return ref


def scratch_roots(args):
    return [p for p in args.scratch + os.environ.get('PLAYBOOK_SCRATCH', '').split(os.pathsep) if p]


def scratch_view(path, top):
    """(largest children as (size, path), node_modules folders as (size, path)) of a scratch folder."""
    kids = []
    try:
        with os.scandir(path) as it:
            kids = [(folder_stats(e.path)[0], e.path) for e in it]
    except OSError:
        pass
    nm = []
    for d, dirs, _ in os.walk(path):
        for x in list(dirs):
            if x == 'node_modules':
                dirs.remove(x)
                nm.append((folder_stats(os.path.join(d, x))[0], os.path.join(d, x)))
    return sorted(kids, reverse=True)[:top], sorted(nm, reverse=True)[:10]


def repos_inside(path):
    """Folders at or under `path` that hold a .git entry (dependency folders are not searched)."""
    found = []
    for d, dirs, files in os.walk(path):
        if '.git' in dirs or '.git' in files:
            found.append((d, '.git' in files))
        dirs[:] = [x for x in dirs if x not in ('node_modules', '.git')]
    return found


def process_in_use(path, skip_check):
    if skip_check:
        return
    lsof = shutil.which('lsof') or next((c for c in ('/usr/sbin/lsof', '/usr/bin/lsof') if os.access(c, os.X_OK)), None)
    if not lsof:
        raise GitError('refused: lsof is not available, so open files and working directories cannot be checked; '
                       'look yourself, then use --no-process-check')
    try:
        p = subprocess.run([lsof, '-w', '-Fpc', '+D', path], capture_output=True, text=True, timeout=120)
    except (OSError, subprocess.SubprocessError) as e:
        raise GitError('refused: lsof could not run: %s' % e)
    if p.stdout.strip():
        who = [l[1:] for l in p.stdout.split('\n') if l.startswith('c')][:3]
        raise GitError('refused: a process has files or its working directory inside it (%s)' % ', '.join(who))
    if p.returncode not in (0, 1) or p.stderr.strip():
        raise GitError('refused: lsof could not check it: %s' % p.stderr.strip()[:200])


def remove_scratch(roots, target, event_cwd, cli_allow, skip_proc):
    if not roots:
        raise GitError('refused: no scratch root is configured (--scratch or PLAYBOOK_SCRATCH)')
    if os.path.islink(target):
        raise GitError('refused: %r is a symlink' % target)
    path = real(target)
    if not os.path.isdir(path):
        raise GitError('refused: %r is not a folder' % target)
    root = next((real(r) for r in roots if path != real(r) and os.path.commonpath([real(r), path]) == real(r)), None)
    if root is None:
        raise GitError('refused: %r is not inside a scratch root (a link out of the root is not followed)' % target)
    for p in (os.getcwd(), os.environ.get('CLAUDE_PROJECT_DIR'), event_cwd):
        if p and holds(p, path):
            raise GitError('refused: it is, or holds, a working directory in use (%r)' % p)
    for d, is_link_file in repos_inside(path):
        if is_link_file:
            raise GitError('refused: %s is a linked worktree; remove it with --remove from its repository' % d)
        why = local_state(d, load_allow(d, list(cli_allow)))
        if why:
            raise GitError('refused: %s: %s' % (d, '; '.join(why)))
        check_remote(d)
    process_in_use(path, skip_proc)
    shutil.rmtree(path)


def main(argv=None):
    ap = argparse.ArgumentParser(description=__doc__.split('\n')[0])
    ap.add_argument('--repo', default=os.environ.get('CLAUDE_PROJECT_DIR') or os.getcwd())
    ap.add_argument('--scratch', action='append', default=[])
    ap.add_argument('--budget-gb', type=float, default=5.0)
    ap.add_argument('--remove', metavar='WORKTREE_PATH')
    ap.add_argument('--remove-scratch', metavar='PATH')
    ap.add_argument('--no-process-check', action='store_true', help='skip the lsof check (only if lsof is unavailable and you looked)')
    ap.add_argument('--regenerable', action='append', default=[], metavar='PATTERN', help='more ignored paths that may be lost with a worktree')
    ap.add_argument('--top', type=int, default=5, help='largest children to list per scratch folder')
    ap.add_argument('--event-cwd', help='the working directory a hook event reported; it is protected too')
    ap.add_argument('--hook', action='store_true', help='report only, always exit 0 (for hooks)')
    a = ap.parse_args(argv)
    if a.remove is not None and a.remove_scratch is not None:
        print('ERROR: remove one thing at a time')
        return 2
    if a.remove_scratch is not None:
        if a.hook:
            print('ERROR: --remove-scratch is deliberate and never runs from a hook')
            return 2
        try:
            remove_scratch(scratch_roots(a), a.remove_scratch, a.event_cwd, a.regenerable, a.no_process_check)
        except (GitError, OSError) as e:
            print('%s (nothing removed)' % e)
            return 2
        print('REMOVED %s' % a.remove_scratch)
        return 0
    if a.remove is not None:
        if a.hook:
            print('ERROR: --remove is deliberate and never runs from a hook')
            return 2
        try:
            ref = remove_one(a.repo, a.remove, a.event_cwd, a.regenerable)
        except (GitError, OSError) as e:
            print('%s (nothing removed)' % e)
            return 2
        print('REMOVED %s; recovery ref %s' % (a.remove, ref))
        return 0
    scratch = scratch_roots(a)
    try:
        top, rows = inspect(a.repo, a.regenerable)
    except GitError as e:
        print('ERROR: %s' % e)
        return 0 if a.hook else 2
    print('Pushed means in a remote-tracking branch as of the last fetch; --remove does a fresh check.')
    print('Worktrees (%d):' % len(rows))
    for r in rows:
        if r['main']:
            state = 'main checkout' + (', current' if r['current'] else '')
        else:
            state = ', '.join(x for x in (
                'current' if r['current'] else '', 'locked' if r['locked'] else '', 'missing' if r['missing'] else '',
                '' if r['pushed'] is None else ('pushed (as of last fetch)' if r['pushed'] else 'NOT PUSHED (as of last fetch)'),
                '' if r['clean'] is None else ('clean' if r['clean'] else 'LOCAL FILES OR CHANGES')) if x)
        print('  %8.1f MB  changed %s  %s  [%s]' % (r['size'] / 1e6, when(r['changed']), r['path'], state))
    total = sum(r['size'] for r in rows if not r['main'])
    print('Scratch folders:')
    for p in scratch:
        size = folder_stats(p)[0] if os.path.isdir(p) else 0
        total += size
        print('  %8.1f MB  %s%s' % (size / 1e6, p, '' if os.path.isdir(p) else '  [missing]'))
        if os.path.isdir(p):
            kids, nm = scratch_view(p, a.top)
            for s, c in kids:
                print('      %8.1f MB  %s' % (s / 1e6, c))
            for s, c in nm:
                print('      %8.1f MB  %s  [node_modules]' % (s / 1e6, c))
    print('Total outside the main worktree: %.2f GB, budget %.2f GB' % (total / GIB, a.budget_gb))
    code = 0
    if total > a.budget_gb * GIB:
        print('OVER BUDGET: stop making copies; at task close remove your own with --remove PATH (worktree) or --remove-scratch PATH (scratch).')
        code = 3
    return 0 if a.hook else code


if __name__ == '__main__':
    sys.exit(main())
