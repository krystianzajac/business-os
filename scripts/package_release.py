#!/usr/bin/env python3
"""Build a standalone release ZIP for one package listed in releases.json.

Standard library only. The archive holds the package directory exactly as
committed (manifest included) under its original top-level folder name, so it
unpacks the same way as the source release. Entries are sorted and timestamped
deterministically, so the same commit built with the same Python and zlib gives the
same bytes; another zlib may compress differently, which changes the ZIP's hash but
not its content. The ZIP's
own hash differs from the original source archive, whose packer used other
timestamps; content integrity is proved by the package's internal manifest,
which this script re-checks inside the finished ZIP.

Beside the package, at the top of the archive folder, the build adds the
licence material and the source identification, none of them in the manifest:
LICENSE (CC BY-SA 4.0), LICENSING.md, LICENSES/Apache-2.0.txt when the package
holds software, and SOURCE.txt (package, version, tag, public repository,
exact commit, which files are under which licence, and an attribution line).
The commit is passed in (--commit, or GITHUB_SHA in GitHub Actions) and must be the
checked-out HEAD, with no uncommitted or untracked change in the package folder, the
licence files or releases.json: so the package and the licence material added beside it
are exactly that commit's, although only the package is in its manifest.

On any failure after the build starts, including a failure to write the checksum, neither
<asset>.zip nor <asset>.zip.sha256 is left, and the exit status is not zero.

Usage: python3 -I scripts/package_release.py PACKAGE_ID --commit SHA [--out dist] [--expect-version X]
Writes <out>/<asset>.zip and <out>/<asset>.zip.sha256, where <asset> is the archive
folder name with spaces and underscores turned into hyphens: GitHub renames
release assets with spaces, which would break the checksum file. Inside the
ZIP the folder keeps its original name.

A release not yet published must hold NOTICE.md in its package folder, listed in
its manifest; without it the build fails. Releases already published are exempt.
"""
from __future__ import annotations

import argparse
import hashlib
import json
import os
import re
import subprocess
import sys
import zipfile
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
import validate  # noqa: E402  (sibling module, standard library only)
import check_versions  # noqa: E402  (sibling module, standard library only)

FIXED_TIME = (1980, 1, 1, 0, 0, 0)
# Executable software, scripts and tests: Apache-2.0 (LICENSING.md). Every other file: CC BY-SA 4.0.
SOFTWARE_SUFFIXES = {".py", ".js", ".mjs", ".cjs", ".sh", ".yml", ".yaml"}
COMMIT = re.compile(r"[0-9a-f]{40}")


def check_source(root: Path, commit: str, paths: list[str]) -> list[str]:
    """The archive's files must be the named commit's: HEAD is that commit, and nothing it packs is changed."""
    def git(*args: str) -> str:
        return subprocess.run(["git", "-C", str(root), *args], check=True, capture_output=True, text=True).stdout
    try:
        head = git("rev-parse", "--verify", "HEAD").strip()
        dirty = git("status", "--porcelain=v1", "--untracked-files=all", "--ignored=matching", "--", *paths)
    except (OSError, subprocess.CalledProcessError) as exc:
        raise SourceUnknown(f"cannot confirm the source: {root} is not a git checkout git can read ({type(exc).__name__})")
    if head != commit:
        return [f"--commit {commit} is not the checked-out HEAD {head}"]
    if dirty.strip():
        return ["uncommitted or untracked changes in what the archive packs: "
                + ", ".join(sorted({l[3:] for l in dirty.splitlines()}))]
    return []


class SourceUnknown(Exception):
    pass


def full_version(v: str) -> str:
    """core/VERSIONING.md: a tag made before the rule (coding-v6.11) reads as the full number (6.11.0)."""
    return v + ".0" if re.fullmatch(r"\d+\.\d+", v) else v


def asset_name(pkg: dict) -> str:
    """The ZIP's file name: space-free, so a downloaded asset keeps the name its .sha256 file gives."""
    return re.sub(r"[ _]+", "-", pkg["archive_root"]) + ".zip"


