#!/usr/bin/env python3
"""Check that every package and candidate declares a valid version (core/VERSIONING.md).

Standard library only, read-only, no credentials. Rules:
  1. Every version in releases.json (the core and each package) and packages.json is MAJOR.MINOR.PATCH in
     ASCII digits with no leading zero, with -rc.N (N from 1) only for a candidate or draft.
  2. Status: candidate or draft carries -rc.N; "released" carries none; "release prepared" may carry one, for a
     release candidate that is open for field testing (core/VERSIONING.md, "Candidates"). A package in
     releases.json has the same version in packages.json (6.11 equals 6.11.0), is "released" in both when
     published and "release prepared" in both when not. Each release is in both files: one that is missing
     from either fails. The core is the one exception: releases.json lists it under "core".
  3. Releases published before the rule keep their two-part numbers until their next release. Only the
     pairs listed in LEGACY, and only while still released (and published, for releases.json entries), are
     exempt, and they are exempt only from the form check: never from the status rules.
  4. Every other package states its version where core/VERSIONING.md says: the first line of its entry file
     (START_HERE.md, README.md, RECIPE.md, CONTRACT.md) names vX.Y.Z[-rc.N]; NOTICE.md exists in its folder
     and names it; a recipe's "ID, revision, status" row names exactly one version, its own. Inside the
     package, any Markdown file whose first line names a version, and any JSON file whose
     top-level "version" is set, names the package's own (CHANGELOG.md, which keeps history, is exempt).
  5. A tag in releases.json is <id>-v<version>.
  5a. An entry that is not published may keep a "last_published" record: the last published version of the package,
     with its tag, release URL, release date and asset (name and SHA-256), so that an installation on it still
     finds its upgrade path while the next version is a candidate (recipes/stay-current). The record is a final
     version, older than the entry's own, with its own tag; a published entry holds none, because it is the record. Its
     values are the ones that release had: none is the entry's own manifest hash, its manifest hash, file count and tag
     are those of the version's tag (without a tag: of the newest commit that had the version), and its ZIP SHA-256 is
     the one the release notes give.
  5a2. A track file (TRACK/track.json, TRACK/tracks/*.json) that differs from the one last released carries a new
     track_version, wording included.
  5b. A candidate that has been handed out (its tag or ZIP is published) is recorded in "candidate_release" on its
     unpublished releases.json entry: version (the entry's own), tag, release URL, release date, the full commit the tag
     points at, and the ZIP (name and SHA-256). It never makes the entry "released" or published. The record may exist only
     for the entry's own -rc.N, and README.md must name its tag.
  5c. A candidate's number is fixed while its tag exists and its version is still the package's current version: the
     package files, the recipe list and the recipes, as the tagged commit holds them, are byte for byte those of this tree,
     and so are the licence files. The tag, not the record, decides: a record without its tag, a tag without its record, a
     checkout without tags (a shallow clone), and a Git or recipe lookup that fails are errors, never a pass. A genuine
     step to the next -rc.N has no tag yet and starts free. A checkout without a .git folder has nothing to read and is
     skipped unless a record needs it. This check is offline and sees the tags as of this checkout: it cannot see a tag
     that the remote has and this checkout lacks, and prints one line that says so. The places that read the remote are
     scripts/hand_out_candidate.py, which fetches the tags first, and the hosted jobs, which fetch the full history.
  6. No package ships a review or evidence record for a different version. A file whose name contains
     REVIEW or EVIDENCE (any case) and ends in .md: its title may name only the package's version; and, in
     every package, if it names any version anywhere, it carries the line
     "Reviewed: <package id> <version>" naming this package and version, so cited dependencies are allowed.
     Blank forms under a templates/ or FORMS/ folder (for example a management review agenda) are not records.

  7. Every packages.json entry names this repository in "repo".
  8. A manifest pin ("manifest_sha256") in packages.json is the SHA-256 of the package's manifest file, the one
     that releases.json names or, without an entry there, the package itself.

Usage: python3 -I scripts/check_versions.py [--root PATH]
Exit status: 0 pass, 1 a rule failed, 2 a file could not be read.
"""
from __future__ import annotations

import argparse
import hashlib
import json
import io
import re
import subprocess
import sys
import tarfile
import tempfile
from pathlib import Path

