# GTM v1.3 candidate: templates

**Candidate: not released, not certified.** Published for review only. These 17 templates and this README are not part of the released GTM v1.2 in [playbooks/gtm](../gtm/START_HERE.md), have no policy model, manifest or checks of their own, carry no certification and grant no authority. See [KNOWN_LIMITS.md](../../KNOWN_LIMITS.md).

Status: candidate additions for GTM v1.3 (not yet part of a released playbook). Released GTM v1.2 ([`playbooks/gtm/`](../gtm/START_HERE.md) in this repository; `.abos/packages/gtm/` once installed) is unchanged; at release these templates move into the playbook under `templates/`, and later template-only changes ship as patch releases. They implement the playbook's authority, risk tiers, claims and brand controls; they never grant authority. Filled-in templates belong in the business's own workspace, never inside the installed package. Where a template produces something customer-facing or a public claim, the playbook's approval rules apply.

## Task to template

Find the request, open that one template, and start. "Needs first" lists what the template expects; if any of it is missing, follow the template's "If prerequisites are missing" step (draft with labelled assumptions and list each gap as a next action with an owner) rather than producing the prerequisites unasked or waiting. The route and role column is a suggestion; confirm it in the released playbook's `ROUTES/` file.

| If the task is | Use | Needs first | Likely route and accountable role |
|---|---|---|---|
| Who should we sell to, and who not? | [Ideal customer profile](templates/IDEAL_CUSTOMER_PROFILE.md) | Customer and deal evidence | market-research; research-strategy |
| Who is involved in the buying decision? | [Buyer personas](templates/BUYER_PERSONAS.md) | ICP | market-research; research-strategy |
| What else could customers choose, and how do we compare? | [Competitor analysis](templates/COMPETITOR_ANALYSIS.md) | ICP | market-research; research-strategy |
| How do we describe ourselves, and what can we claim? | [Positioning and messaging](templates/POSITIONING_AND_MESSAGING.md) | ICP and competitor analysis (personas help), or labelled assumptions | positioning-offer; research-strategy |
| How should we look and sound? | [Brand book](templates/BRAND_BOOK.md) | Positioning, discovery references | creative-video; creative |
| What does a customer go through from first touch to renewal or exit? | [Customer journey map](templates/CUSTOMER_JOURNEY_MAP.md) | Personas | retention-expansion; lifecycle |
| What should we charge, and how should plans be packaged? | [Pricing and packaging](templates/PRICING_AND_PACKAGING.md) | ICP, competitor analysis, Finance unit economics model | positioning-offer; research-strategy |
| How do we qualify, run and forecast deals? | [Sales playbook](templates/SALES_PLAYBOOK.md) | ICP, personas, positioning, pricing | meetings-handover; sales |
| How do we run a discovery call or demo? | [Discovery and demo](templates/DISCOVERY_AND_DEMO.md) | Personas, positioning, sales playbook | meetings-handover; sales |
| How do we answer objections or a named competitor? | [Objection handling and battlecards](templates/OBJECTION_HANDLING_AND_BATTLECARDS.md) | Competitor analysis, positioning, claims register | meetings-handover; sales |
| What should we publish, and when? | [Content calendar](templates/CONTENT_CALENDAR.md) | Personas, journey map, brand book | organic-social; channel-community |
| How do we get found in search and AI answers? | [SEO and AI search brief](templates/SEO_AND_AI_SEARCH_BRIEF.md) | Personas, positioning, claims register | website-search; web-search |
| Plan one campaign | [Campaign brief](templates/CAMPAIGN_BRIEF.md) | Goal, ICP, persona, positioning, claims register | campaign-launch; lead |
| Launch a product, feature or offer | [Launch plan](templates/LAUNCH_PLAN.md) | Positioning, campaign brief, content calendar | campaign-launch; lead |
| Contact prospects who have not asked to hear from us | [Outbound sequences](templates/OUTBOUND_SEQUENCES.md) | T3 approval and channel matrix (without them, only the decision request) | outbound; sales |
| Work with referrers, resellers or partners | [Partner programme](templates/PARTNER_PROGRAMME.md) | ICP, pricing, Finance unit economics model | partner; partnerships |
| Why do we win or lose deals? | [Win/loss interview guide](templates/WIN_LOSS_INTERVIEW_GUIDE.md) | Sales playbook, CRM deal data | market-research; research-strategy |

## Weekly self-improvement retro

Hold one every week under the shared core rule `core/WEEKLY_RETRO.md` ([read it](../../core/WEEKLY_RETRO.md); SHA-256 `6e4a602a5398779dbfa09d389837df626365acc59cf2ea53ccea2c6537b918c4`), with the recipe [`weekly-retro`](../../recipes/weekly-retro/RECIPE.md).

