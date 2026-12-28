"""The split of tests/ over parallel jobs: every file in exactly one part, and a comparison that fails on any loss."""
import json
import re
import shutil
import subprocess
import sys
import tempfile
import unittest
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(ROOT / "scripts"))
import split_tests as st  # noqa: E402


def git(*args, cwd):
    subprocess.run(["git", *args], cwd=cwd, check=True, capture_output=True,
                   env={"PATH": "/usr/bin:/bin:/usr/local/bin:/opt/homebrew/bin", "HOME": str(cwd), "GIT_CONFIG_NOSYSTEM": "1",
                        "GIT_CONFIG_GLOBAL": "/dev/null"})


class Fixture(unittest.TestCase):
    def setUp(self):
        self.tmp = Path(tempfile.mkdtemp(prefix="split-"))
        self.addCleanup(shutil.rmtree, self.tmp)
        self.repo = self.tmp / "repo"
        (self.repo / "tests").mkdir(parents=True)
        for n in ("test_a.py", "test_b.py", "test_c.py", "test_d.py", "test_e.py"):
            (self.repo / "tests" / n).write_text("pass\n", encoding="utf-8")
        git("init", "-q", cwd=self.repo)
        git("add", ".", cwd=self.repo)
        self.rec = self.tmp / "rec"
        self.rec.mkdir()

    def write(self, part, of, files, name=None):
        (self.rec / (name or f"part-{part}.json")).write_text(
            json.dumps({"part": part, "of": of, "files": {f: {"tests": n, "seconds": 0.1} for f, n in files.items()}}), encoding="utf-8")

    def good(self, of=2):
        for i, files in enumerate(st.split(st.find_files(self.repo), of), 1):
            self.write(i, of, {f: 3 for f in files})

    def verify(self, of=2):
        out = subprocess.run([sys.executable, "-I", "-B", str(ROOT / "scripts/split_tests.py"), "verify", "--of", str(of),
                              "--records", str(self.rec), "--root", str(self.repo)], capture_output=True, text=True)
        return out.returncode, out.stdout + out.stderr


class Splitting(unittest.TestCase):
    def test_every_file_exactly_once_for_any_number_of_parts(self):
        files = [f"tests/test_{i}.py" for i in range(37)] + list(st.SLOW)
        for parts in range(1, 12):
            got = [f for p in st.split(files, parts) for f in p]
            self.assertEqual(sorted(got), sorted(set(files)), parts)
            self.assertEqual(len(got), len(set(got)))

    def test_more_parts_than_files_leaves_an_empty_part_and_no_failure(self):
        out = st.split(["tests/test_a.py", "tests/test_b.py"], 4)
        self.assertEqual(sum(1 for p in out if not p), 2)
        self.assertEqual(sorted(f for p in out for f in p), ["tests/test_a.py", "tests/test_b.py"])

    def test_a_new_file_lands_in_exactly_one_part_without_a_list_edit(self):
        files = st.find_files(ROOT)
        new = files + ["tests/test_brand_new_file.py"]
        out = st.split(new, 4)
        self.assertEqual(sum("tests/test_brand_new_file.py" in p for p in out), 1)
        self.assertEqual(sorted(f for p in out for f in p), sorted(new))

    def test_a_renamed_file_is_followed_and_the_split_is_stable(self):
        files = st.find_files(ROOT)
        renamed = [f if f != files[0] else "tests/test_renamed_elsewhere.py" for f in files]
        self.assertEqual(sorted(f for p in st.split(renamed, 3) for f in p), sorted(renamed))
        self.assertEqual(st.split(files, 3), st.split(list(reversed(files)), 3))

    def test_the_known_slow_files_are_spread_not_piled_into_one_part(self):
        parts = st.split(st.find_files(ROOT), 3)
        top = sorted(st.SLOW, key=st.SLOW.get, reverse=True)[:3]
        self.assertEqual(sorted(i for f in top for i, p in enumerate(parts) if f in p), [0, 1, 2])

    def test_the_real_folder_is_covered(self):
        got = [f for p in st.split(st.find_files(ROOT), 4) for f in p]
        self.assertEqual(sorted(got), st.find_files(ROOT))
        self.assertIn("tests/test_split_tests.py", got)

    def test_a_bad_part_number_is_refused(self):
        for part, of in ((0, 3), (4, 3), (1, 0)):
            with self.assertRaises(ValueError):
                st.part_files(part, of, ROOT)

    def test_no_part_of_the_real_folder_is_much_heavier_than_the_average(self):
        """The hosted parts have a time limit: with the weights as they are, the heaviest part stays within a quarter of the average or is one file that cannot be divided."""
        parts = len(re.search(r"^\s+part: \[([0-9, ]+)\]\s*$", (ROOT / ".github/workflows/validate.yml").read_text(encoding="utf-8"), re.M).group(1).split(","))
        got = st.split(st.find_files(ROOT), parts)
        load = [sum(st.SLOW.get(f, 1) for f in p) for p in got]
        self.assertLessEqual(max(load), max(1.25 * sum(load) / parts, max(st.SLOW.values())), load)

    def test_an_entry_of_the_slow_table_that_is_gone_is_harmless(self):
        self.assertEqual(sum(len(p) for p in st.split(["tests/test_x.py"], 3, slow={"tests/test_gone.py": 9})), 1)


