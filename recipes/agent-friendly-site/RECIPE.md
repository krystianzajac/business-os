# Recipe: make a website usable by AI agents

| Field | Value |
|---|---|
| ID, revision, status | `agent-friendly-site`, v0.1, candidate |
| Classification | write, external, irreversible, control, repeat, sources |
| Classified by | missing |
| Checked by | missing |
| Record | missing |
| Status | draft-only |
| Owner, approver | The web-search role of the GTM playbook runs it; the site owner approves every live change and every bot-access decision |
| Capabilities | read-only HTTP GET of the one site being audited; `workspace.write` for the audit report and the change list; staging write only where the owner grants it; no production, DNS or CDN write; never submits a form |
| Policy pins | [recipe contract](../recipe-contract/CONTRACT.md) v0.1; GTM playbook v1.2 `ROUTES/website-search.md`; recipe [ai-search-ready-site](../ai-search-ready-site/RECIPE.md) v0.1, whose fetcher and parser the audit reuses |

**First step: if Status says draft-only, prepare and show, and stop before any effect.**

## Outcome

An AI agent browsing for a person (Claude in Chrome, ChatGPT agent, Gemini in Chrome and similar) can find the site's facts, prices and policies, follow its links and complete its simple forms, reading the page's structure rather than guessing from screenshots; and where it must stop (login, CAPTCHA, payment) it hands over to the person cleanly. A dated audit report shows the score before and after.

## When to use, and not

Use when building or rebuilding a site, when customers say an assistant could not book, buy or find a price, or alongside the quarterly AI search check.

Not a reason to remove protections: login, payment and abuse controls stay, and agents are expected to hand those steps to the person. Not for building agent protocols (MCP servers, WebMCP, commerce protocols) without an owner's brief: those are listed below as options with their maturity.

## Checklist

"Automated" rows are scored by [`scripts/agent_audit.py`](scripts/agent_audit.py); "manual" rows are checked by hand.

