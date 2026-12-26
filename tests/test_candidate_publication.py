"""A release candidate can be published as a pre-release, and its number is fixed once it is handed out.

Three parts, each started from the smallest state that shows the fault:
  1. the release workflow's own shell steps, run for real against tags (the version pattern, the draft's flags, the notes);
  2. scripts/package_release.py: the candidate tag build and everything it must still refuse;
  3. scripts/check_versions.py: the candidate_release record, and the check that a handed-out number is not reused.
The release notes of every prepared candidate are checked against the files they describe.

Run: python3 -I -m unittest discover -s tests -p test_candidate_publication.py
"""
import hashlib
import io
import json
import os
import re
import shlex
import shutil
import stat
import subprocess
import sys
import tempfile
import unittest
from contextlib import redirect_stdout
from pathlib import Path
from unittest import mock

ROOT = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(ROOT / "scripts"))
import check_versions  # noqa: E402
import package_release  # noqa: E402

WORKFLOW = (ROOT / ".github" / "workflows" / "release.yml").read_text(encoding="utf-8")
GIT_ENV = {"GIT_CONFIG_NOSYSTEM": "1", "GIT_CONFIG_GLOBAL": os.devnull, "GIT_AUTHOR_NAME": "t", "GIT_AUTHOR_EMAIL": "t@example.invalid",
           "GIT_COMMITTER_NAME": "t", "GIT_COMMITTER_EMAIL": "t@example.invalid", "GIT_TERMINAL_PROMPT": "0"}
COMMIT = "0123456789abcdef0123456789abcdef01234567"


def step_script(name: str) -> str:
    """The shell of one workflow step, as the runner would run it."""
    i = WORKFLOW.index(f"- name: {name}\n")
    j = WORKFLOW.index("run: |\n", i) + len("run: |\n")
    out = []
    for line in WORKFLOW[j:].split("\n"):
        if line.strip() and not line.startswith(" " * 10):
            break
        out.append(line[10:])
    return "\n".join(out)


def bash(script: str, cwd: Path, env: dict, path: str = "/usr/bin:/bin") -> subprocess.CompletedProcess:
    return subprocess.run(["bash", "-e", "-c", script], cwd=cwd, capture_output=True, text=True,
                          env={"PATH": path, "HOME": str(cwd), **GIT_ENV, **env})


def git(root: Path, *args: str) -> str:
    return subprocess.run(["git", "-C", str(root), *args], check=True, capture_output=True, text=True, env={"PATH": "/usr/bin:/bin", **GIT_ENV}).stdout.strip()


class Scratch(unittest.TestCase):
    def setUp(self):
        self.tmp = Path(tempfile.mkdtemp(prefix="cand-pub-"))
        self.addCleanup(shutil.rmtree, self.tmp, ignore_errors=True)


