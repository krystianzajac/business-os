#!/usr/bin/env python3
"""Validate the released packages held in this repository.

Standard library only. Read-only: it never writes to the repository and never
needs credentials. Exit status 0 means every check passed; 1 means at least one
check failed; 2 means the inventory itself could not be read.

Checks:
  1. Each package in releases.json: its archive folder name carries its
     pinned version, the first line of its root START_HERE.md (or,
     failing that, README.md), which the manifest pins, names that version, the manifest file matches its pinned SHA-256, every manifest entry exists and matches, no file is missing or
     unlisted, the file count is the pinned one, there are no symlinks and no
     unsafe paths.
  2. The canonical common architecture contract matches its pinned hash,
     every bundled copy is byte-identical to it, and every core module
     matches its own pinned hash.
  3. Every recipe has the contract header (recipes/recipe-contract/CONTRACT.md), and is draft-only
     unless its classification is complete, checked by another identity and linked.
  4. A pattern scan of every tracked-looking file for credentials, real email
     addresses, personal home-directory paths and routable IPv4 addresses
     (documentation ranges, loopback and one public probe target excepted).
     It covers the whole tree, blueprints/ included with no folder skipped. A clean scan is NOT proof of anonymisation.
  5. Every tracked file under blueprints/ is a regular file by its Git mode: no symlink or submodule.
  6. No dangling file reference in a Markdown or HTML file: every relative link target
     (Markdown inline or reference-style link, HTML href or src, percent-encoding decoded) exists,
     code examples (fenced blocks, inline code, HTML pre or code) excepted, and every backticked path that starts with one of
     this repository's top-level folders exists from the file's folder, one of its parent
     folders or the repository root (a package may have its own scripts/ folder). A path written
     relative to a package (for example `OPERATIONS/DISK.md`) or to an adopter's own
     workspace is not checked: it is not a path in this repository. In an update feed entry
     (blueprints/UPDATES.md), paths may also be relative to the entry's named Blueprint.

Usage: python3 -I scripts/validate.py [--root PATH] [--skip-scan]
"""
from __future__ import annotations

import argparse
import datetime
import hashlib
import html
import ipaddress
import json
import os
import re
import subprocess
import sys
import urllib.parse
from pathlib import Path, PurePosixPath

MANIFEST_LINE = re.compile(r"^([0-9a-f]{64}) [ *](.+)$")

SECRET_PATTERNS = {
    "private key block": re.compile(r"-----BEGIN [A-Z ]*PRIVATE KEY-----"),
    "AWS access key id": re.compile(r"\b(?:AKIA|ASIA)[0-9A-Z]{16}\b"),
    "GitHub token": re.compile(r"\b(?:gh[pousr]_[A-Za-z0-9]{30,}|github_pat_[A-Za-z0-9_]{40,})\b"),
    "Stripe secret or restricted key": re.compile(r"\b(?:sk|rk)_(?:live|test)_[A-Za-z0-9]{16,}\b"),
    "Slack token": re.compile(r"\bxox[abposr]-[A-Za-z0-9-]{10,}\b"),
    "Anthropic or OpenAI key": re.compile(r"\bsk-(?:ant-|proj-)?[A-Za-z0-9_-]{32,}\b"),
    "Google API key": re.compile(r"\bAIza[0-9A-Za-z_-]{35}\b"),
    "1Password service token": re.compile(r"\bops_[A-Za-z0-9]{40,}\b"),
    "JSON web token": re.compile(r"\beyJ[A-Za-z0-9_-]{15,}\.eyJ[A-Za-z0-9_-]{15,}\.[A-Za-z0-9_-]{10,}"),
    "credential assignment": re.compile(
        r"(?i)\b(?:password|passwd|secret|api[_-]?key|access[_-]?token)\b\s*[:=]\s*['\"][^'\"\s]{8,}['\"]"
    ),
}
EMAIL = re.compile(r"\b[A-Za-z0-9._%+-]+@([A-Za-z0-9.-]+\.[A-Za-z]{2,})\b")
SAFE_EMAIL_DOMAINS = re.compile(r"(?i)(?:^|\.)(?:example\.(?:com|org|net)|example|invalid|test|localhost)$")
HOME_PATH = re.compile(r"(?:/Users/|/home/|C:\\Users\\)([A-Za-z][A-Za-z0-9_.-]{2,})[/\\]")
SAFE_HOME_NAMES = {"person", "owner", "example", "user", "runner", "you", "username"}
IPV4 = re.compile(r"(?<![\d.])((?:\d{1,3}\.){3}\d{1,3})(?![\d.])")
DOC_NETS = [ipaddress.IPv4Network(n) for n in ("192.0.2.0/24", "198.51.100.0/24", "203.0.113.0/24")]
# Well-known public resolver used as a probe target that must be refused (blueprints/finance-on-hermes): nobody's own address.
PUBLIC_PROBES = {ipaddress.IPv4Address("1.1.1.1")}
SCAN_SKIP_DIRS = {".git", "__pycache__", "dist", ".pytest_cache"}


