#!/usr/bin/env python3
"""Check candidate playbooks: their own manifest, and optionally the common contract they pin.

Standard library only, read-only, no credentials. Candidates are listed in packages.json with
status "candidate"; none is released.

For each candidate with a manifest:
  1. Content: the manifest's file list equals the package's files exactly (no missing, extra or
     symlinked file, no unsafe path), and every file matches its hash. Formats: "sha256  path"
     lines (MANIFEST.sha256, SHA256SUMS.txt) or MANIFEST.json with Git blob SHA-1 hashes.
  2. Contract: packages.json records the pinned common contract digest, and the package's
     START_HERE.md (and COMMON_PIN.md, where there is one) states the same digest.
     With --contract FILE: the file must exist and its SHA-256 must equal the pinned digest;
     a missing or different file fails; a match reports only that the digest matches the pinned
     revision. Without it, the result is "content checks only, compatibility not asserted".
  3. Core modules: each one in the package's "core_modules" matches its pinned SHA-256, and
     MASTER_PLAYBOOK.md states the same path and digest.

Usage: python3 -I scripts/check_candidate.py [--root PATH] [--contract FILE] (--all | ID ...)
A digest match says only that the copy is the pinned revision; it does not assert compatibility.

A registered candidate whose folder is missing fails.

Exit status: 0 all checks run passed, 1 a check failed, 2 bad usage or unknown package,
3 strict mode (--contract) selected a package with nothing to verify.
"""
from __future__ import annotations

import argparse
import hashlib
import json
import os
import re
import sys
from pathlib import Path, PurePosixPath

SHA_LINE = re.compile(r"^([0-9a-f]{64})  (.+)$")
NO_CONTRACT = "content checks only, compatibility not asserted"


def safe(rel: str) -> bool:
    p = PurePosixPath(rel)
    return bool(rel) and not p.is_absolute() and ".." not in p.parts and "\\" not in rel


def read_manifest(path: Path) -> tuple[dict[str, str], str, list[str]]:
    """Return {relative path: expected digest}, the algorithm, and format errors."""
    errs: list[str] = []
    listed: dict[str, str] = {}
    if path.name == "MANIFEST.json":
        data = json.loads(path.read_text(encoding="utf-8"))
        if data.get("checksum") != "git-blob-sha1" or not isinstance(data.get("files"), dict):
            return {}, "", ["MANIFEST.json is not a git-blob-sha1 file map"]
        listed = dict(data["files"])
        algo = "git-blob-sha1"
    else:
        algo = "sha256"
        for n, line in enumerate(path.read_text(encoding="utf-8").splitlines(), 1):
            m = SHA_LINE.match(line)
            if not m:
                errs.append(f"manifest line {n} is malformed")
            elif m.group(2) in listed:
                errs.append(f"manifest lists {m.group(2)} twice")
            else:
                listed[m.group(2)] = m.group(1)
    errs += [f"unsafe manifest path {r!r}" for r in listed if not safe(r)]
    return listed, algo, errs


def digest(path: Path, algo: str) -> str:
    data = path.read_bytes()
    if algo == "git-blob-sha1":
        return hashlib.sha1(b"blob %d\0" % len(data) + data).hexdigest()
    return hashlib.sha256(data).hexdigest()


def check_content(base: Path, manifest: str) -> list[str]:
    mpath = base / manifest
    if not mpath.is_file():
        return [f"manifest {manifest} is missing"]
    listed, algo, errs = read_manifest(mpath)
    actual: set[str] = set()
    for dirpath, dirnames, filenames in os.walk(base, followlinks=False):
        for d in list(dirnames):
            if (Path(dirpath) / d).is_symlink():
                errs.append(f"symlinked directory {Path(dirpath, d).relative_to(base).as_posix()}")
                dirnames.remove(d)
        for f in filenames:
            full = Path(dirpath) / f
            rel = full.relative_to(base).as_posix()
            if full.is_symlink():
                errs.append(f"symlink {rel} is not allowed")
            elif rel != manifest:
                actual.add(rel)
    errs += [f"listed file {r} is missing" for r in sorted(set(listed) - actual)]
    errs += [f"unlisted file {r}" for r in sorted(actual - set(listed))]
    errs += [f"{r} does not match its manifest hash" for r in sorted(set(listed) & actual) if digest(base / r, algo) != listed[r]]
    return errs


