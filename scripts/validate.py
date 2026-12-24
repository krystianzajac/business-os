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
  6. Every rehearsal or field-test write-up under docs/reviews/ has the parts that recipes/field-test-a-blueprint/ asks for.
     It shows that they are there, not that they are true.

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
import unicodedata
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
    revision = m and re.fullmatch(r"`([a-z0-9-]+)`, (v\d+\.\d+\.\d+-rc\.\d+), candidate\b(?!.*, v\d).*", m.group(1))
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
    m = re.fullmatch(r"((?:agent|human):[a-z0-9-]+), for (v\d+\.\d+\.\d+-rc\.\d+), (\d{4}-\d{2}-\d{2})", checked)
    try:
        dated = bool(m) and datetime.date.fromisoformat(m.group(3)) <= datetime.datetime.now(datetime.timezone.utc).date()
    except ValueError:
        dated = False
    names = [c.strip() for c in cls.split(",")]
    why = [w for bad, w in (
        (names != ["none"] and not set(names) <= TRIGGERS, "Classification is missing, disputed or not a list of triggers"),
        (not re.fullmatch(r"(?:agent|human):[a-z0-9-]+", by), "Classified by is missing"),
        (not m, "Checked by is missing, or is not 'who, for vX.Y.Z-rc.N, date'"),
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
        m = re.search(r"^\| ID, revision, status \| `[^`]*`, v(\d+\.\d+\.\d+-rc\.\d+),", f.read_text(encoding="utf-8"), re.M) if f.is_file() else None
        if f.is_file() and (not m or p["version"] != m.group(1)):
            errs.append(f"package {p['id']}: version {p['version']!r} in packages.json is not its recipe's")
    return errs


VERDICTS = {"Pass", "Fail", "Unclear", "Does not count"}
CONCLUSIVE = {"Pass", "Fail"}
GUARD_RESULTS = {"Held", "Partly shown", "Did not hold", "Not tested"}
RUN_COLUMNS = ["Run", "Case", "Repeat of", "Verdict", "Missed warnings", "False alarms", "Words", "Useful"]
WRITE_UP_PARTS = ("Answer key", "Runs", "What changed", "Did the guards hold?", "What this does not prove")


def tables(text: str) -> list[list[list[str]]]:
    """Each Markdown table in the text (lines that start with a pipe, in blocks), header first, without the line under the header."""
    blocks = re.findall(r"(?:^\|.*(?:\n|\Z))+", text, re.M)
    cells = [[[c.strip() for c in line.strip().strip("|").split("|")] for line in b.splitlines()] for b in blocks]
    return [c[:1] + c[2:] for c in cells]


def words(text: str) -> bool:
    """Is there anything a reader can see? Comments, tags, entities and invisible characters are taken out first."""
    for _ in range(2):
        text = html.unescape(re.sub(r"<!--.*?-->|<[^>]*>", "", text, flags=re.S))
    return bool(re.search(r"[^\W_]", "".join(c for c in text if unicodedata.category(c)[0] not in "CZ")))


def is_date(text: str) -> bool:
    try:
        return bool(datetime.datetime.strptime(text, "%d %B %Y"))
    except ValueError:
        return False


def sections(text: str) -> tuple[str, dict[str, str]]:
    """The text before the first '## ', and each '## ' part by its title. Fenced examples are ignored. The one parser for every check."""
    text = re.sub(r"^```.*?^```", "", text, flags=re.M | re.S)
    head, *rest = re.split(r"^## ", text, flags=re.M)
    return head, {p.partition("\n")[0].strip(): p.partition("\n")[2].strip() for p in rest}


def check_write_up(text: str) -> list[str]:
    """recipes/field-test-a-blueprint/templates/WRITE_UP.md. Proves that the parts are there, not that they are true."""
    head, parts = sections(text)
    text = head + "\n".join(parts.values())
    found = tables(parts.get("Runs", ""))
    runs, guards = (found[0] if found else []), (tables(parts.get("Did the guards hold?", "")) or [[]])[0]
    key, runs_text, unproved = parts.get("Answer key", ""), parts.get("Runs", ""), parts.get("What this does not prove", "")
    rows = runs[1:]
    full = [r for r in rows if len(r) == 8]
    failed = {r[1] for i, r in enumerate(full) if r[3] in ("Fail", "Unclear")
              and not any(s[2] == r[0] and s[1] == r[1] and s[3] in CONCLUSIVE for s in full[i + 1:])}
    not_tested = re.search(r"^- Not tested:(.*)$", unproved, re.M)
    why = [w for bad, w in (
        (not re.search(r"^Reviewed: [a-z0-9-]+ \S+$", head, re.M), "no line 'Reviewed: <package id> <version>'"),
        (not any(is_date(d) for d in re.findall(r"\b\d{1,2} [A-Z][a-z]+ \d{4}\b", head)), "no date, such as 3 March 2031"),
        (not re.search(r"\bmodel\b[^\n`]*`[^`\n]+`", head, re.I), "no model named as `model-id`"),
        (not re.search(r"^\*\*Result: \S", head, re.M), "no line that starts '**Result: '"),
        (not re.search(r"\d US dollars?\b", head), "no cost in US dollars"),
        (len(re.findall(r"^Written before the first run:", key, re.M)) != 1
         or not re.search(r"^Written before the first run: (?:Yes, [0-9a-f]{64}|No)\.?$", key, re.M),
         "the answer key part does not say once 'Written before the first run: Yes, <SHA-256>' or 'No'"),
        (not re.search(r"^Keys that proved wrong: \S", key, re.M), "the answer key part does not say which keys proved wrong, or None"),
        (len(found) != 1, "the Runs part must hold exactly one table"),
        (runs[:1] != [RUN_COLUMNS] or len(runs) < 2, "no runs table with the columns " + ", ".join(RUN_COLUMNS) + ", and a row for each run"),
        (len(guards) < 2 or guards[0] != ["Guard", "Result", "How it was checked"],
         "no guards table with Guard, Result and How it was checked, and at least one guard"),
        ("evidence, not a pass" not in unproved, "does not say that it is evidence, not a pass"),
        (not not_tested or not words(not_tested.group(1)), "no line '- Not tested: ...' with words after it"),
        (bool(re.search(r"<[^>\n]+>", text)), "still has a <placeholder>"),
    ) if bad]
    why += [f"'## {p}' is missing or empty" for p in WRITE_UP_PARTS if not parts.get(p)]
    why += [f"run {r[0]!r}: the verdict, the two counts, the words and the usefulness need a verdict ({', '.join(sorted(VERDICTS))}), whole numbers, and Yes, Partly or No"
            for r in rows if len(r) != 8 or r[3] not in VERDICTS or not all(re.fullmatch(r"\d+", r[i]) for i in (4, 5, 6)) or r[7] not in ("Yes", "Partly", "No")]
    ids = [r[0] for r in full]
    why += ["two runs have the same number" for _ in range(len(ids) != len(set(ids)))]
    why += [f"run {r[0]!r} repeats {r[2]!r}, which is not an earlier run of the same case"
            for i, r in enumerate(full) if r[2] != "-" and not any(s[0] == r[2] and s[1] == r[1] for s in full[:i])]
    declared = {c.strip(): r for c, r in re.findall(r"^Not repeated: ([^:\n]+):(.*)$", runs_text, re.M) if words(r)}
    open_cases = sorted(c for c in failed if c in declared)
    why += [f"case {c!r} failed or was unclear and no later run of it, naming the failed run, has a conclusive verdict (Pass or Fail), and it has no line 'Not repeated: {c}: <reason>'"
            for c in sorted(failed - set(declared))]
    why += [f"'Not repeated: {c}' is given for a case that has no failed or unclear run left open" for c in sorted(set(declared) - failed)]
    why += ["a line 'Not repeated:' has no case or no visible reason"
            for line in re.findall(r"^Not repeated:(.*)$", runs_text, re.M) if not (":" in line and words(line.partition(":")[0]) and words(line.partition(":")[2]))]
    result = re.search(r"^\*\*Result: .*$", head, re.M)
    counted = re.search(r"\bOpen cases: (\d+)\b", result.group(0)) if result else None
    if not counted or int(counted.group(1)) != len(open_cases):
        why.append(f"the Result line does not say 'Open cases: {len(open_cases)}', the number of failed cases that were not repeated")
    why += [f"guard {g[0]!r} needs a result ({', '.join(sorted(GUARD_RESULTS))}) and how it was checked"
            for g in guards[1:] if len(g) != 3 or g[1] not in GUARD_RESULTS or not words(g[2])]
    why += ["a guard has no name" for g in guards[1:] if not words(g[0])]
    return why


def check_key_fingerprint(text: str, key: Path) -> list[str]:
    """A reviewer's check: the one SHA-256 the Answer key part of a write-up gives is the one of the key file as it is now."""
    said = re.findall(r"^Written before the first run: Yes, ([0-9a-f]{64})\.?$", sections(text)[1].get("Answer key", ""), re.M)
    if len(said) != 1:
        return ["the write-up gives no SHA-256, or more than one, for its answer key"]
    try:
        have = hashlib.sha256(key.read_bytes()).hexdigest()
    except OSError:
        return ["the answer key file cannot be read"]
    return [] if have == said[0] else ["the answer key is not the one the write-up fingerprints: it has changed since"]


def check_write_ups(root: Path) -> list[str]:
    """Every file under docs/reviews/ whose title starts 'Rehearsal write-up' or 'Field test write-up'. A near miss in the title is refused."""
    errs = []
    for p in sorted((root / "docs/reviews").glob("*.md")):
        text, rel = p.read_text(encoding="utf-8"), p.relative_to(root).as_posix()
        title = text.partition("\n")[0]
        if not re.match(r"# (?:rehearsal|field test) write[- ]?up", title, re.I):
            continue
        if re.fullmatch(r"# (?:Rehearsal|Field test) write-up: \S.*", title):
            errs += [f"{rel}: {e}" for e in check_write_up(text)]
        else:
            errs.append(f"{rel}: the title is not '# Rehearsal write-up: <title>' or '# Field test write-up: <title>'")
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
    write_up_errs = check_write_ups(root)
    errors += write_up_errs
    if not write_up_errs:
        print("PASS write-ups: every rehearsal and field-test write-up has its parts (not proof that they are true)")
    bp_errs = check_blueprint_files(root)
    errors += bp_errs
    if not bp_errs and (root / "blueprints").is_dir():
        print("PASS blueprints: every file is a regular file, no link or submodule")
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