class WorkflowSteps(Scratch):
    def resolve(self, tag: str):
        repo = self.tmp / "repo"
        if not repo.exists():
            repo.mkdir()
            git(repo, "init", "-q")
            (repo / "f").write_text("x")
            git(repo, "add", "f")
            git(repo, "commit", "-q", "-m", "c")
            git(repo, "update-ref", "refs/remotes/origin/main", "HEAD")
        out = self.tmp / "out"
        out.write_text("")
        run = bash(step_script("Resolve package and version"), repo,
                   {"EVENT": "push", "REF_NAME": tag, "INPUT_PACKAGE": "", "GITHUB_SHA": git(repo, "rev-parse", "HEAD"), "GITHUB_OUTPUT": str(out)})
        return run, dict(l.split("=", 1) for l in out.read_text().splitlines() if "=" in l)

    def test_a_candidate_tag_and_an_ordinary_tag_resolve_to_package_and_version(self):
        for tag, pkg, ver in (("coding-v8.1.0-rc.1", "coding", "8.1.0-rc.1"), ("people-culture-v1.2.0-rc.12", "people-culture", "1.2.0-rc.12"),
                              ("coding-v8.0.1", "coding", "8.0.1"), ("design-kit-v1.0", "design-kit", "1.0"), ("coding-v6.11", "coding", "6.11")):
            with self.subTest(tag=tag):
                run, got = self.resolve(tag)
                self.assertEqual(run.returncode, 0, run.stdout + run.stderr)
                self.assertEqual(got, {"package": pkg, "version": ver})

    def test_every_other_candidate_form_is_refused(self):
        for tag in ("coding-v8.1.0-rc", "coding-v8.1.0-rc.", "coding-v8.1.0-rc.0", "coding-v8.1.0-rc.01", "coding-v8.1.0-rc.1.2", "coding-v8.1.0-beta",
                    "coding-v8.1.0-beta.1", "coding-v8.1.0-RC.1", "coding-v8.1.0-rc.1-x", "coding-v8.1.0rc.1", "coding-v8.1.0_rc.1"):
            with self.subTest(tag=tag):
                run, got = self.resolve(tag)
                self.assertNotEqual(run.returncode, 0, tag)
                self.assertIn("not a release tag", run.stdout)
                self.assertEqual(got, {})

    def test_a_tag_that_is_not_on_main_is_still_refused(self):
        repo = self.tmp / "repo2"
        repo.mkdir()
        git(repo, "init", "-q")
        (repo / "f").write_text("x")
        git(repo, "add", "f")
        git(repo, "commit", "-q", "-m", "c")
        git(repo, "update-ref", "refs/remotes/origin/main", "HEAD")
        (repo / "f").write_text("y")
        git(repo, "commit", "-q", "-am", "d")
        out = self.tmp / "out2"
        out.write_text("")
        run = bash(step_script("Resolve package and version"), repo, {"EVENT": "push", "REF_NAME": "coding-v8.1.0-rc.1",
                   "INPUT_PACKAGE": "", "GITHUB_SHA": git(repo, "rev-parse", "HEAD"), "GITHUB_OUTPUT": str(out)})
        self.assertNotEqual(run.returncode, 0)
        self.assertIn("not on main", run.stdout)

    def draft(self, tag, pkg, ver, notes=None):
        work = self.tmp / f"draft-{tag}"
        (work / "dist").mkdir(parents=True)
        (work / "dist" / "Pack.zip").write_bytes(b"z")
        (work / "dist" / "Pack.zip.sha256").write_text("x  Pack.zip\n")
        (work / "notes").mkdir()
        if notes is not None:
            (work / "notes" / "notes.md").write_text(notes)
        bindir = work / "bin"
        bindir.mkdir()
        gh = bindir / "gh"
        gh.write_text("#!/bin/sh\nprintf '%s\\n' \"$@\" > args.txt\nwhile [ $# -gt 0 ]; do [ \"$1\" = --notes-file ] && cp \"$2\" body.txt; shift; done\n")
        gh.chmod(gh.stat().st_mode | stat.S_IXUSR)
        run = bash(step_script("Create draft release"), work, {"GH_TOKEN": "t", "TAG": tag, "PKG": pkg, "VER": ver, "GITHUB_SHA": COMMIT,
                   "GITHUB_REPOSITORY": "o/r"}, path=f"{bindir}:/usr/bin:/bin")
        self.assertEqual(run.returncode, 0, run.stdout + run.stderr)
        return (work / "args.txt").read_text().splitlines(), (work / "body.txt").read_text()

    def test_the_draft_of_a_candidate_is_a_pre_release_and_never_latest(self):
        args, body = self.draft("finance-v1.2.0-rc.1", "finance", "1.2.0-rc.1", notes="# The notes\n")
        for flag in ("--draft", "--prerelease", "--latest=false", "--verify-tag"):
            self.assertIn(flag, args)
        self.assertIn("finance v1.2.0-rc.1 (release candidate)", args)
        self.assertTrue(body.startswith("# The notes\n"), body)
        self.assertIn("not a release and not certified", body)
        self.assertIn("never the latest release", body)

    def test_an_ordinary_release_is_the_same_draft_as_before(self):
        args, body = self.draft("coding-v8.0.1", "coding", "8.0.1")
        self.assertIn("--draft", args)
        self.assertNotIn("--prerelease", args)
        self.assertFalse([a for a in args if a.startswith("--latest")], args)
        self.assertIn("coding v8.0.1", args)
        self.assertEqual(body, f"Standalone coding v8.0.1 package built from {COMMIT}. To check it, download the ZIP and Pack.zip.sha256 into one folder "
                               "and run: shasum -a 256 -c Pack.zip.sha256. Then unpack the ZIP and, inside its folder, run: shasum -a 256 -c MANIFEST.sha256. "
                               "Draft until it is published under the approval rule in GOVERNANCE.md.\n")

    def notes_step(self, tag, ver, with_notes):
        work = self.tmp / f"notes-{tag}-{with_notes}"
        (work / "docs" / "release-notes").mkdir(parents=True)
        if with_notes:
            (work / "docs" / "release-notes" / f"{tag}.md").write_text("# n\n")
        return bash(step_script("Release notes of this tag"), work, {"TAG": tag, "VER": ver})

    def test_a_candidate_without_notes_is_refused_and_an_ordinary_tag_does_not_need_them(self):
        self.assertNotEqual(self.notes_step("finance-v1.2.0-rc.1", "1.2.0-rc.1", False).returncode, 0)
        self.assertEqual(self.notes_step("finance-v1.2.0-rc.1", "1.2.0-rc.1", True).returncode, 0)
        self.assertEqual(self.notes_step("finance-v1.2.0", "1.2.0", False).returncode, 0)

    def test_no_permission_is_widened_and_the_tag_limit_is_said(self):
        self.assertEqual(WORKFLOW.count("contents: write"), 1)
        self.assertEqual(WORKFLOW.count("permissions:"), 2)
        for line in WORKFLOW.splitlines():
            if "uses:" in line:
                self.assertRegex(line, r"@[0-9a-f]{40} # v", line)
        self.assertIn("at most three tags", WORKFLOW)


