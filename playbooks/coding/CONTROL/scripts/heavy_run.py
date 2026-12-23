#!/usr/bin/env python3
"""Run one heavy job at a time for this account, in order of arrival, in one private temporary folder.

    heavy_run.py [--floor-gb N] [--ceiling-gb N] [--max-minutes N] [--wait-minutes N]
                 [--priority normal|low] [--max-hold-minutes N] -- COMMAND ...
    heavy_run.py --hold | --stop --who NAME --why TEXT     nothing new starts; --stop also ends the running job
    heavy_run.py --release | --accept RUNID --who NAME | --reconcile RUNID --who NAME

Every project of the account shares one queue: ~/.playbook-heavy, never a folder per project. Jobs start in the
order they arrived; a later one never overtakes an earlier one of its class. A job starts only above the free-memory floor
(memory_share in limits.json); a reading that cannot be taken refuses. Waiting names the holder
(PLAYBOOK_HEAVY_PROJECT, or the folder it was started in, and its process). A holder is stopped by its own runner at
--max-minutes; a dead one gives up its place at once. A signal while waiting ends only the wait. One --wait-minutes
covers the whole wait; a --wait-minutes above the account's limit (120 unless limits.json says otherwise) is capped, and the runner says so.
--priority low is for work that can wait: a waiting normal job (the default) goes ahead of every waiting low one, whatever
their arrival; within a class the order of arrival holds. Let waiting jobs finish and replace this script in every project
of the account before anyone uses --priority low. A job that is already running is never stopped for a newer one.
--max-hold-minutes N is an optional time limit on holding the lane, from the start of the job: at it the runner ends its
own child's group (terminate, kill after one second), gives the lane back and exits 77. --max-minutes stays the account's
limit (exit 75); the earlier of the two deadlines ends the job, and a tie goes to the account limit.
Low tickets are kept in queue-low/, which an older runner never lists: a low job waits until the normal queue has no live
ticket and no earlier low ticket is alive, and takes the lane lock in the same step. Without --priority and
--max-hold-minutes, scheduling, limits and exit codes are unchanged; a capped --wait-minutes now prints a notice.
It deletes one thing: its own folder, in the system temporary area and never in the home folder, at the end of its own live run. It signals one thing: the group of
the child it started and has not reaped. A run without a recorded end is closed, folder kept, only when no process
of it is alive (its child by number and start time, and its group); a live or unknown one refuses every later start.
--accept closes it if it has ended; if not, the next start waits for that end instead of refusing.
A record that a v6.11 --accept closed ("accepted, outcome unknown") names no process, so its end cannot be proven:
it refuses every start until a person who looked gives --reconcile RUNID --who NAME, stating that its job has ended.
The one-minute load average is recorded when a hold starts and, once its job's group has ended, when it ends; an
end more than one load per core above the start is reported as LOAD ROSE: a signal to look, not proof of a source.
It is best effort and never changes the exit code.
The limits are separate, and a ceiling (10 GB unless set) is not a total: all retained folders together at a
start; the live folder; the tool cache while a job runs; and 1 GiB for the cache at a start. They are weighed,
not reserved, so together they can hold three ceilings and more. What the job locked stays and is named.
A check that cannot be completed is unknown, and unknown never passes for no. At the end of a job the process list that
shows whether its group ended can answer slowly when a machine is busy: while none has answered it may take 15 seconds; a
group seen alive then gets 2 more seconds to end; an incomplete, failed or unanswered list stays unknown. The time this
check gives to its waits and sleeps is at most 2 + 15 + 2 = 19 seconds, counted from the end of the signals sent to the job (a
second more before it, when it stops the job). It is a budget, not a guarantee: a stalled machine can take longer. A list that
has not answered by then stays unknown; a complete answer is used, even when it is handled after the budget. Hold and stop keep working meanwhile. A signal that arrives before the runner decides its exit code, just
before it writes the final record, is kept: the clean-up is finished and, when the group has ended and nothing is left over, the
runner exits with 128 plus the signal number, unless the job's own code is 74, 75, 76 or 77, which is then kept. A later signal
does not change the code. When the group is unknown or something is left over, a job's own failure code is kept: 74 and 76
replace only a 0, so look at the message and the open record too. An unknown group always keeps its record
open and its folder. Not in scope: an adversary of
the same account, another account, anything written outside TMPDIR, a process that leaves the job's group.
Exit: the job's own code; 128+n for a signal; 2 usage; 74 the job ended with 0 but left something; 75 refused, busy or
stopped by a limit; 76 unknown, where the job's own code was 0 or is not known; 77 stopped at its own --max-hold-minutes.
"""
import argparse
import fcntl
import json
import math
import os
import pwd
import re
import select
import signal
import stat
import subprocess
import sys
import time

# Provisional. limits.json in the store can set others; arguments only tighten.
LIMITS = {'floor_gb': 60.0, 'floor_share': 0.15, 'ceiling_gb': 10.0, 'max_minutes': 120.0, 'wait_minutes': 120.0,
          'memory_share': 0.10}
GB, CACHE_GB, LEFT, REFUSED, UNKNOWN, HELD = 1024 ** 3, 1.0, 74, 75, 76, 77
# Names no job: what it waited for can have changed since the last look. The progress lines above it carry the detail.
EXPIRED = 'BUSY: the wait expired before the turn of this job; the lines above say what it was waiting for'
DIR = os.O_RDONLY | os.O_DIRECTORY | os.O_NOFOLLOW
DEPTH = 100
NAME = re.compile(r'(run-[0-9a-f]{16})(\.json)?\Z')
TICKET = re.compile(r'[0-9]{20}\Z')
LEGACY = 'accepted, outcome unknown'                  # what a v6.11 --accept wrote: closed, with no process to check
ONCE_LOOK = 1.0                                         # seconds for all the looks of one immediate attempt (--wait-minutes 0)
SEEN_ALIVE = 2                                          # seconds a group seen alive is given to end, after it is seen
LISTING = 15                                            # seconds one process list may take to answer, while none has
GRACE = 120                                             # seconds past a holder's own time limit before it is called overdue
SIGNALS = (signal.SIGINT, signal.SIGTERM, signal.SIGHUP)
LOAD_MARGIN = float(os.cpu_count() or 1)                # end load more than this above the start is reported
KINDS = {'darwin': ('apfs', 'hfs'), 'linux': ('ext2/ext3', 'xfs', 'tmpfs', 'btrfs')}


class End(Exception):
    """Carries an exit code and one line for the person."""
    def __init__(self, code, text):
        super().__init__(text)
        self.code = code


