"""The choose-screen-design-by-part recipe: its picker page and its sample app, offline, without a browser.
The logic of both pages sits in a script block with the id "logic"; this test runs that block in node and
tries to break it. Negative cases first: each rule has a case that must be refused. This proves the picker
and the switch obey their rules, not that a person picks a good design.

Run: python3 -I -B -m unittest discover -s tests -p test_choose_screen_design_by_part.py
"""
import json
import re
import shutil
import subprocess
import unittest
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
FOLDER = ROOT / "recipes" / "choose-screen-design-by-part"
PICKER = (FOLDER / "scripts" / "picker.html").read_text(encoding="utf-8")
SAMPLE = (FOLDER / "scripts" / "sample" / "app.html").read_text(encoding="utf-8")
NODE = shutil.which("node")


def need_node():
    assert NODE, "node is needed to run the logic of the pages; install it, this test is never skipped"


def logic(page):
    m = re.search(r'<script id="logic">(.*?)</script>', page, re.S)
    assert m, "no logic block"
    return m.group(1)


def run(page, expr):
    """Evaluate one JavaScript expression after the page's logic block; return its JSON."""
    code = logic(page) + "\nconsole.log(JSON.stringify(" + expr + "));"
    r = subprocess.run([NODE, "-"], input=code, capture_output=True, text=True, timeout=30, cwd=str(FOLDER))
    assert r.returncode == 0, r.stderr
    return json.loads(r.stdout)


PARTS = [{"part": "list", "versions": ["a", "b", "c"]}, {"part": "filter", "versions": ["a", "b"]}]
J = json.dumps


