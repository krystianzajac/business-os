#!/usr/bin/env python3
"""Hand out release candidates: make each tag, prove the build from it, push exactly that tag, read it back.

Standard library only. Run it in a clean checkout of the approved commit of main:

    python3 -I -B scripts/hand_out_candidate.py PACKAGE_ID [PACKAGE_ID ...] --commit FULL_SHA [--remote origin] [--out dist] [--dry-run]

It stops at the first step that is not right, with the exit code of that step, and says which step it was:

   3 the checkout is not clean (any change or untracked file)
   4 HEAD is not the commit given
   5 the commit is not on <remote>/main (read from the remote now)
   6 validate.py or check_versions.py did not exit 0 (the tags were fetched from the remote first, so they see its tags)
   7 the tag exists, locally or on the remote
   8 the remote cannot be read (a fetch, listing or read-back failed): it is never taken as "no tag"
   9 the build with --expect-version failed
  10 the tag does not name the commit
  11 the push was refused
  12 the remote returned another commit for the tag than the one pushed
  14 the outcome of a push is unknown: the remote cannot be read back; the message says what to look up before a retry
  15 a tag that a dry run made is still here
  13 the remote is not exactly one address, the repository that releases.json names (https, with or without .git), or Git could take
     that address for another one: a push address that differs, a rule that rewrites it, a remote with that name
   2 usage: unknown package, or not a prepared candidate

Order: clean checkout; HEAD equals the commit; the remote is one address, and every later read, the push and the read-back use
exactly that address, whatever the checkout's push settings say; the commit is on <remote>/main; the tags are fetched; the tag exists neither here
nor there (before the checks, because an existing tag always fails check_versions and would hide the cause); validate and
check_versions; the local tag is made; the build; the tag is compared with the commit; the tag is pushed;
its commit is read back. A failed build, or a tag that does not name the commit, removes only the local tag this run made.
Several candidates of one commit are handed out in one run, because after the first tag check_versions.py stops every other run
until the hand-out is recorded. All of them are checked, tagged here and built before the first tag is pushed; if one is not right,
no tag stays and nothing is pushed. Then each tag is named, pushed by itself (the
commit that was built, whatever the local tag says by then) and read back: what the remote has decides, not what the push reported. A stop in between names the tags that are out,
and removes the local tags that were not tried.
--dry-run does everything except the push, and removes the tags it made. The tool never forces a push, never deletes a remote
tag and never publishes the draft release that the pushed tag starts: publishing is a decision under GOVERNANCE.md.

Exit status: 0 the tag is on the remote at the commit.
"""
from __future__ import annotations

import argparse
import json
import re
import subprocess
import sys
from pathlib import Path

COMMIT = re.compile(r"[0-9a-f]{40}")


class Stop(Exception):
    def __init__(self, code: int, message: str):
        super().__init__(message)
        self.code = code


def run(cmd: list[str], cwd: Path) -> subprocess.CompletedProcess:
    return subprocess.run(cmd, cwd=cwd, capture_output=True, text=True)


def git(root: Path, *args: str) -> subprocess.CompletedProcess:
    return run(["git", *args], root)


def approved(root: Path) -> set[str]:
    """The only place a candidate is handed out to: the repository releases.json names, as it is or with .git at the end."""
    repository = json.loads((root / "releases.json").read_text(encoding="utf-8")).get("repository")
    if not isinstance(repository, str) or not repository.startswith("https://"):
        raise Stop(13, "releases.json names no repository address")
    return {repository, repository + ".git"}


def destination(root: Path, remote: str) -> str:
    """The one address to read from and to push to. Anything ambiguous is a stop, before a tag exists anywhere."""
    urls = [git(root, "remote", "get-url", *kind, "--all", remote) for kind in ((), ("--push",))]
    if any(u.returncode != 0 for u in urls):
        raise Stop(13, f"{remote!r} is not a remote of this checkout")
    reads, writes = (u.stdout.split("\n")[:-1] for u in urls)
    if len(reads) != 1 or reads != writes:
        raise Stop(13, f"{remote} has {len(reads)} fetch and {len(writes)} push addresses, and they must be one and the same")
    rules = git(root, "config", "--null", "--get-regexp", r"^url\..*\.(push)?insteadof$")
    if rules.returncode not in (0, 1):
        raise Stop(13, "the rules that rewrite addresses cannot be read")
    for rule in filter(None, rules.stdout.split("\0")):
        if reads[0].startswith(rule.partition("\n")[2]):
            raise Stop(13, f"a Git rule (insteadOf or pushInsteadOf) would rewrite the address of {remote}")
    if reads[0] not in approved(root):
        raise Stop(13, f"the address of {remote} is not the repository named in releases.json, character for character")
    if git(root, "remote", "get-url", reads[0]).returncode == 0:     # Git looks an address up as a remote's name first
        raise Stop(13, f"the address of {remote} is also the name of a configured remote")
    return reads[0]