class Comparison(Fixture):
    def test_all_parts_present_passes(self):
        self.good()
        rc, out = self.verify()
        self.assertEqual(rc, 0, out)

    def test_a_file_missing_from_every_part_is_named(self):
        self.good()
        rec = json.loads((self.rec / "part-1.json").read_text())
        gone = sorted(rec["files"])[0]
        del rec["files"][gone]
        (self.rec / "part-1.json").write_text(json.dumps(rec))
        rc, out = self.verify()
        self.assertEqual(rc, 1)
        self.assertIn("NOT RUN", out)
        self.assertIn(gone[len("tests/"):], out)

    def test_a_part_that_died_before_writing_its_record_fails(self):
        self.good()
        (self.rec / "part-2.json").unlink()
        rc, out = self.verify()
        self.assertEqual(rc, 1)
        self.assertIn("MISSING RECORD for part 2", out)
        self.assertIn("NOT RUN", out)

    def test_an_unreadable_record_fails(self):
        self.good()
        (self.rec / "part-1.json").write_text("{not json", encoding="utf-8")
        rc, out = self.verify()
        self.assertEqual(rc, 1)
        self.assertIn("UNREADABLE RECORD part-1.json", out)

    def test_an_empty_part_with_no_files_is_a_valid_record(self):
        for i, files in enumerate(st.split(st.find_files(self.repo), 8), 1):
            self.write(i, 8, {f: 1 for f in files})
        rc, out = self.verify(8)
        self.assertEqual(rc, 0, out)

    def test_the_same_record_twice_fails(self):
        self.good()
        shutil.copy(self.rec / "part-1.json", self.rec / "copy-of-part-1.json")
        rc, out = self.verify()
        self.assertEqual(rc, 1)
        self.assertIn("RECORD TWICE for part 1", out)

    def test_a_file_run_by_two_parts_fails(self):
        self.good()
        rec = json.loads((self.rec / "part-1.json").read_text())
        other = json.loads((self.rec / "part-2.json").read_text())
        other["files"].update({sorted(rec["files"])[0]: {"tests": 1, "seconds": 0}})
        (self.rec / "part-2.json").write_text(json.dumps(other))
        rc, out = self.verify()
        self.assertEqual(rc, 1)
        self.assertIn("RAN TWICE", out)

    def test_zero_tests_in_a_file_fails(self):
        self.good()
        rec = json.loads((self.rec / "part-1.json").read_text())
        rec["files"][sorted(rec["files"])[0]]["tests"] = 0
        (self.rec / "part-1.json").write_text(json.dumps(rec))
        rc, out = self.verify()
        self.assertEqual(rc, 1)
        self.assertIn("NO EXECUTED TEST", out)

    def test_a_record_from_a_different_split_fails(self):
        self.good()
        self.write(1, 3, {"tests/test_a.py": 1})
        rc, out = self.verify()
        self.assertEqual(rc, 1)
        self.assertIn("FOREIGN RECORD", out)

    def test_a_file_that_ran_but_is_not_tracked_fails(self):
        self.good()
        rec = json.loads((self.rec / "part-1.json").read_text())
        rec["files"]["tests/test_ghost.py"] = {"tests": 2, "seconds": 0}
        (self.rec / "part-1.json").write_text(json.dumps(rec))
        rc, out = self.verify()
        self.assertEqual(rc, 1)
        self.assertIn("RAN BUT NOT IN VERSION CONTROL", out)

    def test_no_records_at_all_is_not_a_pass(self):
        rc, out = self.verify()
        self.assertEqual(rc, 1, out)
        self.assertIn("MISSING RECORD", out)

    def test_a_new_tracked_file_that_no_part_ran_is_named(self):
        self.good()
        (self.repo / "tests" / "test_new.py").write_text("pass\n", encoding="utf-8")
        git("add", ".", cwd=self.repo)
        rc, out = self.verify()
        self.assertEqual(rc, 1)
        self.assertIn("test_new.py", out)


