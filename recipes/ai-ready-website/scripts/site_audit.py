#!/usr/bin/env python3
"""Read-only audit of one web page of one site, for the ai-ready-website recipe.

Standard library only. It sends GET requests and nothing else: no forms, no cookies, no sign-in. It reports
what it saw on one page at one time. It gives no score, and it cannot show that any search engine or assistant
will find, rank or quote the site.

Politeness, all enforced for every request, redirects included:
  - one origin (scheme, host and port): every request goes to the origin of the URL given. A redirect to another
    origin, http to https included, stops the audit and says which address to start again with;
  - robots.txt is read first and obeyed for every page and every redirect hop; a robots.txt that cannot be read
    because of a server error, a rate limit or a redirect to another host stops the audit;
  - at most MAX_REQUESTS requests, MIN_DELAY seconds apart (or the Crawl-delay of robots.txt, up to MAX_CRAWL_DELAY);
  - on HTTP 429 or 503 it waits as Retry-After says (at most MAX_RETRY_WAIT seconds, once in the whole audit),
    otherwise it stops; it never carries on after a second rate limit;
  - only public internet addresses: the host name is resolved before every request, every address it resolves to
    must be public, and the connection goes to the address that was checked;
  - an address with a sign-in part (an at sign before the host) is refused as a whole;
  - one deadline, TIME_LIMIT seconds from the start, for name lookup, waits, connection, headers and body; the time left
    is checked immediately before each blocking step, and nothing starts once it has passed. MAX_BYTES per response and READ_TIME_LIMIT seconds per response as well;
  - everything that comes from the site is shown with control characters, escape sequences and direction marks
    written out (see `safe`), on screen, on the error output and in the JSON.

Usage: python3 -I site_audit.py URL [--json] [--delay SECONDS]
Exit status: 0 the audit ran (read what it found and what it did not check); 2 it stopped or could not run.
"""
from __future__ import annotations

import argparse
import datetime
import email.utils
import http.client
import ipaddress
import json
import re
import socket
import ssl
import sys
import threading
import time
import urllib.parse
from dataclasses import dataclass, field
from html.parser import HTMLParser

VERSION = "1.0.0-rc.1"
CRAWLER_NAME = "SiteAuditRecipe"
USER_AGENT = f"{CRAWLER_NAME}/{VERSION} (read-only; one site; obeys robots.txt)"
MAX_REQUESTS = 6
MIN_DELAY = 1.0
MAX_CRAWL_DELAY = 30.0
MAX_RETRY_WAIT = 30.0
MAX_REDIRECTS = 3
MAX_BYTES = 1_000_000
ROBOTS_BYTES = 512_000  # RFC 9309 asks crawlers to read at least 500 KiB
CONNECT_TIMEOUT = 10.0
READ_TIME_LIMIT = 15.0
TIME_LIMIT = 90.0

# Crawler names as each maker documents them (sources in the recipe).
SEARCH_CRAWLERS = ("Googlebot", "Bingbot", "OAI-SearchBot", "Claude-SearchBot", "PerplexityBot")
TRAINING_CRAWLERS = ("GPTBot", "ClaudeBot", "Google-Extended", "Applebot-Extended")
USER_REQUESTED = ("ChatGPT-User", "Claude-User", "Perplexity-User")

ORG_TYPES = {"organization", "corporation", "localbusiness", "professionalservice", "store", "onlinebusiness",
             "ngo", "educationalorganization", "medicalbusiness", "legalservice", "financialservice",
             "homeandconstructionbusiness", "foodestablishment", "person"}


class AuditStopped(Exception):
    """The audit refuses to go on. The reason is the message."""


# ---------------------------------------------------------------- fetching


@dataclass
class Response:
    url: str
    status: int
    headers: dict
    body: str
    error: str = ""
    truncated: bool = False


def public_address(ip: str) -> bool:
    """True only for an address on the public internet (not private, loopback, link-local, shared, multicast or reserved)."""
    try:
        a = ipaddress.ip_address(ip.split("%", 1)[0])
    except ValueError:
        return False
    if isinstance(a, ipaddress.IPv6Address) and a.ipv4_mapped is not None:
        a = a.ipv4_mapped
    return a.is_global and not a.is_multicast


def resolve(host: str, port: int) -> list:
    try:
        return sorted({i[4][0] for i in socket.getaddrinfo(host, port, type=socket.SOCK_STREAM)})
    except OSError as e:
        raise AuditStopped(f"cannot resolve {host}: {e}")


def origin_of_url(url: str) -> tuple:
    """(scheme, host, port) of an address; port 80 or 443 when none is written."""
    p = urllib.parse.urlsplit(url)
    scheme = p.scheme.lower()
    return (scheme, (p.hostname or "").lower(), (443 if scheme == "https" else 80) if p.port is None else p.port)


def origin_text(origin: tuple) -> str:
    scheme, host, port = origin
    shown = f"[{host}]" if ":" in host else host
    return f"{scheme}://{shown}" + ("" if port == (443 if scheme == "https" else 80) else f":{port}")


def check_address(url: str) -> tuple:
    """The origin of a plain http(s) address; anything else, including an address with a sign-in part, is refused."""
    p = urllib.parse.urlsplit(url)
    try:
        origin = origin_of_url(url)
    except ValueError:
        origin = ("", "", 0)
    if p.scheme not in ("http", "https") or not p.hostname or "@" in p.netloc or origin[2] == 0:
        raise AuditStopped(f"not a plain http(s) address without a sign-in part: {url}")
    return origin