class CandidateTagBuild(Scratch):
    """package_release.py, with the git-dependent source check replaced: the registries and the package are real."""

    def setUp(self):
        super().setUp()
        self.root = self.tmp / "repo"
        self.root.mkdir()
        for name in ("releases.json", "packages.json", "LICENSE", "LICENSING.md", "DISCLAIMER.md", "KNOWN_LIMITS.md"):
            shutil.copy2(ROOT / name, self.root / name)
        for folder in ("LICENSES", "recipes", "core", "playbooks/finance"):
            shutil.copytree(ROOT / folder, self.root / folder, ignore=shutil.ignore_patterns("__pycache__"))
        for name, fake in (("check_source", mock.Mock(return_value=[])), ("git_object", mock.Mock(return_value=COMMIT)),
                           ("in_commit", lambda root, ref, path: (root / path).exists())):
            patcher = mock.patch.object(package_release, name, fake)
            patcher.start()
            self.addCleanup(patcher.stop)
        self.out = self.tmp / "out"

    def edit(self, name, **fields):
        f = self.root / name
        d = json.loads(f.read_text(encoding="utf-8"))
        next(p for p in d["packages"] if p["id"] == "finance").update(fields)
        f.write_text(json.dumps(d), encoding="utf-8")

    def build(self, *extra):
        buf = io.StringIO()
        with redirect_stdout(buf):
            code = package_release.main(["finance", "--root", str(self.root), "--out", str(self.out), "--commit", COMMIT, *extra])
        return code, buf.getvalue()

    def refused(self, code_wanted, needle, *extra):
        code, out = self.build(*extra)
        self.assertEqual(code, code_wanted, out)
        self.assertIn(needle, out)
        self.assertFalse(list(self.out.glob("*")), "a refused build left a file")

    def test_the_exact_candidate_version_builds_as_a_candidate_build(self):
        code, out = self.build("--expect-version", "1.2.0-rc.1")
        self.assertEqual(code, 0, out)
        self.assertIn("CANDIDATE BUILD PASS", out)
        self.assertNotIn("RELEASE BUILD", out)
        import zipfile
        with zipfile.ZipFile(next(self.out.glob("*.zip"))) as zf:
            source = zf.read(next(n for n in zf.namelist() if n.endswith("/SOURCE.txt"))).decode("utf-8")
        self.assertIn("Release candidate tag: finance-v1.2.0-rc.1.", source)
        self.assertIn("not certified", source)
        self.assertNotIn("Candidate: not released, no release tag", source)
        self.assertIn("Version: 1.2.0-rc.1", source)

    def test_without_the_version_the_release_build_still_refuses_a_candidate(self):
        self.refused(2, "--dry-run")

    def test_the_candidate_mode_is_unchanged(self):
        code, out = self.build("--dry-run")
        self.assertEqual(code, 0, out)
        self.assertIn("DRY RUN PASS", out)

    def test_every_wrong_version_is_refused_and_nothing_is_written(self):
        for ver in ("1.2.0-rc", "1.2.0-rc.0", "1.2.0-rc.1.2", "1.2.0-beta", "1.2.0-rc.2", "1.2.0", "1.2-rc.1", "1.1.1-rc.1", "1.1.1"):
            with self.subTest(version=ver):
                self.refused(1, "does not match pinned version", "--expect-version", ver)

    def test_a_candidate_tag_for_a_released_version_is_refused(self):
        """The entry is the released 1.1.1: the same candidate tag names a number that was released."""
        d = json.loads((self.root / "releases.json").read_text(encoding="utf-8"))
        entry = next(p for p in d["packages"] if p["id"] == "finance")
        entry.update(version="1.1.1", status="released", published=True)
        entry.pop("last_published")
        (self.root / "releases.json").write_text(json.dumps(d), encoding="utf-8")
        self.refused(1, "does not match pinned version", "--expect-version", "1.1.1-rc.1")

    def test_a_published_entry_that_carries_rc_is_refused(self):
        self.edit("releases.json", published=True, status="released")
        self.refused(2, "must say 'release prepared' and not published", "--expect-version", "1.2.0-rc.1")

    def test_a_registry_that_says_candidate_is_refused(self):
        self.edit("packages.json", status="candidate")
        self.refused(2, "packages.json must say 'release prepared'", "--expect-version", "1.2.0-rc.1")

    def test_a_released_version_whose_registry_says_candidate_is_refused(self):
        d = json.loads((self.root / "releases.json").read_text(encoding="utf-8"))
        entry = next(p for p in d["packages"] if p["id"] == "finance")
        entry.update(version="1.2.0", status="released", published=True)
        entry.pop("last_published")
        (self.root / "releases.json").write_text(json.dumps(d), encoding="utf-8")
        self.edit("packages.json", version="1.2.0", status="candidate")
        self.refused(1, "packages.json says 'candidate'", "--expect-version", "1.2.0")

    def test_a_number_that_was_handed_out_is_not_built_again(self):
        self.edit("releases.json", candidate_release={"tag": "finance-v1.2.0-rc.1"})
        self.refused(2, "handed out already", "--expect-version", "1.2.0-rc.1")