def sha256_file(path: Path) -> str:
    h = hashlib.sha256()
    with path.open("rb") as fh:
        for chunk in iter(lambda: fh.read(1 << 16), b""):
            h.update(chunk)
    return h.hexdigest()


def safe_relpath(rel: str) -> bool:
    p = PurePosixPath(rel)
    return bool(rel) and not p.is_absolute() and ".." not in p.parts and "\\" not in rel


VERSION_FILES = ("START_HERE.md", "README.md")


def check_package(root: Path, pkg: dict) -> list[str]:
    errs: list[str] = []
    label = f"{pkg['id']} v{pkg['version']}"
    base = root / pkg["path"]
    if not pkg["archive_root"].endswith(f"v{pkg['version']}"):
        errs.append(f"{label}: archive_root {pkg['archive_root']!r} does not end with v{pkg['version']}")
    if not base.is_dir():
        return errs + [f"{label}: directory {pkg['path']} is missing"]
    manifest = base / pkg["manifest"]
    if not manifest.is_file():
        return errs + [f"{label}: manifest {pkg['manifest']} is missing"]
    if sha256_file(manifest) != pkg["manifest_sha256"]:
        errs.append(f"{label}: manifest {pkg['manifest']} does not match its pinned SHA-256")

    listed: dict[str, str] = {}
    for n, line in enumerate(manifest.read_text(encoding="utf-8").splitlines(), 1):
        if not line.strip():
            continue
        m = MANIFEST_LINE.match(line)
        if not m:
            errs.append(f"{label}: manifest line {n} is malformed")
            continue
        digest, rel = m.group(1), m.group(2)
        if not safe_relpath(rel):
            errs.append(f"{label}: manifest line {n} has an unsafe path {rel!r}")
            continue
        if rel in listed:
            errs.append(f"{label}: manifest lists {rel} twice")
        listed[rel] = digest

    actual: set[str] = set()
    for dirpath, dirnames, filenames in os.walk(base, followlinks=False):
        for d in list(dirnames):
            if (Path(dirpath) / d).is_symlink():
                errs.append(f"{label}: symlinked directory {Path(dirpath, d).relative_to(base).as_posix()}")
                dirnames.remove(d)
        for f in filenames:
            full = Path(dirpath) / f
            rel = full.relative_to(base).as_posix()
            if full.is_symlink():
                errs.append(f"{label}: symlink {rel} is not allowed")
                continue
            actual.add(rel)

    for rel, digest in sorted(listed.items()):
        target = base / rel
        if rel not in actual:
            errs.append(f"{label}: listed file {rel} is missing")
        elif sha256_file(target) != digest:
            errs.append(f"{label}: {rel} does not match its manifest hash")
    # The version file is derived, never configured: START_HERE.md at the
    # package root, otherwise README.md. Nothing in releases.json can point
    # it at another pinned file whose first line names an older version.
    vfile = next((n for n in VERSION_FILES if n in listed), None)
    if vfile is None:
        errs.append(f"{label}: no manifest-listed {' or '.join(VERSION_FILES)} at the package root to carry the version")
    elif vfile in actual:
        first = (base / vfile).read_text(encoding="utf-8").splitlines()[:1]
        if not first or not re.search(rf"(?<![\w.])v{re.escape(pkg['version'])}(?![\w.]|\.\d)", first[0]):
            errs.append(f"{label}: first line of {vfile} does not name v{pkg['version']}")
    for rel in sorted(actual - set(listed) - {pkg["manifest"]}):
        errs.append(f"{label}: unlisted file {rel}")
    if len(actual) != pkg["file_count"]:
        errs.append(f"{label}: {len(actual)} files, expected {pkg['file_count']}")
    return errs