def say(text):
    print('heavy_run: ' + ''.join(c if c.isprintable() else ' ' for c in text)[:1500], file=sys.stderr, flush=True)


def output(*command, seconds=30):
    try:
        return subprocess.run(command, stdout=subprocess.PIPE, stderr=subprocess.DEVNULL, stdin=subprocess.DEVNULL,
                              env={'LC_ALL': 'C'}, timeout=seconds, check=True).stdout.decode()
    except (OSError, ValueError, subprocess.SubprocessError):
        return ''


# ---- inspections: 'yes', 'no' or 'unknown', with a reason ------------------------------
def load():
    """The one-minute load average, or None when it cannot be read."""
    try:
        value = os.getloadavg()[0]
    except (OSError, AttributeError):
        return None
    return value if math.isfinite(value) and value >= 0 else None        # compared unrounded, rounded only for display


def say_best_effort(text):
    """A diagnostic that can never change the exit code: if stderr is gone, what it could not take goes to /dev/null,
    so the flush at interpreter exit cannot fail either."""
    try:
        say(text)
    except (OSError, ValueError):
        try:
            fd = os.open(os.devnull, os.O_WRONLY)
            os.dup2(fd, sys.stderr.fileno())
            os.close(fd)
        except (OSError, ValueError):
            pass


def load_rose(start, end):
    """(state, words): 'yes' the end is more than LOAD_MARGIN above the start, 'no', or 'unknown'."""
    if start is None or end is None:
        return 'unknown', 'LOAD UNKNOWN: the load average at the start or the end of this hold could not be read'
    if end - start > LOAD_MARGIN:
        return 'yes', ('LOAD ROSE: load average %.2f at the start of this hold, %.2f at its end, more than %.0f above. '
                       'Load from outside the queue (a CPU burner, a stress loop, a parallel suite) may have spoiled '
                       'this result; find it before you trust or retry the run' % (start, end, LOAD_MARGIN))
    return 'no', ''


def volume_is_supported(path):
    """By the kind of file system only; whether the disk is internal is not known and not claimed."""
    try:
        if sys.platform == 'darwin':
            device = output('/bin/df', '-P', path).splitlines()[1].split()[0]
            rows = [r for r in output('/sbin/mount').splitlines() if r.startswith(device + ' on ')]
            words = rows[0].rsplit('(', 1)[1].rstrip(')').split(', ')
            kind, good = words[0], words[0] in KINDS['darwin'] and 'local' in words and device.startswith('/dev/')
        else:
            kind = output('/usr/bin/stat', '-f', '-c', '%T', path).strip()
            good = kind in KINDS['linux']
    except IndexError:
        kind, good = '', False
    if good:
        return 'yes', ''
    return ('no', 'file system %s is not supported (APFS, HFS+; ext, xfs, tmpfs, btrfs)' % kind) if kind else ('unknown', 'the file system cannot be identified')


def home():
    return os.path.realpath(pwd.getpwuid(os.geteuid()).pw_dir)


def system_temp():
    """macOS gives each account a private one. On Linux /var/tmp, the one meant for large files: /tmp is often memory."""
    return output('/usr/bin/getconf', 'DARWIN_USER_TEMP_DIR').strip() if sys.platform == 'darwin' else '/var/tmp'


def temp_area():
    """Where the jobs' folders go: never in the home folder, whose settings and instruction files a job would otherwise
    have above it. Never from the environment. Private to this account, or shared so that nobody else can take a folder."""
    given = system_temp()
    if not os.path.isabs(given):
        raise End(UNKNOWN, 'the system temporary area is not known; not starting')
    area = os.path.realpath(given)
    try:
        info = os.stat(area)
    except OSError as exc:
        raise End(UNKNOWN, 'the system temporary area %s cannot be used: %s; not starting' % (area, exc.strerror))
    if not (info.st_uid == os.geteuid() and not info.st_mode & 0o077 or info.st_uid == 0 and info.st_mode & stat.S_ISVTX):
        raise End(REFUSED, 'the system temporary area %s is not safe from other accounts; not starting' % area)
    if os.path.commonpath([area, home()]) == home():
        raise End(REFUSED, 'the system temporary area %s is in the home folder; not starting' % area)
    return area


def space_is_low(fd, floor):
    cap, share, extra = floor
    try:
        v = os.fstatvfs(fd)
        free, total = v.f_bavail * v.f_frsize, v.f_blocks * v.f_frsize
    except OSError:
        return 'unknown', 'free space is unreadable'
    need = max(min(cap * GB, share * total), extra * GB)
    if not total:
        return 'unknown', 'the size of the disk is unreadable'
    return ('yes', 'under the floor: %.1f GB free, %.1f GB needed' % (free / GB, need / GB)) if free < need else ('no', '')


def free_memory():
    """The share of memory the host itself calls free (macOS) or available (Linux), or None when it cannot be read."""
    if sys.platform == 'darwin':
        found = re.search(r'^System-wide memory free percentage: ([0-9]{1,3})%$', output('/usr/bin/memory_pressure', '-Q', seconds=10), re.M)
        share = int(found.group(1)) / 100 if found else None
    else:
        try:
            with open('/proc/meminfo') as f:
                rows = dict(row.split(':', 1) for row in f.read().splitlines() if ':' in row)
            share = int(rows['MemAvailable'].split()[0]) / int(rows['MemTotal'].split()[0])
        except (OSError, KeyError, IndexError, ValueError, ZeroDivisionError):
            share = None
    return share if share is not None and 0 <= share <= 1 else None


def memory_is_low(floor):
    share = free_memory()
    if share is None:
        return 'unknown', 'free memory is unreadable'
    return ('yes', 'under the memory floor: %.0f%% free, %.0f%% needed' % (share * 100, floor * 100)) if share < floor else ('no', '')


def size(fd, limit=float('inf'), check=lambda: None, seen_in=None):
    """(state, bytes): 'yes' over the limit, 'no' not, 'unknown' not all of it could be read. Hard links count once.
    seen_in collects what made it unknown."""
    total, seen, count, state, device = 0, set(), 0, 'no', os.fstat(fd).st_dev
    why = [] if seen_in is None else seen_in

    def walk(at, depth):
        nonlocal total, count, state
        for item in os.listdir(at):
            count += 1
            if count % 1000 == 0:
                check()
            try:
                info = os.stat(item, dir_fd=at, follow_symlinks=False)
                folder = stat.S_ISDIR(info.st_mode)
                if info.st_dev != device or (folder and depth >= DEPTH):
                    state = 'unknown'
                    why.append('another disk is mounted at %r' % item if info.st_dev != device else 'nested over %d deep' % DEPTH)
                    continue
                if not folder and info.st_nlink > 1:
                    if info.st_ino in seen:
                        continue
                    seen.add(info.st_ino)
                total += info.st_blocks * 512
                if total > limit:
                    return
                if folder:
                    sub = os.open(item, DIR, dir_fd=at)
                    try:
                        walk(sub, depth + 1)
                    finally:
                        os.close(sub)
            except FileNotFoundError:
                continue                                # gone meanwhile: the job is running
            except OSError:
                state = 'unknown'
                why.append('%r is locked or unreadable' % item)
    try:
        walk(fd, 0)
    except FileNotFoundError:
        pass                                            # the job removed its own folder
    except OSError:
        state = 'unknown'
    return ('yes' if total > limit else state), total


