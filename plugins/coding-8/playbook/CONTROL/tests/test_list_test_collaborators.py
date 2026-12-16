"""list_test_collaborators.py: lists the tests that import a target and what else they import; writes nothing; refuses a
bad target with 2; an unreadable test or unlistable folder gives 3 and is named, and "none found" is never said then;
JavaScript and TypeScript results are labelled as literal matches. Every case runs the script as a separate process and
checks its exit code."""
import hashlib
import json
import os
import stat
import subprocess
import sys
import tempfile
import unittest
from pathlib import Path

SCRIPT = Path(__file__).resolve().parent.parent / "scripts" / "list_test_collaborators.py"
LITERAL = "literal import matches, syntax unchecked"

TREE = {
    "pkg/__init__.py": "",
    "pkg/core.py": "def f():\n    return 1\n",
    "pkg/helper.py": "def g():\n    return 2\n",
    "pkg/unused.py": "X = 1\n",
    "src/app/__init__.py": "",
    "src/app/service.py": "Y = 2\n",
    "tests/__init__.py": "",
    "tests/support.py": "Z = 3\n",
    "tests/test_core.py": "import os\nfrom pkg import core\nimport pkg.helper\n",
    "tests/test_rel.py": "from .support import Z\nfrom pkg.core import f\n",
    "tests/test_src.py": "from app.service import Y\n",
    "web/src/cart.ts": "export const a = 1;\n",
    "web/src/price.ts": "export default 2;\n",
    "web/lib/util/index.js": "module.exports = 3;\n",
    "web/src/cart.test.ts": (
        "import { a } from './cart';\nimport p from \"./price.js\";\nconst u = require('../lib/util');\n"
        "import React from 'react';\n"
    ),
    "web/src/__tests__/flow.js": "const c = require('../cart');\n",
    "node_modules/dep/core.test.js": "require('../../../pkg/core');\n",
}


def run(root, *args):
    return subprocess.run([sys.executable, "-I", "-B", str(SCRIPT), "--root", str(root), *args],
                          capture_output=True, text=True, timeout=60)


def snapshot(root):
    out = {}
    for dirpath, dirnames, filenames in os.walk(root):
        for name in dirnames + filenames:
            p = Path(dirpath) / name
            st = p.lstat()
            out[p.relative_to(root).as_posix()] = (
                st.st_mode, st.st_size, st.st_mtime_ns,
                hashlib.sha256(p.read_bytes()).hexdigest() if p.is_file() and not p.is_symlink() else None)
    return out


class Base(unittest.TestCase):
    def setUp(self):
        self.tmp = tempfile.TemporaryDirectory()
        self.addCleanup(self.tmp.cleanup)
        self.root = Path(self.tmp.name) / "repo"
        for rel, text in TREE.items():
            p = self.root / rel
            p.parent.mkdir(parents=True, exist_ok=True)
            p.write_text(text, encoding="utf-8")

    def listed(self, *args):
        r = run(self.root, "--json", *args)
        self.assertEqual(r.returncode, 0, r.stdout + r.stderr)
        return json.loads(r.stdout)["targets"]