# Core modules each core version must pin, no more and no fewer. A version not listed here is rejected.
CORE_MODULES = {
    "0.1": set(),
    "0.1.1": {"core/DURABLE_MEMORY.md"},
    "0.1.2": {"core/DURABLE_MEMORY.md", "core/STOPS_AND_GATES.md"},
}


def check_core(root: Path, core: dict) -> list[str]:
    errs: list[str] = []
    canon = root / core["path"]
    if not canon.is_file():
        return [f"core: {core['path']} is missing"]
    digest = sha256_file(canon)
    if digest != core["sha256"]:
        errs.append(f"core: {core['path']} does not match its pinned SHA-256")
    for copy in core["copies"]:
        p = root / copy
        if not p.is_file():
            errs.append(f"core: bundled copy {copy} is missing")
        elif sha256_file(p) != digest:
            errs.append(f"core: bundled copy {copy} differs from {core['path']}")
    if core["version"] not in CORE_MODULES:
        return errs + [f"core: version {core['version']} has no known module list"]
    listed = [m["path"] for m in core.get("modules", [])]
    for path in sorted(CORE_MODULES[core["version"]] - set(listed)):
        errs.append(f"core: v{core['version']} requires module {path}, which releases.json does not pin")
    for path in sorted(set(listed) - CORE_MODULES[core["version"]]):
        errs.append(f"core: module {path} is not part of v{core['version']}")
    if len(listed) != len(set(listed)):
        errs.append("core: a module is pinned more than once")
    for mod in core.get("modules", []):
        p = root / mod["path"]
        if not p.is_file() or p.is_symlink():
            errs.append(f"core: module {mod['path']} is missing or not a regular file")
        elif sha256_file(p) != mod["sha256"]:
            errs.append(f"core: module {mod['path']} does not match its pinned SHA-256")
    return errs


HEADER = ("Classification", "Classified by", "Checked by", "Record", "Status")
TRIGGERS = {"write", "external", "money", "sensitive", "irreversible", "control", "reliance", "unattended", "repeat", "sources", "waiting", "trial"}
PERSON_CHECKS = {"money", "sensitive", "irreversible", "control", "reliance"}
FIRST_STEP = "**First step: if Status says draft-only, prepare and show, and stop before any effect.**"

# The merge rule, word for word, in these two recipes and nowhere else. It grants nothing.
MERGING = {"merge-verified-candidate", "independent-parallel-verification"}
MERGE_RULE = (
    "**Merging follows each owner's own recorded rules.** This recipe grants no authority to merge, "
    "disclose, release or deploy. Stop here until a person has checked this classification for the "
    "adopter's setting. Do not merge until the repository's owner has recorded a written mandate, someone "
    "who did not write it has verified the frozen commit, and no reserved owner decision is open."
)
# The same rule as the index and the contract state it: once, word for word.
MERGE_INDEX = (
    "`merge-verified-candidate` and `independent-parallel-verification` always need a person's check, and "
    "merging also needs the repository owner's recorded written mandate, a frozen commit verified by "
    "someone who did not write it, and no open reserved owner decision: merging follows each owner's own "
    "recorded rules, and a recipe grants no authority."
)
# Words that would state one team's own merge authority in a shared recipe. A guard against known forms, not proof.
PRIVATE_MERGE = re.compile(r"only exception|founder's word|\b(?:the|our) lead (?:may )?merges?\b|standing mandate,? ?here|this programme's own work|issuecomment|\bos#\d")


# The whole header, exactly: title, these rows once each in this order, the first step, the merge rule where due.
ROWS = ("ID, revision, status", *HEADER, "Owner, approver", "Capabilities", "Policy pins")
PLAIN = (r"# [^|<&\n]+\n\n\| Field \| Value \|\n\|---\|---\|\n" + "".join(rf"\| {r} \| (\S[^|<&\n]*) \|\n" for r in ROWS)
         + r"\n" + re.escape(FIRST_STEP) + r"\n")
STATUS_CELL = re.compile(r"(?:^|[|>])CELL[|<]|[|>]CELL$".replace("CELL", r"\W*?(?:status|id, revision, status)\W*?"), re.I | re.M)