def mount_of(fd):
    """What the descriptor's folder is mounted as, or None when unknown. A bind mount has the same device."""
    if sys.platform == 'darwin':
        return os.fstat(fd).st_dev
    try:
        with open('/proc/self/fdinfo/%d' % fd) as f:
            return [r.split()[1] for r in f if r.startswith('mnt_id:')][0]
    except (OSError, IndexError):
        return None


# ---- the store: lock, gate, cache/, hold, limits.json, last and run-ID.json, which says where run-ID/ is --------
class Store:
    def __init__(self, path):
        self.path = path
        try:
            os.mkdir(path, 0o700)
        except FileExistsError:
            pass
        self.fd = os.open(path, DIR)
        info = os.fstat(self.fd)
        if info.st_uid != os.geteuid() or info.st_mode & 0o077:
            raise End(REFUSED, '%s is not private to this account' % path)
        self.lock, self.gate = self.file('lock'), self.file('gate')

    def file(self, name):
        flags = os.O_RDWR | os.O_NOFOLLOW | os.O_NONBLOCK
        try:                                            # macOS fails at random when several create it without O_EXCL
            fd = os.open(name, flags | os.O_CREAT | os.O_EXCL, 0o600, dir_fd=self.fd)
        except FileExistsError:
            fd = os.open(name, flags, dir_fd=self.fd)
        self.private(fd, name)
        return fd

    def private(self, fd, name):
        info = os.fstat(fd)
        if not stat.S_ISREG(info.st_mode) or info.st_uid != os.geteuid() or info.st_mode & 0o022 or info.st_nlink != 1:
            raise End(UNKNOWN, '%s in the store is not a private plain file' % name)

    def take(self, fd, seconds, each=lambda: None):
        """One attempt at once, also with no time; after that a retry only while time is left, never after the end."""
        end = time.monotonic() + seconds
        while True:
            try:
                fcntl.flock(fd, fcntl.LOCK_EX | fcntl.LOCK_NB)
                return True
            except BlockingIOError:
                each()
                left = end - time.monotonic()
                if left <= 0:
                    return False
                time.sleep(min(0.1, left))
                if time.monotonic() >= end:
                    return False

    # ---- the queue: queue/NNNN, one ticket per waiting or running job, locked by it for as long as it lives
    def private_dir(self, name):
        try:
            os.mkdir(name, 0o700, dir_fd=self.fd)
        except FileExistsError:
            pass
        fd = os.open(name, DIR, dir_fd=self.fd)
        info = os.fstat(fd)
        if info.st_uid != os.geteuid() or info.st_mode & 0o077:
            raise End(REFUSED, 'the queue in the store is not private to this account')
        return fd

    def enqueue(self, deadline=None, low=False):
        """A ticket one higher than every ticket there. Locked before it gets its name, so no live ticket ever looks dead.
        A low ticket is in its own folder, queue-low/, which an older runner never lists: it cannot wait for it."""
        self.low = low
        self.normal = self.private_dir('queue')
        self.queue = self.private_dir('queue-low') if low else self.normal
        self.counter = self.file('queue.lock')
        if not self.take(self.counter, left_of(deadline)):
            raise End(REFUSED, 'BUSY: the queue stayed locked until the wait limit; not starting')
        try:
            self.sweep_drafts()
            names = [n for n in os.listdir(self.queue) if TICKET.match(n)]
            draft = '.new-' + os.urandom(8).hex()
            fd = os.open(draft, os.O_RDWR | os.O_CREAT | os.O_EXCL | os.O_NOFOLLOW, 0o600, dir_fd=self.queue)
            fcntl.flock(fd, fcntl.LOCK_EX | fcntl.LOCK_NB)
            self.ticket = '%020d' % (max(map(int, names), default=0) + 1)
            os.rename(draft, self.ticket, src_dir_fd=self.queue, dst_dir_fd=self.queue)
            self.ticket_fd = fd
        finally:
            fcntl.flock(self.counter, fcntl.LOCK_UN)
        return self.ticket

    def sweep_drafts(self):
        """Drafts are made and renamed under the queue lock, which the caller holds: one nobody has locked
        belonged to a process that died before renaming it, and goes."""
        for name in os.listdir(self.queue):
            if not name.startswith('.new-'):
                continue
            try:
                fd = os.open(name, os.O_RDONLY | os.O_NOFOLLOW | os.O_NONBLOCK, dir_fd=self.queue)
            except OSError:
                continue
            try:
                fcntl.flock(fd, fcntl.LOCK_SH | fcntl.LOCK_NB)
                os.unlink(name, dir_fd=self.queue)
            except (BlockingIOError, FileNotFoundError):
                pass
            finally:
                os.close(fd)

    def ahead(self, deadline=None):
        """The live tickets before this one, or None when the queue stayed locked until the deadline.
        A ticket nobody holds belonged to a process that died: it goes."""
        if not self.take(self.counter, left_of(deadline)):  # held for a listing only; numbers are never given out twice
            return None
        try:
            return self.live_tickets(self.queue, self.ticket)
        finally:
            fcntl.flock(self.counter, fcntl.LOCK_UN)

    def live_tickets(self, folder, before=None):
        """The live tickets in a folder (only those before `before`, when given); the dead ones go. The caller holds the
        queue lock. Never blocks: a ticket is probed with a non-blocking shared lock."""
        live = []
        for name in sorted(n for n in os.listdir(folder) if TICKET.match(n) and (before is None or n < before)):
            try:
                fd = os.open(name, os.O_RDONLY | os.O_NOFOLLOW | os.O_NONBLOCK, dir_fd=folder)
            except FileNotFoundError:
                continue
            try:
                fcntl.flock(fd, fcntl.LOCK_SH | fcntl.LOCK_NB)
                os.unlink(name, dir_fd=folder)
            except BlockingIOError:
                live.append(name)
            except FileNotFoundError:
                pass
            finally:
                os.close(fd)
        return live

    def my_turn(self, deadline):
        """Normal: every earlier ticket is gone, then the lane lock, as before. Low: the whole choice and the taking of
        the lane lock happen under the queue lock, so no normal ticket can be registered between them. The queue lock is
        held only for non-blocking steps (probes with LOCK_NB, and the lane lock with no wait), and nothing that holds
        the lane lock ever waits for the queue lock, so no two processes can wait for each other."""
        if not getattr(self, 'low', False):
            return self.ahead(deadline) == [] and self.take(self.lock, 0)
        self.words = None
        if not self.take(self.counter, left_of(deadline)):
            return False
        try:
            normal, earlier = self.live_tickets(self.normal), self.live_tickets(self.queue, self.ticket)
            if not (normal or earlier) and self.take(self.lock, 0):
                return True
            try:
                record = self.read('holder') or {}
            except End:
                record = {}
            held = (record.get('ticket'), bool(record.get('low')))
            queued = ([(n, False) for n in normal] + [(n, True) for n in earlier])
            queued = [t for t in queued if t != held]       # the running job's own ticket is not a wait in the queue
            if queued:
                self.words = ('waiting in the queue behind %d normal and %d earlier low job(s); a normal job always goes first, '
                              'so this low job can be overtaken until its wait limit' % (
                                  sum(1 for t in queued if not t[1]), sum(1 for t in queued if t[1])))
            else:
                self.words = 'no job is queued ahead of this one; waiting for the running job, %s' % self.holder()
            return False
        finally:
            fcntl.flock(self.counter, fcntl.LOCK_UN)

    def leave(self):
        if getattr(self, 'ticket_fd', None) is not None:
            try:
                os.unlink(self.ticket, dir_fd=self.queue)
            except FileNotFoundError:
                pass
            os.close(self.ticket_fd)
            self.ticket_fd = None

    def wait_turn(self, deadline, each, once=False):
        """True once every earlier ticket is gone and this one holds the lock, by the deadline; False after it.
        once: no time to wait, one immediate look. A turn that comes after the deadline is given back and refused."""
        said = None
        while True:
            each()
            if self.my_turn(deadline):
                if once or time.monotonic() <= deadline:
                    return True
                fcntl.flock(self.lock, fcntl.LOCK_UN)   # the turn came too late: its time was spent
                return False
            words = getattr(self, 'words', None) if getattr(self, 'low', False) else None
            words = words or 'waiting for the running job, %s' % self.holder()
            if words != said:
                say(words)
                said = words
            if once or time.monotonic() >= deadline:
                return False
            time.sleep(min(0.1, left_of(deadline)))

    def unhold(self):
        """Removes the holder record if it names this process."""
        try:
            if (self.read('holder') or {}).get('pid') == os.getpid():
                os.unlink('holder', dir_fd=self.fd)
        except (End, OSError):
            pass

    def holder(self):
        """Who holds the lane, in words: its project and process, and whether it is past its own time limit. Only words:
        nothing is signalled or judged on what this file says; a dead holder's lock and ticket are freed by the system."""
        try:
            h = self.read('holder') or {}
        except End:
            h = {}
        if not h:
            return 'holder not known'
        words = 'held by project %s, process %s, since %s' % (str(h.get('project'))[:80], h.get('pid'), str(h.get('since'))[:25])
        limit = h.get('max_minutes')
        if type(h.get('started')) in (int, float) and type(limit) in (int, float) and time.time() > h['started'] + limit * 60 + GRACE:
            words += '. OVERDUE: past its own time limit of %s minutes; its runner should have stopped it. Look at it' % limit
        return words

    def read(self, name):
        """The JSON object, None when there is none. Anything else is unknown."""
        try:
            fd = os.open(name, os.O_RDONLY | os.O_NOFOLLOW | os.O_NONBLOCK, dir_fd=self.fd)
        except FileNotFoundError:
            return None
        try:
            self.private(fd, name)
            value = json.loads(os.read(fd, 1 << 16).decode())
        except ValueError:
            value = None
        finally:
            os.close(fd)
        if not isinstance(value, dict):
            raise End(UNKNOWN, '%s in the store is unreadable; look at it by hand' % name)
        return value

    def write(self, name, value):
        fd = os.open(name + '.new', os.O_WRONLY | os.O_CREAT | os.O_TRUNC | os.O_NOFOLLOW, 0o600, dir_fd=self.fd)
        with os.fdopen(fd, 'w') as f:
            json.dump(value, f)
        os.rename(name + '.new', name, src_dir_fd=self.fd, dst_dir_fd=self.fd)

    def refuse_if_held(self):
        h = self.read('hold')
        if h is not None:
            raise End(REFUSED, 'ON HOLD since %s by %s: %s. Do not retry; wait for the release.' % tuple(str(h.get(k))[:150] for k in ('when', 'who', 'why')))

    def limits(self):
        own = self.read('limits.json') or {}
        if set(own) - set(LIMITS) or not all(type(v) in (int, float) and math.isfinite(v) and v >= 0 for v in own.values()):
            raise End(UNKNOWN, 'limits.json is not valid')
        return dict(LIMITS, **own)

    def left(self):
        """{run: does its record say that it ended or was accepted?} for every folder or record of a run."""
        found = {}
        for name in sorted({NAME.match(n).group(1) for n in os.listdir(self.fd) if NAME.match(n)}):
            try:
                found[name] = (self.read(name + '.json') or {}).get('closed') is True
            except (End, OSError):
                found[name] = False
        return found

    def folder_of(self, name):
        """Where the run's folder is: where its record says, or in the store, where v6.12 made it."""
        own = os.path.join(self.path, name)
        try:
            path = (self.read(name + '.json') or {}).get('folder')
        except (End, OSError):
            return own
        good = isinstance(path, str) and os.path.isabs(path) and os.path.basename(path) == name
        return path if good else own

    def describe(self, name):
        """(size state, bytes, words). Never a command: whoever clears it looks first."""
        path = self.folder_of(name)
        try:
            fd = os.open(path, DIR)
        except FileNotFoundError:
            return 'no', 0, '%s: only its record is left%s' % (path, '; it can go too' if self.left().get(name) else '')
        except OSError:
            return 'unknown', 0, '%s: size unknown, not a folder that can be opened' % path
        seen = []
        state, total = size(fd, seen_in=seen)
        os.close(fd)
        return state, total, '%s: %s%.2f GB%s' % (path, '' if state == 'no' else 'size unknown, at least ', total / GB, seen and '. Seen: ' + '; '.join(seen[:3]) or '')

    def close_if_ended(self, name, seconds):
        """Holding the lock: closes the open record of a run whose job is proven ended, in one rename. (state, words, record)"""
        try:
            record = self.read(name + '.json')
        except (End, OSError):
            record = None
        if record is None or record.get('closed') is not False:
            return 'unnamed', 'its record is missing or unreadable, so its end cannot be proven', record
        state, words = inspect(record, seconds)
        if state == 'no':
            self.write(name + '.json', dict(record, closed=True, ended='proven', how=words, when=now()))
        return state, words, record

    def legacy(self):
        """Runs closed by a v6.11 --accept with the outcome unknown, not yet reconciled by a person."""
        found = []
        for name, closed in self.left().items():
            try:
                record = self.read(name + '.json') if closed else None
            except (End, OSError):
                record = None
            if isinstance(record, dict) and record.get('outcome') == LEGACY and not isinstance(record.get('reconciled'), dict):
                found.append(name)
        return found

    def admit(self, ceiling, deadline=None, quiet=False):
        """Holding the lock. None: admitted. Words: an accepted job is still alive, so wait and ask again. Else it refuses.
        Every look shares the one deadline: each is bounded by the time left, with no minimum of its own."""
        held = self.legacy()
        if held:
            raise End(REFUSED, 'these runs were closed by a v6.11 --accept, which recorded no process, so their jobs may still '
                      'be alive: %s. Look whether each job has ended; then give --reconcile RUNID --who NAME' % ', '.join(held))
        looked = {name: self.close_if_ended(name, min(30, left_of(deadline))) for name, closed in self.left().items() if not closed}
        total, unknown, refuse, wait = 0, [], [], []
        for name, closed in self.left().items():
            state, count, words = self.describe(name)
            if not quiet:
                say('left over: %s. Look before you remove anything' % words)
            total, unknown = total + count, unknown + [name] * (state != 'no')
            if not closed:
                job, why, record = looked.get(name, ('unnamed', 'it was opened meanwhile', None))
                accepted = isinstance((record or {}).get('accepted'), dict) and job != 'unnamed'
                (wait if accepted else refuse).append('%s (%s)' % (name, why))
        if refuse:
            raise End(REFUSED, 'these runs did not record their end, and their jobs may still be alive: %s. Look, then give --accept RUNID; '
                      'a run that names no process stays open' % ', '.join(refuse))
        if wait:
            return 'waiting for the end of an accepted job: %s' % ', '.join(wait)
        if total > ceiling * GB or unknown:
            raise End(UNKNOWN if unknown else REFUSED, 'what is left over is %s. Look inside first: a disk may be mounted there' % (
                'of unknown size' if unknown else 'together over the ceiling (%.2f GB)' % ceiling))

    def accept(self, name, who):
        """Holding the lock. Closes the record only on a proven end; else marks it accepted, so that starts wait for that end."""
        if name not in self.left():
            return REFUSED, 'there is no such run'
        if self.left()[name]:
            return REFUSED, 'run %s is closed already%s' % (name, '; a v6.11 acceptance: once its job has ended, give --reconcile' if name in self.legacy() else '')
        state, words, record = self.close_if_ended(name, 30)
        tail = 'Nothing was removed or signalled: %s' % self.describe(name)[2]
        if state == 'no':
            self.write(name + '.json', dict(self.read(name + '.json'), looked_at_by=who))
            return 0, 'closed: %s. %s' % (words, tail)
        if state == 'unnamed':
            return UNKNOWN, 'run %s stays open: %s. Nothing was changed. %s' % (name, words, tail)
        if isinstance(record.get('accepted'), dict):
            return REFUSED, 'run %s was accepted already by %s; %s' % (name, str(record['accepted'].get('who'))[:100], words)
        self.write(name + '.json', dict(record, accepted={'who': who, 'when': now()}))
        return 0, ('accepted, still open: %s. Nothing new starts until it has ended; the next start waits for that instead of '
                   'refusing. %s' % (words, tail))

    def reconcile(self, name, who):
        """Holding the lock. A person states that the job of a v6.11 acceptance has ended; nothing can check it."""
        if name not in self.left():
            return REFUSED, 'there is no such run'
        if name not in self.legacy():
            return REFUSED, 'run %s is not a v6.11 acceptance waiting to be reconciled; use --accept for an open run' % name
        self.write(name + '.json', dict(self.read(name + '.json'), reconciled={'who': who, 'when': now()}))
        return 0, ('reconciled: %s states that the job of run %s has ended. Nothing was checked, removed or signalled: %s'
                   % (who[:100], name, self.describe(name)[2]))

    def cache(self):
        """Where tools keep what outlives a run, so that it does not end up in TMPDIR. Too large or unknown refuses."""
        try:
            os.mkdir('cache', 0o700, dir_fd=self.fd)
        except FileExistsError:
            pass
        fd = os.open('cache', DIR, dir_fd=self.fd)
        state = size(fd, CACHE_GB * GB)[0]
        if state != 'no':
            raise End(REFUSED if state == 'yes' else UNKNOWN, 'the tool cache %s is %s. Look inside first' % (
                os.path.join(self.path, 'cache'), 'over %.2f GB' % CACHE_GB if state == 'yes' else 'of unknown size'))
        return fd

    def confirmed(self, name, last):
        """Did the runner of this run write that its group ended? An acceptance says nothing about that."""
        try:
            record = self.read(name + '.json')
        except End:
            return False
        if record is not None:
            return record.get('ended') == 'confirmed'
        return last.get('run') == name and last.get('ended') == 'confirmed' and not os.path.lexists(os.path.join(self.path, name))

    def stop(self, request):
        """Ask the live runner to end its job and wait for its word. Nothing is signalled from here."""
        self.write('hold', request)
        live = [n for n, closed in self.left().items() if not closed]
        fcntl.flock(self.gate, fcntl.LOCK_UN)           # from here nothing more can start
        busy = not self.take(self.lock, 0)
        if busy and not self.take(self.lock, 90):
            return REFUSED, 'BUSY: on hold, but the job has not ended'
        last = self.read('last') or {}
        unconfirmed = [n for n in live if not self.confirmed(n, last)]
        if unconfirmed:
            return UNKNOWN, 'UNKNOWN: the lock is free, but its runner confirmed no end for %s' % ', '.join(unconfirmed)
        return 0, 'STOPPED. Last word of the runner: %s' % last.get('what') if live else 'On hold. No open run record. Earlier accepted jobs: not known.'


