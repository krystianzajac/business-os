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
            if (ROOT / p["path"]).is_dir() and not (self.tmp / p["path"]).exists():
                shutil.copytree(ROOT / p["path"], self.tmp / p["path"], ignore=shutil.ignore_patterns("__pycache__"))

    def tearDown(self):
        shutil.rmtree(self.tmp)

    def reset(self):
        """A fresh copy for the next case; the previous one is removed."""
        self.tearDown(); self.setUp()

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
            (d / "OTHER_REVIEW.md").write_text(title + "\n\nReviewed: finance 1.0.0-rc.1\n\nBased on v0.3 of something else.\n", encoding="utf-8")
            rc, out = self.run_check(); self.assertEqual(rc, 0, out)

    def test_the_release_check_refuses_it_too(self):
        f = self.tmp / "x" / "REVIEW.md"; f.parent.mkdir()
        f.write_text("# Whole-system review of v6.4\n\nReviewed: x 6.4\n", encoding="utf-8")
        self.assertTrue(check_versions.review_errors(f.parent, "6.6", "x", "x"))
        self.assertFalse(check_versions.review_errors(f.parent, "6.4", "x", "x"))
        self.assertFalse(check_versions.review_errors(f.parent, "6.4.0", "x", "x"))
        self.assertIn("check_versions.review_errors", (ROOT / "scripts/package_release.py").read_text(encoding="utf-8"))

    # Codex review 2026-12-09, item 4: the legacy exception, digit forms and status rules.
    def test_a_legacy_number_is_exempt_only_while_released(self):
        for status in ("candidate", "draft", "release prepared"):
            with self.subTest(status=status):
                self.reset()
                self.edit("packages.json", "gtm", status=status)
                rc, out = self.run_check(); self.assertEqual(rc, 1, out); self.assertIn("packages.json gtm", out)
        self.reset(); self.edit("packages.json", "recipe-contract", version="1.2")
        self.refused("packages.json recipe-contract")

    def test_padded_or_non_ascii_digits_are_refused(self):
        for v in ("00.1.0-rc.1", "0.1.0-rc.01", "0.01.0-rc.1", "0.1.0-rc.0", "\uff10.1.0-rc.1", "0.1.0-rc.\u0661"):
            with self.subTest(v=v):
                self.reset(); self.edit("packages.json", "blueprint-contract", version=v)
                self.refused("packages.json blueprint-contract")

    def test_release_status_must_agree_with_releases_json(self):
        self.edit("packages.json", "coding", status="release prepared")
        self.refused("but releases.json says 'released'")
        self.reset(); self.edit("packages.json", "finance", version="1.0.0", status="release prepared")
        self.refused("no releases.json entry")

    # Item 1: every package type states its version in its entry, its notice and its own files.
    def test_non_playbooks_need_an_entry_line_and_a_notice(self):
        for pid, path in (("blueprint-contract", "blueprint-contract"), ("brief-and-scope", "recipes/brief-and-scope"), ("recipe-contract", "recipes/recipe-contract")):
            with self.subTest(pid=pid):
                self.reset(); (self.tmp / path / "NOTICE.md").unlink()
                self.refused(f"{path}/NOTICE.md: missing")
                self.reset(); self.edit("packages.json", pid, version="0.9.0-rc.1")
                self.refused("first line does not name v0.9.0-rc.1")

    def test_a_package_file_declaring_another_version_is_refused(self):
        f = self.tmp / "candidates/people-culture/MASTER_PLAYBOOK.md"
        f.write_text(f.read_text(encoding="utf-8").replace("v1.0.0-rc.1", "v1.0", 1), encoding="utf-8")
        self.refused("MASTER_PLAYBOOK.md: first line names v1.0")
        self.reset(); f = self.tmp / "candidates/people-culture/CONFIG.example.json"
        f.write_text(f.read_text(encoding="utf-8").replace('"1.0.0-rc.1"', '"1.0-candidate"', 1), encoding="utf-8")
        self.refused("CONFIG.example.json: top-level version '1.0-candidate'")

    # Item 6: the recipe revision row names exactly one version.
    def test_a_second_revision_in_the_recipe_row_is_refused(self):
        f = self.tmp / "recipes/brief-and-scope/RECIPE.md"
        f.write_text(f.read_text(encoding="utf-8").replace("v0.1.0-rc.1, candidate |", "v0.1.0-rc.1, candidate (also v0.2.0-rc.2) |"), encoding="utf-8")
        self.refused("the revision row must name exactly one version")

    def test_a_second_unprefixed_revision_in_the_recipe_row_is_refused(self):
        # Codex final review 2026-12-11, item 6: the second version need not carry a v.
        for cell in ("v0.1.0-rc.1, candidate (also 0.2.0-rc.2)", "v0.1.0-rc.1, candidate (was 0.0.9)", "v0.1.0-rc.1, candidate (next 0.2)"):
            with self.subTest(cell=cell):
                self.reset(); f = self.tmp / "recipes/versioning/RECIPE.md"
                f.write_text(f.read_text(encoding="utf-8").replace("v0.1.0-rc.1, candidate |", cell + " |"), encoding="utf-8")
                self.refused("the revision row must name exactly one version")

    def test_the_written_rule_promises_only_what_is_checked(self):
        # Codex final review 2026-12-11, item 1: no package type is promised a change list the checks do not require.
        rule = (ROOT / "core/VERSIONING.md").read_text(encoding="utf-8")
        where = rule.split("## Where the version appears", 1)[1].split("\n## ", 1)[0]
        checks = rule.split("## Checks", 1)[1].split("\n## ", 1)[0]
        self.assertNotIn("4. its `CHANGELOG.md` (or the change list in its `README.md`), newest version first.", where)
        self.assertNotIn("missing from any place listed above", checks)
        self.assertIn("not checked", where)
        self.assertIn("recipe", where.split("change", 1)[1])

    def test_a_record_naming_another_version_without_the_v_is_refused(self):
        d = self.tmp / "x"; d.mkdir(); f = d / "EVIDENCE.md"
        for body in ("# Evidence\n\nReviewed: x 0.9.0\n", "# Evidence\n\nAccepted 0.9.0.\n", "# Evidence for 0.9.0\n\nReviewed: x 1.0.0\n"):
            with self.subTest(body=body):
                f.write_text(body, encoding="utf-8")
                self.assertTrue(check_versions.review_errors(d, "1.0.0", "x", "x"))
        t = d / "templates" / "REVIEW.md"; t.parent.mkdir(); t.write_text("# Review of v0.9.0\n\nReviewed: x 0.9.0\n", encoding="utf-8"); f.unlink()
        self.assertTrue(check_versions.review_errors(d, "1.0.0", "x", "x"))
        t.write_text("# Review\n\nReviewed: <package id> <version>\n", encoding="utf-8")
        self.assertFalse(check_versions.review_errors(d, "1.0.0", "x", "x"))

    # Item 5: evidence files, and versions named only in the body, need a matching declaration.
    def test_evidence_and_body_mentions_need_a_matching_declaration(self):
        cases = (("REVIEW.md", "# Review\n\nThis reviewed v0.9.0 of the package.\n", "does not declare"),
                 ("EVIDENCE.md", "# Acceptance evidence for v0.9.0\n", "a review record for v0.9.0"),
                 ("ACCEPTANCE_EVIDENCE.md", "# Evidence\n\nReviewed: finance 0.9.0\n\nRan v0.9.0.\n", "not this package"),
                 ("REVIEW.md", "# Review\n\nReviewed: gtm 1.0.0-rc.1\n\nAgainst v1.0.0-rc.1.\n", "not this package"))
        for name, body, needle in cases:
            with self.subTest(name=name, needle=needle):
                self.reset(); (self.tmp / "candidates/finance" / name).write_text(body, encoding="utf-8")
                self.refused(needle)
        self.reset()
        (self.tmp / "candidates/finance/EVIDENCE.md").write_text("# Evidence v1.0.0-rc.1\n\nReviewed: finance 1.0.0-rc.1\n\nChecked against the common architecture v0.2.\n", encoding="utf-8")
        rc, out = self.run_check(); self.assertEqual(rc, 0, out)


if __name__ == "__main__":
    unittest.main()
