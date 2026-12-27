"""scratch_dir.py: a worker removes only the folder it made and printed; the shared root, its parents and any other path are refused."""
import os
from pathlib import Path
import subprocess
import sys
import tempfile
import unittest

SCRIPT = Path(__file__).resolve().parents[1] / "scripts" / "scratch_dir.py"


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


if __name__ == "__main__":
    unittest.main()
