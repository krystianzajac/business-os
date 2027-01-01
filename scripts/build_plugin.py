#!/usr/bin/env python3
"""Build one playbook's plugin from its folder in this repository, or check that the committed plugin is up to date.
(A release candidate, X.Y.Z-rc.N, and a version named in `no_plugin_for` of plugins/skills.json get no plugin: the last release's plugin
stays as its tag holds it.)

    python3 -I -B scripts/build_plugin.py ID        write plugins/ID-MAJOR and its entry in the catalogue
    python3 -I -B scripts/build_plugin.py --check   change nothing; exit 1 if a committed plugin is not what it should be

plugins/skills.json says which pages each skill opens. The playbook, the recipes it includes and the licence files go in
unchanged; a skill holds no rules of its own. The major version is part of the plugin's name, so no update can cross it.
A version with a release tag, current or older, stays exactly as that tag holds it; only one without a tag is built.
"""
import argparse
import hashlib
import json
import re
import shutil
import subprocess
import sys
import tempfile
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
import package_release  # noqa: E402  (sibling modules, standard library only)
import validate  # noqa: E402

ROOT = Path(__file__).resolve().parent.parent
INDEX = ".claude-plugin/marketplace.json"           # Claude Code and Codex both read it, but Codex prefers .agents/plugins/marketplace.json
DRAFT = "prepare and show, and stop before any effect"
TEAM_DRAFT = "follow its first step, which says what stops and what goes on"   # recipes that carry validate.TEAM_FIRST_STEP


class Stop(Exception):
    pass


def load(root, name):
    return json.loads((root / name).read_text(encoding="utf-8"))


def text(value):
    return (value if isinstance(value, str) else json.dumps(value, indent=2, ensure_ascii=False) + "\n").encode("utf-8")


def major(pkg):
    return "%s-%s" % (pkg["id"], pkg["version"].split(".")[0])


def number(version):
    return [int(n) for n in re.findall(r"\d+", version)]


def playbook_files(root, pkg, reg):
    """What an adopter gets in the release ZIP, by path: {path: (bytes, executable)}. The release script's own checks run first."""
    recipes, wrong = package_release.package_recipes(root, pkg, reg)
    errs = validate.check_package(root, pkg) + wrong
    if errs:
        raise Stop("; ".join(errs))
    base = root / pkg["path"]
    files = {p.relative_to(base).as_posix(): (p.read_bytes(), bool(p.stat().st_mode & 0o111)) for p in sorted(base.rglob("*")) if p.is_file()}
    added = package_release.release_files(root, pkg, site(root), "", reg.get("common_contract"), recipes)
    del added["SOURCE.txt"]                         # it names a commit, and the plugin is part of that commit; see README.md
    clash = sorted(set(files) & set(added))
    if clash:
        raise Stop("the playbook already holds %s" % ", ".join(clash))
    files.update({n: (data, False) for n, data in added.items()})
    return files


def site(root):
    return load(root, "releases.json")["repository"]


def draft_only(files, page):
    return page.startswith("RECIPES/") and re.search(r"(?m)^\| Status \| `?draft-only`? \|$", files[page][0].decode("utf-8")) is not None


def by_first_step(files, pages):
    """The draft-only pages in two lists: those that stop before any effect, and those with the teamwork first step."""
    team = [p for p in pages if validate.TEAM_FIRST_STEP in files[p][0].decode("utf-8")]
    return [p for p in pages if p not in team], team


def names(pages):
    return ", ".join("`%s`" % p for p in pages)


def skill(s, title, files):
    if set(s) != {"name", "description", "read"} or not re.fullmatch(r"[a-z0-9-]{1,64}", s["name"]):
        raise Stop("%s: a skill has a name, a description and the pages to read, and nothing else" % s.get("name"))
    lines, drafts = [], []
    for page, when, heading in ((r + ["", ""])[:3] for r in s["read"]):
        body = files.get(page, (b"", False))[0].decode("utf-8")
        if not body or (heading and "\n## %s\n" % heading not in body):
            raise Stop("%s: %s %s is not in this playbook" % (s["name"], page, heading))
        lines.append("%d. `%s`%s%s" % (len(lines) + 1, page, ', section "%s"' % heading if heading else "", ", " + when if when else ""))
        if draft_only(files, page):
            drafts.append(page)
    stop = "".join("""
**Draft-only:** %s. Keep that stop: %s. Only the check that the recipe contract describes ends it, and an agent never changes that status to go on.
""" % (names(pages), words) for pages, words in zip(by_first_step(files, drafts), (DRAFT, TEAM_DRAFT)) if pages)
    return """---
name: %s
description: %s
---

Open these pages of the %s, in this order, and follow them:

%s
%s
They are in `../../playbook/`, counted from the folder of this file. Open them with your file-reading tool, not with a shell command. Open another page when one of them sends you there. If a page is missing, say so and stop; do not work from memory.

This file adds no rules and grants no access. What you may do comes from the project's owner.
""" % (s["name"], json.dumps(s["description"], ensure_ascii=False), title, "\n".join(lines), stop)