def check_recipe(text: str, merging: bool = False) -> list[str]:
    """recipes/recipe-contract/CONTRACT.md section 1. Proves that the fields are there, not that they are true."""
    head, _, body = text.partition("\n## ")
    m = re.fullmatch(PLAIN + (r"\n" + re.escape(MERGE_RULE) + r"\n" if merging else ""), head)
    revision = m and re.fullmatch(r"`([a-z0-9-]+)`, (v\d+\.\d+), candidate\b(?!.*, v\d).*", m.group(1))
    if not revision:
        return ["the header is not exactly: title, the nine rows in order, the first step" + (", the merge rule" if merging else "")]
    if "exception" in head.lower():
        return ["the header names an exception; no recipe has one"]
    if re.search(r"<(?:table|tr|td|th)(?:[\s>]|$)", text, re.I):
        return ["an HTML table; only Markdown tables are read"]
    # It reads lines, not Markdown: honest text with a pipe and one of the two words is refused, code included.
    # Each cell as written, and as a reader sees it: no link targets, tags, entities or anything but letters.
    cells = [c.lower() for l in body.splitlines() if "|" in l for t in (l, re.sub(r"\]\([^)]*\)|<[^>|]*>", "", html.unescape(l))) for c in t.split("|")]
    if STATUS_CELL.search(body) or any(w in c or w in re.sub(r"[^a-z]", "", c) for c in cells for w in ("status", "revision")):
        return ["a line with a pipe outside the header shows Status or revision; use another word, or put the command in a separate file or on a line without a pipe"]
    errs = []
    cls, by, checked, record, status = (m.group(n).strip("`") for n in range(2, 7))
    if status not in ("draft-only", "checked"):
        errs.append(f"Status {status!r} is neither draft-only nor checked")
    if status == "draft-only":
        return errs
    m = re.fullmatch(r"((?:agent|human):[a-z0-9-]+), for (v\d+\.\d+), (\d{4}-\d{2}-\d{2})", checked)
    try:
        dated = bool(m) and datetime.date.fromisoformat(m.group(3)) <= datetime.datetime.now(datetime.timezone.utc).date()
    except ValueError:
        dated = False
    names = [c.strip() for c in cls.split(",")]
    why = [w for bad, w in (
        (names != ["none"] and not set(names) <= TRIGGERS, "Classification is missing, disputed or not a list of triggers"),
        (not re.fullmatch(r"(?:agent|human):[a-z0-9-]+", by), "Classified by is missing"),
        (not m, "Checked by is missing, or is not 'who, for vX.Y, date'"),
        (bool(m) and not dated, "the date of the check is not a date up to today (UTC)"),
        (bool(m) and m.group(1).split(":")[1] == by.split(":")[-1], "Checked by is the same as Classified by"),
        (bool(m) and m.group(2) != revision.group(2), "Checked by is for another revision"),
        (bool(m) and bool(PERSON_CHECKS & set(names)) and not m.group(1).startswith("human:"), "this classification needs a person as checker"),
        (not re.fullmatch(r"https://\S+", record), "Record is not a link"),
        (f"recipes/{revision.group(1)}/" in record, "Record links to the recipe itself"),
    ) if bad]
    return errs + [f"must be draft-only: {w}" for w in why]


def check_recipes(root: Path) -> list[str]:
    folders = sorted(p for p in (root / "recipes").iterdir() if p.is_dir() and p.name != "recipe-contract")
    errs = [f"recipes/{p.name} is a loose file; a recipe is a folder" for p in sorted((root / "recipes").iterdir()) if not p.is_dir() and p.name != "README.md"]
    return errs + [f"recipe {p.name}: {e}" for p in folders for e in (check_recipe((p / "RECIPE.md").read_text(encoding="utf-8"), p.name in MERGING) if (p / "RECIPE.md").is_file() else ["RECIPE.md is missing"])]


def check_merge_rule(root: Path) -> list[str]:
    """The index and the contract state the rule once, word for word; no recipe file states a private merge authority."""
    errs = []
    for f in ("README.md", "recipe-contract/CONTRACT.md"):
        p = root / "recipes" / f
        if not p.is_file() or p.read_text(encoding="utf-8").count(MERGE_INDEX) != 1:
            errs.append(f"recipes/{f} does not state the merge rule exactly once, word for word")
    for p in sorted((root / "recipes").rglob("*.md")):
        t = html.unescape(p.read_text(encoding="utf-8")).replace("\u2019", "'").lower()
        if PRIVATE_MERGE.search(re.sub(r"\s+", " ", re.sub(r"[*_`]", "", t))):
            errs.append(f"{p.relative_to(root).as_posix()} states a private merge authority; recipes grant none (a word list: passing it is not proof)")
    return errs


