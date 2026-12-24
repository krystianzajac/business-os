# SEO and AI search brief

## Purpose

This brief plans how the business becomes findable, and accurately described, when its customers search: in traditional search results and in AI assistants and answer engines that summarise the web. It covers what people are trying to do when they search (intent), the entities that define the business and its topic (the product, the category, the problems, the people behind it), the pages that should answer each question, and the technical and trust signals that help search systems understand those pages. Nobody can promise that a search system finds, ranks or quotes them.

The principle is simple: be the most useful, accurate and clearly structured answer to questions your best-fit customers actually ask. No keyword stuffing, no fabricated expertise, no fake reviews or citations, no manipulative tactics. The playbook's website and search route forbids fake citations and manipulative search tactics; this brief puts that into practice.

## When to use (and when not)

Use it when:

- planning new pages or rewriting existing ones;
- organic trial starts or branded search fall;
- prospects or AI assistants describe the business wrongly or not at all;
- launching a product, feature or category position.

Do not use it:

- to chase volume in topics unrelated to the ICP;
- to produce near-duplicate pages for every town or trade variation without unique value;
- to game answer engines with hidden text, prompt-style instructions on pages or invented statistics.

## Inputs and evidence

| Input | Source |
|---|---|
| ICP, personas and their language | IDEAL_CUSTOMER_PROFILE.md, BUYER_PERSONAS.md |
| Positioning, category, words to use and avoid | POSITIONING_AND_MESSAGING.md |
| Claims register | Private workspace |
| Customer questions | Support tickets, sales calls, interviews, on-site search |
| Search data | Search console and keyword tools the business is licensed to use |
| Current site inventory | Site crawl, analytics |
| Answer-engine observations | A dated, manual prompt log (see section 6) |
| Competitor and alternative pages | Public pages only, dated |
| People who can author or review with real expertise | Owner, product owner, CX lead, named external experts with consent |

## Template

### 1. Goal and measures

Goal, metric, baseline, target, deadline, owner. Prefer outcomes (qualified trial starts from organic, assisted conversions) over rankings alone. Counter-metrics: bounce on landing pages, support contacts from confused visitors.

### 2. Search intent map

| Question or query theme (customer words) | Intent (learn, compare, do, buy, fix) | Persona | Journey stage | Current page (if any) | Gap | Target page | Priority |
|---|---|---|---|---|---|---|---|

Group by intent, not by individual keyword. One page should answer one intent thoroughly.

### 3. Entity map

| Entity | Type (organisation, product, category, problem, feature, person, place) | Canonical name and description | Where it is defined on our site | Related entities | Consistent across profiles? |
|---|---|---|---|---|---|

Entities help search systems and AI assistants connect who you are with what you do. Use the same names everywhere: site, help centre, directory listings, partner pages, app store listings.

### 4. Page briefs

For each target page:

| Field | Content |
|---|---|
| Primary question answered | |
| Persona and stage | |
| Direct answer (first 2 to 3 sentences, plain words) | |
| Supporting sections | |
| Evidence and claims (IDs) | |
| Author and reviewer (real people, real relevant experience) | |
| Internal links (to and from) | |
| Structured data type, if appropriate | |
| What this page must not say | |

### 5. Trust and technical checklist

- Clear organisation details: legal name, address, contact, company information where required.
- Author pages for named authors, describing real roles and experience only.
- Structured data that matches visible content; no markup for content that is not on the page. It is optional for Google's AI search. Do not promise citations on the strength of markup; the recipe below holds the evidence.
- Crawler settings, the page's words in the HTML as served, `llms.txt` and the other technical checks: use the shared recipe [ai-ready-website](../../../recipes/ai-ready-website/RECIPE.md), which holds what the makers say (read on 24 December 2026), and re-read it before relying on it. The owner decides which crawlers may visit.
- Accessible, fast, mobile-friendly pages; correct canonical tags and redirects.
- Consent-based analytics and tracking.
- A help centre and pricing page that state facts plainly, so assistants can quote them correctly.

### 6. Answer-engine visibility check

| Date | Assistant or engine (generic label) | Prompt (customer-style question) | Did it mention us? | Was it accurate? | Which source did it cite? | Action |
|---|---|---|---|---|---|---|

Manual and dated. Observations vary by time, user and location; treat them as signals, not measurements. Actions are always improvements to our own content or legitimate profiles, never attempts to manipulate the system.

### 7. Off-site presence

Legitimate listings and profiles (business directories, app marketplaces, partner directories) kept accurate. Reviews requested only in ways the platform permits, never incentivised against its rules, never written by staff or agents.

