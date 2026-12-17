"""The normal build entry point makes a ZIP of every released department package, as it stands, with DISCLAIMER.md inside.

Nothing is mocked and nothing is turned back into a candidate: the checkout is copied, committed, and each package is
built by id the way the release workflow builds it. A package whose own text fails the release check (for example a
change log that does not name its version) fails here, before a release does.
"""
import json
import os
import shutil
import subprocess
import sys
import tempfile
import unittest
import zipfile
from pathlib import Path
from unittest import mock

ROOT = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(ROOT / "scripts"))
sys.path.insert(0, str(ROOT / "tests"))
import package_release  # noqa: E402
from test_department_packages import DEPARTMENTS, SKIP, run  # noqa: E402

ENV = {"GIT_CONFIG_NOSYSTEM": "1", "GIT_CONFIG_GLOBAL": os.devnull, "GIT_AUTHOR_NAME": "t", "GIT_AUTHOR_EMAIL": "t@example.invalid",
       "GIT_COMMITTER_NAME": "t", "GIT_COMMITTER_EMAIL": "t@example.invalid"}
PINNED = {p["id"]: p for p in json.loads((ROOT / "releases.json").read_text(encoding="utf-8"))["packages"]}
RELEASED = set(PINNED)


class EveryDepartmentBuilds(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.tmp = Path(tempfile.mkdtemp(prefix="pb-builds-"))
        cls.root = cls.tmp / "repo"
        shutil.copytree(ROOT, cls.root, ignore=SKIP)
        with mock.patch.dict(os.environ, ENV):
            for args in (("init", "-q"), ("add", "-A"), ("commit", "-q", "-m", "c")):
                subprocess.run(["git", "-C", str(cls.root), *args], check=True, capture_output=True)
            cls.commit = subprocess.run(["git", "-C", str(cls.root), "rev-parse", "HEAD"], check=True, capture_output=True, text=True).stdout.strip()

    @classmethod
    def tearDownClass(cls):
        shutil.rmtree(cls.tmp, ignore_errors=True)

    def test_every_released_department_builds_a_zip_with_the_disclaimer(self):
        ids = sorted(p["id"] for p in DEPARTMENTS if p["id"] in RELEASED)
        self.assertGreaterEqual(len(ids), 9, ids)
        for pid in ids:
            with self.subTest(pid=pid), mock.patch.dict(os.environ, ENV):
                out = self.tmp / f"out-{pid}"
                code, text = run(package_release.main, [pid, "--root", str(self.root), "--out", str(out), "--commit", self.commit,
                                                       *(["--dry-run"] if "-rc." in PINNED[pid]["version"] else [])])  # a candidate is built only in the candidate mode
                self.assertEqual(code, 0, text)
                zips = list(out.glob("*.zip"))
                self.assertEqual(len(zips), 1, text)
                with zipfile.ZipFile(zips[0]) as zf:
                    names = zf.namelist()
                    self.assertIn(f"{names[0].split('/')[0]}/DISCLAIMER.md", names)
                    self.assertEqual(zf.read(f"{names[0].split('/')[0]}/DISCLAIMER.md"), (ROOT / "DISCLAIMER.md").read_bytes())


if __name__ == "__main__":
    unittest.main()