def check_versions(root: Path) -> list[str]:
    errs = []
    for p in json.loads((root / "packages.json").read_text(encoding="utf-8"))["packages"]:
        f = root / p["path"] / "RECIPE.md"
        if p.get("type") == "recipe" and not (p.get("entry") == "RECIPE.md" and f.is_file() and re.fullmatch(r"recipes/(?!recipe-contract$)[a-z0-9-]+", p["path"])):
            errs.append(f"package {p['id']}: its entry is not a validated recipes/<name>/RECIPE.md")
        m = re.search(r"^\| ID, revision, status \| `[^`]*`, v(\d+\.\d+),", f.read_text(encoding="utf-8"), re.M) if f.is_file() else None
        if f.is_file() and (not m or p["version"] != f"{m.group(1)}-candidate"):
            errs.append(f"package {p['id']}: version {p['version']!r} in packages.json is not its recipe's")
    return errs


def iter_scan_files(root: Path):
    for dirpath, dirnames, filenames in os.walk(root, followlinks=False):
        # Under blueprints/ nothing is skipped: a Blueprint may name its own output folders.
        if not Path(dirpath).relative_to(root).parts[:1] == ("blueprints",):
            dirnames[:] = [d for d in dirnames if d not in SCAN_SKIP_DIRS]
        for f in filenames:
            p = Path(dirpath) / f
            # A worktree's or submodule's .git is a pointer file: git metadata, never published.
            # Skip only that name; other skip-directory names are still scanned as files.
            if f != ".git" and not p.is_symlink():
                yield p


def scan(root: Path) -> list[str]:
    errs: list[str] = []
    for path in sorted(iter_scan_files(root)):
        rel = path.relative_to(root).as_posix()
        data = path.read_bytes()
        if b"\0" in data[:8192]:
            errs.append(f"scan: {rel} is binary; binary files need a reviewed exception")
            continue
        text = data.decode("utf-8", errors="replace")
        for n, line in enumerate(text.splitlines(), 1):
            for name, pat in SECRET_PATTERNS.items():
                if pat.search(line):
                    errs.append(f"scan: {rel}:{n} looks like a {name}")
            for m in EMAIL.finditer(line):
                if not SAFE_EMAIL_DOMAINS.search(m.group(1)):
                    errs.append(f"scan: {rel}:{n} contains a non-example email address")
            for m in HOME_PATH.finditer(line):
                if m.group(1).lower() not in SAFE_HOME_NAMES:
                    errs.append(f"scan: {rel}:{n} contains a personal home-directory path")
            for m in IPV4.finditer(line):
                try:
                    ip = ipaddress.IPv4Address(m.group(1))
                except ValueError:
                    continue
                if not (ip.is_loopback or ip.is_unspecified or ip in PUBLIC_PROBES or any(ip in net for net in DOC_NETS)):
                    errs.append(f"scan: {rel}:{n} contains an IPv4 address")
    return errs


def check_blueprint_files(root: Path) -> list[str]:
    """Every tracked file under blueprints/ is a regular file (Git mode 100644 or 100755): no symlink, no submodule.
    Outside a Git work tree (a copy), the files on disk are checked the same way."""
    base = root / "blueprints"
    if not base.is_dir():
        return []
    errs = []
    if (root / ".git").exists():
        try:
            out = subprocess.run(["git", "-C", str(root), "ls-files", "-s", "-z", "--", "blueprints"],
                                 check=True, capture_output=True, text=True).stdout
        except (OSError, subprocess.CalledProcessError) as exc:
            return [f"blueprints: cannot list tracked files with git: {exc}"]
        for rec in filter(None, out.split("\0")):
            mode, path = rec.split(" ", 1)[0], rec.split("\t", 1)[1]
            if mode not in ("100644", "100755"):
                errs.append(f"blueprints: {path} has Git mode {mode}; only regular files are allowed")
    for dirpath, dirnames, filenames in os.walk(base, followlinks=False):
        for name in dirnames + filenames:
            p = Path(dirpath) / name
            if p.is_symlink() or not (p.is_dir() or p.is_file()):
                errs.append(f"blueprints: {p.relative_to(root).as_posix()} is a link or not a regular file")
    return errs


