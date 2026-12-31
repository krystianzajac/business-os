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

    PYTEST = '''import pytest

@pytest.mark.parametrize(%s)
def test_p(a, b): pass
'''

    def test_a_lost_value_is_named_however_the_argument_names_are_written(self):
        for head in ('("a", "b"), ', '["a", "b"], ', '"a, b", ', '("a", "b"), argvalues=', 'argnames=("a", "b"), argvalues='):
            with self.subTest(head):
                two, one = self.PYTEST % (head + '[(1, 2), (3, 4)]'), self.PYTEST % (head + '[(1, 2)]')
                code, out = self.check(one, two)
                self.assertEqual(code, 1, out); self.assertIn('test_p[(3, 4)]', out); self.assertNotIn('test_p[(1, 2)]', out)
                self.assertEqual(self.check(two, two)[0], 0)

    def test_names_of_arguments_are_never_taken_for_cases(self):
        code, out = self.check(self.PYTEST % '("a", "b"), VALUES', self.PYTEST % '("a", "b"), VALUES')
        self.assertEqual(code, 0); self.assertIn('cases not seen: 1 before, 1 after', out)

    SUB = 'import unittest\n\nclass T(unittest.TestCase):\n    def test_s(self):\n'

    def subs(self, *labels):
        return self.SUB + ''.join(f'        with self.subTest({l!r}): pass\n' for l in labels)

    def test_each_subtest_is_a_name_of_its_own(self):
        self.assertEqual(self.check(self.subs('one', 'two'), self.subs('one'))[0], 0)      # one more loses nothing
        code, out = self.check(self.subs('one'), self.subs('one', 'two'))
        self.assertEqual(code, 1); self.assertIn("test_s{'two'}", out); self.assertNotIn("test_s{'one'}", out)

    def test_spaces_inside_a_value_tell_two_cases_apart(self):
        two, twice = self.PYTEST % '"a", ["a  b", "a b"]', self.PYTEST % '"a", ["a b", "a b"]'
        code, out = self.check(twice, two)
        self.assertEqual(code, 1, out); self.assertIn("test_p['a  b']", out)
        self.assertEqual(self.check(self.PYTEST % '"a",   [ "a  b",\n "a b" ]', two)[0], 0)    # the layout of the source is no case

    def calls(self, *args):
        return self.SUB + ''.join(f'        with self.subTest({a}): pass\n' for a in args)

    def test_the_names_of_subtest_arguments_count_and_their_order_does_not(self):
        code, out = self.check(self.calls('start=1', 'start=1'), self.calls('start=1', 'end=1'))
        self.assertEqual(code, 1, out); self.assertIn('test_s{end=1}', out)
        self.assertEqual(self.check(self.calls('y=2, x=1'), self.calls('x=1, y=2'))[0], 0)
        self.assertEqual(self.check(self.calls('x=1, y=2'), self.calls('x=1, y=2', 'y=2, x=1'))[0], 1)      # two equal cases, one lost
        self.assertEqual(self.check(self.calls('x=2, y=1'), self.calls('x=1, y=2'))[0], 1)

    def test_a_subtest_with_arguments_that_cannot_be_read_is_counted_as_not_seen(self):
        for a in ('**{"x": 1}', '*(1, 2)', 'x=v', '{[]: 1}'):
            code, out = self.check(self.calls(a), self.calls(a))
            self.assertEqual(code, 0, out); self.assertIn('cases not seen: 1 before, 1 after', out, a)

    def test_two_equal_cases_count_as_two(self):
        self.assertEqual(self.check(self.subs('one'), self.subs('one', 'one'))[0], 1)
        self.assertEqual(self.check(BASE.replace('"a", "b"', '"a"'), BASE.replace('"a", "b"', '"a", "a"'))[0], 1)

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