class Running(Fixture):
    def test_a_part_runs_its_files_and_writes_a_record_that_verifies(self):
        for n, body in (("test_a.py", 1), ("test_b.py", 2), ("test_c.py", 1), ("test_d.py", 1), ("test_e.py", 3)):
            (self.repo / "tests" / n).write_text(
                "import unittest\nclass T(unittest.TestCase):\n" + "".join(f"    def test_{i}(self): pass\n" for i in range(body)),
                encoding="utf-8")
        git("add", ".", cwd=self.repo)
        for part in (1, 2):
            rc = subprocess.run([sys.executable, "-I", "-B", str(ROOT / "scripts/split_tests.py"), "run", "--part", str(part), "--of", "2",
                                 "--out", str(self.rec / f"part-{part}.json"), "--root", str(self.repo)], capture_output=True, text=True)
            self.assertEqual(rc.returncode, 0, rc.stdout + rc.stderr)
        rc, out = self.verify()
        self.assertEqual(rc, 0, out)
        self.assertIn("8 tests", out)

    def test_a_failing_file_fails_the_part_and_is_absent_from_the_record(self):
        (self.repo / "tests" / "test_a.py").write_text(
            "import unittest\nclass T(unittest.TestCase):\n    def test_x(self): self.fail('no')\n", encoding="utf-8")
        rc = subprocess.run([sys.executable, "-I", "-B", str(ROOT / "scripts/split_tests.py"), "run", "--part", "1", "--of", "1",
                             "--out", str(self.rec / "part-1.json"), "--root", str(self.repo)], capture_output=True, text=True)
        self.assertEqual(rc.returncode, 1)
        self.assertNotIn("tests/test_a.py", json.loads((self.rec / "part-1.json").read_text())["files"])

    def test_the_folder_for_the_record_is_made_if_it_is_not_there(self):
        """A fresh runner has no such folder; without it the part would run its tests and then lose the record."""
        out = self.rec / "not" / "yet" / "part-1.json"
        rc = subprocess.run([sys.executable, "-I", "-B", str(ROOT / "scripts/split_tests.py"), "run", "--part", "1", "--of", "1",
                             "--out", str(out), "--root", str(self.repo)], capture_output=True, text=True)
        self.assertTrue(out.is_file(), rc.stdout + rc.stderr)


SCRIPT = str(ROOT / "scripts/split_tests.py")
BODY = "import unittest\nclass T(unittest.TestCase):\n{}"


def body(*methods):
    return BODY.format("".join(f"    {m}\n" for m in methods))


OK = "def test_ok(self): pass"
SKIP = "@unittest.skip('x')\n    def test_skipped(self): pass"
XFAIL = "@unittest.expectedFailure\n    def test_xfail(self): self.fail('known')"


