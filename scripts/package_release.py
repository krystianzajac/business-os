#!/usr/bin/env python3
"""Build a standalone release ZIP for one package, by id.

A release is built from its releases.json entry. With --dry-run a candidate playbook that has a manifest can be
packaged too, from its packages.json entry, to prove that it packages and to try the ZIP: the version stays
X.Y.Z-rc.N, SOURCE.txt says it is not released, and it never matches a release tag.

Standard library only. The archive holds the package directory as committed
(manifest included) under its original top-level folder name, so it unpacks the
same way as the source release; the one difference is links that lead out of
that folder, below. Entries are sorted and timestamped
deterministically, so the same commit built with the same Python and zlib gives the
same bytes; another zlib may compress differently, which changes the ZIP's hash but
not its content. The ZIP's
own hash differs from the original source archive, whose packer used other
timestamps; content integrity is proved by the package's internal manifest,
which this script re-checks inside the finished ZIP.

Beside the package, at the top of the archive folder, the build adds the
licence material and the source identification, none of them in the manifest:
LICENSE (CC BY-SA 4.0), LICENSING.md, DISCLAIMER.md, LICENSES/Apache-2.0.txt when the package
holds software, and SOURCE.txt (package id and version on lines "Package:" and "Version:", in every build, candidate or release; the release tag, in a release build only; public repository,
exact commit, which files are under which licence, and an attribution line).
It also adds, under RECIPES/<id>/ (the repository's recipes/ folder, in capitals like the rest of the package), an unchanged copy of each shared recipe the package declares in packages.json,
of every recipe those link to or name, and of the recipe contract. SOURCE.txt lists each with its version, its own
status and the SHA-256 of every file. A declared recipe that is missing stops the build. The releases
published before this rule (WITHOUT_RECIPES) are rebuilt as they were, without recipes.
Links: in the ZIP's copy of the package's pages, a relative link to a recipe that is in the ZIP leads to RECIPES/, and in
START_HERE.md and COOKBOOK.md any other link that leaves the folder leads to the repository at the commit. Code is left
as it is. The ZIP's manifest holds the checksums of the changed pages, and SOURCE.txt names each changed file, the
manifest included, with its SHA-256 in the commit. The repository's files do not change. Versions before
FIRST_WITH_OPEN_LINKS are rebuilt as they were.
The commit is passed in (--commit, or GITHUB_SHA in GitHub Actions) and must be the
checked-out HEAD, with no uncommitted or untracked change in the package folder, the
licence files, recipes/, releases.json or packages.json: so what is packed and added beside it comes
from exactly that commit, although only the package is in its manifest.

On any failure after the build starts, neither <asset>.zip nor <asset>.zip.sha256 is left.

A candidate (a version ending in -rc.N, or a candidate in packages.json) is built with --dry-run, the candidate
mode: its SOURCE.txt says "Candidate: not released, no release tag" and the output says DRY RUN. Without --dry-run the build
refuses it, because that is the release build, whose archive names a release tag and whose output says RELEASE BUILD.
One exception, the release candidate tag build: --expect-version X.Y.Z-rc.N, the exact version, for a package that
releases.json and packages.json both mark "release prepared" at that version, not published, and whose number has not been
handed out (no candidate_release record). It runs every check of a tag build, writes "Release candidate" and the tag into
SOURCE.txt, and says CANDIDATE BUILD in the output. Anything else that names a candidate version is refused.

Usage: python3 -I scripts/package_release.py PACKAGE_ID --commit SHA [--out dist] [--expect-version X | --dry-run]
Writes <out>/<asset>.zip and <out>/<asset>.zip.sha256, where <asset> is the archive
folder name with spaces and underscores turned into hyphens: GitHub renames
release assets with spaces, which would break the checksum file. Inside the
ZIP the folder keeps its original name.

A release not yet published must hold NOTICE.md in its package folder, listed in
its manifest. If it keeps a CHANGELOG.md, that file must name the version, and START_HERE.md and NOTICE.md must
no longer say "Candidate: not released". Otherwise the build fails. With --expect-version, as the release
workflow builds a tag, no file but the change log may still say "not yet published" or "release prepared", and the
repository links in START_HERE.md and NOTICE.md must resolve at the commit; any other build prints these as NOTE.
Releases already published are exempt.
"""
from __future__ import annotations

