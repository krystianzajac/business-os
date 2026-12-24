"""The ai-ready-website audit script, offline. Recorded pages and a fake network stand in for the internet; the few tests
of the real connection talk only to a server on this computer. Every refusal of the script has a test here.

Run: python3 -I -B -m unittest discover -s tests -p 'test_ai_ready_website.py'
"""
from __future__ import annotations

import ast
import contextlib
import datetime
import importlib.util
import ipaddress
import io
import json
import re
import subprocess
import sys
import threading
import time
import unittest
from http.server import BaseHTTPRequestHandler, ThreadingHTTPServer
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
FIX = ROOT / "tests" / "fixtures" / "ai-ready-website"
FOLDER = ROOT / "recipes" / "ai-ready-website"
SCRIPT = FOLDER / "scripts" / "site_audit.py"

spec = importlib.util.spec_from_file_location("site_audit_under_test", SCRIPT)
A = importlib.util.module_from_spec(spec)
sys.modules["site_audit_under_test"] = A
spec.loader.exec_module(A)

def ip(written: str) -> str:
    """An address written with underscores, so that no address literal sits in the source."""
    return written.replace("_", ".")


SITE = "https://www.example.com"
PUBLIC = ip("93_184_216_34")
HTML = {"content-type": "text/html; charset=utf-8"}
TEXT = {"content-type": "text/plain"}
ROBOTS = "User-agent: *\nAllow: /\nSitemap: https://www.example.com/sitemap.xml\n"
SITEMAP = "<urlset><url><loc>https://www.example.com/</loc><lastmod>2026-12-01</lastmod></url></urlset>"


def page(name: str) -> str:
    return (FIX / name).read_text(encoding="utf-8")


class Web:
    """A recorded site. URL -> (status, headers, body), or a list of those, used one after the other. Unknown URLs are 404."""

    def __init__(self, routes: dict):
        self.routes = dict(routes)
        self.calls: list = []

    def __call__(self, url, ip, deadline, max_bytes):
        self.calls.append(url)
        v = self.routes.get(url, (404, HTML, "not found"))
        if isinstance(v, list):
            v = v.pop(0) if len(v) > 1 else v[0]
        status, headers, body = v
        return A.Response(url, status, {k.lower(): x for k, x in headers.items()}, body)


def build(robots=ROBOTS, home="good.html", extra=None, **kw):
    routes = {SITE + "/robots.txt": (200, TEXT, robots), SITE + "/": (200, HTML, page(home)),
              SITE + "/sitemap.xml": (200, {"content-type": "application/xml"}, SITEMAP),
              SITE + "/llms.txt": (200, TEXT, "# Fernhill\n> Fictional.\n")}
    routes.update(extra or {})
    web, sleeps = Web(routes), []
    return A.Fetcher(transport=web, resolver=lambda h, p: [PUBLIC], sleep=sleeps.append, **kw), web, sleeps


def ids(rep: dict) -> dict:
    return {f["id"]: f for f in rep["findings"]}


def stops(test, fetcher, url=SITE + "/", text=""):
    with test.assertRaises(A.AuditStopped) as cm:
        A.run(url, fetcher)
    test.assertIn(text, str(cm.exception))


class Local:
    """A server on this computer that records what it is sent."""

    def __init__(self, answer):
        self.hits: list = []
        hits = self.hits

        class H(BaseHTTPRequestHandler):
            def do_GET(self):
                hits.append({"method": "GET", "path": self.path, "headers": dict(self.headers)})
                try:
                    answer(self)
                except (BrokenPipeError, ConnectionResetError):
                    pass

            def log_message(self, *a):
                pass

        self.server = ThreadingHTTPServer(("127.0.0.1", 0), H)
        self.port = self.server.server_address[1]
        threading.Thread(target=self.server.serve_forever, daemon=True).start()

    def close(self):
        self.server.shutdown()
        self.server.server_close()


