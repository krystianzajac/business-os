#!/usr/bin/env python3
"""Check that every package and candidate declares a valid version (core/VERSIONING.md).

Standard library only, read-only, no credentials. Rules:
  1. Every version in releases.json (the core and each package) and packages.json is MAJOR.MINOR.PATCH in
     ASCII digits with no leading zero, with -rc.N (N from 1) only for a candidate or draft.
  2. Status: candidate or draft carries -rc.N; "released" and "release prepared" carry none. A package in
     releases.json has the same version in packages.json (6.11 equals 6.11.0), is "released" in both when
     published and "release prepared" in both when not.
  3. Releases published before the rule keep their two-part numbers until their next release. Only the
     pairs listed in LEGACY, and only while still released (and published, for releases.json entries), are
     exempt, and they are exempt only from the form check: never from the status rules.
  4. Every other package states its version where core/VERSIONING.md says: the first line of its entry file
     (START_HERE.md, README.md, RECIPE.md, CONTRACT.md) names vX.Y.Z[-rc.N]; NOTICE.md exists in its folder
     and names it; a recipe's "ID, revision, status" row names exactly one version, its own. Inside the
     package, any Markdown file whose first line names a version, and any JSON file whose
     top-level "version" is set, names the package's own (CHANGELOG.md, which keeps history, is exempt).
  5. A tag in releases.json is <id>-v<version>.
  6. No package ships a review or evidence record for a different version. A file whose name contains
     REVIEW or EVIDENCE (any case) and ends in .md, wherever it sits: its title may name only the package's
     version; and, in every package, if it names any version anywhere (vX.Y, vX.Y.Z or a bare X.Y.Z, each
     with or without -rc.N) or carries any filled-in "Reviewed:" line, it carries exactly one line
     "Reviewed: <package id> <version>" naming this package and version, so cited dependencies are allowed.
     A form under a templates/ folder (for example a management review agenda) is checked on its title and
     on any filled-in "Reviewed:" line; its worked examples may cite the business's own document versions.

Usage: python3 -I scripts/check_versions.py [--root PATH]
Exit status: 0 pass, 1 a rule failed, 2 a file could not be read.
"""
from __future__ import annotations

import argparse
import json
import re
import sys
from pathlib import Path

N = r"(?:0|[1-9][0-9]*)"
FULL = re.compile(rf"{N}\.{N}\.{N}(?:-rc\.[1-9][0-9]*)?")
# Published before core/VERSIONING.md, under their original tags; each moves to the full form at its next release.
LEGACY = {("coding", "6.11"), ("gtm", "1.2"), ("design-kit", "1.0"), ("core-v0.1", "0.1")}
CANDIDATE_STATES = {"candidate", "draft"}
RELEASE_STATES = {"released", "release prepared"}
ENTRY_NAMES = ("START_HERE.md", "README.md", "RECIPE.md", "CONTRACT.md")
# A version as written in prose: v1.2, v1.2.3, v1.2.3-rc.4 (ASCII digits only).
MENTION = re.compile(r"(?<![\w.])v([0-9]+(?:\.[0-9]+){1,3}(?:-rc\.[0-9]+)?)(?![\w]|\.[0-9])")
# A bare three-part version, as a record or a revision cell may write one without the v: 0.9.0, 0.2.0-rc.2.
BARE = re.compile(r"(?<![\w.])([0-9]+\.[0-9]+\.[0-9]+(?:-rc\.[0-9]+)?)(?![\w]|\.[0-9])")
# Any version in a recipe's revision cell, with or without the v: one version there is the rule, so 0.2 counts too.
ANY_VERSION = re.compile(r"(?<![\w.])v?([0-9]+(?:\.[0-9]+){1,3}(?:-rc\.[0-9]+)?)(?![\w]|\.[0-9])")
REVIEWED = re.compile(r"^Reviewed: ([a-z0-9-]+) v?(\S+)$", re.M)
# Any filled-in declaration; a blank form's placeholder ("Reviewed: <package id> <version>") is not one.
ANY_REVIEWED = re.compile(r"^Reviewed:(?![ \t]*<)", re.M)
# Titles that declare a version. A script's first-line comment often names the release a feature came in, so it is not read.
SCRIPT_SUFFIXES = {".md"}


