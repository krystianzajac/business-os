#!/usr/bin/env python3
"""Local, read-only liveness probe. Run from independent cron/launchd/systemd.

Input is a trusted operator-maintained inventory of paths/PIDs, NOT authority
or proof of active work. A live PID alone can be wedged. The probe never kills
or starts processes; a supervisor must verify fencing before a restart. It
writes one thing: the free space it last saw, in the disk policy's state_file,
to notice fast growth. It deletes nothing.
"""
import argparse
import difflib
import json
import math
import os
import re
import shutil
import stat
import subprocess
import sys
import time
from pathlib import Path


def alive(pid):
    if type(pid) is not int or pid <= 0: return False
    try:
        os.kill(pid, 0)
        return True
    except PermissionError:
        return None
    except (ProcessLookupError, OverflowError):
        return False


GB = 1024 ** 3
# Provisional defaults, used for every limit the inventory does not name.
DISK_KEYS = ('path', 'min_free_mb', 'min_free_gb', 'min_free_share', 'max_growth_gb_per_hour', 'state_file', 'folders', 'swap_warn_gb', 'process_warn_gb')
# Names an inventory from before 6.11 may carry beside the old ones: close to a real key, and not a misspelling of it.
DISK_NOTES = ('warn_free_mb', 'max_free_mb', 'min_free', 'min_free_pct', 'min_free_percent', 'min_free_mb_note', 'min_free_bytes',
              'min_free_kb', 'min_free_tb', 'min_free_gib', 'min_free_mib', 'description')
DISK_DEFAULTS = {'min_free_gb': 70, 'min_free_share': 0.20, 'max_growth_gb_per_hour': 10}


def number(value):
    return type(value) in (int, float) and math.isfinite(value) and value >= 0


def tree_bytes(path, seconds=60):
    """Allocated bytes under a folder: links not followed, other disks not entered, hard links once."""
    end, total, seen, waiting = time.monotonic() + seconds, 0, set(), [path]
    device = os.lstat(path).st_dev
    if not stat.S_ISDIR(os.lstat(path).st_mode): raise OSError('not a folder')
    while waiting:
        try:
            with os.scandir(waiting.pop()) as items:
                for item in items:
                    if time.monotonic() > end: raise TimeoutError('too large to measure in time')
                    info = item.stat(follow_symlinks=False)
                    if info.st_dev != device or (info.st_nlink > 1 and not stat.S_ISDIR(info.st_mode) and info.st_ino in seen): continue
                    seen.add(info.st_ino)
                    total += info.st_blocks * 512
                    if stat.S_ISDIR(info.st_mode): waiting.append(item.path)
        except FileNotFoundError: continue
    return total


def growth(path, free, now, limit):
    """Alerts about free space lost since the earliest reading of the last hour. Keeps one small file."""
    alerts, raw = [], b''
    try:
        fd = os.open(path, os.O_RDONLY | os.O_NOFOLLOW | os.O_NONBLOCK)
        with open(fd, 'rb', buffering=0) as f:
            info = os.fstat(fd)
            if not stat.S_ISREG(info.st_mode) or info.st_uid != os.geteuid() or info.st_nlink != 1:
                return ['disk growth unknown: the state file is not a plain file of this account']
            raw = f.read(1 << 20)
    except FileNotFoundError:
        pass
    except OSError as exc:
        return [f'disk growth unknown: {exc}']
    try:
        readings = json.loads(raw.decode())['watchdog_disk'] if raw else []
        if not isinstance(readings, list) or not all(isinstance(r, list) and len(r) == 2 and all(number(v) for v in r) for r in readings): raise ValueError
    except (ValueError, KeyError, TypeError):
        if not raw.startswith(b'{"watchdog_disk": ['):
            return ['disk growth unknown: the state file is not one this probe wrote; it was left alone']
        readings = []
        alerts.append('disk growth unknown: the state file was damaged; watching starts again from now')
    recent = [r for r in readings if 0 <= now - r[0] <= 4500]
    if recent:
        since, then = recent[0]
        # Under an hour counts as an hour, so a short burst is compared with the hourly limit itself.
        rate = (then - free) / GB / max(1.0, (now - since) / 3600)
        if rate > limit: alerts.append(f'disk filling: {rate:.1f} GB per hour')
    elif readings:
        alerts.append('disk growth unknown: no reading in the last 75 minutes')
    beside = f'{path}.{os.getpid()}.new'
    try:
        fd = os.open(beside, os.O_WRONLY | os.O_CREAT | os.O_EXCL | os.O_NOFOLLOW, 0o600)
    except OSError as exc:
        return alerts + [f'disk growth unknown: the reading was not kept: {exc}']
    try:
        with os.fdopen(fd, 'w') as f:
            f.write(json.dumps({'watchdog_disk': [r for r in readings if 0 <= now - r[0] <= 7200][-500:] + [[now, free]]}))
        os.rename(beside, path)                         # whole or not at all
    except OSError as exc:
        os.unlink(beside)
        alerts.append(f'disk growth unknown: the reading was not kept: {exc}')
    return alerts