import argparse
import hashlib
import json
import os
import posixpath
import re
import subprocess
import sys
import zipfile
from pathlib import Path
from urllib.parse import unquote

sys.path.insert(0, str(Path(__file__).resolve().parent))
import validate  # noqa: E402  (sibling module, standard library only)
import check_versions  # noqa: E402  (sibling module, standard library only)

FIXED_TIME = (1980, 1, 1, 0, 0, 0)
# Executable software, scripts and tests: Apache-2.0 (LICENSING.md). Every other file: CC BY-SA 4.0.
SOFTWARE_SUFFIXES = {".py", ".js", ".mjs", ".cjs", ".sh", ".yml", ".yaml"}
COMMIT = re.compile(r"[0-9a-f]{40}")
# Phrases, not the bare word: "prepared" is ordinary English, and a payment can be "prepared for release".
STALE = re.compile(r"not\s+yet\s+published|release\s+prepared", re.I)
URL_PART = r"[^\s/)>\]\"'`#?]"
CONTRACT_FOLDER = "recipe-contract"
ARCHIVE_RECIPES = "RECIPES"  # the repository keeps recipes/ at its root; inside a release ZIP the folder is in capitals like the rest
# Published before recipes went into the ZIPs; a rebuild must match. Do not add a release here: the published flag changes after a release, its contents must not.
WITHOUT_RECIPES = frozenset({"coding-v6.12.0", "gtm-v1.3.0", "design-kit-v1.0"})
# The first version of each playbook whose ZIP has open links; an older one is rebuilt as it was. A new playbook needs no entry.
FIRST_WITH_OPEN_LINKS = {"coding": (8, 5, 0), "gtm": (4, 5, 0), **dict.fromkeys((
    "customer-experience", "executive-management", "finance", "it-cybersecurity", "legal-compliance", "operations",
    "people-culture", "project-management", "quality-management"), (1, 6, 0))}
ENTRY_PAGES = ("START_HERE.md", "COOKBOOK.md")
# Fenced blocks and inline code: a link written there is shown as text, so it stays as written.
CODE = re.compile(r"^ {0,3}(```|~~~)(?s:.*?)(?:^ {0,3}\1[^\n]*$|\Z)|(?<!`)(`+)(?!`)(?:[^\n]|\n(?!\n))+?(?<!`)\2(?!`)", re.M)
RECIPE_STATUS = re.compile(r"^\| ID, revision, status \| `([^`]+)`, v([^,|]+), ([^|]+?) \|$", re.M)
RECIPE_CHECK = re.compile(r"^\| Checked by \| ([^|]+?) \|$.*?^\| Status \| ([^|]+?) \|$", re.M | re.S)
LOCAL_LINK = re.compile(r"\]\(\s*(?:<([^>]+)>|([^)\s]+))|^\s*\[[^\]]+\]:\s*(?:<([^>\n]+)>|(\S+))"
                        r"|(?i:<(?:a|img)\s[^>]*?\b(?:href|src)\s*=\s*[\"']([^\"'>]+))", re.M)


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
    return sorted(p.relative_to(base).as_posix() for p in base.rglob("*") if p.is_file() and (p.suffix in SOFTWARE_SUFFIXES or not p.suffix and p.read_bytes()[:2] == b"#!"))