Earned links: list what we publish that another site has a reason to cite, and ask only where it helps that site's readers. Never buy, trade or fake links to influence ranking ([Google's spam policies](https://developers.google.com/search/docs/essentials/spam-policies), read on 13 December 2026).

### 8. Plan and review

Pages to create, update, merge or retire, with owners and dates; review cadence.

## How an agent runs it

1. **Confirm brief, owner and goal.** Web changes are external work; the owner and approval route must be known before drafting.
2. **If prerequisites are missing.** If any of these is missing (the personas, positioning or search data), do not wait silently: proceed with labelled assumptions in its place, and list each missing prerequisite under "Open decisions and next actions", just before the completed checklist, with the action, an owner and what it unblocks. If no claims register or named claims approver exists yet, draft a starter claims register in the output with every claim PROPOSED, label any copy that uses those claims "draft: claims not yet approved", and list naming the claims approver as the first open decision; nothing built on them is used externally until the claims are approved (see POSITIONING_AND_MESSAGING.md). If no independent reviewer is available, record your own challenge notes and list independent review as a next action with an owner; self-review never closes the adoption gate. An assumption never stands in for an approval: a missing approval blocks use, not drafting.
3. **Collect questions.** From tickets, calls, interviews and search console, in customers' own words. No personal data in the brief.
4. **Build intent and entity maps.** Mark search volume figures with tool and date; never invent volumes.
5. **Audit current pages** against the map: gaps, duplicates, outdated claims, inconsistent names.
6. **Run the answer-engine check** with a fixed set of prompts, logged with date. Record inaccuracies about the business as actions for our own content.
7. **Draft page briefs.** Every claim gets an ID; author and reviewer are real people who agree to be named. Expertise is never invented: no fictional authors, no inflated credentials, no "experts say" without a named, consenting expert.
8. **Independent challenge.** Devil's Advocate checks for keyword stuffing, thin or duplicate pages, unsupported claims, structured data that misrepresents the page, and anything that reads as written for machines rather than people.
9. **What the agent may do alone (T0).** Research, audit, briefs, drafts in staging, accessibility and technical checks.
10. **What it may not do alone.** Publish or change live pages (T2, exact approval), change redirects or site-wide templates without approval and rollback, create listings or profiles in the business's name without authority, request or post reviews, or add markup claiming ratings or credentials that are not real.
11. **Release.** Prepare on staging, validate (mobile, accessibility, links, canonical, structured data, consent and tracking), get approval, release with rollback, read back the live page, record evidence.
12. **Review monthly**, and re-run the answer-engine check quarterly.

## Quality checklist

A first draft must pass every draft quality item. Adoption gates stay open until the output is adopted, and nothing is used or published while any gate is open. A field marked Unknown, with how and from whom the answer will be obtained, passes draft quality; an invented value never does.

### Draft quality (a first draft must pass these)

- [ ] Every section of the template is present; a section that does not apply says why. The output ends with this checklist, filled in: PASS, FAIL or UNKNOWN for each line.
- [ ] Intents are grouped and each has one target page.
- [ ] Every search volume figure has a tool and date.
- [ ] Entity names are consistent across site and listings.
- [ ] Each page opens with a direct answer in plain words.
- [ ] Every claim has a claims register ID with its status shown; any page using a claim not yet approved is labelled "draft: claims not yet approved".
- [ ] No fictional authors or reviewers; author and reviewer fields name real people or are marked Unknown.
- [ ] No keyword stuffing, hidden text, doorway pages or misleading markup.
- [ ] Answer-engine checks are dated and treated as signals.
- [ ] Reviews and listings follow platform rules; no link is bought, traded or faked for ranking.
- [ ] Staging validation and rollback are planned.
- [ ] Every ID cited (evidence, assumption, claim, interview) is defined in this output or in the source record it links to, and each source is described as exactly what it is, with its date.
- [ ] Evidence entries state only what their source says; anything inferred from a source is marked assumption and names the source it was inferred from.
- [ ] Missing prerequisites, pending approvals and open questions are listed under "Open decisions and next actions", each with an owner.

### Adoption gates (before the output is used or published)

- [ ] Every claim has a claims register ID with valid status.
- [ ] Authors and reviewers are real, consenting and relevantly experienced.

## Worked example

*Fictional example. Fernhill, its people, pages and figures are invented for illustration. Search themes are illustrative, not measured data.*

### 1. Goal

Grow trial starts from organic search by best-fit firms (ICP score 22 or more) from a baseline of 48 per month (October 2026 analytics) to 65 per month by 30 June 2027. Owner: head of growth. Counter-metric: support tickets tagged "confused about price or VAT" (31 in the journey map period) should fall, not rise.

### 2. Intent map (extract)

| Theme (customer words) | Intent | Persona | Stage | Current page | Gap | Target | Priority |
|---|---|---|---|---|---|---|---|
| "plumber job diary app", "job sheet app for heating engineers" | Compare | Office manager | Considering | Home page | No trade-specific page | Heating and plumbing page | High |
| "how to move job diary off paper" | Learn | Office manager | Considering | None | Missing | Guide (content calendar CC-01) | High |
| "job sheet app works offline" | Do | Engineer, senior engineer | Evaluating | Feature list, one line | Thin | Offline working page | High |
| "how much is job management software for small firms" | Buy | Owner | Considering | Pricing page | VAT not shown with worked example | Pricing page update | High |
| "gas safety certificate software" | Do | Owner | Any | None | Do not target: we do not certify compliance (FH-C-009 BLOCKED) | None | Excluded |
| "field service management enterprise routing" | Compare | n/a | n/a | None | Outside ICP | None | Excluded |

### 3. Entity map (extract)

| Entity | Type | Canonical description | Defined at | Consistent? |
|---|---|---|---|---|
| Fernhill | Organisation | UK company making job management software for small trades firms | About page | App store listing still says "field service app": fix |
| Fernhill (product) | Product | Job management for small trades firms: scheduling, job sheets, invoicing | Home page | Yes |
| Job management for small trades firms | Category | Positioning v1.1 | Home, about | Partner directory uses "FSM": request update |
| Offline job sheets | Feature | FH-C-003 wording | Offline page | Yes |
| Supported accounting software | Feature | FH-C-005, linked list | Integrations page | Yes |

### 4. Page brief: offline working page

| Field | Content |
|---|---|
| Question | "Will the app work where there is no signal?" |
| Persona | Engineer, senior engineer (blocker) |
| Direct answer | "Yes. Engineers can record job sheets, photos and signatures with no signal; they sync when the phone is back online, and it needs some free storage." |
| Sections | What works offline; what needs signal; how sync handles conflicts; storage needed; how to test it in a trial |
| Claims | FH-C-003 (APPROVED), qualifier in the direct answer |
| Author and reviewer | Product owner (author, real role); CX lead (reviewer) |
| Links | From the heating and plumbing page and the trial checklist; to the help article on sync |
| Structured data | None needed for this page. If any: Organization markup on the about page, repeating only what the page shows |
| Must not say | "Works anywhere", "never lose data", or anything about compliance |

### 5. Answer-engine check (extract, 4 December 2026)

| Engine | Prompt | Mentioned? | Accurate? | Cited source | Action |
|---|---|---|---|---|---|
| Assistant 1 | "What job management apps work offline for small plumbing firms in the UK?" | Yes | Partly: said "from £35" | An outdated directory listing | Correct the listing; make pricing page state price and VAT plainly |
| Assistant 2 | Same | No | n/a | Larger platforms' pages | Publish the offline page with a direct answer |
| Assistant 1 | "Does Fernhill integrate with accounting software?" | Yes | Yes | Integrations page | None |

### 6. Off-site

Correct the directory listing price (owned listing, head of growth approves). Ask the accounting integration partner to use the canonical description in their marketplace (partnerships lead, under the partner agreement). Review requests: one in-app prompt after 60 days for customers with no open support case, as the review platform permits; no incentives.

### 7. Plan

Offline page and heating and plumbing page by 31 January 2027 (staging, approval, release with rollback); pricing page VAT worked example by 15 February (pricing claims FH-C-001 unchanged); quarterly answer-engine check next on 4 March 2027.

## Common mistakes

- **Writing for crawlers.** Repeating a phrase ten times makes a page worse for people and is treated as manipulation.
- **Town and trade doorway pages.** Hundreds of near-identical pages add nothing and can harm the whole site.
- **Invented authority.** Fake authors, inflated credentials and "studies show" without a source are fabrication.
- **Markup that lies.** Ratings, prices or any other fact in structured data must match what is visible and true.
- **Ignoring inconsistency.** If your own listings disagree, assistants will repeat the wrong version.
- **Treating one answer-engine response as a ranking.** Responses vary; log them with dates and act on patterns.
- **Targeting topics you cannot serve truthfully.** Ranking for "compliance software" when you are not one invites misleading claims.