N = r"(?:0|[1-9][0-9]*)"
FULL = re.compile(rf"{N}\.{N}\.{N}(?:-rc\.[1-9][0-9]*)?")
# Published before core/VERSIONING.md, under their original tags; each moves to the full form at its next release.
LEGACY = {("coding", "6.11"), ("gtm", "1.2"), ("design-kit", "1.0"), ("core-v0.1", "0.1")}
# The one release that releases.json lists under "core", not under "packages".
CORE_ID = "core-v0.1"
# Every package lives in this repository; the registry's "repo" field says so.
REPO = "business-os"
CANDIDATE_STATES = {"candidate", "draft"}
RELEASE_STATES = {"released", "release prepared"}
ENTRY_NAMES = ("START_HERE.md", "README.md", "RECIPE.md", "CONTRACT.md")
# A version as written in prose: v1.2, v1.2.3, v1.2.3-rc.4 (ASCII digits only).
MENTION = re.compile(r"(?<![\w.])v([0-9]+(?:\.[0-9]+){1,3}(?:-rc\.[0-9]+)?)(?![\w]|\.[0-9])")
REVIEWED = re.compile(r"^Reviewed: ([a-z0-9-]+) v?(\S+)$", re.M)
# Titles that declare a version. A script's first-line comment often names the release a feature came in, so it is not read.
SCRIPT_SUFFIXES = {".md"}


def full(v: str) -> str:
    return v + ".0" if re.fullmatch(rf"{N}\.{N}", v) else v


def named(version: str) -> re.Pattern:
    return re.compile(rf"(?<![\w.])v{re.escape(version)}(?![\w.]|\.[0-9]|-rc)")


def is_record(f: Path, base: Path) -> bool:
    """A review or evidence record, or the form for one."""
    up = f.name.upper()
    return f.suffix.lower() == ".md" and ("REVIEW" in up or "EVIDENCE" in up)


def is_blank_form(f: Path, base: Path, text: str, pid: str) -> bool:
    """A form in a templates or FORMS folder, not filled in for a package. It may name versions of other things, such as
    an SOP. It is filled in once its title names a version, it has a 'Reviewed:' line with a version, or its text names
    this package with a version."""
    if not any(part.lower() in ("templates", "forms") for part in f.relative_to(base).parts[:-1]):
        return False
    title = next((l for l in text.splitlines() if l.startswith("# ")), "")
    declared = any(re.match(r"v?[0-9]", v) for _, v in REVIEWED.findall(text))
    return not (MENTION.search(title) or declared or names_package_version(text, pid))


def names_package_version(text: str, pid: str) -> bool:
    """'Finance 1.5.0', 'Finance v1.5' or 'finance playbook version 1.5'. Without 'v' or 'version' only the full three-part
    form counts, so 'Finance: 1.5 hours' is an amount; a date, a sum of money and a four-part number are no version either."""
    name = rf"(?i)(?<![\w-]){re.escape(pid).replace(re.escape('-'), '[- ]')}(?: playbook)?[ :,]+"
    end = r"(?![\w]|\.[0-9])"
    if re.search(rf"{name}(?:version:? v?|v){N}(?:\.{N}){{1,2}}(?:-rc\.[0-9]+)?{end}", text) or re.search(rf"{name}{N}\.{N}\.{N}-rc\.[0-9]+{end}", text):
        return True                                  # marked as a version: any number in the version grammar
    for m in re.finditer(rf"{name}({N})\.({N})\.({N}){end}", text):
        a, b, c = m.groups()
        date = 1 <= int(a) <= 31 and 1 <= int(b) <= 12 and (len(c) == 4 or len(c) == 2 and int(c) >= 20)
        if not date and not (len(b) == 3 and len(c) == 3):       # 1.234.567 is a sum of money
            return True
    return False


def review_errors(base: Path, version: str, shown: str, pid: str) -> list[str]:
    """Rule 6, also run by package_release.py, so a release fails on it."""
    errs = []
    for f in sorted(p for p in base.rglob("*") if p.is_file() and is_record(p, base)):
        rel = f"{shown}/{f.relative_to(base).as_posix()}"
        text = f.read_text(encoding="utf-8")
        if is_blank_form(f, base, text, pid):
            continue
        titles = [l for l in text.splitlines() if l.startswith("# ")]
        wrong = sorted({v for v in MENTION.findall(titles[0] if titles else "") if full(v) != full(version)})
        if wrong:
            errs.append(f"{rel}: a review record for v{', v'.join(wrong)} in a package at {version} (review records live under docs/reviews/)")
            continue
        decl = REVIEWED.findall(text)
        in_form = any(part.lower() in ("templates", "forms") for part in f.relative_to(base).parts[:-1])
        if not (MENTION.search(text) or in_form):
            continue
        if len(decl) != 1:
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
    if status == "released" and rc:
        return [f"{where} {pid}: status {status!r} cannot carry a candidate version {version!r}"]
    return []


