"""The second half of the controls for scripts/validate.py and scripts/package_release.py: packages, their ZIPs and their source.

A file of its own because the hosted run gives each file to one part, and one file with all controls took longer than a part may.
The fixtures and names are those of test_validate.py.

Run: python3 -I -m unittest discover -s tests -v   (from the repository root)
"""
from __future__ import annotations

import hashlib
import json
import os
import re
import shutil
import subprocess
import tempfile
import unittest
import zipfile
from pathlib import Path
from unittest import mock

import test_validate as base  # a module, not its classes: unittest would run imported test classes a second time
from test_validate import CODING_RECIPES, COMMIT, GTM_RECIPES, PINNED, ROOT, run, zip_of

import package_release  # noqa: E402  (test_validate put scripts/ on the path)
import validate  # noqa: E402


def candidate_version(root, pkg):
    """Whether releases.json pins this package as a candidate: the release build refuses it, only --dry-run builds it."""
    entry = next((p for p in json.loads((root / "releases.json").read_text(encoding="utf-8"))["packages"] if p["id"] == pkg), None)
    return bool(entry) and "-rc." in entry["version"]


class PackageControls(base.Fixture):
    def setUp(self):
        super().setUp()
        # The copy is not a git checkout; SourceControls proves the source check on a real one.
        patcher = mock.patch.object(package_release, "check_source", return_value=[])
        patcher.start(); self.addCleanup(patcher.stop)

    def package(self, pkg, *extra):
        out = self.tmp / "out"
        if not any(a.startswith("--commit") for a in extra):
            extra = ("--commit", COMMIT, *extra)
        if candidate_version(self.tmp, pkg) and "--expect-version" not in extra:
            extra = (*extra, "--dry-run")      # a candidate is built only in the candidate mode
        return run(package_release.main, [pkg, "--root", str(self.tmp), "--out", str(out), *extra]), out

    def test_each_package_builds_and_is_deterministic(self):
        apache = "LICENSES/Apache-2.0.txt"
        for pkg, root_name, zip_name, count, tag, software in (
            ("coding", *zip_of("coding")[:3], zip_of("coding")[3], True),
            ("gtm", *zip_of("gtm")[:3], zip_of("gtm")[3], True),
            ("design-kit", "Design_Kit_v1.0", "Design-Kit-v1.0.zip", 16, "design-kit-v1.0", False),
        ):
            with self.subTest(pkg=pkg):
                (code, out), outdir = self.package(pkg)
                self.assertEqual(code, 0, out)
                zpath = outdir / zip_name
                self.assertNotIn(" ", zip_name)
                first = hashlib.sha256(zpath.read_bytes()).hexdigest()
                with zipfile.ZipFile(zpath) as zf:
                    added = ["LICENSE", "LICENSING.md", "DISCLAIMER.md", "SOURCE.txt"] + ([apache] if software else [])
                    recipes = {"gtm": GTM_RECIPES, "coding": CODING_RECIPES}.get(pkg, set())
                    packed = {n.split("/")[2] for n in zf.namelist() if n.startswith(root_name + "/RECIPES/")}
                    self.assertEqual(packed, recipes, "exactly the named recipes")
                    self.assertEqual(bool(recipes), pkg in ("gtm", "coding"), "Design kit is rebuilt without recipes")
                    in_recipes = sum(1 for r in recipes for f in (self.tmp / "recipes" / r).rglob("*") if f.is_file())
                    self.assertEqual(len(zf.namelist()), count + len(added) + in_recipes)
                    self.assertTrue(all(n.startswith(root_name + "/") for n in zf.namelist()))
                    for rel in ("LICENSE", "LICENSING.md", "DISCLAIMER.md", apache):
                        if rel in added:
                            self.assertEqual(zf.read(f"{root_name}/{rel}"), (ROOT / rel).read_bytes(), rel)
                    self.assertEqual(f"{root_name}/{apache}" in zf.namelist(), software)
                    source = zf.read(f"{root_name}/SOURCE.txt").decode("utf-8")
                    for needle in ("Candidate: not released, no release tag." if "-rc." in tag else f"Release tag: {tag}", f"Commit: {COMMIT}", "Source repository: https://github.com/", "Attribution", "CC BY-SA 4.0"):
                        self.assertIn(needle, source)
                    self.assertEqual("Apache" in source, software)
                self.assertEqual((outdir / f"{zip_name}.sha256").read_text(), f"{first}  {zip_name}\n")
                self.assertFalse([p.name for p in outdir.iterdir() if " " in p.name])
                (code, out), _ = self.package(pkg)
                self.assertEqual(code, 0, out)
                self.assertEqual(hashlib.sha256(zpath.read_bytes()).hexdigest(), first)

    def test_commit_is_required_and_exact(self):
        with mock.patch.dict(os.environ, {}, clear=False):
            os.environ.pop("GITHUB_SHA", None)
            for extra in ((), ("--commit", COMMIT[:12]), ("--commit", COMMIT.upper()), ("--commit", "main")):
                code, out = run(package_release.main, ["gtm", "--root", str(self.tmp), "--out", str(self.tmp / "o"), *extra, "--dry-run"])
                self.assertEqual(code, 2, (extra, out))
                self.assertIn("--commit must be", out)
            os.environ["GITHUB_SHA"] = COMMIT
            code, out = run(package_release.main, ["gtm", "--root", str(self.tmp), "--out", str(self.tmp / "o"), "--dry-run"])
            self.assertEqual(code, 0, out)

    def test_another_commit_changes_only_source_txt(self):
        (code, out), outdir = self.package("design-kit")
        self.assertEqual(code, 0, out)
        z = outdir / "Design-Kit-v1.0.zip"
        with zipfile.ZipFile(z) as zf:
            a = {n: zf.read(n) for n in zf.namelist()}
        (code, out), _ = self.package("design-kit", "--commit", "f" * 40)
        self.assertEqual(code, 0, out)
        with zipfile.ZipFile(z) as zf:
            b = {n: zf.read(n) for n in zf.namelist()}
        self.assertEqual([n for n in a if a[n] != b[n]], ["Design_Kit_v1.0/SOURCE.txt"])

    def test_missing_licence_text_is_rejected(self):
        (self.tmp / "LICENSES/Apache-2.0.txt").unlink()
        (code, out), outdir = self.package("gtm")
        self.assertEqual(code, 1, out)
        self.assertIn("licence material", out)
        self.assertFalse((outdir / zip_of("gtm")[1]).exists())

    def test_missing_repository_is_rejected(self):
        inv = self.tmp / "releases.json"
        data = json.loads(inv.read_text())
        del data["repository"]
        inv.write_text(json.dumps(data))
        (code, out), _ = self.package("gtm")
        self.assertEqual(code, 2, out)
        self.assertIn("public repository address", out)

    def test_release_file_clash_is_refused(self):
        p = self.tmp / "design-kit/SOURCE.txt"
        p.write_text("x\n")
        (code, out), _ = self.package("design-kit")
        self.assertEqual(code, 1, out)

    def test_tag_version_mismatch_is_rejected(self):
        (code, out), _ = self.package("gtm", "--expect-version", "9.9.9")
        self.assertEqual(code, 1, out)
        self.assertIn(f"does not match pinned version {PINNED['gtm']['version']}", out)

    def _unpublish(self, pkg_id):
        inv = self.tmp / "releases.json"
        data = json.loads(inv.read_text())
        next(p for p in data["packages"] if p["id"] == pkg_id)["published"] = False
        inv.write_text(json.dumps(data))

    def test_unpublished_release_without_notice_is_refused(self):
        # A release not yet published must carry NOTICE.md; design-kit has none, so its build is refused.
        self._unpublish("design-kit")
        (code, out), outdir = self.package("design-kit")
        self.assertEqual(code, 1, out)
        self.assertIn("design-kit v1.0: NOTICE.md is missing from the package folder", out)
        self.assertFalse((outdir / "Design-Kit-v1.0.zip").exists())

    def test_unpublished_release_with_an_unlisted_notice_is_refused(self):
        self._unpublish("design-kit")
        (self.tmp / "design-kit/NOTICE.md").write_text("# Notice\n")
        (code, out), outdir = self.package("design-kit")
        self.assertEqual(code, 1, out)
        # The validator already refuses a file the manifest does not list, before the notice check runs.
        self.assertIn("design-kit v1.0: unlisted file NOTICE.md", out)
        self.assertFalse((outdir / "Design-Kit-v1.0.zip").exists())

    def test_unpublished_release_with_a_missing_manifest_fails_cleanly(self):
        # The validator's diagnostic is reported; the notice check never reads a missing manifest.
        self._unpublish("design-kit")
        (self.tmp / "design-kit/NOTICE.md").write_text("# Notice\n")
        (self.tmp / "design-kit/MANIFEST.sha256").unlink()
        (code, out), _ = self.package("design-kit")
        self.assertEqual(code, 1, out)
        self.assertIn("design-kit v1.0: manifest MANIFEST.sha256 is missing", out)
        self.assertNotIn("Traceback", out)

    def test_published_release_is_rebuilt_without_notice(self):
        self.assertFalse((self.tmp / "design-kit/NOTICE.md").exists())
        (code, out), _ = self.package("design-kit")
        self.assertEqual(code, 0, out)

    def test_old_and_new_tag_forms_both_match_the_pin(self):
        # core/VERSIONING.md: design-kit-v1.0 and design-kit-v1.0.0 name the same release; a different version still fails.
        for v in ("1.0", "1.0.0"):
            (code, out), _ = self.package("design-kit", "--expect-version", v)
            self.assertEqual(code, 0, (v, out))
        for v in ("1.0.1", "1.00", "1.0.0-rc.1"):
            (code, out), _ = self.package("design-kit", "--expect-version", v)
            self.assertEqual(code, 1, (v, out))

    def test_a_failed_build_leaves_no_zip_or_checksum_behind(self):
        # B32: a ZIP that fails its own re-check, and a .sha256 from an earlier run, are both removed.
        (code, out), outdir = self.package("gtm")
        self.assertEqual(code, 0, out)
        z = outdir / zip_of("gtm")[1]; s = outdir / (zip_of("gtm")[1] + ".sha256")
        self.assertTrue(z.exists() and s.exists())
        with mock.patch.object(package_release, "verify_zip", return_value=["simulated failure"]):
            (code, out), _ = self.package("gtm")
        self.assertEqual(code, 1, out)
        self.assertFalse(z.exists(), out); self.assertFalse(s.exists(), out)
        # An earlier failure (here a tampered tree) also leaves no stale output of the same asset.
        self.assertEqual(self.package("gtm")[0][0], 0)
        p = self.tmp / "playbooks/gtm/START_HERE.md"; p.write_bytes(p.read_bytes() + b" ")
        (code, out), _ = self.package("gtm")
        self.assertEqual(code, 1, out)
        self.assertFalse(z.exists(), out); self.assertFalse(s.exists(), out)

    def test_a_record_for_another_version_never_reaches_the_zip(self):
        # Build the real package with a stale record listed in its manifest
        # (pin and count updated, as a maintainer would) and inspect the outcome, not the source.
        cases = (("notes/REVIEW.md", "# Review\n\nThe reviewed version was v0.9.0.\n"),
                 ("EVIDENCE.md", "# Acceptance evidence for v0.9.0\n"),
                 ("notes/WHOLE_SYSTEM_REVIEW.md", "# Review of v1.3.0\n\nReviewed: coding 1.3.0\n\nBased on v1.1.\n"))
        for rel, body in cases:
            with self.subTest(rel=rel):
                base = self.tmp / "playbooks/gtm"; f = base / rel; f.parent.mkdir(parents=True, exist_ok=True)
                f.write_text(body, encoding="utf-8")
                man = base / "SHA256SUMS.txt"; keep_man = man.read_text(encoding="utf-8")
                rows = sorted(keep_man.splitlines() + [f"{hashlib.sha256(f.read_bytes()).hexdigest()}  {rel}"], key=lambda l: l.split("  ", 1)[1])
                man.write_text("\n".join(rows) + "\n", encoding="utf-8")
                inv = self.tmp / "releases.json"; keep_inv = inv.read_text(encoding="utf-8"); data = json.loads(keep_inv)
                pkg = next(p for p in data["packages"] if p["id"] == "gtm")
                pkg["manifest_sha256"] = hashlib.sha256(man.read_bytes()).hexdigest(); pkg["file_count"] += 1
                inv.write_text(json.dumps(data), encoding="utf-8")
                self.assertEqual(validate.check_package(self.tmp, pkg), [])  # the package itself is consistent
                (code, out), outdir = self.package("gtm")
                self.assertEqual(code, 1, out)
                self.assertIn(rel, out)
                self.assertFalse((outdir / zip_of("gtm")[1]).exists(), out)
                f.unlink(); man.write_text(keep_man, encoding="utf-8"); inv.write_text(keep_inv, encoding="utf-8")
        (code, out), _ = self.package("gtm")
        self.assertEqual(code, 0, out)

    def test_the_docstring_does_not_promise_identical_bytes_across_zlib_builds(self):
        # B31: the bytes are the same for the same commit, Python and zlib; the manifest proves content.
        doc = package_release.__doc__
        self.assertIn("zlib", doc)
        self.assertNotIn("always yields the same bytes", doc)

    def test_unknown_package_is_rejected(self):
        (code, out), _ = self.package("no-such-package")
        self.assertEqual(code, 2, out)

    def test_tampered_tree_is_not_packaged(self):
        p = self.tmp / "playbooks/gtm/START_HERE.md"
        p.write_bytes(p.read_bytes() + b" ")
        (code, out), outdir = self.package("gtm")
        self.assertEqual(code, 1, out)
        self.assertFalse((outdir / zip_of("gtm")[1]).exists())

    def test_tampered_zip_is_detected(self):
        (code, out), outdir = self.package("gtm")
        self.assertEqual(code, 0, out)
        good = outdir / zip_of("gtm")[1]
        bad = outdir / "bad.zip"
        pkg = next(p for p in validate_inventory(self.tmp) if p["id"] == "gtm")
        with zipfile.ZipFile(good) as src, zipfile.ZipFile(bad, "w") as dst:
            for info in src.infolist():
                data = src.read(info)
                if info.filename.endswith("/START_HERE.md"):
                    data += b" "
                dst.writestr(info, data)
        errs = package_release.verify_zip(bad, pkg, package_release.release_files(self.tmp, pkg, "https://example.com/r", COMMIT))
        self.assertTrue(any("START_HERE.md does not match" in e for e in errs), errs)