def host_key(url: str) -> str:
    return (urllib.parse.urlsplit(url).hostname or "").lower()


def hang_up(sock) -> None:
    """Ends a connection from another thread; shutdown is what wakes a read that is waiting."""
    try:
        sock.shutdown(socket.SHUT_RDWR)
    except OSError:
        pass
    try:
        sock.close()
    except OSError:
        pass


class TimeUp(Exception):
    pass


def http_transport(url: str, ip: str, remaining: float, max_bytes: int, clock=time.monotonic, connect=socket.create_connection) -> Response:
    """One GET to an address that has already been checked, in at most `remaining` seconds in all. The time left is
    checked immediately before each blocking step (connect, handshake, send, headers, every read) and each step is given
    no more than that. No redirect is followed here."""
    limit = clock() + remaining
    p = urllib.parse.urlsplit(url)
    host, https = p.hostname, p.scheme == "https"
    port = origin_of_url(url)[2]
    path = (p.path or "/") + (f"?{p.query}" if p.query else "")
    held: list = []
    timer = None
    conn = None

    def left() -> float:
        t = limit - clock()
        if t <= 0:
            raise TimeUp()
        return t

    try:
        sock = connect((ip, port), timeout=min(CONNECT_TIMEOUT, left()))
        held.append(sock)
        timer = threading.Timer(left(), lambda: [hang_up(x) for x in held])
        timer.daemon = True
        timer.start()
        if https:
            context = ssl.create_default_context()
            sock = context.wrap_socket(sock, server_hostname=host, do_handshake_on_connect=False)
            held.append(sock)
            sock.settimeout(min(CONNECT_TIMEOUT, left()))
            sock.do_handshake()
        conn = http.client.HTTPConnection(host, port)
        conn.sock = sock
        shown = host if port == (443 if https else 80) else f"{host}:{port}"
        sock.settimeout(min(CONNECT_TIMEOUT, left()))
        conn.request("GET", path, headers={"Host": shown, "User-Agent": USER_AGENT, "Accept": "text/html,text/plain,*/*;q=0.5",
                                           "Accept-Encoding": "identity", "Connection": "close"})
        sock.settimeout(min(CONNECT_TIMEOUT, left()))
        r = conn.getresponse()
        headers: dict = {}
        for name, value in r.getheaders():  # a header sent more than once is joined; X-Robots-Tag fields stay apart
            name = name.lower()
            headers[name] = f"{headers[name]}{chr(10) if name == 'x-robots-tag' else ', '}{value}" if name in headers else value
        raw, truncated = b"", False
        try:
            while not r.isclosed():
                sock.settimeout(min(CONNECT_TIMEOUT, left()))
                chunk = r.read1(min(16384, max_bytes + 1 - len(raw)))
                if not chunk:
                    break
                raw += chunk
                if len(raw) > max_bytes:
                    raw, truncated = raw[:max_bytes], True
                    break
        except http.client.IncompleteRead:
            return Response(url, r.status, headers, "", "the body ended before its declared end")
        left()  # a connection ended by the timer reads as the end of the answer
        if r.length and not truncated:
            return Response(url, r.status, headers, "", "the body ended before its declared end")
        enc = headers.get("content-encoding", "identity").lower()
        if enc not in ("identity", ""):
            return Response(url, r.status, headers, "", f"content-encoding {enc} not read")
        return Response(url, r.status, headers, decode(raw, r.headers.get_content_charset()), "", truncated)
    except TimeUp:
        return Response(url, 0, {}, "", "time limit reached")
    except (http.client.HTTPException, OSError, ValueError) as e:
        if limit - clock() <= 0:
            return Response(url, 0, {}, "", "time limit reached")
        return Response(url, 0, {}, "", f"{type(e).__name__}: {e}")
    finally:
        if timer is not None:
            timer.cancel()
        if conn is not None:
            conn.close()
        for x in held:
            try:
                x.close()
            except OSError:
                pass


def decode(raw: bytes, charset) -> str:
    try:
        return raw.decode(charset or "utf-8", errors="replace")
    except LookupError:
        return raw.decode("utf-8", errors="replace")


def retry_after(value: str, now=None):
    """Seconds from a Retry-After value (whole seconds or an HTTP date), or None if it cannot be read."""
    value = (value or "").strip()
    if re.fullmatch(r"\d{1,6}", value):
        return float(value)
    try:
        when = email.utils.parsedate_to_datetime(value)
    except (TypeError, ValueError):
        return None
    if when.tzinfo is None:
        when = when.replace(tzinfo=datetime.timezone.utc)
    return max(0.0, (when - (now or datetime.datetime.now(datetime.timezone.utc))).total_seconds())


