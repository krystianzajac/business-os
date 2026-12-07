#!/usr/bin/env python3
"""Read-only audit of one web page against the agent-friendly-site checklist (recipe RECIPE.md, "Checklist").

Standard library only. It reuses the polite fetcher, robots.txt reader and HTML parser of the ai-search-ready-site
recipe (../../ai-search-ready-site/scripts/site_audit.py): one site, at most three GET requests (robots.txt, the
page, /llms.txt), at least one second apart, robots.txt respected, no forms sent, no redirect to another site.

Usage: python3 -I agent_audit.py URL [--json] [--delay SECONDS]
Exit status: 0 the audit ran; 2 it could not run (see site_audit.py).
"""
from __future__ import annotations

import re
import sys
import urllib.parse
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[2] / "ai-search-ready-site" / "scripts"))
import site_audit as core  # noqa: E402
from site_audit import Check  # noqa: E402

CHALLENGE = re.compile(r"cf-challenge|challenge-platform|cf-turnstile|g-recaptcha|h-captcha|hcaptcha|"
                       r"captcha-delivery|px-captcha|just a moment\.\.\.|verify you are human|are you a robot", re.I)
POLICY_WORDS = {"pricing": ("pricing", "prices", "plans"), "terms": ("terms",), "privacy": ("privacy",),
                "returns or refunds": ("refund", "returns", "cancellation"), "contact": ("contact",)}
FIELD_NEEDS_AUTOCOMPLETE = re.compile(r"e-?mail|phone|tel|name|address|postcode|zip|city|country", re.I)


def challenged(resp: core.Response) -> bool:
    return resp.status in (401, 403, 429, 503) and bool(CHALLENGE.search(resp.body[:200_000])) or \
        (resp.status == 200 and core.parse_html(resp.body).words < 80 and bool(CHALLENGE.search(resp.body[:200_000])))