class UnknownChecksum(unittest.TestCase):
    """A release whose note or entry holds 64 zeros for the release before it is refused by the tag build."""

    def test_zeros_in_the_note_or_the_entry_are_refused(self):
        tmp = Path(tempfile.mkdtemp(prefix="pb-zeros-"))
        self.addCleanup(shutil.rmtree, tmp, True)
        (tmp / "playbooks/x").mkdir(parents=True)
        note = tmp / "docs/release-notes/x-v1.1.0.md"
        note.parent.mkdir(parents=True)
        pkg = {"id": "x", "version": "1.1.0", "path": "playbooks/x", "published": False, "last_published": {"asset": {"sha256": "a" * 64}}}
        for name, said, entry, refused in (("filled", "a" * 64, "a" * 64, False), ("note", "0" * 64, "a" * 64, True), ("entry", "a" * 64, "0" * 64, True)):
            with self.subTest(name):
                note.write_text("check it against SHA-256 `%s`\n" % said, encoding="utf-8")
                pkg["last_published"]["asset"]["sha256"] = entry
                errs = package_release.check_tag_build(tmp, pkg, "https://github.com/o/r", "0" * 40, False)
                self.assertEqual(any("64 zeros" in e for e in errs), refused, errs)


class VerifyZipControls(base.Fixture):
    """Each structural check inside verify_zip, proved by a ZIP built to break only that check."""

    def setUp(self):
        super().setUp()
        patcher = mock.patch.object(package_release, "check_source", return_value=[])
        patcher.start(); self.addCleanup(patcher.stop)
        self.out = self.tmp / "out"
        code, out = run(package_release.main, ["gtm", "--root", str(self.tmp), "--out", str(self.out), "--commit", COMMIT, "--dry-run"])
        self.assertEqual(code, 0, out)
        self.good = self.out / zip_of("gtm")[1]
        self.pkg = next(p for p in validate_inventory(self.tmp) if p["id"] == "gtm")
        repo = json.loads((self.tmp / "releases.json").read_text())["repository"]
        reg = next(p for p in json.loads((self.tmp / "packages.json").read_text())["packages"] if p["id"] == "gtm")
        ids, errs = package_release.recipe_set(self.tmp, reg["recipes"])  # the build's own order, for SOURCE.txt only
        self.assertEqual((set(ids), errs), (GTM_RECIPES, []))
        _, self.old = package_release.open_links(self.tmp, self.pkg, repo, COMMIT, package_release.recipe_files(self.tmp, ids))
        self.added = package_release.release_files(self.tmp, self.pkg, repo, COMMIT, None, ids, old=self.old)
        # every file the manifest lists, the manifest itself and the release files
        manifest = (self.tmp / self.pkg["path"] / self.pkg["manifest"]).read_text(encoding="utf-8")
        self.expected = len([line for line in manifest.splitlines() if line.strip()]) + 1 + len(self.added)

    def rebuild(self, edit=None, extra=()):
        bad = self.out / "bad.zip"
        with zipfile.ZipFile(self.good) as src, zipfile.ZipFile(bad, "w") as dst:
            for info in src.infolist():
                data = src.read(info)
                if edit:
                    info, data = edit(info, data)
                    if info is None:
                        continue
                dst.writestr(info, data)
            for name, data in extra:
                dst.writestr(name, data)
        return package_release.verify_zip(bad, self.pkg, self.added, self.old)

    def test_good_zip_has_no_errors(self):
        self.assertEqual(package_release.verify_zip(self.good, self.pkg, self.added, self.old), [])

    def test_missing_or_changed_release_file_is_detected(self):
        for rel in ("LICENSE", "LICENSING.md", "DISCLAIMER.md", "LICENSES/Apache-2.0.txt", "SOURCE.txt"):
            with self.subTest(rel=rel):
                name = f"{zip_of('gtm')[0]}/{rel}"
                errs = self.rebuild(edit=lambda i, d: (None, d) if i.filename == name else (i, d))
                self.assertTrue(any(f"lacks the release file {rel}" in e for e in errs), errs)
                errs = self.rebuild(edit=lambda i, d: (i, d + b"x") if i.filename == name else (i, d))
                self.assertTrue(any(f"release file {rel} differs" in e for e in errs), errs)

    def test_extra_entry_is_detected(self):
        errs = self.rebuild(extra=[(zip_of("gtm")[0] + "/EXTRA.md", b"x")])
        self.assertTrue(any("unlisted entries" in e for e in errs), errs)
        self.assertTrue(any(f"entries, expected {self.expected}" in e for e in errs), errs)

    def test_missing_entry_is_detected(self):
        errs = self.rebuild(edit=lambda i, d: (None, d) if i.filename.endswith("/START_HERE.md") else (i, d))
        self.assertTrue(any("lacks START_HERE.md" in e for e in errs), errs)
        self.assertTrue(any(f"entries, expected {self.expected}" in e for e in errs), errs)

    def test_entry_outside_root_is_detected(self):
        errs = self.rebuild(extra=[("../escape.md", b"x")])
        self.assertTrue(any("outside the archive root" in e for e in errs), errs)

    def test_packed_manifest_change_is_detected(self):
        def edit(info, data):
            if info.filename.endswith("/SHA256SUMS.txt"):
                data += b"\n"
            return info, data

        errs = self.rebuild(edit=edit)
        self.assertTrue(any("packed manifest does not match" in e for e in errs), errs)