def reply(h, status=200, headers=None, body=b""):
    h.send_response(status)
    for k, v in (headers or {}).items():
        h.send_header(k, v)
    h.send_header("Content-Length", str(len(body)))
    h.end_headers()
    h.wfile.write(body)


class RobotsRules(unittest.TestCase):
    def test_longest_match_wins_and_allow_wins_a_tie(self):
        r = A.Robots("User-agent: *\nDisallow: /shop\nAllow: /shop/public\nDisallow: /tie\nAllow: /tie\n")
        self.assertFalse(r.allowed("AnyBot", SITE + "/shop/cart"))
        self.assertTrue(r.allowed("AnyBot", SITE + "/shop/public/item"))
        self.assertTrue(r.allowed("AnyBot", SITE + "/tie"))

    def test_wildcards_and_end_anchor(self):
        r = A.Robots("User-agent: *\nDisallow: /*.pdf$\nDisallow: /*?session=\n")
        self.assertFalse(r.allowed("x", SITE + "/files/a.pdf"))
        self.assertTrue(r.allowed("x", SITE + "/files/a.pdf.html"))
        self.assertFalse(r.allowed("x", SITE + "/p?session=1"))

    def test_a_named_group_replaces_the_star_group_and_groups_share_rules(self):
        r = A.Robots("User-agent: GPTBot\nUser-agent: CCBot\nDisallow: /\n\nUser-agent: *\nDisallow: /private\n")
        self.assertFalse(r.allowed("GPTBot", SITE + "/"))
        self.assertFalse(r.allowed("ccbot", SITE + "/"))
        self.assertTrue(r.allowed("OAI-SearchBot", SITE + "/"))
        self.assertFalse(r.allowed("OAI-SearchBot", SITE + "/private/x"))

    def test_an_empty_disallow_allows_everything(self):
        self.assertTrue(A.Robots("User-agent: *\nDisallow:\n").allowed("x", SITE + "/a"))

    def test_retry_after_reads_seconds_and_dates_and_refuses_the_rest(self):
        now = datetime.datetime(2026, 12, 24, 12, 0, 0, tzinfo=datetime.timezone.utc)
        self.assertEqual(A.retry_after("7"), 7.0)
        self.assertEqual(A.retry_after("Thu, 24 Dec 2026 12:00:20 GMT", now), 20.0)
        self.assertEqual(A.retry_after("Thu, 24 Dec 2026 11:00:00 GMT", now), 0.0)
        for bad in ("", "soon", "-5", "1e9", "99999999"):
            self.assertIsNone(A.retry_after(bad), bad)

    def test_only_public_addresses_count_as_public(self):
        for ok in (ip("93_184_216_34"), ip("8_8_8_8"), "2606:4700:4700::1111"):
            self.assertTrue(A.public_address(ok), ok)
        for no in ("127.0.0.1", ip("10_1_2_3"), ip("172_16_0_1"), ip("192_168_1_1"), ip("169_254_169_254"), ip("100_64_0_1"), "0.0.0.0", ip("224_0_0_1"),
                   "::1", "fe80::1", "fc00::1", "::ffff:127.0.0.1", "::ffff:" + ip("10_0_0_1"), "not an address"):
            self.assertFalse(A.public_address(no), no)