class Lists(Base):
    def test_python_test_and_its_other_imports(self):
        rows = self.listed("pkg/core.py")["pkg/core.py"]
        self.assertEqual([r["test"] for r in rows], ["tests/test_core.py", "tests/test_rel.py"])
        self.assertEqual(rows[0]["also_imports"], ["pkg/__init__.py", "pkg/helper.py"])
        self.assertEqual(rows[1]["also_imports"], ["pkg/__init__.py", "tests/support.py"])

    def test_relative_import(self):
        rows = self.listed("tests/support.py")["tests/support.py"]
        self.assertEqual([r["test"] for r in rows], ["tests/test_rel.py"])

    def test_python_path_root(self):
        self.assertEqual(self.listed("src/app/service.py")["src/app/service.py"], [])
        rows = self.listed("--python-path", "src", "src/app/service.py")["src/app/service.py"]
        self.assertEqual([r["test"] for r in rows], ["tests/test_src.py"])

    def test_typescript_and_javascript(self):
        rows = self.listed("web/src/cart.ts")["web/src/cart.ts"]
        self.assertEqual([r["test"] for r in rows], ["web/src/__tests__/flow.js", "web/src/cart.test.ts"])
        self.assertEqual(rows[1]["also_imports"], ["web/lib/util/index.js", "web/src/price.ts"])

    def test_skipped_folders_are_not_read(self):
        rows = self.listed("pkg/core.py")["pkg/core.py"]
        self.assertNotIn("node_modules/dep/core.test.js", [r["test"] for r in rows])

    def test_none_found_is_said_after_a_complete_scan(self):
        r = run(self.root, "pkg/unused.py")
        self.assertEqual(r.returncode, 0, r.stderr)
        self.assertIn("TARGET pkg/unused.py\n  none found: no test file imports it directly "
                      f"(JavaScript and TypeScript tests: {LITERAL})", r.stdout)
        self.assertNotIn("incomplete", r.stdout)

    def test_javascript_results_are_labelled_literal(self):
        r = run(self.root, "web/src/cart.ts")
        self.assertEqual(r.returncode, 0, r.stderr)
        self.assertIn(f"  test web/src/cart.test.ts ({LITERAL})", r.stdout)
        self.assertIn(f"  test web/src/__tests__/flow.js ({LITERAL})", r.stdout)
        data = json.loads(run(self.root, "--json", "web/src/cart.ts").stdout)
        self.assertTrue(data["complete"])
        self.assertEqual({row["method"] for row in data["targets"]["web/src/cart.ts"]}, {LITERAL})
        self.assertEqual(self.listed("pkg/core.py")["pkg/core.py"][0]["method"], "parsed")

    def test_malformed_typescript_is_still_labelled(self):
        (self.root / "web" / "src" / "bad.test.ts").write_text("import { from './price';\n", encoding="utf-8")
        r = run(self.root, "web/src/price.ts")
        self.assertEqual(r.returncode, 0, r.stderr)
        self.assertIn(f"  test web/src/bad.test.ts ({LITERAL})", r.stdout)

    def test_python_only_tree_has_no_literal_label(self):
        for rel in [k for k in TREE if k.startswith(("web/", "node_modules/"))]:
            (self.root / rel).unlink()
        r = run(self.root, "pkg/unused.py")
        self.assertEqual(r.returncode, 0, r.stderr)
        self.assertIn("  none found: no test file imports it directly\n", r.stdout)
        self.assertNotIn(LITERAL, r.stdout)

    def test_a_new_caller_on_a_moved_base_changes_membership(self):
        """The stale rule's case: no named file changes, but a new test or caller appears; discovery sees it."""
        before = [row["test"] for row in self.listed("pkg/helper.py")["pkg/helper.py"]]
        (self.root / "tests" / "test_new_caller.py").write_text("from pkg.helper import g\n", encoding="utf-8")
        after = [row["test"] for row in self.listed("pkg/helper.py")["pkg/helper.py"]]
        self.assertEqual(before, ["tests/test_core.py"])
        self.assertEqual(after, ["tests/test_core.py", "tests/test_new_caller.py"])

    def test_text_output(self):
        r = run(self.root, "pkg/helper.py")
        self.assertEqual(r.returncode, 0, r.stderr)
        self.assertIn("  test tests/test_core.py\n    also imports: pkg/__init__.py, pkg/core.py", r.stdout)

    def test_symlinked_test_is_not_followed(self):
        outside = Path(self.tmp.name) / "outside_test.py"
        outside.write_text("from pkg import unused\n", encoding="utf-8")
        (self.root / "tests" / "test_link.py").symlink_to(outside)
        self.assertEqual(self.listed("pkg/unused.py")["pkg/unused.py"], [])


class Refuses(Base):
    def test_no_target(self):
        self.assertEqual(run(self.root).returncode, 2)

    def test_missing_target(self):
        r = run(self.root, "pkg/nothing.py")
        self.assertEqual(r.returncode, 2)
        self.assertEqual(r.stdout, "")

    def test_target_outside_root(self):
        outside = Path(self.tmp.name) / "elsewhere.py"
        outside.write_text("", encoding="utf-8")
        self.assertEqual(run(self.root, str(outside)).returncode, 2)
        self.assertEqual(run(self.root, "../elsewhere.py").returncode, 2)

    def test_folder_is_not_a_target(self):
        self.assertEqual(run(self.root, "pkg").returncode, 2)

    def test_unreadable_test_is_incomplete_not_none(self):
        (self.root / "tests" / "test_broken.py").write_text("def (:\n", encoding="utf-8")
        r = run(self.root, "pkg/unused.py")
        self.assertEqual(r.returncode, 3)
        self.assertIn("UNREADABLE tests/test_broken.py: SyntaxError (the scan is incomplete)", r.stdout)
        self.assertIn("TARGET pkg/unused.py\n  no match in the files read; the scan is incomplete", r.stdout)
        self.assertNotIn("none found", r.stdout)
        r = run(self.root, "--json", "pkg/core.py")
        self.assertEqual(r.returncode, 3)
        data = json.loads(r.stdout)
        self.assertFalse(data["complete"])
        self.assertEqual(len(data["targets"]["pkg/core.py"]), 2)
        self.assertEqual(data["problems"], ["UNREADABLE tests/test_broken.py: SyntaxError"])

    def test_unlistable_folder_is_incomplete_not_none(self):
        if os.geteuid() == 0:
            self.skipTest("root can list a folder without permission")
        hidden = self.root / "tests" / "locked"
        hidden.mkdir()
        (hidden / "test_hidden.py").write_text("from pkg import unused\n", encoding="utf-8")
        hidden.chmod(0)
        self.addCleanup(hidden.chmod, stat.S_IRWXU)
        r = run(self.root, "pkg/unused.py")
        self.assertEqual(r.returncode, 3, r.stdout + r.stderr)
        self.assertIn("UNLISTABLE tests/locked: PermissionError (the scan is incomplete)", r.stdout)
        self.assertNotIn("none found", r.stdout)


class ReadOnly(Base):
    def test_writes_nothing(self):
        before = snapshot(self.root)
        for args, code in ((("pkg/core.py", "web/src/cart.ts"), 0), (("--json", "pkg/core.py"), 0),
                           (("pkg/nothing.py",), 2)):
            r = run(self.root, *args)
            self.assertEqual(r.returncode, code, (args, r.stdout, r.stderr))
            if code == 0:
                self.assertIn("pkg/core.py", r.stdout)
        self.assertEqual(snapshot(self.root), before)


if __name__ == "__main__":
    unittest.main()