def left_of(deadline):
    """Seconds until a deadline on the monotonic clock; ten when there is none."""
    return 10 if deadline is None else max(0.0, deadline - time.monotonic())


def now():
    return time.strftime('%Y-%m-%dT%H:%M:%SZ', time.gmtime())


def enter(item, parent, info, mount):
    """Open a folder that was looked at, if it is on the same mount. What the job locked stays locked."""
    fd = os.open(item, DIR, dir_fd=parent)
    if mount is None or mount_of(fd) != mount or os.fstat(fd).st_ino != info.st_ino:
        os.close(fd)
        raise OSError(0, 'another mount, or unknown, or it changed')
    return fd


def empty(fd, mount, depth, errors):
    try:
        items = os.listdir(fd)
    except OSError as exc:
        errors.append(exc.strerror)
        return
    for item in items:
        try:
            info = os.stat(item, dir_fd=fd, follow_symlinks=False)
            if not stat.S_ISDIR(info.st_mode):
                os.unlink(item, dir_fd=fd)
                continue
            if depth >= DEPTH:
                raise OSError(0, 'nested over %d deep' % DEPTH)
            sub = enter(item, fd, info, mount)
            try:
                empty(sub, mount, depth + 1, errors)
            finally:
                os.close(sub)
            if not errors:
                os.rmdir(item, dir_fd=fd)
        except OSError as exc:
            errors.append('%r: %s' % (item, exc.strerror))