class Record(Scratch):
    """check_versions.py on a real git history: the candidate_release record and the fixed number."""

    TAG = "finance-v1.2.0-rc.1"

    def setUp(self):
        super().setUp()
        self.root = self.tmp / "repo"
        self.root.mkdir()
        for name in ("releases.json", "packages.json", "README.md", "LICENSE", "LICENSING.md", "DISCLAIMER.md"):
            shutil.copy2(ROOT / name, self.root / name)
        for folder in ("LICENSES", "recipes"):
            shutil.copytree(ROOT / folder, self.root / folder, ignore=shutil.ignore_patterns("__pycache__"))
        for p in json.loads((ROOT / "packages.json").read_text(encoding="utf-8"))["packages"]:
            if (ROOT / p["path"]).is_dir() and not (self.root / p["path"]).exists():
                shutil.copytree(ROOT / p["path"], self.root / p["path"], ignore=shutil.ignore_patterns("__pycache__"))
        git(self.root, "init", "-q")
        git(self.root, "add", "-A")
        git(self.root, "commit", "-q", "-m", "handed out")
        self.handed = git(self.root, "rev-parse", "HEAD")
        for p in json.loads((self.root / "releases.json").read_text(encoding="utf-8"))["packages"]:
            if p.get("last_published"):
                git(self.root, "tag", p["last_published"]["tag"], self.handed)   # a full clone holds every released tag
        git(self.root, "tag", self.TAG, self.handed)
        self.record = {"version": "1.2.0-rc.1", "tag": self.TAG, "release_url": f"https://github.com/krystianzajac/business-os/releases/tag/{self.TAG}",
                       "release_date": "2026-12-26", "commit": self.handed, "asset": {"name": "Finance-and-fundraising-playbook-v1.2.0-rc.1.zip", "sha256": "a" * 64}}
        self.set_record(self.record)
        with (self.root / "README.md").open("a", encoding="utf-8") as f:
            f.write(f"\nPublished candidate: {self.TAG}\n")
        self.commit("record")

    def commit(self, message):
        git(self.root, "add", "-A")
        git(self.root, "commit", "-q", "-m", message)

    def set_record(self, record, **entry):
        f = self.root / "releases.json"
        d = json.loads(f.read_text(encoding="utf-8"))
        e = next(p for p in d["packages"] if p["id"] == "finance")
        e.update(entry)
        if record is None:
            e.pop("candidate_release", None)
        else:
            e["candidate_release"] = record
        f.write_text(json.dumps(d, indent=2), encoding="utf-8")

    def check(self):
        buf = io.StringIO()
        with redirect_stdout(buf):
            code = check_versions.main(["--root", str(self.root)])
        return code, buf.getvalue()

    def fails(self, needle):
        code, out = self.check()
        self.assertEqual(code, 1, out)
        self.assertIn(needle, out)

    def passes(self):
        code, out = self.check()
        self.assertEqual(code, 0, out)

    def test_a_recorded_candidate_passes_and_is_still_not_released(self):
        self.passes()
        d = json.loads((self.root / "releases.json").read_text(encoding="utf-8"))
        entry = next(p for p in d["packages"] if p["id"] == "finance")
        self.assertFalse(entry["published"])
        self.assertEqual(entry["status"], "release prepared")

    def test_a_file_of_the_package_changed_after_the_hand_out_fails(self):
        with (self.root / "playbooks/finance/COOKBOOK.md").open("a", encoding="utf-8") as f:
            f.write("\nOne more line.\n")
        self.commit("change")
        self.fails("its number is fixed: playbooks/finance/COOKBOOK.md")

    def test_the_same_change_not_yet_committed_fails_too(self):
        with (self.root / "playbooks/finance/COOKBOOK.md").open("a", encoding="utf-8") as f:
            f.write("\nOne more line.\n")
        self.fails("playbooks/finance/COOKBOOK.md")

    def test_a_new_file_in_the_package_fails(self):
        (self.root / "playbooks/finance/NEW.md").write_text("new\n")
        self.fails("playbooks/finance/NEW.md")

    def test_the_change_log_is_a_file_of_the_package_too(self):
        with (self.root / "playbooks/finance/CHANGELOG.md").open("a", encoding="utf-8") as f:
            f.write("\nx\n")
        self.commit("change")
        self.fails("playbooks/finance/CHANGELOG.md")

    def test_a_recipe_the_zip_carries_fails_and_one_it_does_not_carry_passes(self):
        with (self.root / "recipes/copywriting/RECIPE.md").open("a", encoding="utf-8") as f:
            f.write("\nx\n")
        self.commit("recipe")
        self.fails("recipes/copywriting/RECIPE.md")
        git(self.root, "reset", "-q", "--hard", "HEAD~1")
        with (self.root / "recipes/council-session/RECIPE.md").open("a", encoding="utf-8") as f:
            f.write("\nx\n")
        self.commit("other recipe")
        self.passes()

    def test_a_licence_file_changed_fails(self):
        with (self.root / "DISCLAIMER.md").open("a", encoding="utf-8") as f:
            f.write("\nx\n")
        self.commit("licence")
        self.fails("DISCLAIMER.md")

    def test_another_package_and_the_registries_may_change(self):
        with (self.root / "playbooks/gtm/COOKBOOK.md").open("a", encoding="utf-8") as f:
            f.write("\nx\n")
        self.commit("other package")
        self.passes()

    def test_the_next_number_has_no_record_and_the_old_record_must_go(self):
        d = json.loads((self.root / "releases.json").read_text(encoding="utf-8"))
        self.assertIn("candidate_release", next(p for p in d["packages"] if p["id"] == "finance"))
        self.set_record(dict(self.record, version="1.2.0-rc.0"))
        self.fails("is not the entry's '1.2.0-rc.1'")

    def test_a_malformed_record_is_refused(self):
        cases = {
            "tag": dict(self.record, tag="finance-v1.2.0"),
            "release_url": dict(self.record, release_url="https://example.invalid/x"),
            "release_date": dict(self.record, release_date="26 December"),
            "commit": dict(self.record, commit="abc"),
            "asset sha": dict(self.record, asset={"name": self.record["asset"]["name"], "sha256": "xyz"}),
            "asset name": dict(self.record, asset={"name": "Finance.zip", "sha256": "a" * 64}),
        }
        for label, rec in cases.items():
            with self.subTest(label):
                self.set_record(rec)
                code, out = self.check()
                self.assertEqual(code, 1, out)
                self.assertIn("candidate_release", out)
        self.set_record(self.record)
        self.passes()

    def test_a_record_on_a_published_entry_is_refused(self):
        self.set_record(self.record, published=True, status="released")
        code, out = self.check()
        self.assertEqual(code, 1, out)
        self.assertIn("not an unpublished candidate", out)

    def test_the_readme_must_name_the_published_tag(self):
        (self.root / "README.md").write_text("no tag here\n")
        self.fails(f"README.md does not name {self.TAG}")

    def test_a_record_that_names_another_commit_than_its_tag_fails(self):
        self.set_record(dict(self.record, commit="1" * 40))
        self.fails("is not the commit tag")

    def test_a_tag_that_moved_fails_and_one_where_it_was_passes(self):
        git(self.root, "tag", "-f", self.TAG, "HEAD")
        self.fails("is not the commit tag")
        git(self.root, "tag", "-f", self.TAG, self.handed)
        self.passes()

    def test_losing_the_record_at_the_same_version_does_not_unfreeze_the_package(self):
        self.set_record(None)
        self.fails(f"tag {self.TAG} exists, but releases.json finance has no candidate_release")
        with (self.root / "playbooks/finance/COOKBOOK.md").open("a", encoding="utf-8") as f:
            f.write("\nOne more line.\n")
        self.commit("change")
        self.fails("its number is fixed: playbooks/finance/COOKBOOK.md")

    def test_a_changed_recipe_list_fails_even_when_the_files_did_not_change(self):
        f = self.root / "packages.json"
        d = json.loads(f.read_text(encoding="utf-8"))
        e = next(p for p in d["packages"] if p["id"] == "finance")
        e["recipes"] = [r for r in e["recipes"] if r != "copywriting"]
        f.write_text(json.dumps(d), encoding="utf-8")
        self.commit("recipe list")
        self.fails("the recipe list differs from tag")

    def test_a_changed_package_path_fails(self):
        f = self.root / "packages.json"
        d = json.loads(f.read_text(encoding="utf-8"))
        next(p for p in d["packages"] if p["id"] == "finance")["path"] = "playbooks/elsewhere"
        f.write_text(json.dumps(d), encoding="utf-8")
        self.commit("path")
        self.fails("but tag finance-v1.2.0-rc.1 holds it at 'playbooks/finance'")

    def test_a_record_without_its_tag_fails(self):
        git(self.root, "tag", "-d", self.TAG)
        self.fails(f"tag {self.TAG} does not exist here")

    def test_tags_that_were_not_fetched_are_an_error_not_a_pass(self):
        for p in json.loads((self.root / "releases.json").read_text(encoding="utf-8"))["packages"]:
            if p["id"] == "finance":
                git(self.root, "tag", "-d", p["last_published"]["tag"])
        self.fails("the tags were not fetched")

    def test_a_shallow_clone_is_an_error_not_a_pass(self):
        shallow = self.tmp / "shallow"
        git(self.tmp, "clone", "-q", "--depth", "1", f"file://{self.root}", str(shallow))
        self.root = shallow
        self.fails("a shallow clone has no tags")

    def test_a_git_lookup_that_fails_is_an_error(self):
        (self.root / ".git" / "HEAD").write_text("garbage\n")
        self.fails("Git cannot read this checkout")

    def test_a_genuine_step_to_the_next_candidate_starts_free(self):
        """rc.2 has no tag yet: the package may change, the old record is gone, and the freeze names no rc.2 tag."""
        with (self.root / "playbooks/finance/COOKBOOK.md").open("a", encoding="utf-8") as f:
            f.write("\nOne more line.\n")
        self.set_record(None, version="1.2.0-rc.2")
        self.commit("rc.2")
        code, out = self.check()
        for freeze in ("its number is fixed", "does not exist here", "exists, but", "is not the commit tag", "recipe list differs"):
            self.assertNotIn(freeze, out)
        self.assertNotIn("candidate_release", out)

    def test_a_candidate_that_became_a_final_release_is_no_longer_frozen(self):
        self.set_record(None, published=True, status="released", version="1.2.0")
        with (self.root / "playbooks/finance/COOKBOOK.md").open("a", encoding="utf-8") as f:
            f.write("\nOne more line.\n")
        self.commit("final")
        code, out = self.check()
        self.assertNotIn("its number is fixed", out)
        self.assertNotIn("candidate_release", out)

    def test_the_repository_itself_holds_no_record_yet_or_a_valid_one(self):
        with redirect_stdout(io.StringIO()) as out:
            self.assertEqual(check_versions.main(["--root", str(ROOT)]), 0, out.getvalue())