- **Failure signals:** claims published without evidence; follow-ups not sent on time; contact with someone who opted out; results reported from the wrong baseline; copy the owner had to correct.
- **Metric:** items published in the agreed window that were corrected or withdrawn, out of all items published in that window.

At release this section moves into `OPERATIONS/QUALITY_AND_LEARNING.md`. Released GTM v1.2 is unchanged and does not have it.

## Minimum reading for a drafting task

Read the template itself, plus the released GTM rules it cites, not the whole playbook: CORE_RULES.md (rules 7, 9 and 16 cover approval, truth and handoffs) and the one `ROUTES/` file for the task. The worked example at the end of each template is optional reading: it shows a draft that passes the template's own checklist, so copy its patterns, not its figures. Drafting is internal work (T0). Read `OPERATIONS/AUTHORITY.md`, `SECURITY/` and `TEMPLATES/RECORDS.md` before anything is used, sent or published.

## Conventions every template shares

- **Open decisions and next actions.** Every output ends with this list: each missing prerequisite, data request, pending approval and open question, with an owner, what it unblocks, and a status (OPEN, PENDING approval, DONE). This is also where "approval pending" is recorded.
- **Unknown.** A field marked Unknown, with how and from whom the answer will be obtained, passes draft quality; an invented value never does.
- **No claims register yet.** Draft a starter register with every claim PROPOSED, label copy that uses them "draft: claims not yet approved", and make naming the claims approver the first open decision (see [Positioning and messaging](templates/POSITIONING_AND_MESSAGING.md)).
- **Sources carry dates.** Every source is described as exactly what it is, with its date. A source with no date of its own (an owner statement, a forwarded note, a paraphrase given on request) is recorded as "undated, received <date>", using the date it reached you; never leave the date blank and never invent one.
- **One evidence register.** Each business keeps a single evidence register in its GTM workspace as the source of truth for evidence (E) and assumption (A) IDs. IDs are unique within that workspace and are reused, never renumbered, across documents: the ICP, personas, positioning and every later output cite the same E3 for the same interview log. A document's evidence section is an extract of the register; a new finding gets the next free register ID, and if no register exists yet, the first document's evidence table becomes it. Claim IDs work the same way through the claims register.
- **Service businesses.** "Product owner" means whoever can confirm what the business delivers; "features" means the components of the service; "usage data" means delivery records.

## How to use a template

Every template has the same sections: purpose, when to use it, inputs and evidence, the template itself, how an agent runs it, quality checklist, and a worked example. Fill the template from evidence (customer interviews, win/loss notes, CRM data, analytics, public sources), mark every claim as **evidence** or **assumption**, and record sources. Each quality checklist has two parts. **Draft quality** is what a first draft must pass. **Adoption gates** (owner approval, independent challenge, claims approval, back-tests that need data the business has not yet supplied, review dates) stay open until the output is adopted; nothing is used or published while a gate is open. A draft is finished when draft quality passes, not when every field has text.

## Templates

| Template | Output | Depends on |
|---|---|---|
| [Ideal customer profile](templates/IDEAL_CUSTOMER_PROFILE.md) | Who to sell to and who not to | Customer and deal evidence |
| [Buyer personas](templates/BUYER_PERSONAS.md) | The people in the buying decision | ICP |
| [Positioning and messaging](templates/POSITIONING_AND_MESSAGING.md) | Category, value, proof, message house | ICP, personas, competitor analysis |
| [Competitor analysis](templates/COMPETITOR_ANALYSIS.md) | Alternatives, their strengths, our wedge | ICP |
| [Brand book](templates/BRAND_BOOK.md) | Identity, voice, visual system, usage rules | Positioning |
| [Customer journey map](templates/CUSTOMER_JOURNEY_MAP.md) | Stages, jobs, touchpoints, friction, owners | Personas |
| [Campaign brief](templates/CAMPAIGN_BRIEF.md) | One campaign, its audience, offer, measures | All of the above |
| [Pricing and packaging](templates/PRICING_AND_PACKAGING.md) | Value metric, tiers, fences, price points, discount policy, change governance | ICP, competitor analysis, Finance unit economics model |
| [Sales playbook](templates/SALES_PLAYBOOK.md) | Qualification, stages with entry and exit criteria, forecast, handover to CX | ICP, personas, positioning, pricing |
| [Discovery and demo](templates/DISCOVERY_AND_DEMO.md) | Discovery call guide and demo script by persona and pain | Personas, positioning, sales playbook |
| [Objection handling and battlecards](templates/OBJECTION_HANDLING_AND_BATTLECARDS.md) | Agreed responses and one card per alternative, approved claims only | Competitor analysis, positioning, claims register |
| [Content calendar](templates/CONTENT_CALENDAR.md) | Planned content by persona, stage, claim, approver and frequency cap | Personas, journey map, brand book, campaign briefs |
| [SEO and AI search brief](templates/SEO_AND_AI_SEARCH_BRIEF.md) | Search intent, entities, page briefs, answer-engine checks | Personas, positioning, claims register |
| [Outbound sequences](templates/OUTBOUND_SEQUENCES.md) | Approved first-contact sequences within data and channel limits | ICP, positioning, channel matrix, owner approval |
| [Launch plan](templates/LAUNCH_PLAN.md) | Launch size, readiness gates, channel plan, go or no-go, stop plan | Positioning, campaign brief, content calendar |
| [Win/loss interview guide](templates/WIN_LOSS_INTERVIEW_GUIDE.md) | Buyer interviews, coding and findings with owners | Sales playbook, CRM deal data |
| [Partner programme](templates/PARTNER_PROGRAMME.md) | Partner types, terms, data handling, collateral, governance | ICP, pricing, Finance unit economics model |