class SourceControls(unittest.TestCase):
    """B30: the archive is built only from a clean checkout whose HEAD is the --commit it names."""

    ENV = {"GIT_CONFIG_NOSYSTEM": "1", "GIT_CONFIG_GLOBAL": os.devnull, "GIT_AUTHOR_NAME": "t", "GIT_AUTHOR_EMAIL": "t@example.invalid",
           "GIT_COMMITTER_NAME": "t", "GIT_COMMITTER_EMAIL": "t@example.invalid"}

    def git(self, *args):
        return subprocess.run(["git", "-C", str(self.tmp), *args], check=True, capture_output=True, text=True, env={**os.environ, **self.ENV}).stdout.strip()

    def setUp(self):
        self.tmp = Path(tempfile.mkdtemp(prefix="pb-source-"))
        for name in ("releases.json", "packages.json", "design-kit", "LICENSE", "LICENSING.md", "DISCLAIMER.md", "LICENSES"):
            src = ROOT / name
            shutil.copytree(src, self.tmp / name) if src.is_dir() else shutil.copy2(src, self.tmp / name)
        (self.tmp / "README.md").write_text("x\n")
        self.git("init", "-q"); self.git("add", "-A"); self.git("commit", "-q", "-m", "c")
        self.head = self.git("rev-parse", "HEAD")
        self.patch = mock.patch.dict(os.environ, self.ENV); self.patch.start()

    def tearDown(self):
        self.patch.stop(); shutil.rmtree(self.tmp, ignore_errors=True)

    def build(self, commit=None):
        return run(package_release.main, ["design-kit", "--root", str(self.tmp), "--out", str(Path(tempfile.mkdtemp(dir=self.tmp.parent))), "--commit", commit or self.head])

    def test_a_clean_checkout_at_the_commit_builds(self):
        code, out = self.build()
        self.assertEqual(code, 0, out)
        (self.tmp / "README.md").write_text("changed outside the package\n")
        self.assertEqual(self.build()[0], 0)

    def test_another_commit_is_refused(self):
        code, out = self.build("f" * 40)
        self.assertEqual(code, 1, out)
        self.assertIn("is not the checked-out HEAD", out)

    def test_changes_in_the_package_or_licence_files_are_refused(self):
        for rel, mode in (("design-kit/README.md", "edit"), ("design-kit/EXTRA.md", "new"), ("LICENSE", "edit"), ("LICENSES/Apache-2.0.txt", "edit"), ("releases.json", "edit"), ("packages.json", "edit")):
            with self.subTest(rel=rel):
                p = self.tmp / rel; keep = p.read_bytes() if p.exists() else None
                p.write_bytes((keep or b"") + b"\n")
                code, out = self.build()
                self.assertEqual(code, 1, out)
                self.assertIn("uncommitted or untracked changes", out)
                p.write_bytes(keep) if keep is not None else p.unlink()

    def test_no_git_checkout_is_refused(self):
        shutil.rmtree(self.tmp / ".git")
        code, out = self.build()
        self.assertEqual(code, 2, out)
        self.assertIn("cannot confirm the source", out)


def validate_inventory(root):
    import json

    return json.loads((root / "releases.json").read_text())["packages"]


if __name__ == "__main__":
    unittest.main()
