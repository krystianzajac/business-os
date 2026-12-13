#!/usr/bin/env python3
"""Check every playbook against the templates in templates/playbook/.

Standard library and git only, read-only, no credentials. Rules:
  1. Every folder in playbooks/ and candidates/ is listed as a playbook in packages.json.
  2. A playbook has every standing document, at least one agent role file, and the devil's advocate.
  3. Each document states the current version of its template, and has every template heading once, in order.
  4. A template's plain text is fixed: each line appears in the same section. A section without a [FILL: ...]
     field is copied exactly. Every devil's advocate file has the same definition and no section of its own.
     No field or instruction is left over, and every section has text.
  5. No page except CHANGELOG.md and a pinned COMMON_ARCHITECTURE.md names another playbook together with a version number.
  6. In START_HERE.md every name of a file in the package is a link, and every relative link works.
  7. Playbooks in not-refreshed.json are reported, not failed. One that passes must leave the list.
  8. Against --base REV: no name is added to that list, and a template that changed has a higher version.

Usage: python3 -I scripts/check_playbook_templates.py [--root PATH] [--base REV]
Exit status: 0 pass, 1 a rule failed, 2 the templates or git could not be read.
"""
from __future__ import annotations

import argparse
import json
import re
import subprocess
import sys
from pathlib import Path

HOME = "templates/playbook"
WAITING = f"{HOME}/not-refreshed.json"
DEVIL = "AGENTS/devils-advocate.md"
AGENT, NOT_AGENTS = "AGENTS/agent.md", ("README.md", "human-roles.md")
NO_VERSION_RULE = ("CHANGELOG.md", "COMMON_ARCHITECTURE.md")  # history, and a pinned copy of the shared contract
STATES = re.compile(r"^Template: (\S+) v([1-9]\d*)$", re.M)
FIELD = re.compile(r"\[FILL(?::[^\]]*)?\]")
# How people write each playbook's name. A package id that is not here is known by the id itself.
NAMES = {
    "coding": "coding", "gtm": "gtm|go-to-market", "customer-experience": "customer experience|cx",
    "executive-management": "executive management|executive", "finance": "finance and fundraising|finance",
    "hardware-firmware": "hardware and firmware(?: engineering)?|hardware|firmware",
    "it-cybersecurity": "it and cybersecurity|it and security|it", "legal-compliance": "legal and compliance|legal",
    "operations": "operations|ops", "people-culture": "people and culture|people",
    "product-management": "product management|product", "project-management": "project management|pm",
    "quality-management": "quality management|quality", "research-development": r"research and development|r&d|research",
}


def squash(text: str) -> str:
    return " ".join(text.split())


def sections(text: str) -> list[tuple[str, list[str]]]:
    """(heading, non-empty lines) for each heading of level 2 or 3; '' is the part above the first. Code is not a heading."""
    out: list[tuple[str, list[str]]] = [("", [])]
    fence = ""
    for line in re.sub(r"<!--.*?-->", "", text, flags=re.S).splitlines():
        mark = re.match(r"\s*(```+|~~~+)", line)
        if mark and (not fence or mark.group(1).startswith(fence)):
            fence = "" if fence else mark.group(1)
        if not fence and not mark and re.match(r"#{2,3} ", line):
            out.append((squash(line), []))
        elif line.strip():
            out[-1][1].append(squash(line))
    return out


def fixed(lines: list[str]) -> list[str]:
    return [l for l in lines if not l.startswith("> Instruction:")]


def matches(wanted: str, line: str) -> bool:
    """Does the line hold the template line, with any text in place of each field?"""
    return re.fullmatch(".*\\S.*".join(re.escape(p) for p in FIELD.split(wanted)), line) is not None


