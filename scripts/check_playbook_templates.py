#!/usr/bin/env python3
"""Check every playbook against the templates in templates/playbook/.

Standard library and git only, read-only, no credentials. Rules:
  1. Every folder in playbooks/ and candidates/ is listed as a playbook in packages.json.
  2. A playbook has every standing document, at least one agent role file, and the devil's advocate.
  3. Each document states the current version of its template, and has every template heading once, in order.
  4. A template's plain text is fixed: the same lines, in the same order. Text of its own goes only where the template has
     a [FILL: ...] field on a line alone, in more rows of a table or list, or under a heading of its own.
     Every devil's advocate file has the same definition and no heading of its own.
  5. No page except CHANGELOG.md, COMPATIBILITY.md, UPSTREAM.md and a pinned COMMON_ARCHITECTURE.md names another playbook together with a version number.
  6. In START_HERE.md every name of a file in the package is a link. There, in ROUTES.md and in COOKBOOK.md every relative link works.
     A recipe or form named in the route index or the cookbook is a link, or the document says that there is none.
     Fill-in records are in FORMS/, not in templates/.
  7. Every core rule starts with its own number in bold, as a bullet ('- **8.** text'), so that no list renumbers it. Every rule number
     that another page cites ('rule 8', 'rules 3 and 5') is a rule of CORE_RULES.md. Every link to a section (#anchor) of a page of the
     package reaches a heading that is there. The devil's advocate file has no heading below level three, indented or not.
     Every bullet of CORE_RULES.md is a rule with its bold number.
  8. Playbooks in not-refreshed.json are reported, not failed. One that passes must leave the list.
  9. Against --base REV: no name is added to that list, no template is removed, and a template that changed has a higher version.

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
from urllib.parse import unquote

HOME = "templates/playbook"
WAITING = f"{HOME}/not-refreshed.json"
DEVIL = "AGENTS/devils-advocate.md"
AGENT, NOT_AGENTS = "AGENTS/agent.md", ("README.md", "human-roles.md")
REQUIRED = ("START_HERE.md", "CORE_RULES.md", "MASTER_PLAYBOOK.md", "ROUTES.md", "COOKBOOK.md", "BOOTSTRAP/FIRST_HOUR.md", "DEPLOYMENT.md",
            "CONTROL_AND_INTERFACES.md", "VALIDATION.md", "REVIEW.md", "KNOWN_LIMITS.md", "CHANGELOG.md",
            "WHY_THIS_PLAYBOOK_EXISTS.md", "AGENTS/README.md", AGENT, DEVIL)
LINKED = {"ROUTES.md": (("Recipes", "Forms"), "none", r"none\.?"), "COOKBOOK.md": (("Recipe",), "Not applicable:", r"not applicable: *\S.*")}
RULER = re.compile(r"\|[ :|-]*-[ :|-]*")
HEADER = re.compile(r"\A---\n.*?^---\n", re.M | re.S)
RUNTIME = re.compile(r"^(?:hooks|autoCompactWindow):.*\n(?:[ \t]+.*\n)*", re.M)  # an agent header may also hold these settings
NO_VERSION_RULE = ("CHANGELOG.md", "COMMON_ARCHITECTURE.md", "COMPATIBILITY.md", "UPSTREAM.md")  # history, a pinned copy of the shared contract, and the record of which versions were read
STATES = re.compile(r"^Template: (\S+) v([1-9]\d*)$", re.M)
FIELD = re.compile(r"\[FILL(?::[^\]]*)?\]")
# How people write each playbook's name. A package id that is not here is known by the id itself.
NAMES = {
    "coding": "coding", "gtm": "gtm|go-to-market", "customer-experience": "customer experience|cx",
    "executive-management": "executive management|executive", "finance": "finance and fundraising|finance",
    "hardware-firmware": "hardware and firmware(?: engineering)?|hardware|firmware",
    "it-cybersecurity": "it and cybersecurity|it and security|(?-i:IT)", "legal-compliance": "legal and compliance|legal",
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


def line_pattern(rule: str, repeat: bool = False) -> re.Pattern:
    """One template line with a [FILL] field inside it, as a pattern for one line. In a row or list item that may be repeated,
    the numbers of the template line stand for any number."""
    cell = r"(?:\\.|[^|\\\n])*[^|\s](?:\\.|[^|\\\n])*" if rule.startswith("|") else r"[^\n]*\S[^\n]*"
    parts = FIELD.split(rule)
    if repeat:
        return re.compile(cell.join(re.sub(r"[0-9]+", "[0-9]+", re.escape(p)) for p in parts))
    return re.compile(cell.join(re.escape(p) for p in parts))


def differs(rules: list[str], lines: list[str]) -> str:
    """What is wrong with the lines of one section, or '' if nothing is.

    Matching goes along the lines once for each rule and keeps the set of places reached, so the time is linear in the
    lines and the rules, whatever the text holds."""
    count = len(lines)
    reached: list[set[int]] = [{0}]
    for rule in rules:
        here: set[int] = set()
        if FIELD.fullmatch(rule):  # a field alone takes one line or more
            if reached[-1]:
                here = set(range(min(reached[-1]) + 1, count + 1))
        elif not FIELD.search(rule):
            here = {j + 1 for j in reached[-1] if j < count and lines[j] == rule}
        else:
            first = line_pattern(rule)
            again = line_pattern(rule, True) if re.match(r"\||- \[ \]|\d+\.", rule) else None
            ended = 0  # everything up to here was reached by an earlier line of the same run
            for j in sorted(reached[-1]):
                if j < count and j + 1 > ended and first.fullmatch(lines[j]):
                    here.add(j + 1)
                    ended = k = j + 1
                    while again and k < count and again.fullmatch(lines[k]):
                        k += 1
                        here.add(k)
                        ended = k
        reached.append(here)
        if not here:
            return f"needs, in this order, '{rule[:70]}'"
    return "" if count in reached[-1] else "has text outside its fields"


def compare(template: str, text: str) -> list[str]:
    """What is wrong with a document, compared with its template."""
    name, version = STATES.findall(template)[0]
    stated = STATES.findall(text)
    if len(stated) != 1 or stated[0][0] != name:
        return [f"needs exactly one line 'Template: {name} v{version}'"]
    if stated[0][1] != version:
        return [f"follows template v{stated[0][1]}, and the current one is v{version}"]
    errs = []
    if name.startswith("AGENTS/") and re.search(r"(?im)^model:.*\binherit", text):
        errs.append("has 'model: inherit'; the lead names the model when it starts the agent")
    if FIELD.search(text) or "[FILL" in text or re.search(r"^\s*> Instruction:", text, re.M):
        errs.append("still has a template field or instruction")
    want, have = sections(template), sections(HEADER.sub(lambda m: RUNTIME.sub("", m[0]), text) if name.startswith("AGENTS/") else text)
    heads = [h for h, _ in want]
    found = [h for h, _ in have if h in heads]
    missing = [h for h in heads if h not in found]
    if missing:
        errs.append("has no section " + ", ".join(f"'{h}'" for h in missing))
    elif found != heads:
        errs.append("has its template sections twice or in another order")
    own = [h for h, _ in have if h not in heads]
    if f"{name}.md" == DEVIL and re.search(r"(?m)^ {0,3}#{4,} ", re.sub(r"^(```|~~~).*?^\1[^\n]*$", "", text, flags=re.M | re.S)):
        errs.append("has a heading below level three; this file has only the template's sections")
    if f"{name}.md" == DEVIL and own:  # this role is the same everywhere, so nothing may narrow it
        errs.append(f"adds the section '{own[0]}'; this file has only the template's sections")
    body = dict(reversed(have))
    for head, lines in want:
        rules = [l for l in lines if not l.startswith("> Instruction:")]
        if head in body and (rules or body[head]):
            where = f"'{head}'" if head else "the part above the first section"
            if wrong := differs(rules, body[head]):
                errs.append(f"{where} {wrong}")
    return errs


def versions_of_others(text: str, own: str, ids: list[str]) -> list[str]:
    """Places that name another playbook with a version, such as 'Coding v6.10'."""
    found = []
    for pid in sorted({*NAMES, *ids}):
        names = f"{re.escape(pid)}|{NAMES.get(pid, re.escape(pid))}"
        if own == pid or own.startswith(pid + "-"):
            continue
        loose = "?" if pid in ("coding", "gtm") else ""  # these two are often written without the v
        found += [squash(m.group(0)) for m in re.finditer(
            rf"(?i)(?<![\w-])(?:{names})(?: playbook)?[-\s,(*`:@]+(?:version |v|playbook ){loose}\d+\.\d+[\w.-]*", text)]
    return found


def check_links(base: Path, files: list[str], doc: str = "START_HERE.md") -> list[str]:
    """Every relative link has a target. In START_HERE.md, every file of the package that is named is a link."""
    text = re.sub(r"^(```|~~~).*?^\1[^\n]*$", "", (base / doc).read_text(encoding="utf-8"), flags=re.M | re.S)
    place = r"(<[^>\n]*>|[^)\s]+)"
    inline = rf"\[([^\]]*)\]\(\s*{place}(?:\s+[^)]*)?\)"
    defined = rf"(?m)^ {{0,3}}\[([^\]]+)\]:\s*{place}.*$"
    places = {k.lower(): v for k, v in re.findall(defined, text)}
    targets = [v for _, v in re.findall(inline, text)] + list(places.values())
    errs = []
    for target in (v[1:-1] if v.startswith("<") else v for v in targets):
        path = unquote(target.split("#")[0])
        if path and not re.match(r"[a-z][a-z0-9+.-]*:", target) and not (base / path).exists():
            errs.append(f"links to {target}, which is not there")
    if doc != "START_HERE.md":
        return errs
    rest = re.sub(inline, " ", re.sub(defined, "", text))
    rest = re.sub(r"\[([^\]]+)\](?:\[([^\]]*)\])?", lambda m: " " if (m[2] or m[1]).lower() in places else m[0], rest)
    rest = re.sub(r"`[^`\n]*\s[^`\n]*`", " ", rest)  # a command in code marks is not a reference
    for name in sorted({n for f in files for n in (f, f.rsplit("/", 1)[-1])}):
        if re.search(rf"(?<![\w/.-]){re.escape(name)}(?![\w/-])", rest):
            errs.append(f"names {name} without a link")
    return errs


CITED = re.compile(r"(?i)\brules?\s+((?:\d+(?:\s*(?:,|and|or|to|&|through)\s*)?)+)")


def check_rules(base: Path, files: list[str]) -> list[str]:
    """Each core rule has its number in bold at the start of a bullet; every number that a page cites is one of them."""
    if "CORE_RULES.md" not in files:
        return []
    text = (base / "CORE_RULES.md").read_text(encoding="utf-8")
    errs = [f"CORE_RULES.md: '{l[:30]}' is an auto-numbered list item; write '- **{l.split('.')[0]}.** text'"
            for l in text.splitlines() if re.match(r"\d+\. ", l)]
    errs += [f"CORE_RULES.md: '{l.strip()[:30]}' is a bullet without a bold number; write '- **N.** text'"
             for l in text.splitlines() if re.match(r" {0,3}[-*+] ", l) and not re.match(r"- \*\*\d+\.\*\* ", l)]
    ids = re.findall(r"(?m)^- \*\*(\d+)\.\*\* ", text)
    errs += [f"CORE_RULES.md: rule {n} is there twice" for n in sorted({i for i in ids if ids.count(i) > 1}, key=int)]
    known = set(ids)
    if not known:
        errs.append("CORE_RULES.md: no rule starts with its number in bold, as '- **1.** text'")
    for name in files:
        if name.endswith(".md") and name.rsplit("/", 1)[-1] != "CHANGELOG.md":
            page = re.sub(r"^(```|~~~).*?^\1[^\n]*$", "", (base / name).read_text(encoding="utf-8"), flags=re.M | re.S)
            for m in CITED.finditer(page):
                errs += [f"{name}: cites rule {n}, which CORE_RULES.md does not have" for n in re.findall(r"\d+", m.group(1)) if n not in known]
    return errs


def slug(heading: str) -> str:
    """The anchor GitHub gives a heading."""
    text = re.sub(r"[`*_~]", "", re.sub(r"\[([^\]]*)\]\([^)]*\)", r"\1", heading)).strip().lower()
    return re.sub(r"[^\w\- ]", "", text).replace(" ", "-")


def anchors(text: str) -> set[str]:
    found: dict[str, int] = {}
    out = set()
    for h in re.findall(r"(?m)^#{1,6}[ \t]+(.+?)[ \t#]*$", re.sub(r"^(```|~~~).*?^\1[^\n]*$", "", text, flags=re.M | re.S)):
        base = slug(h)
        n = found.get(base, 0)
        found[base] = n + 1
        out.add(base if n == 0 else f"{base}-{n}")
    return out


def check_anchors(base: Path, files: list[str]) -> list[str]:
    """A link to a section of a page of this package reaches a heading that is there."""
    errs = []
    for name in files:
        if not name.endswith(".md"):
            continue
        text = re.sub(r"^(```|~~~).*?^\1[^\n]*$", "", (base / name).read_text(encoding="utf-8"), flags=re.M | re.S)
        for target in re.findall(r"\]\(\s*<?([^)\s>]+)", text) + [a or b for a, b in re.findall(r"(?m)^ {0,3}\[[^\]]+\]:\s*(?:<([^>\n]*)>|(\S+))", text)]:
            path, _, frag = target.partition("#")
            if not frag or re.match(r"[a-z][a-z0-9+.-]*:", target):
                continue
            dest = (Path(name).parent / unquote(path)).as_posix() if path else name
            dest = Path(__import__("os").path.normpath(dest)).as_posix()
            if dest.endswith(".md") and (base / dest).is_file() and unquote(frag).lower() not in anchors((base / dest).read_text(encoding="utf-8")):
                errs.append(f"{name}: links to {target}, but {dest} has no such section")
    return errs


def check_cells(doc: str, text: str) -> list[str]:
    """In the tables of LINKED, a recipe or form is a link, several with commas between them, or the stated absence."""
    columns, absent, stated = LINKED[doc]
    link = r"\[[^\]]+\]\((?:<[^>\n]+>|[^)\s]+)\)"
    errs, at, lines = [], {}, [l.strip() for l in text.splitlines()]
    for n, line in enumerate(lines):
        cells = [c.strip() for c in line.strip("|").split("|")]
        if not line.startswith("|"):
            at = {}
        elif RULER.fullmatch(line):
            continue
        elif RULER.fullmatch((lines + [""])[n + 1]):  # only the row above the ruler is a header
            at = {i: c for i, c in enumerate(cells) if c in columns}
        else:
            errs += [f"needs a link or '{absent}' in column '{name}', not '{cell}'" for i, name in at.items()
                     for cell in ["".join(cells[i:i + 1])] if not re.fullmatch(rf"{link}(?:, {link})*|{stated}", cell, re.I)]
    return errs


def check_playbook(base: Path, pid: str, templates: dict[str, str], ids: list[str]) -> list[str]:
    files = sorted(p.relative_to(base).as_posix() for p in base.rglob("*") if p.is_file())
    agents = [f for f in files if re.fullmatch(r"AGENTS/[^/]+\.md", f) and f.split("/")[1] not in NOT_AGENTS]
    pairs = [(t, t) for t in templates if t != AGENT] + [(f, DEVIL if "advocate" in f.lower() else AGENT) for f in agents if f != DEVIL]
    errs = [] if any(t == AGENT for _, t in pairs) else ["AGENTS/ has no agent role file"]
    for name, template in pairs:
        if name not in files:
            errs.append(f"{name} is missing")
            continue
        errs += [f"{name}: {e}" for e in compare(templates[template], (base / name).read_text(encoding="utf-8"))]
    for name in files:
        if name.endswith(".md") and name.rsplit("/", 1)[-1] not in NO_VERSION_RULE:
            errs += [f"{name}: names another playbook with a version, '{v}'"
                     for v in versions_of_others((base / name).read_text(encoding="utf-8"), pid, ids)]
    for doc in ("START_HERE.md", "ROUTES.md", "COOKBOOK.md"):
        if doc in files:
            errs += [f"{doc}: {e}" for e in check_links(base, files, doc)]
        if doc in files and doc in LINKED:
            errs += [f"{doc}: {e}" for e in check_cells(doc, (base / doc).read_text(encoding="utf-8"))]
    errs += check_rules(base, files) + check_anchors(base, files)
    if any(f.lower().startswith("templates/") for f in files):
        errs.append("has a templates/ folder; fill-in records live in FORMS/")
    return errs


def read_templates(root: Path) -> dict[str, str]:
    """Path inside a playbook -> template text. README.md at the top is the guide, not a template."""
    home = root / HOME
    found = {p.relative_to(home).as_posix(): p.read_text(encoding="utf-8") for p in sorted(home.rglob("*.md"))}
    found.pop("README.md", None)
    if set(found) != set(REQUIRED):
        raise ValueError(f"{HOME} and the list of required templates differ: {', '.join(sorted(set(found) ^ set(REQUIRED)))}")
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
    changed = git("diff", "--name-only", base, "--", HOME).splitlines()
    before = json.loads(git("show", f"{base}:{WAITING}")) if WAITING in old else []
    errs = [f"{WAITING}: {n} was added; names can only be removed" for n in waiting if n not in before]
    errs += [f"{f} was removed; every playbook needs it" for f in old
             if f.endswith(".md") and f != f"{HOME}/README.md" and f[len(HOME) + 1:] not in templates]
    for name, text in templates.items():
        if f"{HOME}/{name}" not in old or f"{HOME}/{name}" not in changed:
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
        found = check_playbook(root / path, pid, templates, list(books.values()))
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