def recipe_set(root: Path, declared: list[str]) -> tuple[list[str], list[str]]:
    """The declared recipes, every recipe they link to or name in backticks, and the recipe contract. Second: errors."""
    folder, errs, found, todo = root / "recipes", [], set(), list(declared)
    known = {p.name for p in folder.iterdir() if p.is_dir()} if folder.is_dir() else set()
    while todo:
        rid = todo.pop()
        if rid in found:
            continue
        if rid not in known or rid == CONTRACT_FOLDER or not (folder / rid / "RECIPE.md").is_file():
            errs.append(f"recipe {rid!r} is declared or needed, but recipes/{rid}/RECIPE.md is missing")
            continue
        found.add(rid)
        text = "\n".join(f.read_text(encoding="utf-8") for f in sorted((folder / rid).rglob("*.md")))
        named = set(re.findall(r"`([a-z0-9-]+)`", text)) & known
        linked = set(re.findall(r"\]\((?:\.\./)+(?:recipes/)?([a-z0-9-]+)/", text)) & known
        todo += sorted((named | linked) - {CONTRACT_FOLDER})
    if found and not (folder / CONTRACT_FOLDER / "CONTRACT.md").is_file():
        errs.append(f"recipes/{CONTRACT_FOLDER}/CONTRACT.md is missing")
    return sorted(found) + ([CONTRACT_FOLDER] if found else []), sorted(errs)


def package_recipes(root: Path, pkg: dict, reg: dict) -> tuple[list[str], list[str]]:
    """The recipes of this release: none for one from before recipes were included, whatever packages.json says now."""
    return ([], []) if f"{pkg['id']}-v{pkg['version']}" in WITHOUT_RECIPES else recipe_set(root, reg.get("recipes", []))


def recipe_files(root: Path, ids: list[str]) -> dict[str, bytes]:
    """Every file of these recipe folders, by its path in the archive: the repository's recipes/ folder is RECIPES/ there."""
    out = {}
    for rid in ids:
        for f in sorted((root / "recipes" / rid).rglob("*")):
            if f.is_symlink():
                raise OSError(f"{f.relative_to(root).as_posix()} is a link, not a file")
            if f.is_file():
                out[f"{ARCHIVE_RECIPES}/{f.relative_to(root / 'recipes').as_posix()}"] = f.read_bytes()
    return out


def with_hashes(manifest: str, hashes: dict[str, str]) -> str:
    """The manifest with these checksums for these files; every other byte stays."""
    out = []
    for line in manifest.splitlines(keepends=True):
        m = validate.MANIFEST_LINE.match(line.rstrip("\r\n"))
        out.append(hashes[m.group(2)] + line[64:] if m and m.group(2) in hashes else line)
    return "".join(out)


def open_links(root: Path, pkg: dict, repository: str, commit: str, shared: dict[str, bytes]) -> tuple[dict[str, bytes], dict[str, str]]:
    """The package files that differ in the ZIP, and the SHA-256 each of them has in the commit."""
    first = FIRST_WITH_OPEN_LINKS.get(pkg["id"])
    if not shared or (first and tuple(map(int, full_version(pkg["version"].split("-")[0]).split("."))) < first):
        return {}, {}
    base, inside = root / pkg["path"], pkg["path"] + "/"
    new, old = {}, {}
    for f in sorted(p for p in base.rglob("*.md") if p.is_file()):
        rel = f.relative_to(base).as_posix()
        here = posixpath.dirname(rel)
        text = f.read_bytes().decode("utf-8")
        parts, end = [], 0
        for m in LOCAL_LINK.finditer(CODE.sub(lambda c: re.sub(r"[^\n]", " ", c.group(0)), text)):
            group = next(i for i, g in enumerate(m.groups(), 1) if g)
            target = text[m.start(group):m.end(group)]
            if re.match(r"[a-z][a-z0-9+.-]*:|#", target, re.I):
                continue
            path, rest = re.match(r"([^#?]*)(.*)", target).groups()
            full = posixpath.normpath(posixpath.join(pkg["path"], here, unquote(path)))
            if (full + "/").startswith(inside):
                continue
            packed = ARCHIVE_RECIPES + full[len("recipes"):] if (full + "/").startswith("recipes/") else None
            if packed and any((name + "/").startswith(packed + "/") for name in shared):
                link = posixpath.relpath(packed, here or ".") + ("/" if path.endswith("/") else "")
            elif rel in ENTRY_PAGES and not full.startswith("..") and in_commit(root, commit, full):
                link = f"{repository}/{'tree' if (root / full).is_dir() else 'blob'}/{commit}/{full}"
            else:
                continue
            parts += [text[end:m.start(group)], link + rest]
            end = m.end(group)
        if parts:
            new[rel] = ("".join(parts) + text[end:]).encode("utf-8")
            old[rel] = hashlib.sha256(f.read_bytes()).hexdigest()
    if new:
        manifest = (base / pkg["manifest"]).read_bytes()
        hashes = {rel: hashlib.sha256(data).hexdigest() for rel, data in new.items()}
        new[pkg["manifest"]] = with_hashes(manifest.decode("utf-8"), hashes).encode("utf-8")
        old[pkg["manifest"]] = hashlib.sha256(manifest).hexdigest()
    return new, old