class Fetcher:
    """Polite, sequential GETs to one origin (scheme, host and port). Every rule in the module description is applied
    here, to every request. One deadline, TIME_LIMIT seconds from the start, covers name lookup, waits, connection,
    headers and body; nothing starts once it has passed.

    `transport`, `resolver`, `sleep` and `clock` can be replaced so tests run without the internet. `allow_private`
    exists only so that a test can talk to a server on the same computer; the command line has no such option."""

    def __init__(self, delay: float = MIN_DELAY, transport=http_transport, resolver=resolve, sleep=time.sleep,
                 clock=time.monotonic, allow_private: bool = False, max_requests: int = MAX_REQUESTS,
                 time_limit: float = TIME_LIMIT, read_limit: float = READ_TIME_LIMIT, max_bytes: int = MAX_BYTES):
        self.delay = max(delay, MIN_DELAY)
        self.transport, self.resolver, self.sleep, self.clock = transport, resolver, sleep, clock
        self.allow_private, self.max_requests = allow_private, max_requests
        self.time_limit, self.read_limit, self.max_bytes = time_limit, read_limit, max_bytes
        self.origin = None
        self.robots = None  # set once robots.txt is read; from then on every request is checked against it
        self.log: list = []  # (url, status)
        self._last = None
        self._started = clock()
        self._waited = False

    @property
    def requests(self) -> list:
        return [u for u, _ in self.log]

    def remaining(self) -> float:
        return max(0.0, self.time_limit - (self.clock() - self._started))

    def use_robots(self, robots) -> None:
        wait = robots.delay_for(CRAWLER_NAME)
        if wait > MAX_CRAWL_DELAY:
            raise AuditStopped(f"robots.txt asks for a crawl delay of {wait:g}s; the audit stops rather than wait")
        self.delay = max(self.delay, wait)
        self.robots = robots

    def fetch(self, url: str, is_robots: bool = False) -> Response:
        hops = 0
        while True:
            r = self._one(url, is_robots)
            if r.status in (429, 503):
                r = self._rate_limited(r, url, is_robots)
            if 300 <= r.status < 400 and r.headers.get("location"):
                hops += 1
                if hops > MAX_REDIRECTS:
                    raise AuditStopped(f"more than {MAX_REDIRECTS} redirects from {url}")
                url = urllib.parse.urljoin(r.url, r.headers["location"])
                continue
            return r

    def _rate_limited(self, r: Response, url: str, is_robots: bool) -> Response:
        wait = retry_after(r.headers.get("retry-after", ""))
        what = f"HTTP {r.status} from {r.url}"
        if self._waited:
            raise AuditStopped(f"{what}: a second rate limit; the audit stops")
        if wait is None:
            raise AuditStopped(f"{what} without a readable Retry-After; the audit stops")
        if wait > MAX_RETRY_WAIT:
            raise AuditStopped(f"{what} asks to wait {wait:g}s, more than the {MAX_RETRY_WAIT:g}s this audit will wait; it stops")
        if wait >= self.remaining():
            raise AuditStopped(f"{what} asks to wait {wait:g}s, which would pass the time limit of the audit; it stops")
        self._waited = True
        self.sleep(wait)
        self._last = self.clock()
        r = self._one(url, is_robots)
        if r.status in (429, 503):
            raise AuditStopped(f"HTTP {r.status} from {r.url} again after waiting; the audit stops")
        return r

    def _resolve(self, host: str, port: int) -> list:
        """The name lookup, given up on when the deadline comes."""
        box: dict = {}

        def work():
            try:
                box["found"] = self.resolver(host, port)
            except BaseException as e:  # reported by the caller
                box["failed"] = e

        t = threading.Thread(target=work, daemon=True)
        t.start()
        t.join(self.remaining())
        if t.is_alive():
            raise AuditStopped(f"time limit of {self.time_limit:g}s for the audit reached while looking up {host}")
        if "failed" in box:
            raise box["failed"]
        return box["found"]

    def _check_origin(self, url: str, origin: tuple) -> None:
        if self.origin is None:
            self.origin = origin
        elif origin != self.origin:
            raise AuditStopped(f"{url} is on another origin than {origin_text(self.origin)} (host, scheme or port differs); "
                               f"the audit covers one origin. Start again with {url} as the address")

    def _one(self, url: str, is_robots: bool) -> Response:
        origin = check_address(url)
        self._check_origin(url, origin)
        if self.robots is not None and not is_robots and not self.robots.allowed(CRAWLER_NAME, url):
            raise AuditStopped(f"robots.txt does not allow {CRAWLER_NAME} to fetch {url}; the audit stops")
        if len(self.log) >= self.max_requests:
            raise AuditStopped(f"request limit of {self.max_requests} reached")
        self._time_left(f"before {url}")
        addresses = self._resolve(origin[1], origin[2])
        bad = [a for a in addresses if not (self.allow_private or public_address(a))]
        if bad or not addresses:
            raise AuditStopped(f"{origin[1]} resolves to a non-public address ({', '.join(bad) or 'none'}); the audit stops")
        if self._last is not None:
            wait = self.delay - (self.clock() - self._last)
            if wait > 0:
                if wait >= self.remaining():
                    raise AuditStopped(f"the wait of {wait:g}s before {url} would pass the time limit of {self.time_limit:g}s; the audit stops")
                self.sleep(wait)
        self._time_left(f"before {url}")
        r = self.transport(url, addresses[0], min(self.read_limit, self.remaining()), ROBOTS_BYTES if is_robots else self.max_bytes)
        self._last = self.clock()
        self.log.append((url, r.status))
        return r

    def _time_left(self, where: str) -> None:
        if self.remaining() <= 0:
            raise AuditStopped(f"time limit of {self.time_limit:g}s for the audit reached {where}")


# ---------------------------------------------------------------- robots.txt (RFC 9309)


