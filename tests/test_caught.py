"""The rule in caught.py. Run: python3 -I -B -m unittest discover -s tests -p test_caught.py"""
import subprocess
import sys
import tempfile
import unittest
from pathlib import Path

from caught import does_not_start, not_proved

GOOD = "F\n====\nFAIL: test_x\nTraceback (most recent call last):\nAssertionError: 0 != 1\nRan 1 test in 0.1s\n\nFAILED (failures=1)\n"


class Caught(unittest.TestCase):
    def test_one_test_that_fails_by_its_own_assertion_is_a_caught_fault(self):
        self.assertEqual(not_proved(1, GOOD), "")

    def test_nothing_else_is(self):
        for code, said, why in ((0, "Ran 1 test\nOK\n", "still passes"),
                                (1, "ModuleNotFoundError\nRan 0 tests\n", "did not run"),
                                (1, "ERROR: test_x\nRan 1 test in 0.1s\nFAILED (errors=1)\n", "by an error"),
                                (1, GOOD.replace("0 != 1", "1 != 0 : Traceback (most recent call last):\nNameError: name 'x' is not defined"), "crashed"),
                                (1, GOOD.replace("0 != 1", "1 != 0 : runner: line 12: now: unbound variable"), "crashed")):
            with self.subTest(why=why):
                self.assertIn(why, not_proved(code, said))

    def test_a_real_crash_that_a_test_quotes_with_escaped_line_ends_is_no_caught_fault(self):
        """The failure as it comes: a child that misses an import, and a test that asserts on the child's words. The tuple in the message holds the traceback with escaped line ends."""
        with tempfile.TemporaryDirectory() as d:
            tool, test = Path(d) / "tool.py", Path(d) / "test_tool.py"
            test.write_text("import subprocess, sys, unittest\nclass T(unittest.TestCase):\n    def test_x(self):\n        r = subprocess.run([sys.executable, '-I', '-B', %r], capture_output=True, text=True)\n"
                            "        self.assertIn('refused', r.stdout + r.stderr)\nunittest.main()\n" % str(tool), encoding="utf-8")
            def said(program):
                tool.write_text(program, encoding="utf-8")
                r = subprocess.run([sys.executable, "-I", "-B", str(test)], capture_output=True, text=True)
                return r.returncode, r.stdout + r.stderr
            code, text = said("import a_module_that_is_not_there\n")
            self.assertIn("\\nModuleNotFoundError", text)
            self.assertIn("FAILED (failures=1)", text)
            self.assertIn("ModuleNotFoundError", not_proved(code, text))
            self.assertIn("does not start", does_not_start(tool))
            for crash, name in (("raise TypeError('x')", "TypeError"), ("len(None)", "TypeError"), ("{}['a']", "KeyError"), ("raise SystemExit(open('/nowhere'))", "FileNotFoundError"),
                                ("try: len(None)\nexcept TypeError as e: raise KeyError('k') from e", "KeyError"), ("try: len(None)\nexcept TypeError: {}['a']", "KeyError"),
                                ("try:\n    try: len(None)\n    except TypeError: {}['a']\nexcept KeyError: int('x')", "ValueError")):   # it starts, and crashes on its input
                code, text = said("import sys\nif '--help' in sys.argv: sys.exit('usage: tool')\n" + crash + "\n")
                self.assertEqual(does_not_start(tool), "")
                self.assertIn(f"crashed ({name})", not_proved(code, text))
                self.assertEqual(not_proved(code, text, crash=name), "")   # the row says that its check prevents exactly this crash
                self.assertIn("what came was " + name, not_proved(code, text, crash="ZeroDivisionError"))
                if "except" in crash:   # an earlier error that was handled is not the one the program ended with
                    self.assertIn("what came was " + name, not_proved(code, text, crash="TypeError"))
            code, text = said("print('usage: tool; accepted')\n")   # weakened, and it works: the fault is caught
            self.assertEqual((not_proved(code, text), does_not_start(tool)), ("", ""))
            self.assertIn("no crash", not_proved(code, text, crash="TypeError"))   # named, but it did not come


if __name__ == "__main__":
    unittest.main()
