#!/usr/bin/env python3
"""Read-only audit of one web page against the ai-search-ready-site checklist (recipe RECIPE.md, "Checklist").

Standard library only. It audits one site at a time and never crawls: at most four GET requests, one at a time,
to the same site (robots.txt, the page, the sitemap, /llms.txt), at least one second apart, or the robots.txt
Crawl-delay if that is longer. It reads robots.txt first and stops if its own user agent may not fetch the page.
It sends no forms, no cookies and no credentials, and follows no redirect to another site.

The agent-friendly-site recipe imports this module for its fetching, robots and HTML parsing.

Usage: python3 -I site_audit.py URL [--json] [--delay SECONDS]
Exit status: 0 the audit ran (read the score and the findings); 2 it could not run (bad URL, robots.txt
forbids it, robots.txt unreachable with a server error, page unreachable).
"""
from __future__ import annotations

import argparse
import json
import re
import sys
import time
import urllib.error
import urllib.parse
import urllib.request
from dataclasses import dataclass, field
from html.parser import HTMLParser

VERSION = "0.1"
USER_AGENT = f"BusinessOS-SiteAudit/{VERSION} (read-only, one page; respects robots.txt)"
UA_TOKEN = "BusinessOS-SiteAudit"
MAX_BYTES = 2_000_000
TIMEOUT = 15
MIN_DELAY = 1.0
MAX_CRAWL_DELAY = 30.0

# Robots tokens by what they control, as each vendor documents them (sources in the recipe's Evidence section).
SEARCH_BOTS = ("Googlebot", "Bingbot", "OAI-SearchBot", "Claude-SearchBot", "PerplexityBot")
TRAINING_TOKENS = ("GPTBot", "ClaudeBot", "Google-Extended", "Applebot-Extended", "CCBot", "Meta-ExternalAgent")
USER_AGENTS_ON_REQUEST = ("ChatGPT-User", "Claude-User", "Perplexity-User")

ORG_TYPES = {"organization", "corporation", "localbusiness", "professionalservice", "store", "onlinebusiness",
             "ngo", "educationalorganization", "medicalbusiness", "legalservice", "financialservice",
             "homeandconstructionbusiness", "foodestablishment", "person"}


# ---------------------------------------------------------------- fetching


@dataclass
class Response:
    url: str
    status: int
    headers: dict
    body: str
    error: str = ""


class SameSiteRedirects(urllib.request.HTTPRedirectHandler):
    """Follow a redirect only within the same site (scheme upgrade and a leading www. allowed)."""

    def redirect_request(self, req, fp, code, msg, headers, newurl):
        if site_key(newurl) != site_key(req.full_url):
            raise urllib.error.HTTPError(newurl, code, f"redirect to another site refused: {newurl}", headers, fp)
        return super().redirect_request(req, fp, code, msg, headers, newurl)


def site_key(url: str) -> str:
    host = (urllib.parse.urlsplit(url).hostname or "").lower()
    return host[4:] if host.startswith("www.") else host


class Fetcher:
    """Polite, sequential GETs. Tests pass their own `get` to keep everything offline."""

    def __init__(self, delay: float = MIN_DELAY, get=None, sleep=time.sleep):
        self.delay = max(delay, MIN_DELAY)
        self._get = get or http_get
        self._sleep = sleep
        self._last = None
        self.requests: list[str] = []

    def fetch(self, url: str) -> Response:
        if self._last is not None:
            wait = self.delay - (time.monotonic() - self._last)
            if wait > 0:
                self._sleep(wait)
        self.requests.append(url)
        try:
            return self._get(url)
        finally:
            self._last = time.monotonic()


def http_get(url: str) -> Response:
    opener = urllib.request.build_opener(SameSiteRedirects())
    req = urllib.request.Request(url, headers={"User-Agent": USER_AGENT, "Accept": "text/html,text/plain,*/*;q=0.5"})
    try:
        with opener.open(req, timeout=TIMEOUT) as r:
            raw = r.read(MAX_BYTES + 1)[:MAX_BYTES]
            return Response(r.geturl(), r.status, {k.lower(): v for k, v in r.headers.items()}, decode(raw, r.headers))
    except urllib.error.HTTPError as e:
        raw = e.read(MAX_BYTES) if e.fp else b""
        return Response(url, e.code, {k.lower(): v for k, v in (e.headers or {}).items()}, decode(raw, e.headers), str(e.reason))
    except (urllib.error.URLError, OSError, ValueError) as e:
        return Response(url, 0, {}, "", str(getattr(e, "reason", e)))


