#!/usr/bin/env python3
"""Read-only housekeeping probe for the watchdog's schedule: copies nobody uses any more, and overdue recurring drills.

    housekeeping_probe.py --inventory /trusted/path/inventory.json

It reports names, ages and sizes; it never deletes, stops or changes anything. What cannot be read is printed as
NOT_CHECKED, never passed over in silence. Exit 0: clear. 1: something to look at. 2: the inventory is not usable.

Inventory (at least one of the two):
  {"copies": {"roots": ["/abs/folder of copies"], "projects": ["/abs/main/checkout", "https://host/team/app.git"],
              "max_age_hours": 24, "allow": ["/abs/copy to keep"]},
   "drills": [{"name": "restore", "log": "/abs/restore-drill.log", "period_days": 30, "margin_days": 3}],
   "time_limit_seconds": 60}
Only copies of the listed projects are judged: another project's copies on the same account are not yours to report.
A drill log has one line per run: 2030-01-31 | the object it ran on | PASS or FAIL. Over 1 MiB it is NOT_CHECKED: start a
new log that begins with the last run.
"""
import argparse
import datetime
import json
import math
import os
import re
import signal
import stat
import sys
import time


class TooLong(Exception):
    pass


class TooLarge(OSError):
    pass


LIMIT = 1 << 20


def read(path):
    """A plain file's whole text, or None when it is anything else. A FIFO or a device is never opened for reading.
    More than LIMIT bytes raises: the part that was not read may hold the last run."""
    fd = os.open(path, os.O_RDONLY | os.O_NONBLOCK | os.O_CLOEXEC)
    try:
        if not stat.S_ISREG(os.fstat(fd).st_mode):
            return None
        data = b''
        while len(data) <= LIMIT:
            more = os.read(fd, LIMIT + 1 - len(data))
            if not more:
                return data.decode('utf-8', 'replace')
            data += more
        raise TooLarge('over %d bytes' % LIMIT)
    finally:
        os.close(fd)


def project_of(folder):
    """What a copy says it belongs to: the main checkout of a worktree, or the remote of a full checkout."""
    git = os.path.join(folder, '.git')
    mode = os.lstat(git).st_mode
    if stat.S_ISREG(mode):
        found = re.match(r'gitdir: (.+)/\.git/worktrees/[^/\n]+\s*\Z', read(git) or '')
        # A relative pointer is relative to the worktree that holds it, never to where the probe runs.
        return os.path.realpath(os.path.join(folder, found.group(1))) if found else ''
    if stat.S_ISDIR(mode):
        found = re.search(r'^\[remote "origin"\]\n(?:[ \t].*\n)*?[ \t]+url = (.+)$', read(os.path.join(git, 'config')) or '', re.M)
        return found.group(1).strip() if found else ''
    return None


def newest_and_size(folder):
    newest, size = 0.0, 0

    def stop(error):
        raise error
    for where, _, names in os.walk(folder, onerror=stop):
        for path in [where] + [os.path.join(where, n) for n in names]:
            s = os.lstat(path)
            newest, size = max(newest, s.st_mtime), size + s.st_blocks * 512
    return newest, size


def copies(want, now=None):
    now, said = now or time.time(), []
    mine = {os.path.realpath(p) if os.path.isabs(p) else p for p in want['projects']}
    allow = {os.path.realpath(p) for p in want.get('allow', [])}
    for root in want['roots']:
        try:
            entries = sorted((e for e in os.scandir(root) if e.is_dir(follow_symlinks=False)), key=lambda e: e.name)
        except OSError as e:
            said.append('NOT_CHECKED: %s: %s' % (root, type(e).__name__))
            continue
        for entry in entries:
            if os.path.realpath(entry.path) in allow or not os.path.lexists(os.path.join(entry.path, '.git')):
                continue
            try:
                project = project_of(entry.path)
                if project is None:
                    said.append('NOT_CHECKED: %s: its .git is not a file or a folder' % entry.name)
                elif project in mine:
                    newest, size = newest_and_size(entry.path)
                    hours = (now - newest) / 3600
                    if hours > want.get('max_age_hours', 24):
                        said.append('copy untouched: %s: %.0f h, %.1f GB' % (entry.name, hours, size / 1e9))
            except OSError as e:
                said.append('NOT_CHECKED: %s: %s' % (entry.name, type(e).__name__))
    return said


