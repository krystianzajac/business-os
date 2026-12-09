#!/usr/bin/env python3
"""Check that every package and candidate declares a valid version (core/VERSIONING.md).

Standard library only, read-only, no credentials. Rules:
  1. Every version in releases.json (the core and each package) and packages.json is MAJOR.MINOR.PATCH,
     with -rc.N only for a candidate. A release published before the rule keeps its two-part number
     until its next release; those are listed below by id and version, and nothing else is accepted.
  2. A package whose status is candidate or draft carries -rc.N; any other status carries none.
  3. A package in both files has the same version in each (a two-part legacy number equals X.Y.0).
  4. For each playbook in packages.json, the first line of its entry file (START_HERE.md or README.md)
     names the version as vX.Y.Z or vX.Y.Z-rc.N; NOTICE.md, where present, names it in its credit line.
  5. A tag in releases.json is <id>-v<version>.
  6. No package ships a review or evidence record for a different version: any *REVIEW*.md file in a
     registered package (any case, any depth) whose title names a version must name the package's own.

Usage: python3 -I scripts/check_versions.py [--root PATH]
Exit status: 0 pass, 1 a rule failed, 2 a file could not be read.
"""
from __future__ import annotations

import argparse
import json
import re
import sys
from pathlib import Path

FULL = re.compile(r"\d+\.\d+\.\d+(?:-rc\.\d+)?")
# Published before core/VERSIONING.md, under their original tags; each moves to the full form at its next release.
LEGACY = {("coding", "6.11"), ("gtm", "1.2"), ("design-kit", "1.0"), ("core-v0.1", "0.1")}
CANDIDATE_STATES = {"candidate", "draft"}


def full(v: str) -> str:
    return v + ".0" if re.fullmatch(r"\d+\.\d+", v) else v


REVIEW_VERSION = re.compile(r"(?<![\w.])v(\d+\.\d+(?:\.\d+)?(?:-rc\.\d+)?)(?![\w.]|-rc)")


def review_errors(base: Path, version: str, shown: str) -> list[str]:
    """Rule 6, also run by package_release.py: a review-like file names its own package's version or none."""
    errs = []
    for f in sorted(p for p in base.rglob("*") if p.is_file() and p.suffix.lower() == ".md" and "review" in p.name.lower()):
        lines = [l for l in f.read_text(encoding="utf-8").splitlines() if l.startswith("# ")]
        named = REVIEW_VERSION.findall(lines[0]) if lines else []
        wrong = sorted({v for v in named if full(v) != full(version)})
        if wrong:
            errs.append(f"{shown}/{f.relative_to(base).as_posix()}: a review record for v{', v'.join(wrong)} in a package at {version} (review records live under docs/reviews/)")
    return errs


def check_one(where: str, pid: str, version: object, status: str | None) -> list[str]:
    if not isinstance(version, str):
        return [f"{where} {pid}: version is missing"]
    if (pid, version) in LEGACY:
        return []
    if not FULL.fullmatch(version):
        return [f"{where} {pid}: version {version!r} is not MAJOR.MINOR.PATCH (with -rc.N for a candidate)"]
    rc = "-rc." in version
    if status in CANDIDATE_STATES and not rc:
        return [f"{where} {pid}: a {status} must be X.Y.Z-rc.N, not {version!r}"]
    if status is not None and status not in CANDIDATE_STATES and rc:
        return [f"{where} {pid}: status {status!r} cannot carry a candidate version {version!r}"]
    return []


def main(argv: list[str] | None = None) -> int:
    ap = argparse.ArgumentParser(description=__doc__.splitlines()[0])
    ap.add_argument("--root", type=Path, default=Path(__file__).resolve().parent.parent)
    root = ap.parse_args(argv).root.resolve()
    try:
        rel = json.loads((root / "releases.json").read_text(encoding="utf-8"))
        reg = json.loads((root / "packages.json").read_text(encoding="utf-8"))
    except (OSError, ValueError) as exc:
        print(f"ERROR: cannot read the registries: {exc}")
        return 2
    errs: list[str] = []
    core = rel.get("core", {})
    errs += check_one("releases.json", "core", core.get("version"), "released")
    released = {}
    for p in rel.get("packages", []):
        errs += check_one("releases.json", p.get("id"), p.get("version"), "released")
        released[p.get("id")] = p.get("version")
        tag = p.get("tag")
        if tag is not None and tag != f"{p.get('id')}-v{p.get('version')}":
            errs.append(f"releases.json {p.get('id')}: tag {tag!r} is not {p.get('id')}-v{p.get('version')}")
    for p in reg.get("packages", []):
        pid, version, status = p.get("id"), p.get("version"), p.get("status")
        errs += check_one("packages.json", pid, version, status)
        if pid in released and isinstance(version, str) and full(version) != full(str(released[pid])):
            errs.append(f"packages.json {pid}: version {version!r} differs from releases.json {released[pid]!r}")
        base = root / p.get("path", "")
        if isinstance(version, str) and p.get("path") and base.is_dir():
            errs += review_errors(base, version, p["path"])
        if p.get("type") != "playbook" or not isinstance(version, str) or (pid, version) in LEGACY:
            continue
        entry = next((base / n for n in ("START_HERE.md", "README.md") if (base / n).is_file()), None)
        named = re.compile(rf"(?<![\w.])v{re.escape(version)}(?![\w.]|\.\d|-rc)")
        if entry is None:
            errs.append(f"packages.json {pid}: no START_HERE.md or README.md to carry the version")
        elif not named.search(entry.read_text(encoding="utf-8").splitlines()[0] if entry.stat().st_size else ""):
            errs.append(f"{entry.relative_to(root).as_posix()}: first line does not name v{version}")
        notice = base / "NOTICE.md"
        if notice.is_file() and not named.search(notice.read_text(encoding="utf-8")):
            errs.append(f"{notice.relative_to(root).as_posix()}: does not name v{version}")
    for e in errs:
        print(f"FAIL {e}")
    print("RESULT", "FAIL" if errs else "PASS", f"({len(errs)} problem(s))")
    return 1 if errs else 0


if __name__ == "__main__":
    sys.exit(main())
