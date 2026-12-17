"""Going back from the v7.0.0 heavy-job runner to v6.12.0, with both real runners on one temporary store.

The old runner comes from the tag coding-v6.12.0, so this needs the tags (CI checks out the full history).
Every job is a harmless shell command.

Run: python3 -I -B -m unittest discover -s tests -p test_coding_rollback.py   (from the repository root)
"""
import json
import os
import shutil
import signal
import subprocess
import sys
import tempfile
import time
import unittest
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
SCRIPT = "playbooks/coding/CONTROL/scripts/heavy_run.py"
START = ("import importlib.util, sys\n"
         "s = importlib.util.spec_from_file_location('runner', sys.argv[1]); m = importlib.util.module_from_spec(s)\n"
         "s.loader.exec_module(m)\n"
         "if hasattr(m, 'free_memory'): m.free_memory = lambda: 0.5\n"
         "sys.exit(m.main(sys.argv[3:], root=sys.argv[2]))\n")
OLDER = {"floor_gb": 1, "floor_share": 0.01, "max_minutes": 5}      # settings that both versions know


class Rollback(unittest.TestCase):
    def setUp(self):
        temp = tempfile.TemporaryDirectory()
        self.addCleanup(temp.cleanup)
        self.top = Path(os.path.realpath(temp.name))
        self.new, self.old, self.store = ROOT / SCRIPT, self.top / "heavy_run_612.py", self.top / "store"
        got = subprocess.run(["git", "-C", str(ROOT), "show", "coding-v6.12.0:" + SCRIPT], stdout=subprocess.PIPE, stderr=subprocess.PIPE)
        self.assertEqual(got.returncode, 0, "the tag coding-v6.12.0 is needed: %s" % got.stderr.decode())
        self.old.write_bytes(got.stdout)

    def run_with(self, script, text="true"):
        return subprocess.run([sys.executable, "-I", "-B", "-c", START, str(script), str(self.store), "--", "/bin/sh", "-c", text],
                              stdout=subprocess.PIPE, stderr=subprocess.PIPE, universal_newlines=True, timeout=60)

    def limits(self, values):
        self.store.mkdir(mode=0o700, exist_ok=True)
        path = self.store / "limits.json"
        path.write_text(json.dumps(values), encoding="utf-8")
        path.chmod(0o600)

    def test_the_documented_order_works_with_configured_limits(self):
        self.limits(dict(OLDER, memory_share=0.15))
        r = self.run_with(self.new)
        self.assertEqual(r.returncode, 0, r.stderr)
        r = self.run_with(self.old)                                  # the step that was missing from the notes
        self.assertEqual(r.returncode, 76, r.stderr)
        self.assertIn("limits.json is not valid", r.stderr)
        self.limits(OLDER)                                           # remove memory_share, keep the rest
        for script in (self.new, self.old):                          # the new runner still works until it is replaced
            r = self.run_with(script)
            self.assertEqual(r.returncode, 0, r.stderr)
        self.assertEqual(json.loads((self.store / "limits.json").read_text(encoding="utf-8")), OLDER)

    def test_memory_share_is_the_only_new_setting(self):
        known = []
        for script in (self.old, self.new):
            code = "import importlib.util,json,sys;s=importlib.util.spec_from_file_location('r',sys.argv[1]);m=importlib.util.module_from_spec(s);s.loader.exec_module(m);print(json.dumps(sorted(m.LIMITS)))"
            known.append(set(json.loads(subprocess.check_output([sys.executable, "-I", "-B", "-c", code, str(script)]))))
        self.assertEqual(known[1] - known[0], {"memory_share"})
        self.assertEqual(known[0] - known[1], set())

    def test_the_old_runner_does_not_see_what_a_killed_new_one_left(self):
        self.limits(OLDER)
        mark = self.top / "pid"
        run = subprocess.Popen([sys.executable, "-I", "-B", "-c", START, str(self.new), str(self.store), "--", "/bin/sh", "-c",
                                'echo x > "$TMPDIR/left"; echo "$$ $TMPDIR" > %s; exec sleep 60' % mark],
                               stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL)
        end = time.monotonic() + 30
        while not (mark.exists() and mark.read_text().endswith("\n")) and time.monotonic() < end:
            time.sleep(0.05)
        child, folder = mark.read_text().strip().split(" ", 1)
        run.kill()
        run.wait()
        os.kill(int(child), signal.SIGKILL)
        time.sleep(0.3)
        self.addCleanup(shutil.rmtree, folder, True)
        self.assertTrue((Path(folder) / "left").exists())
        r = self.run_with(self.old)
        self.assertIn("only its record is left", r.stderr)           # wrong: the folder is still there
        r = self.run_with(self.new)
        self.assertIn(folder.rstrip("/"), r.stderr)                  # so look while the new runner is still installed
        self.assertTrue((Path(folder) / "left").exists())

    def test_the_notes_say_it(self):
        text = (ROOT / "playbooks/coding/CHANGELOG.md").read_text(encoding="utf-8").split("\n## v7.0.0")[1].split("\n## ")[0]
        self.assertIn("remove `memory_share` from `~/.playbook-heavy/limits.json`", text)
        self.assertLess(text.index("remove `memory_share`"), text.index("replace the script in every project"))


if __name__ == "__main__":
    unittest.main()