def software_files(root: Path, pkg: dict) -> list[str]:
    base = root / pkg["path"]
    return sorted(p.relative_to(base).as_posix() for p in base.rglob("*") if p.is_file() and p.suffix in SOFTWARE_SUFFIXES)


def check_notice(root: Path, pkg: dict) -> list[str]:
    """Every release not yet published carries NOTICE.md (the credit line and licence notice) in its own folder,
    listed in its manifest, because adopters often copy only that folder. Releases published before the rule
    are immutable and are rebuilt as they were."""
    if pkg.get("published") is True:
        return []
    label = f"{pkg['id']} v{pkg['version']}"
    notice = root / pkg["path"] / "NOTICE.md"
    if not notice.is_file() or notice.is_symlink():
        return [f"{label}: NOTICE.md is missing from the package folder"]
    mpath = root / pkg["path"] / pkg["manifest"]
    if not mpath.is_file():
        return [f"{label}: manifest {pkg['manifest']} is missing"]
    manifest = mpath.read_text(encoding="utf-8")
    if not any(m and m.group(2) == "NOTICE.md" for m in map(validate.MANIFEST_LINE.match, manifest.splitlines())):
        return [f"{label}: NOTICE.md is not listed in {pkg['manifest']}"]
    return []


def release_files(root: Path, pkg: dict, repository: str, commit: str) -> dict[str, bytes]:
    """The licence material and source identification added beside the package, by archive-relative path."""
    software = software_files(root, pkg)
    tag = f"{pkg['id']}-v{pkg['version']}"
    title = f"{pkg['name']} v{pkg['version']}"
    lines = [
        title,
        "",
        f"Release tag: {tag}",
        f"Source repository: {repository}",
        f"Commit: {commit}",
        f"Folder in the repository: {pkg['path']}",
        "",
        "Licences",
    ]
    if software:
        lines += ["- Apache License 2.0 (LICENSES/Apache-2.0.txt): the software, scripts and tests, which are these files:"]
        lines += [f"    {s}" for s in software]
        lines += ["- Creative Commons Attribution-ShareAlike 4.0 International (LICENSE): every other file, including this one."]
    else:
        lines += ["- Creative Commons Attribution-ShareAlike 4.0 International (LICENSE): every file. The package holds no software."]
    lines += [
        "LICENSING.md explains the scope. Third-party material keeps its own terms.",
        "",
        "Attribution",
        f"{title}, AI Business OS project, {repository}, commit {commit}, "
        + ("CC BY-SA 4.0 and Apache-2.0" if software else "CC BY-SA 4.0") + ". Say what you changed.",
        "",
        "Checking",
        f"{pkg['manifest']} lists every file of the package. The licence files and this file are added by the release build and are not in it.",
    ]
    added = {
        "LICENSE": (root / "LICENSE").read_bytes(),
        "LICENSING.md": (root / "LICENSING.md").read_bytes(),
        "SOURCE.txt": ("\n".join(lines) + "\n").encode("utf-8"),
    }
    if software:
        added["LICENSES/Apache-2.0.txt"] = (root / "LICENSES" / "Apache-2.0.txt").read_bytes()
    return added


def build(root: Path, pkg: dict, out: Path, added: dict[str, bytes]) -> Path:
    base = root / pkg["path"]
    entries = [(p.relative_to(base).as_posix(), p.read_bytes(), 0o755 if p.stat().st_mode & 0o111 else 0o644)
               for p in base.rglob("*") if p.is_file()]
    entries += [(rel, data, 0o644) for rel, data in added.items()]
    out.mkdir(parents=True, exist_ok=True)
    target = out / asset_name(pkg)
    with zipfile.ZipFile(target, "w", compression=zipfile.ZIP_DEFLATED, compresslevel=9) as zf:
        for rel, data, mode in sorted(entries):
            info = zipfile.ZipInfo(f"{pkg['archive_root']}/{rel}", date_time=FIXED_TIME)
            info.compress_type = zipfile.ZIP_DEFLATED
            info.external_attr = (0o100000 | mode) << 16
            info.create_system = 3
            zf.writestr(info, data)
    return target