class Robots:
    """Groups by user agent; the longest matching rule wins and allow wins a tie; * and $ in paths."""

    def __init__(self, text: str = "", allow_all: bool = False, disallow_all: bool = False):
        self.allow_all, self.disallow_all = allow_all, disallow_all
        self.groups: dict[str, list[tuple[bool, str]]] = {}
        self.crawl_delay: dict[str, float] = {}
        self.sitemaps: list[str] = []
        agents: list[str] = []
        in_rules = False
        for line in text.splitlines():
            line = line.split("#", 1)[0].strip()
            if ":" not in line:
                continue
            key, value = (s.strip() for s in line.split(":", 1))
            key = key.lower()
            if key == "user-agent":
                if in_rules:
                    agents, in_rules = [], False
                agents.append(value.lower())
                self.groups.setdefault(value.lower(), [])
            elif key in ("allow", "disallow"):
                in_rules = True
                if value or key == "allow":
                    for a in agents:
                        self.groups[a].append((key == "allow", value))
            elif key == "crawl-delay":
                in_rules = True
                try:
                    for a in agents:
                        self.crawl_delay[a] = float(value)
                except ValueError:
                    pass
            elif key == "sitemap":
                self.sitemaps.append(value)

    def _group(self, token: str):
        t = token.lower()
        if t in self.groups:
            return t
        return "*" if "*" in self.groups else None

    def allowed(self, token: str, url: str) -> bool:
        if self.allow_all:
            return True
        if self.disallow_all:
            return False
        g = self._group(token)
        if g is None:
            return True
        parts = urllib.parse.urlsplit(url)
        path = (parts.path or "/") + (f"?{parts.query}" if parts.query else "")
        best = None
        for allow, pattern in self.groups[g]:
            if pattern and rule_matches(pattern, path):
                rank = (len(pattern), allow)
                if best is None or rank > best:
                    best = rank
        return True if best is None else best[1]

    def explicitly_named(self, token: str) -> bool:
        return token.lower() in self.groups

    def delay_for(self, token: str) -> float:
        g = self._group(token)
        return self.crawl_delay.get(g, 0.0) if g else 0.0


def rule_matches(pattern: str, path: str) -> bool:
    anchored = pattern.endswith("$")
    body = pattern[:-1] if anchored else pattern
    rx = "".join(".*" if c == "*" else re.escape(c) for c in body)
    return re.match(rx + ("$" if anchored else ""), urllib.parse.unquote(path)) is not None or \
        re.match(rx + ("$" if anchored else ""), path) is not None




def load_robots(fetcher: Fetcher, origin: str) -> tuple:
    r = fetcher.fetch(origin + "/robots.txt", is_robots=True)
    if 200 <= r.status < 300:
        if r.error:
            raise AuditStopped(f"robots.txt could not be read ({r.error}); a file that cannot be read is never a policy, so the audit stops")
        return Robots(r.body), r
    if 400 <= r.status < 500:  # RFC 9309 "unavailable" (a 429 never gets here: the fetcher waited or stopped)
        return Robots(allow_all=True), r
    raise AuditStopped(f"robots.txt answered HTTP {r.status or 'no answer'} {r.error}: RFC 9309 says assume complete disallow, so the audit stops")


# ---------------------------------------------------------------- HTML


VOID = {"area", "base", "br", "col", "embed", "hr", "img", "input", "link", "meta", "source", "track", "wbr"}
HIDDEN_TEXT = {"script", "style", "noscript", "template", "svg"}
LANDMARK_ROLES = {"main", "navigation", "banner", "contentinfo", "search", "complementary", "region", "form"}


@dataclass
class Page:
    lang: str = ""
    title: str = ""
    meta: dict = field(default_factory=dict)
    metas: list = field(default_factory=list)  # every meta tag, in order: (name, content)
    links: list = field(default_factory=list)  # (rel, href, type)
    headings: list = field(default_factory=list)  # (level, text)
    landmarks: list = field(default_factory=list)
    images: list = field(default_factory=list)  # alt or None
    anchors: list = field(default_factory=list)  # dict(href, name, onclick)
    buttons: list = field(default_factory=list)  # accessible name
    forms: list = field(default_factory=list)  # dict(action, method, fields: [dict], submit)
    jsonld: list = field(default_factory=list)  # raw strings
    times: list = field(default_factory=list)
    text: list = field(default_factory=list)
    label_for: set = field(default_factory=set)
    ids: dict = field(default_factory=dict)  # id -> text, filled for aria-labelledby

    @property
    def words(self) -> int:
        return len(re.findall(r"\w+", " ".join(self.text)))


