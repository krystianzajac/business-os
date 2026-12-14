"""The waiting queue's check: an ask with a field missing or malformed is refused; an old one is an information line."""
import datetime
import importlib.util
import json
import subprocess
import sys
import tempfile
import unittest
from pathlib import Path

SCRIPT = Path(__file__).resolve().parents[1] / 'scripts/check_asks.py'
spec = importlib.util.spec_from_file_location('check_asks', SCRIPT)
ca = importlib.util.module_from_spec(spec)
spec.loader.exec_module(ca)
TODAY = datetime.date(2030, 3, 31)


def ask(**change):
    good = {'ask': 'Use the new region?', 'since': '2030-03-30', 'recommend': 'yes', 'if_no_answer': 'Nothing breaks; it stays parked.', 'gated': False}
    good.update(change)
    return {k: v for k, v in good.items() if v is not None}


class Asks(unittest.TestCase):
    def test_a_complete_ask_passes(self):
        self.assertEqual(ca.check([ask()], TODAY), ([], []))

    def test_each_missing_or_empty_field_is_refused(self):
        for field in ask():
            self.assertTrue(ca.check([ask(**{field: None})], TODAY)[0], field)
            self.assertTrue(ca.check([ask(**{field: ' '})], TODAY)[0], field)

    def test_bad_dates_long_text_and_unknown_fields_are_refused(self):
        for change in ({'since': '30/03/2030'}, {'since': '2030-04-01'}, {'since': '2030-02-30'}, {'ask': 'x' * 301}, {'recommend': 'a\nb'}, {'recomend': 'yes'}, {'gated': 'no', 'recommend': 'yes (then one approval)'}):
            self.assertTrue(ca.check([ask(**change)], TODAY)[0], change)

    def test_a_gated_recommendation_says_so(self):
        self.assertTrue(ca.check([ask(gated=True)], TODAY)[0])
        self.assertTrue(ca.check([ask(gated=True, recommend='yes, no further approval needed')], TODAY)[0])
        self.assertEqual(ca.check([ask(gated=True, recommend='yes (then one approval)')], TODAY)[0], [])

    def test_old_asks_are_information_oldest_first(self):
        refused, old = ca.check([ask(ask='B', since='2030-03-20'), ask(ask='C'), ask(ask='A', since='2030-03-01')], TODAY)
        self.assertEqual((refused, old), ([], ['waiting 30 days: A', 'waiting 11 days: B']))

    def test_exit_codes(self):
        with tempfile.TemporaryDirectory() as top:
            path = Path(top) / 'asks.json'
            for text, code in (('[]', 0), (json.dumps([ask(since='2020-01-01')]), 0), (json.dumps([ask(since=None)]), 1), ('{}', 2), ('', 2)):
                path.write_text(text)
                r = subprocess.run([sys.executable, '-I', '-B', str(SCRIPT), str(path)], stdout=subprocess.PIPE, stderr=subprocess.PIPE)
                self.assertEqual(r.returncode, code, (text, r.stderr))


if __name__ == '__main__':
    unittest.main()
