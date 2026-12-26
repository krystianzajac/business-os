"""The hosted workflows' own shell steps, taken out of the workflow files and really run.

A required step must not turn green by doing nothing: an empty list of packages, a skipped offline test that nobody listed,
an output that is missing or empty. Each case starts from the smallest state, and each failing case has a twin that passes
today, so that a step which can never pass is noticed.

Run: python3 -I -m unittest discover -s tests -p test_workflow_steps.py
"""
import json
import os
import re
import shutil
import stat
import subprocess
import sys
import tempfile
import unittest
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
VALIDATE = (ROOT / ".github" / "workflows" / "validate.yml").read_text(encoding="utf-8")
RELEASE = (ROOT / ".github" / "workflows" / "release.yml").read_text(encoding="utf-8")
GIT_ENV = {"GIT_CONFIG_NOSYSTEM": "1", "GIT_CONFIG_GLOBAL": os.devnull, "GIT_TERMINAL_PROMPT": "0"}


def step_script(workflow: str, name: str) -> str:
    """The shell of one step, as the runner would run it: a block (`run: |`) or a single line."""
    i = workflow.index(f"- name: {name}\n")
    m = re.compile(r"^( +)run: (.*)$", re.M).search(workflow, i)
    indent, rest = len(m.group(1)), m.group(2)
    if rest != "|":
        return rest
    out = []
    for line in workflow[m.end() + 1:].split("\n"):
        if line.strip() and len(line) - len(line.lstrip()) <= indent:
            break
        out.append(line[indent + 2:])
    return "\n".join(out)


def bash(script: str, cwd: Path, env: dict, path: str = "/usr/bin:/bin") -> subprocess.CompletedProcess:
    return subprocess.run(["bash", "-e", "-c", script], cwd=cwd, capture_output=True, text=True,
                          env={"PATH": path, "HOME": str(cwd), **GIT_ENV, **env})


class Scratch(unittest.TestCase):
    def setUp(self):
        self.tmp = Path(tempfile.mkdtemp(prefix="wf-steps-"))
        self.addCleanup(shutil.rmtree, self.tmp, ignore_errors=True)


class ReleasePackagesLoop(Scratch):
    """validate.yml, "Release packages build and re-verify": one dry-run build for each package in the two registries."""

    STEP = "Release packages build and re-verify"

    def make(self, releases, packages, fail_on=None):
        (self.tmp / "scripts").mkdir(exist_ok=True)
        stub = self.tmp / "scripts" / "package_release.py"
        stub.write_text("import sys\nopen('calls.txt', 'a').write(sys.argv[1] + '\\n')\nsys.exit(1 if sys.argv[1] == %r else 0)\n" % fail_on)
        (self.tmp / "releases.json").write_text(json.dumps(releases))
        (self.tmp / "packages.json").write_text(json.dumps(packages))

    def run_step(self):
        run = bash(step_script(VALIDATE, self.STEP), self.tmp, {"RUNNER_TEMP": str(self.tmp)})
        calls = (self.tmp / "calls.txt").read_text().split() if (self.tmp / "calls.txt").exists() else []
        return run, calls

    def registries(self):
        return (json.loads((ROOT / "releases.json").read_text()), json.loads((ROOT / "packages.json").read_text()))

    def test_every_listed_package_is_built_and_the_step_passes(self):
        releases, packages = self.registries()
        self.make(releases, packages)
        run, calls = self.run_step()
        self.assertEqual(run.returncode, 0, run.stdout + run.stderr)
        want = [p["id"] for p in releases["packages"]] + [p["id"] for p in packages["packages"]
                                                          if p["type"] == "playbook" and p["status"] == "candidate" and p.get("manifest")]
        self.assertEqual(calls, want)
        self.assertGreater(len(calls), 5)

    def test_an_empty_list_of_packages_fails(self):
        self.make({"packages": []}, {"packages": []})
        run, calls = self.run_step()
        self.assertNotEqual(run.returncode, 0)
        self.assertEqual(calls, [])

    def test_one_failing_build_fails_the_step_whichever_package_it_is(self):
        releases, packages = self.registries()
        first = releases["packages"][0]["id"]
        self.make(releases, packages, fail_on=first)
        run, calls = self.run_step()
        self.assertNotEqual(run.returncode, 0)
        self.assertEqual(calls, [first])

    def test_a_registry_that_cannot_be_read_fails_before_any_build(self):
        releases, packages = self.registries()
        self.make(releases, packages)
        (self.tmp / "releases.json").unlink()
        run, calls = self.run_step()
        self.assertNotEqual(run.returncode, 0)
        self.assertEqual(calls, [])


