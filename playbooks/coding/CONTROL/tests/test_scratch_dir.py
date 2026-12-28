"""scratch_dir.py: a worker removes only the folder it made and printed; the shared root, its parents and any other path are refused."""
import importlib.util
import os
from pathlib import Path
import subprocess
import sys
import tempfile
import unittest

SCRIPT = Path(__file__).resolve().parents[1] / "scripts" / "scratch_dir.py"
spec = importlib.util.spec_from_file_location("scratch_dir_under_test", SCRIPT)
SD = importlib.util.module_from_spec(spec)
spec.loader.exec_module(SD)


class ScratchDir(unittest.TestCase):
    def setUp(self):
        tmp = tempfile.TemporaryDirectory()
        self.addCleanup(tmp.cleanup)
        self.parent = Path(os.path.realpath(tmp.name))
        self.root = self.parent / "scratch"
        self.root.mkdir()

    def run_tool(self, *args, cwd=None):
        p = subprocess.run([sys.executable, "-I", "-B", str(SCRIPT), *map(str, args)], capture_output=True, text=True, cwd=cwd or self.parent)
        return p.returncode, p.stdout.strip(), p.stderr

    def make(self, name="worker-a"):
        code, out, err = self.run_tool("make", self.root, name)
        self.assertEqual(code, 0, err)
        return Path(out)

    def test_the_printed_path_is_made_unique_and_can_be_removed(self):
        a, b = self.make(), self.make()
        self.assertNotEqual(a, b)
        self.assertEqual(a.parent, self.root)
        self.assertTrue(a.name.startswith("worker-a-"))
        (a / "x.txt").write_text("x")
        code, _, err = self.run_tool("remove", self.root, "worker-a", a)
        self.assertEqual(code, 0, err)
        self.assertFalse(a.exists())
        self.assertTrue(b.exists(), "another folder of the same name is untouched")

    def test_the_shared_root_and_its_parents_are_refused_and_nothing_is_removed(self):
        mine = self.make()
        (self.root / "watcher.sh").write_text("needed by a scheduled job")
        for target in (self.root, self.parent, self.root / ".", self.root / "..", self.root / "sub" / ".."):
            code, _, err = self.run_tool("remove", self.root, "worker-a", target)
            self.assertEqual(code, 2, target)
            self.assertIn("refused", err)
        self.assertTrue((self.root / "watcher.sh").exists() and mine.exists())

    def test_a_path_that_was_not_printed_by_make_is_refused(self):
        plain = self.root / "plain-folder"
        plain.mkdir()
        (plain / "keep.txt").write_text("k")
        self.assertEqual(self.run_tool("remove", self.root, "worker-a", plain)[0], 2)
        self.assertTrue((plain / "keep.txt").exists())
        self.assertEqual(self.run_tool("remove", self.root, "worker-a", self.root / "missing")[0], 2)

    def test_another_workers_folder_and_a_nested_folder_are_refused(self):
        other = self.make("worker-b")
        self.assertEqual(self.run_tool("remove", self.root, "worker-a", other)[0], 2)
        nested = other / "deep"
        nested.mkdir()
        self.assertEqual(self.run_tool("remove", self.root, "worker-b", nested)[0], 2)
        self.assertTrue(nested.exists())

    def test_a_link_to_a_made_folder_and_a_copied_marker_are_refused(self):
        mine = self.make()
        link = self.root / "link"
        link.symlink_to(mine)
        self.assertEqual(self.run_tool("remove", self.root, "worker-a", link)[0], 2)
        forged = self.root / "forged"
        forged.mkdir()
        (forged / ".scratch_dir.json").write_text((mine / ".scratch_dir.json").read_text())
        self.assertEqual(self.run_tool("remove", self.root, "worker-a", forged)[0], 2)
        self.assertTrue(forged.exists() and mine.exists())

    def test_the_folder_a_job_is_running_in_is_refused(self):
        mine = self.make()
        code, _, err = self.run_tool("remove", self.root, "worker-a", mine, cwd=mine)
        self.assertEqual(code, 2)
        self.assertIn("current folder", err)
        self.assertTrue(mine.exists())

    def test_a_bad_name_and_wrong_arguments_are_refused(self):
        self.assertEqual(self.run_tool("make", self.root, "../x")[0], 2)
        self.assertEqual(self.run_tool("make", self.root, "")[0], 2)
        self.assertEqual(self.run_tool("remove", self.root)[0], 2)
        self.assertEqual(self.run_tool("make", self.parent / "no-such-root", "w")[0], 2)


