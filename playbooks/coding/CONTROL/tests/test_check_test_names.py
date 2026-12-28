import importlib.util
import io
import tempfile
import unittest
from contextlib import redirect_stdout
from pathlib import Path
ROOT = Path(__file__).resolve().parents[1]
s = importlib.util.spec_from_file_location('ctn', ROOT / 'scripts/check_test_names.py')
ctn = importlib.util.module_from_spec(s); s.loader.exec_module(ctn)

BASE = '''import unittest
from parameterized import parameterized


class T(unittest.TestCase):
    def test_one(self): pass

    @parameterized.expand(["a", "b"])
    def test_cases(self, x): pass

    def test_sub(self):
        for v in (1, 2):
            with self.subTest("lit", n=1): pass
'''


class TestNamesTests(unittest.TestCase):
    def setUp(self):
        self.temp = tempfile.TemporaryDirectory(); self.addCleanup(self.temp.cleanup)
        self.tmp = Path(self.temp.name)

    def check(self, new, old=BASE, *gone, extra=None):
        for d, text in (('old', old), ('new', new)):
            (self.tmp / d).mkdir(exist_ok=True); (self.tmp / d / 'test_x.py').write_text(text)
        args = [str(self.tmp / 'old'), str(self.tmp / 'new')]
        if extra is not None:
            (self.tmp / 'why.txt').write_text(extra); args += ['--gone', str(self.tmp / 'why.txt')]
        out = io.StringIO()
        with redirect_stdout(out): code = ctn.main(args)
        return code, out.getvalue()

    def test_the_same_tests_and_a_new_one_pass(self):
        self.assertEqual(self.check(BASE)[0], 0)
        self.assertEqual(self.check(BASE + '    def test_new(self): pass\n')[0], 0)

    def test_a_removed_test_is_named(self):
        code, out = self.check(BASE.replace('    def test_one(self): pass\n', ''))
        self.assertEqual(code, 1); self.assertIn('test_x.py::T.test_one', out)

    def test_a_lost_comma_that_turns_two_cases_into_one_is_named(self):
        code, out = self.check(BASE.replace('"a", "b"', '"a" "b"'))
        self.assertEqual(code, 1)
        self.assertIn("test_cases['b']", out); self.assertIn("test_cases['a']", out)

    def test_one_test_renamed_and_one_added_does_not_keep_the_count_up(self):
        code, out = self.check(BASE.replace('test_one', 'test_other') + '    def test_new(self): pass\n')
        self.assertEqual(code, 1); self.assertIn('T.test_one', out)

    def test_a_literal_subtest_lost_is_named(self):
        code, out = self.check(BASE.replace('self.subTest("lit", n=1)', 'self.subTest("lit", n=2)'))
        self.assertEqual(code, 1); self.assertIn('test_sub', out)

    def test_a_name_gone_with_a_reason_passes_and_an_empty_reason_does_not(self):
        new = BASE.replace('    def test_one(self): pass\n', '')
        self.assertEqual(self.check(new, BASE, extra='test_x.py::T.test_one\tmoved to another file\n')[0], 0)
        self.assertEqual(self.check(new, BASE, extra='test_x.py::T.test_one\t \n')[0], 1)
        self.assertEqual(self.check(new, BASE, extra='test_x.py::T.test_other\tmoved\n')[0], 1)

    def test_cases_made_by_a_loop_are_not_seen_and_the_report_says_so(self):
        loop = 'import unittest\n\nclass T(unittest.TestCase):\n    @parameterized.expand(CASES)\n    def test_c(self, x): pass\n'
        code, out = self.check(loop, loop)
        self.assertEqual(code, 0); self.assertIn('cases not seen: 1 before, 1 after', out)

    def test_a_file_that_cannot_be_read_is_not_checked_never_a_pass(self):
        code, out = self.check('def test_x(:\n')
        self.assertEqual(code, 2); self.assertIn('NOT CHECKED', out)
        (self.tmp / 'empty').mkdir()
        with redirect_stdout(io.StringIO()) as out:
            self.assertEqual(ctn.main([str(self.tmp / 'empty'), str(self.tmp / 'empty')]), 2)
            self.assertEqual(ctn.main([str(self.tmp / 'missing'), str(self.tmp / 'missing')]), 2)
        self.assertIn('no test file', out.getvalue())


if __name__ == '__main__':
    unittest.main()