def compare(template: str, text: str) -> list[str]:
    """What is wrong with a document, compared with its template."""
    name, version = STATES.findall(template)[0]
    stated = STATES.findall(text)
    if len(stated) != 1 or stated[0][0] != name:
        return [f"needs exactly one line 'Template: {name} v{version}'"]
    if stated[0][1] != version:
        return [f"follows template v{stated[0][1]}, and the current one is v{version}"]
    errs = []
    if FIELD.search(text) or "[FILL" in text or re.search(r"^\s*> Instruction:", text, re.M):
        errs.append("still has a template field or instruction")
    want, have = sections(template), sections(text)
    heads = [h for h, _ in want]
    found = [h for h, _ in have if h in heads]
    missing = [h for h in heads if h not in found]
    if missing:
        errs.append("has no section " + ", ".join(f"'{h}'" for h in missing))
    elif found != heads:
        errs.append("has its template sections twice or in another order")
    own = [h for h, _ in have if h not in heads]
    if f"{name}.md" == DEVIL and own:  # this role is the same everywhere, so nothing may narrow it
        errs.append(f"adds the section '{own[0]}'; this file has only the template's sections")
    body = dict(reversed(have))
    for head, lines in want:
        if head not in body:
            continue
        mine, rules = body[head], fixed(lines)
        where = f"'{head}'" if head else "the part above the first section"
        if head and lines and not any(FIELD.search(l) for l in rules):
            if rules and " ".join(mine) != " ".join(rules):
                errs.append(f"{where} must be copied from the template word for word")
            continue
        left = list(mine)  # each line counts once, so fixed text never fills an empty field
        for rule in sorted(rules, key=lambda l: -len(FIELD.sub("", l))):
            hit = next((m for m in left if matches(rule, m)), None)
            if hit is None:
                errs.append(f"{where} has nothing for '{rule[:70]}'")
            else:
                left.remove(hit)
    return errs


def versions_of_others(text: str, own: str) -> list[str]:
    """Places that name another playbook with a version, such as 'Coding v6.10'."""
    found = []
    for pid, names in NAMES.items():
        if own == pid or own.startswith(pid + "-"):
            continue
        loose = "?" if pid in ("coding", "gtm") else ""  # these two are often written without the v
        found += [squash(m.group(0)) for m in re.finditer(
            rf"(?i)(?<![\w-])(?:{names})(?: playbook)?[\s,(*`]+(?:version |v|playbook ){loose}\d+\.\d+[\w.-]*", text)]
    return found


def check_links(base: Path, files: list[str]) -> list[str]:
    """START_HERE.md: every file of the package that is named is a link, and every relative link has a target."""
    text = re.sub(r"^(```|~~~).*?^\1[^\n]*$", "", (base / "START_HERE.md").read_text(encoding="utf-8"), flags=re.M | re.S)
    errs = []
    for target in re.findall(r"\]\(([^)\s]+)\)", text):
        path = target.split("#")[0]
        if path and "://" not in target and not target.startswith("mailto:") and not (base / path).exists():
            errs.append(f"links to {target}, which is not there")
    rest = re.sub(r"\[[^\]]*\]\([^)]*\)", " ", text)
    rest = re.sub(r"`[^`\n]*\s[^`\n]*`", " ", rest)  # a command in code marks is not a reference
    for name in sorted({n for f in files for n in (f, f.rsplit("/", 1)[-1])}):
        if re.search(rf"(?<![\w/.-]){re.escape(name)}(?![\w/-])", rest):
            errs.append(f"names {name} without a link")
    return errs


def check_playbook(base: Path, pid: str, templates: dict[str, str]) -> list[str]:
    files = sorted(p.relative_to(base).as_posix() for p in base.rglob("*") if p.is_file())
    agents = [f for f in files if re.fullmatch(r"AGENTS/[^/]+\.md", f) and f.split("/")[1] not in NOT_AGENTS]
    pairs = [(t, t) for t in templates if t != AGENT] + [(f, DEVIL if "advocate" in f.lower() else AGENT) for f in agents if f not in templates]
    errs = [] if any(t == AGENT for _, t in pairs) else ["AGENTS/ has no agent role file"]
    for name, template in pairs:
        if name not in files:
            errs.append(f"{name} is missing")
            continue
        errs += [f"{name}: {e}" for e in compare(templates[template], (base / name).read_text(encoding="utf-8"))]
    for name in files:
        if name.endswith(".md") and name.rsplit("/", 1)[-1] not in NO_VERSION_RULE:
            errs += [f"{name}: names another playbook with a version, '{v}'"
                     for v in versions_of_others((base / name).read_text(encoding="utf-8"), pid)]
    if "START_HERE.md" in files:
        errs += [f"START_HERE.md: {e}" for e in check_links(base, files)]
    return errs


