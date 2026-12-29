"""In an unpacked release ZIP the links of the first pages open, what differs from the commit is named, and releases
made before this rule are rebuilt byte for byte.

The playbooks are built by the normal entry point from a committed copy of the checkout. Each counter-test takes one rule
out and shows that the check for it then finds the fault. The rebuild reads release tags: they have to be fetched.
"""
import hashlib
import json
import os
import posixpath
import re
import shutil
import subprocess
import sys
import tempfile
import unittest
import zipfile
from pathlib import Path
from unittest import mock
from urllib.parse import unquote

ROOT = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(ROOT / "scripts"))
sys.path.insert(0, str(ROOT / "tests"))
import package_release  # noqa: E402
from test_department_packages import SKIP, run  # noqa: E402
from test_department_release_builds import ENV  # noqa: E402

INVENTORY = json.loads((ROOT / "releases.json").read_text(encoding="utf-8"))
PLAYBOOKS = {p["id"]: p for p in INVENTORY["packages"] if p["path"].startswith("playbooks/")}
LINK = re.compile(r"\]\(\s*<?([^)\s>]+)|^\s*\[[^\]]+\]:\s*<?([^\s>]+)", re.M)
# Published assets: a release tag cannot move, so these values never change.
PUBLISHED = {("coding", "coding-v8.4.0"): "2534c7c2fb506e9bf830d814838b62d19633e3fe28f62467fb26266e332887e9",
             ("gtm", "gtm-v4.4.0"): "de5d8c3b6cc40554007fb770c2c407c0f7c1d6df6cf4678190d45c9df9183142",
             ("finance", "finance-v1.5.0"): "0aee07a74dae0f73ce0f50682942845b17fe7ca75f4f8cc3b01f98253ca6a69f"}


def git(root, *args):
    return subprocess.run(["git", "-C", str(root), *args], check=True, capture_output=True, text=True, env={**os.environ, **ENV}).stdout.strip()


def digest(data):
    return hashlib.sha256(data).hexdigest()


def closed_links(folder):
    """The relative links of the first pages that leave the folder or have no target."""
    bad = []
    for name in ("START_HERE.md", "COOKBOOK.md"):
        page = folder / name
        for m in LINK.finditer(page.read_text(encoding="utf-8")) if page.is_file() else ():
            target = m.group(1) or m.group(2)
            if re.match(r"[a-z][a-z0-9+.-]*:|#", target, re.I):
                continue
            path = posixpath.normpath(unquote(re.split(r"[#?]", target)[0]))
            if path.startswith(("..", "/")) or not (folder / path).exists():
                bad.append(f"{name}: {target}")
    return bad


def listed_changes(folder):
    """The files SOURCE.txt names as changed, with the SHA-256 it gives for the commit."""
    source = (folder / "SOURCE.txt").read_text(encoding="utf-8")
    part = source.partition("\nPackage files changed by the release build")[2].partition("\n\n")[0]
    return {rel: sha for sha, rel in re.findall(r"(?m)^    ([0-9a-f]{64})  (.+)$", part)}


def differences(folder, committed):
    """The package files that differ from the commit, each with its SHA-256 in the commit."""
    out = {}
    for f in committed.rglob("*"):
        if f.is_file():
            rel = f.relative_to(committed).as_posix()
            if (folder / rel).read_bytes() != f.read_bytes():
                out[rel] = digest(f.read_bytes())
    return out


def manifest_errors(folder, manifest):
    rows = re.findall(r"(?m)^([0-9a-f]{64}) [ *](.+)$", (folder / manifest).read_text(encoding="utf-8"))
    return [rel for sha, rel in rows if digest((folder / rel).read_bytes()) != sha] if rows else ["the manifest is empty"]


