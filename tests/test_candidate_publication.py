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
import shutil
import stat
import subprocess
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
import check_versions  # noqa: E402
import invented_repo as ir  # noqa: E402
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


class Fixture(Scratch):
    """An invented repository (tests/invented_repo.py): the numbers and the registries are the test's own, never the live ones."""

    RECIPES = ("alpha", "beta")
    TAG = "sample-v1.2.0-rc.1"

    def setUp(self):
        super().setUp()
        patcher = mock.patch.dict(os.environ, ir.GIT_ENV)
        patcher.start()
        self.addCleanup(patcher.stop)
        self.root = ir.make_repo(self.tmp / "repo", recipes=self.RECIPES)
        self.handed = ir.git(self.root, "rev-parse", "HEAD")

    def commit(self, message):
        ir.git(self.root, "add", "-A")
        ir.git(self.root, "commit", "-q", "-m", message)
        return ir.git(self.root, "rev-parse", "HEAD")

    def edit(self, name, fn):
        f = self.root / name
        d = json.loads(f.read_text(encoding="utf-8"))
        fn(next(p for p in d["packages"] if p["id"] == "sample"))
        f.write_text(json.dumps(d, indent=2), encoding="utf-8")

    def append(self, rel, text="\nOne more line.\n"):
        with (self.root / rel).open("a", encoding="utf-8") as f:
            f.write(text)


class CandidateTagBuild(Fixture):
    """package_release.py on the invented repository: the real checks, the test's own unpublished number."""

    RECIPES = ()          # a built recipe needs the full recipe header; the version checks of Record do not

    def setUp(self):
        super().setUp()
        self.out = self.tmp / "out"

    def build(self, *extra, tagged=True):
        if tagged and not ir.git(self.root, "tag", "--list", self.TAG):
            ir.git(self.root, "tag", self.TAG)
        buf = io.StringIO()
        with redirect_stdout(buf):
            code = package_release.main(["sample", "--root", str(self.root), "--out", str(self.out), "--commit", ir.git(self.root, "rev-parse", "HEAD"), *extra])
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
        with zipfile.ZipFile(next(self.out.glob("*.zip"))) as zf:
            source = zf.read(next(n for n in zf.namelist() if n.endswith("/SOURCE.txt"))).decode("utf-8")
        self.assertIn("Release candidate tag: sample-v1.2.0-rc.1.", source)
        self.assertIn("not certified", source)
        self.assertNotIn("Candidate: not released, no release tag", source)
        self.assertIn("Version: 1.2.0-rc.1", source)

    def test_without_the_version_the_release_build_still_refuses_a_candidate(self):
        self.refused(2, "--dry-run")

    def test_the_candidate_mode_is_unchanged(self):
        code, out = self.build("--dry-run", tagged=False)
        self.assertEqual(code, 0, out)
        self.assertIn("DRY RUN PASS", out)

    def test_every_wrong_version_is_refused_and_nothing_is_written(self):
        for ver in ("1.2.0-rc", "1.2.0-rc.0", "1.2.0-rc.1.2", "1.2.0-beta", "1.2.0-rc.2", "1.2.0", "1.2-rc.1", "1.1.1-rc.1", "1.1.1"):
            with self.subTest(version=ver):
                self.refused(1, "does not match pinned version", "--expect-version", ver)

    def test_a_candidate_tag_for_a_released_version_is_refused(self):
        """The entry is the released 1.1.1: the same candidate tag names a number that was released."""
        def release(p):
            p.update(version="1.1.1", status="released", published=True, tag="sample-v1.1.1")
            p.pop("last_published")
        self.edit("releases.json", release)
        self.refused(1, "does not match pinned version", "--expect-version", "1.1.1-rc.1")

    def test_a_published_entry_that_carries_rc_is_refused(self):
        self.edit("releases.json", lambda p: p.update(published=True, status="released"))
        self.refused(2, "must say 'release prepared' and not published", "--expect-version", "1.2.0-rc.1")

    def test_a_registry_that_says_candidate_is_refused(self):
        self.edit("packages.json", lambda p: p.update(status="candidate"))
        self.refused(2, "packages.json must say 'release prepared'", "--expect-version", "1.2.0-rc.1")

    def test_a_released_version_whose_registry_says_candidate_is_refused(self):
        def release(p):
            p.update(version="1.2.0", status="released", published=True)
            p.pop("last_published")
        self.edit("releases.json", release)
        self.edit("packages.json", lambda p: p.update(version="1.2.0", status="candidate"))
        self.refused(1, "packages.json says 'candidate'", "--expect-version", "1.2.0")

    def test_a_number_that_was_handed_out_is_not_built_again(self):
        self.edit("releases.json", lambda p: p.update(candidate_release={"tag": self.TAG}))
        self.refused(2, "handed out already", "--expect-version", "1.2.0-rc.1")