def decode(raw: bytes, headers) -> str:
    charset = (headers.get_content_charset() if hasattr(headers, "get_content_charset") else None) or "utf-8"
    try:
        return raw.decode(charset, errors="replace")
    except LookupError:
        return raw.decode("utf-8", errors="replace")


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


def load_robots(fetcher: Fetcher, origin: str) -> tuple[Robots, Response]:
    r = fetcher.fetch(origin + "/robots.txt")
    if 200 <= r.status < 300:
        return Robots(r.body), r
    if 400 <= r.status < 500:  # RFC 9309, "unavailable" status: crawling allowed
        return Robots(allow_all=True), r
    return Robots(disallow_all=True), r  # 5xx or unreachable: assume complete disallow


# ---------------------------------------------------------------- HTML


VOID = {"area", "base", "br", "col", "embed", "hr", "img", "input", "link", "meta", "source", "track", "wbr"}
HIDDEN_TEXT = {"script", "style", "noscript", "template", "svg"}
LANDMARK_ROLES = {"main", "navigation", "banner", "contentinfo", "search", "complementary", "region", "form"}


@dataclass
class Page:
    lang: str = ""
    title: str = ""
    meta: dict = field(default_factory=dict)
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
        if site_key(target) == site_key(base) and any(w in hay for w in words):
            hits.append(target)
    return hits


# ---------------------------------------------------------------- checks and scoring


@dataclass
class Check:
    id: str
    title: str
    result: str  # pass, warn, fail, owner, info
    detail: str
    weight: int = 1


def score(checks: list[Check]) -> int:
    scored = [c for c in checks if c.result in ("pass", "warn", "fail")]
    total = sum(c.weight for c in scored)
    got = sum(c.weight * (1.0 if c.result == "pass" else 0.5 if c.result == "warn" else 0.0) for c in scored)
    return round(100 * got / total) if total else 0


def robots_directives(page: Page, headers: dict) -> str:
    return " ".join([page.meta.get("robots", ""), page.meta.get("googlebot", ""), headers.get("x-robots-tag", "")]).lower()


def content_check(cid: str, page: Page) -> Check:
    n = page.words
    if n >= 200:
        return Check(cid, "Main content is in the HTML, without running JavaScript", "pass", f"{n} words of visible text in the served HTML", 3)
    if n >= 50:
        return Check(cid, "Main content is in the HTML, without running JavaScript", "warn",
                     f"only {n} words in the served HTML; check that the main content is not added by JavaScript", 3)
    return Check(cid, "Main content is in the HTML, without running JavaScript", "fail",
                 f"{n} words in the served HTML: the page looks client-rendered; crawlers that do not run JavaScript see almost nothing", 3)


def basics_check(cid: str, page: Page) -> Check:
    h1 = sum(1 for lvl, _ in page.headings if lvl == 1)
    missing = [n for n, ok in (("<title>", page.title), ("meta description", page.meta.get("description")),
                               ("html lang", page.lang), ("exactly one <h1>", h1 == 1)) if not ok]
    return Check(cid, "Title, description, language and one main heading", "pass" if not missing else "warn" if len(missing) == 1 else "fail",
                 "all present" if not missing else "missing or wrong: " + ", ".join(missing), 2)