def changed_lines(manifest: str, old: dict[str, str]) -> list[str]:
    """What SOURCE.txt says about the package files that differ from the commit."""
    if not old:
        return []
    return ["", "Package files changed by the release build, so that their links open from here",
            "A link to a recipe that is here leads to the RECIPES folder. In START_HERE.md and COOKBOOK.md any other link",
            f"out of the folder leads to the repository, at the commit above. {manifest} has the checksums of the changed files.",
            "Nothing else differs, and every file of the package that is not listed here is as in the commit.",
            "Each line gives the SHA-256 the file has in the commit, to compare:",
            *(f"    {sha}  {rel}" for rel, sha in sorted(old.items()))]


def recipe_lines(root: Path, ids: list[str], files: dict[str, bytes], rewritten: bool = False) -> list[str]:
    """What SOURCE.txt says about the recipes."""
    versions = {p["id"]: p["version"] for p in json.loads((root / "packages.json").read_text(encoding="utf-8"))["packages"]}
    lines = ["", "Shared recipes, copied unchanged from the commit above",
             "Each keeps its own version and status. Being in this release approves none of them.",
             "The repository may hold newer versions.",
             *([] if rewritten else ["In a playbook file, a link to ../../recipes/ means the RECIPES folder here."]),
             "Links from a recipe to a playbook, a test or core/ open in the repository, not here."]
    for rid in ids:
        if rid == CONTRACT_FOLDER:
            lines.append(f"- {rid}, v{versions[rid]}, candidate: the rules every recipe follows")
        else:
            text = (root / "recipes" / rid / "RECIPE.md").read_text(encoding="utf-8")
            found, check = RECIPE_STATUS.search(text), RECIPE_CHECK.search(text)
            if not check:
                raise ValueError(f"recipe {rid}: it does not say who checked it, or its status")
            if not found or found.group(1) != rid or found.group(2) != versions.get(rid):
                raise ValueError(f"recipe {rid}: its version or status line does not agree with packages.json")
            checker = "not independently checked" if check.group(1) == "missing" else f"checked by {check.group(1)}"
            lines.append(f"- {rid}, v{found.group(2)}, {found.group(3)}; {check.group(2)}, {checker}")
        lines += [f"    {hashlib.sha256(data).hexdigest()}  {rel}" for rel, data in files.items() if rel.startswith(f"{ARCHIVE_RECIPES}/{rid}/")]
    return lines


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