class RobotsTxtIsObeyed(unittest.TestCase):
    def test_a_disallow_for_the_crawler_stops_before_the_page(self):
        f, web, _ = build(robots="User-agent: SiteAuditRecipe\nDisallow: /\n")
        stops(self, f, text="does not allow")
        self.assertEqual(web.calls, [SITE + "/robots.txt"])

    def test_a_disallow_for_everyone_stops_before_the_page(self):
        f, web, _ = build(robots="User-agent: *\nDisallow: /\n")
        stops(self, f, text="does not allow")
        self.assertEqual(web.calls, [SITE + "/robots.txt"])

    def test_a_server_error_on_robots_stops_the_audit(self):
        f, web, _ = build(extra={SITE + "/robots.txt": (500, TEXT, "")})
        stops(self, f, text="assume complete disallow")
        self.assertEqual(web.calls, [SITE + "/robots.txt"])

    def test_no_answer_for_robots_stops_the_audit(self):
        f, web, _ = build(extra={SITE + "/robots.txt": (0, {}, "")})
        stops(self, f, text="assume complete disallow")
        self.assertEqual(web.calls, [SITE + "/robots.txt"])

    def test_a_missing_robots_file_allows_the_audit(self):
        f, _, _ = build(extra={SITE + "/robots.txt": (404, TEXT, "")})
        self.assertEqual(A.run(SITE + "/", f)["http"], 200)

    def test_optional_files_that_robots_disallows_are_not_requested(self):
        f, web, _ = build(robots="User-agent: *\nDisallow: /llms.txt\nDisallow: /sitemap.xml\n")
        A.run(SITE + "/", f)
        self.assertNotIn(SITE + "/llms.txt", web.calls)
        self.assertNotIn(SITE + "/sitemap.xml", web.calls)

    def test_a_sitemap_on_another_host_is_not_requested(self):
        f, web, _ = build(robots="User-agent: *\nAllow: /\nSitemap: https://cdn.example.org/sitemap.xml\n")
        A.run(SITE + "/", f)
        self.assertNotIn("https://cdn.example.org/sitemap.xml", web.calls)


class RateLimits(unittest.TestCase):
    def limited(self, url, *answers):
        return {url: [(a, {"retry-after": r} if r is not None else {}, "") for a, r in answers]}

    def test_a_429_on_robots_without_retry_after_stops_the_audit(self):
        f, web, _ = build(extra=self.limited(SITE + "/robots.txt", (429, None)))
        stops(self, f, text="Retry-After")
        self.assertEqual(web.calls, [SITE + "/robots.txt"])

    def test_a_429_on_robots_with_an_unreadable_retry_after_stops_the_audit(self):
        f, web, _ = build(extra=self.limited(SITE + "/robots.txt", (429, "tomorrow")))
        stops(self, f, text="Retry-After")
        self.assertEqual(web.calls, [SITE + "/robots.txt"])

    def test_a_retry_after_longer_than_the_limit_stops_the_audit(self):
        f, web, sleeps = build(extra=self.limited(SITE + "/robots.txt", (429, "3600")))
        stops(self, f, text="more than")
        self.assertEqual((web.calls, sleeps), ([SITE + "/robots.txt"], []))

    def test_a_short_retry_after_is_waited_for_once_and_the_audit_goes_on(self):
        f, web, sleeps = build(extra={SITE + "/robots.txt": [(503, {"retry-after": "4"}, ""), (200, TEXT, ROBOTS)]})
        self.assertEqual(A.run(SITE + "/", f)["http"], 200)
        self.assertIn(4.0, sleeps)
        self.assertEqual(web.calls.count(SITE + "/robots.txt"), 2)

    def test_a_429_on_the_page_stops_the_audit(self):
        f, web, _ = build(extra=self.limited(SITE + "/", (429, None)))
        stops(self, f, text="HTTP 429")
        self.assertNotIn(SITE + "/sitemap.xml", web.calls)

    def test_a_503_on_an_optional_file_stops_the_whole_audit(self):
        f, web, _ = build(extra=self.limited(SITE + "/sitemap.xml", (503, None)))
        stops(self, f, text="HTTP 503")
        self.assertNotIn(SITE + "/llms.txt", web.calls)

    def test_a_second_rate_limit_stops_the_audit_even_after_a_wait(self):
        f, web, sleeps = build(extra={SITE + "/robots.txt": [(429, {"retry-after": "1"}, ""), (200, TEXT, ROBOTS)],
                                      SITE + "/": [(503, {"retry-after": "1"}, "")]})
        stops(self, f, text="second rate limit")
        self.assertEqual(sleeps.count(1.0), 1)

    def test_a_limit_that_answers_again_after_the_wait_stops_the_audit(self):
        f, web, _ = build(extra=self.limited(SITE + "/", (429, "2"), (429, "2")))
        stops(self, f, text="again after waiting")
        self.assertEqual(web.calls.count(SITE + "/"), 2)