def swap_used(text, mac):
    """Bytes of swap in use, from `sysctl -n vm.swapusage` (macOS) or /proc/meminfo (Linux) text."""
    if mac:
        m = re.search(r'total = (-?[\d.]+)([KMGT])\s+used = (-?[\d.]+)([KMGT])\s+free = (-?[\d.]+)([KMGT])', text)
        total, used, free = (float(m.group(i)) * 1024 ** ('KMGT'.index(m.group(i + 1)) + 1) for i in (1, 3, 5))
        if not 0 <= free <= total or abs(used + free - total) > max(total / 100, 1024 ** 2):   # the three figures are rounded
            raise ValueError(f'impossible swap figures: {used} used and {free} free of {total}')
    else:
        kb = {k: int(v) * 1024 for k, v in re.findall(r'^(SwapTotal|SwapFree):\s+(\d+) kB', text, re.M)}
        total, used = kb['SwapTotal'], kb['SwapTotal'] - kb['SwapFree']
    if not 0 <= used <= total: raise ValueError(f'impossible swap figures: {used} used of {total}')   # e.g. free above total
    return used


def read_swap():
    """read_swap and read_processes are the only places that ask the system; a test replaces them."""
    mac = sys.platform == 'darwin'
    if mac: text = subprocess.run(['/usr/sbin/sysctl', '-n', 'vm.swapusage'], capture_output=True, text=True, timeout=10, check=True).stdout
    else: text = Path('/proc/meminfo').read_text()
    return swap_used(text, mac)


def read_processes():
    """(bytes in memory, pid, command name) per process, from ps: names only, never arguments."""
    out = subprocess.run(['/bin/ps', '-axo', 'rss=,pid=,comm='], capture_output=True, text=True, timeout=20, check=True).stdout
    return [(int(r) * 1024, int(p), os.path.basename(c)) for r, p, c in (line.split(None, 2) for line in out.splitlines())]


def read_ram():
    return os.sysconf('SC_PHYS_PAGES') * os.sysconf('SC_PAGE_SIZE')


def sane(rows, ram):
    """A process list with nothing in it, or a figure that cannot be true, is not a reading."""
    if not rows: raise ValueError('the process list is empty')
    if any(r < 0 or p < 1 or r > ram for r, p, _ in rows): raise ValueError('the process list holds an impossible figure')
    return rows


def memory_alerts(disk, notes):
    """Only when the policy names swap_warn_gb or process_warn_gb. A reading that cannot be taken is 'not checked', never fine."""
    swap_limit, proc_limit = disk.get('swap_warn_gb'), disk.get('process_warn_gb')
    if not all(v is None or number(v) for v in (swap_limit, proc_limit)): raise ValueError('invalid swap or process limit')
    if swap_limit is None and proc_limit is None: return []
    alerts = []
    try: used = read_swap()
    except (OSError, ValueError, KeyError, AttributeError, subprocess.SubprocessError) as exc: alerts.append(f'swap not checked: {exc!r}')
    else:
        notes.append(f'swap in use: {used / GB:.1f} GB')
        if swap_limit is not None and used > swap_limit * GB: alerts.append(f'swap high: {used / GB:.1f} GB in use, over {swap_limit} GB (this warns before the disk floor is reached)')
    try: top = sorted(sane(read_processes(), read_ram()), reverse=True)[:5]
    except (OSError, ValueError, subprocess.SubprocessError) as exc: alerts.append(f'processes not checked: {exc!r}')
    else:
        notes.append('largest processes: ' + '; '.join(f'{c} (pid {p}): {r / GB:.1f} GB' for r, p, c in top))
        alerts += [f'process above {proc_limit} GB: {c} (pid {p}): {r / GB:.1f} GB' for r, p, c in top if proc_limit is not None and r > proc_limit * GB]
    return alerts