def candidate_package(root: Path, reg: dict) -> tuple[dict, list[str]]:
    """The build entry for a candidate's dry run, derived from its packages.json entry, manifest and credit line."""
    base = root / reg["path"]
    try:
        credit = re.search(rf"(?m)^(.+) v{re.escape(reg['version'])}, from AI Business OS", (base / "NOTICE.md").read_text(encoding="utf-8"))
        listed = (base / reg["manifest"]).read_text(encoding="utf-8").splitlines()
    except (OSError, UnicodeDecodeError) as exc:
        return {}, [f"{reg['id']}: cannot read NOTICE.md or {reg['manifest']}: {type(exc).__name__}"]
    if not credit:
        return {}, [f"{reg['id']}: NOTICE.md has no credit line for v{reg['version']}"]
    return {**reg, "name": credit.group(1), "archive_root": f"{credit.group(1)} v{reg['version']}",
            "file_count": len([l for l in listed if l.strip()]) + 1, "published": False}, []


def check_release_text(root: Path, pkg: dict) -> list[str]:
    """A release not yet published names its version in its change log, and no longer calls itself a candidate."""
    if pkg.get("published") is True:
        return []
    base, errs = root / pkg["path"], []
    log = base / "CHANGELOG.md"
    if log.is_file() and not check_versions.named(pkg["version"]).search(log.read_text(encoding="utf-8")):
        errs.append(f"{pkg['id']}: CHANGELOG.md does not name {pkg['version']}")
    for name in ("START_HERE.md", "NOTICE.md"):
        f = base / name
        if f.is_file() and "Candidate: not released" in f.read_text(encoding="utf-8"):
            errs.append(f"{pkg['id']}: {name} still says it is a candidate")
    return errs


def in_commit(root: Path, ref: str, path: str) -> bool:
    """Whether git holds this path (or, for an empty path, the commit itself) at ref. The working tree does not count."""
    spec = f"{ref}:{path}" if path else f"{ref}^{{commit}}"
    return subprocess.run(["git", "-C", str(root), "cat-file", "-e", spec], capture_output=True).returncode == 0


def git_object(root: Path, ref: str) -> str:
    """The object this ref names, or an empty string."""
    return subprocess.run(["git", "-C", str(root), "rev-parse", "--verify", "--quiet", ref], capture_output=True, text=True).stdout.strip()


def check_tag_build(root: Path, pkg: dict, repository: str, commit: str, tagged: bool) -> list[str]:
    """A package built from a release tag says nothing that was true only before the release, in any file but its change
    log, and each repository link in START_HERE.md and NOTICE.md resolves at the tagged commit. Links to main are
    read at that commit. A release link needs a tag of that name; a branch or commit does not count. The release's own
    tag must be at that commit. Only a build that is not from a tag (tagged=False) may lack it. Anchors, issues, pull requests and other sites are not checked."""
    if pkg.get("published") is True:
        return []
    base, errs = root / pkg["path"], []
    unknown, note = "0" * 64, root / "docs" / "release-notes" / f"{pkg['id']}-v{pkg['version']}.md"
    entry = ((pkg.get("last_published") or {}).get("asset") or {}).get("sha256")
    if entry == unknown or (note.is_file() and unknown in note.read_text(encoding="utf-8")):
        errs.append(f"{pkg['id']}: a checksum of 64 zeros stands where that of the published release belongs: put the real value in releases.json and the release note")
    for f in sorted(p for p in base.rglob("*") if p.is_file() and p.name != "CHANGELOG.md"):
        try:
            found = STALE.search(f.read_text(encoding="utf-8"))
        except UnicodeDecodeError:
            continue
        if found:
            errs.append(f"{pkg['id']}: {f.relative_to(base).as_posix()}: wording from before the release: {' '.join(found.group(0).split())!r}")
    own = f"{pkg['id']}-v{pkg['version']}"
    slug = re.escape(repository.split("://", 1)[1].split("/", 1)[1])
    file_link = re.compile(rf"(?:https://github\.com/{slug}/(?:blob|tree|raw)|https://raw\.githubusercontent\.com/{slug})/({URL_PART}+)(?:/({URL_PART}(?:{URL_PART}|/)*))?")
    tag_link = re.compile(rf"https://github\.com/{slug}/releases/tag/({URL_PART}+)")

    def own_tag_fits() -> bool:
        if not git_object(root, f"refs/tags/{own}"):  # absent, which is different from a tag that points at something other than a commit
            return not tagged
        return git_object(root, f"refs/tags/{own}^{{commit}}") == commit

    def resolves(ref: str, path: str) -> bool:
        if ref == own:
            return own_tag_fits() and in_commit(root, commit, path)
        return in_commit(root, commit if ref in ("main", "HEAD") else ref, path)

    def released(tag: str) -> bool:
        return own_tag_fits() if tag == own else in_commit(root, f"refs/tags/{tag}", "")
    for name in ("START_HERE.md", "NOTICE.md"):
        if not (base / name).is_file():
            continue
        text = (base / name).read_text(encoding="utf-8")
        bad = [m.group(0) for m in file_link.finditer(text) if not resolves(m.group(1), unquote(m.group(2) or "").rstrip("/.,;:"))]
        bad += [m.group(0) for m in tag_link.finditer(text) if not released(m.group(1).rstrip(".,;:"))]
        for target in (next(filter(None, m.groups())) for m in LOCAL_LINK.finditer(text)):
            if re.match(r"[a-z][a-z0-9+.-]*:|#", target, re.I):
                continue
            path = posixpath.normpath(posixpath.join(pkg["path"], unquote(target.split("#")[0].split("?")[0])))
            if path.startswith(("..", "/")) or not resolves("main", "" if path == "." else path):
                bad.append(target)
        errs += [f"{pkg['id']}: {name}: link does not resolve at {commit[:12]}: {b}" for b in bad]
    return errs


