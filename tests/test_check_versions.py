"""Negative controls for scripts/check_versions.py (core/VERSIONING.md): each makes one change and proves it is refused."""
from __future__ import annotations

import io
import json
import shutil
import subprocess
import sys
import tempfile
import unittest
from contextlib import redirect_stdout
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(ROOT / "scripts"))
sys.path.insert(0, str(ROOT / "tests"))
import as_candidate  # noqa: E402
import check_versions  # noqa: E402


class Versions(unittest.TestCase):
    def setUp(self, as_released=False):
        self.tmp = Path(tempfile.mkdtemp(prefix="versions-"))
        for name in ("releases.json", "packages.json"):
            shutil.copy2(ROOT / name, self.tmp / name)
        for p in json.loads((ROOT / "packages.json").read_text(encoding="utf-8"))["packages"]:
            if (ROOT / p["path"]).is_dir() and not (self.tmp / p["path"]).exists():
                shutil.copytree(ROOT / p["path"], self.tmp / p["path"], ignore=shutil.ignore_patterns("__pycache__"))
        shutil.copytree(ROOT / "docs/release-notes", self.tmp / "docs/release-notes")
        if not as_released:
            as_candidate.as_candidate(self.tmp)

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

    def test_a_registry_whose_packages_is_not_a_list_is_an_error_not_nothing_to_check(self):
        for name in ("releases.json", "packages.json"):
            for shape in ({}, None, "none"):
                self.reset()
                f = self.tmp / name
                d = json.loads(f.read_text(encoding="utf-8"))
                d["packages"] = shape
                f.write_text(json.dumps(d), encoding="utf-8")
                rc, out = self.run_check()
                self.assertEqual(rc, 2, (name, shape, out))
                self.assertIn("need a list called packages", out)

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
        with redirect_stdout(io.StringIO()) as out:
            self.assertEqual(check_versions.main(["--root", str(ROOT)]), 0, out.getvalue())

    def test_a_registry_entry_naming_another_repository_is_refused(self):
        self.edit("packages.json", "code-health", repo="playbooks")
        self.refused("packages.json code-health: repo 'playbooks' is not 'business-os'")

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

    def test_a_prepared_release_may_be_a_release_candidate_but_a_released_one_may_not(self):
        form = check_versions.form_errors
        self.assertEqual(form("releases.json", "finance", "1.2.0-rc.1", "release prepared", False), [])
        self.assertEqual(form("releases.json", "finance", "1.2.0", "release prepared", False), [])
        self.assertTrue(form("releases.json", "finance", "1.2.0-rc.1", "released", False))
        self.assertTrue(form("releases.json", "finance", "1.2.0-rc", "release prepared", False))
        self.assertTrue(form("packages.json", "finance", "1.2.0", "candidate", False))

    def test_legacy_numbers_are_only_the_listed_ones(self):
        self.edit("releases.json", "design-kit", version="1.1")
        self.refused("releases.json design-kit")

    def test_registries_must_agree(self):
        self.edit("packages.json", "coding", version="6.11.1")
        self.refused("differs from releases.json")

    def test_a_manifest_pin_in_packages_json_must_match_the_file(self):
        for pid in ("gtm", "finance", "code-health"):  # two playbooks, and a candidate that only packages.json lists
            self.edit("packages.json", pid, manifest_sha256="0" * 64)
            self.refused(f"packages.json {pid}: manifest_sha256 is not the SHA-256 of")
            self.reset()

    def test_a_manifest_pin_without_a_manifest_file_is_refused(self):
        self.edit("packages.json", "code-health", manifest="MISSING.txt")
        self.refused("packages.json code-health: manifest_sha256 is set, but no manifest file is named or found")
        for fields in ({"path": "playbooks/gtm-typo"}, {"path": None}):  # a missing folder never skips the check
            self.reset()
            self.edit("packages.json", "gtm", **fields)
            self.refused("packages.json gtm: manifest_sha256 is set, but no manifest file is named or found")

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
        d = self.tmp / "playbooks/finance"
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
                self.edit("packages.json", "gtm", version="1.2", status=status)
                rc, out = self.run_check(); self.assertEqual(rc, 1, out); self.assertIn("packages.json gtm: version '1.2' is not MAJOR.MINOR.PATCH", out)
        self.reset(); self.edit("packages.json", "recipe-contract", version="1.2")
        self.refused("packages.json recipe-contract")

    def test_padded_or_non_ascii_digits_are_refused(self):
        for v in ("00.1.0-rc.1", "0.1.0-rc.01", "0.01.0-rc.1", "0.1.0-rc.0", "\uff10.1.0-rc.1", "0.1.0-rc.\u0661"):
            with self.subTest(v=v):
                self.reset(); self.edit("packages.json", "blueprint-contract", version=v)
                self.refused("packages.json blueprint-contract")

    def test_every_release_is_in_both_registries(self):
        # Codex review 2026-12-13: with one release gone from packages.json, the check still passed.
        self.tearDown(); self.setUp(as_released=True)
        rel, reg = (json.loads((ROOT / n).read_text(encoding="utf-8")) for n in ("releases.json", "packages.json"))
        out_of = {"packages.json": [p["id"] for p in reg["packages"] if p["status"] in check_versions.RELEASE_STATES],
                  "releases.json": [p["id"] for p in rel["packages"]]}
        self.assertEqual(set(out_of["packages.json"]), {check_versions.CORE_ID, *out_of["releases.json"]})
        status = {p["id"]: p["status"] for p in reg["packages"]}
        for name, ids in out_of.items():
            good = (self.tmp / name).read_text(encoding="utf-8")
            for pid in ids:
                with self.subTest(removed_from=name, id=pid):
                    d = json.loads(good); d["packages"] = [p for p in d["packages"] if p["id"] != pid]
                    (self.tmp / name).write_text(json.dumps(d), encoding="utf-8")
                    self.refused(f"{pid}: released, but missing from {name}" if name == "packages.json" else f"packages.json {pid}: status {status[pid]!r} but no releases.json entry")
            (self.tmp / name).write_text(good, encoding="utf-8")

    def test_release_status_must_agree_with_releases_json(self):
        self.edit("releases.json", "coding", status="released", published=True)
        self.edit("packages.json", "coding", status="release prepared")
        self.refused("but releases.json says 'released'")
        self.reset(); self.edit("packages.json", "finance", version="1.0.0", status="release prepared")
        self.refused("no releases.json entry")

    # The published version stays addressable next to a candidate: a "last_published" record in the same entry.
    def test_a_candidate_entry_keeps_a_well_formed_last_published_record(self):
        # Invented numbers: the test must hold whether the live package is a candidate or a final release.
        good = {"version": "98.0.1", "tag": "coding-v98.0.1", "release_date": "2026-01-01",
                "release_url": "https://github.com/krystianzajac/business-os/releases/tag/coding-v98.0.1",
                "asset": {"name": "Coding-Playbook-v98.0.1.zip", "sha256": "a" * 64}}
        candidate = {"version": "98.1.0-rc.1", "tag": "coding-v98.1.0-rc.1", "status": "release prepared", "published": False}
        self.edit("releases.json", "coding", **candidate, last_published=good)
        self.assertNotIn("releases.json coding: last_published", self.run_check()[1])
        bad = {
            "a candidate version": {"version": "98.0.1-rc.1", "tag": "coding-v98.0.1-rc.1"},
            "a tag of another version": {"tag": "coding-v7.0.0"},
            "a version that is not older than the candidate": {"version": "98.1.0", "tag": "coding-v98.1.0"},
            "an asset without a SHA-256": {"asset": {"name": good["asset"]["name"], "sha256": "abc"}},
            "no asset": {"asset": None},
            "no release address": {"release_url": ""},
        }
        for why, change in bad.items():
            with self.subTest(why=why):
                self.reset()
                self.edit("releases.json", "coding", **candidate, last_published={**good, **change})
                self.refused("releases.json coding: last_published")
        self.reset()
        self.edit("releases.json", "design-kit", last_published=good)
        self.refused("releases.json design-kit: last_published")

    def test_last_published_holds_what_that_release_had(self):
        manifest, zipped = "b" * 64, "a" * 64
        name = "Coding-Playbook-v98.0.1.zip"
        good = {"version": "98.0.1", "tag": "coding-v98.0.1", "release_date": "2026-01-01", "manifest_sha256": manifest, "file_count": 7,
                "release_url": "https://github.com/krystianzajac/business-os/releases/tag/coding-v98.0.1",
                "asset": {"name": name, "sha256": zipped}}
        candidate = {"version": "98.1.0-rc.1", "tag": "coding-v98.1.0-rc.1", "status": "release prepared", "published": False,
                     "manifest_sha256": "c" * 64}
        note = self.tmp / "docs/release-notes/coding-v98.1.0-rc.1.md"

        def errors(**change):
            self.edit("releases.json", "coding", **candidate, last_published={**good, **change})
            return [line for line in self.run_check()[1].splitlines() if "releases.json coding: last_published" in line]

        git = lambda *args: subprocess.run(["git", "-C", str(self.tmp), "-c", "user.name=t", "-c", "user.email=t@example.invalid",
                                            "-c", "commit.gpgsign=false", "-c", "tag.gpgsign=false", *args], check=True, capture_output=True)
        git("init", "-q")
        self.edit("releases.json", "coding", version="98.0.1", tag="coding-v98.0.1", manifest_sha256=manifest, file_count=7)
        git("add", "releases.json")
        git("commit", "-q", "-m", "released")
        git("tag", "coding-v98.0.1")
        note.parent.mkdir(parents=True, exist_ok=True)
        note.write_text("Go back: download `%s` from there, check it against SHA-256 `%s`, and replace the folder.\n" % (name, zipped), encoding="utf-8")
        self.assertEqual(errors(), [])
        # the slip this is for: the new version's manifest hash written over the old one's, with or without a tag
        self.assertIn("is the manifest hash of 98.1.0-rc.1", "".join(errors(manifest_sha256="c" * 64)))
        self.assertIn("which the tag coding-v98.0.1 has", "".join(errors(manifest_sha256="d" * 64)))
        self.assertIn("file_count 8 is not 7", "".join(errors(file_count=8)))
        self.assertIn("differs from the one coding-v98.1.0-rc.1.md gives", "".join(errors(asset={"name": name, "sha256": "e" * 64})))
        # without the tag, the history still has the version: a value left over from work on the next one fails too
        git("tag", "-d", "coding-v98.0.1")
        self.assertEqual(errors(), [])
        self.assertIn("is not '%s', which commit" % manifest, "".join(errors(manifest_sha256="d" * 64)))
        self.assertIn("is the manifest hash of", "".join(errors(manifest_sha256="c" * 64)))
        # the record may leave these two out; what it says is still checked
        self.assertEqual(errors(manifest_sha256=None, file_count=None), [])
        # a misspelt ZIP name is found, and so is the SHA-256 it was hiding
        found = "".join(errors(asset={"name": "Coding-Playbok-v98.0.1.zip", "sha256": "e" * 64}))
        self.assertIn("asset name 'Coding-Playbok-v98.0.1.zip' is not '%s'" % name, found)
        self.assertIn("differs from the one coding-v98.1.0-rc.1.md gives", found)
        note.write_text("Go back by downloading the earlier ZIP.\n", encoding="utf-8")
        self.assertIn("gives no SHA-256 for %s" % name, "".join(errors()))
        # a longer name that ends the same way is another file
        note.write_text("Go back: download `backup-%s`, check it against SHA-256 `%s`.\n" % (name, zipped), encoding="utf-8")
        self.assertIn("gives no SHA-256 for %s" % name, "".join(errors()))
        # a release without its notes says nowhere how to go back; a candidate may be without
        note.unlink()
        self.assertEqual(errors(), [])
        candidate.update(version="98.1.0", tag="coding-v98.1.0")
        self.assertIn("coding-v98.1.0.md is missing", "".join(errors()))

    def test_a_candidate_handed_out_later_is_not_the_last_published_version(self):
        git = lambda *args: subprocess.run(["git", "-C", str(self.tmp), "-c", "user.name=t", "-c", "user.email=t@example.invalid",
                                            "-c", "commit.gpgsign=false", "-c", "tag.gpgsign=false", *args], check=True, capture_output=True)
        git("init", "-q")
        self.edit("releases.json", "coding", version="98.0.1", tag="coding-v98.0.1", file_count=7)
        git("add", "releases.json")
        git("commit", "-q", "-m", "released")
        # the tag of 98.0.1 points at a commit whose entry already holds the next candidate
        self.edit("releases.json", "coding", version="98.1.0-rc.1", tag="coding-v98.1.0-rc.1", file_count=8)
        git("commit", "-qam", "candidate")
        git("tag", "coding-v98.0.1")
        then, source, _ = check_versions.entry_of_release(self.tmp, "coding", "98.0.1")
        self.assertEqual((then["version"], then["file_count"], source.split()[0]), ("98.0.1", 7, "commit"))

    def test_every_real_last_published_record_says_its_manifest_and_file_count(self):
        for package in json.loads((ROOT / "releases.json").read_text(encoding="utf-8"))["packages"]:
            if "last_published" in package:
                with self.subTest(package["id"]):
                    self.assertTrue(package["last_published"].get("manifest_sha256"))
                    self.assertTrue(package["last_published"].get("file_count"))

    def test_a_track_file_with_new_words_needs_a_new_number(self):
        git = lambda *args: subprocess.run(["git", "-C", str(self.tmp), "-c", "user.name=t", "-c", "user.email=t@example.invalid",
                                            "-c", "commit.gpgsign=false", "-c", "tag.gpgsign=false", *args], check=True, capture_output=True)
        git("init", "-q")
        self.edit("releases.json", "gtm", version="98.0.1", tag="gtm-v98.0.1")
        git("add", "releases.json", "playbooks/gtm/TRACK")
        git("commit", "-q", "-m", "released")
        git("tag", "gtm-v98.0.1")
        self.edit("releases.json", "gtm", version="98.1.0", status="release prepared", published=False, tag="gtm-v98.1.0",
                  last_published={"version": "98.0.1", "tag": "gtm-v98.0.1"})
        errors = lambda: [line for line in self.run_check()[1].splitlines() if "track_version" in line]
        self.assertEqual(errors(), [])
        for name in ("track.json", "tracks/raise.json"):
            file = self.tmp / "playbooks/gtm/TRACK" / name
            file.write_text(file.read_text(encoding="utf-8").replace("Time kills deals!", "Time kills every deal!"), encoding="utf-8")
        self.assertEqual(len(errors()), 2)
        file = self.tmp / "playbooks/gtm/TRACK/track.json"
        held = json.loads(file.read_text(encoding="utf-8"))
        file.write_text(json.dumps(dict(held, track_version="99.0.0")), encoding="utf-8")
        self.assertEqual(len(errors()), 1)
        self.assertIn("tracks/raise.json", errors()[0])

    # Item 1: every package type states its version in its entry, its notice and its own files.
    def test_non_playbooks_need_an_entry_line_and_a_notice(self):
        for pid, path in (("blueprint-contract", "blueprint-contract"), ("brief-and-scope", "recipes/brief-and-scope"), ("recipe-contract", "recipes/recipe-contract")):
            with self.subTest(pid=pid):
                self.reset(); (self.tmp / path / "NOTICE.md").unlink()
                self.refused(f"{path}/NOTICE.md: missing")
                self.reset(); self.edit("packages.json", pid, version="0.9.0-rc.1")
                self.refused("first line does not name v0.9.0-rc.1")

    def test_a_package_file_declaring_another_version_is_refused(self):
        f = self.tmp / "playbooks/people-culture/MASTER_PLAYBOOK.md"
        f.write_text(f.read_text(encoding="utf-8").replace("v1.0.0-rc.1", "v1.0", 1), encoding="utf-8")
        self.refused("MASTER_PLAYBOOK.md: first line names v1.0")
        self.reset(); f = self.tmp / "playbooks/people-culture/CONFIG.example.json"
        f.write_text(f.read_text(encoding="utf-8").replace('"1.0.0-rc.1"', '"1.0-candidate"', 1), encoding="utf-8")
        self.refused("CONFIG.example.json: top-level version '1.0-candidate'")

    # Item 6: the recipe revision row names exactly one version.
    def test_a_second_revision_in_the_recipe_row_is_refused(self):
        f = self.tmp / "recipes/brief-and-scope/RECIPE.md"
        f.write_text(f.read_text(encoding="utf-8").replace("v0.2.0-rc.1, candidate |", "v0.2.0-rc.1, candidate (also v0.3.0-rc.2) |"), encoding="utf-8")
        self.refused("the revision row must name exactly one version")

    # Item 5: evidence files, and versions named only in the body, need a matching declaration.
    def test_evidence_and_body_mentions_need_a_matching_declaration(self):
        cases = (("REVIEW.md", "# Review\n\nThis reviewed v0.9.0 of the package.\n", "does not declare"),
                 ("EVIDENCE.md", "# Acceptance evidence for v0.9.0\n", "a review record for v0.9.0"),
                 ("ACCEPTANCE_EVIDENCE.md", "# Evidence\n\nReviewed: finance 0.9.0\n\nRan v0.9.0.\n", "not this package"),
                 ("REVIEW.md", "# Review\n\nReviewed: gtm 1.0.0-rc.1\n\nAgainst v1.0.0-rc.1.\n", "not this package"))
        for name, body, needle in cases:
            with self.subTest(name=name, needle=needle):
                self.reset(); (self.tmp / "playbooks/finance" / name).write_text(body, encoding="utf-8")
                self.refused(needle)
        self.reset()
        (self.tmp / "playbooks/finance/EVIDENCE.md").write_text("# Evidence v1.0.0-rc.1\n\nReviewed: finance 1.0.0-rc.1\n\nChecked against the common architecture v0.2.\n", encoding="utf-8")
        rc, out = self.run_check(); self.assertEqual(rc, 0, out)

    # A filled-in record is one wherever it lies: a templates or forms folder does not hide it.
    def test_a_filled_in_record_among_the_forms_is_refused_and_a_blank_form_is_not(self):
        filled = (("# Acceptance evidence for v0.9.0\n", "a review record for v0.9.0"),
                  ("# Evidence\n\nReviewed: finance 0.9.0\n", "not this package"),
                  ("# Evidence\n\nWe tested Finance 0.9.0 on Monday.\n", "does not declare"),
                  ("# Evidence\n\nWe tested the finance playbook v0.9.0.\n", "does not declare"),
                  ("# Evidence\n\nFinance: 1.5 hours. Tested: Finance version 0.9.\n", "does not declare"))
        blank = ("# Evidence\n\nReviewed: finance VERSION\n\nDate: ____\n",
                 "# Management review\n\n| Goods-in, SOP-QMS-003 v1.1 | Y |\n",
                 "# Evidence\n\nThe finance owner fills this in. Payment terms: 1.5 % a month.\n",
                 "# Review agenda\n\nDate: ____\n\nFinance: 1.5 hours\nFinance 2.25 days\n",
                 "# Review agenda\n\nFinance: 30.12.2026\nFinance, 30.12.26\nFinance: 1.234.567 EUR\nFinance 1.20.300.4000\n")
        for folder in ("FORMS", "templates", "TEMPLATES/finance"):
            for body, needle in filled:
                with self.subTest(folder=folder, body=body):
                    self.reset(); d = self.tmp / "playbooks/finance" / folder; d.mkdir(parents=True, exist_ok=True)
                    (d / "ACCEPTANCE_EVIDENCE.md").write_text(body, encoding="utf-8")
                    self.refused(needle)
            for body in blank:
                with self.subTest(folder=folder, blank=body):
                    self.reset(); d = self.tmp / "playbooks/finance" / folder; d.mkdir(parents=True, exist_ok=True)
                    (d / "ACCEPTANCE_EVIDENCE.md").write_text(body, encoding="utf-8")
                    rc, out = self.run_check(); self.assertEqual(rc, 0, out)

    def test_a_version_marked_as_one_is_seen_in_every_form_and_a_bare_number_only_when_it_is_no_date_or_amount(self):
        sees = lambda text: check_versions.names_package_version(text, "finance")
        for number in ("0.9", "0.9.0", "1.0.100", "1.100.0", "100.0.0", "1.0.0-rc.1", "1.0.0-rc.12", "1.234.567", "10.12.26"):
            for mark in ("v", "V", "version ", "version v", "Version: ", "version: v"):
                for name in ("Finance ", "finance playbook ", "Finance: "):
                    self.assertTrue(sees(f"Tested {name}{mark}{number}."), (name, mark, number))
        for text in ("Finance 1.0.100", "Finance 0.9.0", "Finance 1.0.0-rc.1", "Finance, 1.5.0, tested"):
            self.assertTrue(sees(text), text)
        for text in ("Finance: 1.5 hours", "Finance 30.12.2026", "Finance 30.12.26", "Finance: 1.234.567 EUR", "Finance 1.20.300.4000",
                     "Finance versions differ", "Finance: version ____", "Finance version 2"):
            self.assertFalse(sees(text), text)

    def test_a_package_with_two_words_is_known_by_either_spelling(self):
        for text in ("quality-management 1.7.0", "Quality management 1.7.0", "the Quality management playbook v1.7"):
            self.assertTrue(check_versions.names_package_version(text, "quality-management"), text)
        for text in ("Quality management: 1.5 hours", "Quality management, clause 9.3.2", "prefinance 1.7.0"):
            self.assertFalse(check_versions.names_package_version(text, "quality-management") or check_versions.names_package_version(text, "finance"), text)


if __name__ == "__main__":
    unittest.main()