class PageParser(HTMLParser):
    def __init__(self):
        super().__init__(convert_charrefs=True)
        self.p = Page()
        self.hidden = 0
        self.stack: list[list] = []  # [tag, attrs, text parts]
        self.form = None
        self.labels = 0
        self.pending_fields: list = []

    def handle_starttag(self, tag, attrs):
        a = {k.lower(): (v or "") for k, v in attrs}
        p = self.p
        if tag in HIDDEN_TEXT:
            self.hidden += 1
            if tag == "script" and a.get("type", "").lower() == "application/ld+json":
                self.stack.append([tag, a, []])
            return
        if tag == "html":
            p.lang = a.get("lang", "")
        elif tag == "meta":
            k = (a.get("name") or a.get("property") or a.get("http-equiv") or "").lower()
            if k:
                p.meta[k] = a.get("content", "")
                p.metas.append((k, a.get("content", "")))
        elif tag == "link":
            p.links.append((a.get("rel", "").lower(), a.get("href", ""), a.get("type", "").lower()))
        elif tag in ("main", "nav", "header", "footer", "aside", "search"):
            p.landmarks.append(tag)
        elif tag == "img":
            p.images.append(a.get("alt"))
            for s in self.stack:
                if s[0] in ("a", "button", "label") and a.get("alt"):
                    s[2].append(a["alt"])
        elif tag == "time" and a.get("datetime"):
            p.times.append(a["datetime"])
        elif tag == "form":
            self.form = {"action": a.get("action"), "method": a.get("method", "get").lower(), "fields": [], "submit": False}
            p.forms.append(self.form)
        elif tag == "label":
            self.labels += 1
            if a.get("for"):
                p.label_for.add(a["for"])
        elif tag in ("input", "select", "textarea"):
            t = a.get("type", "text").lower() if tag == "input" else tag
            if t in ("submit", "image") or (tag == "input" and t == "button"):
                if self.form is not None and t != "button":
                    self.form["submit"] = True
            elif t != "hidden":
                f = {"id": a.get("id", ""), "named": bool(a.get("aria-label") or a.get("aria-labelledby") or a.get("title")),
                     "wrapped": self.labels > 0, "name": a.get("name", ""), "autocomplete": a.get("autocomplete", "")}
                (self.form["fields"] if self.form is not None else self.pending_fields).append(f)
        if role := a.get("role", "").lower():
            if role in LANDMARK_ROLES:
                p.landmarks.append(role)
        if tag not in VOID:
            self.stack.append([tag, a, []])

    def handle_endtag(self, tag):
        if tag in HIDDEN_TEXT:
            if tag == "script" and self.stack and self.stack[-1][0] == "script":
                self.p.jsonld.append("".join(self.stack.pop()[2]))
            self.hidden = max(0, self.hidden - 1)
            return
        if tag == "form":
            self.form = None
        if tag == "label":
            self.labels = max(0, self.labels - 1)
        # close up to the matching tag (tolerates unclosed children)
        for i in range(len(self.stack) - 1, -1, -1):
            if self.stack[i][0] == tag:
                for _ in range(len(self.stack) - i):
                    self._close(self.stack.pop())
                break

    def _close(self, item):
        tag, a, parts = item
        text = " ".join(" ".join(parts).split())
        p = self.p
        if a.get("id"):
            p.ids[a["id"]] = text
        name = a.get("aria-label") or text or a.get("title", "")
        if tag == "title":
            p.title = text
        elif re.fullmatch(r"h[1-6]", tag):
            p.headings.append((int(tag[1]), text))
        elif tag == "a":
            p.anchors.append({"href": a.get("href"), "name": name, "labelledby": a.get("aria-labelledby", ""),
                              "onclick": "onclick" in a})
        elif tag == "button":
            p.buttons.append(name or ("labelledby" if a.get("aria-labelledby") else ""))
            if self.form is not None and a.get("type", "submit").lower() == "submit":
                self.form["submit"] = True

    def handle_data(self, data):
        if self.stack and self.stack[-1][0] == "script":
            self.stack[-1][2].append(data)
            return
        if self.hidden:
            return
        if data.strip():
            self.p.text.append(data.strip())
            for s in self.stack:
                s[2].append(data.strip())


def parse_html(html_text: str) -> Page:
    parser = PageParser()
    parser.feed(html_text)
    parser.close()
    while parser.stack:
        parser._close(parser.stack.pop())
    return parser.p


def jsonld_items(page: Page) -> tuple[list[dict], int]:
    """Flattened JSON-LD objects (through @graph and nesting) and the number of blocks that did not parse."""
    items, bad = [], 0

    def walk(node):
        if isinstance(node, list):
            for n in node:
                walk(n)
        elif isinstance(node, dict):
            items.append(node)
            for v in node.values():
                walk(v)

    for raw in page.jsonld:
        try:
            walk(json.loads(raw))
        except ValueError:
            bad += 1
    return items, bad


def types_of(items: list[dict]) -> set[str]:
    out = set()
    for it in items:
        t = it.get("@type")
        for x in (t if isinstance(t, list) else [t]):
            if isinstance(x, str):
                out.add(x.rsplit("/", 1)[-1].lower())
    return out


def find_links(page: Page, base: str, words: tuple[str, ...]) -> list[str]:
    hits = []
    for a in page.anchors:
        href = a.get("href") or ""
        target = urllib.parse.urljoin(base, href)
        hay = (urllib.parse.urlsplit(target).path + " " + a.get("name", "")).lower()
        if host_key(target) == host_key(base) and any(w in hay for w in words):
            hits.append(target)
    return hits


# ---------------------------------------------------------------- findings


@dataclass
class Finding:
    id: str
    group: str  # "search" or "agents"
    title: str
    result: str  # ok (what the checklist asks for was seen), look (not seen, or different), info (reported only)
    detail: str


SEARCH_NAMES = tuple(c.lower() for c in SEARCH_CRAWLERS)
VALUE_DIRECTIVES = ("max-snippet", "max-image-preview", "max-video-preview", "unavailable_after")


def directive_rules(page: Page, headers: dict) -> dict:
    """Indexing directives by who they are for: "*" for every crawler, else a lower-case crawler name. They come from
    every robots-type meta tag and from the X-Robots-Tag header (repeated headers are already joined). Directives are
    separated by commas, and in a header a part such as `googlebot: noindex` names the crawler for the parts after it."""
    found: dict = {}

    def add(scope: str, text: str) -> None:
        text = re.sub(r"\s*:\s*", ":", text.strip().lower())
        if text:
            found.setdefault(scope, set()).add(text)

    for name, content in page.metas:
        if name == "robots" or name in SEARCH_NAMES or name.endswith("bot") or name == CRAWLER_NAME.lower():
            for part in content.split(","):
                add("*" if name == "robots" else name, part)
    for field in headers.get("x-robots-tag", "").split("\n"):  # each field starts again with "all crawlers"
        scope = "*"
        for part in field.split(","):
            m = re.match(r"\s*([A-Za-z0-9_-]+)\s*:\s*(.*)$", part)
            if m and m.group(1).lower() not in VALUE_DIRECTIVES:
                scope, part = m.group(1).lower(), m.group(2)
            add(scope, part)
    return found