def number(v: str) -> tuple:
    return tuple(int(x) for x in full(v).split("-")[0].split("."))


def last_published_errors(pid: str, entry: dict) -> list[str]:
    """Rule 5a. Only a package that is not published may hold the record."""
    rec = entry.get("last_published")
    where = f"releases.json {pid}: last_published"
    if rec is None:
        return []
    if entry.get("published") is True:
        return [f"{where} on a published entry; the entry is the published record"]
    if not isinstance(rec, dict):
        return [f"{where} is not an object"]
    version = rec.get("version")
    if not isinstance(version, str) or not version.isascii() or not FULL.fullmatch(full(version)) or "-rc." in version:
        return [f"{where} version {version!r} is not a final MAJOR.MINOR.PATCH"]
    errs = []
    if rec.get("tag") != f"{pid}-v{version}":
        errs.append(f"{where} tag {rec.get('tag')!r} is not {pid}-v{version}")
    asset = rec.get("asset")
    if not isinstance(asset, dict) or not asset.get("name") or not re.fullmatch(r"[0-9a-f]{64}", str(asset.get("sha256"))):
        errs.append(f"{where} needs an asset with a name and a 64-character SHA-256")
    if not isinstance(rec.get("release_url"), str) or not rec["release_url"].startswith("https://"):
        errs.append(f"{where} needs the https release address")
    if not rec.get("release_date"):
        errs.append(f"{where} needs its release date")
    try:
        if number(version) >= number(str(entry.get("version"))):
            errs.append(f"{where} version {version} is not older than the entry's {entry.get('version')}")
    except ValueError:
        pass
    return errs


def git(root: Path, *args: str) -> subprocess.CompletedProcess:
    return subprocess.run(["git", "-C", str(root), *args], capture_output=True, text=True)


def entry_of_release(root: Path, pid: str, version) -> tuple[dict, str, str]:
    """The package's releases.json entry as that version had it, and where it was read: at the version's tag, or else
    in the newest commit of this history whose entry had the version. Nothing where the repository has neither."""
    def entry_at(ref: str) -> dict:
        shown = git(root, "show", f"{ref}:releases.json")
        if shown.returncode:
            return {}
        try:
            return next((p for p in json.loads(shown.stdout)["packages"] if p.get("id") == pid), {})
        except (ValueError, KeyError, TypeError, AttributeError):
            return {}

    tag = f"{pid}-v{version}"
    then = entry_at(f"refs/tags/{tag}")
    if then.get("version") == version:
        return then, f"the tag {tag}", f"refs/tags/{tag}"
    for commit in git(root, "log", "--full-history", "--date-order", "--format=%H", "--", "releases.json").stdout.split():
        then = entry_at(commit)
        if then.get("version") == version:
            return then, f"commit {commit[:8]}", commit
    return {}, "", ""


def track_number_errors(root: Path, pid: str, entry: dict, reg: dict) -> list[str]:
    """A track file that differs from the one last released has a new track_version, wording included."""
    version = entry.get("version") if entry.get("published") is True else (entry.get("last_published") or {}).get("version")
    base = root / str(reg.get("path") or "") / "TRACK"
    if not version or not base.is_dir():
        return []
    _, source, ref = entry_of_release(root, pid, version)
    errs = []
    for file in [base / "track.json", *sorted((base / "tracks").glob("*.json"))] if ref else []:
        name = file.relative_to(root).as_posix()
        shown = git(root, "show", f"{ref}:{name}")
        if shown.returncode or not file.is_file() or shown.stdout == file.read_text(encoding="utf-8"):
            continue
        number = json.loads(file.read_text(encoding="utf-8")).get("track_version")
        if number == json.loads(shown.stdout).get("track_version"):
            errs.append(f"{name}: differs from what {source} released, under the same track_version {number}: give it a new one")
    return errs