# Inline links and images, [text](dest "title") or [text](<dest>), are parsed by _md_inline_links:
# a bare destination may nest balanced parentheses up to MAX_PAREN_DEPTH (cmark's limit is 32).
MAX_PAREN_DEPTH = 32
# Reference-style definition: [label]: dest "title" (up to three spaces of indent).
MD_DEF = re.compile(r"^ {0,3}\[[^\]]+\]:\s*(?:<([^<>\n]*)>|(\S+))")
# HTML href or src, quoted or not, with optional whitespace around the equals sign.
HTML_REF = re.compile(r"(?i)\b(?:href|src)\s*=\s*(?:\"([^\"]*)\"|'([^']*)'|([^\s\"'=<>`]+))")
INLINE_CODE = re.compile(r"(`+)(.+?)\1")
HTML_CODE = re.compile(r"(?is)<code\b.*?</code>")
FENCE = re.compile(r"^ {0,3}(`{3,}|~{3,})")
CODE_SPAN = re.compile(r"`([^`\s]+)`")
BLUEPRINT_LINE = re.compile(r"\*\*Blueprint:\*\* `(blueprints/[A-Za-z0-9_.-]+)`")
TOP_LEVEL = ("blueprint-contract", "blueprints", "core", "design-kit", "docs", "evals", "playbooks", "recipes", "scripts", "tests")


def _md_inline_links(line: str) -> list[tuple[int, int, str]]:
    """(start, end, destination) of each inline Markdown link or image destination on the line."""
    out, i, n = [], 0, len(line)
    while True:
        i = line.find("](", i)
        if i < 0:
            return out
        start, k = i, i + 2
        while k < n and line[k] in " \t":
            k += 1
        if k < n and line[k] == "<":
            close = line.find(">", k + 1)
            if close < 0 or "<" in line[k + 1:close]:
                i += 2
                continue
            dest, k = line[k + 1:close], close + 1
        else:
            depth, d0 = 0, k
            while k < n and not line[k].isspace():
                c = line[k]
                if c == "(":
                    depth += 1
                    if depth > MAX_PAREN_DEPTH:
                        break
                elif c == ")":
                    if depth == 0:
                        break
                    depth -= 1
                elif c == "<":
                    break
                k += 1
            if depth != 0 or k == d0:
                i += 2
                continue
            dest = line[d0:k]
        while k < n and line[k] in " \t":
            k += 1
        if k < n and line[k] in "\"'(":
            end_q = {'"': '"', "'": "'", "(": ")"}[line[k]]
            close = line.find(end_q, k + 1)
            if close < 0:
                i += 2
                continue
            k = close + 1
            while k < n and line[k] in " \t":
                k += 1
        if k < n and line[k] == ")":
            out.append((start, k + 1, dest))
            i = k + 1
        else:
            i += 2


def _strip_md_links(line: str) -> str:
    for start, end, _ in reversed(_md_inline_links(line)):
        line = line[:start] + line[end:]
    return line


def _link_targets(line: str, is_html: bool) -> list[str]:
    """Link destinations a reader would follow, outside code: Markdown inline and reference-style links, HTML href and src."""
    if is_html:
        line = HTML_CODE.sub("", line)
        return [next(g for g in m.groups() if g is not None) for m in HTML_REF.finditer(line)]
    line = INLINE_CODE.sub("", line)
    found = [dest for _, _, dest in _md_inline_links(line)]
    d = MD_DEF.match(line)
    if d:
        found.append(d.group(1) if d.group(1) is not None else d.group(2))
    return found + [next(g for g in m.groups() if g is not None) for m in HTML_REF.finditer(line)]