# ---- the job ---------------------------------------------------------------------------
def job(command, env, go):
    """In the child: never returns. Runs the command only on the runner's word; if the runner dies first, nothing."""
    try:
        os.close(go[1])
        os.setsid()
        for n in SIGNALS + (signal.SIGPIPE,):
            signal.signal(n, signal.SIG_DFL)
        if os.read(go[0], 1) != b'g':
            os._exit(126)
        os.close(go[0])
        os.execvpe(command[0], command, env)
    except OSError as exc:
        os.write(2, ('heavy_run: cannot run the command: %s\n' % exc.strerror).encode())
        os._exit(127 if isinstance(exc, FileNotFoundError) else 126)
    finally:
        os._exit(126)


def has_ended(child, queue):
    """Without reaping it: until the runner does, the number of the child and its group cannot be another's."""
    if queue is None:
        return os.waitid(os.P_PID, child, os.WEXITED | os.WNOHANG | os.WNOWAIT) is not None
    event = select.kevent(child, select.KQ_FILTER_PROC, select.KQ_EV_ADD, select.KQ_NOTE_EXIT)
    try:
        return bool(queue.control([event], 1, 0))
    except ProcessLookupError:                          # it had ended before it was watched
        return True


def group_lives(child, seconds):
    """'yes', 'no' or 'unknown', of the runner's own unreaped child. Its zombie stays in the group, so signal 0 could not tell;
    and it must be in the list itself, or the list is not complete."""
    rows = [r.split() for r in output('/bin/ps', '-axo', 'pid=,pgid=,stat=', seconds=seconds).splitlines()]
    if any(len(r) < 3 for r in rows) or not any(r[0] == str(child) for r in rows):
        return 'unknown'
    return 'yes' if any(r[1] == str(child) and not r[2].startswith('Z') for r in rows) else 'no'