class Picker(unittest.TestCase):
    setUpClass = classmethod(lambda cls: need_node())

    def test_parts_must_be_well_formed(self):
        ok = run(PICKER, f"parseParts({J(J(PARTS))})")
        self.assertEqual(ok["parts"], PARTS)
        bad = {
            "not json": "{",
            "no parts": "[]",
            "seven parts": J([{"part": f"p{i}", "versions": ["a", "b"]} for i in range(7)]),
            "bad part name": J([{"part": "List One", "versions": ["a", "b"]}]),
            "repeated part": J([PARTS[0], PARTS[0]]),
            "one version": J([{"part": "list", "versions": ["a"]}]),
            "seven versions": J([{"part": "list", "versions": list("abcdefg")}]),
            "repeated version": J([{"part": "list", "versions": ["a", "a"]}]),
            "version not text": J([{"part": "list", "versions": ["a", 2]}]),
            "versions not a list": J([{"part": "list", "versions": "ab"}]),
            "a number as a part": "[1]",
        }
        for why, text in bad.items():
            with self.subTest(why):
                self.assertIn("error", run(PICKER, f"parseParts({J(text)})"))

    def test_only_this_machine_or_the_stated_preview_is_loaded(self):
        for url in ["http://localhost:8000/a.html", "http://127.0.0.1/x?y=1", "http://[::1]:3000/"]:
            with self.subTest(url):
                self.assertIn("url", run(PICKER, f"checkAddress({J(url)},'')"))
        refused = ["https://example.test/", "http://127.0.0.1.example.test/", "http://localhost@example.test/", "http://user:pw@127.0.0.1/",
                   "file:///etc/passwd", "javascript:alert(1)", "data:text/html,x", "ftp://127.0.0.1/", "not an address", "http://internal-host/",
                   "http://localhost.example.test/"]
        for url in refused:
            with self.subTest(url):
                self.assertIn("error", run(PICKER, f"checkAddress({J(url)},'')"))

    def test_a_stated_preview_address_is_exact_and_https(self):
        self.assertEqual(run(PICKER, "statedOrigin('https://preview.example.test/some/path')"), "https://preview.example.test")
        self.assertIsNone(run(PICKER, "statedOrigin('http://preview.example.test')"))
        self.assertIsNone(run(PICKER, "statedOrigin('nonsense')"))
        self.assertEqual(run(PICKER, "statedOrigin('')"), "")
        stated = "https://preview.example.test"
        self.assertIn("url", run(PICKER, f"checkAddress('https://preview.example.test/app',{J(stated)})"))
        for url in ["https://preview.example.test:8443/app", "http://preview.example.test/app", "https://other.example.test/app",
                    "https://preview.example.test.evil.test/app"]:
            with self.subTest(url):
                self.assertIn("error", run(PICKER, f"checkAddress({J(url)},{J(stated)})"))

    def test_the_address_carries_only_known_parts_and_versions(self):
        base = "new URL('http://127.0.0.1:8000/app.html?keep=1&v_list=z')"
        got = run(PICKER, f"buildUrl({{href:{base}.href}},{J(PARTS)},{{list:'b',filter:'c'}})")
        self.assertEqual(got, "http://127.0.0.1:8000/app.html?keep=1&v_list=b")
        self.assertEqual(run(PICKER, f"buildUrl({{href:{base}.href}},{J(PARTS)},{{}})"), "http://127.0.0.1:8000/app.html?keep=1")

    def test_messages_from_the_app_are_untrusted(self):
        win = "FRAME"
        def accept(ev, origin="http://127.0.0.1:8000"):
            return run(PICKER, f"acceptMessage({ev},{J(win)},{J(origin)},{J(PARTS)})")
        good = '{"source":"FRAME","origin":"http://127.0.0.1:8000","data":{"type":"shown","shown":{"list":"b","filter":"a"}}}'
        self.assertEqual(accept(good), {"list": "b", "filter": "a"})
        cases = {
            "another window": good.replace('"FRAME"', '"OTHER"', 1),
            "another origin": good.replace("127.0.0.1:8000", "127.0.0.1:9999", 1),
            "no data": '{"source":"FRAME","origin":"http://127.0.0.1:8000"}',
            "text data": '{"source":"FRAME","origin":"http://127.0.0.1:8000","data":"shown"}',
            "another type": good.replace('"shown","shown"', '"other","shown"'),
            "shown is a list": good.replace('{"list":"b","filter":"a"}', '["b"]'),
            "no message": "null",
        }
        for why, ev in cases.items():
            with self.subTest(why):
                self.assertIsNone(accept(ev))
        # Values that are not a known version of a known part are dropped, whatever else the message carries.
        odd = ('{"source":"FRAME","origin":"http://127.0.0.1:8000","data":{"type":"shown",'
               '"shown":{"list":"<img src=x>","filter":7,"extra":"a","__proto__":"a","constructor":"a"}}}')
        self.assertEqual(accept(odd), {})

    def test_the_choices_text_is_one_line_per_part(self):
        out = run(PICKER, f"formatChoices({J(PARTS)},{{list:'b'}},{{list:'like it\\n\\nbut   bigger buttons',filter:'x'}})")
        self.assertEqual(out, "list: b - like it but bigger buttons\nfilter: not chosen")
        long = run(PICKER, f"oneLine('x'.repeat(500))")
        self.assertEqual(len(long), 200)

    def test_the_page_stays_small_and_closed(self):
        self.assertLessEqual(len(PICKER.splitlines()), 200, "past 200 lines the recipe says: leave the picker out")
        self.assertIn("Content-Security-Policy", PICKER)
        self.assertIn("default-src 'none'", PICKER)
        for banned in ["fetch(", "XMLHttpRequest", "WebSocket", "importScripts", "eval(", "new Function", "innerHTML", "document.write", "<script src", "<link ", "@import", "url("]:
            with self.subTest(banned):
                self.assertNotIn(banned, PICKER)
        self.assertIn("allow-scripts", PICKER)
        self.assertNotIn("allow-top-navigation", PICKER)
        self.assertNotIn("allow-popups", PICKER)