class PushSequence(Scratch):
    """The git commands of candidates/README.md, run in order against an empty bare repository."""

    def commands(self, tag, commit):
        text = (ROOT / "candidates" / "README.md").read_text(encoding="utf-8")
        block = text.split("### Publishing a release candidate", 1)[1].split("```sh\n", 1)[1].split("```", 1)[0]
        lines = [l.replace("<tag>", tag).replace("<full commit>", commit) for l in block.splitlines() if l.startswith("git ")]
        return [shlex.split(l) for l in lines]

    def test_the_documented_sequence_pushes_the_verified_tag_and_reads_it_back(self):
        remote = self.tmp / "remote.git"
        git(self.tmp, "init", "-q", "--bare", str(remote))
        work = self.tmp / "work"
        work.mkdir()
        git(work, "init", "-q")
        (work / "f").write_text("x")
        git(work, "add", "f")
        git(work, "commit", "-q", "-m", "approved")
        commit = git(work, "rev-parse", "HEAD")
        git(work, "remote", "add", "origin", str(remote))
        tag = "finance-v1.2.0-rc.1"
        steps = self.commands(tag, commit)
        self.assertEqual([c[1] for c in steps], ["tag", "rev-parse", "ls-remote", "push", "ls-remote"])
        outputs = []
        for cmd in steps:
            r = subprocess.run(cmd, cwd=work, capture_output=True, text=True, env={"PATH": "/usr/bin:/bin", **GIT_ENV})
            self.assertEqual(r.returncode, 0, f"{cmd}: {r.stderr}")
            outputs.append(r.stdout.strip())
        self.assertEqual(outputs[1], commit)        # the local tag names the approved commit
        self.assertEqual(outputs[2], "")            # not on the remote yet
        self.assertTrue(outputs[4].startswith(commit), outputs[4])   # read back from the remote
        self.assertEqual(git(work, "rev-parse", f"{tag}^{{commit}}"), commit)    # the local tag is still there

    def test_deleting_the_tag_before_the_push_is_the_fault_the_sequence_avoids(self):
        work = self.tmp / "w2"
        work.mkdir()
        git(work, "init", "-q")
        (work / "f").write_text("x")
        git(work, "add", "f")
        git(work, "commit", "-q", "-m", "c")
        git(work, "init", "-q", "--bare", str(self.tmp / "r2.git"))
        git(work, "remote", "add", "origin", str(self.tmp / "r2.git"))
        r = subprocess.run(["git", "push", "origin", "refs/tags/nope"], cwd=work, capture_output=True, text=True, env={"PATH": "/usr/bin:/bin", **GIT_ENV})
        self.assertNotEqual(r.returncode, 0)

    def test_the_instructions_keep_the_tag_until_it_is_pushed(self):
        text = (ROOT / "candidates" / "README.md").read_text(encoding="utf-8")
        self.assertIn("only if the build fails", text)
        self.assertIn("at most three tags", text)


