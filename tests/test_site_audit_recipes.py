"""The ai-search-ready-site and agent-friendly-site audits, offline: fixture HTML from tests/fixtures/site-audit and a
fake fetcher. Any attempt at a real network call fails the test. Nothing is written.

Run: python3 -I -m unittest discover -s tests -v   (from the repository root)
"""
from __future__ import annotations

import contextlib
import importlib.util
import io
import json
import re
import sys
import unittest
import urllib.error
import urllib.request
from pathlib import Path
from unittest import mock

ROOT = Path(__file__).resolve().parent.parent
FIX = ROOT / "tests" / "fixtures" / "site-audit"
SEARCH_DIR = ROOT / "recipes" / "ai-search-ready-site"
AGENT_DIR = ROOT / "recipes" / "agent-friendly-site"


def load(name: str, path: Path):
    spec = importlib.util.spec_from_file_location(name, path)
    mod = importlib.util.module_from_spec(spec)
    sys.modules[name] = mod
    spec.loader.exec_module(mod)
    return mod


core = load("site_audit", SEARCH_DIR / "scripts" / "site_audit.py")
agent = load("agent_audit", AGENT_DIR / "scripts" / "agent_audit.py")

SITE = "https://www.example.com"
HTML = {"content-type": "text/html; charset=utf-8"}
SITEMAP = "<urlset><url><loc>https://www.example.com/</loc><lastmod>2026-12-01</lastmod></url></urlset>"


def page(name: str) -> str:
    return (FIX / name).read_text(encoding="utf-8")


class FakeWeb:
    """URL -> (HTTP code, headers, body). Unknown URLs answer 404, as a server would."""

    def __init__(self, routes: dict):
        self.routes = routes

    def __call__(self, url: str):
        code, headers, body = self.routes.get(url, (404, {"content-type": "text/html"}, "not found"))
        return core.Response(url, code, headers, body)


def site(robots: str = "User-agent: *\nAllow: /\nSitemap: https://www.example.com/sitemap.xml\n", home: str = "good.html",
         code: int = 200, robots_code: int = 200, extra: dict | None = None):
    routes = {SITE + "/robots.txt": (robots_code, {"content-type": "text/plain"}, robots),
              SITE + "/": (code, HTML, page(home)),
              SITE + "/sitemap.xml": (200, {"content-type": "application/xml"}, SITEMAP),
              SITE + "/llms.txt": (200, {"content-type": "text/plain"}, "# Fernhill\n> Fictional.\n")}
    routes.update(extra or {})
    sleeps: list[float] = []
    return core.Fetcher(get=FakeWeb(routes), sleep=sleeps.append), sleeps


def by_id(rep: dict) -> dict:
    return {c["id"]: c for c in rep["checks"]}


class NoNetwork(unittest.TestCase):
    """Every test in this file runs with real fetching disabled."""

    def setUp(self):
        def refuse(*a, **k):
            raise AssertionError("a test tried to reach the network")
        for target in (mock.patch.object(urllib.request.OpenerDirector, "open", refuse),
                       mock.patch.object(urllib.request, "urlopen", refuse),
                       mock.patch.object(core, "http_get", refuse)):
            target.start()
            self.addCleanup(target.stop)


class RobotsTxt(NoNetwork):
    def test_longest_match_wins_and_allow_wins_a_tie(self):
        r = core.Robots("User-agent: *\nDisallow: /shop\nAllow: /shop/public\nDisallow: /tie\nAllow: /tie\n")
        self.assertFalse(r.allowed("AnyBot", SITE + "/shop/cart"))
        self.assertTrue(r.allowed("AnyBot", SITE + "/shop/public/item"))
        self.assertTrue(r.allowed("AnyBot", SITE + "/tie"))

    def test_wildcards_and_end_anchor(self):
        r = core.Robots("User-agent: *\nDisallow: /*.pdf$\nDisallow: /*?session=\n")
        self.assertFalse(r.allowed("x", SITE + "/files/a.pdf"))
        self.assertTrue(r.allowed("x", SITE + "/files/a.pdf.html"))
        self.assertFalse(r.allowed("x", SITE + "/p?session=1"))

    def test_named_group_replaces_star_and_groups_share_rules(self):
        r = core.Robots("User-agent: GPTBot\nUser-agent: CCBot\nDisallow: /\n\nUser-agent: *\nDisallow: /private\n")
        self.assertFalse(r.allowed("GPTBot", SITE + "/"))
        self.assertFalse(r.allowed("ccbot", SITE + "/"))
        self.assertTrue(r.allowed("OAI-SearchBot", SITE + "/"))
        self.assertFalse(r.allowed("OAI-SearchBot", SITE + "/private/x"))

    def test_empty_disallow_allows_everything(self):
        self.assertTrue(core.Robots("User-agent: *\nDisallow:\n").allowed("x", SITE + "/a"))

    def test_server_error_on_robots_stops_the_audit_before_the_page(self):
        f, _ = site(robots_code=503)
        with self.assertRaises(core.AuditStopped):
            core.run_search(SITE + "/", f)
        self.assertEqual(f.requests, [SITE + "/robots.txt"])

    def test_missing_robots_allows_the_audit(self):
        f, _ = site(robots_code=404)
        self.assertEqual(core.run_search(SITE + "/", f)["http"], 200)

    def test_a_disallow_for_the_auditor_stops_it_before_the_page(self):
        f, _ = site(robots="User-agent: BusinessOS-SiteAudit\nDisallow: /\n")
        with self.assertRaises(core.AuditStopped):
            core.run_search(SITE + "/", f)
        self.assertEqual(f.requests, [SITE + "/robots.txt"])