class Sample(unittest.TestCase):
    setUpClass = classmethod(lambda cls: need_node())

    def test_the_switch_is_off_unless_the_page_is_on_this_machine(self):
        q = "?v_list=c&v_filter=d"
        self.assertEqual(run(SAMPLE, f"chosen({J(q)},true)"), {"list": "c", "filter": "d"})
        self.assertEqual(run(SAMPLE, f"chosen({J(q)},false)"), {"list": "a", "filter": "a"}, "in production the parameter does nothing")
        self.assertEqual(run(SAMPLE, "chosen('?v_list=zzz&v_filter=',true)"), {"list": "a", "filter": "a"}, "unknown versions fall back")
        self.assertEqual(run(SAMPLE, "chosen('',true)"), {"list": "a", "filter": "a"})
        self.assertRegex(SAMPLE, r'\[\"localhost\",\"127\.0\.0\.1\",\"\[::1\]\"\]\.includes\(location\.hostname\)')
        self.assertIn("chosen(location.search,here)", SAMPLE)
        self.assertIn("if(here&&parent!==window)parent.postMessage", SAMPLE, "the app tells the picker nothing in production")

    def test_the_sample_reads_and_writes_nothing(self):
        for banned in ["fetch(", "XMLHttpRequest", "localStorage", "sessionStorage", "document.cookie", "<form", "innerHTML", "http://", "https://"]:
            with self.subTest(banned):
                self.assertNotIn(banned, SAMPLE)

    def test_every_version_is_offered_and_the_filter_works(self):
        self.assertEqual(run(SAMPLE, "PARTS"), {"list": list("abcd"), "filter": list("abcd")})
        self.assertEqual(len(run(SAMPLE, "visible(ORDERS,{status:'all',q:''})")), 8)
        self.assertEqual({r["status"] for r in run(SAMPLE, "visible(ORDERS,{status:'late',q:''})")}, {"late"})
        self.assertEqual(len(run(SAMPLE, "visible(ORDERS,{status:'all',q:' BAKERY '})")), 1)
        self.assertEqual(run(SAMPLE, "visible(ORDERS,{status:'late',q:'bakery'})"), [])

    def test_the_sample_has_the_states_a_version_must_survive(self):
        for state in ["loading", "error", "empty"]:
            self.assertIn(f'mode==="{state}"', SAMPLE)
        self.assertTrue(any(len(r["who"]) > 60 for r in run(SAMPLE, "ORDERS")), "one invented name is long on purpose")


class Files(unittest.TestCase):
    def test_no_dashes_of_the_long_kinds_and_no_non_ascii_in_the_pages(self):
        for p in [FOLDER / "RECIPE.md", FOLDER / "NOTICE.md", FOLDER / "scripts" / "picker.html", FOLDER / "scripts" / "sample" / "app.html"]:
            t = p.read_text(encoding="utf-8")
            self.assertNotIn(chr(0x2013), t, p.name)
            self.assertNotIn(chr(0x2014), t, p.name)
        for t in (PICKER, SAMPLE):
            self.assertTrue(t.isascii())

    def test_the_recipe_names_its_files_and_is_in_the_index_and_registry(self):
        r = (FOLDER / "RECIPE.md").read_text(encoding="utf-8")
        for f in ["scripts/picker.html", "scripts/sample/app.html"]:
            self.assertIn(f, r)
            self.assertTrue((FOLDER / f).is_file())
        self.assertIn("choose-screen-design-by-part/RECIPE.md", (ROOT / "recipes" / "README.md").read_text(encoding="utf-8"))
        ids = {p["id"]: p for p in json.loads((ROOT / "packages.json").read_text(encoding="utf-8"))["packages"]}
        self.assertEqual(ids["choose-screen-design-by-part"]["status"], "candidate")
        for p in ids.values():
            self.assertNotIn("choose-screen-design-by-part", p.get("recipes", []), "rc.1 packages are frozen")


if __name__ == "__main__":
    unittest.main()
