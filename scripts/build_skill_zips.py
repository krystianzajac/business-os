#!/usr/bin/env python3
"""Build the downloadable skills: one ZIP each, one folder with SKILL.md and NOTICE.md, the same bytes every time.

usage: python3 -I scripts/build_skill_zips.py OUTPUT_FOLDER

The ZIPs are attached to a GitHub release, tag skill-<name>-<version>; they are not kept in the repository. A changed
source needs a new version and checksum in SKILLS, and the new link in skills/README.md; a test fails until both are there.
"""
import hashlib, io, pathlib, sys, zipfile

ROOT = pathlib.Path(__file__).resolve().parents[1]
SKILLS = {"copywriting": {"source": "skills/copywriting", "version": "1.0.0", "sha256": "0530143332087989519013e3b39d9eab50aadb3fed251a5104005b323f13c2ef"}}


def build(name):
    out = io.BytesIO()
    with zipfile.ZipFile(out, "w", zipfile.ZIP_STORED) as z:
        for f in ("SKILL.md", "NOTICE.md"):
            info = zipfile.ZipInfo("%s/%s" % (name, f), (2026, 1, 1, 0, 0, 0))
            info.external_attr = 0o644 << 16
            info.create_system = 3
            z.writestr(info, (ROOT / SKILLS[name]["source"] / f).read_bytes())
    return out.getvalue()


def main(argv):
    if len(argv) != 1:
        sys.exit(__doc__)
    for name, s in SKILLS.items():
        data = build(name)
        if hashlib.sha256(data).hexdigest() != s["sha256"]:
            sys.exit("%s changed: give it a new version and checksum first" % name)
        (pathlib.Path(argv[0]) / (name + ".zip")).write_bytes(data)
        print("%s.zip for tag skill-%s-%s" % (name, name, s["version"]))


if __name__ == "__main__":
    main(sys.argv[1:])