class Redirects(unittest.TestCase):
    def moved(self, to, code=301):
        return (code, {"location": to}, "")

    def test_a_redirect_to_another_host_stops_and_is_never_followed(self):
        f, web, _ = build(extra={SITE + "/": self.moved("https://other.example.org/")})
        stops(self, f, text="another host")
        self.assertNotIn("https://other.example.org/", web.calls)

    def test_a_redirect_to_the_bare_domain_counts_as_another_host(self):
        f, web, _ = build(extra={SITE + "/": self.moved("https://example.com/")})
        stops(self, f, text="another host")
        self.assertNotIn("https://example.com/", web.calls)

    def test_a_redirect_to_a_path_robots_disallows_stops_before_that_request(self):
        f, web, _ = build(robots="User-agent: *\nDisallow: /private\n", extra={SITE + "/": self.moved("/private/page")})
        stops(self, f, text="does not allow")
        self.assertNotIn(SITE + "/private/page", web.calls)

    def test_http_to_https_on_the_same_host_is_followed_with_every_hop_counted_and_spaced(self):
        f, web, sleeps = build(extra={"http://www.example.com/": self.moved(SITE + "/"),
                                      "http://www.example.com/robots.txt": (200, TEXT, ROBOTS)})
        rep = A.run("http://www.example.com/", f)
        self.assertEqual(rep["final_url"], SITE + "/")
        urls = [r["url"] for r in rep["requests"]]
        self.assertIn("http://www.example.com/", urls)
        self.assertIn(SITE + "/", urls)
        self.assertEqual(len(sleeps), len(urls) - 1)
        self.assertTrue(all(s >= 0.9 for s in sleeps), sleeps)

    def test_too_many_redirects_stop_the_audit(self):
        loop = {SITE + f"/{i}": self.moved(SITE + f"/{i + 1}") for i in range(10)}
        f, web, _ = build(extra={**loop, SITE + "/": self.moved(SITE + "/0")})
        stops(self, f, text="redirects")

    def test_every_redirect_hop_counts_against_the_request_limit(self):
        f, web, _ = build(max_requests=3, extra={SITE + "/": self.moved(SITE + "/a"), SITE + "/a": self.moved(SITE + "/b"),
                                                 SITE + "/b": (200, HTML, page("good.html"))})
        stops(self, f, text="request limit")
        self.assertNotIn(SITE + "/b", web.calls)

    def test_a_redirect_to_an_address_with_a_sign_in_part_is_refused(self):
        f, web, _ = build(extra={SITE + "/": self.moved("https://name@www.example.com/")})
        stops(self, f, text="sign-in")
        self.assertNotIn("https://name@www.example.com/", web.calls)

    def test_a_redirect_to_another_scheme_is_refused(self):
        f, web, _ = build(extra={SITE + "/": self.moved("ftp://www.example.com/file")})
        stops(self, f, text="plain http(s)")
        self.assertEqual(len(web.calls), 2)

    def test_robots_txt_that_redirects_to_another_host_stops_the_audit(self):
        f, web, _ = build(extra={SITE + "/robots.txt": self.moved("https://elsewhere.example.net/robots.txt")})
        stops(self, f, text="another host")
        self.assertEqual(web.calls, [SITE + "/robots.txt"])

    def test_robots_txt_that_redirects_within_the_host_is_read(self):
        f, web, _ = build(extra={SITE + "/robots.txt": self.moved(SITE + "/rules.txt"), SITE + "/rules.txt": (200, TEXT, "User-agent: *\nDisallow: /\n")})
        stops(self, f, text="does not allow")


