# Recipe: make a website ready for AI search

| Field | Value |
|---|---|
| ID, revision, status | `ai-search-ready-site`, v0.1, candidate |
| Classification | write, external, irreversible, control, repeat, sources |
| Classified by | missing |
| Checked by | missing |
| Record | missing |
| Status | draft-only |
| Owner, approver | The web-search role of the GTM playbook runs it; the site owner approves every live change and every crawler decision |
| Capabilities | read-only HTTP GET of the one site being audited; `workspace.write` for the audit report and the change list; staging write only where the owner grants it; no production, DNS or CDN write |
| Policy pins | [recipe contract](../recipe-contract/CONTRACT.md) v0.1; GTM playbook v1.2 `ROUTES/website-search.md` (approval, staging, rollback, read-back; no fake citations or manipulative search tactics) |

**First step: if Status says draft-only, prepare and show, and stop before any effect.**

## Outcome

The site's public facts can be fetched, read, indexed and quoted by the search systems behind AI assistants (Google AI Overviews and AI Mode, ChatGPT search, Claude, Perplexity, Bing and Copilot), and the owner has made and recorded a decision on model-training crawlers. A dated audit report shows the score before and after.

## When to use, and not

Use when building or rebuilding a site, when assistants describe the business wrongly or not at all, or as a quarterly check. It is the technical half of the GTM 1.3 candidate's SEO and AI search brief, which owns intent, entities and page content.

Not a ranking promise: no vendor documents a way to be chosen as a source beyond being indexable, useful and accurate. Not for hidden text, prompt-style instructions to models, invented statistics or markup that claims what the page does not show. Not for auditing sites the business does not own or is not asked to review.

## Checklist

"Automated" rows are scored by [`scripts/site_audit.py`](scripts/site_audit.py); "owner" rows are reported, never scored; "manual" rows are checked by a person or agent by hand.

| ID | Item | How checked |
|---|---|---|
| S1 | Search and answer crawlers may fetch the page: Googlebot, Bingbot, OAI-SearchBot, Claude-SearchBot, PerplexityBot | automated (robots.txt, RFC 9309 matching) |
| S2 | Model-training tokens (GPTBot, ClaudeBot, Google-Extended, Applebot-Extended, CCBot, Meta-ExternalAgent) are allowed or blocked as the owner decided | owner (reported, not scored) |
| S3 | The page answers 200 with HTML and carries no noindex; nosnippet or max-snippet:0 is a warning, because Google needs a snippet-eligible page for AI features | automated |
| S4 | The main content is in the served HTML, without running JavaScript | automated (visible words) |
| S5 | Title, meta description, html lang and exactly one h1 | automated |
| S6 | One canonical URL on the same site | automated |
| S7 | JSON-LD parses and names the business (Organization, LocalBusiness or Person); every value is visible on the page | automated (parse and type); manual (matches the page) |
| S8 | A sitemap, declared in robots.txt or at /sitemap.xml, with accurate lastmod dates | automated |
| S9 | The page shows when it was last updated (dateModified, article time or a time element) | automated |
| S10 | The page links to canonical facts pages: about and contact | automated |
| S11 | llms.txt: optional, recorded only | automated (information only) |
| S12 | No CDN or firewall rule blocks the search crawlers named in S1 (for example a default AI-crawler block) | manual (CDN settings, server logs) |
| S13 | Google Search Console's generative AI setting and Bing Webmaster Tools are set up; IndexNow is used where the host supports it | manual |
| S14 | Facts are the same on the site, in structured data and on owned listings (name, address, phone, prices, opening hours) | manual |
| S15 | A dated answer-engine check from the SEO and AI search brief, section 6, before and after | manual |

## Steps

1. [agent] Confirm the owner, the site, the pages in scope (home, about, contact, pricing, the main product or service pages) and the approval route. The audit reads public pages only.
2. [agent] Run `python3 -I scripts/site_audit.py <URL>` for each page in scope, one page at a time; keep the JSON report (`--json`) with its date. The script stops by itself if robots.txt forbids it.
3. [agent] Do the manual rows S12 to S15 and record what was looked at, when, and what could not be checked.
4. [agent] Write the change list: each failed or warned row, the fix, the file or setting it touches, and its rollback. Typical fixes: render the main content on the server; add title, description and one h1; add or correct canonical, sitemap and lastmod; add Organization or LocalBusiness JSON-LD that repeats only what the page shows; add or correct an about page and a contact page that state the facts plainly.
5. [agent, person decides] Put the crawler decision to the owner as one question with the trade-off (see Authority and limits). Record the answer and its date.
6. [agent] Prepare the fixes on staging and re-run the audit against staging.
7. [person] The owner approves the release, with rollback ready.
8. [agent] After release, read back the live page, re-run the audit, and record before and after scores in the work record. Re-run the answer-engine check after a month; results vary, so they are signals, not measurements.

## Human touchpoints

The owner answers the crawler question (step 5) and approves each release (step 7). A person checks by eye that structured data matches the page (S7) and that facts agree across listings (S14).

## Authority and limits

The agent may audit, draft and prepare on staging. It may not change the live site, robots.txt, CDN or firewall rules, DNS, Search Console or Webmaster settings, or listings, without the owner's approval for that change.

