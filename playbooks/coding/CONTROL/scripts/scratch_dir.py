#!/usr/bin/env python3
"""Make a worker's own scratch folder and remove only that folder. Standard library only, Python 3.9+.

    scratch_dir.py make   ROOT NAME          creates ROOT/NAME-<random>, prints its full path (the only path to remove)
    scratch_dir.py remove ROOT NAME PATH     removes PATH, only if every check below holds

ROOT is the shared scratch folder. `make` creates a new folder with its own random name and puts a small marker file in it
that records the folder's real path and NAME. `remove` refuses (exit 2, nothing removed) unless ALL hold: PATH is a direct
child of ROOT and not a link; PATH is neither ROOT nor a parent of ROOT; PATH holds the marker that `make` wrote, naming
this exact real path and this NAME (so a path nobody printed when making it, and another worker's folder, are refused);
and PATH is not the current folder or one above it (a running job may still need it). It removes nothing outside PATH.

This stops the mistake of "remove my scratch folder" meaning the shared one. It does not stop a worker that forges a marker
or deletes by hand: put the same refusal in the hook that guards deletes, and in the scratch folder's permissions where the
system allows it (a shared folder with the sticky bit). Nothing a running job or a scheduled watcher needs lives in scratch.
"""
import json
import os
import secrets
import shutil
import sys

MARKER = ".scratch_dir.json"


def real(path):
    return os.path.realpath(path)


def make(root, name):
    if not name or name in (".", "..") or not all(c.isalnum() or c in "-_" for c in name):
        raise ValueError("NAME is letters, digits, - and _ only")
    root = real(root)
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


def refusal(root, name, path):
    """None when PATH may be removed, otherwise the reason."""
    root_real = real(root)
    if not os.path.isdir(root_real):
        return "ROOT is not a folder"
    if os.path.islink(path) or not os.path.isdir(path):
        return "PATH is not a plain folder"
    target = real(path)
    if target == root_real or root_real.startswith(target + os.sep):
        return "PATH is the shared root or a parent of it"
    if os.path.dirname(target) != root_real:
        return "PATH is not a direct child of ROOT"
    try:
        with open(os.path.join(target, MARKER), encoding="utf-8") as f:
            marker = json.load(f)
    except (OSError, ValueError):
        return "PATH has no marker: it was not made by `make`"
    if not isinstance(marker, dict) or marker.get("path") != target or marker.get("name") != name:
        return "the marker names another path or another worker"
    here = real(os.getcwd())
    if here == target or here.startswith(target + os.sep):
        return "PATH is the current folder or above it"
    return None


def main(argv):
    try:
        if len(argv) == 3 and argv[0] == "make":
            print(make(argv[1], argv[2]))
            return 0
        if len(argv) == 4 and argv[0] == "remove":
            why = refusal(argv[1], argv[2], argv[3])
            if why:
                print("scratch_dir: refused, nothing removed: " + why, file=sys.stderr)
                return 2
            shutil.rmtree(real(argv[3]))
            print("removed " + real(argv[3]))
            return 0
    except (OSError, ValueError) as e:
        print("scratch_dir: %s" % e, file=sys.stderr)
        return 2
    print(__doc__)
    return 2


if __name__ == "__main__":
    sys.exit(main(sys.argv[1:]))