class Addresses(unittest.TestCase):
    def refused(self, url, resolver=None):
        calls = []

        def echo(host, port):  # an address written in the URL is its own answer; any name resolves to a public address
            try:
                ipaddress.ip_address(host)
                return [host]
            except ValueError:
                return [PUBLIC]

        f = A.Fetcher(transport=lambda *a: calls.append(a), sleep=lambda s: None, resolver=resolver or echo)
        with self.assertRaises(A.AuditStopped):
            A.run(url, f)
        self.assertEqual(calls, [], url)

    def test_private_and_special_addresses_written_in_the_url_are_refused(self):
        for host in (ip("10_0_0_1"), "127.0.0.1", ip("169_254_169_254"), ip("192_168_1_1"), ip("100_64_0_1"), "0.0.0.0", "[::1]", "[::ffff:127.0.0.1]", "[fe80::1]"):
            with self.subTest(host=host):
                self.refused(f"http://{host}/")

    def test_a_name_that_resolves_to_a_private_address_is_refused(self):
        self.refused(SITE + "/", resolver=lambda h, p: [ip("10_0_0_5")])

    def test_a_name_that_resolves_to_one_public_and_one_private_address_is_refused(self):
        self.refused(SITE + "/", resolver=lambda h, p: [PUBLIC, ip("192_168_0_9")])

    def test_a_name_that_resolves_to_nothing_is_refused(self):
        self.refused(SITE + "/", resolver=lambda h, p: [])

    def test_a_name_that_turns_private_after_the_first_lookup_is_stopped_at_that_request(self):
        answers = [[PUBLIC], [PUBLIC], ["127.0.0.1"]]
        web = Web({SITE + "/robots.txt": (200, TEXT, ROBOTS), SITE + "/": (200, HTML, page("good.html"))})
        f = A.Fetcher(transport=web, resolver=lambda h, p: answers.pop(0) if len(answers) > 1 else answers[0], sleep=lambda s: None)
        stops(self, f, text="non-public")
        self.assertEqual(web.calls, [SITE + "/robots.txt", SITE + "/"])

    def test_the_connection_goes_to_the_address_that_was_checked(self):
        seen = []
        web = Web({SITE + "/robots.txt": (200, TEXT, ROBOTS), SITE + "/": (200, HTML, page("good.html"))})
        f = A.Fetcher(transport=lambda url, ip, d, m: (seen.append(ip), web(url, ip, d, m))[1], resolver=lambda h, p: [PUBLIC], sleep=lambda s: None)
        A.run(SITE + "/", f)
        self.assertEqual(set(seen), {PUBLIC})

    def test_an_address_with_a_sign_in_part_is_refused_as_a_whole(self):
        for url in ("https://name@www.example.com/", "https://name:x@www.example.com/", "https://@www.example.com/"):
            with self.subTest(url=url):
                self.refused(url)

    def test_other_schemes_and_empty_hosts_are_refused(self):
        for url in ("ftp://www.example.com/", "file:///etc/hosts", "gopher://www.example.com/", "http:///path", "www.example.com", ""):
            with self.subTest(url=url):
                self.refused(url)


