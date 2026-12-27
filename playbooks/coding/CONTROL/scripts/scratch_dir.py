#!/usr/bin/env python3
"""Make a scratch folder for one worker and remove only that folder. Standard library only, Python 3.9+, POSIX.

    scratch_dir.py make   ROOT NAME          creates ROOT/NAME-<random>, prints its full path (the only path to remove)
    scratch_dir.py remove ROOT NAME PATH     removes PATH, only if every check below holds

The LEAD runs `make` before it writes the worker's brief and puts the printed path into the brief; the worker removes exactly
that path and nothing else. ROOT is the shared scratch folder. `make` creates a new folder with its own random name and puts
a small marker file in it that records the folder's real path and NAME.

`remove` opens the folder without following a link and checks what it opened: PATH is a direct child of ROOT (so it is
neither ROOT nor a parent of ROOT); it holds the marker that `make` wrote, naming this exact path and this NAME (so a path
nobody printed when making it, and another worker's folder, are refused); and it is not the current folder of this process
or one above it. It then renames the folder inside ROOT to a fresh private name, compares device and inode of the renamed
folder with the one it checked, and only then removes it. If they differ (the folder was swapped after the check) it renames
the folder back if the old name is still free, removes nothing and exits 2.

Exit 0 removed (or made), 2 an error or a refusal (nothing removed), 3 the removal broke off: the message names what is left.

Limits. The working-folder check sees only this process's own current folder, not other running jobs: nothing a running job or
a scheduled watcher needs lives in scratch. It stops the mistake of "remove my scratch folder" meaning the shared one, not a
worker that forges a marker or deletes by hand: put the same refusal in the hook that guards deletes, and in the scratch
folder's permissions where the system allows it (a shared folder with the sticky bit).
"""
import json
import os
import secrets
import shutil
import sys

MARKER = ".scratch_dir.json"
OPEN = os.O_RDONLY | getattr(os, "O_DIRECTORY", 0) | getattr(os, "O_NOFOLLOW", 0)


def _between_check_and_rename():
    """A test replaces this to swap the folder at the worst moment. Does nothing."""


def _after_rename():
    """A test replaces this to take the old name after the rename. Does nothing."""


def make(root, name):
    if not name or name in (".", "..") or not all(c.isalnum() or c in "-_" for c in name):
        raise ValueError("NAME is letters, digits, - and _ only")
    root = os.path.realpath(root)
    if not os.path.isdir(root):
        raise ValueError("ROOT is not a folder")
    for _ in range(5):
        path = os.path.join(root, "%s-%s" % (name, secrets.token_hex(4)))
        try:
            os.mkdir(path, 0o700)
        except FileExistsError:
            continue
        with open(os.path.join(path, MARKER), "w", encoding="utf-8") as f:
            json.dump({"path": path, "name": name}, f)
        return path
    raise ValueError("could not make a unique folder")


def _on_the_way_up(here, target):
    """True when the folder `target` (device, inode) is the folder `here` or any folder above it."""
    cur = here
    while True:
        st = os.stat(cur)
        if (st.st_dev, st.st_ino) == target:
            return True
        parent = os.path.dirname(cur)
        if parent == cur:
            return False
        cur = parent


def remove(root, name, path):
    """(exit code, message). Removes what was checked, and nothing else."""
    try:
        root_real = os.path.realpath(root)
        base = os.path.basename(os.path.normpath(path))
        if not os.path.isdir(root_real) or base in ("", ".", "..") or os.path.realpath(os.path.dirname(os.path.abspath(path))) != root_real:
            return 2, "PATH is not a direct child of ROOT (the shared root and its parents are never removed)"
        rfd = os.open(root_real, OPEN)
    except OSError as e:
        return 2, "cannot open ROOT or PATH (%s)" % type(e).__name__
    try:
        try:
            fd = os.open(base, OPEN, dir_fd=rfd)          # fails on a link or a file
        except OSError:
            return 2, "PATH is not a plain folder"
        try:
            checked = os.fstat(fd)
            try:
                mfd = os.open(MARKER, os.O_RDONLY | getattr(os, "O_NOFOLLOW", 0), dir_fd=fd)
                with os.fdopen(mfd, encoding="utf-8") as f:
                    marker = json.load(f)
            except (OSError, ValueError):
                return 2, "PATH has no marker: it was not made by `make`"
            if not isinstance(marker, dict) or marker.get("path") != os.path.join(root_real, base) or marker.get("name") != name:
                return 2, "the marker names another path or another worker"
            if _on_the_way_up(os.getcwd(), (checked.st_dev, checked.st_ino)):
                return 2, "PATH is the current folder or above it"
            _between_check_and_rename()
            private = ".removing-%s" % secrets.token_hex(8)
            os.rename(base, private, src_dir_fd=rfd, dst_dir_fd=rfd)
            _after_rename()
            moved = os.stat(private, dir_fd=rfd, follow_symlinks=False)
            if (moved.st_dev, moved.st_ino) != (checked.st_dev, checked.st_ino):
                try:
                    os.stat(base, dir_fd=rfd, follow_symlinks=False)
                    taken = True
                except FileNotFoundError:
                    taken = False
                if not taken:
                    os.rename(private, base, src_dir_fd=rfd, dst_dir_fd=rfd)
                return 2, "the folder was replaced after the check: nothing removed" + ("" if not taken else " (left under a private name in ROOT)")
        finally:
            os.close(fd)
        try:
            shutil.rmtree(os.path.join(root_real, private))
        except OSError as e:
            return 3, "the removal broke off (%s): what is left is in %s" % (type(e).__name__, os.path.join(root_real, private))
        return 0, "removed " + os.path.join(root_real, base)
    except OSError as e:
        return 2, "refused, nothing removed (%s)" % type(e).__name__
    finally:
        os.close(rfd)


def main(argv):
    try:
        if len(argv) == 3 and argv[0] == "make":
            print(make(argv[1], argv[2]))
            return 0
        if len(argv) == 4 and argv[0] == "remove":
            code, message = remove(argv[1], argv[2], argv[3])
            print(("scratch_dir: refused, nothing removed: " if code == 2 else "scratch_dir: " if code else "") + message, file=sys.stderr if code else sys.stdout)
            return code
    except (OSError, ValueError) as e:
        print("scratch_dir: %s" % e, file=sys.stderr)
        return 2
    print(__doc__)
    return 2


if __name__ == "__main__":
    sys.exit(main(sys.argv[1:]))