class Built(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.tmp = Path(tempfile.mkdtemp(prefix="pb-links-"))
        cls.addClassCleanup(shutil.rmtree, cls.tmp, ignore_errors=True)
        cls.root = cls.tmp / "repo"
        shutil.copytree(ROOT, cls.root, ignore=SKIP)
        for args in (("init", "-q"), ("add", "-A"), ("commit", "-q", "-m", "c")):
            git(cls.root, *args)
        cls.commit = git(cls.root, "rev-parse", "HEAD")

    def build(self, pid, root=None, commit=None):
        """(exit code, output, ZIP)"""
        out = Path(tempfile.mkdtemp(dir=self.tmp))
        flags = ["--dry-run"] if "-rc." in PLAYBOOKS[pid]["version"] else []
        with mock.patch.dict(os.environ, ENV):
            code, text = run(package_release.main, [pid, "--root", str(root or self.root), "--out", str(out),
                                                    "--commit", commit or self.commit, *flags])
        return code, text, next(out.glob("*.zip"), None)

    def unpack(self, pid):
        code, text, z = self.build(pid)
        self.assertEqual(code, 0, text)
        dest = Path(tempfile.mkdtemp(dir=self.tmp))
        with zipfile.ZipFile(z) as zf:
            zf.extractall(dest)
        return next(dest.iterdir())


class EveryPlaybook(Built):
    def test_the_first_pages_open_and_every_change_is_named(self):
        self.assertEqual(len(PLAYBOOKS), 11, sorted(PLAYBOOKS))
        for pid, pkg in PLAYBOOKS.items():
            with self.subTest(pid=pid):
                folder = self.unpack(pid)
                self.assertEqual(closed_links(folder), [])
                self.assertEqual(manifest_errors(folder, pkg["manifest"]), [])
                committed = self.root / pkg["path"]
                self.assertEqual(listed_changes(folder), differences(folder, committed))
                for f in (self.root / "recipes").rglob("*"):
                    packed = folder / "RECIPES" / f.relative_to(self.root / "recipes")
                    if f.is_file() and packed.exists():
                        self.assertEqual(packed.read_bytes(), f.read_bytes(), packed)

    def test_the_same_commit_gives_the_same_zip(self):
        self.assertEqual(digest(self.build("gtm")[2].read_bytes()), digest(self.build("gtm")[2].read_bytes()))

    def test_without_the_rewrite_the_links_stay_closed(self):
        with mock.patch.object(package_release, "open_links", return_value=({}, {})):
            self.assertTrue(closed_links(self.unpack("coding")))

    def test_without_the_repository_link_a_link_to_another_folder_stays_closed(self):
        with mock.patch.object(package_release, "ENTRY_PAGES", ()):
            self.assertEqual(closed_links(self.unpack("gtm")), ["START_HERE.md: ../../core/VERSIONING.md"])

    def test_without_new_checksums_the_zip_is_refused(self):
        with mock.patch.object(package_release, "with_hashes", lambda manifest, hashes: manifest):
            code, text, z = self.build("finance")
        self.assertEqual((code, z), (1, None), text)
        self.assertIn("does not match its manifest hash", text)

    def test_without_the_list_a_change_goes_unnamed(self):
        with mock.patch.object(package_release, "changed_lines", return_value=[]):
            folder = self.unpack("finance")
        self.assertNotEqual(listed_changes(folder), differences(folder, self.root / PLAYBOOKS["finance"]["path"]))

    def test_a_wrong_checksum_for_the_commit_is_refused(self):
        real = package_release.open_links

        def wrong(*args):
            changed, old = real(*args)
            return changed, {**old, "START_HERE.md": "0" * 64}
        with mock.patch.object(package_release, "open_links", wrong):
            code, text, z = self.build("finance")
        self.assertEqual((code, z), (1, None), text)
        self.assertIn("pinned SHA-256", text)


class OneLink(unittest.TestCase):
    """open_links on the smallest state: one page, one recipe."""

    def rewrite(self, text, page="START_HERE.md"):
        with tempfile.TemporaryDirectory(prefix="pb-link-") as tmp:
            base = Path(tmp) / "playbooks" / "sample"
            (base / page).parent.mkdir(parents=True)
            (base / page).write_text(text, encoding="utf-8")
            (base / "MANIFEST.sha256").write_text(f"{'a' * 64}  {page}\n", encoding="utf-8")
            pkg = {"id": "sample", "version": "1.0.0", "path": "playbooks/sample", "manifest": "MANIFEST.sha256"}
            new, _ = package_release.open_links(Path(tmp), pkg, "https://example.com/r", "c" * 40, {"RECIPES/one/RECIPE.md": b""})
            return new[page].decode("utf-8") if page in new else text

    def test_the_new_link_is_counted_from_the_page(self):
        self.assertEqual(self.rewrite("[a](../../../recipes/one/RECIPE.md#x) [b](<../../../recipes/one/>)\n[c]: ../../../recipes/one\n", "FORMS/A.md"),
                         "[a](../RECIPES/one/RECIPE.md#x) [b](<../RECIPES/one/>)\n[c]: ../RECIPES/one\n")

    def test_every_way_to_write_a_link(self):
        for text in ("[a]({})", "[a](<{}>)", '[a]({} "title")', "![a]({})", "[a]: {}", "[a]: <{}>", '[a]: <{}> "title"', "[a]:\n  {}", '<a href="{}">a</a>', "<A class='x' HREF='{}'>a</A>", '<img alt="a" src="{}">'):
            with self.subTest(text):
                self.assertEqual(self.rewrite(text.replace("{}", "../../recipes/one/RECIPE.md")), text.replace("{}", "RECIPES/one/RECIPE.md"))

    def test_a_recipe_that_is_not_packed_keeps_its_link_on_other_pages(self):
        self.assertEqual(self.rewrite("[a](../../recipes/two/RECIPE.md)", "A.md"), "[a](../../recipes/two/RECIPE.md)")

    def test_code_is_left_as_written(self):
        text = "`[a](../../recipes/one/RECIPE.md)`\n\n```\n[b](../../recipes/one/RECIPE.md)\n```\n"
        self.assertEqual(self.rewrite(text), text)
        with mock.patch.object(package_release, "CODE", re.compile(r"(?!)")):
            self.assertNotEqual(self.rewrite(text), text)

    def test_a_label_in_code_does_not_hide_its_link(self):
        self.assertEqual(self.rewrite("[`one`](../../recipes/one/RECIPE.md)"), "[`one`](RECIPES/one/RECIPE.md)")


class PublishedReleases(Built):
    """Each tag is checked out on its own and built by the packager of this checkout."""

    def rebuild(self, pid, tag):
        old = self.tmp / tag
        if not old.exists():
            git(self.tmp, "clone", "-q", "--shared", "--no-checkout", str(ROOT), str(old))
            git(old, "checkout", "-q", f"refs/tags/{tag}")
        out = Path(tempfile.mkdtemp(dir=self.tmp))
        with mock.patch.dict(os.environ, ENV):
            code, text = run(package_release.main, [pid, "--root", str(old), "--out", str(out), "--commit", git(old, "rev-parse", "HEAD")])
        self.assertEqual(code, 0, text)
        return digest(next(out.glob("*.zip")).read_bytes())

    def test_a_published_release_is_rebuilt_byte_for_byte(self):
        for (pid, tag), sha in PUBLISHED.items():
            with self.subTest(tag=tag):
                self.assertEqual(self.rebuild(pid, tag), sha)

    def test_without_the_first_version_a_published_release_would_change(self):
        with mock.patch.object(package_release, "FIRST_WITH_OPEN_LINKS", {}):
            for (pid, tag), sha in PUBLISHED.items():
                with self.subTest(tag=tag):
                    self.assertNotEqual(self.rebuild(pid, tag), sha)


if __name__ == "__main__":
    unittest.main()
