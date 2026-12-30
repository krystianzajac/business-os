"""Test helper: in a temporary copy, turn released department playbooks back into candidates.

The release checks must keep refusing a candidate that is packaged or versioned wrongly, also after the real ones are
released. It also drops the hand-out records of candidates: the copy has no tags, and what a record needs is tested on an invented repository.
The repository itself is never written."""
import hashlib
import json
import re
from pathlib import Path

RC = "1.0.0-rc.1"


def departments(registry):
    root = Path(__file__).resolve().parent.parent  # a playbook that pins the released contract says so in its COMMON_PIN.md
    return [p for p in registry if p["type"] == "playbook" and p["status"] != "candidate"
            and (p.get("common_contract") or (root / p["path"] / "COMMON_PIN.md").is_file())]


def as_candidate(root: Path) -> None:
    reg, rel = (json.loads((root / n).read_text(encoding="utf-8")) for n in ("packages.json", "releases.json"))
    ids = set()
    for p in departments(reg["packages"]):
        if p["status"] == "candidate":
            continue
        ids.add(p["id"])
        base, manifest = root / p["path"], root / p["path"] / p["manifest"]
        for f in (x for x in base.rglob("*") if x.is_file() and x != manifest):
            text = f.read_text(encoding="utf-8")
            new = re.sub(rf"(?<![0-9.]){re.escape(p['version'])}(?![0-9]|\.[0-9]|-rc)", RC, text)
            if f.name == "START_HERE.md":
                for old in (f"**Release {RC}, tag", f"**Version {RC}, release tag", f"**Candidate {RC}: open for field testing, not released."):
                    new = new.replace(old, "**Candidate: not released, proposed tag", 1)
            if f.name == "NOTICE.md":
                new = new.replace("Release: tag", "Candidate: not released, proposed tag", 1)
                new = new.replace("This is a candidate, open for field testing: not released, not certified.", "Candidate: not released, proposed tag", 1)
            if f.name in ("START_HERE.md", "NOTICE.md") and "Candidate: not released" not in new:
                raise AssertionError(f"{p['id']}: {f.name} has no release line to turn back")
            if new != text:
                f.write_text(new, encoding="utf-8")
        files = sorted(x.relative_to(base).as_posix() for x in base.rglob("*") if x.is_file() and x != manifest)
        manifest.write_text("".join(f"{hashlib.sha256((base / f).read_bytes()).hexdigest()}  {f}\n" for f in files), encoding="utf-8")
        p.update(version=RC, status="candidate", manifest_sha256=hashlib.sha256(manifest.read_bytes()).hexdigest())
    rel["packages"] = [p for p in rel["packages"] if p["id"] not in ids]
    for p in rel["packages"]:
        p.pop("candidate_release", None)       # the copy is not a Git checkout and has no tags: a record of the live state is not the fixture's business
    for name, data in (("packages.json", reg), ("releases.json", rel)):
        (root / name).write_text(json.dumps(data, indent=2) + "\n", encoding="utf-8")