def group_ended(child):
    """'yes', 'no' or 'unknown' for the group of the runner's child, within one outer deadline of SEEN_ALIVE + LISTING +
    SEEN_ALIVE seconds counted from now: every wait and every sleep is cut to what is left of it. Two limits inside it: a list
    that has not answered may take LISTING seconds; once a group is seen alive it has SEEN_ALIVE seconds to end."""
    begin = time.monotonic()
    deadline = begin + SEEN_ALIVE + LISTING + SEEN_ALIVE
    end, seen, group = begin + SEEN_ALIVE, False, 'unknown'
    while True:
        now = time.monotonic()
        limit = min(end, deadline) - now if seen else min(LISTING, deadline - now)
        if limit <= 0:                                  # no look is started with no time left for it
            return group
        group = group_lives(child, limit)
        now = time.monotonic()
        if group == 'yes' and not seen:
            end, seen = now + SEEN_ALIVE, True
        if group == 'no' or now >= min(end, deadline):
            return group
        time.sleep(max(0.0, min(0.02, end - now, deadline - now)))


def started_at(pid):
    """When the process began, as ps tells it, or None. Only compared with what ps tells later."""
    return ' '.join(output('/bin/ps', '-o', 'lstart=', '-p', str(pid), seconds=10).split()) or None


def job_lives(child, start, seconds):
    """'yes', 'no' or 'unknown', of the job of a run whose runner is gone: its child, by number and start time, and any
    live process of its group. A later process that took the number and leads a group of that number counts as alive."""
    rows = [r.split(None, 3) for r in output('/bin/ps', '-axo', 'pid=,pgid=,stat=,lstart=', seconds=seconds).splitlines()]
    if any(len(r) < 4 for r in rows) or not any(r[0] == str(os.getpid()) for r in rows):
        return 'unknown'                                # the list must hold this process, or it is not complete
    for pid, group, state, began in rows:
        if not state.startswith('Z') and (group == str(child) or pid == str(child) and start in (None, ' '.join(began.split()))):
            return 'yes'
    return 'no'


def inspect(record, seconds):
    """(state, words) of the job of an open run record: 'no' proven ended, 'yes', 'unknown', or 'unnamed'."""
    child, start = record.get('child', ''), record.get('start')
    if child is None and 'start' not in record:
        return 'no', 'its runner ended before its job was started'   # a child never runs before its number is recorded
    if type(child) is not int or child <= 1 or not (start is None or isinstance(start, str)):
        return 'unnamed', 'its record names no process, so its end cannot be proven'
    state = job_lives(child, start, seconds)
    return state, {'no': 'no process of its job (%d) is alive' % child, 'yes': 'its job (process %d or its group) is alive' % child,
                   'unknown': 'whether its job (process %d) is alive is unknown' % child}[state]