Owner decisions, never the agent's: whether to allow model-training crawlers (GPTBot, ClaudeBot, Google-Extended, Applebot-Extended, CCBot, Meta-ExternalAgent); whether to stay in Google's generative AI features; whether to use a CDN's pay-per-crawl or AI-blocking defaults. The trade-off to show: blocking training does not remove the site from AI search where the vendor separates the tokens (OpenAI, Anthropic, Perplexity, Apple), but it is a statement about future model training and is not retroactive. Google-Extended does not control AI Overviews or AI Mode; those follow Googlebot and Search Console.

A written limit binds only if a person or native control enforces it: here the native control is that the agent has no production, DNS or CDN credential.

## Chain

Reads from: the public site, robots.txt, the sitemap, /llms.txt, vendor documentation. Writes to: the audit report and change list in the workspace; staging where granted. Hands to: the owner for decisions and release; the SEO and AI search brief for content work. Final reader: the owner.

## Private configuration

Site URL and pages in scope, staging location, the owner and approver, the CDN and host in use, Search Console and Webmaster access holders. Kept in the business's own workspace.

## Inputs and provenance

Vendor crawler documentation changes often: each crawler token and rule in the checklist names its source and date under Sources; re-check them before each quarterly run and record the date read. Audit reports carry the script version, the URL, the date and the requests made.

## Preflight

The site is the owner's or the owner asked for the review; the script's version is recorded; robots.txt allows the audit. Before a release: staging passes, rollback is ready, approval is recorded.

## Timeout and stop

The script stops on a robots.txt disallow, a robots.txt server error (RFC 9309: assume complete disallow), a Crawl-delay over 30 seconds, an unreachable page, or a redirect to another site. Each request times out after 15 seconds. A failed release is rolled back, not patched live.

## Idempotency and reconciliation

The audit is read-only and can be re-run; each run is a new dated report. Fixes are recorded with their file or setting, so a second run shows whether they landed.

## Fallback

If the script cannot run (blocked, no Python), do the checklist by hand from the page source and robots.txt, and say so in the report.

## Approval before the effect, or standing mandate

Every live change needs the owner's approval of that change, as in GTM v1.2 `ROUTES/website-search.md`. No standing mandate is assumed.

## Person checks

A person checks the crawler decision record, the structured data against the page, and the live read-back after release.

## Acceptance evidence

A dated audit report before and after (JSON), the change list with rollback, the owner's dated crawler decision, the release approval, and the live read-back.

## Evidence level

SPECIFIED. The audit script has offline tests on fixture pages (`tests/test_site_audit_recipes.py`, run in CI); they show the script scores those fixtures as this checklist says, not that a well-scored site is cited by any assistant. Reported, unchecked.

## What the vendors say, and how strong the evidence is

Verified in vendor documentation (dates as shown on the page, or fetched 7 December 2026 where the page shows none):

- Training and search are separate robots.txt tokens. OpenAI: GPTBot is training, OAI-SearchBot is ChatGPT search inclusion, ChatGPT-User acts for a user and "robots.txt rules may not apply" (developers.openai.com/api/docs/bots, undated). Anthropic: ClaudeBot is training, Claude-SearchBot is search, Claude-User fetches for a user; all honour robots.txt and Crawl-delay (support.claude.com/en/articles/8896518, 4 November 2026). Perplexity: PerplexityBot indexes and is not used for training; Perplexity-User "generally ignores robots.txt" (docs.perplexity.ai, perplexity-crawlers, undated). Apple: Applebot-Extended does not crawl and only controls training use (support.apple.com/en-us/119829, 4 September 2026).
- Google AI Overviews and AI Mode use the normal Search index: a page must be indexed and eligible for a snippet, and a Search Console setting can exclude a site from generative AI features. Google says structured data is not required for generative AI search and that Google Search does not use llms.txt or other AI text files (developers.google.com/search/docs/appearance/ai-features, undated; support.google.com/webmasters/answer/16908024, rolled out by 31 August 2026).
- Bing recommends IndexNow so AI answers use the current page, and reports AI citations in Bing Webmaster Tools, public preview since 10 February 2026 (blogs.bing.com/webmaster, February 2026). A July 2025 Bing post on accurate lastmod for AI search was read only through search snippets.
- Cloudflare has blocked AI crawlers by default for new sites since 1 July 2025; its Content-Signal robots.txt lines express preferences and are not enforced (blog.cloudflare.com, content-signals-policy).
- FAQ rich results are limited to well-known government and health sites since August 2023 (developers.google.com/search/blog/2023/08/howto-faq-changes).

Thinner evidence:

- JavaScript: one measurement (Vercel and MERJ, 17 December 2024) found that GPTBot, OAI-SearchBot, ChatGPT-User, ClaudeBot and PerplexityBot do not run JavaScript; no vendor documents its rendering. S4 follows it.
- llms.txt is a proposal (llmstxt.org). No major assistant vendor says it reads other sites' llms.txt; Google says it does not. A log study across 137,000 domains found 97% of published files received no requests (Ahrefs, 15 June 2026; a vendor study, not peer-reviewed). S11 records it and scores nothing.
- No assistant vendor says that JSON-LD earns citations; S7 is scored because it helps ordinary search features and states facts in one checkable place.
- How Claude picks sources is not published; Brave Search is listed as a subprocessor for Claude's web search (press reports, 21 March 2025; not checked against Anthropic's own list).

## Origin

Asked for by the maintainer, 7 December 2026: do our GTM recipes cover websites that AI search can learn from and cite? Before this recipe, only the GTM route and the 1.3 candidate's content brief existed.