class Limits(unittest.TestCase):
    def test_a_delay_below_one_second_is_raised_to_one(self):
        self.assertEqual(A.Fetcher(delay=0).delay, 1.0)

    def test_requests_are_spaced_at_least_a_second_apart(self):
        f, web, sleeps = build()
        rep = A.run(SITE + "/", f)
        self.assertEqual(len(sleeps), len(rep["requests"]) - 1)
        self.assertTrue(all(s >= 0.9 for s in sleeps), sleeps)

    def test_a_crawl_delay_in_robots_is_honoured(self):
        f, web, sleeps = build(robots="User-agent: *\nCrawl-delay: 5\n")
        A.run(SITE + "/", f)
        self.assertTrue(sleeps and all(s >= 4.9 for s in sleeps), sleeps)

    def test_a_crawl_delay_over_the_limit_stops_the_audit(self):
        f, web, _ = build(robots="User-agent: *\nCrawl-delay: 120\n")
        stops(self, f, text="crawl delay")
        self.assertEqual(web.calls, [SITE + "/robots.txt"])

    def test_the_request_limit_stops_the_audit(self):
        f, web, _ = build(max_requests=2)
        stops(self, f, text="request limit")
        self.assertEqual(len(web.calls), 2)

    def test_a_normal_audit_stays_inside_the_request_limit(self):
        f, web, _ = build()
        self.assertLessEqual(len(A.run(SITE + "/", f)["requests"]), A.MAX_REQUESTS)

    def test_the_time_limit_for_the_whole_audit_stops_it(self):
        now = [0.0]
        web = Web({SITE + "/robots.txt": (200, TEXT, ROBOTS), SITE + "/": (200, HTML, page("good.html"))})

        def slow(url, ip, d, m):
            now[0] += 50
            return web(url, ip, d, m)

        f = A.Fetcher(transport=slow, resolver=lambda h, p: [PUBLIC], sleep=lambda s: None, clock=lambda: now[0], time_limit=90)
        stops(self, f, text="time limit")

    def test_a_page_that_does_not_answer_stops_the_audit(self):
        f, web, _ = build(extra={SITE + "/": (0, {}, "")})
        stops(self, f, text="unreachable")


class RealConnection(unittest.TestCase):
    """The real transport, against a server on this computer."""

    def fetcher(self, server, **kw):
        return A.Fetcher(allow_private=True, sleep=lambda s: None, **kw)

    def serve(self, answer):
        s = Local(answer)
        self.addCleanup(s.close)
        return s, f"http://127.0.0.1:{s.port}"

    def test_only_a_plain_get_is_sent_with_a_generic_user_agent_and_nothing_personal(self):
        def answer(h):
            reply(h, 200, {"Set-Cookie": "session=abc", "Content-Type": "text/html"} if h.path != "/robots.txt" else {"Content-Type": "text/plain"},
                  b"User-agent: *\nAllow: /\n" if h.path == "/robots.txt" else page("good.html").encode())

        s, base = self.serve(answer)
        A.run(base + "/", self.fetcher(s))
        self.assertGreaterEqual(len(s.hits), 2)
        for hit in s.hits:
            h = {k.lower(): v for k, v in hit["headers"].items()}
            self.assertEqual(hit["method"], "GET")
            self.assertRegex(h["user-agent"], r"^SiteAuditRecipe/\S+ \(read-only; one site; obeys robots\.txt\)$")
            for name in ("cookie", "authorization", "referer", "x-forwarded-for", "from"):
                self.assertNotIn(name, h)
            self.assertEqual(h["accept-encoding"], "identity")

    def test_the_connection_goes_to_the_checked_address_and_names_the_host(self):
        s, base = self.serve(lambda h: reply(h, 200, {"Content-Type": "text/plain"}, b"User-agent: *\nAllow: /\n" if h.path == "/robots.txt" else b"<html><body>x</body></html>"))
        f = A.Fetcher(allow_private=True, sleep=lambda s: None, resolver=lambda h, p: ["127.0.0.1"])
        A.run(f"http://site.test:{s.port}/", f)
        self.assertTrue(s.hits)
        self.assertTrue(all(h["headers"].get("Host") == f"site.test:{s.port}" for h in s.hits))

    def test_a_response_over_the_size_limit_is_cut_and_reported(self):
        s, base = self.serve(lambda h: reply(h, 200, {"Content-Type": "text/plain"}, b"x" * 5000))
        f = self.fetcher(s, max_bytes=1000)
        r = f.fetch(base + "/big")
        self.assertEqual((len(r.body), r.truncated), (1000, True))

    def test_a_response_that_arrives_too_slowly_is_given_up_on(self):
        def answer(h):
            h.send_response(200)
            h.send_header("Content-Length", "50")
            h.end_headers()
            for _ in range(50):
                h.wfile.write(b"x")
                h.wfile.flush()
                time.sleep(0.2)

        s, base = self.serve(answer)
        f = self.fetcher(s, read_limit=0.7)
        started = time.monotonic()
        r = f.fetch(base + "/slow")
        self.assertEqual(r.status, 0)
        self.assertIn("time limit", r.error)
        self.assertLess(time.monotonic() - started, 4)

    def test_a_compressed_answer_is_not_read(self):
        s, base = self.serve(lambda h: reply(h, 200, {"Content-Encoding": "gzip", "Content-Type": "text/plain"}, b"\x1f\x8b\x08\x00"))
        r = self.fetcher(s).fetch(base + "/z")
        self.assertEqual(r.body, "")
        self.assertIn("content-encoding", r.error)

    def test_the_default_fetcher_never_reaches_a_server_on_this_computer(self):
        s, base = self.serve(lambda h: reply(h, 200, {}, b"hello"))
        with self.assertRaises(A.AuditStopped):
            A.run(base + "/", A.Fetcher(sleep=lambda s: None))
        self.assertEqual(s.hits, [])

    def test_the_command_line_has_no_way_to_allow_private_addresses(self):
        s, base = self.serve(lambda h: reply(h, 200, {}, b"hello"))
        for extra in ([], ["--allow-private"]):
            r = subprocess.run([sys.executable, "-I", "-B", str(SCRIPT), base + "/", *extra], capture_output=True, text=True, timeout=60)
            self.assertEqual(r.returncode, 2, r.stderr)
        self.assertIn("non-public", r.stderr + subprocess.run([sys.executable, "-I", "-B", str(SCRIPT), base + "/"], capture_output=True, text=True, timeout=60).stderr)
        self.assertEqual(s.hits, [])


