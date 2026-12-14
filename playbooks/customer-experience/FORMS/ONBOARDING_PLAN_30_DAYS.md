# Customer onboarding plan, first 30 days

Executes route R5 (onboarding, adoption and proactive success). Starts from the GTM sales handover and feeds the [customer health score](CUSTOMER_HEALTH_SCORE.md). How-to content comes from the [knowledge base](KNOWLEDGE_BASE_ARTICLE.md); contacts follow the shared contact policy.

## Purpose

The first 30 days decide whether a new customer gets the outcome they bought. The onboarding plan turns what was sold into named milestones, each with evidence that the customer has reached real value, not just logged in. It makes the promises from the sale visible to CX, so they are kept or corrected early, and it closes with a verified milestone or a documented exception, never a silent drift into "business as usual".

## When to use (and when not)

Use it:

- for every new account accepted from GTM through the handover, at a depth proportionate to the account (a light plan for self-serve, a full plan for sales-assisted accounts);
- when an existing account adds a significant new team, site or product module;
- when a customer restarts after a long lapse.

Do not use it:

- before CX has accepted the handover. If promises, scope or contacts are missing, flag the gap to GTM first;
- for installation, commissioning or fulfilment work owned by another work-package owner (XFI-07). The plan links to that work and tracks the customer outcome only;
- as a sales or expansion plan. Commercial offers stay with GTM.

## Inputs and evidence

| Input | Source |
|---|---|
| Accepted handover: plan, users, buying group, promises (exact wording, claim IDs), success criteria, start date, risks | GTM handover record |
| Entitlement and billing status | Billing, contract |
| Consented usage signals (logins, jobs created, invoices sent, active users) | Product analytics within approved purpose |
| Accessibility, language and channel preferences | CRM, handover |
| Contact policy: who may contact, how often, holds | CX contact policy |
| Dependencies owned elsewhere (data import, integration, hardware) | Work-package owner record |

## Template

### 1. Plan header

| Field | Content |
|---|---|
| Account ID and plan | |
| Handover reference and CX acceptance date | |
| Case owner (CX) and relationship owner | |
| Customer contacts and roles (administrator, champion, possible blocker) | |
| Customer's outcome in their words | |
| Promises made in the sale (exact wording, claim IDs) and status of each | |
| Success criteria agreed with the customer | |
| Risks and open objections | |
| Dependencies and their owners | |
| Channels and accessibility needs | |
| Plan depth (light or full) and reason | |

### 2. Milestones

| # | Milestone | Target day | Evidence of completion (not login) | Owner | Status | Date reached |
|---|---|---|---|---|---|---|
| 1 | Handover accepted and kickoff contact made | 1 to 3 | Contact logged; outcomes confirmed by customer | CX | | |
| 2 | Account set up for the customer's real use | 3 to 7 | Configuration matches agreed scope | Customer with CX | | |
| 3 | First real value event | 7 to 14 | The product did the job for a real piece of work | Customer | | |
| 4 | Team adoption | 14 to 21 | The intended users are active on real work | Customer with CX | | |
| 5 | Promise review | 21 | Every sale promise is kept, corrected or escalated | CX | | |
| 6 | Outcome check and close | 28 to 30 | Customer confirms the outcome or an exception is documented | CX | | |

Define value events in product terms (a job scheduled, an invoice sent), and agree them with Product so the data actually measures them.

### 3. Contact plan

| Day | Purpose | Channel | Sender | Message source | Service or marketing | Hold if |
|---|---|---|---|---|---|---|

All onboarding contacts are service messages: purpose-specific, no upsell. They count towards the shared frequency cap. An open complaint or billing dispute holds anything discretionary; essential service messages continue only under their own authority.

### 4. Exceptions and close

| Field | Content |
|---|---|
| Milestones missed, why, and agreed action | |
| Promise gaps and who was told (GTM, Product) | |
| Close type: verified milestone or documented exception | |
| Health score at close | |
| Follow-up scheduled (date, owner) | |
| Open decisions and next actions: each missing prerequisite, pending approval and open question, with owner, what it unblocks and status (OPEN, PENDING approval, DONE) | |

## How an agent runs it