def full(v: str) -> str:
    return v + ".0" if re.fullmatch(rf"{N}\.{N}", v) else v


def named(version: str) -> re.Pattern:
    return re.compile(rf"(?<![\w.])v{re.escape(version)}(?![\w.]|\.[0-9]|-rc)")


def is_record(f: Path) -> bool:
    """A review or evidence record, wherever it sits: a completed form under templates/ is checked too."""
    up = f.name.upper()
    return f.suffix.lower() == ".md" and ("REVIEW" in up or "EVIDENCE" in up)


def is_form(f: Path, base: Path) -> bool:
    """A form under a templates folder, whose worked examples may cite the business's own document versions."""
    return any(part.lower() == "templates" for part in f.relative_to(base).parts[:-1])


def versions_in(text: str) -> set[str]:
    """Every version a record names: v-prefixed (vX.Y and longer) or a bare X.Y.Z."""
    return set(MENTION.findall(text)) | set(BARE.findall(text))


def review_errors(base: Path, version: str, shown: str, pid: str) -> list[str]:
    """Rule 6, also run by package_release.py, so a release fails on it."""
    errs = []
    for f in sorted(p for p in base.rglob("*") if p.is_file() and is_record(p)):
        rel = f"{shown}/{f.relative_to(base).as_posix()}"
        text = f.read_text(encoding="utf-8")
        titles = [l for l in text.splitlines() if l.startswith("# ")]
        wrong = sorted({v for v in versions_in(titles[0] if titles else "") if full(v) != full(version)})
        if wrong:
            errs.append(f"{rel}: a review record for v{', v'.join(wrong)} in a package at {version} (review records live under docs/reviews/)")
            continue
        # A declaration alone names a version: a record for 0.9.0 may say so only in its Reviewed line. A form's
        # worked example may cite a business's own SOP v1.1, so a form is held to its title and to any declaration.
        if not ANY_REVIEWED.search(text) and (is_form(f, base) or not versions_in(text)):
            continue
        decl = REVIEWED.findall(text)
        if len(decl) != 1 or len(ANY_REVIEWED.findall(text)) != 1:
            errs.append(f"{rel}: names a version but does not declare exactly one 'Reviewed: {pid} {version}' line")
        elif decl[0][0] != pid or full(decl[0][1]) != full(version):
            errs.append(f"{rel}: declares 'Reviewed: {decl[0][0]} {decl[0][1]}', not this package ({pid} {version})")
    return errs


def form_errors(where: str, pid: str, version: object, status: object, legacy: bool) -> list[str]:
    if not isinstance(version, str) or not version:
        return [f"{where} {pid}: version is missing"]
    if status not in CANDIDATE_STATES | RELEASE_STATES:
        return [f"{where} {pid}: status {status!r} is not one of {sorted(CANDIDATE_STATES | RELEASE_STATES)}"]
    if legacy:
        return []
    if not version.isascii() or not FULL.fullmatch(version):
        return [f"{where} {pid}: version {version!r} is not MAJOR.MINOR.PATCH (ASCII digits, no leading zero; -rc.N for a candidate)"]
    rc = "-rc." in version
    if status in CANDIDATE_STATES and not rc:
        return [f"{where} {pid}: a {status} must be X.Y.Z-rc.N, not {version!r}"]
    if status in RELEASE_STATES and rc:
        return [f"{where} {pid}: status {status!r} cannot carry a candidate version {version!r}"]
    return []