def say(step: str, text: str = "ok") -> None:
    print(f"{step}: {text}")


def candidate(root: Path, pid: str) -> tuple[str, str]:
    """(version, tag) of a prepared, unpublished candidate."""
    try:
        entry = next(p for p in json.loads((root / "releases.json").read_text(encoding="utf-8"))["packages"] if p.get("id") == pid)
    except (OSError, ValueError, StopIteration, KeyError):
        raise Stop(2, f"{pid!r} is not a package in releases.json here")
    version = str(entry.get("version"))
    if "-rc." not in version or entry.get("published") is True or entry.get("status") != "release prepared":
        raise Stop(2, f"{pid} {version} is not a prepared, unpublished candidate")
    return version, f"{pid}-v{version}"


def prepare(root: Path, pids: list[str], commit: str, remote: str) -> tuple[str, list[tuple[str, str, str]]]:
    """Everything that is checked before a tag exists. Returns the one address and (package, version, tag) for each candidate."""
    if len(set(pids)) != len(pids):
        raise Stop(2, "a package is named twice")
    wanted = [(pid, *candidate(root, pid)) for pid in pids]
    dirty = git(root, "status", "--porcelain=v1", "--untracked-files=all")
    if dirty.returncode != 0 or dirty.stdout.strip():
        raise Stop(3, "the checkout is not clean: " + (", ".join(l[3:] for l in dirty.stdout.splitlines()[:5]) or "git status failed"))
    say("clean checkout")
    head = git(root, "rev-parse", "--verify", "HEAD").stdout.strip()
    if head != commit:
        raise Stop(4, f"HEAD is {head[:12] or 'unknown'}, not the commit given ({commit[:12]})")
    say("HEAD is the commit", commit[:12])
    dest = destination(root, remote)
    say("one address", re.sub(r"//[^/@]*@", "//", dest))
    fetched = git(root, "fetch", "--quiet", "--no-prune", "--no-tags", dest, f"+refs/heads/main:refs/remotes/{remote}/main")
    if fetched.returncode != 0:
        raise Stop(8, f"cannot read {remote}/main: {fetched.stderr.strip()}")
    if git(root, "merge-base", "--is-ancestor", commit, f"refs/remotes/{remote}/main").returncode != 0:
        raise Stop(5, f"{commit[:12]} is not on {remote}/main")
    say(f"commit is on {remote}/main")
    fetched = git(root, "fetch", "--quiet", "--no-prune", "--tags", dest)
    if fetched.returncode != 0:
        raise Stop(8, f"cannot fetch the tags of {remote}: {fetched.stderr.strip()}")
    for _, _, tag in wanted:
        if git(root, "rev-parse", "--verify", "--quiet", f"refs/tags/{tag}").returncode == 0:
            raise Stop(7, f"tag {tag} exists here already")
        listed = git(root, "ls-remote", dest, f"refs/tags/{tag}")
        if listed.returncode != 0:
            raise Stop(8, f"cannot read the tags of {remote}: {listed.stderr.strip()}")
        if listed.stdout.strip():
            raise Stop(7, f"tag {tag} exists on {remote} already")
        say("tag is new", tag)
    for script in ("validate.py", "check_versions.py"):
        r = run([sys.executable, "-I", "-B", str(root / "scripts" / script)], root)
        if r.returncode != 0:
            raise Stop(6, f"{script} exited {r.returncode}: " + " | ".join(l for l in r.stdout.splitlines() if l.startswith("FAIL"))[:600])
    say("validate and check_versions", "exit 0")
    return dest, wanted


def build(root: Path, pid: str, version: str, tag: str, commit: str, out: str) -> None:
    built = run([sys.executable, "-I", "-B", str(root / "scripts" / "package_release.py"), pid, "--commit", commit,
                 "--expect-version", version, "--out", out], root)
    if built.returncode != 0 or "CANDIDATE BUILD PASS" not in built.stdout:
        raise Stop(9, f"the build of {tag} exited {built.returncode}: " + " | ".join(built.stdout.splitlines()[-3:])[:600])
    say("build", built.stdout.strip().splitlines()[-1][:120])
    named = git(root, "rev-parse", f"refs/tags/{tag}^{{commit}}").stdout.strip()
    if named != commit:
        raise Stop(10, f"tag {tag} names {named[:12] or 'nothing'}, not {commit[:12]}")
    say("tag names the commit", tag)