def plugin(root, pkg, about, reg):
    """Every file of the plugin, by path from the repository root, and its entry in the catalogue."""
    playbook, name = playbook_files(root, pkg, reg), major(pkg)
    title, home = "%s %s" % (about["title"], pkg["version"]), site(root)
    tested = about.get("tested")                    # each playbook's own results; one never borrows another's
    if not isinstance(tested, list) or not tested or not all(isinstance(line, str) and line.strip() for line in tested):
        raise Stop("plugins/skills.json: %s does not say what has been tested" % pkg["id"])
    opened = {r[0] for s in about["skills"] for r in s["read"]}
    missing = sorted(r for r in reg.get("recipes", []) if "RECIPES/%s/RECIPE.md" % r not in opened)
    if missing:
        raise Stop("no skill opens the recipe %s" % ", ".join(missing))
    if len({s["name"] for s in about["skills"]}) != len(about["skills"]):
        raise Stop("two skills have the same name")
    files = {"playbook/" + n: v for n, v in playbook.items()}
    for s in about["skills"]:
        files["skills/%s/SKILL.md" % s["name"]] = (text(skill(s, title, playbook)), False)
    files[".claude-plugin/plugin.json"] = (text({
        "name": name, "version": pkg["version"], "description": about["description"], "author": {"name": "AI Business OS", "url": home},
        "homepage": home, "repository": home, "license": "CC-BY-SA-4.0" + (" AND Apache-2.0" if "LICENSES/Apache-2.0.txt" in playbook else "")}), False)
    slug = "/".join(home.rstrip("/").split("/")[-2:])
    drafts = sorted({p for p in opened if draft_only(playbook, p)})
    files["README.md"] = (text("""# %s

Made by `scripts/build_plugin.py` from `%s` in %s, for the release tag `%s-v%s`. Do not edit it here.

Licences: `playbook/LICENSING.md`. In a page of the playbook, a link to `../../recipes/` means `playbook/RECIPES/` here. Links to other files that are not in this folder open in the repository.
%s
For an agent without plugins, copy this whole folder into your project and add this line to the file your agent reads first, usually `AGENTS.md`:

> When a task matches one of the skills in `%s/skills/`, read that `SKILL.md` before you start.

To update, replace the whole folder. Copying it grants no access and changes no settings.

## Install

- Claude Code: `/plugin install %s --marketplace %s`
- Codex: `codex plugin marketplace add %s`, then `codex plugin add %s@business-os`

The first time a skill opens a page of the plugin, Claude Code asks you to allow reading the plugin's folder. Allow it, or the skill cannot read the playbook.

To stay on this exact version, add `#%s-v%s` to the marketplace name in Claude Code, or `--ref %s-v%s` in Codex.

## What has been tested

The skills are plain text with a name and a description, so they are not tied to one agent. An agent that is not named here as tested is not tested.

%s

## Guards

This plugin installs no guard, hook or setting. A guard that the playbook describes protects only the agent in which you set it up and saw it refuse. One set up in Claude Code does not protect another agent.
""" % (title, pkg["path"], home, pkg["id"], pkg["version"],
       "".join("\nThese recipes are draft-only: %s. An agent that follows one will %s.\n" % (names(pages), words)
               for pages, words in zip(by_first_step(playbook, drafts), (DRAFT, TEAM_DRAFT)) if pages), name,
       name, slug, slug, name, pkg["id"], pkg["version"], pkg["id"], pkg["version"], "\n".join("- " + line for line in tested))), False)
    entry = {"name": name, "source": "./plugins/" + name, "description": about["description"], "category": "playbook"}
    return {"plugins/%s/%s" % (name, n): v for n, v in files.items()}, entry