def who_applies(rules: dict, wanted) -> list:
    """Scopes (all crawlers, or a search crawler of this audit's list) whose rules contain one of `wanted`."""
    names = ["*"] + [c.lower() for c in SEARCH_CRAWLERS] + [CRAWLER_NAME.lower()]
    return [("all crawlers" if n == "*" else n) for n in names if n in rules and any(d in wanted for d in rules[n])]


def crawler_findings(robots: Robots, url: str) -> list:
    out = []
    blocked = [b for b in SEARCH_CRAWLERS if not robots.allowed(b, url)]
    out.append(Finding("S1", "search", "Search crawlers may fetch the page (robots.txt)", "look" if blocked else "ok",
                       ("not allowed in robots.txt: " + ", ".join(blocked) + ". If this is on purpose, it is the owner's decision")
                       if blocked else "allowed: " + ", ".join(SEARCH_CRAWLERS)))
    out.append(Finding("S2", "search", "Training and user-requested crawlers: what robots.txt says", "info",
                       "training: " + "; ".join(f"{t} {'not allowed' if not robots.allowed(t, url) else 'allowed'}"
                                                f"{'' if robots.explicitly_named(t) else ' (not named)'}" for t in TRAINING_CRAWLERS)
                       + ". user-requested: " + "; ".join(f"{t} {'not allowed' if not robots.allowed(t, url) else 'allowed'}" for t in USER_REQUESTED)
                       + ". Reported only: allowing or blocking either is the owner's choice"))
    return out


def search_findings(page: Page, resp: Response, robots: Robots, extra: dict) -> list:
    out: list = []
    url = resp.url

    def add(id_, title, result, detail, group="search"):
        out.append(Finding(id_, group, title, result, detail))

    out += crawler_findings(robots, url)
    rules = directive_rules(page, resp.headers)
    ctype = resp.headers.get("content-type", "")
    no_index = who_applies(rules, ("noindex", "none"))
    no_snippet = who_applies(rules, ("nosnippet", "max-snippet:0"))
    if resp.status != 200 or "html" not in ctype.lower() or no_index:
        add("S3", "The page can be indexed", "look", f"HTTP {resp.status}, {ctype or 'no content type'}"
            + (f", noindex (or none) for: {', '.join(no_index)}" if no_index else ""))
    elif no_snippet:
        add("S3", "The page can be indexed", "look", "nosnippet or max-snippet:0 for: " + ", ".join(no_snippet)
            + ". Google says a page needs a snippet to appear in its AI features")
    else:
        add("S3", "The page can be indexed", "ok", "HTTP 200, HTML, no noindex or nosnippet for the search crawlers seen in the page or its headers")
    n = page.words
    add("S4", "Words in the served HTML (scripts not run)", "ok" if n >= 100 else "look",
        f"{n} words of visible text in the HTML as served" + ("" if n >= 100 else
            ". Few words: the content may be added by scripts, which this audit does not run"))
    h1 = sum(1 for lvl, _ in page.headings if lvl == 1)
    gaps = [name for name, ok in (("title", page.title), ("meta description", page.meta.get("description")),
                                  ("html lang", page.lang), ("exactly one h1", h1 == 1)) if not ok]
    add("S5", "Title, description, language, one main heading", "look" if gaps else "ok", ("missing or not exactly one: " + ", ".join(gaps)) if gaps else "all present")
    canon = [h for rel, h, _ in page.links if "canonical" in rel.split()]
    if not canon:
        add("S6", "One canonical address on this site", "look", "no rel=canonical link")
    else:
        target = urllib.parse.urljoin(url, canon[0])
        good = len(canon) == 1 and host_key(target) == host_key(url)
        add("S6", "One canonical address on this site", "ok" if good else "look",
            f"canonical {target}" if good else f"{len(canon)} canonical link(s), first {target}")
    items, bad = jsonld_items(page)
    types = types_of(items)
    if bad:
        add("S7", "Structured data (JSON-LD) parses", "look", f"{bad} block(s) do not parse")
    elif types:
        note = "; Google no longer shows FAQ rich results (from 7 May 2026)" if "faqpage" in types else ""
        add("S7", "Structured data (JSON-LD) parses", "ok", "types: " + ", ".join(sorted(types))
            + ("" if types & ORG_TYPES else "; no organization, local business or person on this page")
            + ". A person checks that every value is visible on the page" + note)
    else:
        add("S7", "Structured data (JSON-LD) parses", "info", "none found. Google says it is not required for its AI features")
    sm = extra.get("sitemap")
    if sm is None:
        add("S8", "A sitemap with last-modified dates", "look", "no sitemap declared in robots.txt or found at /sitemap.xml")
    else:
        locs, mods = len(re.findall(r"<loc>", sm.body)), len(re.findall(r"<lastmod>", sm.body))
        add("S8", "A sitemap with last-modified dates", "ok" if sm.status == 200 and locs and mods else "look",
            f"{sm.url}: HTTP {sm.status}, {locs} address(es), {mods} lastmod value(s). Whether the dates are true is not checked")
    dated = [k for k in ("datemodified", "datepublished") if any(k in {x.lower() for x in it} for it in items)]
    dated += [k for k in ("article:modified_time", "article:published_time") if page.meta.get(k)]
    if page.times:
        dated.append("time element")
    add("S9", "The page shows when it was last updated", "ok" if dated else "look", ("found: " + ", ".join(dated)) if dated else "no date found")
    wanted = {"about": ("about", "company", "who-we-are"), "contact": ("contact",), "pricing": ("pricing", "prices", "plans"),
              "terms": ("terms",), "privacy": ("privacy",), "returns or refunds": ("refund", "returns", "cancellation")}
    seen = {k: bool(find_links(page, url, w)) for k, w in wanted.items()}
    add("S10", "Links to the pages that state the facts", "ok" if seen["about"] and seen["contact"] else "look",
        ", ".join(f"{k}: {'linked' if v else 'not linked'}" for k, v in seen.items()) + ". Not every business needs every page")
    llms = extra.get("llms")
    present = llms is not None and llms.status == 200 and llms.body.lstrip().startswith("#")
    add("S11", "llms.txt", "info", ("present" if present else "absent")
        + ". Google says its Search does not use such files; whether other assistants read them is not confirmed")
    return out