def verify_zip(target: Path, pkg: dict, added: dict[str, bytes]) -> list[str]:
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
        for rel, data in added.items():
            if rel not in members:
                errs.append(f"packed archive lacks the release file {rel}")
            elif zf.read(members[rel]) != data:
                errs.append(f"packed release file {rel} differs from what the build added")
        extra = set(members) - listed - {pkg["manifest"]} - set(added)
        if extra:
            errs.append(f"packed archive has unlisted entries: {sorted(extra)}")
        expected = pkg["file_count"] + len(added)
        if len(names) != expected:
            errs.append(f"packed archive has {len(names)} entries, expected {expected}")
    return errs


def main(argv: list[str] | None = None) -> int:
    ap = argparse.ArgumentParser(description="Build a standalone release ZIP")
    ap.add_argument("package")
    ap.add_argument("--root", default=Path(__file__).resolve().parent.parent, type=Path)
    ap.add_argument("--out", default="dist", type=Path)
    ap.add_argument("--expect-version", help="fail unless releases.json pins this version")
    ap.add_argument("--commit", default=os.environ.get("GITHUB_SHA"),
                    help="the full commit the archive is built from (default: GITHUB_SHA in GitHub Actions)")
    args = ap.parse_args(argv)
    root = args.root.resolve()
    inventory = json.loads((root / "releases.json").read_text(encoding="utf-8"))
    pkg = next((p for p in inventory["packages"] if p["id"] == args.package), None)
    if pkg is None:
        print(f"FAIL unknown package {args.package!r}")
        return 2
    if args.expect_version is not None and full_version(args.expect_version) != full_version(pkg["version"]):
        print(f"FAIL tag version {args.expect_version} does not match pinned version {pkg['version']}")
        return 1
    if not args.commit or not COMMIT.fullmatch(args.commit):
        print("FAIL --commit must be the full 40-character commit the archive is built from")
        return 2
    repository = inventory.get("repository", "")
    if not re.fullmatch(r"https://\S+", repository):
        print("FAIL releases.json has no public repository address")
        return 2
    out = args.out if args.out.is_absolute() else root / args.out
    target = out / asset_name(pkg)
    checksum = out / f"{target.name}.sha256"
    for stale in (target, checksum):
        stale.unlink(missing_ok=True)
    try:
        errs = check_source(root, args.commit, [pkg["path"], "LICENSE", "LICENSING.md", "LICENSES", "releases.json"])
    except SourceUnknown as exc:
        print(f"FAIL {exc}")
        return 2
    if errs:
        for e in errs:
            print(f"FAIL {e}")
        return 1
    # The notice check reads the manifest, so it runs only once the package itself has passed.
    errs = validate.check_package(root, pkg) or check_notice(root, pkg) or check_versions.review_errors(root / pkg["path"], pkg["version"], pkg["path"], pkg["id"])
    if errs:
        for e in errs:
            print(f"FAIL {e}")
        return 1
    try:
        added = release_files(root, pkg, repository, args.commit)
    except OSError as exc:
        print(f"FAIL cannot read the licence material: {exc}")
        return 1
    clash = sorted(rel for rel in added if (root / pkg["path"] / rel).exists())
    if clash:
        print(f"FAIL the package already holds {clash}; the release files would overwrite it")
        return 1
    try:
        target = build(root, pkg, out, added)
        errs = verify_zip(target, pkg, added)
    except Exception:
        target.unlink(missing_ok=True)
        raise
    if errs:
        target.unlink(missing_ok=True)
        for e in errs:
            print(f"FAIL {e}")
        return 1
    # B32: a ZIP is never left without its checksum. If the checksum cannot be written, both go.
    try:
        digest = validate.sha256_file(target)
        checksum.write_text(f"{digest}  {target.name}\n", encoding="utf-8")
    except BaseException as exc:
        target.unlink(missing_ok=True)
        checksum.unlink(missing_ok=True)
        if not isinstance(exc, Exception):
            raise
        print(f"FAIL cannot write the checksum, so the ZIP was removed too: {type(exc).__name__}: {exc}")
        return 1
    print(f"PASS {target.name} {digest} ({pkg['file_count']} files and {len(added)} release files, manifest re-verified inside the ZIP)")
    return 0


if __name__ == "__main__":
    sys.exit(main())
