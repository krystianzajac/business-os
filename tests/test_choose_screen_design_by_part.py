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
PREVIEW_LINE = 'const PREVIEW = "";'


def need_node():
    assert NODE, "node is needed to run the logic of the pages; install it, this test is never skipped"


def logic(page):
    m = re.search(r'<script id="logic">(.*?)</script>', page, re.S)
    assert m, "no logic block"
    return m.group(1)


def build(page, production):
    """The sample's tiny build step. A preview build is the file as written. A production build drops every line or block
    marked as preview-only and switches on the lines marked as production. This shows what a build can remove; it does not
    show what a real project's build removes: that is the adopter's own test."""
    out, skipping = [], False
    for line in page.split("\n"):
        if line.strip() == "//@preview-start":
            skipping = production
        elif line.strip() == "//@preview-end":
            skipping = False
        elif skipping or (production and line.rstrip().endswith("//@preview")):
            continue
        elif production and line.startswith("//@production: "):
            out.append(line[len("//@production: "):])
        else:
            out.append(line)
    return "\n".join(out)


def run(page, expr, preview=""):
    """Evaluate one JavaScript expression after the page's logic block; return its JSON. `preview` fills the PREVIEW constant."""
    block = logic(page)
    if page is PICKER:
        assert block.count(PREVIEW_LINE) == 1, "the PREVIEW constant is not in its place"
        block = block.replace(PREVIEW_LINE, "const PREVIEW = " + json.dumps(preview) + ";", 1)
    code = block + "\nconsole.log(JSON.stringify(" + expr + "));"
    r = subprocess.run([NODE, "-"], input=code, capture_output=True, text=True, timeout=30, cwd=str(FOLDER))
    assert r.returncode == 0, r.stderr
    return json.loads(r.stdout)


PARTS = [{"part": "list", "title": "The list", "versions": [{"id": "a", "name": "Table"}, {"id": "b", "name": "Cards"}, {"id": "c", "name": "Version c"}]},
         {"part": "filter", "title": "filter", "versions": [{"id": "a", "name": "Version a"}, {"id": "b", "name": "Version b"}]}]
PLAIN = [{"part": "list", "title": "The list", "versions": [{"id": "a", "name": "Table"}, {"id": "b", "name": "Cards"}, "c"]},
         {"part": "filter", "versions": ["a", "b"]}]
J = json.dumps