def read_templates(root: Path) -> dict[str, str]:
    """Path inside a playbook -> template text. README.md at the top is the guide, not a template."""
    home = root / HOME
    found = {p.relative_to(home).as_posix(): p.read_text(encoding="utf-8") for p in sorted(home.rglob("*.md"))}
    found.pop("README.md", None)
    for name in (AGENT, DEVIL, "START_HERE.md", "MASTER_PLAYBOOK.md"):
        if name not in found:
            raise ValueError(f"{HOME}/{name} is missing")
    for name, text in found.items():
        if [s[0] for s in STATES.findall(text)] != [name[:-3]]:
            raise ValueError(f"{HOME}/{name} needs exactly one line 'Template: {name[:-3]} v<number>'")
    return found


def check_base(root: Path, base: str, templates: dict[str, str], waiting: list[str]) -> list[str]:
    def git(*args: str) -> str:
        return subprocess.run(["git", "-C", str(root), *args], check=True, capture_output=True).stdout.decode("utf-8")

    git("rev-parse", "--verify", "--quiet", f"{base}^{{commit}}")
    old = git("ls-tree", "-r", "--name-only", base, "--", HOME).splitlines()
    if not old:
        return []  # first publication
    before = json.loads(git("show", f"{base}:{WAITING}")) if WAITING in old else []
    errs = [f"{WAITING}: {n} was added; names can only be removed" for n in waiting if n not in before]
    for name, text in templates.items():
        if f"{HOME}/{name}" not in old:
            continue
        was = git("show", f"{base}:{HOME}/{name}")
        if was != text and int(STATES.findall(text)[0][1]) <= int(STATES.findall(was)[0][1]):
            errs.append(f"{HOME}/{name} changed, so its version must go up")
    return errs


def main(argv: list[str] | None = None) -> int:
    ap = argparse.ArgumentParser(description=__doc__.splitlines()[0])
    ap.add_argument("--root", default=Path(__file__).resolve().parent.parent, type=Path)
    ap.add_argument("--base", help="the base revision: the pull request's base, or the previous commit on main")
    args = ap.parse_args(argv)
    root = args.root.resolve()
    try:
        templates = read_templates(root)
        waiting = json.loads((root / WAITING).read_text(encoding="utf-8"))
        books = {p["path"]: p["id"] for p in json.loads((root / "packages.json").read_text(encoding="utf-8"))["packages"]
                 if p.get("type") == "playbook"}
        errs = check_base(root, args.base, templates, waiting) if args.base is not None else []
    except (OSError, ValueError, KeyError, IndexError, subprocess.CalledProcessError) as exc:
        print(f"ERROR: cannot read the templates, the lists or git: {exc}")
        return 2
    folders = {f"{d}/{p.name}" for d in ("playbooks", "candidates") if (root / d).is_dir()
               for p in (root / d).iterdir() if p.is_dir()}
    for path in sorted(folders | set(books)):
        pid = books.get(path)
        if pid is None or path not in folders:
            errs.append(f"{path}: " + ("is not listed as a playbook in packages.json" if pid is None else "is not in playbooks/ or candidates/"))
            continue
        found = check_playbook(root / path, pid, templates)
        if pid not in waiting:
            errs += [f"{path}/{e}" for e in found]
            if not found:
                print(f"PASS {pid}: follows the current templates")
        elif found:
            print(f"NOT REFRESHED {pid}: {len(found)} difference(s) from the templates, reported only")
        else:
            errs.append(f"{pid} follows the templates; remove it from {WAITING}")
    for e in errs:
        print(f"FAIL {e}")
    print("RESULT", "FAIL" if errs else "PASS", f"({len(errs)} problem(s))" + ("" if args.base else ", no base revision: history not compared"))
    return 1 if errs else 0


if __name__ == "__main__":
    sys.exit(main())