def is_candidate(pkg: dict) -> bool:
    """A candidate carries -rc.N (core/VERSIONING.md), or is a candidate in packages.json. It is built only in the candidate mode."""
    return pkg.get("status") == "candidate" or "-rc." in str(pkg.get("version"))


RC_VERSION = re.compile(r"[0-9]+\.[0-9]+\.[0-9]+-rc\.[1-9][0-9]*")


def candidate_tag_errors(pkg: dict, reg: dict, expect: str | None) -> list[str]:
    """Why this is not a release candidate tag build (empty if it is one). Both registries must say "release prepared" at exactly
    this version, the entry is not published, and no candidate of this number has been handed out."""
    label = f"{pkg['id']} {pkg['version']}"
    if expect is None:
        return [f"{label} is a candidate: only --dry-run, or a tag build with --expect-version {pkg['version']}, builds it"]
    errs = []
    if not RC_VERSION.fullmatch(str(pkg.get("version"))) or expect != pkg["version"]:
        errs.append(f"{label} is not a release candidate tag version (X.Y.Z-rc.N, exactly the pinned {pkg['version']})")
    if pkg.get("status") != "release prepared" or pkg.get("published") is not False:
        errs.append(f"{label}: releases.json must say 'release prepared' and not published")
    if reg.get("status") != "release prepared" or reg.get("version") != pkg.get("version"):
        errs.append(f"{label}: packages.json must say 'release prepared' at the same version (it says {reg.get('status')!r} at {reg.get('version')!r})")
    if pkg.get("candidate_release"):
        errs.append(f"{label} was handed out already ({pkg['candidate_release'].get('tag')}); a change after that makes the next -rc.N, and a number is never reused")
    return errs


OWN_PIN = re.compile(r"^- Pinned file: .*\(\[(core/[^\]]+)\]\([^)]*\).*\n- SHA-256: ([0-9a-f]{64})$", re.M)


def own_pins(root: Path, pkg: dict) -> list[tuple[str, str]]:
    """(file, digest) of each contract file that a package names in its own COMMON_PIN.md and does not carry."""
    page = root / pkg["path"] / "COMMON_PIN.md"
    return OWN_PIN.findall(page.read_text(encoding="utf-8")) if page.is_file() else []