class WhatItFinds(unittest.TestCase):
    def audit(self, **kw):
        f, web, _ = build(**kw)
        return A.run(SITE + "/", f)

    def test_a_well_made_page_shows_nothing_to_look_at(self):
        rep = self.audit()
        self.assertEqual([f["id"] for f in rep["findings"] if f["result"] == "look"], [])
        self.assertEqual(ids(rep)["S2"]["result"], "info")
        self.assertEqual(ids(rep)["S11"]["result"], "info")

    def test_the_report_has_no_score_and_says_what_it_did_not_check(self):
        rep = self.audit()
        self.assertFalse({"score", "grade", "rating"} & set(rep))
        self.assertTrue(rep["not_checked"])
        self.assertIn("no audit can show that", " ".join(rep["not_checked"]))
        out = io.StringIO()
        with contextlib.redirect_stdout(out):
            A.print_report(rep)
        self.assertNotRegex(out.getvalue(), r"\d+\s*/\s*100", "no score in the printed report")
        self.assertIn("Not checked", out.getvalue())

    def test_blocking_training_is_reported_and_never_a_problem(self):
        no_training = "User-agent: GPTBot\nUser-agent: ClaudeBot\nUser-agent: Google-Extended\nUser-agent: CCBot\nDisallow: /\n\nUser-agent: *\nAllow: /\n"
        s2 = ids(self.audit(robots=no_training))["S2"]
        self.assertEqual(s2["result"], "info")
        self.assertIn("GPTBot not allowed", s2["detail"])

    def test_a_blocked_search_crawler_is_pointed_out_as_the_owners_decision(self):
        s1 = ids(self.audit(robots="User-agent: OAI-SearchBot\nDisallow: /\n"))["S1"]
        self.assertEqual(s1["result"], "look")
        self.assertIn("OAI-SearchBot", s1["detail"])
        self.assertIn("owner's decision", s1["detail"])

    def test_a_page_built_by_scripts_is_pointed_out(self):
        c = ids(self.audit(home="client_rendered.html"))
        self.assertEqual((c["S4"]["result"], c["S5"]["result"], c["S7"]["result"]), ("look", "look", "look"))
        self.assertIn("do not parse", c["S7"]["detail"])

    def test_noindex_and_nosnippet_are_pointed_out(self):
        self.assertEqual(ids(self.audit(home="poor_markup.html"))["S3"]["result"], "look")
        c = ids(self.audit(extra={SITE + "/": (200, {**HTML, "x-robots-tag": "nosnippet"}, page("good.html"))}))
        self.assertEqual(c["S3"]["result"], "look")

    def test_a_missing_sitemap_is_pointed_out(self):
        c = ids(self.audit(robots="User-agent: *\nAllow: /\n", extra={SITE + "/sitemap.xml": (404, HTML, "")}))
        self.assertEqual(c["S8"]["result"], "look")

    def test_faq_markup_is_noted_as_no_longer_shown_by_google(self):
        faq = page("good.html").replace('"@type": "Product"', '"@type": "FAQPage"')
        self.assertIn("7 May 2026", ids(self.audit(extra={SITE + "/": (200, HTML, faq)}))["S7"]["detail"])

    def test_poor_markup_is_pointed_out_for_agents(self):
        c = ids(self.audit(home="poor_markup.html"))
        for k in ("A2", "A3", "A4", "A5", "A6"):
            self.assertEqual(c[k]["result"], "look", k)
        self.assertIn("only through scripts", c["A4"]["detail"])
        self.assertIn("without a label", c["A6"]["detail"])
        self.assertIn("no action", c["A6"]["detail"])

    def test_a_challenge_page_is_pointed_out(self):
        rep = self.audit(extra={SITE + "/": (403, HTML, page("challenge.html"))})
        self.assertEqual(ids(rep)["A1"]["result"], "look")

    def test_blocked_user_requested_crawlers_are_reported(self):
        d = ids(self.audit(robots="User-agent: Claude-User\nDisallow: /\n"))["S2"]["detail"]
        self.assertIn("Claude-User not allowed", d)


