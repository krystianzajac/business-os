#!/usr/bin/env python3
"""Check candidate playbooks, and any playbook that pins a common contract: their own manifest, and optionally that contract.

Standard library only, read-only, no credentials. Candidates are listed in packages.json with
status "candidate"; none is released. A released playbook that pins a common contract
(common_contract in packages.json) stays covered, so a release does not drop the check.

For each candidate with a manifest:
  1. Content: the manifest's file list equals the package's files exactly (no missing, extra or
     symlinked file, no unsafe path), and every file matches its hash. Format: "sha256  path"
     lines (MANIFEST.sha256, SHA256SUMS.txt), the one the release build reads too. The
     manifest itself must match the SHA-256 that packages.json pins for it (manifest_sha256), so a
     file changed together with its manifest line is still caught. A malformed manifest fails cleanly.
  2. Contract: packages.json records the pinned common contract digest, and the package's
     START_HERE.md (and COMMON_PIN.md, where there is one) states the same digest as a whole
     token (not inside a longer hex string).
     With --contract FILE: the file must exist and its SHA-256 must equal the pinned digest;
     a missing or different file fails; a match reports only that the digest matches the pinned
     revision. Without it, the result is "content checks only, compatibility not asserted".

Usage: python3 -I scripts/check_candidate.py [--root PATH] [--contract FILE] (--all | ID ...)
A digest match says only that the copy is the pinned revision; it does not assert compatibility.

A registered candidate whose folder is missing fails. With --all, a registry that lists no playbook is a pass that says so,
and a registry that lists playbooks of which none could be checked is a failure.

Exit status: 0 all checks run passed, 1 a check failed, 2 bad usage or unknown package,
3 strict mode (--contract) selected a package with nothing to verify.
With --all and no --contract, an empty registry exits 0 with a line that says so.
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


def read_manifest(path: Path) -> tuple[dict[str, str], list[str]]:
    """Return {relative path: expected digest} and format errors."""
    errs: list[str] = []
    listed: dict[str, str] = {}
    try:
        text = path.read_text(encoding="utf-8")
    except UnicodeDecodeError as exc:
        return {}, [f"{path.name} cannot be read: {type(exc).__name__}"]
    for n, line in enumerate(text.splitlines(), 1):
        m = SHA_LINE.match(line)
        if not m:
            errs.append(f"manifest line {n} is malformed")
        elif m.group(2) in listed:
            errs.append(f"manifest lists {m.group(2)} twice")
        else:
            listed[m.group(2)] = m.group(1)
    errs += [f"unsafe manifest path {r!r}" for r in listed if not safe(r)]
    return listed, errs


def check_content(base: Path, manifest: str, pinned: object = None) -> list[str]:
    mpath = base / manifest
    if not mpath.is_file() or mpath.is_symlink():
        return [f"manifest {manifest} is missing"]
    if not (isinstance(pinned, str) and re.fullmatch(r"[0-9a-f]{64}", pinned)):
        return ["packages.json records no pinned manifest digest (manifest_sha256)"]
    if hashlib.sha256(mpath.read_bytes()).hexdigest() != pinned:
        return [f"{manifest} does not match its pinned SHA-256 in packages.json"]
    listed, errs = read_manifest(mpath)
    if not listed:
        return errs or [f"{manifest} lists no file"]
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
    errs += [f"{r} does not match its manifest hash" for r in sorted(set(listed) & actual) if hashlib.sha256((base / r).read_bytes()).hexdigest() != listed[r]]
    return errs


def check_pin_stated(base: Path, pinned: str) -> list[str]:
    errs = []
    for name in ("START_HERE.md", "COMMON_PIN.md"):
        f = base / name
        if f.is_file() and not re.search(rf"(?<![0-9A-Fa-f]){pinned}(?![0-9A-Fa-f])", f.read_text(encoding="utf-8")):
            errs.append(f"{name} does not state the pinned contract digest")
        elif name == "START_HERE.md" and not f.is_file():
            errs.append("START_HERE.md is missing")
    return errs


def main(argv: list[str] | None = None) -> int:
    ap = argparse.ArgumentParser(description=__doc__.splitlines()[0])
    ap.add_argument("--root", type=Path, default=Path(__file__).resolve().parent.parent)
    ap.add_argument("--contract", type=Path, help="a copy of the pinned common contract; checked strictly")
    ap.add_argument("--all", action="store_true", help="every candidate, and every playbook that pins a contract, in packages.json")
    ap.add_argument("ids", nargs="*")
    args = ap.parse_args(argv)
    if bool(args.all) == bool(args.ids):
        ap.error("give --all or one or more package ids")
    root = args.root.resolve()
    registry = json.loads((root / "packages.json").read_text(encoding="utf-8"))
    listed = registry.get("packages") if isinstance(registry, dict) else None
    if not isinstance(listed, list) or not all(isinstance(p, dict) for p in listed):
        # Only a real list can be empty. Any other shape is a broken registry, never "nothing due".
        print("RESULT FAIL (packages.json needs a list called packages, of objects)")
        return 1
    for n, p in enumerate(listed, 1):
        # The fields that decide whether an entry is due must be there before anything is decided.
        missing = [k for k in ("id", "type", "status") if not isinstance(p.get(k), str) or not p[k].strip()]
        if missing:
            print(f"RESULT FAIL (packages.json entry {n} needs a non-empty text for: {', '.join(missing)})")
            return 1
    pkgs = {p["id"]: p for p in listed if p.get("type") == "playbook" and (p.get("status") == "candidate" or p.get("common_contract"))}
    ids = sorted(pkgs) if args.all else args.ids
    unknown = [i for i in ids if i not in pkgs]
    if unknown:
        print(f"ERROR: not a candidate or contract-pinning playbook in packages.json: {', '.join(unknown)}")
        return 2
    if not ids:
        if args.all and args.contract is None:
            # The registry decides: it lists no candidate and no contract-pinning playbook, so nothing was due.
            print("RESULT OK (packages.json lists no candidate and no playbook that pins a contract, so there was nothing to check)")
            return 0
        # A check that was asked for something and finds nothing to check must never report success.
        print("RESULT FAIL (no playbook to check in packages.json)")
        return 1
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
        errs = check_content(base, p["manifest"], p.get("manifest_sha256"))
        if not re.fullmatch(r"[0-9a-f]{64}", pinned):
            errs.append("packages.json records no pinned common contract digest")
        else:
            errs += check_pin_stated(base, pinned)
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
    if args.all and args.contract is None and not checked:
        # The registry lists playbooks, yet none had a manifest to check: that is not success.
        print(f"RESULT FAIL (packages.json lists {len(ids)} playbook(s) and none had a manifest to check)")
        return 1
    print("RESULT", "DIGEST OK (contract digest matches the pinned revision)" if args.contract is not None else f"CONTENT OK ({NO_CONTRACT})")
    return 0


if __name__ == "__main__":
    sys.exit(main())