def audit_agent(page: core.Page, resp: core.Response, robots: core.Robots, extra: dict) -> list[Check]:
    checks: list[Check] = []
    url = resp.url
    if challenged(resp):
        checks.append(Check("A1", "The page loads without a bot challenge or CAPTCHA", "fail",
                            f"HTTP {resp.status} with challenge or CAPTCHA markers: agents stop here and hand over to the person", 3))
    elif resp.status == 429:
        checks.append(Check("A1", "The page loads without a bot challenge or CAPTCHA", "fail",
                            "HTTP 429 on a single polite request" + ("; Retry-After given" if resp.headers.get("retry-after") else "; no Retry-After"), 3))
    elif resp.status != 200:
        checks.append(Check("A1", "The page loads without a bot challenge or CAPTCHA", "fail", f"HTTP {resp.status}", 3))
    else:
        checks.append(Check("A1", "The page loads without a bot challenge or CAPTCHA", "pass",
                            "HTTP 200, no challenge markers (for this audit's own user agent; agents may be treated differently)", 3))
    blocked = [b for b in core.USER_AGENTS_ON_REQUEST if not robots.allowed(b, url)]
    checks.append(Check("A2", "Agents fetching for a person are not blocked in robots.txt", "warn" if blocked else "pass",
                        ("blocked: " + ", ".join(blocked) + ". If this is deliberate, record the owner's decision")
                        if blocked else "not blocked: " + ", ".join(core.USER_AGENTS_ON_REQUEST), 1))
    checks.append(core.content_check("A3", page))
    lm = set(page.landmarks)
    has_main = bool(lm & {"main"})
    has_nav = bool(lm & {"nav", "navigation"})
    checks.append(Check("A4", "Landmarks: main and navigation", "pass" if has_main and has_nav else "warn" if has_main or has_nav else "fail",
                        f"main: {'yes' if has_main else 'no'}, navigation: {'yes' if has_nav else 'no'}", 2))
    levels = [lvl for lvl, _ in page.headings]
    skips = [f"h{a}->h{b}" for a, b in zip(levels, levels[1:]) if b > a + 1]
    h1 = levels.count(1)
    empty = sum(1 for _, t in page.headings if not t)
    bad = (["no <h1>"] if h1 == 0 else [f"{h1} <h1>"] if h1 > 1 else []) + (["skipped " + ", ".join(skips[:3])] if skips else []) + \
          ([f"{empty} empty heading(s)"] if empty else [])
    checks.append(Check("A5", "One h1 and headings in order", "pass" if not bad else "warn", "; ".join(bad) or f"{len(levels)} headings in order", 1))
    unnamed = [a for a in page.anchors if a.get("href") is not None and not a["name"] and not a["labelledby"]]
    js_links = [a for a in page.anchors if (a.get("href") or "").strip().lower().startswith("javascript:")
                or (a.get("href") in (None, "", "#") and a["onclick"])]
    no_href = [a for a in page.anchors if a.get("href") is None and not a["onclick"]]
    unnamed_buttons = sum(1 for b in page.buttons if not b)
    problems = []
    if unnamed:
        problems.append(f"{len(unnamed)} link(s) without a name")
    if unnamed_buttons:
        problems.append(f"{unnamed_buttons} button(s) without a name")
    if js_links:
        problems.append(f"{len(js_links)} link(s) that work only through JavaScript")
    if no_href:
        problems.append(f"{len(no_href)} <a> without href")
    checks.append(Check("A6", "Links and buttons have names and real URLs", "pass" if not problems else "fail" if js_links or len(unnamed) > 2 else "warn",
                        "; ".join(problems) or f"{len(page.anchors)} links, {len(page.buttons)} buttons, all named", 2))
    no_alt = sum(1 for a in page.images if a is None)
    checks.append(Check("A7", "Images have alt text", "pass" if not no_alt else "warn",
                        f"{no_alt} of {len(page.images)} image(s) without an alt attribute" if no_alt else f"{len(page.images)} image(s), all with alt", 1))
    checks.append(form_check(page))
    missing = [n for n, ok in (("<title>", page.title), ("html lang", page.lang)) if not ok]
    checks.append(Check("A9", "Title and language", "pass" if not missing else "warn", "missing: " + ", ".join(missing) if missing else "present", 1))
    found = {k: bool(core.find_links(page, url, w)) for k, w in POLICY_WORDS.items()}
    types = core.types_of(core.jsonld_items(page)[0])
    offers = sorted(types & {"offer", "aggregateoffer", "pricespecification", "unitpricespecification", "merchantreturnpolicy", "product", "service"})
    core_found = sum(found[k] for k in ("contact", "privacy", "terms"))
    checks.append(Check("A10", "Pricing and policy pages are linked and plain to read",
                        "pass" if core_found == 3 else "warn" if core_found else "fail",
                        ", ".join(f"{k}: {'yes' if v else 'no'}" for k, v in found.items()) +
                        (f"; structured data: {', '.join(offers)}" if offers else "; no Offer or return-policy structured data"), 2))
    alternates = [h for rel, h, t in page.links if "alternate" in rel.split() and t in ("text/markdown", "text/plain", "text/x-markdown")]
    llms = extra.get("llms")
    llms_ok = llms is not None and llms.status == 200 and llms.body.lstrip().startswith("#")
    checks.append(Check("A11", "Plain-text or Markdown alternate (optional; little evidence agents use it)", "info",
                        f"alternate links: {len(alternates)}; /llms.txt: {'present' if llms_ok else 'absent'}", 0))
    return checks


def form_check(page: core.Page) -> Check:
    if not page.forms:
        return Check("A8", "Forms work without heavy JavaScript and every field has a label", "pass", "no forms on this page", 2)
    problems = []
    for i, f in enumerate(page.forms, 1):
        unlabelled = [x for x in f["fields"] if not (x["named"] or x["wrapped"] or (x["id"] and x["id"] in page.label_for))]
        if unlabelled:
            problems.append(f"form {i}: {len(unlabelled)} field(s) without a label")
        if f["action"] is None:
            problems.append(f"form {i}: no action (posts back to this page, or relies on JavaScript)")
        if not f["submit"]:
            problems.append(f"form {i}: no submit button")
        hints = [x for x in f["fields"] if FIELD_NEEDS_AUTOCOMPLETE.search(x["name"] + " " + x["id"]) and not x["autocomplete"]]
        if hints:
            problems.append(f"form {i}: {len(hints)} personal-detail field(s) without autocomplete")
    hard = any("label" in p or "submit" in p for p in problems)
    return Check("A8", "Forms work without heavy JavaScript and every field has a label",
                 "pass" if not problems else "fail" if hard else "warn",
                 "; ".join(problems) or f"{len(page.forms)} form(s): labelled, with action and submit", 2)


def run_agent(url: str, fetcher: core.Fetcher) -> dict:
    page, resp, robots, origin = core.prepare(url, fetcher)
    extra = {}
    if robots.allowed(core.UA_TOKEN, origin + "/llms.txt"):
        extra["llms"] = fetcher.fetch(origin + "/llms.txt")
    return core.report("agent-friendly-site", url, resp, audit_agent(page, resp, robots, extra), fetcher)


if __name__ == "__main__":
    sys.exit(core.main(runner=run_agent))