def release_files(root: Path, pkg: dict, repository: str, commit: str, contract: dict | None = None,
                  recipes: list[str] | None = None, tagged: bool = False, old: dict[str, str] | None = None) -> dict[str, bytes]:
    """The licence material and source identification added beside the package, by archive-relative path."""
    shared = recipe_files(root, recipes or [])
    software = software_files(root, pkg) + [f for f in shared if Path(f).suffix in SOFTWARE_SUFFIXES]
    tag = f"{pkg['id']}-v{pkg['version']}"
    title = f"{pkg['name']} v{pkg['version']}"
    lines = [
        title,
        "",
        f"Package: {pkg['id']}",
        f"Version: {pkg['version']}",
        "",
        (f"Release candidate tag: {tag}. Not a release: a candidate for field testing, not certified." if tagged
         else "Candidate: not released, no release tag. Built to check the package; do not publish it.") if is_candidate(pkg) else f"Release tag: {tag}",
        f"Source repository: {repository}",
        f"Commit: {commit}",
        f"Folder in the repository: {pkg['path']}",
    ]
    requires = [f"{contract['id']}, revision {contract['revision']}, SHA-256 {contract['sha256']}"] if contract else \
        [f"{name}, SHA-256 {digest}" for name, digest in own_pins(root, pkg)]
    if requires:
        lines += [f"Requires, not included here: {r}" for r in requires]
        lines += ["Links that leave this folder (../../) open in the repository, at the commit above" + (", except links to ../../recipes/, see below." if shared else ".")]
    if shared:
        lines += recipe_lines(root, recipes or [], shared, bool(old))
    lines += changed_lines(pkg["manifest"], old or {})
    lines += ["", "Licences"]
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
        f"{pkg['manifest']} lists every file of the package. The licence files and this file are added by the release build and are not in it."
        + (" Nor are the shared recipes: their checksums are above." if shared else ""),
    ]
    added = {
        **shared,
        "LICENSE": (root / "LICENSE").read_bytes(),
        "LICENSING.md": (root / "LICENSING.md").read_bytes(),
        "DISCLAIMER.md": (root / "DISCLAIMER.md").read_bytes(),
        "SOURCE.txt": ("\n".join(lines) + "\n").encode("utf-8"),
    }
    if software:
        added["LICENSES/Apache-2.0.txt"] = (root / "LICENSES" / "Apache-2.0.txt").read_bytes()
    return added


def build(root: Path, pkg: dict, out: Path, added: dict[str, bytes], changed: dict[str, bytes] | None = None) -> Path:
    base = root / pkg["path"]
    entries = [(rel, (changed or {}).get(rel) or p.read_bytes(), 0o755 if p.stat().st_mode & 0o111 else 0o644)
               for p in base.rglob("*") if p.is_file() for rel in [p.relative_to(base).as_posix()]]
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