class EveryLoopOverAListChecksTheList(unittest.TestCase):
    """A `for x in $list` whose list was made by an earlier command needs `test -n "$list"` before it, in the same step."""

    LOOP = re.compile(r'for \w+ in \$(\w+)\b')

    @staticmethod
    def run_blocks(workflow: str):
        for m in re.finditer(r"^( +)run: \|\n((?:\1  .*\n|\n)+)", workflow, re.M):
            yield m.group(2)

    def gaps(self, workflow: str):
        found = []
        for block in self.run_blocks(workflow):
            for m in self.LOOP.finditer(block):
                if not re.search(r'test -n "\$%s"' % m.group(1), block[:m.start()]):
                    found.append(m.group(1))
        return found

    def test_no_loop_in_either_workflow_runs_over_a_list_nobody_checked(self):
        self.assertEqual(self.gaps(VALIDATE), [])
        self.assertEqual(self.gaps(RELEASE), [])
        self.assertTrue(any(self.LOOP.search(b) for b in self.run_blocks(VALIDATE)), "the check must see a loop to be able to fail")

    def test_the_check_finds_the_loop_when_its_guard_is_removed(self):
        self.assertEqual(self.gaps(VALIDATE.replace('          test -n "$ids"\n          for p in $ids;', '          for p in $ids;')), ["ids"])