def check_pin_stated(base: Path, pinned: str) -> list[str]:
    errs = []
    for name in ("START_HERE.md", "COMMON_PIN.md"):
        f = base / name
        if f.is_file() and pinned not in f.read_text(encoding="utf-8"):
            errs.append(f"{name} does not state the pinned contract digest")
        elif name == "START_HERE.md" and not f.is_file():
            errs.append("START_HERE.md is missing")
    return errs


def check_core_modules(root: Path, base: Path, modules: list[dict]) -> list[str]:
    """Each core module the package pins: the file matches, and MASTER_PLAYBOOK.md states its path and digest."""
    errs = []
    master = base / "MASTER_PLAYBOOK.md"
    text = master.read_text(encoding="utf-8") if master.is_file() else ""
    for m in modules:
        f = root / m["path"]
        if not safe(m["path"]) or not f.is_file() or f.is_symlink():
            errs.append(f"core module {m['path']} is missing or not a regular file")
        elif hashlib.sha256(f.read_bytes()).hexdigest() != m["sha256"]:
            errs.append(f"core module {m['path']} does not match its pinned SHA-256")
        if not any(m["path"] in line and m["sha256"] in line for line in text.splitlines()):
            errs.append(f"MASTER_PLAYBOOK.md does not state the pin of core module {m['path']}")
    return errs


def main(argv: list[str] | None = None) -> int:
    ap = argparse.ArgumentParser(description=__doc__.splitlines()[0])
    ap.add_argument("--root", type=Path, default=Path(__file__).resolve().parent.parent)
    ap.add_argument("--contract", type=Path, help="a copy of the pinned common contract; checked strictly")
    ap.add_argument("--all", action="store_true", help="every candidate in packages.json")
    ap.add_argument("ids", nargs="*")
    args = ap.parse_args(argv)
    if bool(args.all) == bool(args.ids):
        ap.error("give --all or one or more package ids")
    root = args.root.resolve()
    pkgs = {p["id"]: p for p in json.loads((root / "packages.json").read_text(encoding="utf-8"))["packages"] if p.get("status") == "candidate" and p.get("type") == "playbook"}
    ids = sorted(pkgs) if args.all else args.ids
    unknown = [i for i in ids if i not in pkgs]
    if unknown:
        print(f"ERROR: not a candidate playbook in packages.json: {', '.join(unknown)}")
        return 2
    failed = nothing = checked = False
    for i in ids:
        p = pkgs[i]
        base = root / p["path"]
        if not base.is_dir():
            # A registered candidate whose folder is gone is a failure, never "nothing to verify".
            print(f"FAIL {i}: folder {p['path']} is missing")
            failed = True
            continue
        if "manifest" not in p:
            print(f"NOTHING TO VERIFY {i}: no manifest or pinned contract for this script to check (any checks of its own run separately in CI)")
            if args.contract is not None:
                nothing = True
            continue
        checked = True
        contract = p.get("common_contract") or {}
        pinned = contract.get("sha256", "")
        errs = check_content(base, p["manifest"])
        if not re.fullmatch(r"[0-9a-f]{64}", pinned):
            errs.append("packages.json records no pinned common contract digest")
        else:
            errs += check_pin_stated(base, pinned)
        errs += check_core_modules(root, base, p.get("core_modules", []))
        if args.contract is not None:
            if not args.contract.is_file():
                errs.append(f"contract file {args.contract} is missing")
            elif hashlib.sha256(args.contract.read_bytes()).hexdigest() != pinned:
                errs.append(f"contract file {args.contract} does not match the pinned SHA-256 {pinned}")
        for e in errs:
            print(f"FAIL {i}: {e}")
        if errs:
            failed = True
        elif args.contract is not None:
            print(f"DIGEST OK {i}: content matches {p['manifest']}; contract digest matches the pinned revision")
        else:
            print(f"CONTENT OK {i}: matches {p['manifest']}; {NO_CONTRACT}")
    if args.contract is not None and (nothing or not checked) and not failed:
        # Strict mode was asked for, but something selected had no contract to verify: never report success.
        print("RESULT NOT VERIFIED (strict mode: a selected package has no manifest or pinned contract to verify)")
        return 3
    if failed:
        print("RESULT FAIL")
        return 1
    print("RESULT", "DIGEST OK (contract digest matches the pinned revision)" if args.contract is not None else f"CONTENT OK ({NO_CONTRACT})")
    return 0


if __name__ == "__main__":
    sys.exit(main())