def last_published_value_errors(root: Path, pid: str, entry: dict) -> list[str]:
    """Rule 5a, the values: "last_published" holds what that version's release really had, its ZIP's name worked out apart from the record. It is held to the entry as
    that version had it (entry_of_release), and to the SHA-256 that the notes of that version and of the entry's give for its ZIP, where
    the repository has them."""
    rec = entry.get("last_published")
    if not isinstance(rec, dict):
        return []
    where = f"releases.json {pid}: last_published"
    asset = rec.get("asset") if isinstance(rec.get("asset"), dict) else {}
    own, errs = entry.get("manifest_sha256"), []
    then, source, _ = entry_of_release(root, pid, rec.get("version"))
    # the ZIP's name is worked out from the folder name in it, never taken from the record that is being checked
    stem = re.sub(r"[ _]+v[0-9][0-9A-Za-z.-]*$", "", str(then.get("archive_root") or entry.get("archive_root")))
    expected = re.sub(r"[ _]+", "-", f"{stem} v{rec.get('version')}") + ".zip"
    if asset.get("name") != expected:
        errs.append(f"{where} asset name {asset.get('name')!r} is not {expected!r}")
    for name, value in (("manifest_sha256", rec.get("manifest_sha256")), ("asset sha256", asset.get("sha256"))):
        if own and value == own:
            errs.append(f"{where} {name} is the manifest hash of {entry.get('version')}, not a value of {rec.get('version')}")
    for name in ("manifest_sha256", "file_count", "tag"):
        # manifest_sha256 and file_count may be left out of the record; what it does say must be right
        if then.get(name) is not None and (rec.get(name) is not None or name == "tag") and rec.get(name) != then[name]:
            errs.append(f"{where} {name} {rec.get(name)!r} is not {then[name]!r}, which {source} has")
    for version in (rec.get("version"), entry.get("version")):
        note = root / "docs" / "release-notes" / f"{pid}-v{version}.md"
        if not note.is_file():
            if version == entry.get("version") and "-rc." not in str(version):
                errs.append(f"{where}: {note.name} is missing, so nothing says how to go back to {expected}")
            continue
        # the whole name in its code span: a longer name that ends the same way is another file
        stated = re.findall("`" + re.escape(expected) + r"`[^\n]*?SHA-256 `([0-9a-f]{64})`", note.read_text(encoding="utf-8"))
        if any(value != asset.get("sha256") for value in stated):
            errs.append(f"{where} asset sha256 differs from the one {note.name} gives for {expected}")
        # the notes of the version being released say how to go back, so they must give this ZIP's SHA-256
        if not stated and version == entry.get("version"):
            errs.append(f"{where}: {note.name} gives no SHA-256 for {expected}")
    return errs


def candidate_release_errors(root: Path, pid: str, entry: dict, reg: dict, repository: str, readme: str) -> list[str]:
    """Rules 5b and 5c."""
    rec = entry.get("candidate_release")
    if rec is None:
        return []
    where = f"releases.json {pid}: candidate_release"
    version = entry.get("version")
    if entry.get("published") is True or "-rc." not in str(version):
        return [f"{where} on an entry that is not an unpublished candidate; a published release is its own record"]
    if not isinstance(rec, dict):
        return [f"{where} is not an object"]
    errs = []
    if rec.get("version") != version:
        errs.append(f"{where} version {rec.get('version')!r} is not the entry's {version!r}: a record of an earlier candidate is removed when the number rises")
    tag = f"{pid}-v{version}"
    if rec.get("tag") != tag:
        errs.append(f"{where} tag {rec.get('tag')!r} is not {tag}")
    asset = rec.get("asset")
    if not isinstance(asset, dict) or not asset.get("name") or not re.fullmatch(r"[0-9a-f]{64}", str(asset.get("sha256"))):
        errs.append(f"{where} needs an asset with a name and a 64-character SHA-256")
    elif not str(asset["name"]).endswith(".zip") or "-rc." not in str(asset["name"]):
        errs.append(f"{where} asset {asset['name']!r} is not the ZIP of this candidate")
    if rec.get("release_url") != f"{repository}/releases/tag/{tag}":
        errs.append(f"{where} release_url is not {repository}/releases/tag/{tag}")
    if not re.fullmatch(r"20[0-9]{2}-[01][0-9]-[0-3][0-9]", str(rec.get("release_date"))):
        errs.append(f"{where} needs its release date as YYYY-MM-DD")
    commit = str(rec.get("commit"))
    if not re.fullmatch(r"[0-9a-f]{40}", commit):
        errs.append(f"{where} needs the full 40-character commit the tag points at")
    if not re.search(re.escape(tag) + r"(?![0-9A-Za-z_])(?!\.[0-9])", readme):     # the whole tag: rc.10 is not rc.1
        errs.append(f"README.md does not name {tag}: the tables must say that this candidate is published")
    return errs


