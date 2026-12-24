"""No test in this repository is skipped silently.

Two readings, neither tied to how a skip is spelled:
  1. The syntax tree of every Python test file in this tests folder (the tests of a released playbook, which
     travel inside it unchanged, are its own and are not read here): any use of a unittest or pytest skip, under any
     import or alias (from unittest import skipIf as s, import unittest as u, self.skipTest, raise SkipTest),
     conditional or not, wherever it runs.
  2. What the test loader records: every test that discovery marks as skipped (__unittest_skip__), whatever
     decorator or import made it so.
A skip needs an entry in ALLOWED with a reason a reader can check. A skip that depends on who runs the tests
(the superuser, for example) is never allowed; such a test simulates the condition instead.

Run: python3 -I -m unittest discover -s tests -v   (from the repository root)
"""
from __future__ import annotations

import ast
import io
import subprocess
import sys
import tempfile
import textwrap
import unittest
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
SKIP_NAMES = {"skip", "skipIf", "skipUnless", "SkipTest", "expectedFailure", "skipTest", "skipif"}
# (file, enclosing test) -> why. The volume's case rule is a fact of the machine, and the simulated twin test
# runs everywhere.
ALLOWED = {
    ("tests/test_runtime_upgrade_and_ingress.py", "test_case_variant_on_this_volume_when_case_insensitive"):
        "a case-sensitive volume cannot hold the case variant; the simulated twin runs everywhere",
}


def source_skips(root: Path) -> list[tuple[str, str, int]]:
    """(file, enclosing function, line) for every skip in the test files under root, by syntax, not spelling."""
    found = []
    for p in sorted(q for q in root.rglob("test*.py") if ".git" not in q.parts):
        tree = ast.parse(p.read_text(encoding="utf-8"), str(p))
        aliases = {a.asname or a.name for n in ast.walk(tree) if isinstance(n, ast.ImportFrom)
                   and (n.module or "").split(".")[0] in ("unittest", "pytest") for a in n.names if a.name in SKIP_NAMES}
        rel = p.relative_to(root).as_posix()

        def visit(node, fn=""):
            for child in ast.iter_child_nodes(node):
                name = child.name if isinstance(child, (ast.FunctionDef, ast.AsyncFunctionDef, ast.ClassDef)) else fn
                if (isinstance(child, ast.Attribute) and child.attr in SKIP_NAMES) or \
                        (isinstance(child, ast.Name) and child.id in aliases):
                    found.append((rel, name, child.lineno))
                visit(child, name)
        visit(tree)
    return found


def loader_skips(start: Path, top: Path) -> list[str]:
    """Test ids that discovery itself marks as skipped, by any decorator."""
    out = []

    def walk(s):
        for t in s:
            if isinstance(t, unittest.TestSuite):
                walk(t)
            elif getattr(type(t), "__unittest_skip__", False) or getattr(getattr(t, t._testMethodName, None), "__unittest_skip__", False):
                out.append(t.id())
    walk(unittest.TestLoader().discover(str(start), top_level_dir=str(top)))
    return out


class NoSilentSkips(unittest.TestCase):
    def test_every_test_file_has_no_unlisted_skip(self):
        here = Path(__file__).resolve().relative_to(ROOT).as_posix()
        every = [("tests/" + f, fn, n) for f, fn, n in source_skips(ROOT / "tests")]   # the scan starts inside tests/
        found = [f"{f}:{n} in {fn}" for f, fn, n in every if f != here and (f, fn) not in ALLOWED]
        self.assertEqual(found, [])
        self.assertLessEqual(set(ALLOWED), {(f, fn) for f, fn, _ in every}, "an allowed skip is gone: remove its entry")

    def test_the_loader_marks_no_test_as_skipped(self):
        self.assertEqual(loader_skips(ROOT / "tests", ROOT / "tests"), [])

    def test_a_file_outside_the_scanned_folder_cannot_break_the_scan(self):
        with tempfile.TemporaryDirectory() as tmp:
            d = Path(tmp)
            (d / "tests").mkdir()
            (d / "tests" / "test_ok.py").write_text("import unittest\n")
            (d / "playbook" / "tests").mkdir(parents=True)
            (d / "playbook" / "tests" / "test_broken.py").write_text("def (:\n")
            self.assertEqual(source_skips(d / "tests"), [])

    def test_a_planted_skip_is_found_however_it_is_imported(self):
        with tempfile.TemporaryDirectory() as tmp:
            d = Path(tmp)
            (d / "test_planted.py").write_text(textwrap.dedent('''
                import os
                import unittest as u
                from unittest import skip, skipIf as when
                class T(u.TestCase):
                    @skip("direct import")
                    def test_a(self): pass
                    @when(os.getpid() < 0, "never true here")
                    def test_b(self): pass
                    def test_c(self): self.skipTest("at run time")
                    @u.skipUnless(False, "module alias")
                    def test_d(self): pass
                    def test_e(self): pass
                '''))
            self.assertEqual({fn for _, fn, _ in source_skips(d)}, {"test_a", "test_b", "test_c", "test_d"})
            marked = {i.rsplit(".", 1)[1] for i in loader_skips(d, d)}
            self.assertEqual(marked, {"test_a", "test_d"})
            # The runner records the same decorator skips, plus the run-time one the syntax reading found.
            res = subprocess.run([sys.executable, "-I", "-B", "-m", "unittest", "discover", "-s", str(d), "-v"],
                                 capture_output=True, text=True, cwd=d)
            ran = {l.split()[0] for l in res.stderr.splitlines() if " ... skipped" in l}
            self.assertEqual(ran, {"test_a", "test_c", "test_d"}, res.stderr)


if __name__ == "__main__":
    unittest.main()
