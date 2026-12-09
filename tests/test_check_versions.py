"""Negative controls for scripts/check_versions.py (core/VERSIONING.md): each makes one change and proves it is refused."""
from __future__ import annotations

import io
import json
import shutil
import sys
import tempfile
import unittest
from contextlib import redirect_stdout
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(ROOT / "scripts"))
import check_versions  # noqa: E402


class Versions(unittest.TestCase):
    def setUp(self):
        self.tmp = Path(tempfile.mkdtemp(prefix="versions-"))
        for name in ("releases.json", "packages.json"):
            shutil.copy2(ROOT / name, self.tmp / name)
        for p in json.loads((ROOT / "packages.json").read_text(encoding="utf-8"))["packages"]:
            if p.get("type") == "playbook":
                for n in ("START_HERE.md", "README.md", "NOTICE.md"):
                    src = ROOT / p["path"] / n
                    if src.is_file():
                        (self.tmp / p["path"]).mkdir(parents=True, exist_ok=True)
                        shutil.copy2(src, self.tmp / p["path"] / n)

    def tearDown(self):
        shutil.rmtree(self.tmp)

    def run_check(self):
        out = io.StringIO()
        with redirect_stdout(out):
            rc = check_versions.main(["--root", str(self.tmp)])
        return rc, out.getvalue()

    def edit(self, name, pid, **fields):
        f = self.tmp / name
        d = json.loads(f.read_text(encoding="utf-8"))
        next(p for p in d["packages"] if p["id"] == pid).update(fields)
        f.write_text(json.dumps(d), encoding="utf-8")

    def refused(self, needle):
        rc, out = self.run_check()
        self.assertEqual(rc, 1, out)
        self.assertIn(needle, out)

    def test_the_repository_passes(self):
        rc, out = self.run_check()
        self.assertEqual(rc, 0, out)

    def test_a_short_or_free_form_version_is_refused(self):
        good = (self.tmp / "packages.json").read_text(encoding="utf-8")
        for v in ("1.0", "1", "1.0-candidate", "v1.0.0", "1.0.0-beta", "1.0.0-rc", ".".join("1000"), ""):
            (self.tmp / "packages.json").write_text(good, encoding="utf-8")
            self.edit("packages.json", "finance", version=v)
            self.refused("packages.json finance")

    def test_a_candidate_without_rc_is_refused(self):
        self.edit("packages.json", "finance", version="1.0.0")
        self.refused("a candidate must be X.Y.Z-rc.N")

    def test_a_release_with_rc_is_refused(self):
        self.edit("packages.json", "core-v0.1", version="0.1.0-rc.1")
        self.refused("cannot carry a candidate version")

    def test_legacy_numbers_are_only_the_listed_ones(self):
        self.edit("releases.json", "design-kit", version="1.1")
        self.refused("releases.json design-kit")

    def test_registries_must_agree(self):
        self.edit("packages.json", "coding", version="6.11.1")
        self.refused("differs from releases.json")

    def test_entry_and_notice_must_name_the_version(self):
        self.edit("packages.json", "finance", version="1.0.0-rc.2")
        rc, out = self.run_check()
        self.assertEqual(rc, 1, out)
        self.assertIn("first line does not name v1.0.0-rc.2", out)
        self.assertIn("NOTICE.md: does not name v1.0.0-rc.2", out)

    def test_a_tag_must_match_id_and_version(self):
        self.edit("releases.json", "design-kit", tag="design-kit-v9.9")
        self.refused("is not design-kit-v1.0")

    def test_a_review_for_another_version_is_refused(self):
        # A v6.6 package once shipped "review of v6.4"; a review-like file names its own version or none.
        d = self.tmp / "candidates/finance"
        for name, title in (("REVIEW.md", "# Review of v6.4"), ("sub/WHOLE_SYSTEM_ADVERSARIAL_REVIEW.md", "# Adversarial review v1.0"), ("old-review.md", "# Review v1.0.0-rc.2")):
            f = d / name; f.parent.mkdir(parents=True, exist_ok=True); keep = f.read_text(encoding="utf-8") if f.is_file() else None
            f.write_text(title + "\n\nBody.\n", encoding="utf-8")
            self.refused("a review record for v")
            f.write_text(keep, encoding="utf-8") if keep is not None else f.unlink()
        for title in ("# Adversarial review", "# Adversarial review v1.0.0-rc.1 (candidate)"):
            (d / "OTHER_REVIEW.md").write_text(title + "\n\nBased on v0.3 of something else.\n", encoding="utf-8")
            rc, out = self.run_check(); self.assertEqual(rc, 0, out)

    def test_the_release_check_refuses_it_too(self):
        f = self.tmp / "x" / "REVIEW.md"; f.parent.mkdir()
        f.write_text("# Whole-system review of v6.4\n", encoding="utf-8")
        self.assertTrue(check_versions.review_errors(f.parent, "6.6", "x"))
        self.assertFalse(check_versions.review_errors(f.parent, "6.4", "x"))
        self.assertFalse(check_versions.review_errors(f.parent, "6.4.0", "x"))
        self.assertIn("check_versions.review_errors", (ROOT / "scripts/package_release.py").read_text(encoding="utf-8"))


if __name__ == "__main__":
    unittest.main()