def drills(wanted, today):
    said = []
    for d in wanted:
        name, period = d['name'], d['period_days']
        margin = d.get('margin_days', math.ceil(period / 10))
        try:
            text = read(d['log'])
        except FileNotFoundError:
            text = ''
        except OSError as e:
            said.append('NOT_CHECKED: drill %s: %s' % (name, type(e).__name__))
            continue
        if text is None:
            said.append('NOT_CHECKED: drill %s: its log is not a plain file' % name)
            continue
        lines = [line for line in text.splitlines() if line.strip()]
        runs = [run_of(line, today) for line in lines]
        passed = [day for day, result in filter(None, runs) if result == 'PASS']
        if not lines:
            said.append('drill overdue: %s: no run on record' % name)
        elif runs[-1] is None:
            said.append('NOT_CHECKED: drill %s: its last line is not "date | object | PASS or FAIL"' % name)
        elif runs[-1][1] == 'FAIL':
            said.append('drill failed: %s: last run %s' % (name, runs[-1][0]))
        elif (today - passed[-1]).days > period + margin:
            said.append('drill overdue: %s: last PASS %s, %d days ago, period %d' % (name, passed[-1], (today - passed[-1]).days, period))
    return said


def run_of(line, today):
    parts = [p.strip() for p in line.split('|')]
    try:
        day = datetime.datetime.strptime(parts[0], '%Y-%m-%d').date()
    except ValueError:
        return None
    return (day, parts[2]) if len(parts) == 3 and parts[1] and parts[2] in ('PASS', 'FAIL') and day <= today else None


def usable(data):
    """The inventory, or ValueError: a misspelt key must never look like a clear result."""
    def number(v):
        return type(v) in (int, float) and math.isfinite(v) and v > 0

    def need(ok, words):
        if not ok:
            raise ValueError(words)

    def keys(d, must, may):
        need(isinstance(d, dict) and set(must) <= set(d) <= set(must) | set(may), 'missing or unknown key; need %s' % ', '.join(must))

    def paths(v, some):
        need(isinstance(v, list) and (v or not some) and all(isinstance(p, str) and os.path.isabs(p) for p in v), 'absolute paths are needed')
    keys(data, [], ['copies', 'drills', 'time_limit_seconds'])
    need('copies' in data or 'drills' in data, 'name copies or drills')
    need(number(data.get('time_limit_seconds', 60)), 'time_limit_seconds must be above 0')
    if 'copies' in data:
        c = data['copies']
        keys(c, ['roots', 'projects'], ['max_age_hours', 'allow'])
        paths(c['roots'], True)
        paths(c.get('allow', []), False)
        need(isinstance(c['projects'], list) and c['projects'] and all(isinstance(p, str) and p for p in c['projects']), 'projects must be named')
        need(number(c.get('max_age_hours', 24)), 'max_age_hours must be above 0')
    need(isinstance(data.get('drills', []), list), 'drills must be a list')
    for d in data.get('drills', []):
        keys(d, ['name', 'log', 'period_days'], ['margin_days'])
        need(isinstance(d['name'], str) and d['name'].strip(), 'a drill needs a name')
        paths([d['log']], True)
        need(number(d['period_days']), 'period_days must be above 0')
        need('margin_days' not in d or d['margin_days'] == 0 or number(d['margin_days']), 'margin_days must not be negative')
    return data


def main():
    p = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    p.add_argument('--inventory', required=True)
    a = p.parse_args()
    try:
        data = usable(json.loads(read(a.inventory) or ''))
    except (OSError, ValueError) as e:
        print('housekeeping_probe: the inventory is not usable: %s' % e, file=sys.stderr)
        return 2

    said, looking = [], [True]

    def late(*_):
        if looking:                                     # an alarm that comes after the look has nothing left to end
            raise TooLong
    signal.signal(signal.SIGALRM, late)
    try:
        signal.setitimer(signal.ITIMER_REAL, max(data.get('time_limit_seconds', 60), 1e-6))
        said += drills(data.get('drills', []), datetime.datetime.now(datetime.timezone.utc).date())
        said += copies(data['copies']) if 'copies' in data else []
        looking.clear()
        signal.setitimer(signal.ITIMER_REAL, 0)
    except TooLong:
        said.append('NOT_CHECKED: the time limit ended the look; what is not named here was not judged')
    print('\n'.join(said) if said else 'HOUSEKEEPING_CLEAR')
    return 1 if said else 0


if __name__ == '__main__':
    sys.exit(main())