def audit_search(page: Page, resp: Response, robots: Robots, extra: dict) -> list[Check]:
    checks: list[Check] = []
    url = resp.url
    blocked = [b for b in SEARCH_BOTS if not robots.allowed(b, url)]
    checks.append(Check("S1", "Search and answer crawlers may fetch the page", "fail" if blocked else "pass",
                        ("blocked in robots.txt: " + ", ".join(blocked) + ". If this is deliberate, record the owner's decision")
                        if blocked else "allowed: " + ", ".join(SEARCH_BOTS), 3))
    state = {t: ("blocked" if not robots.allowed(t, url) else "allowed") + ("" if robots.explicitly_named(t) else " (not named)")
             for t in TRAINING_TOKENS}
    checks.append(Check("S2", "Model-training crawlers: the owner's recorded decision", "owner",
                        "; ".join(f"{k} {v}" for k, v in state.items()) + ". Not scored: allowing or blocking training is the owner's decision", 0))
    directives = robots_directives(page, resp.headers)
    ctype = resp.headers.get("content-type", "")
    if resp.status != 200 or "html" not in ctype.lower() or "noindex" in directives or "none" in directives.split():
        why = f"HTTP {resp.status}, {ctype or 'no content type'}" + (", noindex" if "noindex" in directives else "")
        checks.append(Check("S3", "The page can be indexed", "fail", why, 3))
    elif "nosnippet" in directives or "max-snippet:0" in directives.replace(" ", ""):
        checks.append(Check("S3", "The page can be indexed", "warn", "indexable, but nosnippet or max-snippet:0 limits quoting in AI answers", 3))
    else:
        checks.append(Check("S3", "The page can be indexed", "pass", "HTTP 200, HTML, no noindex", 3))
    checks.append(content_check("S4", page))
    checks.append(basics_check("S5", page))
    canon = [h for rel, h, _ in page.links if "canonical" in rel.split()]
    if not canon:
        checks.append(Check("S6", "One canonical URL", "warn", "no rel=canonical link", 1))
    else:
        target = urllib.parse.urljoin(url, canon[0])
        ok = len(canon) == 1 and site_key(target) == site_key(url)
        checks.append(Check("S6", "One canonical URL", "pass" if ok else "fail",
                            f"canonical {target}" if ok else f"{len(canon)} canonical links, first {target}", 1))
    items, bad = jsonld_items(page)
    types = types_of(items)
    if bad:
        checks.append(Check("S7", "Structured data (JSON-LD) that matches the page", "fail", f"{bad} JSON-LD block(s) do not parse", 2))
    elif types & ORG_TYPES:
        checks.append(Check("S7", "Structured data (JSON-LD) that matches the page", "pass",
                            "types: " + ", ".join(sorted(types)) + ". Check by eye that every value is visible on the page", 2))
    elif types:
        checks.append(Check("S7", "Structured data (JSON-LD) that matches the page", "warn",
                            "types: " + ", ".join(sorted(types)) + "; no Organization, LocalBusiness or Person on this page", 2))
    else:
        checks.append(Check("S7", "Structured data (JSON-LD) that matches the page", "warn", "no JSON-LD found", 2))
    sm = extra.get("sitemap")
    if sm is None:
        checks.append(Check("S8", "A sitemap with last-modified dates", "warn", "no sitemap declared in robots.txt or at /sitemap.xml", 1))
    else:
        locs = len(re.findall(r"<loc>", sm.body))
        mods = len(re.findall(r"<lastmod>", sm.body))
        ok = sm.status == 200 and locs
        checks.append(Check("S8", "A sitemap with last-modified dates",
                            "pass" if ok and mods else "warn" if ok else "fail",
                            f"{sm.url}: HTTP {sm.status}, {locs} <loc>, {mods} <lastmod>", 1))
    dated = [k for k in ("datemodified", "datepublished") if any(k in {x.lower() for x in it} for it in items)]
    dated += [k for k in ("article:modified_time", "article:published_time", "last-modified") if page.meta.get(k)]
    if page.times:
        dated.append("<time datetime>")
    checks.append(Check("S9", "The page shows when it was last updated", "pass" if dated else "warn",
                        "found: " + ", ".join(dated) if dated else "no dateModified, article time or <time datetime>", 1))
    about = find_links(page, url, ("about", "company", "who-we-are"))
    contact = find_links(page, url, ("contact",))
    checks.append(Check("S10", "Links to the canonical facts pages (about, contact)",
                        "pass" if about and contact else "warn" if about or contact else "fail",
                        f"about: {'yes' if about else 'no'}, contact: {'yes' if contact else 'no'}", 1))
    llms = extra.get("llms")
    present = llms is not None and llms.status == 200 and llms.body.lstrip().startswith("#")
    checks.append(Check("S11", "llms.txt (optional; no major assistant documents reading it)", "info",
                        "present" if present else "absent", 0))
    return checks