def agent_findings(page: Page, resp: Response) -> list:
    out: list = []

    def add(id_, title, result, detail):
        out.append(Finding(id_, "agents", title, result, detail))

    body = resp.body[:200_000]
    if resp.status in (401, 403, 429, 503) and CHALLENGE.search(body) or (resp.status == 200 and page.words < 80 and CHALLENGE.search(body)):
        add("A1", "The page loads without a bot challenge", "look", f"HTTP {resp.status} with challenge or CAPTCHA wording. Seen for this audit's own crawler name only")
    else:
        add("A1", "The page loads without a bot challenge", "ok", f"HTTP {resp.status}, no challenge wording. Other visitors may be treated differently")
    lm = set(page.landmarks)
    has_main, has_nav = "main" in lm, bool(lm & {"nav", "navigation"})
    add("A2", "Landmarks: main and navigation", "ok" if has_main and has_nav else "look", f"main: {'yes' if has_main else 'no'}, navigation: {'yes' if has_nav else 'no'}")
    levels = [lvl for lvl, _ in page.headings]
    skips = [f"h{a} to h{b}" for a, b in zip(levels, levels[1:]) if b > a + 1]
    empty = sum(1 for _, t in page.headings if not t)
    problems = (["skipped " + ", ".join(skips[:3])] if skips else []) + ([f"{empty} empty heading(s)"] if empty else [])
    add("A3", "Headings in order, none empty", "look" if problems else "ok", "; ".join(problems) or f"{len(levels)} heading(s)")
    unnamed = [a for a in page.anchors if a.get("href") is not None and not a["name"] and not a["labelledby"]]
    script_only = [a for a in page.anchors if (a.get("href") or "").strip().lower().startswith("javascript:") or (a.get("href") in (None, "", "#") and a["onclick"])]
    no_href = [a for a in page.anchors if a.get("href") is None and not a["onclick"]]
    unnamed_buttons = sum(1 for b in page.buttons if not b)
    found = [m for m in (f"{len(unnamed)} link(s) without a name" if unnamed else "", f"{unnamed_buttons} button(s) without a name" if unnamed_buttons else "",
                         f"{len(script_only)} link(s) that work only through scripts" if script_only else "", f"{len(no_href)} link element(s) without an address" if no_href else "") if m]
    add("A4", "Links and buttons have names and real addresses", "look" if found else "ok", "; ".join(found) or f"{len(page.anchors)} link(s) and {len(page.buttons)} button(s), all named")
    no_alt = sum(1 for a in page.images if a is None)
    add("A5", "Images have alt text", "look" if no_alt else "ok", f"{no_alt} of {len(page.images)} image(s) without an alt attribute" if no_alt else f"{len(page.images)} image(s), all with alt")
    out.append(form_finding(page))
    alternates = [h for rel, h, t in page.links if "alternate" in rel.split() and t in ("text/markdown", "text/plain", "text/x-markdown")]
    add("A7", "Plain-text or Markdown alternate", "info", f"{len(alternates)} alternate link(s). Reported only: no maker says its agents need one")
    return out


CHALLENGE = re.compile(r"cf-challenge|challenge-platform|cf-turnstile|g-recaptcha|h-captcha|hcaptcha|captcha-delivery|px-captcha|"
                       r"just a moment\.\.\.|verify you are human|are you a robot", re.I)
PERSONAL_FIELD = re.compile(r"e-?mail|phone|tel|name|address|postcode|zip|city|country", re.I)


def form_finding(page: Page) -> Finding:
    title = "Forms: labelled fields, an action and a submit button"
    if not page.forms:
        return Finding("A6", "agents", title, "info", "no forms on this page")
    problems = []
    for i, f in enumerate(page.forms, 1):
        unlabelled = [x for x in f["fields"] if not (x["named"] or x["wrapped"] or (x["id"] and x["id"] in page.label_for))]
        if unlabelled:
            problems.append(f"form {i}: {len(unlabelled)} field(s) without a label")
        if f["action"] is None:
            problems.append(f"form {i}: no action")
        if not f["submit"]:
            problems.append(f"form {i}: no submit button")
        if [x for x in f["fields"] if PERSONAL_FIELD.search(x["name"] + " " + x["id"]) and not x["autocomplete"]]:
            problems.append(f"form {i}: personal-detail field(s) without autocomplete")
    return Finding("A6", "agents", title, "look" if problems else "ok", "; ".join(problems) or f"{len(page.forms)} form(s) read, none sent")


