"""The rule in caught.py. Run: python3 -I -B -m unittest discover -s tests -p test_caught.py"""
import unittest

from caught import not_proved

GOOD = "F\n====\nFAIL: test_x\nAssertionError: 0 != 1\nRan 1 test in 0.1s\n\nFAILED (failures=1)\n"


class Caught(unittest.TestCase):
    def test_one_test_that_fails_by_its_own_assertion_is_a_caught_fault(self):
        self.assertEqual(not_proved(1, GOOD), "")

    def test_nothing_else_is(self):
        for code, said, why in ((0, "Ran 1 test\nOK\n", "still passes"),
                                (1, "ModuleNotFoundError\nRan 0 tests\n", "did not run"),
                                (1, "ERROR: test_x\nRan 1 test in 0.1s\nFAILED (errors=1)\n", "by an error"),
                                (1, GOOD.replace("0 != 1", "'refused' not found in \"ModuleNotFoundError: No module named 'quotes_base'\""), "does not work"),
                                (1, GOOD.replace("0 != 1", "1 != 0 : runner: line 12: now: unbound variable"), "does not work")):
            with self.subTest(why=why):
                self.assertIn(why, not_proved(code, said))


if __name__ == "__main__":
    unittest.main()