def verify_zip(target: Path, pkg: dict, added: dict[str, bytes], old: dict[str, str] | None = None) -> list[str]:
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
        # With the commit's checksums put back for the changed files, the packed manifest is the pinned one.
        if hashlib.sha256(with_hashes(manifest, old or {}).encode("utf-8")).hexdigest() != pkg["manifest_sha256"]:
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
    ap.add_argument("--dry-run", action="store_true", help="build only to check; also allows a candidate playbook from packages.json")
    ap.add_argument("--commit", default=os.environ.get("GITHUB_SHA"),
                    help="the full commit the archive is built from (default: GITHUB_SHA in GitHub Actions)")
    args = ap.parse_args(argv)
    if args.dry_run and args.expect_version is not None:
        ap.error("--dry-run builds no release, so it takes no --expect-version")
    root = args.root.resolve()
    inventory = json.loads((root / "releases.json").read_text(encoding="utf-8"))
    reg = next((p for p in json.loads((root / "packages.json").read_text(encoding="utf-8"))["packages"] if p["id"] == args.package), {})
    pkg = next((p for p in inventory["packages"] if p["id"] == args.package), None)
    if pkg is None and reg.get("type") == "playbook" and reg.get("status") == "candidate" and reg.get("manifest"):
        if not args.dry_run:
            print(f"FAIL {args.package} is a candidate, not in releases.json: only --dry-run packages it")
            return 2
        pkg, errs = candidate_package(root, reg)
        if errs:
            print(f"FAIL {errs[0]}")
            return 1
    if pkg is None:
        print(f"FAIL unknown package {args.package!r}")
        return 2
    if args.expect_version is not None and full_version(args.expect_version) != full_version(pkg["version"]):
        print(f"FAIL tag version {args.expect_version} does not match pinned version {pkg['version']}")
        return 1
    tagged_candidate = is_candidate(pkg) and not args.dry_run and args.expect_version is not None
    if is_candidate(pkg) and not args.dry_run:
        errs = candidate_tag_errors(pkg, reg, args.expect_version)
        if errs:
            for e in errs:
                print(f"FAIL {e}")
            print("The release build refuses a candidate. --dry-run builds it labelled as not released")
            return 2
    if args.expect_version is not None and not is_candidate(pkg):
        want = "released" if pkg.get("published") is True else "release prepared"
        if reg.get("status") != want:
            print(f"FAIL {args.package} {pkg['version']}: packages.json says {reg.get('status')!r}, but a tag build of this version needs {want!r}")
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
        errs = check_source(root, args.commit, [pkg["path"], "recipes", "LICENSE", "LICENSING.md", "DISCLAIMER.md", "LICENSES", "releases.json", "packages.json"])
    except SourceUnknown as exc:
        print(f"FAIL {exc}")
        return 2
    if errs:
        for e in errs:
            print(f"FAIL {e}")
        return 1
    # The notice check reads the manifest, so it runs only once the package itself has passed.
    errs = validate.check_package(root, pkg) or check_notice(root, pkg) or check_versions.review_errors(root / pkg["path"], pkg["version"], pkg["path"], pkg["id"])
    if not errs and pkg.get("status") != "candidate":
        errs = check_release_text(root, pkg)
        if not errs:
            stale = check_tag_build(root, pkg, repository, args.commit, args.expect_version is not None)
            if args.expect_version is not None:
                errs = stale
            else:
                for e in stale:
                    print(f"NOTE a tag build would refuse this: {e}")
    if errs:
        for e in errs:
            print(f"FAIL {e}")
        return 1
    recipes, errs = package_recipes(root, pkg, reg)
    if errs:
        for e in errs:
            print(f"FAIL {e}")
        return 1
    try:
        changed, old = open_links(root, pkg, repository, args.commit, recipe_files(root, recipes))
        added = release_files(root, pkg, repository, args.commit, reg.get("common_contract"), recipes, tagged_candidate, old)
    except (OSError, ValueError) as exc:
        print(f"FAIL cannot read the licence material or a recipe: {exc}")
        return 1
    clash = sorted(rel for rel in added if (root / pkg["path"] / rel).exists())
    if clash:
        print(f"FAIL the package already holds {clash}; the release files would overwrite it")
        return 1
    try:
        target = build(root, pkg, out, added, changed)
        errs = verify_zip(target, pkg, added, old)
    except Exception:
        target.unlink(missing_ok=True)
        raise
    if errs:
        target.unlink(missing_ok=True)
        for e in errs:
            print(f"FAIL {e}")
        return 1
    digest = validate.sha256_file(target)
    checksum.write_text(f"{digest}  {target.name}\n", encoding="utf-8")
    label = "DRY RUN" if args.dry_run else "CANDIDATE BUILD" if tagged_candidate else "RELEASE BUILD"
    note = (": candidate, not a release" if is_candidate(pkg) else ": a dry run, not a tag build") if args.dry_run else ": release candidate, not a release" if tagged_candidate else ""
    print(f"{label} PASS {target.name} {digest} ({pkg['file_count']} files and {len(added)} release files, manifest re-verified inside the ZIP){note}")
    return 0


if __name__ == "__main__":
    sys.exit(main())