def on_remote(root: Path, dest: str, tag: str) -> str | None:
    """The commit that the remote has for the tag, "" for none, or None if the remote cannot be read."""
    back = git(root, "ls-remote", dest, f"refs/tags/{tag}")
    if back.returncode != 0:
        return None
    return back.stdout.split()[0] if back.stdout.split() else ""


def push(root: Path, dest: str, tag: str, commit: str, remote: str) -> None:
    """Push the commit that was built under the tag's name, never what the local tag says by now. What counts is what the remote has afterwards."""
    print(f"PUSHING {tag} {commit}", flush=True)       # named before it leaves: after an interruption this is the tag to look up
    pushed = git(root, "push", "--no-follow-tags", "--recurse-submodules=no", dest, f"{commit}:refs/tags/{tag}")
    got = on_remote(root, dest, tag)
    if got is None:
        raise Stop(14, f"UNKNOWN whether {tag} arrived: {remote} cannot be read back ({pushed.stderr.strip()[:200] or 'the push itself reported no error'}). "
                       f"Before anything is repeated, look it up: git ls-remote {remote} refs/tags/{tag}")
    if got == commit:
        return
    if got:
        raise Stop(12, f"{remote} returned {got[:12]} for {tag}, not {commit[:12]}")
    raise Stop(11, f"{tag} is not on {remote}, the push was refused: {pushed.stderr.strip()[:400]}; the local tag stays")


def remove(root: Path, tag: str, commit: str) -> bool:
    """Remove a tag that this run made, only if it still names the commit. True only if it is known to be gone: Git removed it, or a
    listing that worked does not hold it. A lookup that fails says nothing, so the tag then counts as still here."""
    if git(root, "update-ref", "-d", f"refs/tags/{tag}", commit).returncode == 0:
        return True
    listed = git(root, "for-each-ref", "--format=%(refname)", f"refs/tags/{tag}")
    return listed.returncode == 0 and not listed.stdout.strip()


def hand_out(root: Path, pids: list[str], commit: str, remote: str, out: str, dry_run: bool) -> None:
    dest, wanted = prepare(root, pids, commit, remote)
    made: list[str] = []          # the tags this run made and has not tried to push: only these are ever removed
    done: list[str] = []
    try:
        for pid, version, tag in wanted:
            new = git(root, "update-ref", f"refs/tags/{tag}", commit, "0" * 40)   # a plain tag, only if it is new, whatever the signing settings say
            if new.returncode != 0:
                raise Stop(7, f"cannot make tag {tag}: {new.stderr.strip()}")
            made.append(tag)
            build(root, pid, version, tag, commit, out)
        if dry_run:
            stuck = [tag for tag in made if not remove(root, tag, commit)]
            passed = [tag for tag in made if tag not in stuck]
            made.clear()
            if stuck:
                raise Stop(15, ", ".join(stuck) + " is still here, as far as Git could tell: the tag that the dry run made could not be removed, or somebody moved it. Look at it before the real run")
            for tag in passed:
                print(f"DRY RUN PASS {tag} {commit}: everything but the push; the tag made here is removed")
            return
        for tag in list(made):
            made.remove(tag)
            try:
                push(root, dest, tag, commit, remote)
            except Stop as stop:
                raise Stop(stop.code, f"{stop}; handed out before the stop: {', '.join(done) or 'none'}") from None
            done.append(tag)
            print(f"HAND-OUT PASS {tag} {commit}: pushed and read back from {remote}. Publishing the draft is a separate decision", flush=True)
    finally:
        for tag in made:
            if not remove(root, tag, commit):
                print(f"NOTE {tag} was never pushed, and it is not certain that its local tag is gone: look at it before the next run", flush=True)


def main(argv: list[str] | None = None) -> int:
    ap = argparse.ArgumentParser(description="Hand out release candidates of one commit")
    ap.add_argument("package", nargs="+")
    ap.add_argument("--commit", required=True)
    ap.add_argument("--remote", default="origin")
    ap.add_argument("--out", default="dist")
    ap.add_argument("--root", default=Path(__file__).resolve().parent.parent, type=Path)
    ap.add_argument("--dry-run", action="store_true")
    args = ap.parse_args(argv)
    if not COMMIT.fullmatch(args.commit):
        print("FAIL --commit must be the full 40-character commit")
        return 2
    try:
        hand_out(args.root.resolve(), args.package, args.commit, args.remote, args.out, args.dry_run)
    except Stop as stop:
        print(f"FAIL ({stop.code}) {stop}")
        return stop.code
    return 0


if __name__ == "__main__":
    sys.exit(main())
