#!/usr/bin/env python3
"""Build a standalone release ZIP for one package listed in releases.json.

Standard library only. The archive holds the package directory exactly as
committed (manifest included) under its original top-level folder name, so it
unpacks the same way as the source release. Entries are sorted and timestamped
deterministically, so the same commit always yields the same bytes. The ZIP's
own hash differs from the original source archive, whose packer used other
timestamps; content integrity is proved by the package's internal manifest,
which this script re-checks inside the finished ZIP.

Usage: python3 -I scripts/package_release.py PACKAGE_ID [--out dist] [--expect-version X]
Writes <out>/<archive_root>.zip and <out>/<archive_root>.zip.sha256.
"""
from __future__ import annotations

import argparse
import hashlib
import json
import sys
import zipfile
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
import validate  # noqa: E402  (sibling module, standard library only)

FIXED_TIME = (1980, 1, 1, 0, 0, 0)


def build(root: Path, pkg: dict, out: Path) -> Path:
    base = root / pkg["path"]
    files = sorted(p for p in base.rglob("*") if p.is_file())
    out.mkdir(parents=True, exist_ok=True)
    target = out / f"{pkg['archive_root']}.zip"
    with zipfile.ZipFile(target, "w", compression=zipfile.ZIP_DEFLATED, compresslevel=9) as zf:
        for p in files:
            rel = p.relative_to(base).as_posix()
            info = zipfile.ZipInfo(f"{pkg['archive_root']}/{rel}", date_time=FIXED_TIME)
            info.compress_type = zipfile.ZIP_DEFLATED
            mode = 0o755 if p.stat().st_mode & 0o111 else 0o644
            info.external_attr = (0o100000 | mode) << 16
            info.create_system = 3
            zf.writestr(info, p.read_bytes())
    return target


def verify_zip(target: Path, pkg: dict) -> list[str]:
    errs: list[str] = []
    prefix = pkg["archive_root"] + "/"
    with zipfile.ZipFile(target) as zf:
        bad = zf.testzip()
        if bad:
            errs.append(f"CRC failure in {bad}")
        names = zf.namelist()
        if any(not n.startswith(prefix) or not validate.safe_relpath(n) for n in names):
            errs.append("an entry is outside the archive root or has an unsafe path")
        members = {n[len(prefix):]: n for n in names}
        manifest = zf.read(members[pkg["manifest"]]).decode("utf-8")
        if hashlib.sha256(manifest.encode("utf-8")).hexdigest() != pkg["manifest_sha256"]:
            errs.append("packed manifest does not match its pinned SHA-256")
        listed = set()
        for line in manifest.splitlines():
            m = validate.MANIFEST_LINE.match(line)
            if not m:
                continue
            listed.add(m.group(2))
            if m.group(2) not in members:
                errs.append(f"packed archive lacks {m.group(2)}")
            elif hashlib.sha256(zf.read(members[m.group(2)])).hexdigest() != m.group(1):
                errs.append(f"packed {m.group(2)} does not match its manifest hash")
        extra = set(members) - listed - {pkg["manifest"]}
        if extra:
            errs.append(f"packed archive has unlisted entries: {sorted(extra)}")
        if len(names) != pkg["file_count"]:
            errs.append(f"packed archive has {len(names)} entries, expected {pkg['file_count']}")
    return errs


def main(argv: list[str] | None = None) -> int:
    ap = argparse.ArgumentParser(description="Build a standalone release ZIP")
    ap.add_argument("package")
    ap.add_argument("--root", default=Path(__file__).resolve().parent.parent, type=Path)
    ap.add_argument("--out", default="dist", type=Path)
    ap.add_argument("--expect-version", help="fail unless releases.json pins this version")
    args = ap.parse_args(argv)
    root = args.root.resolve()
    inventory = json.loads((root / "releases.json").read_text(encoding="utf-8"))
    pkg = next((p for p in inventory["packages"] if p["id"] == args.package), None)
    if pkg is None:
        print(f"FAIL unknown package {args.package!r}")
        return 2
    if args.expect_version is not None and args.expect_version != pkg["version"]:
        print(f"FAIL tag version {args.expect_version} does not match pinned version {pkg['version']}")
        return 1
    errs = validate.check_package(root, pkg)
    if errs:
        for e in errs:
            print(f"FAIL {e}")
        return 1
    out = args.out if args.out.is_absolute() else root / args.out
    target = build(root, pkg, out)
    errs = verify_zip(target, pkg)
    if errs:
        for e in errs:
            print(f"FAIL {e}")
        return 1
    digest = validate.sha256_file(target)
    (out / f"{target.name}.sha256").write_text(f"{digest}  {target.name}\n", encoding="utf-8")
    print(f"PASS {target.name} {digest} ({pkg['file_count']} files, manifest re-verified inside the ZIP)")
    return 0


if __name__ == "__main__":
    sys.exit(main())