class Swapped(unittest.TestCase):
    """The folder is replaced after it was checked and before it is removed. The hooks stand in for another process; nothing real is deleted."""

    def setUp(self):
        tmp = tempfile.TemporaryDirectory()
        self.addCleanup(tmp.cleanup)
        self.root = Path(os.path.realpath(tmp.name))
        self.mine = Path(SD.make(self.root, "worker-a"))
        self.aside = self.root / "kept-aside"
        self.addCleanup(setattr, SD, "_between_check_and_rename", SD._between_check_and_rename)
        self.addCleanup(setattr, SD, "_after_rename", SD._after_rename)

    def leftovers(self):
        return sorted(p.name for p in self.root.iterdir() if p.name.startswith(".removing-"))

    def test_without_a_swap_the_checked_folder_is_removed_and_nothing_is_left(self):
        (self.mine / "x.txt").write_text("x")
        self.assertEqual(SD.remove(self.root, "worker-a", self.mine)[0], 0)
        self.assertEqual((self.mine.exists(), self.leftovers()), (False, []))

    def test_a_plain_folder_put_in_its_place_is_renamed_back_and_kept(self):
        def swap():
            self.mine.rename(self.aside)
            self.mine.mkdir()
            (self.mine / "precious.txt").write_text("p")
        SD._between_check_and_rename = swap
        code, message = SD.remove(self.root, "worker-a", self.mine)
        self.assertEqual(code, 2, message)
        self.assertEqual((self.mine / "precious.txt").read_text(), "p")
        self.assertTrue(self.aside.exists())
        self.assertEqual(self.leftovers(), [])

    def test_a_link_put_in_its_place_is_never_followed(self):
        target = self.root / "elsewhere"
        target.mkdir()
        (target / "keep.txt").write_text("k")

        def swap():
            self.mine.rename(self.aside)
            self.mine.symlink_to(target)
        SD._between_check_and_rename = swap
        code, _ = SD.remove(self.root, "worker-a", self.mine)
        self.assertEqual(code, 2)
        self.assertTrue(self.mine.is_symlink() and (target / "keep.txt").exists())

    def test_a_swapped_folder_stays_under_a_private_name_when_the_old_name_was_taken_meanwhile(self):
        def swap():
            self.mine.rename(self.aside)
            self.mine.mkdir()
            (self.mine / "swapped.txt").write_text("s")

        def take_the_name():
            self.mine.mkdir()
            (self.mine / "newcomer.txt").write_text("n")
        SD._between_check_and_rename = swap
        SD._after_rename = take_the_name
        code, message = SD.remove(self.root, "worker-a", self.mine)
        self.assertEqual(code, 2, message)
        self.assertTrue((self.mine / "newcomer.txt").exists())
        (private,) = self.leftovers()
        self.assertTrue((self.root / private / "swapped.txt").exists())

    def test_the_working_folder_check_covers_this_process_only(self):
        inner = self.mine / "inner"
        inner.mkdir()
        old = os.getcwd()
        self.addCleanup(os.chdir, old)
        for here in (self.mine, inner):
            os.chdir(here)
            code, message = SD.remove(self.root, "worker-a", self.mine)
            self.assertEqual(code, 2)
            self.assertIn("current folder", message)
        os.chdir(old)
        self.assertTrue(self.mine.exists())


class RemovalThatBreaksOff(unittest.TestCase):
    def test_a_removal_that_breaks_off_halfway_never_says_that_nothing_was_removed(self):
        import importlib.util
        import tempfile
        from pathlib import Path
        from unittest import mock
        script = Path(__file__).resolve().parent.parent / "scripts" / "scratch_dir.py"
        spec = importlib.util.spec_from_file_location("scratch_dir_breaks_off", script)
        module = importlib.util.module_from_spec(spec)
        spec.loader.exec_module(module)
        with tempfile.TemporaryDirectory() as root:
            path = module.make(root, "worker")
            with mock.patch.object(module.shutil, "rmtree", side_effect=PermissionError("a file that may not be removed")):
                code, message = module.remove(root, "worker", path)
            left = [p.name for p in Path(root).iterdir()]
            self.assertEqual((code, len(left)), (3, 1))
            self.assertNotIn("nothing removed", message)
            self.assertIn(left[0], message)  # it names the folder that is still there


if __name__ == "__main__":
    unittest.main()