class PackageOfflineTests(Scratch):
    """validate.yml, "Coding playbook offline tests": scripts/package_tests.py counts skips and fails on one nobody listed."""

    STEP = "Coding playbook offline tests (empty environment)"

    def make(self, **files):
        pkg = self.tmp / "playbooks" / "coding"
        (pkg / "CONTROL" / "tests").mkdir(parents=True, exist_ok=True)
        (self.tmp / "scripts").mkdir(exist_ok=True)
        shutil.copy2(ROOT / "scripts" / "package_tests.py", self.tmp / "scripts" / "package_tests.py")
        for name, body in files.items():
            (pkg / "CONTROL" / "tests" / name).write_text(body)
        return pkg

    def run_step(self, pkg):
        return bash(step_script(VALIDATE, self.STEP), pkg, {"RUNNER_TEMP": str(self.tmp)})

    OK = "import unittest\nclass T(unittest.TestCase):\n    def test_a(self):\n        self.assertTrue(True)\n"

    def test_a_package_whose_tests_all_pass_is_green_and_the_step_shows_the_counts(self):
        run = self.run_step(self.make(**{"test_ok.py": self.OK}))
        self.assertEqual(run.returncode, 0, run.stdout + run.stderr)
        self.assertIn("1 tests executed, 0 skipped, 0 failed", run.stdout)

    def test_a_skip_that_is_not_on_the_list_fails_and_is_named_with_its_reason(self):
        body = self.OK + "    def test_b(self):\n        self.skipTest('no such tool here')\n"
        run = self.run_step(self.make(**{"test_skip.py": body}))
        self.assertNotEqual(run.returncode, 0)
        self.assertIn("SKIPPED test_skip.T.test_b: no such tool here (NOT ON THE LIST)", run.stdout)
        self.assertIn("1 tests executed, 1 skipped", run.stdout)

    def test_a_skip_on_the_list_passes_and_is_still_shown(self):
        body = ("import unittest\nclass CopiesReportTests(unittest.TestCase):\n    def test_a(self):\n        pass\n"
                "    def test_project_dir_with_different_capitalisation_is_protected(self):\n        self.skipTest('this volume is case-sensitive')\n")
        run = self.run_step(self.make(**{"test_copies_report.py": body}))
        self.assertEqual(run.returncode, 0, run.stdout + run.stderr)
        self.assertIn("(allowed: ", run.stdout)

    def test_a_skipped_class_is_a_skip_nobody_listed(self):
        body = "import unittest\nclass T(unittest.TestCase):\n    def test_a(self):\n        pass\nT = unittest.skip('whole class')(T)\n"
        run = self.run_step(self.make(**{"test_ok.py": self.OK, "test_class.py": body}))
        self.assertNotEqual(run.returncode, 0)
        self.assertIn("NOT ON THE LIST", run.stdout)

    def test_a_run_that_executed_nothing_fails(self):
        body = "import unittest\nclass T(unittest.TestCase):\n    def test_a(self):\n        pass\nT = unittest.skip('x')(T)\n"
        run = self.run_step(self.make(**{"test_all_skipped.py": body}))
        self.assertNotEqual(run.returncode, 0)
        self.assertIn("RESULT FAIL", run.stdout)

    def test_a_folder_with_no_test_at_all_fails(self):
        run = self.run_step(self.make())
        self.assertNotEqual(run.returncode, 0)
        self.assertIn("RESULT FAIL", run.stdout)

    def test_a_failing_test_fails(self):
        run = self.run_step(self.make(**{"test_bad.py": self.OK + "    def test_b(self):\n        self.assertTrue(False)\n"}))
        self.assertNotEqual(run.returncode, 0)

    def counted(self, body, allow=None):
        pkg = self.make(**{"test_sub.py": body})
        cmd = [sys.executable, "-I", "-B", str(self.tmp / "scripts" / "package_tests.py"), "CONTROL/tests"]
        if allow:
            cmd += ["--allow", allow]
        return subprocess.run(cmd, cwd=pkg, capture_output=True, text=True)

    SUBS = ("import unittest\nclass T(unittest.TestCase):\n    def test_m(self):\n        for i in (0, 1):\n            with self.subTest(i=i):\n"
            "                %s\n")

    def test_one_passing_and_one_skipped_subtest_is_one_executed_test(self):
        body = self.SUBS % "self.skipTest('second') if i else self.assertTrue(True)"
        run = self.counted(body, "test_sub.T.test_m=a subtest may skip here")
        self.assertEqual(run.returncode, 0, run.stdout + run.stderr)
        self.assertIn("1 tests executed, 1 skipped, 0 failed", run.stdout)

    def test_the_same_mixed_case_fails_when_the_skip_is_not_on_the_list(self):
        run = self.counted(self.SUBS % "self.skipTest('second') if i else self.assertTrue(True)")
        self.assertNotEqual(run.returncode, 0)
        self.assertIn("NOT ON THE LIST", run.stdout)
        self.assertIn("1 tests executed", run.stdout)

    def test_a_method_whose_every_subtest_is_skipped_executed_nothing(self):
        run = self.counted(self.SUBS % "self.skipTest('both')", "test_sub.T.test_m=listed")
        self.assertNotEqual(run.returncode, 0)
        self.assertIn("0 tests executed, 2 skipped", run.stdout)
        self.assertIn("no test was executed", run.stdout)

    def test_a_skip_in_setup_class_executes_nothing_and_a_listed_one_beside_a_real_test_still_counts_the_real_test(self):
        body = ("import unittest\nclass A(unittest.TestCase):\n    @classmethod\n    def setUpClass(cls):\n        raise unittest.SkipTest('no fixture')\n"
                "    def test_x(self):\n        pass\n"
                "class B(unittest.TestCase):\n    def test_y(self):\n        pass\n")
        run = self.counted(body, "setUpClass (test_sub.A)=a class may skip here")
        self.assertEqual(run.returncode, 0, run.stdout + run.stderr)
        self.assertIn("1 tests executed, 1 skipped", run.stdout)
        run = self.counted(body)
        self.assertNotEqual(run.returncode, 0)

    def test_a_skipped_method_is_not_executed_and_a_passing_one_beside_it_is(self):
        body = ("import unittest\nclass T(unittest.TestCase):\n    def test_a(self):\n        pass\n"
                "    def test_b(self):\n        self.skipTest('b')\n")
        run = self.counted(body, "test_sub.T.test_b=listed")
        self.assertEqual(run.returncode, 0, run.stdout + run.stderr)
        self.assertIn("1 tests executed, 1 skipped", run.stdout)

    KIND = "import unittest\nclass T(unittest.TestCase):\n%s"

    def kind(self, methods, allow=None):
        return self.counted(self.KIND % methods, allow)

    def test_each_kind_of_outcome_is_counted_as_unittest_reports_it(self):
        cases = (
            ("    def test_a(self):\n        pass\n", 0, "1 tests executed, 0 skipped, 0 failed (passed 1, failed 0, errors 0, expected failures 0, unexpected successes 0)"),
            ("    def test_a(self):\n        self.assertTrue(False)\n", 1, "1 tests executed, 0 skipped, 1 failed (passed 0, failed 1, errors 0, expected failures 0, unexpected successes 0)"),
            ("    def test_a(self):\n        raise RuntimeError('x')\n", 1, "1 tests executed, 0 skipped, 1 failed (passed 0, failed 0, errors 1, expected failures 0, unexpected successes 0)"),
            ("    @unittest.expectedFailure\n    def test_a(self):\n        self.assertTrue(False)\n", 0,
             "1 tests executed, 0 skipped, 0 failed (passed 0, failed 0, errors 0, expected failures 1, unexpected successes 0)"),
            ("    @unittest.expectedFailure\n    def test_a(self):\n        pass\n", 1,
             "1 tests executed, 0 skipped, 1 failed (passed 0, failed 0, errors 0, expected failures 0, unexpected successes 1)"),
        )
        for methods, code, line in cases:
            with self.subTest(line=line):
                run = self.kind(methods)
                self.assertEqual(run.returncode, code, run.stdout + run.stderr)
                self.assertIn(line, run.stdout)
                shutil.rmtree(self.tmp / "playbooks")

    def test_a_skipped_method_is_counted_as_skipped_and_not_executed(self):
        run = self.kind("    def test_a(self):\n        pass\n    def test_b(self):\n        self.skipTest('b')\n", "test_sub.T.test_b=listed")
        self.assertEqual(run.returncode, 0, run.stdout + run.stderr)
        self.assertIn("1 tests executed, 1 skipped, 0 failed (passed 1,", run.stdout)

    def test_a_mixed_run_adds_up_to_the_tests_unittest_ran(self):
        methods = ("    def test_p(self):\n        pass\n    def test_f(self):\n        self.assertTrue(False)\n"
                   "    def test_e(self):\n        raise RuntimeError('x')\n    @unittest.expectedFailure\n    def test_x(self):\n        self.assertTrue(False)\n"
                   "    @unittest.expectedFailure\n    def test_u(self):\n        pass\n    def test_s(self):\n        self.skipTest('s')\n")
        run = self.kind(methods, "test_sub.T.test_s=listed")
        self.assertEqual(run.returncode, 1)
        self.assertIn("Ran 6 tests", run.stderr)
        self.assertIn("5 tests executed, 1 skipped, 3 failed (passed 1, failed 1, errors 1, expected failures 1, unexpected successes 1)", run.stdout)
        self.assertNotIn("add up", run.stdout)

    def test_an_allowed_skip_needs_a_reason(self):
        pkg = self.make(**{"test_ok.py": self.OK})
        run = subprocess.run([sys.executable, "-I", "-B", str(self.tmp / "scripts" / "package_tests.py"), "CONTROL/tests", "--allow", "test_ok.T.test_a="],
                             cwd=pkg, capture_output=True, text=True)
        self.assertEqual(run.returncode, 2, run.stderr)

    def test_the_list_names_tests_that_exist_in_the_package(self):
        import importlib.util
        spec = importlib.util.spec_from_file_location("package_tests", ROOT / "scripts" / "package_tests.py")
        mod = importlib.util.module_from_spec(spec)
        spec.loader.exec_module(mod)
        self.assertTrue(mod.ALLOWED)
        for name, reason in mod.ALLOWED.items():
            module, cls, method = name.split(".")
            source = (ROOT / "playbooks" / "coding" / "CONTROL" / "tests" / f"{module}.py").read_text()
            self.assertRegex(source, r"class %s\b" % cls)
            self.assertIn(f"def {method}(", source)
            self.assertTrue(reason.strip())