1. **Accept or flag the handover.** Check the handover against billing and entitlement. Missing promises, contacts or success criteria go back to GTM as a gap; do not start contact until the gap is resolved or the CX owner accepts it.
2. **If prerequisites are missing.** If any of these is missing (an accepted handover with exact promise wording and claim IDs, success criteria, entitlement and billing status, consented usage signals, the contact policy, dependency owners), do not wait silently: draft the plan with labelled assumptions in their place, and list each missing prerequisite under "Open decisions and next actions" with the action, an owner and what it unblocks. A handover gap still goes back to GTM, and no customer contact starts until the gap is resolved or the CX owner accepts it. If no independent reviewer is available, record your own challenge notes and list independent review as a next action with an owner; self-review never closes an adoption gate. An assumption never stands in for an approval: a missing approval blocks use, not drafting, and nothing goes to the customer.
3. **Draft the plan.** Fill the header from the handover, choose depth, and set milestone days from the start date. Map every sale promise to the milestone that tests it.
4. **Schedule contacts.** Build the contact plan from approved macros and onboarding templates; reserve contact slots in the shared send record.
5. **Track evidence daily.** Update milestone status from consented usage data. Missing data is unknown, not failure. When a milestone is late by more than two days, propose a human contact.
6. **Run the promise review on day 21.** For any promise not met, tell the case owner and relationship owner, record what the customer was told, and route product gaps to Product. Never re-word a promise to fit.
7. **Close.** On day 28 to 30, ask the customer to confirm the outcome. Close at verified milestone or with a documented exception; record the health score and the next follow-up.

**What the agent may do alone.** Draft and maintain the plan, track milestones, schedule and send approved onboarding service messages under standing R5 authority within the contact policy, raise risk to the case owner, book follow-ups in the board.

Before it sends or saves any invite it follows the draft recipe [book-a-meeting](../../../recipes/book-a-meeting/RECIPE.md): a place or video link in every invite, the right people and time zones, and a read-back.

**What the agent may not do alone.** Accept a handover with missing promises; make new promises about features, dates or results; offer discounts, extended trials or credits (remedy decisions are in [REMEDY_DECISION_TABLE.md](REMEDY_DECISION_TABLE.md)); send commercial or expansion messages; change installation or integration work owned by another work-package owner; read usage data beyond the approved purpose; close a plan without customer confirmation or a documented exception. The case owner approves the plan for full-depth accounts; the CX owner approves the onboarding contact templates.

## Quality checklist

A first draft must pass every draft quality item. Adoption gates stay open until the output is adopted, and nothing is used or published while any gate is open. A field marked Unknown, with how and from whom the answer will be obtained, passes draft quality; an invented value never does.

### Draft quality (a first draft must pass these)

- [ ] Handover gaps (missing promises, contacts or success criteria) are recorded, with GTM named as owner of each.
- [ ] Every sale promise is mapped to a milestone and has a status, using the exact sale wording and claim ID.
- [ ] Value events are real work, not logins, and measurable in consented data.
- [ ] Contact plan respects the shared cap and holds; no commercial content.
- [ ] Each milestone has an owner and evidence; missing data marked unknown.
- [ ] Missing prerequisites, pending approvals and open questions are listed under "Open decisions and next actions", each with an owner.

### Adoption gates (before the output is used or published)

- [ ] Handover accepted in writing by CX, with gaps resolved or accepted by the CX owner, before any customer contact.
- [ ] Full-depth plan approved by the case owner; onboarding contact templates approved by the CX owner.
- [ ] While the plan runs: late milestones triggered a proportionate human contact.
- [ ] Before the plan closes: the customer confirmed the outcome, or a documented exception with a follow-up date and owner is recorded.
- [ ] Health score recorded at close and handed to the health score process.

## Worked example

*Fictional example. Fernhill Software Ltd and every figure below are invented for illustration. The account continues the GTM sales playbook handover example, so its dates run into early 2027.*