# ---------------------------------------------------------------- running


def origin_of(url: str) -> str:
    p = urllib.parse.urlsplit(url)
    return f"{p.scheme}://{p.netloc}"


class AuditStopped(Exception):
    pass


def prepare(url: str, fetcher: Fetcher) -> tuple[Page, Response, Robots, str]:
    p = urllib.parse.urlsplit(url)
    if p.scheme not in ("http", "https") or not p.hostname:
        raise AuditStopped(f"not an http(s) URL: {url}")
    origin = origin_of(url)
    robots, rr = load_robots(fetcher, origin)
    if robots.disallow_all:
        raise AuditStopped(f"robots.txt answered HTTP {rr.status} {rr.error}; RFC 9309 says assume complete disallow, so the audit stops")
    if not robots.allowed(UA_TOKEN, url):
        raise AuditStopped(f"robots.txt does not allow {UA_TOKEN} to fetch {url}; the audit stops")
    cd = robots.delay_for(UA_TOKEN)
    if cd > MAX_CRAWL_DELAY:
        raise AuditStopped(f"robots.txt asks for a crawl delay of {cd:g}s; the audit stops rather than wait")
    fetcher.delay = max(fetcher.delay, cd)
    resp = fetcher.fetch(url)
    if resp.status == 0:
        raise AuditStopped(f"page unreachable: {resp.error}")
    return parse_html(resp.body), resp, robots, origin


def run_search(url: str, fetcher: Fetcher) -> dict:
    page, resp, robots, origin = prepare(url, fetcher)
    extra = {}
    candidates = [s for s in robots.sitemaps if site_key(s) == site_key(url)][:1] or [origin + "/sitemap.xml"]
    if robots.allowed(UA_TOKEN, candidates[0]):
        sm = fetcher.fetch(candidates[0])
        extra["sitemap"] = sm if (sm.status == 200 or robots.sitemaps) else None
    if robots.allowed(UA_TOKEN, origin + "/llms.txt"):
        extra["llms"] = fetcher.fetch(origin + "/llms.txt")
    return report("ai-search-ready-site", url, resp, audit_search(page, resp, robots, extra), fetcher)


def report(recipe: str, url: str, resp: Response, checks: list[Check], fetcher: Fetcher) -> dict:
    return {"recipe": recipe, "audit_version": VERSION, "url": url, "final_url": resp.url, "http": resp.status,
            "score": score(checks), "requests": list(fetcher.requests),
            "checks": [c.__dict__ for c in checks]}


def print_report(rep: dict) -> None:
    print(f"{rep['recipe']} audit v{rep['audit_version']}: {rep['url']}")
    print(f"Score {rep['score']}/100 (pass 1, warn 0.5, fail 0, weighted; owner and info rows are not scored)")
    for c in rep["checks"]:
        print(f"  {c['id']:<4} {c['result'].upper():<5} {c['title']}: {c['detail']}")
    print(f"Requests made ({len(rep['requests'])}): " + ", ".join(rep["requests"]))
    print("Automated checks only. The manual checklist items and the owner decisions are in the recipe.")


def main(argv=None, runner=run_search) -> int:
    ap = argparse.ArgumentParser(description=__doc__.split("\n\n")[0])
    ap.add_argument("url")
    ap.add_argument("--json", action="store_true", help="print the report as JSON")
    ap.add_argument("--delay", type=float, default=MIN_DELAY, help=f"seconds between requests (minimum {MIN_DELAY:g})")
    args = ap.parse_args(argv)
    try:
        rep = runner(args.url, Fetcher(delay=args.delay))
    except AuditStopped as e:
        print(f"audit stopped: {e}", file=sys.stderr)
        return 2
    if args.json:
        print(json.dumps(rep, indent=2))
    else:
        print_report(rep)
    return 0


if __name__ == "__main__":
    sys.exit(main())