class CommandLine(unittest.TestCase):
    def test_json_output_and_exit_codes(self):
        f, web, _ = build()
        out = io.StringIO()
        with contextlib.redirect_stdout(out):
            self.assertEqual(A.main([SITE + "/", "--json"], fetcher_factory=lambda delay: f), 0)
        rep = json.loads(out.getvalue())
        self.assertEqual(rep["audit"], "ai-ready-website")
        self.assertNotIn("score", rep)
        f, web, _ = build(robots="User-agent: *\nDisallow: /\n")
        err = io.StringIO()
        with contextlib.redirect_stderr(err):
            self.assertEqual(A.main([SITE + "/"], fetcher_factory=lambda delay: f), 2)
        self.assertIn("audit stopped", err.getvalue())
        self.assertIn("requests made", err.getvalue())

    def test_only_the_standard_library_is_imported(self):
        allowed = {"__future__", "argparse", "datetime", "email", "http", "ipaddress", "json", "re", "socket", "ssl", "sys", "time", "urllib", "dataclasses", "html"}
        imported = set()
        for node in ast.walk(ast.parse(SCRIPT.read_text(encoding="utf-8"))):
            if isinstance(node, ast.Import):
                imported |= {a.name.split(".")[0] for a in node.names}
            elif isinstance(node, ast.ImportFrom):
                imported.add((node.module or "").split(".")[0])
        self.assertLessEqual(imported, allowed)

    def test_the_script_writes_no_files_and_sends_nothing_but_get(self):
        src = SCRIPT.read_text(encoding="utf-8")
        for word in ("open(", "write(", "POST", "urlopen", "os.remove", "subprocess"):
            self.assertNotIn(word, src.replace("wfile.write", ""), word)


class RecipeMatchesScript(unittest.TestCase):
    def test_every_checklist_row_is_a_finding_and_every_finding_a_row(self):
        text = (FOLDER / "RECIPE.md").read_text(encoding="utf-8")
        rows = set(re.findall(r"^\| ([SA]\d+) \|", text, re.M))
        f, web, _ = build()
        found = set(ids(A.run(SITE + "/", f)))
        self.assertEqual(found, rows)


if __name__ == "__main__":
    unittest.main()