class ReleaseSteps(Scratch):
    """release.yml: the event decides what a run is; an output that is missing or empty is an error, never a silent other mode."""

    def build(self, event, pkg, ver):
        work = self.tmp / f"build-{event}-{pkg or 'none'}-{ver or 'none'}"
        (work / "scripts").mkdir(parents=True)
        (work / "scripts" / "package_release.py").write_text(
            "import os, sys\nopen('calls.txt', 'a').write(' '.join(sys.argv[1:]) + '\\n')\nos.makedirs('dist', exist_ok=True)\n")
        run = bash(step_script(RELEASE, "Build and re-verify ZIP"), work, {"EVENT": event, "PKG": pkg, "VER": ver})
        calls = (work / "calls.txt").read_text().splitlines() if (work / "calls.txt").exists() else []
        return run, calls

    def resolve(self, event, tag, package):
        repo = self.tmp / f"repo-{event}"
        repo.mkdir()
        out = self.tmp / f"out-{event}"
        out.write_text("")
        run = bash(step_script(RELEASE, "Resolve package and version"), repo,
                   {"EVENT": event, "REF_NAME": tag, "INPUT_PACKAGE": package, "GITHUB_SHA": "0" * 40, "GITHUB_OUTPUT": str(out)})
        return run, dict(l.split("=", 1) for l in out.read_text().splitlines() if "=" in l)

    def draft(self, pkg, ver):
        work = self.tmp / f"draft-{pkg or 'none'}-{ver or 'none'}"
        (work / "dist").mkdir(parents=True)
        (work / "dist" / "Pack.zip").write_bytes(b"z")
        (work / "dist" / "Pack.zip.sha256").write_text("x  Pack.zip\n")
        (work / "notes").mkdir()
        bindir = work / "bin"
        bindir.mkdir()
        gh = bindir / "gh"
        gh.write_text("#!/bin/sh\necho called > gh-called.txt\n")
        gh.chmod(gh.stat().st_mode | stat.S_IXUSR)
        run = bash(step_script(RELEASE, "Create draft release"), work, {"GH_TOKEN": "t", "TAG": "x-v1.0.0", "PKG": pkg, "VER": ver,
                   "GITHUB_SHA": "0" * 40, "GITHUB_REPOSITORY": "o/r"}, path=f"{bindir}:/usr/bin:/bin")
        return run, (work / "gh-called.txt").exists()

    def notes(self, ver):
        work = self.tmp / f"notes-{ver or 'none'}"
        (work / "docs" / "release-notes").mkdir(parents=True)
        return bash(step_script(RELEASE, "Release notes of this tag"), work, {"TAG": "finance-v1.2.0", "VER": ver})

    def test_a_tag_push_with_package_and_version_is_a_real_build(self):
        run, calls = self.build("push", "coding", "8.1.0-rc.1")
        self.assertEqual(run.returncode, 0, run.stdout + run.stderr)
        self.assertEqual(calls, ["coding --out dist --expect-version 8.1.0-rc.1"])

    def test_a_manual_run_is_a_dry_run_recognised_by_its_event(self):
        run, calls = self.build("workflow_dispatch", "coding", "")
        self.assertEqual(run.returncode, 0, run.stdout + run.stderr)
        self.assertEqual(calls, ["coding --out dist --dry-run"])

    def test_a_manual_run_stays_a_dry_run_even_if_a_version_is_present(self):
        run, calls = self.build("workflow_dispatch", "coding", "8.1.0")
        self.assertEqual(run.returncode, 0, run.stdout + run.stderr)
        self.assertEqual(calls, ["coding --out dist --dry-run"])

    def test_a_tag_push_without_a_version_is_an_error_and_no_dry_run_stands_in(self):
        run, calls = self.build("push", "coding", "")
        self.assertNotEqual(run.returncode, 0)
        self.assertEqual(calls, [])

    def test_a_missing_package_is_an_error_on_either_event(self):
        for event, ver in (("push", "8.1.0"), ("workflow_dispatch", "")):
            run, calls = self.build(event, "", ver)
            self.assertNotEqual(run.returncode, 0, event)
            self.assertEqual(calls, [], event)

    def test_any_other_event_is_an_error(self):
        for event in ("pull_request", "schedule", ""):
            run, calls = self.build(event, "coding", "8.1.0")
            self.assertNotEqual(run.returncode, 0, event)
            self.assertEqual(calls, [], event)

    def test_the_resolve_step_gives_a_manual_run_its_package_and_an_empty_version(self):
        run, got = self.resolve("workflow_dispatch", "main", "coding")
        self.assertEqual(run.returncode, 0, run.stdout + run.stderr)
        self.assertEqual(got, {"package": "coding", "version": ""})

    def test_the_resolve_step_refuses_a_manual_run_without_a_package_and_any_other_event(self):
        self.assertNotEqual(self.resolve("workflow_dispatch", "main", "")[0].returncode, 0)
        run, got = self.resolve("pull_request", "main", "coding")
        self.assertNotEqual(run.returncode, 0)
        self.assertIn("unexpected event", run.stdout)
        self.assertEqual(got, {})

    def test_the_notes_step_needs_the_version_it_is_given(self):
        self.assertEqual(self.notes("1.2.0").returncode, 0)
        self.assertNotEqual(self.notes("").returncode, 0)

    def test_the_draft_step_creates_a_draft_only_when_package_and_version_are_there(self):
        run, called = self.draft("coding", "8.0.1")
        self.assertEqual(run.returncode, 0, run.stdout + run.stderr)
        self.assertTrue(called)
        for pkg, ver in (("coding", ""), ("", "8.0.1")):
            run, called = self.draft(pkg, ver)
            self.assertNotEqual(run.returncode, 0, (pkg, ver))
            self.assertFalse(called, (pkg, ver))

    def test_what_can_publish_is_unchanged(self):
        """The only command that creates anything is the draft, only on a tag push, only in the job that already had the permission."""
        self.assertEqual(RELEASE.count("gh release create"), 1)
        self.assertIn('gh release create "$TAG" dist/* --repo "$GITHUB_REPOSITORY" --draft --verify-tag "${flags[@]}"', RELEASE)
        self.assertEqual(RELEASE.count("contents: write"), 1)
        self.assertEqual(RELEASE.count("permissions:"), 2)
        self.assertNotIn("--latest=true", RELEASE)
        self.assertNotRegex(RELEASE, r"gh release (edit|publish)")
        draft_job = RELEASE[RELEASE.index("  draft-release:"):]
        self.assertIn("if: github.event_name == 'push'", draft_job.split("steps:")[0])
        for line in RELEASE.splitlines() + VALIDATE.splitlines():
            if "uses:" in line:
                self.assertRegex(line, r"@[0-9a-f]{40} # v", line)


if __name__ == "__main__":
    unittest.main()