class SkippedAndNested(Fixture):
    def put(self, rel, text):
        f = self.repo / "tests" / rel
        f.parent.mkdir(parents=True, exist_ok=True)
        f.write_text(text, encoding="utf-8")

    def commit(self):
        git("add", ".", cwd=self.repo)

    def run_part(self, part, of):
        return subprocess.run([sys.executable, "-I", "-B", SCRIPT, "run", "--part", str(part), "--of", str(of),
                               "--out", str(self.rec / f"part-{part}.json"), "--root", str(self.repo)], capture_output=True, text=True)

    def only(self, files):
        for f in (self.repo / "tests").glob("test_*.py"):
            f.unlink()
        for rel, text in files.items():
            self.put(rel, text)
        self.commit()

    def test_a_fully_skipped_file_fails_its_part_and_the_comparison(self):
        self.only({"test_a.py": body(OK), "test_b.py": body(SKIP)})
        r = self.run_part(1, 1)
        self.assertEqual(r.returncode, 1, r.stdout)
        self.assertIn("test_b.py", r.stdout.split("FAILED OR RAN NOTHING")[1])
        rc, out = self.verify(1)
        self.assertEqual(rc, 1)
        self.assertIn("NOT RUN", out)
        self.assertIn("test_b.py", out)

    def test_a_record_that_claims_a_skipped_only_file_fails_verify(self):
        self.only({"test_a.py": body(OK), "test_b.py": body(SKIP)})
        self.write(1, 1, {"tests/test_a.py": 1, "tests/test_b.py": 0})
        rc, out = self.verify(1)
        self.assertEqual(rc, 1)
        self.assertIn("NO EXECUTED TEST in 'tests/test_b.py'", out)

    def test_an_expected_failure_alone_is_not_an_executed_test(self):
        self.only({"test_a.py": body(XFAIL)})
        self.assertEqual(self.run_part(1, 1).returncode, 1)

    def test_a_skip_while_setting_up_is_an_event_and_not_a_test(self):
        head = "import unittest\nclass T(unittest.TestCase):\n    def test_ok(self): pass\n"
        late = "class U(unittest.TestCase):\n    @classmethod\n    def setUpClass(cls): raise unittest.SkipTest('x')\n    def test_u(self): pass\n"
        inner = "    def test_sub(self):\n        for i in range(3):\n            with self.subTest(i=i):\n                if i: self.skipTest('x')\n"
        for name, text, executed in (("a class", head + late, 1), ("subtests", head + inner, 2)):
            with self.subTest(name):
                self.only({"test_a.py": text})
                r = self.run_part(1, 1)
                self.assertEqual(r.returncode, 0, r.stdout)
                rec = json.loads((self.rec / "part-1.json").read_text())["files"]["tests/test_a.py"]
                self.assertEqual((rec["tests"], rec["skipped"]), (executed, 0))
                self.assertGreater(rec["other_skips"], 0)
                self.assertEqual(self.verify(1)[0], 0)
        self.only({"test_a.py": "import unittest\ndef setUpModule(): raise unittest.SkipTest('x')\n" + head.split("\n", 1)[1]})
        r = self.run_part(1, 1)
        self.assertEqual(r.returncode, 1, r.stdout)
        self.assertIn("0 executed", r.stdout)
        self.assertNotEqual(self.verify(1)[0], 0)  # nothing is recorded as run: not checked, which is not a pass

    def test_a_mixed_file_passes_and_its_skips_stand_in_the_record_and_the_summary(self):
        self.only({"test_a.py": body(OK, SKIP, XFAIL)})
        r = self.run_part(1, 1)
        self.assertEqual(r.returncode, 0, r.stdout)
        rec = json.loads((self.rec / "part-1.json").read_text())["files"]["tests/test_a.py"]
        self.assertEqual((rec["tests"], rec["skipped"], rec["expected_failures"]), (1, 1, 1))
        rc, out = self.verify(1)
        self.assertEqual(rc, 0, out)
        self.assertIn("1 skipped", out)
        self.assertIn("1 expected failures", out)

    def test_importable_subfolders_are_found_and_same_named_files_stay_apart(self):
        self.only({"test_a.py": body(OK), "pkg_one/__init__.py": "", "pkg_one/test_same.py": body(OK, OK.replace("ok", "ok2")),
                   "pkg_two/__init__.py": "", "pkg_two/test_same.py": body(OK), "plain/test_hidden.py": body(OK)})
        self.assertEqual(st.find_files(self.repo), ["tests/pkg_one/test_same.py", "tests/pkg_two/test_same.py", "tests/test_a.py"])
        for part in (1, 2):
            r = self.run_part(part, 2)
            self.assertEqual(r.returncode, 0, r.stdout + r.stderr)
        self.assertEqual(self.verify(2)[0], 1)   # plain/test_hidden.py is tracked, named test_*.py, and discovery never runs it
        git("rm", "-q", "-f", "tests/plain/test_hidden.py", cwd=self.repo)
        rc, out = self.verify(2)
        self.assertEqual(rc, 0, out)
        self.assertIn("4 tests executed", out)

    def test_a_subfolder_file_missing_from_the_records_is_named_by_its_full_path(self):
        self.only({"test_a.py": body(OK), "pkg_one/__init__.py": "", "pkg_one/test_same.py": body(OK), "pkg_two/__init__.py": "",
                   "pkg_two/test_same.py": body(OK)})
        self.write(1, 1, {"tests/test_a.py": 1, "tests/pkg_one/test_same.py": 1})
        rc, out = self.verify(1)
        self.assertEqual(rc, 1)
        self.assertIn("NOT RUN: 'pkg_two/test_same.py'", out)

    def ids(self, root, of):
        r = subprocess.run([sys.executable, "-I", "-B", SCRIPT, "ids", "--of", str(of), "--root", str(root)], capture_output=True, text=True)
        self.assertEqual(r.returncode, 0, r.stderr[-3000:])
        return json.loads(r.stdout)

    def test_the_parts_load_the_same_test_ids_as_undivided_discovery_on_a_fixture(self):
        self.only({"test_a.py": body(OK, SKIP), "pkg_one/__init__.py": "", "pkg_one/test_same.py": body(OK),
                   "pkg_two/__init__.py": "", "pkg_two/test_same.py": body(OK, XFAIL)})
        for of in (1, 2, 3, 5):
            got = self.ids(self.repo, of)
            self.assertEqual(sorted(i for p in got["parts"] for i in p), got["undivided"], of)
            self.assertEqual(len(got["undivided"]), 5)

    def test_the_parts_load_the_same_test_ids_as_undivided_discovery_on_the_real_folder(self):
        got = self.ids(ROOT, 3)
        self.assertGreater(len(got["undivided"]), 1000)
        self.assertEqual(sorted(i for p in got["parts"] for i in p), got["undivided"])