def package_file_errors(base: Path, shown: str, version: str) -> list[str]:
    errs = []
    want = named(version)
    for f in sorted(p for p in base.rglob("*") if p.is_file()):
        rel = f"{shown}/{f.relative_to(base).as_posix()}"
        if f.name == "CHANGELOG.md":
            continue
        if f.suffix in SCRIPT_SUFFIXES:
            try:
                first = f.read_text(encoding="utf-8").split("\n", 1)[0]
            except UnicodeDecodeError:
                continue
            if MENTION.search(first) and not want.search(first) and not is_dependency(first):
                errs.append(f"{rel}: first line names {', '.join('v' + v for v in MENTION.findall(first))}, not v{version}")
        elif f.suffix == ".json" and f.name != "MANIFEST.json":
            try:
                data = json.loads(f.read_text(encoding="utf-8"))
            except (UnicodeDecodeError, ValueError):
                continue
            if isinstance(data, dict) and "version" in data and data["version"] != version:
                errs.append(f"{rel}: top-level version {data['version']!r} is not {version!r}")
    return errs


def is_dependency(line: str) -> bool:
    """A title about another package's version, such as the pinned common architecture, is not a declaration."""
    return bool(re.search(r"(?i)common architecture|contract|pin\b|requires|compatib", line))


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
    errs += form_errors("releases.json", "core", core.get("version"), "released", False)
    released: dict[str, dict] = {}
    for p in rel.get("packages", []):
        pid, version = p.get("id"), p.get("version")
        status = "released" if p.get("published") is True else "release prepared"
        if p.get("status") != status:
            errs.append(f"releases.json {pid}: status {p.get('status')!r} with published {p.get('published')!r}; expected {status!r}")
        errs += form_errors("releases.json", pid, version, status, (pid, version) in LEGACY and status == "released")
        released[pid] = {"version": version, "status": status}
        tag = p.get("tag")
        if tag is not None and tag != f"{pid}-v{version}":
            errs.append(f"releases.json {pid}: tag {tag!r} is not {pid}-v{version}")
    for p in reg.get("packages", []):
        pid, version, status = p.get("id"), p.get("version"), p.get("status")
        r = released.get(pid)
        legacy = (pid, version) in LEGACY and status == "released" and (r is None or r["status"] == "released")
        errs += form_errors("packages.json", pid, version, status, legacy)
        if r is not None:
            if not isinstance(version, str) or full(version) != full(str(r["version"])):
                errs.append(f"packages.json {pid}: version {version!r} differs from releases.json {r['version']!r}")
            if status != r["status"]:
                errs.append(f"packages.json {pid}: status {status!r}, but releases.json says {r['status']!r}")
        elif status in RELEASE_STATES and not legacy:
            errs.append(f"packages.json {pid}: status {status!r} but no releases.json entry")
        if not isinstance(version, str) or not p.get("path"):
            continue
        base = root / p["path"]
        if not base.is_dir():
            continue
        errs += review_errors(base, version, p["path"], pid)
        if legacy:
            continue
        want = named(version)
        entry = base / p.get("entry", "") if p.get("entry") else next((base / n for n in ENTRY_NAMES if (base / n).is_file()), None)
        if entry is None or not entry.is_file():
            errs.append(f"packages.json {pid}: no entry file to carry the version")
        else:
            lines = entry.read_text(encoding="utf-8").splitlines()
            if not lines or not want.search(lines[0]):
                errs.append(f"{entry.relative_to(root).as_posix()}: first line does not name v{version}")
            if p.get("type") == "recipe":
                rows = [l for l in lines if l.startswith("| ID, revision, status |")]
                cell = rows[0].split("|")[2] if len(rows) == 1 and rows[0].count("|") >= 3 else ""
                found = ANY_VERSION.findall(cell)
                if len(rows) != 1 or [full(v) for v in found] != [version]:
                    errs.append(f"{entry.relative_to(root).as_posix()}: the revision row must name exactly one version, v{version} (found {found or 'none'})")
        notice = base / "NOTICE.md"
        if not notice.is_file():
            errs.append(f"{p['path']}/NOTICE.md: missing")
        elif not want.search(notice.read_text(encoding="utf-8")):
            errs.append(f"{p['path']}/NOTICE.md: does not name v{version}")
        if p.get("type") in ("playbook", "contract", "overlay"):
            errs += package_file_errors(base, p["path"], version)
    for e in errs:
        print(f"FAIL {e}")
    print("RESULT", "FAIL" if errs else "PASS", f"({len(errs)} problem(s))")
    return 1 if errs else 0


if __name__ == "__main__":
    sys.exit(main())