def run(store, command, floor, ceiling, minutes, max_hold=None):
    """Holds the lock; no run is open. Returns the exit code."""
    caught, child, code, what, left, group = [], 0, REFUSED, '', '', 'no'
    old = {n: signal.signal(n, lambda number, _f: caught.append(number)) for n in SIGNALS}
    signal.signal(signal.SIGCHLD, signal.SIG_DFL)       # ignored, it would let the system reap the child
    if signal.getsignal(signal.SIGCHLD) is not signal.SIG_DFL:
        raise End(UNKNOWN, 'SIGCHLD cannot be set to its default; not starting')
    name = 'run-' + os.urandom(8).hex()
    area = temp_area()
    path = os.path.join(area, name)
    record = {'closed': False, 'started': now(), 'child': None, 'load_start': load(), 'folder': path}
    store.write(name + '.json', record)                 # before the folder: a crash leaves nothing that no record names
    area = os.open(area, DIR)
    os.mkdir(name, 0o700, dir_fd=area)
    folder = os.open(name, DIR, dir_fd=area)
    mount, mine = mount_of(folder), os.fstat(folder)
    try:
        for state, why in (volume_is_supported(path), space_is_low(folder, floor), space_is_low(store.fd, floor), memory_is_low(store.limits()['memory_share'])):
            if why:
                raise End(UNKNOWN if state == 'unknown' else REFUSED, why + '; not starting')
        cache = store.cache()
        env = dict(os.environ, TMPDIR=path + '/', TMP=path, TEMP=path, PLAYBOOK_HEAVY_RUN=name,
                   NODE_DISABLE_COMPILE_CACHE='1',      # npm would leave one in every TMPDIR, and Playwright another
                   PWTEST_CACHE_DIR=os.path.join(store.path, 'cache', 'playwright'))
        if not store.take(store.gate, 10):
            raise End(UNKNOWN, 'the gate is held; not starting')
        go = os.pipe()                                  # the child runs nothing before its number is in the record
        try:
            try:                                        # a hold and this admission exclude each other
                store.refuse_if_held()
                child = os.fork()
                if child == 0:
                    job(command, env, go)               # never returns, whatever happens
                store.write(name + '.json', dict(record, child=child, start=None))
                store.write(name + '.json', dict(record, child=child, start=started_at(child)))
                os.write(go[1], b'g')                   # still inside the gate: no hold returns between admission and start
            finally:
                fcntl.flock(store.gate, fcntl.LOCK_UN)
                os.close(go[0])
        except BrokenPipeError:
            pass                                        # it ended already; its status says how
        finally:
            os.close(go[1])
        watch(store, child, folder, cache, floor, ceiling, minutes, caught, max_hold)
    except End as exc:
        code, what = exc.code, str(exc)
    except OSError as exc:
        code, what = UNKNOWN, 'could not run the job: %s' % exc
    if child:                                           # a signal from here on is kept in `caught`, never ignored: see the end
        for number, seconds in ((signal.SIGTERM, 1), (signal.SIGKILL, 0)):
            try:
                os.killpg(child, number)
            except PermissionError:
                pass                                    # macOS: nothing but the ended child is in it
            except ProcessLookupError:
                os.kill(child, number)                  # it had not yet made its group
            if what:
                time.sleep(seconds)
        group = group_ended(child)
        status = os.waitpid(child, 0)[1]
        if not what:
            code = os.WEXITSTATUS(status) if os.WIFEXITED(status) else 128 + os.WTERMSIG(status)
    load_end, rose, rose_words = None, 'not started', ''   # a refusal before the job ran is not a quiet run
    if child and group == 'no':                         # the hold ends here: the job and its group are done
        load_end = load()
        rose, rose_words = load_rose(record['load_start'], load_end)
    elif child:
        rose, rose_words = 'unknown', 'LOAD UNKNOWN: the end of this hold is not confirmed, so no end reading was compared'
    try:
        if group != 'no':                               # nothing is touched beside a process that may still write
            raise OSError(0, 'its group still has a live process' if group == 'yes' else 'whether its group has ended is unknown')
        there = os.stat(name, dir_fd=area, follow_symlinks=False)
        if (there.st_dev, there.st_ino) != (mine.st_dev, mine.st_ino):
            raise OSError(0, 'the job moved or replaced it')
        rest = os.listdir(folder)                       # what cannot be listed is kept
        if rest and not what:
            code, what = code or LEFT, 'the job left %d things in its temporary folder: %s' % (len(rest), ', '.join(sorted(map(repr, rest))[:10]))
        end = time.monotonic() + 1                      # a writer that was killed may have added a last file
        while True:
            errors = []
            empty(folder, mount, 0, errors)
            left = '; '.join(errors[:3])
            try:
                if not left:
                    os.rmdir(name, dir_fd=area)
                    break
            except OSError as exc:
                left = exc.strerror
            if time.monotonic() >= end:
                break
            time.sleep(0.05)
    except FileNotFoundError:
        left = 'the job moved or removed it'
    except OSError as exc:
        left = exc.strerror
    if left:
        code = code or (LEFT if group == 'no' else UNKNOWN)
        what += '%sLEFT OVER, look before you remove anything: %s. Why: %s' % (what and '. ', store.describe(name)[2], left)
    if caught and not what and group == 'no' and code not in (LEFT, REFUSED, UNKNOWN, HELD):   # a signal kept through the clean-up is not lost
        code, what = 128 + caught[0], 'a signal arrived after the job ended; the clean-up was finished first'
    if group == 'no':                                   # else the record stays open: the next start refuses, stop is unknown
        loads = {'load_start': record['load_start'], 'load_end': load_end, 'load_rose': rose, 'folder': path}
        store.write(name + '.json', dict(loads, closed=True, ended='confirmed', when=now(), code=code, child=child or None))
        store.write('last', dict(loads, run=name, ended='confirmed', code=code, what=what or 'the job ended by itself with %d' % code))
    if not left:
        os.unlink(name + '.json', dir_fd=store.fd)
    for n in SIGNALS:
        signal.signal(n, old[n])
    if what:
        say(what)
    if rose_words:
        say_best_effort(rose_words)
    return code


def watch(store, child, folder, cache, floor, ceiling, minutes, caught, max_hold=None):
    """Returns when the job has ended by itself."""
    queue = None if hasattr(os, 'waitid') else select.kqueue()
    began = time.monotonic()
    end, next_look, next_size = began + minutes * 60, 0.0, 0.0
    hold_end = None if max_hold is None else began + max_hold * 60

    def check():
        if caught:
            raise End(128 + caught[0], 'stopped by a signal')
        for fd in (folder, store.fd):                   # the store holds the tool cache, and may be on another disk
            state, why = space_is_low(fd, floor)
            if state != 'no':
                raise End(REFUSED if state == 'yes' else UNKNOWN, why + '; stopped')
        late = time.monotonic()                         # both limits are absolute: the earlier one is the one reported
        if hold_end is not None and late >= hold_end and hold_end < end:      # a tie goes to the account limit
            raise End(HELD, 'held the lane for its --max-hold-minutes (%g); its own job was stopped and the lane is free' % max_hold)
        if late >= end:
            raise End(REFUSED, 'over its time limit; stopped')

    def weigh():                                        # unknown is an honest job's locked folder: the floor still counts
        for fd, what in ((folder, 'its folder'), (cache, 'the tool cache')):
            if size(fd, ceiling * GB, check)[0] == 'yes':
                raise End(REFUSED, '%s is over the ceiling (%.2f GB); stopped' % (what, ceiling))
    while True:
        check()
        ended, at = has_ended(child, queue), time.monotonic()
        if ended or at >= next_size:
            weigh()
            next_size = time.monotonic() + max(0.5, 5 * (time.monotonic() - at))
        if ended:
            return
        if at >= next_look:
            hold, next_look = store.read('hold'), at + 1
            if hold and hold.get('stop'):
                raise End(REFUSED, 'stopped for %s: %s' % (str(hold.get('who'))[:100], str(hold.get('why'))[:200]))
        time.sleep(0.05)