class Picker(unittest.TestCase):
    setUpClass = classmethod(lambda cls: need_node())

    def test_parts_must_be_well_formed(self):
        ok = run(PICKER, f"parseParts({J(J(PLAIN))})")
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
            "a name with a tag": J([{"part": "list", "versions": [{"id": "a", "name": "<b>x</b>"}, "b"]}]),
            "a name that is too long": J([{"part": "list", "versions": [{"id": "a", "name": "x" * 31}, "b"]}]),
            "a name with a line break": J([{"part": "list", "versions": [{"id": "a", "name": "x\ny"}, "b"]}]),
            "a title that is not text": J([{"part": "list", "title": 5, "versions": ["a", "b"]}]),
            "a version that is a number": J([{"part": "list", "versions": [{"id": 1}, "b"]}]),
        }
        for why, text in bad.items():
            with self.subTest(why):
                self.assertIn("error", run(PICKER, f"parseParts({J(text)})"))

    def test_without_a_built_in_preview_only_this_machine_is_loaded(self):
        for url in ["http://localhost:8000/a.html", "http://127.0.0.1/x?y=1"]:
            with self.subTest(url):
                self.assertIn("url", run(PICKER, f"checkAddress({J(url)})"))
        refused = ["https://example.test/", "http://127.0.0.1.example.test/", "http://localhost@example.test/", "http://user:pw@127.0.0.1/",
                   "file:///etc/passwd", "javascript:alert(1)", "data:text/html,x", "ftp://127.0.0.1/", "not an address", "http://internal-host/",
                   "http://localhost.example.test/", "http://[::1]:3000/", "https://preview.example.test/app"]
        for url in refused:
            with self.subTest(url):
                self.assertIn("error", run(PICKER, f"checkAddress({J(url)})"))

    def test_a_built_in_preview_address_is_exact_and_https(self):
        pre = "https://preview.example.test"
        self.assertEqual(run(PICKER, "previewOrigin()", pre), pre)
        self.assertEqual(run(PICKER, "previewOrigin()"), "", "empty by default")
        for bad in ["http://preview.example.test", "https://preview.example.test/path", "https://preview.example.test/", "nonsense", "https://user@preview.example.test"]:
            with self.subTest("a bad constant: " + bad):
                self.assertEqual(run(PICKER, "previewOrigin()", bad), "")
                self.assertIn("error", run(PICKER, "checkAddress('https://preview.example.test/app')", bad))
        self.assertIn("url", run(PICKER, "checkAddress('https://preview.example.test/app?x=1')", pre))
        for url in ["https://preview.example.test:8443/app", "http://preview.example.test/app", "https://other.example.test/app",
                    "https://preview.example.test.evil.test/app", "https://example.test/", "https://preview.example.test@other.example.test/"]:
            with self.subTest(url):
                self.assertIn("error", run(PICKER, f"checkAddress({J(url)})", pre))
        self.assertIn("url", run(PICKER, "checkAddress('http://127.0.0.1:8000/a')", pre), "this machine still works")

    def test_the_address_carries_only_known_parts_and_versions(self):
        base = "new URL('http://127.0.0.1:8000/app.html?keep=1&v_list=z')"
        got = run(PICKER, f"buildUrl({{href:{base}.href}},{J(PARTS)},{{list:'b',filter:'c'}},7)")
        self.assertEqual(got, "http://127.0.0.1:8000/app.html?keep=1&picker_load=7&v_list=b")
        self.assertEqual(run(PICKER, f"buildUrl({{href:{base}.href}},{J(PARTS)},{{}},8)"), "http://127.0.0.1:8000/app.html?keep=1&picker_load=8")

    def test_messages_from_the_app_are_untrusted(self):
        win = "FRAME"
        def accept(ev):
            return run(PICKER, f"acceptMessage({ev},{J(win)},{J(PARTS)},7)")
        good = '{"source":"FRAME","origin":"null","data":{"type":"shown","load":7,"shown":{"list":"b","filter":"a"}}}'
        self.assertEqual(accept(good), {"list": "b", "filter": "a"})
        cases = {
            "another window": good.replace('"FRAME"', '"OTHER"', 1),
            "the origin of a page that is not sandboxed": good.replace('"origin":"null"', '"origin":"http://127.0.0.1:8000"'),
            "no data": '{"source":"FRAME","origin":"null"}',
            "text data": '{"source":"FRAME","origin":"null","data":"shown"}',
            "another type": good.replace('"type":"shown"', '"type":"other"'),
            "shown is a list": good.replace('{"list":"b","filter":"a"}', '["b"]'),
            "no message": "null",
            "a late message of an earlier load": good.replace('"load":7', '"load":6'),
            "no load number": good.replace('"load":7,', ''),
            "the load number as text": good.replace('"load":7', '"load":"7"'),
        }
        for why, ev in cases.items():
            with self.subTest(why):
                self.assertIsNone(accept(ev))
        # Values that are not a known version of a known part are dropped, whatever else the message carries.
        odd = ('{"source":"FRAME","origin":"null","data":{"type":"shown","load":7,'
               '"shown":{"list":"<img src=x>","filter":7,"extra":"a","__proto__":"a","constructor":"a"}}}')
        self.assertEqual(accept(odd), {})

    def test_a_setup_link_is_checked_like_typed_input(self):
        from urllib.parse import quote
        def link(**kw):
            s = {"app": "http://127.0.0.1:8000/sample/app.html", "parts": PLAIN}
            s.update(kw)
            return "#setup=" + quote(J(s), safe="")
        got = run(PICKER, f"parseSetup({J(link())})")
        self.assertEqual(got["app"], "http://127.0.0.1:8000/sample/app.html")
        self.assertEqual(got["parts"][0]["versions"][2], {"id": "c", "name": "Version c"})
        self.assertEqual(run(PICKER, "parseSetup('')"), {}, "no link: nothing starts")
        bad = {"a foreign app": link(app="https://example.test/"), "no app": link(app=5), "damaged": "#setup=%7B", "another kind of hash": "#x=1",
               "bad parts": link(parts=[{"part": "A", "versions": ["a", "b"]}]), "no parts": link(parts=None), "the old key for a preview address": link(stated="https://preview.example.test"), "the old key, empty": link(stated=""), "another key": link(extra=1),
               "a remote app named by the link": link(app="https://preview.example.test/app"),
               "too long": "#setup=" + "x" * 6000, "not an object": "#setup=" + quote("[1]"), "a bad escape": "#setup=%E0%A4%A"}
        for why, h in bad.items():
            with self.subTest(why):
                got = run(PICKER, f"parseSetup({J(h)})")
                self.assertIn("error", got)
                self.assertNotIn("app", got, "nothing is loaded")
        remote = link(app="https://preview.example.test/app")
        self.assertIn("error", run(PICKER, f"parseSetup({J(remote)})"), "the link cannot vouch for a remote address")
        self.assertIn("app", run(PICKER, f"parseSetup({J(remote)})", "https://preview.example.test"), "the page's own constant can")
        self.assertIn("error", run(PICKER, f"parseSetup({J(remote)})", "https://other.example.test"))
        self.assertIn("error", run(PICKER, f"parseSetup({J(link(stated='https://preview.example.test'))})", "https://preview.example.test"), "the old key stays refused")

    def test_next_and_previous_wrap_and_the_next_part_skips_picked_ones(self):
        vs = [{"id": i} for i in "abc"]
        self.assertEqual(run(PICKER, f"cycle({J(vs)},'c',1)"), "a")
        self.assertEqual(run(PICKER, f"cycle({J(vs)},'a',-1)"), "c")
        parts = [{"part": x} for x in ("p", "q", "r")]
        self.assertEqual(run(PICKER, f"nextPart({J(parts)},{{}},0)"), 1)
        self.assertEqual(run(PICKER, f"nextPart({J(parts)},{{q:'a'}},0)"), 2)
        self.assertEqual(run(PICKER, f"nextPart({J(parts)},{{p:'a',q:'a',r:'a'}},2)"), 3, "all picked: done")
        self.assertEqual(run(PICKER, f"nextPart({J(parts)},{{p:'a',q:'a'}},0)"), 2, "after a change, back to the unpicked one")

    def test_the_default_setup_is_the_sample(self):
        m = re.search(r'<textarea id="parts"[^>]*>(.*?)</textarea>', PICKER, re.S)
        self.assertEqual(json.loads(m.group(1)), [{"part": k, "title": json.loads(m.group(1))[i]["title"], "versions": v}
                                                  for i, (k, v) in enumerate(run(SAMPLE, "PARTS").items())])

    def test_a_choice_needs_the_app_to_show_the_version_selected_now(self):
        cur = "{list:'b'}"
        self.assertTrue(run(PICKER, f"isShown({{list:'b'}},{cur},'list')"))
        self.assertFalse(run(PICKER, f"isShown({{list:'a'}},{cur},'list')"), "the wrong version")
        self.assertFalse(run(PICKER, f"isShown({{}},{cur},'list')"), "no confirmation")
        self.assertFalse(run(PICKER, "isShown({list:'a'},{},'list')"), "nothing selected")
        self.assertFalse(run(PICKER, f"isShown({{constructor:'x'}},{{}},'constructor')"))
        # The page wires the button to this check, and a reload gets a new number.
        self.assertIn("g.disabled=!ok", PICKER)
        self.assertIn('stuck?"Not shown yet":"Loading ..."', PICKER)
        self.assertIn("if(!isShown(shown,cur,p.part))return;picks", PICKER, "the click handler checks again")
        self.assertIn("loadNo++", PICKER)
        self.assertIn("The app has not shown this version. Try again, or tell the agent.", PICKER)

    def test_the_choices_text_is_one_line_per_part(self):
        out = run(PICKER, f"formatChoices({J(PARTS)},{{list:'b'}},{{list:'like it\\n\\nbut   bigger buttons',filter:'x'}})")
        self.assertEqual(out, "list: b, Cards - like it but bigger buttons\nfilter: not chosen")
        long = run(PICKER, f"oneLine('x'.repeat(500))")
        self.assertEqual(len(long), 200)

    def test_the_page_stays_small_and_closed(self):
        self.assertLessEqual(len(PICKER.splitlines()), 250, "past 250 lines the recipe says: leave the picker out")
        self.assertIn("Content-Security-Policy", PICKER)
        self.assertIn("default-src 'none'", PICKER)
        for banned in ["fetch(", "XMLHttpRequest", "WebSocket", "importScripts", "eval(", "new Function", "innerHTML", "document.write", "<script src", "<link ", "@import", "url("]:
            with self.subTest(banned):
                self.assertNotIn(banned, PICKER)
        self.assertIn('sandbox="allow-scripts"', PICKER, "only what the sample needs")
        self.assertNotIn("allow-same-origin", PICKER)
        self.assertNotIn("allow-forms", PICKER)
        self.assertIn('"Showing: "+base.origin', PICKER, "the checked address is always shown")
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

    def test_the_production_build_holds_no_switch_and_no_other_version(self):
        preview, prod = build(SAMPLE, False), build(SAMPLE, True)
        needles = ["chosen", "PARTS", "v_", "picker_load", "postMessage", "module.exports", "Cards", "Grouped", "Compact rows", "Dropdown", "Buttons", "Search", "Tabs",
                   'v==="b"', 'v==="c"', 'v==="d"', "location.search", "location.hostname", "localhost"]
        for n in needles:
            with self.subTest(n):
                self.assertIn(n, preview, "positive control: the same search finds it in the preview build")
                self.assertNotIn(n, prod, "the shipped build must not hold it")
        self.assertNotIn("@preview", prod)
        self.assertNotIn("@production", prod)
        self.assertIn("Rivera Bakery", prod, "the normal screen is still there")
        self.assertIn('const V={list:"a",filter:"a"}', prod)
        self.assertIn('v==="a"', prod)
        for name, code in (("preview", preview), ("production", prod)):
            with self.subTest("parses: " + name):
                r = subprocess.run([NODE, "--check", "--input-type=commonjs", "-"], input="\n".join(re.findall(r"<script[^>]*>(.*?)</script>", code, re.S)), capture_output=True, text=True, timeout=30)
                self.assertEqual(r.returncode, 0, r.stderr)

    def test_the_sample_confirms_only_what_is_on_screen(self):
        V = "{list:'b',filter:'c'}"
        for mode, rows, listed in [("ready", 8, True), ("ready", 1, True), ("ready", 0, False), ("loading", 8, False), ("empty", 0, False), ("error", 8, False)]:
            with self.subTest(f"{mode} with {rows} rows"):
                got = run(SAMPLE, f"rendered({J(mode)},{rows},{V})")
                self.assertEqual(got.get("filter"), "c", "the filter is on screen in every state")
                self.assertEqual("list" in got, listed)
                # The picker's rule on that answer: the list can be picked only when it is confirmed.
                self.assertEqual(run(PICKER, f"isShown({J(got)},{{list:'b'}},'list')"), listed)
                self.assertTrue(run(PICKER, f"isShown({J(got)},{{filter:'c'}},'filter')"))
        self.assertIn("shown:rendered(mode,shownRows,V)", SAMPLE, "the message carries what is rendered, not what was asked for")

    def test_the_sample_reads_and_writes_nothing(self):
        for banned in ["fetch(", "XMLHttpRequest", "localStorage", "sessionStorage", "document.cookie", "<form", "innerHTML", "http://", "https://"]:
            with self.subTest(banned):
                self.assertNotIn(banned, SAMPLE)

    def test_every_version_is_offered_and_the_filter_works(self):
        self.assertEqual({k: [v["id"] for v in vs] for k, vs in run(SAMPLE, "PARTS").items()}, {"list": list("abcd"), "filter": list("abcd")})
        self.assertTrue(all(v["name"] for vs in run(SAMPLE, "PARTS").values() for v in vs))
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