def check_references(root: Path) -> list[str]:
    """Every relative link and every repository-rooted backticked path in .md and .html files names a file that exists.
    Fenced code blocks, inline code and HTML <pre> or <code> are examples, not links, and are skipped;
    percent-encoding and HTML entities are decoded before the target is looked up."""
    errs: list[str] = []
    for path in sorted(iter_scan_files(root)):
        if path.suffix not in (".md", ".html"):
            continue
        is_html = path.suffix == ".html"
        rel = path.relative_to(root).as_posix()
        entry_base = None  # an append-only feed entry names its Blueprint; its paths are relative to that folder
        fence = None  # the opening fence while inside a fenced code block
        in_pre = False
        for n, line in enumerate(path.read_text(encoding="utf-8", errors="replace").splitlines(), 1):
            if is_html:
                if in_pre:
                    if re.search(r"(?i)</pre\s*>", line):
                        in_pre, line = False, re.split(r"(?i)</pre\s*>", line, 1)[1]
                    else:
                        continue
                line = re.sub(r"(?is)<pre\b.*?</pre\s*>", "", line)
                if re.search(r"(?i)<pre\b", line):
                    in_pre, line = True, re.split(r"(?i)<pre\b", line, 1)[0]
            else:
                f = FENCE.match(line)
                if fence:
                    if f and f.group(1)[0] == fence[0] and len(f.group(1)) >= len(fence) and not line.strip().strip(fence[0]):
                        fence = None
                    continue
                if f:
                    fence = f.group(1)
                    continue
            named = BLUEPRINT_LINE.search(line)
            if named:
                entry_base = root / named.group(1)
            for raw in _link_targets(line, is_html):
                url = html.unescape(raw.strip())
                # Classify the raw URL before any percent decoding: notes%3Arough.md is a local file, not a scheme.
                if re.match(r"^[A-Za-z][A-Za-z0-9+.-]*:", url) or url.startswith("//"):
                    continue
                # Split off the fragment and query first, then decode: an encoded %23 or %3F stays part of the file name.
                target = urllib.parse.unquote(url.split("#", 1)[0].split("?", 1)[0])
                if not target:
                    continue
                full = root / target.lstrip("/") if target.startswith("/") else path.parent / target
                if not full.exists():
                    errs.append(f"references: {rel}:{n} links to {target}, which does not exist")
            if is_html:
                continue
            for m in CODE_SPAN.finditer(_strip_md_links(line)):
                target = m.group(1).rstrip(".,;:").split("#", 1)[0]
                parts = target.split("/")
                if len(parts) > 1 and parts[0] in TOP_LEVEL and "." in parts[-1] and not any(c in target for c in "*<>{}[]$"):
                    bases = [path.parent, *(a for a in path.parent.parents if a == root or root in a.parents)] + ([entry_base] if entry_base else [])
                    if not any((b / target).exists() for b in bases):
                        errs.append(f"references: {rel}:{n} names {target}, which does not exist")
    return errs


def main(argv: list[str] | None = None) -> int:
    ap = argparse.ArgumentParser(description=__doc__.splitlines()[0])
    ap.add_argument("--root", default=Path(__file__).resolve().parent.parent, type=Path)
    ap.add_argument("--skip-scan", action="store_true")
    args = ap.parse_args(argv)
    root = args.root.resolve()
    try:
        inventory = json.loads((root / "releases.json").read_text(encoding="utf-8"))
    except (OSError, ValueError) as exc:
        print(f"ERROR: cannot read releases.json: {exc}")
        return 2

    errors: list[str] = []
    for pkg in inventory["packages"]:
        pkg_errs = check_package(root, pkg)
        errors += pkg_errs
        if not pkg_errs:
            print(f"PASS {pkg['id']} v{pkg['version']}: {pkg['file_count']} files match {pkg['manifest']}")
    core_errs = check_core(root, inventory["core"])
    errors += core_errs
    if not core_errs:
        print(f"PASS core v{inventory['core']['version']}: canonical hash, {len(inventory['core']['copies'])} bundled copies and {len(inventory['core'].get('modules', []))} module(s) match")
    if (root / "recipes").is_dir():
        recipe_errs = check_recipes(root) + check_merge_rule(root) + check_versions(root)
        errors += recipe_errs
        if not recipe_errs:
            print("PASS recipes: every header is complete, and draft-only unless checked (fields present, not proof that they are true)")
    bp_errs = check_blueprint_files(root)
    errors += bp_errs
    if not bp_errs and (root / "blueprints").is_dir():
        print("PASS blueprints: every file is a regular file, no link or submodule")
    ref_errs = check_references(root)
    errors += ref_errs
    if not ref_errs:
        print("PASS references: every relative link and repository path named in Markdown or HTML exists")
    if not args.skip_scan:
        scan_errs = scan(root)
        errors += scan_errs
        if not scan_errs:
            print("PASS scan: no credential, email, home-path or IPv4 pattern found (not proof of anonymisation)")

    for e in errors:
        print(f"FAIL {e}")
    print("RESULT", "FAIL" if errors else "PASS", f"({len(errors)} problem(s))")
    return 1 if errors else 0


if __name__ == "__main__":
    sys.exit(main())