def disk_alerts(disk, now, notes=None):
    if not isinstance(disk,dict) or not isinstance(disk.get('path'),str):
        raise ValueError('invalid disk policy')
    if 'min_free_mb' in disk and (type(disk['min_free_mb']) is not int or disk['min_free_mb'] < 0):
        raise ValueError('invalid disk policy')
    # Keys of one's own go on in an inventory from before 6.11; a misspelt one never does, nor any in a newer one.
    for key in set(disk) - set(DISK_KEYS):
        close = difflib.get_close_matches(key, DISK_KEYS, 1, 0.75)
        if 'min_free_mb' not in disk or (close and key not in DISK_NOTES):
            raise ValueError(f'unknown key {key!r} in the disk policy' + (f'; did you mean {close[0]!r}?' if close else ''))
    limit = {k: disk.get(k, v) for k, v in DISK_DEFAULTS.items()}
    if not all(number(v) for v in limit.values()) or limit['min_free_share'] >= 1:
        raise ValueError('invalid disk policy')
    if 'min_free_gb' in disk or 'min_free_share' in disk:
        limit.update({k: disk.get(k, 0) for k in ('min_free_gb', 'min_free_share')})
    if 'min_free_mb' in disk:      # an inventory from before 6.11 keeps the limit it states, unless it names the new ones
        limit['min_free_gb'] = max(disk['min_free_mb'] / 1024, disk.get('min_free_gb', 0))
        limit['min_free_share'] = disk.get('min_free_share', 0)
    state, folders = disk.get('state_file'), disk.get('folders', [])
    if state is not None and (not isinstance(state, str) or not os.path.isabs(state)): raise ValueError('invalid disk state_file')
    if not isinstance(folders, list): raise ValueError('invalid disk folders')
    for v in folders:
        if not isinstance(v,dict) or set(v) != {'path','max_gb'} or not isinstance(v['path'],str) or not os.path.isabs(v['path']) or not number(v['max_gb']):
            raise ValueError('invalid disk folder')
    alerts=memory_alerts(disk, [] if notes is None else notes)
    try:
        space=shutil.disk_usage(disk['path'])
    except OSError as exc:
        return alerts + [f'disk unreadable: {exc}']
    named = set(disk) & {'min_free_gb', 'min_free_share', 'min_free_mb'}
    pick = max if named else min   # named limits: the stricter; the defaults: a share of the disk, up to a number of GB
    low = space.free < pick(limit['min_free_gb'] * GB, limit['min_free_share'] * space.total)
    if low:
        alerts.append(f'disk low: {space.free / GB:.1f} GB free')
    sizes = []
    if state: alerts += growth(state, space.free, now, limit['max_growth_gb_per_hour'])
    elif 'min_free_mb' not in disk: alerts.append('disk growth not watched: name a state_file')
    for v in folders:
        try:
            size = tree_bytes(v['path'])
        except FileNotFoundError: continue
        except OSError as exc: alerts.append(f'folder size unknown: {v["path"]}: {exc}')
        else:
            sizes.append((size, v['path']))
            if size > v['max_gb'] * GB: alerts.append(f'folder too large: {v["path"]}: {size / GB:.1f} GB')
    if low and sizes:   # attribution: when space is low, say where it is, even if each folder is under its own limit
        alerts.append('largest monitored folders: ' + '; '.join(f'{p}: {s / GB:.1f} GB' for s, p in sorted(sizes, reverse=True)[:5]))
    return alerts


def probe(data, now=None):
    now = time.time() if now is None else now
    if not isinstance(data, dict) or data.get('schema_version') != 1:
        raise ValueError('invalid watchdog inventory')
    if not isinstance(data.get('agents'), list) or not isinstance(data.get('watchers'), list) or not isinstance(data.get('locks'), list):
        raise ValueError('agents, watchers, locks must be arrays')
    alerts, notes = [], []
    if not data['agents']: alerts.append('No registered agents: liveness unverified')
    for key in ('agents','watchers'):
        for v in data[key]:
            if not isinstance(v,dict) or not isinstance(v.get('name'),str) or not v['name'] or type(v.get('pid')) is not int:
                raise ValueError(f'invalid {key} entry')
            result=alive(v['pid'])
            if result is False: alerts.append(f'{key}: {v["name"]}: process missing')
            if result is None: alerts.append(f'{key}: {v["name"]}: process inaccessible')
            if key=='agents':
                transcript=v.get('transcript')
                threshold=v.get('max_idle_seconds')
                if not isinstance(transcript,str) or not transcript or type(threshold) is not int or threshold < 1:
                    raise ValueError('invalid transcript / max_idle_seconds')
                p=Path(transcript)
                if not p.is_file(): alerts.append(f'agents: {v["name"]}: transcript unavailable')
                elif now-p.stat().st_mtime > threshold: alerts.append(f'agents: {v["name"]}: transcript stale')
    for v in data['locks']:
        if not isinstance(v,dict) or not isinstance(v.get('path'),str) or type(v.get('max_age_seconds')) is not int or v['max_age_seconds'] < 1:
            raise ValueError('invalid lock entry')
        p=Path(v['path'])
        if p.exists() and now-p.stat().st_mtime > v['max_age_seconds']:
            alerts.append(f'lock stale: {p.name}')
    if data.get('disk') is not None: alerts += disk_alerts(data['disk'], now, notes)
    return {'status':'WATCHDOG_ALERT' if alerts else 'WATCHDOG_CLEAR_LOCAL',
            'alerts':alerts, 'notes':notes, 'limits':['local OS evidence only','no restart or release authorisation','PID may be reused','transcript activity is not proof of useful progress']}


def main():
    parser=argparse.ArgumentParser()
    parser.add_argument('--inventory', required=True)
    a=parser.parse_args()
    try:
        data=json.loads(Path(a.inventory).read_text())
        result=probe(data)
        print(json.dumps(result,indent=2))
        return 1 if result['alerts'] else 0
    except Exception as exc:
        print(json.dumps({'status':'WATCHDOG_UNKNOWN','error':str(exc)}))
        return 2

if __name__=='__main__':sys.exit(main())