def interrupted(number, _frame):
    raise End(128 + number, 'stopped by a signal while waiting; nothing ran')


def project():
    """The name a waiting job is shown: PLAYBOOK_HEAVY_PROJECT, or the last part of the folder it was started in."""
    name = os.environ.get('PLAYBOOK_HEAVY_PROJECT', '').strip()
    if not name:
        try:
            name = os.path.basename(os.getcwd())
        except OSError:
            name = 'unknown'
    return name[:80]


def main(argv=None, root=None):
    p = argparse.ArgumentParser(usage=__doc__.split('\n\n')[1], description=__doc__.split('\n\n')[2], allow_abbrev=False)
    for flag in ('hold', 'stop', 'release'):
        p.add_argument('--' + flag, action='store_true')
    for flag in ('who', 'why', 'accept', 'reconcile'):
        p.add_argument('--' + flag, default='')
    for flag in ('floor-gb', 'ceiling-gb', 'max-minutes', 'wait-minutes', 'max-hold-minutes'):
        p.add_argument('--' + flag, type=float)
    p.add_argument('--priority', choices=('normal', 'low'), default=None)
    p.add_argument('command', nargs=argparse.REMAINDER)
    a = p.parse_args(argv)
    command = a.command[1:] if a.command[:1] == ['--'] else a.command
    given = [v for v in (a.floor_gb, a.ceiling_gb, a.max_minutes, a.wait_minutes, a.max_hold_minutes) if v is not None]
    if (a.hold + a.stop + a.release + bool(a.accept) + bool(a.reconcile) + bool(command) != 1
            or not all(math.isfinite(v) and v >= 0 for v in given)
            or ((a.hold or a.stop or a.accept or a.reconcile) and not a.who.strip()) or ((a.hold or a.stop) and not a.why.strip())
            or a.max_hold_minutes == 0 or (not command and (a.priority or a.max_hold_minutes is not None))):
        p.error('one command, or one of --hold, --stop (with --who and --why), --release, --accept RUNID or --reconcile RUNID (with --who)')
    try:
        store = Store(root or os.path.join(home(), '.playbook-heavy'))
        if a.hold or a.stop or a.release:
            if not store.take(store.gate, 10):
                raise End(UNKNOWN, 'the gate is held; nothing was changed')
            request = {'who': a.who, 'why': a.why, 'when': now(), 'stop': a.stop}
            if a.hold:
                store.refuse_if_held()
                store.write('hold', request)
                code, text = 0, 'on hold: nothing more starts; what runs goes on until --stop'
            elif a.release:
                try:
                    os.unlink('hold', dir_fd=store.fd)
                    code, text = 0, 'released'
                except FileNotFoundError:
                    code, text = 0, 'there was no hold'
            else:
                code, text = store.stop(request)
        elif a.accept or a.reconcile:
            act = store.accept if a.accept else store.reconcile
            code, text = act(a.accept or a.reconcile, a.who) if store.take(store.lock, 0) else (REFUSED, 'BUSY: a job is running; nothing was changed')
        else:
            limits = store.limits()
            low = lambda key, value: limits[key] if value is None else min(limits[key], value)
            store.refuse_if_held()
            if os.environ.get('PLAYBOOK_HEAVY_RUN') in [n for n, closed in store.left().items() if not closed]:
                raise End(REFUSED, 'this is already inside a run; do not nest')
            old = {n: signal.signal(n, interrupted) for n in SIGNALS}
            budget = 60 * low('wait_minutes', a.wait_minutes)
            if a.wait_minutes is not None and a.wait_minutes > limits['wait_minutes']:
                say('--wait-minutes %g is capped at %g, the limit; it waits no longer' % (a.wait_minutes, limits['wait_minutes']))
            deadline = time.monotonic() + budget       # one monotonic clock for the whole wait
            try:                                        # a signal while queued ends the wait, and the ticket goes
                store.enqueue(deadline, a.priority == 'low')
                minutes, said = low('max_minutes', a.max_minutes), None
                while True:
                    if not store.wait_turn(deadline, store.refuse_if_held, once=budget == 0):
                        raise End(REFUSED, EXPIRED)
                    store.write('holder', {'project': project(), 'pid': os.getpid(), 'since': now(), 'started': time.time(), 'max_minutes': minutes if a.max_hold_minutes is None else min(minutes, a.max_hold_minutes),
                                         'ticket': store.ticket, 'low': a.priority == 'low'})
                    look_by = deadline if budget else time.monotonic() + ONCE_LOOK   # one immediate attempt still looks
                    waiting = store.admit(low('ceiling_gb', a.ceiling_gb), look_by, quiet=said is not None)
                    if waiting is None and budget and time.monotonic() > deadline:
                        raise End(REFUSED, 'BUSY: the way was clear only after the wait deadline; the turn is given back')
                    if waiting is None:
                        break
                    fcntl.flock(store.lock, fcntl.LOCK_UN)  # --accept and --stop can act meanwhile; later tickets still wait
                    if waiting != said:
                        say(waiting)
                        said = waiting
                    if time.monotonic() >= deadline:
                        raise End(REFUSED, EXPIRED)
                    time.sleep(min(0.5, left_of(deadline)))
                for n in SIGNALS:
                    signal.signal(n, old[n])
                return run(store, command, (limits['floor_gb'], limits['floor_share'], a.floor_gb or 0), low('ceiling_gb', a.ceiling_gb), minutes,
                           **({} if a.max_hold_minutes is None else {'max_hold': a.max_hold_minutes}))
            finally:
                for n in SIGNALS:
                    signal.signal(n, old[n])
                store.unhold()
                store.leave()
    except End as exc:
        code, text = exc.code, str(exc)
    except OSError as exc:
        code, text = UNKNOWN, 'the store cannot be used safely: %s' % exc
    say(text)
    return code


if __name__ == '__main__':
    sys.exit(main())