class Workflow(unittest.TestCase):
    def test_the_number_of_parts_is_the_same_in_the_matrix_the_run_and_the_comparison(self):
        text = (ROOT / ".github/workflows/validate.yml").read_text(encoding="utf-8")
        matrix = re.search(r"^\s+part: \[([0-9, ]+)\]\s*$", text, re.M)
        self.assertTrue(matrix, "no part matrix in the workflow")
        parts = [int(x) for x in matrix.group(1).split(",")]
        self.assertEqual(parts, list(range(1, len(parts) + 1)))
        runs = re.findall(r"split_tests\.py run --part \$\{\{ matrix\.part \}\} --of (\d+)\b", text)
        checks = re.findall(r"split_tests\.py verify --of (\d+)\b", text)
        self.assertEqual(len(runs), 1)
        self.assertEqual(len(checks), 1)
        self.assertEqual({int(runs[0]), int(checks[0])}, {len(parts)})

    def test_validate_needs_the_parts_and_the_comparison_and_the_old_step_is_gone(self):
        text = (ROOT / ".github/workflows/validate.yml").read_text(encoding="utf-8")
        needs = re.search(r"^  validate:\n(?:.*\n)*?    needs: \[([^\]]+)\]", text, re.M).group(1)
        for job in ("checks", "tests", "tests-ran", "blueprint-selftest", "secret-scan"):
            self.assertIn(job, needs)
            self.assertRegex(text, rf"(?m)^  {job}:\n")
        self.assertNotIn("unittest discover -s tests -v", text)


if __name__ == "__main__":
    unittest.main()