NOT_CHECKED = (
    "Whether any search engine or assistant will find, rank or quote the site: no audit can show that.",
    "Pages other than the one given, and anything that needs a script to run, a login or a payment.",
    "Whether structured data, dates and facts are true and agree with the business's listings: a person checks.",
    "Server and network settings (firewall, bot rules, rate limits) and who is allowed through them.",
    "Whether a browsing agent can finish a real task on the site: a person runs that test on a staging copy.",
)


# ---------------------------------------------------------------- running


def safe(text) -> str:
    """Text that came from a site (or from the address given), made harmless to show: control characters, escape
    sequences, line breaks and direction or other invisible format marks are written out as \\xNN, \\uNNNN or \\UNNNNNNNN."""
    out = []
    for ch in str(text):
        if ch == " " or ch.isprintable():
            out.append(ch)
        else:
            n = ord(ch)
            out.append(f"\\x{n:02x}" if n <= 0xFF else f"\\u{n:04x}" if n <= 0xFFFF else f"\\U{n:08x}")
    return "".join(out)


def clean(value):
    if isinstance(value, str):
        return safe(value)
    if isinstance(value, list):
        return [clean(v) for v in value]
    if isinstance(value, dict):
        return {k: clean(v) for k, v in value.items()}
    return value


def optional(fetcher: Fetcher, url: str):
    """An optional file: fetched only if robots.txt allows it. Not fetching it is not a stop."""
    if not fetcher.robots.allowed(CRAWLER_NAME, url):
        return None
    return fetcher.fetch(url)


def run(url: str, fetcher: Fetcher) -> dict:
    first = origin_text(check_address(url))
    robots, _ = load_robots(fetcher, first)
    fetcher.use_robots(robots)
    resp = fetcher.fetch(url)
    if resp.status == 0:
        raise AuditStopped(f"page unreachable: {resp.error}")
    base = origin_text(fetcher.origin)
    if resp.error:  # an answer came but its body could not be read: a result of its own, not an empty page
        findings = crawler_findings(fetcher.robots, resp.url)
        read = f"not read: {resp.error}"
    else:
        page = parse_html(resp.body)
        extra: dict = {}
        declared = [s for s in fetcher.robots.sitemaps if origin_of_url(s) == fetcher.origin][:1]
        sm = optional(fetcher, declared[0] if declared else base + "/sitemap.xml")
        extra["sitemap"] = sm if sm is not None and (sm.status == 200 or declared) else None
        extra["llms"] = optional(fetcher, base + "/llms.txt")
        findings = search_findings(page, resp, fetcher.robots, extra) + agent_findings(page, resp)
        read = "ok"
    return clean({"audit": "ai-ready-website", "script_version": VERSION,
                  "date_utc": datetime.datetime.now(datetime.timezone.utc).strftime("%Y-%m-%d %H:%M"),
                  "url": url, "final_url": resp.url, "http": resp.status, "page_read": read, "page_truncated": resp.truncated,
                  "requests": [{"url": u, "http": s} for u, s in fetcher.log],
                  "findings": [f.__dict__ for f in findings], "not_checked": list(NOT_CHECKED),
                  "notice": "This shows what the script saw on one page at one time. It is not a score and not a promise about search or AI answers."})


def print_report(rep: dict) -> None:
    """Prints a report; every text in it was made harmless by `clean`, and is made so again here."""
    rep = clean(rep)
    print(f"ai-ready-website audit {rep['script_version']}: {rep['url']} ({rep['date_utc']} UTC)")
    print(rep["notice"])
    print("ok = seen as the checklist asks; look = not seen or different; info = reported only")
    if rep.get("page_read", "ok") != "ok":
        print(f"  The page could not be read ({rep['page_read']}): only what robots.txt says is reported.")
    for f in rep["findings"]:
        print(f"  {f['id']:<4} {f['result'].upper():<4} {f['title']}: {f['detail']}")
    if rep["page_truncated"]:
        print("  The page was longer than the size limit; only the first part was read.")
    print("Requests made (" + str(len(rep["requests"])) + "): " + ", ".join(f"{r['url']} [{r['http']}]" for r in rep["requests"]))
    print("Not checked:")
    for line in rep["not_checked"]:
        print("  - " + line)


def main(argv=None, fetcher_factory=Fetcher) -> int:
    ap = argparse.ArgumentParser(description=__doc__.split("\n\n")[0])
    ap.add_argument("url")
    ap.add_argument("--json", action="store_true", help="print the report as JSON")
    ap.add_argument("--delay", type=float, default=MIN_DELAY, help=f"seconds between requests (at least {MIN_DELAY:g})")
    args = ap.parse_args(argv)
    fetcher = fetcher_factory(delay=args.delay)
    try:
        rep = run(args.url, fetcher)
    except AuditStopped as e:
        print(safe(f"audit stopped: {e}"), file=sys.stderr)
        print(safe("requests made: " + (", ".join(f"{u} [{s}]" for u, s in fetcher.log) or "none")), file=sys.stderr)
        return 2
    if args.json:
        print(json.dumps(rep, indent=2))
    else:
        print_report(rep)
    return 0


if __name__ == "__main__":
    sys.exit(main())