class Politeness(NoNetwork):
    def test_one_site_few_requests_one_second_apart(self):
        f, sleeps = site()
        rep = core.run_search(SITE + "/", f)
        self.assertLessEqual(len(rep["requests"]), 4)
        self.assertTrue(all(u.startswith(SITE + "/") for u in rep["requests"]))
        self.assertEqual(len(sleeps), len(rep["requests"]) - 1)
        self.assertTrue(all(s >= 0.9 for s in sleeps), sleeps)

    def test_a_delay_below_one_second_is_raised_to_one(self):
        self.assertEqual(core.Fetcher(delay=0).delay, 1.0)

    def test_crawl_delay_is_honoured_and_a_long_one_stops_the_audit(self):
        f, sleeps = site(robots="User-agent: *\nCrawl-delay: 5\n")
        core.run_search(SITE + "/", f)
        self.assertTrue(sleeps and all(s >= 4.9 for s in sleeps[1:]), sleeps)
        f, _ = site(robots="User-agent: *\nCrawl-delay: 120\n")
        with self.assertRaises(core.AuditStopped):
            core.run_search(SITE + "/", f)

    def test_redirects_to_another_site_are_refused(self):
        h = core.SameSiteRedirects()
        req = urllib.request.Request(SITE + "/a")
        with self.assertRaises(urllib.error.HTTPError):
            h.redirect_request(req, None, 301, "Moved", {}, "https://other.example.org/")
        self.assertIsNotNone(h.redirect_request(req, None, 301, "Moved", {}, "https://example.com/b"))

    def test_a_sitemap_on_another_site_is_not_fetched(self):
        f, _ = site(robots="User-agent: *\nAllow: /\nSitemap: https://cdn.example.org/sitemap.xml\n")
        rep = core.run_search(SITE + "/", f)
        self.assertNotIn("https://cdn.example.org/sitemap.xml", rep["requests"])


class SearchAudit(NoNetwork):
    def test_the_good_fixture_passes_every_scored_check(self):
        f, _ = site()
        rep = core.run_search(SITE + "/", f)
        failing = [c for c in rep["checks"] if c["result"] in ("warn", "fail")]
        self.assertEqual(failing, [])
        self.assertEqual(rep["score"], 100)
        self.assertEqual(by_id(rep)["S2"]["result"], "owner")
        self.assertEqual(by_id(rep)["S11"]["result"], "info")

    def test_blocking_training_is_the_owners_choice_and_costs_no_points(self):
        open_site = core.run_search(SITE + "/", site()[0])
        no_training = "User-agent: GPTBot\nUser-agent: ClaudeBot\nUser-agent: Google-Extended\nUser-agent: CCBot\nDisallow: /\n\nUser-agent: *\nAllow: /\n"
        closed = core.run_search(SITE + "/", site(robots=no_training)[0])
        self.assertEqual(open_site["score"], closed["score"])
        self.assertIn("GPTBot blocked", by_id(closed)["S2"]["detail"])

    def test_blocking_a_search_crawler_fails_s1(self):
        rep = core.run_search(SITE + "/", site(robots="User-agent: OAI-SearchBot\nDisallow: /\n")[0])
        self.assertEqual(by_id(rep)["S1"]["result"], "fail")
        self.assertIn("OAI-SearchBot", by_id(rep)["S1"]["detail"])

    def test_a_client_rendered_shell_fails_content_and_broken_json_ld(self):
        rep = core.run_search(SITE + "/", site(home="client_rendered.html")[0])
        c = by_id(rep)
        self.assertEqual(c["S4"]["result"], "fail")
        self.assertEqual(c["S7"]["result"], "fail")
        self.assertEqual(c["S5"]["result"], "fail")
        self.assertLess(rep["score"], 50)

    def test_noindex_and_nosnippet(self):
        c = by_id(core.run_search(SITE + "/", site(home="poor_markup.html")[0]))
        self.assertEqual(c["S3"]["result"], "fail")
        f, _ = site(extra={SITE + "/": (200, {**HTML, "x-robots-tag": "nosnippet"}, page("good.html"))})
        self.assertEqual(by_id(core.run_search(SITE + "/", f))["S3"]["result"], "warn")

    def test_missing_sitemap_is_a_warning(self):
        f, _ = site(robots="User-agent: *\nAllow: /\n", extra={SITE + "/sitemap.xml": (404, HTML, "")})
        self.assertEqual(by_id(core.run_search(SITE + "/", f))["S8"]["result"], "warn")