def on_disk(root, folder):
    return {p.relative_to(root).as_posix(): (p.read_bytes(), bool(p.stat().st_mode & 0o111))
            for p in (root / folder).rglob("*") if p.is_file() and not p.is_symlink()}


def git(root, *args):
    r = subprocess.run(["git", "-C", str(root), *args], capture_output=True)
    if r.returncode:
        raise Stop("git %s failed: %s" % (args[0], r.stderr.decode("utf-8", "replace").strip()))
    return r.stdout


def versions(root, name):
    """The release tags of this plugin's major version, oldest first."""
    playbook, _, big = name.rpartition("-")
    found = re.findall(r"(?m)^%s-v(%s\.\d+\.\d+)$" % (re.escape(playbook), big), git(root, "tag", "--list", playbook + "-v*").decode())
    return sorted(found, key=number)


def tagged(root, pkg):
    """Whether this version has its release tag. The published flag alone never decides: it is set later, and by hand."""
    have = versions(root, major(pkg))
    if have and number(have[-1]) > number(pkg["version"]):
        raise Stop("%s %s is older than the released %s" % (pkg["id"], pkg["version"], have[-1]))
    if pkg.get("published") is True and pkg["version"] not in have:
        raise Stop("plugins/%s: %s is marked as published, but no release tag holds this version" % (major(pkg), pkg["version"]))
    return pkg["version"] in have


def latest_release(root, playbook):
    """The plugin of the newest release tag of a playbook (ID-vX.Y.Z, no -rc) that holds one, or None when none does."""
    tags = re.findall(r"(?m)^%s-v(\d+\.\d+\.\d+)$" % re.escape(playbook), git(root, "tag", "--list", playbook + "-v*").decode())
    for latest in sorted(tags, key=number, reverse=True):       # a release may have no plugin: then the one before it is still expected
        name = "%s-%s" % (playbook, latest.split(".")[0])
        if git(root, "ls-tree", "-r", "--name-only", "refs/tags/%s-v%s" % (playbook, latest), "--", "plugins/" + name).strip():
            return name
    return None                                     # releases from before plugins existed hold none, and none is expected


def published(root, name):
    """A plugin as the last release tag of its major version holds it: its files, and its catalogue entry."""
    have = versions(root, name)
    if not have:
        raise Stop("plugins/%s: no release tag holds this version" % name)
    tag = "refs/tags/%s-v%s" % (name.rpartition("-")[0], have[-1])
    files = {}
    for row in git(root, "ls-tree", "-r", "-z", tag, "--", "plugins/" + name).decode("utf-8").split("\0")[:-1]:
        mode, _, rest = row.split(" ", 2)
        blob, path = rest.split("\t", 1)
        files[path] = (git(root, "cat-file", "blob", blob), mode == "100755")
    if not files:
        raise Stop("plugins/%s: the tag %s does not hold it" % (name, tag))
    return files, next((e for e in json.loads(git(root, "show", "%s:%s" % (tag, INDEX)))["plugins"] if e["name"] == name), None)


def package(root, name):
    pkg = next((p for p in load(root, "releases.json")["packages"] if p["id"] == name), None)
    about = load(root, "plugins/skills.json").get(name)
    reg = next((p for p in load(root, "packages.json")["packages"] if p["id"] == name), None)
    if not pkg or not about or not reg:
        raise Stop("%s needs an entry in releases.json, packages.json and plugins/skills.json" % name)
    return pkg, about, reg


def catalogue(root, plugins):
    return {"name": "business-os", "owner": {"name": "AI Business OS", "url": site(root)}, "description": "Business OS playbooks, one plugin each.",
            "plugins": sorted(plugins, key=lambda e: e["name"])}


def listed(root):
    return load(root, INDEX)["plugins"] if (root / INDEX).exists() else []