class Record(Fixture):
    """check_versions.py on the invented repository's own history: the candidate_release record and the fixed number."""

    def setUp(self):
        super().setUp()
        ir.git(self.root, "tag", self.TAG, self.handed)
        self.record = {"version": "1.2.0-rc.1", "tag": self.TAG, "release_url": f"{ir.REPOSITORY}/releases/tag/{self.TAG}",
                       "release_date": "2026-12-26", "commit": self.handed, "asset": {"name": "Sample-playbook-v1.2.0-rc.1.zip", "sha256": "a" * 64}}
        self.set_record(self.record)
        self.append("README.md", f"\nPublished candidate: {self.TAG}\n")
        self.commit("record")

    def set_record(self, record, **entry):
        def update(p):
            p.update(entry)
            if record is None:
                p.pop("candidate_release", None)
            else:
                p["candidate_release"] = record
        self.edit("releases.json", update)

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

    def test_a_recorded_candidate_passes_says_what_it_cannot_see_and_is_still_not_released(self):
        code, out = self.check()
        self.assertEqual(code, 0, out)
        self.assertIn("NOTE tags as of this checkout", out)
        d = json.loads((self.root / "releases.json").read_text(encoding="utf-8"))
        self.assertFalse(d["packages"][0]["published"])
        self.assertEqual(d["packages"][0]["status"], "release prepared")

    def test_a_file_of_the_package_changed_after_the_hand_out_fails(self):
        self.append("playbooks/sample/KNOWN_LIMITS.md")
        self.commit("change")
        self.fails("its number is fixed: playbooks/sample/KNOWN_LIMITS.md")

    def test_the_same_change_not_yet_committed_fails_too(self):
        self.append("playbooks/sample/KNOWN_LIMITS.md")
        self.fails("playbooks/sample/KNOWN_LIMITS.md")

    def test_a_new_file_in_the_package_fails(self):
        (self.root / "playbooks/sample/NEW.md").write_text("new\n")
        self.fails("playbooks/sample/NEW.md")

    def test_the_change_log_is_a_file_of_the_package_too(self):
        self.append("playbooks/sample/CHANGELOG.md")
        self.commit("change")
        self.fails("playbooks/sample/CHANGELOG.md")

    def test_a_recipe_the_zip_carries_fails_and_one_it_does_not_carry_passes(self):
        self.append("recipes/alpha/RECIPE.md")
        self.commit("recipe")
        self.fails("recipes/alpha/RECIPE.md")
        ir.git(self.root, "reset", "-q", "--hard", "HEAD~1")
        self.append("recipes/not-in-the-list.md")
        self.passes()

    def test_a_licence_file_changed_fails(self):
        self.append("DISCLAIMER.md")
        self.commit("licence")
        self.fails("DISCLAIMER.md")

    def test_files_outside_the_package_may_change(self):
        (self.root / "docs").mkdir()
        (self.root / "docs" / "x.md").write_text("x\n")
        self.append("README.md")
        self.commit("elsewhere")
        self.passes()

    def test_a_malformed_record_is_refused(self):
        cases = {
            "version": dict(self.record, version="1.2.0-rc.0"),
            "tag": dict(self.record, tag="sample-v1.2.0"),
            "release_url": dict(self.record, release_url="https://example.invalid/x"),
            "release_date": dict(self.record, release_date="26 December"),
            "commit": dict(self.record, commit="abc"),
            "asset sha": dict(self.record, asset={"name": self.record["asset"]["name"], "sha256": "xyz"}),
            "asset name": dict(self.record, asset={"name": "Sample.zip", "sha256": "a" * 64}),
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

    def test_the_readme_must_name_the_whole_tag_not_a_longer_one_that_starts_with_it(self):
        for longer in ("0", ".1", "9"):
            (self.root / "README.md").write_text(f"{self.TAG}{longer} is out\n")
            self.fails(f"README.md does not name {self.TAG}")
        (self.root / "README.md").write_text(f"Candidate {self.TAG}, then more. See {self.TAG}.\n")
        self.passes()

    def test_a_record_that_names_another_commit_than_its_tag_fails(self):
        self.set_record(dict(self.record, commit="1" * 40))
        self.fails("is not the commit tag")

    def test_a_tag_that_moved_fails_and_one_where_it_was_passes(self):
        ir.git(self.root, "tag", "-f", self.TAG, "HEAD")
        self.fails("is not the commit tag")
        ir.git(self.root, "tag", "-f", self.TAG, self.handed)
        self.passes()

    def test_losing_the_record_at_the_same_version_does_not_unfreeze_the_package(self):
        self.set_record(None)
        self.fails(f"tag {self.TAG} exists, but releases.json sample has no candidate_release")
        self.append("playbooks/sample/KNOWN_LIMITS.md")
        self.commit("change")
        self.fails("its number is fixed: playbooks/sample/KNOWN_LIMITS.md")

    def test_a_changed_recipe_list_fails_even_when_the_files_did_not_change(self):
        self.edit("packages.json", lambda p: p.update(recipes=["alpha"]))
        self.commit("recipe list")
        self.fails("the recipe list differs from tag")

    def test_a_changed_package_path_fails(self):
        self.edit("packages.json", lambda p: p.update(path="playbooks/elsewhere"))
        self.commit("path")
        self.fails("but tag sample-v1.2.0-rc.1 holds it at 'playbooks/sample'")

    def test_a_record_without_its_tag_fails(self):
        ir.git(self.root, "tag", "-d", self.TAG)
        self.fails(f"tag {self.TAG} does not exist here")

    def test_tags_that_were_not_fetched_are_an_error_not_a_pass(self):
        ir.git(self.root, "tag", "-d", "sample-v1.1.1")
        self.fails("the tags were not fetched")

    def test_a_shallow_clone_is_an_error_not_a_pass(self):
        shallow = self.tmp / "shallow"
        ir.git(self.tmp, "clone", "-q", "--depth", "1", f"file://{self.root}", str(shallow))
        self.root = shallow
        self.fails("a shallow clone has no tags")

    def test_a_git_lookup_that_fails_is_an_error(self):
        (self.root / ".git" / "HEAD").write_text("garbage\n")
        self.fails("Git cannot read this checkout")

    def test_a_genuine_step_to_the_next_candidate_starts_free(self):
        """rc.2 has no tag yet: the package may change, the old record is gone, and no freeze message names it."""
        self.append("playbooks/sample/KNOWN_LIMITS.md")
        self.set_record(None, version="1.2.0-rc.2", tag="sample-v1.2.0-rc.2")
        self.commit("rc.2")
        code, out = self.check()
        for freeze in ("its number is fixed", "does not exist here", "exists, but", "is not the commit tag", "recipe list differs"):
            self.assertNotIn(freeze, out)
        self.assertNotIn("candidate_release", out)

    def test_a_candidate_that_became_a_final_release_is_no_longer_frozen(self):
        def release(p):
            p.update(version="1.2.0", status="released", published=True, tag="sample-v1.2.0")
            p.pop("candidate_release", None)
            p.pop("last_published", None)
        self.edit("releases.json", release)
        self.append("playbooks/sample/KNOWN_LIMITS.md")
        self.commit("final")
        code, out = self.check()
        for freeze in ("its number is fixed", "exists, but", "candidate_release"):
            self.assertNotIn(freeze, out)

    def test_the_first_hand_out_is_recorded_through_the_checks(self):
        """From a state with the tag and no record, one change that adds the record and the README line passes."""
        self.set_record(None)
        self.fails("has no candidate_release")
        self.set_record(self.record)
        self.passes()


class PublishedInstructions(unittest.TestCase):
    def test_the_instructions_name_the_program_and_keep_the_limits(self):
        text = (ROOT / "candidates" / "README.md").read_text(encoding="utf-8")
        self.assertIn("scripts/hand_out_candidate.py", text)
        self.assertIn("at most three tags", text)
        self.assertNotIn("git tag -d", text)       # no hand-typed deletion step: the program removes only a tag it made
        header = (ROOT / "scripts" / "hand_out_candidate.py").read_text(encoding="utf-8")
        for code in range(3, 13):
            self.assertRegex(header, rf"(?m)^\s+{code} ")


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
        """Its own data: three candidates, then one graduates, then another steps to rc.2. The live registry is not read."""
        def entry(pid, version, published=False):
            return {"id": pid, "version": version, "tag": f"{pid}-v{version}", "published": published}
        have = {"a-v1.0.0-rc.1.md", "b-v2.0.0-rc.1.md", "c-v3.0.0-rc.1.md"}
        packages = [entry("a", "1.0.0-rc.1"), entry("b", "2.0.0-rc.1"), entry("c", "3.0.0-rc.1"), entry("d", "4.0.0", True)]
        self.assertEqual(len(self.current_candidates(packages)), 3)
        self.assertEqual(self.missing_notes(packages, have), [])
        packages[0] = entry("a", "1.0.0", True)                                         # a graduates
        self.assertEqual([p["id"] for p in self.current_candidates(packages)], ["b", "c"])
        self.assertEqual(self.missing_notes(packages, have), [])                       # its old note stays, nothing is demanded for it
        packages[1] = entry("b", "2.0.0-rc.2")                                          # b steps to the next candidate
        self.assertEqual(self.missing_notes(packages, have), ["b-v2.0.0-rc.2.md"])    # the new number needs its own note
        self.assertEqual(self.missing_notes(packages, have | {"b-v2.0.0-rc.2.md"}), [])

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
                last = p.get("last_published")
                for needle in ((last["asset"]["name"], last["asset"]["sha256"], last["release_url"]) if last else ()):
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