def freeze_errors(root: Path, pid: str, entry: dict, reg: dict) -> list[str]:
    """Rule 5c. The freeze comes from the tag, never from the registry's record: while an unpublished candidate's version is the
    package's current version and its tag exists, the package, its recipe list and those recipes are byte for byte the tag's."""
    version = str(entry.get("version"))
    if entry.get("published") is True or "-rc." not in version:
        return []
    tag, rec, where = f"{pid}-v{version}", entry.get("candidate_release"), f"{pid} {version}"
    if not (root / ".git").exists():
        return [f"releases.json {pid}: candidate_release, but this is not a Git checkout, so the tag cannot be read"] if rec is not None else []
    if git(root, "rev-parse", "--git-dir").returncode != 0:
        return [f"{where}: Git cannot read this checkout, so the freeze cannot be checked"]
    if git(root, "rev-parse", "--is-shallow-repository").stdout.strip() != "false":
        return [f"{where}: a shallow clone has no tags to read: fetch the full history and every tag (fetch-depth: 0)"]
    last = (entry.get("last_published") or {}).get("tag")
    if last and git(root, "rev-parse", "--verify", "--quiet", f"refs/tags/{last}").returncode != 0:
        return [f"{where}: tag {last} is missing, so the tags were not fetched: fetch every tag before this check (fetch-depth: 0)"]
    tagged = git(root, "rev-parse", "--verify", "--quiet", f"refs/tags/{tag}^{{commit}}").stdout.strip()
    if not tagged:
        return [f"releases.json {pid}: candidate_release, but tag {tag} does not exist here (a record needs its tag; fetch every tag)"] if rec is not None else []
    errs = []
    if rec is None:
        errs.append(f"tag {tag} exists, but releases.json {pid} has no candidate_release: record the hand-out in the next pull request, "
                    "and until it is merged only that pull request can pass")
    elif rec.get("commit") != tagged:
        errs.append(f"releases.json {pid}: candidate_release commit {str(rec.get('commit'))[:12]} is not the commit tag {tag} points at ({tagged[:12]})")
    if git(root, "merge-base", "--is-ancestor", tagged, "HEAD").returncode != 0:
        return errs + [f"tag {tag} ({tagged[:12]}) is not an ancestor of this commit"]
    sys.path.insert(0, str(Path(__file__).resolve().parent))
    import package_release  # here, not at the top: it imports this module
    archive = subprocess.run(["git", "-C", str(root), "archive", tagged, "packages.json", "recipes"], capture_output=True)
    if archive.returncode != 0:
        return errs + [f"{where}: Git could not read packages.json and recipes at tag {tag}"]
    with tempfile.TemporaryDirectory(prefix="tagged-") as tmp:
        try:
            with tarfile.open(fileobj=io.BytesIO(archive.stdout)) as tar:
                tar.extractall(Path(tmp), **({"filter": "data"} if hasattr(tarfile, "data_filter") else {}))
            then = next((p for p in json.loads((Path(tmp) / "packages.json").read_text(encoding="utf-8"))["packages"] if p.get("id") == pid), None)
        except (OSError, ValueError, KeyError, tarfile.TarError):
            then = None
        if not then or not then.get("path"):
            return errs + [f"{where}: tag {tag} holds no packages.json entry with a path for this package"]
        before, e1 = package_release.package_recipes(Path(tmp), {"id": pid, "version": version}, then)
    now, e2 = package_release.package_recipes(root, {"id": pid, "version": version}, reg)
    if e1 or e2:
        return errs + [f"{where}: a recipe lookup failed ({'; '.join((e1 + e2)[:2])})"]
    if then["path"] != reg.get("path"):
        errs.append(f"{where}: the package path is {reg.get('path')!r}, but tag {tag} holds it at {then['path']!r}")
    if before != now:
        errs.append(f"{where}: the recipe list differs from tag {tag}'s: {sorted(set(before) ^ set(now))}")
    paths = [then["path"], *(f"recipes/{r}" for r in before), "LICENSE", "LICENSING.md", "DISCLAIMER.md", "LICENSES"]
    diff, other = git(root, "diff", "--name-only", tagged, "--", *paths), git(root, "ls-files", "--others", "--exclude-standard", "--", *paths)
    if diff.returncode != 0 or other.returncode != 0:
        return errs + [f"{where}: Git could not compare this tree with tag {tag}"]
    changed = set(diff.stdout.split()) | set(other.stdout.split())
    if changed:
        shown = ", ".join(sorted(changed)[:5]) + (f" and {len(changed) - 5} more" if len(changed) > 5 else "")
        errs.append(f"{where} was handed out at {tagged[:12]} (tag {tag}), and its number is fixed: {shown} changed since. Make the next -rc.N (core/VERSIONING.md)")
    return errs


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
        elif f.suffix == ".json":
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
    if not all(isinstance(r, dict) and isinstance(r.get("packages"), list) for r in (rel, reg)):
        print("ERROR: both registries need a list called packages")
        return 2
    errs: list[str] = []
    try:
        readme = (root / "README.md").read_text(encoding="utf-8")
    except (OSError, UnicodeDecodeError):
        readme = ""
    core = rel.get("core", {})
    errs += form_errors("releases.json", "core", core.get("version"), "released", False)
    released: dict[str, dict] = {}
    for p in rel.get("packages", []):
        pid, version = p.get("id"), p.get("version")
        status = "released" if p.get("published") is True else "release prepared"
        if p.get("status") != status:
            errs.append(f"releases.json {pid}: status {p.get('status')!r} with published {p.get('published')!r}; expected {status!r}")
        errs += form_errors("releases.json", pid, version, status, (pid, version) in LEGACY and status == "released")
        released[pid] = {"version": version, "status": status, "manifest": p.get("manifest")}
        errs += last_published_errors(pid, p) + last_published_value_errors(root, pid, p)
        reg_entry = next((r for r in reg.get("packages", []) if r.get("id") == pid), {})
        if p.get("candidate_release") is not None:
            errs += candidate_release_errors(root, pid, p, reg_entry, str(rel.get("repository", "")), readme)
        if reg_entry.get("path"):
            errs += freeze_errors(root, pid, p, reg_entry) + track_number_errors(root, pid, p, reg_entry)
        elif p.get("candidate_release") is not None:
            errs.append(f"releases.json {pid}: candidate_release, but no packages.json entry with a path")
        tag = p.get("tag")
        if tag is not None and tag != f"{pid}-v{version}":
            errs.append(f"releases.json {pid}: tag {tag!r} is not {pid}-v{version}")
    registered = {p.get("id") for p in reg.get("packages", [])}
    errs += [f"{pid}: released, but missing from packages.json" for pid in [CORE_ID, *released] if pid not in registered]
    for p in reg.get("packages", []):
        pid, version, status = p.get("id"), p.get("version"), p.get("status")
        r = released.get(pid)
        legacy = (pid, version) in LEGACY and status == "released" and (r is None or r["status"] == "released")
        errs += form_errors("packages.json", pid, version, status, legacy)
        if p.get("repo") != REPO:
            errs.append(f"packages.json {pid}: repo {p.get('repo')!r} is not {REPO!r}, the repository that holds the package")
        if r is not None:
            if not isinstance(version, str) or full(version) != full(str(r["version"])):
                errs.append(f"packages.json {pid}: version {version!r} differs from releases.json {r['version']!r}")
            if status != r["status"]:
                errs.append(f"packages.json {pid}: status {status!r}, but releases.json says {r['status']!r}")
        elif status in RELEASE_STATES and pid != CORE_ID:
            errs.append(f"packages.json {pid}: status {status!r} but no releases.json entry")
        if p.get("manifest_sha256") is not None:
            manifest = root / str(p.get("path") or "") / str((r or {}).get("manifest") or p.get("manifest") or "")
            if not manifest.is_file():
                errs.append(f"packages.json {pid}: manifest_sha256 is set, but no manifest file is named or found")
            elif hashlib.sha256(manifest.read_bytes()).hexdigest() != p["manifest_sha256"]:
                errs.append(f"packages.json {pid}: manifest_sha256 is not the SHA-256 of {manifest.relative_to(root)}")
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
                found = MENTION.findall(rows[0]) if len(rows) == 1 else []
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
    if any("-rc." in str(p.get("version")) and p.get("published") is not True for p in rel.get("packages", [])):
        print("NOTE tags as of this checkout: a tag that the remote has and this checkout lacks is not seen here "
              "(scripts/hand_out_candidate.py and the hosted job read the remote)")
    print("RESULT", "FAIL" if errs else "PASS", f"({len(errs)} problem(s))")
    return 1 if errs else 0


if __name__ == "__main__":
    sys.exit(main())