def check(root):
    """Every file under plugins/ and .claude-plugin/ that is not what this commit builds or what a release tag holds."""
    links = ["%s is a link" % p.relative_to(root).as_posix() for top in ("plugins", ".claude-plugin")
             for p in [root / top, *sorted((root / top).rglob("*"))] if p.is_symlink()]
    others = [n for n in (p.relative_to(root).as_posix() for p in sorted(root.rglob("*")) if p.name.lower() == "marketplace.json")
              if n != INDEX and not n.startswith(".git/")]
    if links or others:
        return links + ["%s is a second catalogue" % n for n in others]
    want, entries = {}, []
    if listed(root) or load(root, "plugins/skills.json"):           # a submodule is an empty folder here, and files for an installer
        modules = [r.split("\t", 1)[1] for r in git(root, "ls-files", "-s", "-z").decode("utf-8").split("\0") if r.startswith("160000 ")]
        if modules:
            return ["%s is a submodule" % m for m in modules]
    for name in load(root, "plugins/skills.json"):
        pkg, about, reg = package(root, name)
        if candidate(pkg) or pkg["version"] in about.get("no_plugin_for", []):   # no plugin is built for these: the last release's stays as its tag holds it
            continue
        files, entry = published(root, major(pkg)) if tagged(root, pkg) else plugin(root, pkg, about, reg)
        if not entry:
            raise Stop("%s is not in the catalogue of its release tag" % major(pkg))
        want.update(files)
        entries.append(entry)
    current = {e["name"] for e in entries}
    expected = {latest_release(root, name) for name in load(root, "plugins/skills.json")} - {None}     # from the tags: a folder and its entry removed together are still expected
    for name in sorted({p.name for p in (root / "plugins").iterdir() if p.is_dir()} | {e["name"] for e in listed(root)} | expected):
        if name not in current:
            files, entry = published(root, name)
            want.update(files)
            entries += [entry] if entry else []
    if entries:
        want[INDEX] = (text(catalogue(root, entries)), False)
    have = {**on_disk(root, "plugins"), **on_disk(root, ".claude-plugin")}
    have.pop("plugins/skills.json")
    return ["%s %s" % (n, "is missing" if n not in have else "should not be there" if n not in want else "differs from what it should be")
            for n in sorted(set(want) | set(have)) if want.get(n) != have.get(n)]


def candidate(pkg):
    """A release candidate (X.Y.Z-rc.N) is open for field testing. Installers of the plugin must not be offered it as an update."""
    return "-rc." in pkg["version"]


def build(root, name):
    pkg, about, reg = package(root, name)
    if candidate(pkg):
        raise Stop("%s %s is a release candidate; a plugin is built for a release, and the last release's plugin stays" % (name, pkg["version"]))
    if pkg["version"] in about.get("no_plugin_for", []):
        raise Stop("%s %s gets no plugin: plugins/skills.json says so" % (name, pkg["version"]))
    if tagged(root, pkg):
        raise Stop("%s %s is released; a change needs a new version" % (name, pkg["version"]))
    files, entry = plugin(root, pkg, about, reg)
    target = root / "plugins" / entry["name"]
    if target.exists():
        have = load(target, ".claude-plugin/plugin.json")["version"]
        if number(have) > number(pkg["version"]):
            raise Stop("the catalogue already has %s %s" % (entry["name"], have))
    with tempfile.TemporaryDirectory() as t:        # the old plugin goes only when the new one is complete
        for n, (data, executable) in files.items():
            p = Path(t) / n
            p.parent.mkdir(parents=True, exist_ok=True)
            p.write_bytes(data)
            p.chmod(0o755 if executable else 0o644)
        shutil.rmtree(target, ignore_errors=True)
        shutil.copytree(Path(t) / "plugins" / entry["name"], target)
    (root / INDEX).parent.mkdir(exist_ok=True)
    (root / INDEX).write_bytes(text(catalogue(root, [e for e in listed(root) if e["name"] != entry["name"]] + [entry])))
    return "%s %s: %d files, %d skills" % (entry["name"], pkg["version"], len(files), len(about["skills"]))


def main(argv=None):
    p = argparse.ArgumentParser(description=__doc__.split("\n")[0])
    what = p.add_mutually_exclusive_group(required=True)
    what.add_argument("id", nargs="?")
    what.add_argument("--check", action="store_true")
    p.add_argument("--root", type=Path, default=ROOT)
    a = p.parse_args(argv)
    try:
        if a.id:
            print(build(a.root.resolve(), a.id))
            return 0
        errs = check(a.root.resolve())
    except (Stop, OSError, ValueError, KeyError) as exc:
        print("build_plugin: %s" % (exc if isinstance(exc, Stop) else "%s: %s" % (type(exc).__name__, exc)), file=sys.stderr)
        return 2
    for e in errs:
        print("FAIL " + e)
    if not errs:
        print("PASS %d playbooks have an up-to-date plugin" % len(load(a.root.resolve(), "plugins/skills.json")))
    return 1 if errs else 0


if __name__ == "__main__":
    sys.exit(main())