| ID | Item | How checked |
|---|---|---|
| A1 | The page loads without a bot challenge or CAPTCHA | automated (for the audit's own user agent only) |
| A2 | Agents fetching for a person (ChatGPT-User, Claude-User, Perplexity-User) are not blocked in robots.txt, unless the owner decided so | automated |
| A3 | The main content is in the served HTML, without running JavaScript | automated |
| A4 | Landmarks: a main element and navigation | automated |
| A5 | Exactly one h1, headings in order, none empty | automated |
| A6 | Every link and button has a name; links are real URLs, not javascript: or click handlers | automated |
| A7 | Images have alt text | automated |
| A8 | Forms: every field has a label, the form has an action and a submit button, personal-detail fields have autocomplete | automated |
| A9 | Title and html lang | automated |
| A10 | Pricing, terms, privacy, returns or refunds and contact pages are linked; prices and policies are stated as text, with Offer or MerchantReturnPolicy structured data where it fits | automated (links and types); manual (the text is plain) |
| A11 | A Markdown or plain-text alternate, or llms.txt: optional, recorded only | automated (information only) |
| A12 | Every page and every product, plan or search result has its own stable URL that opens directly (state in the URL, not only in the session) | manual |
| A13 | The CDN or firewall lets verified, signed agents through (Web Bot Auth, for example Cloudflare signed agents) as the owner decided; rate limits answer 429 with Retry-After rather than a CAPTCHA | manual (CDN settings) |
| A14 | Login, CAPTCHA and payment steps say plainly what the person must do, so an agent can hand over | manual |
| A15 | One real task (find the price, send an enquiry) done end to end by a browsing agent on staging, with the result recorded | manual |

## Steps

1. [agent] Confirm the owner, the site, the pages in scope (home, pricing, contact, the main forms, terms, privacy, returns) and the approval route.
2. [agent] Run `python3 -I scripts/agent_audit.py <URL>` for each page in scope, one at a time; keep the JSON report (`--json`) with its date. It never submits forms.
3. [agent] Do the manual rows A12 to A15. For A15, use a browsing agent on staging only, never a live checkout or a real enquiry, and record the task, the agent, the date and where it stopped.
4. [agent] Write the change list: each failed or warned row, the fix, the template or setting it touches, and its rollback. Typical fixes: real button and a elements instead of clickable divs; label for every field; a server-handled form action; a main landmark and one h1; prices and policies as text on their own linked pages; state in the URL.
5. [agent, person decides] Put the bot-access decision to the owner as one question: which agents and crawlers the CDN lets through, whether to use the CDN's signed-agent allowlist, and what happens at the rate limit. Record the answer and its date.
6. [agent] Prepare the fixes on staging and re-run the audit and the A15 task.
7. [person] The owner approves the release, with rollback ready.
8. [agent] After release, read back the live pages, re-run the audit, and record before and after scores.

## Human touchpoints

The owner decides bot access (step 5) and approves each release (step 7). A person checks the A15 result and that pricing and policy text is accurate.

## Authority and limits

The agent may audit, draft, prepare on staging and run the A15 task on staging. It may not change the live site, robots.txt, CDN, firewall or bot-management rules, or remove any login, CAPTCHA, payment or abuse control, without the owner's approval for that change. Lowering a protection is always an owner decision, with the security owner consulted.

A written limit binds only if a person or native control enforces it: here the native control is that the agent has no production, DNS or CDN credential.

## Chain

Reads from: the public site, robots.txt, /llms.txt, vendor documentation; staging for A15. Writes to: the audit report and change list in the workspace; staging where granted. Hands to: the owner for decisions and release. Final reader: the owner.

## Private configuration

Site URL and pages in scope, staging location and test accounts, the owner, approver and security owner, the CDN and bot-management product in use.

## Inputs and provenance

Agent behaviour and protocols change monthly: each item below names its source and date; re-check before each run and record the date read. Reports carry the script version, URL, date and requests made.

## Preflight

The site is the owner's or the owner asked for the review; robots.txt allows the audit; A15 runs on staging with test data only.

## Timeout and stop

As in [ai-search-ready-site](../ai-search-ready-site/RECIPE.md): the script stops on a robots.txt disallow or server error, a long Crawl-delay, an unreachable page or a redirect to another site; 15 seconds per request. The A15 agent is stopped at any payment, login with real credentials, or CAPTCHA.

## Idempotency and reconciliation

The audit is read-only and can be re-run. A15 uses staging and test data, so a repeat creates nothing real.

## Fallback

If the script cannot run, check the rows by hand with the browser's accessibility tree view, and say so in the report.

## Approval before the effect, or standing mandate

Every live change and every bot-access change needs the owner's approval of that change. No standing mandate is assumed.

## Person checks

A person checks the A15 result, the bot-access decision record and the live read-back.

## Acceptance evidence

Dated audit reports before and after (JSON), the A15 record, the owner's dated bot-access decision, the release approval and the live read-back.

## Evidence level

SPECIFIED. The audit script has offline tests on fixture pages (`tests/test_site_audit_recipes.py`, run in CI); they show the script scores those fixtures as this checklist says, not that agents succeed on a well-scored site. Reported, unchecked.

## What the vendors say, and how strong the evidence is

Verified in vendor documentation (dates as shown on the page, or fetched 7 December 2026 where none is shown):

- Agents read structure. Anthropic's browser use tool works "through its structure (the accessibility tree, elements, forms, and tabs) and through screenshots" (platform.claude.com, browser-use-tool, undated). Google's web.dev guide "Build agent-friendly websites" says screenshots are slow and a fallback, and recommends real buttons and links, labelled fields and no transparent overlays (web.dev/articles/ai-agent-site-ux, undated). Semantic, accessible HTML is the most dependable lever.
- Agents hand over at logins and CAPTCHAs: Claude in Chrome "pauses and asks you to handle it manually" (code.claude.com/docs/en/chrome, undated). OpenAI's Operator was trained to ask the user to take over for login, payment and CAPTCHAs (openai.com, January 2025; current pages do not restate it).
- Agents can identify themselves. ChatGPT agent signs requests with HTTP Message Signatures (RFC 9421, Web Bot Auth) and a Signature-Agent header (developers.openai.com/commerce/agent-access, undated). Cloudflare treats signed agents as verified bots, since 1 July 2026, with allow or block presets on all plans (developers.cloudflare.com, signed-agents, updated 12 November 2026). Cloudflare has blocked AI crawlers by default for new sites since 1 July 2025.

Emerging or unproven, recorded and not scored:

- WebMCP: a W3C community group draft, not standards track (4 December 2026), with the page API now `document.modelContext`; Chrome plans an origin trial for versions 149 to 156 (Chrome intent of 15 May 2026, read through search snippets). Experimental.
- MCP: specification 2026-07-28. Discovery of a website's MCP server (server cards, `.well-known` paths) is only proposals. NLWeb (Microsoft, May 2025, MIT licence) turns schema.org data into an ask endpoint that is also an MCP server; no releases and no adoption evidence found.
- Markdown alternates: Cloudflare converts HTML to Markdown for clients that send `Accept: text/markdown` (12 February 2026); the clients it names are coding agents. llms.txt is a proposal, and a 137,000-domain log study found 97% of published files received no requests (Ahrefs, 15 June 2026; a vendor study).
- Agent commerce: OpenAI and Stripe's Agentic Commerce Protocol (29 September 2025), Google's AP2 (16 September 2025), and Visa and Mastercard agent programmes built on Web Bot Auth. Each needs an owner's brief and a payment provider; none is part of this recipe.
- Not found: any vendor guidance on how agents treat 429 and Retry-After, or on state in URLs. A12 and A13 are good practice, not vendor requirements.

## Origin

Asked for by the maintainer, 7 December 2026: do our GTM recipes cover websites an agent browsing for a user can reach efficiently?