class AgentAudit(NoNetwork):
    def test_the_good_fixture_passes_every_scored_check(self):
        rep = agent.run_agent(SITE + "/", site()[0])
        self.assertEqual([c for c in rep["checks"] if c["result"] in ("warn", "fail")], [])
        self.assertEqual(rep["score"], 100)
        self.assertLessEqual(len(rep["requests"]), 3)

    def test_poor_markup_is_caught(self):
        c = by_id(agent.run_agent(SITE + "/", site(home="poor_markup.html")[0]))
        self.assertEqual(c["A4"]["result"], "fail")
        self.assertEqual(c["A5"]["result"], "warn")
        self.assertEqual(c["A6"]["result"], "fail")
        self.assertIn("only through JavaScript", c["A6"]["detail"])
        self.assertEqual(c["A7"]["result"], "warn")
        self.assertEqual(c["A8"]["result"], "fail")
        self.assertIn("without a label", c["A8"]["detail"])
        self.assertIn("no action", c["A8"]["detail"])
        self.assertEqual(c["A10"]["result"], "fail")

    def test_a_challenge_page_fails_a1(self):
        rep = agent.run_agent(SITE + "/", site(home="challenge.html", code=403)[0])
        self.assertEqual(by_id(rep)["A1"]["result"], "fail")

    def test_blocked_user_agents_warn(self):
        rep = agent.run_agent(SITE + "/", site(robots="User-agent: Claude-User\nDisallow: /\n")[0])
        self.assertEqual(by_id(rep)["A2"]["result"], "warn")


class CommandLine(NoNetwork):
    def test_json_output_and_exit_codes(self):
        f, _ = site()
        out = io.StringIO()
        with mock.patch.object(core, "Fetcher", lambda delay: f), contextlib.redirect_stdout(out):
            self.assertEqual(core.main([SITE + "/", "--json"]), 0)
        self.assertEqual(json.loads(out.getvalue())["recipe"], "ai-search-ready-site")
        err = io.StringIO()
        with contextlib.redirect_stderr(err):
            self.assertEqual(core.main(["ftp://example.com/"]), 2)
        self.assertIn("not an http(s) URL", err.getvalue())


class RecipesMatchScripts(unittest.TestCase):
    """Every automated check in a script is a checklist row of its recipe, and every row marked automated is a check."""

    def rows(self, recipe: Path, prefix: str) -> dict:
        text = (recipe / "RECIPE.md").read_text(encoding="utf-8")
        checklist = text.split("\n## Checklist\n", 1)[1].split("\n## ", 1)[0]
        return dict(re.findall(rf"^\| ({prefix}\d+) \| [^|]+ \| (automated|manual|owner)[^|]* \|", checklist, re.M))

    def test_ids_agree(self):
        f, _ = site()
        for recipe, prefix, run in ((SEARCH_DIR, "S", core.run_search), (AGENT_DIR, "A", agent.run_agent)):
            with self.subTest(recipe=recipe.name), mock.patch.object(core, "http_get", None):
                script_ids = {c["id"] for c in run(SITE + "/", site()[0])["checks"]}
                rows = self.rows(recipe, prefix)
                automated = {k for k, v in rows.items() if v in ("automated", "owner")}
                self.assertEqual(script_ids, automated)


if __name__ == "__main__":
    unittest.main()