class ReleaseNotes(unittest.TestCase):
    PAIR = re.compile(r"`([^`]+)`, SHA-256 `([0-9a-f]{64})`")

    @staticmethod
    def current_candidates(packages):
        """Entries that are candidates now: an -rc.N version that is not published."""
        return [p for p in packages if "-rc." in p["version"] and p.get("published") is not True]

    @staticmethod
    def missing_notes(packages, have):
        return sorted(f"{p['tag']}.md" for p in ReleaseNotes.current_candidates(packages) if f"{p['tag']}.md" not in have)

    def candidates(self):
        return self.current_candidates(json.loads((ROOT / "releases.json").read_text(encoding="utf-8"))["packages"])

    def test_every_current_candidate_has_notes(self):
        have = {f.name for f in (ROOT / "docs" / "release-notes").glob("*.md")}
        self.assertEqual(self.missing_notes(json.loads((ROOT / "releases.json").read_text(encoding="utf-8"))["packages"], have), [])

    def test_a_candidate_that_graduates_needs_no_notes_and_its_old_notes_may_stay(self):
        packages = json.loads((ROOT / "releases.json").read_text(encoding="utf-8"))["packages"]
        have = {f"{p['tag']}.md" for p in packages if "-rc." in p["version"]}
        self.assertTrue(have)
        n0 = len(self.current_candidates(packages))
        finance = next(p for p in packages if p["id"] == "finance")
        finance.update(version="1.2.0", tag="finance-v1.2.0", status="released", published=True)
        finance.pop("last_published", None)
        self.assertEqual(self.missing_notes(packages, have), [])                       # the old notes stay, none is demanded
        self.assertEqual(len(self.current_candidates(packages)), n0 - 1)               # the count follows the registry, it is not a fixed number
        self.assertNotIn("finance", [p["id"] for p in self.current_candidates(packages)])
        self.assertEqual(self.missing_notes(packages, have - {"coding-v8.1.0-rc.1.md"}), ["coding-v8.1.0-rc.1.md"])

    def test_each_note_has_the_sections_a_business_owner_needs(self):
        for p in self.candidates():
            with self.subTest(p["id"]):
                text = (ROOT / "docs" / "release-notes" / f"{p['tag']}.md").read_text(encoding="utf-8")
                self.assertTrue(text.startswith(f"# "), text[:40])
                self.assertIn(p["version"], text.splitlines()[0])
                self.assertIn("not a release and not certified", text)
                heads = re.findall(r"(?m)^## (.+)$", text)
                base = ["What is new", "Who should take it", "How to go back", "What is not tested", "Scripts that changed"]
                self.assertIn(heads, (base, base[:1] + ["What gets stricter"] + base[1:]))
                if "What gets stricter" in heads:
                    strict = text.split("## What gets stricter\n", 1)[1].split("\n## ", 1)[0]
                    self.assertTrue(1 <= len([l for l in strict.splitlines() if l.strip()]) <= 6)
                new = text.split("## What is new\n", 1)[1].split("\n## ", 1)[0]
                bullets = [l for l in new.splitlines() if l.strip()]
                self.assertTrue(1 <= len(bullets) <= 8, f"{len(bullets)} lines")
                self.assertTrue(all(l.startswith("- ") for l in bullets), bullets)
                back = text.split("## How to go back\n", 1)[1].split("\n## ", 1)[0]
                last = p["last_published"]
                for needle in (last["asset"]["name"], last["asset"]["sha256"], last["release_url"]):
                    self.assertIn(needle, back)
                if p["id"] not in ("coding", "gtm"):
                    self.assertIn("No real business", text.split("## What is not tested\n", 1)[1])

    def test_every_script_checksum_in_a_note_is_that_of_the_file(self):
        for p in self.candidates():
            with self.subTest(p["id"]):
                text = (ROOT / "docs" / "release-notes" / f"{p['tag']}.md").read_text(encoding="utf-8")
                section = text.split("## Scripts that changed\n", 1)[1]
                pairs = self.PAIR.findall(section)
                for path, digest in pairs:
                    f = ROOT / "recipes" / path[len("RECIPES/"):] if path.startswith("RECIPES/") else ROOT / p["path"] / path
                    self.assertTrue(f.is_file(), f"{path} is not a file")
                    self.assertEqual(hashlib.sha256(f.read_bytes()).hexdigest(), digest, path)
                self.assertTrue(pairs, "a note names no script")
                said = re.search(r"Scripts[^.\n]* listed at the end: (\d+)", text)
                self.assertTrue(said, "a note does not say how many scripts it lists")
                self.assertEqual(int(said.group(1)), len(pairs), f"{p['id']}: the note says {said.group(1)}, lists {len(pairs)}")

    def test_the_change_logs_checksums_are_those_of_the_files_too(self):
        for p in self.candidates():
            with self.subTest(p["id"]):
                log = (ROOT / p["path"] / "CHANGELOG.md").read_text(encoding="utf-8")
                entry = log[log.index(p["version"]):]
                nxt = [i for i in (entry.find("\nVersion v", 10), entry.find("\n#### v", 10), entry.find("\n## v", 10)) if i > 0]
                for path, digest in self.PAIR.findall(entry[:min(nxt)] if nxt else entry):
                    f = ROOT / "recipes" / path[len("RECIPES/"):] if path.startswith("RECIPES/") else ROOT / p["path"] / path
                    if f.is_file():
                        self.assertEqual(hashlib.sha256(f.read_bytes()).hexdigest(), digest, path)

    def test_the_candidate_zips_carry_every_recipe_they_point_to(self):
        """Every ZIP of a candidate holds each shared recipe that its text names, copywriting among them."""
        known = {d.name for d in (ROOT / "recipes").iterdir() if d.is_dir()}
        for p in self.candidates():
            with self.subTest(p["id"]):
                reg = next(r for r in json.loads((ROOT / "packages.json").read_text(encoding="utf-8"))["packages"] if r["id"] == p["id"])
                recipes, errs = package_release.package_recipes(ROOT, p, reg)
                self.assertEqual(errs, [])
                self.assertLessEqual(set(reg.get("recipes", [])), set(recipes))
                if "copywriting" in reg.get("recipes", []):
                    self.assertIn("copywriting", recipes)
                named = set()
                for f in (ROOT / p["path"]).rglob("*.md"):
                    named |= set(re.findall(r"(?:\.\./)+recipes/([a-z0-9-]+)/", f.read_text(encoding="utf-8"))) & known
                self.assertEqual(named - set(recipes), set())


if __name__ == "__main__":
    unittest.main()