**Header.** Account FH-A-0912, Plus, 12 users. Handover from inside sales sent 19 December 2026 and accepted by the CX lead the same day (HO-2026-212). Case owner: support and onboarding adviser; relationship owner: CX lead; the case owner approved the full-depth plan on 20 December 2026. Users: 10 engineers, the office manager and the owner. Contacts: office manager (administrator and champion), owner (decision maker), senior engineer (possible blocker). Outcome in their words: "stop ringing round in the morning"; invoices out the same day. Promises: first job scheduled within days of start (FH-C-002, qualifier stated), offline app (FH-C-003), import from their spreadsheet (FH-C-004). Risks: senior engineer concerned about location tracking; two engineers on older phones with low storage. Start 6 January 2027. Depth: full (sales-assisted, over 10 staff).

**Milestones and actuals.**

| # | Milestone | Target | Evidence (source, as-of) | Owner | Status |
|---|---|---|---|---|---|
| 1 | Kickoff call | 7 Jan | Kickoff call held 7 Jan and day-3 call booked; day-3 call held 8 Jan; outcomes confirmed by the office manager (case log) | CX | Done 8 Jan |
| 2 | 840-row customer spreadsheet imported; job types set | 10 Jan | Import report, 9 Jan: 829 rows imported, 11 duplicates merged with the office manager's agreement (829 plus 11 is 840) | Customer with CX | Done 9 Jan |
| 3 | First real job scheduled and completed in the app | 13 Jan | Product analytics, 9 Jan: job completed by an engineer on mobile | Customer | Done 9 Jan (FH-C-002 kept) |
| 4 | All 10 engineers active on real jobs | 20 Jan | Product analytics, 20 Jan: 9 of 10 active (8 with offline working, 1 online only); the two older phones could not install the offline cache | Customer with CX | Late |
| 5 | Promise review | 27 Jan | FH-C-003 partly met: offline works on 8 of the 10 engineers' phones, not on the two older ones | CX | Exception |
| 6 | Outcome check | 4 Feb | Office manager, by email 4 Feb: morning calls "mostly gone"; product analytics, 4 Feb: invoices sent the same day for 8 of the 9 active engineers | CX | Exception closed |

**Promise gap handling.** On 21 January, one day after milestone 4 was missed, the specialist proposed a human contact and flagged that FH-C-003's stated limit (minimum storage) had been given in the sale, but the customer had not checked the two phones. The CX lead told the head of growth (claim wording stays as it is, since the limit was stated) and recorded what the customer was told: the KB article on storage requirements and an offer of a callback to help free space. No credit was offered; the customer did not ask for one. The senior engineer's tracking concern was answered with KB-052 (location shown only in working hours, configurable by the administrator), sent by a human adviser.

**Contact plan (extract).** Day 1 welcome (service), day 3 call, day 7 "invite your engineers" (M-04b), day 14 check-in, day 21 promise review call, day 28 outcome email. A planned day 10 Plus feature webinar invite was removed: it was marketing, and the account's growth contact had already sent one that week, so it would have broken the cap.

**Close.** 4 February: documented exception (two engineers without offline working: one uses the app online only, one is not yet active), health score 74 (green; see the health score example), follow-up 4 March by the adviser. The day-3 call counted towards the CX reach rate key result.

**Open decisions and next actions.**

| # | Action | Owner | What it unblocks | Status |
|---|---|---|---|---|
| 1 | Callback to help the two engineers free storage, or confirm online-only use | Support and onboarding adviser | Milestone 4; FH-C-003 fully met | OPEN, due 4 March |
| 2 | Follow-up review of offline use and outcome | Support and onboarding adviser | Next health score check | OPEN, due 4 March |

**Honest gap.** "Jobs completed on mobile" is measured from app events that only arrived after the 4.9 release; earlier cohorts cannot be compared on this milestone.

## Common mistakes

- **Logins as value.** A login proves nothing; a completed job does.
- **Losing the sale promises.** If CX does not see the exact wording, the customer discovers the gap first.
- **One plan for everyone.** A two-person firm needs a light touch; a 12-user rollout needs a plan and a call.
- **Onboarding that sells.** Expansion offers in week two damage trust and break the contact cap.
- **Silent close.** Plans that fade out at day 30 hide the accounts at risk. Close with evidence or an exception.
- **Owning someone else's work.** CX tracks the outcome; the owner of an import or integration does the work.
