"""A prepared release candidate is built only in the candidate mode (--dry-run). The ordinary release build refuses it, and the
archive of a candidate says it is a candidate, never "Release tag". The build output says which mode ran.

Run: python3 -I -m unittest discover -s tests -p test_candidate_build_mode.py
"""
import io
import json
import shutil
import sys
import tempfile
import unittest
import zipfile
from contextlib import redirect_stdout
from pathlib import Path
from unittest import mock

ROOT = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(ROOT / "scripts"))
sys.path.insert(0, str(ROOT / "tests"))
import package_release  # noqa: E402
import test_stay_current as sc  # noqa: E402

COMMIT = "0123456789abcdef0123456789abcdef01234567"
SKIP = shutil.ignore_patterns(".git", "__pycache__", "dist", "node_modules")


def run(argv):
    buf = io.StringIO()
    with redirect_stdout(buf):
        code = package_release.main(argv)
    return code, buf.getvalue()


class CandidateMode(unittest.TestCase):
    def setUp(self):
        self.tmp = Path(tempfile.mkdtemp(prefix="candidate-mode-"))
        self.addCleanup(shutil.rmtree, self.tmp, ignore_errors=True)
        self.root = self.tmp / "repo"
        shutil.copytree(ROOT, self.root, ignore=SKIP)
        for name, fake in (("check_source", mock.Mock(return_value=[])), ("git_object", mock.Mock(return_value=COMMIT)),
                           ("in_commit", lambda root, ref, path: (root / path).exists())):
            patcher = mock.patch.object(package_release, name, fake)
            patcher.start()
            self.addCleanup(patcher.stop)
        self.out = self.tmp / "out"
        inventory = json.loads((self.root / "releases.json").read_text(encoding="utf-8"))["packages"]
        self.candidates = [p["id"] for p in inventory if "-rc." in p["version"]]

    def build(self, pid, *extra):
        return run([pid, "--root", str(self.root), "--out", str(self.out), "--commit", COMMIT, *extra])

    def source(self):
        zips = list(self.out.glob("*.zip"))
        self.assertEqual(len(zips), 1, zips)
        with zipfile.ZipFile(zips[0]) as zf:
            names = zf.namelist()
            return zf.read(next(n for n in names if n.endswith("/SOURCE.txt"))).decode("utf-8")

    def test_there_are_prepared_candidates_to_check(self):
        self.assertIn("coding", self.candidates)
        self.assertGreaterEqual(len(self.candidates), 10)

    def test_the_ordinary_build_refuses_every_prepared_candidate(self):
        for pid in self.candidates:
            with self.subTest(pid=pid):
                shutil.rmtree(self.out, ignore_errors=True)
                code, out = self.build(pid)
                self.assertEqual(code, 2, out)
                self.assertIn("candidate", out)
                self.assertIn("--dry-run", out)
                self.assertFalse(list(self.out.glob("*")), "a candidate was written by the release build")

    def test_the_candidate_mode_labels_the_archive_and_the_output(self):
        for pid in self.candidates:
            with self.subTest(pid=pid):
                shutil.rmtree(self.out, ignore_errors=True)
                code, out = self.build(pid, "--dry-run")
                self.assertEqual(code, 0, out)
                self.assertIn("DRY RUN PASS", out)
                self.assertIn("candidate, not a release", out)
                text = self.source()
                self.assertIn("Candidate: not released, no release tag.", text)
                self.assertNotIn("Release tag:", text)

    def test_every_archive_names_its_package_and_version_and_a_candidate_is_found_again_when_released(self):
        """The discovery path end to end: build the candidate ZIP, read SOURCE.txt, and once 8.1.0 is published the recipe's helper proposes it."""
        inventory = {p["id"]: p for p in json.loads((self.root / "releases.json").read_text(encoding="utf-8"))["packages"]}
        for pid in self.candidates + ["design-kit"]:
            with self.subTest(pid=pid):
                shutil.rmtree(self.out, ignore_errors=True)
                code, out = self.build(pid, *([] if pid == "design-kit" else ["--dry-run"]))
                self.assertEqual(code, 0, out)
                self.assertEqual(sc.source_identity(self.source()), (pid, inventory[pid]["version"]))
        shutil.rmtree(self.out, ignore_errors=True)
        self.assertEqual(self.build("coding", "--dry-run")[0], 0)
        package, installed = sc.source_identity(self.source())
        self.assertEqual((package, installed), ("coding", "8.1.0-rc.1"))
        entry = json.loads(json.dumps(inventory[package]))
        entry.update(version="8.1.0", published=True, status="released", asset={"name": "Coding-Playbook-v8.1.0.zip", "sha256": "3" * 64})
        entry.pop("last_published")
        self.assertEqual(sc.proposal(entry, installed), ("8.1.0", "Coding-Playbook-v8.1.0.zip", "3" * 64))
        self.assertEqual(sc.proposal(entry, "8.0.0")[0], "8.1.0")      # an 8.0.0 install is still offered 8.1.0

    def test_a_final_version_is_still_a_release_build(self):
        """The release build, not the candidate mode, builds a published release: its archive names the tag and the output says so."""
        shutil.rmtree(self.out, ignore_errors=True)
        code, out = self.build("design-kit")
        self.assertEqual(code, 0, out)
        self.assertIn("RELEASE BUILD PASS", out)
        self.assertNotIn("DRY RUN", out)
        self.assertIn("Release tag: design-kit-v1.0", self.source())


if __name__ == "__main__":
    unittest.main()
