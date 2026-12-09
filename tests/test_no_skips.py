"""No test in this repository is skipped silently (quality finding B47, scan of b66af97).

Every Python test file in the tree is read, not only one: a skip needs an entry in ALLOWED with the reason a
reader can check. A skip that depends on who runs the tests (the superuser, for example) is never allowed;
such a test simulates the condition instead.

Run: python3 -I -m unittest discover -s tests -v   (from the repository root)
"""
from __future__ import annotations

import re
import unittest
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
SKIP = re.compile(r"unittest\.skip|\.skipTest\(|SkipTest|pytest\.skip|expectedFailure")
# file -> the exact skip line allowed there. The volume's case rule is a fact of the machine, and the
# simulated twin test runs everywhere.
ALLOWED = {
    "tests/test_runtime_upgrade_and_ingress.py":
        'self.skipTest("this temporary volume is case-sensitive; the simulated case below still runs")',
}


class NoSilentSkips(unittest.TestCase):
    def test_every_test_file_is_read(self):
        files = sorted(p for p in ROOT.rglob("test*.py") if ".git" not in p.parts)
        self.assertGreater(len(files), 20, "the search found too few test files to be the whole tree")
        found = []
        for p in files:
            rel = p.relative_to(ROOT).as_posix()
            for n, line in enumerate(p.read_text(encoding="utf-8").splitlines(), 1):
                if SKIP.search(line) and line.strip() != ALLOWED.get(rel) and p != Path(__file__).resolve():
                    found.append(f"{rel}:{n}: {line.strip()}")
        self.assertEqual(found, [])

    def test_a_planted_skip_would_be_found(self):
        for line in ('@unittest.skipIf(os.geteuid() == 0, "root")', 'self.skipTest("no find")', "raise unittest.SkipTest('x')"):
            self.assertTrue(SKIP.search(line), line)


if __name__ == "__main__":
    unittest.main()
