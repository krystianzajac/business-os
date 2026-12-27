"""A small invented repository with one invented playbook, for tests that must not depend on the live registry.

make_repo(dest) builds it as a Git repository, with the real scripts/ folder copied in, one package "sample" at a
candidate version that has never been handed out, and the registries and licence files the release tooling reads.
Nothing here is read from the live releases.json or packages.json."""
import hashlib
import json
import os
import shutil
import subprocess
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
GIT_ENV = {"GIT_CONFIG_NOSYSTEM": "1", "GIT_CONFIG_GLOBAL": os.devnull, "GIT_AUTHOR_NAME": "t", "GIT_AUTHOR_EMAIL": "t@example.invalid",
           "GIT_COMMITTER_NAME": "t", "GIT_COMMITTER_EMAIL": "t@example.invalid", "GIT_TERMINAL_PROMPT": "0"}
ENV = {"PATH": "/usr/bin:/bin", **GIT_ENV}
PID = "sample"
LAST = {"version": "1.1.1", "tag": "sample-v1.1.1", "release_date": "2026-12-15", "release_url": "https://github.com/krystianzajac/business-os/releases/tag/sample-v1.1.1",
        "asset": {"name": "Sample-playbook-v1.1.1.zip", "sha256": "b" * 64}}
REPOSITORY = "https://github.com/krystianzajac/business-os"


# Seen rarely on a busy macOS machine while a fixture is built, never on what a test examines, and the cause is not known. Only this message is tried again, and each time is reported.
TEMP_FILE_ERROR = "unable to create temporary file: Invalid argument"


def git(root: Path, *args: str, check: bool = True) -> str:
    for attempt in range(3):
        r = subprocess.run(["git", "-C", str(root), *args], capture_output=True, text=True, env=ENV)
        if r.returncode == 0 or TEMP_FILE_ERROR not in r.stderr:
            break
        print(f"NOTE: git {args[0]} could not create a temporary file while a fixture was built; attempt {attempt + 1} of 3", file=sys.stderr)
    if check and r.returncode != 0:
        raise AssertionError(f"git {' '.join(args)}: {r.stderr}")
    return r.stdout.strip()


def sha(path: Path) -> str:
    return hashlib.sha256(path.read_bytes()).hexdigest()


def write_package(root: Path, version: str) -> None:
    base = root / "playbooks" / PID
    base.mkdir(parents=True, exist_ok=True)
    (base / "START_HERE.md").write_text(f"# Sample playbook v{version} - start here\n\nAn invented package for tests.\n", encoding="utf-8")
    (base / "NOTICE.md").write_text(f"Sample playbook v{version}, from AI Business OS, created by nobody. Invented for tests.\n", encoding="utf-8")
    (base / "CHANGELOG.md").write_text(f"# Changelog\n\n## Changes\n\nVersion v{version}, an invented change.\n", encoding="utf-8")
    (base / "KNOWN_LIMITS.md").write_text("# Known limits\n\nInvented.\n", encoding="utf-8")
    files = sorted(p.name for p in base.iterdir() if p.name != "MANIFEST.sha256")
    (base / "MANIFEST.sha256").write_text("".join(f"{sha(base / n)}  {n}\n" for n in files), encoding="utf-8")


def write_registries(root: Path, version: str, recipes=(), **entry) -> None:
    base = root / "playbooks" / PID
    manifest = sha(base / "MANIFEST.sha256")
    live = json.loads((ROOT / "releases.json").read_text(encoding="utf-8"))
    rel = {"schema_version": 1, "note": "invented", "repository": REPOSITORY, "core": dict(live["core"], copies=[]),
           "packages": [{"id": PID, "name": "Sample playbook", "version": version, "path": f"playbooks/{PID}", "manifest": "MANIFEST.sha256", "manifest_sha256": manifest,
                         "file_count": len(list(base.iterdir())), "status": "release prepared", "published": False, "tag": f"{PID}-v{version}",
                         "archive_root": f"Sample playbook v{version}", "offline_tests": [], "last_published": LAST, **entry}]}
    core = next(p for p in json.loads((ROOT / "packages.json").read_text(encoding="utf-8"))["packages"] if p["id"] == "core-v0.1")
    reg = {"packages": [core,
                        {"id": PID, "type": "playbook", "version": version, "status": "release prepared", "repo": "business-os", "path": f"playbooks/{PID}", "entry": "START_HERE.md",
                         "manifest": "MANIFEST.sha256", "manifest_sha256": manifest, "requires": [], "recipes": list(recipes)}]}
    (root / "releases.json").write_text(json.dumps(rel, indent=2), encoding="utf-8")
    (root / "packages.json").write_text(json.dumps(reg, indent=2), encoding="utf-8")


def make_repo(dest: Path, version: str = "1.2.0-rc.1", recipes=()) -> Path:
    dest.mkdir(parents=True)
    shutil.copytree(ROOT / "scripts", dest / "scripts", ignore=shutil.ignore_patterns("__pycache__"))
    for name in ("LICENSE", "LICENSING.md", "DISCLAIMER.md"):
        shutil.copy2(ROOT / name, dest / name)
    shutil.copytree(ROOT / "LICENSES", dest / "LICENSES")
    for folder in ("core", "recipes"):      # the released, stable parts the validator pins: copied, never edited
        shutil.copytree(ROOT / folder, dest / folder, ignore=shutil.ignore_patterns("__pycache__"))
    (dest / "README.md").write_text("# Invented repository\n", encoding="utf-8")
    (dest / ".gitignore").write_text("dist/\n", encoding="utf-8")
    write_package(dest, version)
    for r in recipes:                                  # invented recipes: only the version checks read them
        (dest / "recipes" / r).mkdir()
        (dest / "recipes" / r / "RECIPE.md").write_text(f"# {r}\n\nInvented.\n", encoding="utf-8")
    write_registries(dest, version, recipes)
    git(dest, "init", "-q", "-b", "main")
    git(dest, "add", "-A")
    git(dest, "commit", "-q", "-m", "invented")
    git(dest, "tag", LAST["tag"])                      # the last release: a full clone holds it
    return dest