Suggested order: ICP, competitor analysis, personas, positioning and messaging, brand book, customer journey map, then pricing and packaging (with the Finance unit economics model), sales playbook, discovery and demo, objection handling and battlecards, SEO and AI search brief, content calendar, campaign briefs, launch plan, outbound sequences (only after owner approval of the channel), partner programme, and win/loss interviews as a standing programme that feeds back into the ICP, positioning and battlecards.

## The worked example company (fictional)

All worked examples use one fictional business, so the templates connect: **Fernhill**, a UK software company selling a scheduling and job-management tool to small trades businesses (plumbers, electricians, heating engineers; 2 to 25 staff). Founded 2023, 14 staff, about 900 paying customers, monthly subscription per user: Core £39 and Plus £55 (plan details in the Finance unit economics template). Sells self-serve online plus a small inside-sales team for firms over 10 staff. Main alternatives: paper diaries and spreadsheets, generic calendar apps, and two larger field-service platforms aimed at bigger firms. Fernhill and every figure about it are invented for illustration.

**Known example inconsistency (to reconcile in the next pass):** the ICP template's cohort retention (88%, 79%, 71%) and the customer journey map's 2.4% blended monthly churn use different bases and do not yet reconcile. Finance's unit economics template flags the same point. Examples are illustrative; fix the basis before reusing the figures.

## Changes

- 5 December 2026: published as a candidate in this repository, copied from the private source revision of 1 December 2026. Paths into that repository, private record IDs and commit references were replaced with plain descriptions; contract revisions are named by date. No rule, route, test case or control changed.
- 29 November 2026, second trial fixes: worked examples of the ICP, personas, competitor analysis, positioning and objection handling templates audited line by line against their own draft-quality checklists and corrected (claims dated with source owners and register wording, qualifiers beside claims, objections paraphrased or verbatim with a source ID, no BLOCKED claim in proof columns, segment ranking and open decisions added, Fernhill evidence IDs shared across documents); ICP rubric gains a maximum check, an Unknown-criteria rule and a basis column, economic fit a type column, and drafting derives what the data allows; positioning claims register gains a basis column (outcome, indicator or fact), team jargon may be Unknown, and copy must use register wording; personas, competitor analysis and objection handling gain an evidence extract and open decisions; this README gains the source-date and single evidence register conventions, and marks worked examples as optional reading.
- 29 November 2026, acceptance trial fixes: every template's quality checklist split into draft quality and adoption gates, with the Unknown rule; an "If prerequisites are missing" step in every template; a drafting mode before a claims register exists (positioning and every template that consumes claims); traceability items (every cited ID defined, sources described exactly, inferences marked); positioning gains evidence and open-decision sections; this README gains the task-to-template table, minimum reading and shared conventions.
- 29 November 2026, field inputs: applies three field inputs from the founder's own practice (ranked segments and a finite acquisition budget; one CRM owner and a win or loss reason on every deal; confirmed outcomes kept apart from observed indicators); changed templates/IDEAL_CUSTOMER_PROFILE.md, templates/SALES_PLAYBOOK.md, templates/CAMPAIGN_BRIEF.md and templates/POSITIONING_AND_MESSAGING.md (fields and checklist lines only). The source inputs stay private; this does not affect how an adopter uses the templates.
