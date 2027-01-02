# Customer journey map

## Quick version: one page, one hour

Start where the buyer first hears of us, long before the website. Walk the real way to payment and after, on the real site, phone and inbox. With no customers, that walk and what buyers say are the evidence.

| Stage | Where they are, who they hear it from | What they do | What they feel | What they ask | What we answer | Answer: satisfying, weak, none | What validates it | Loss | Leak |
|---|---|---|---|---|---|---|---|---|---|
| Life before us | | | | | | | | | |
| First hears of us | | | | | | | | | |
| Checks us out (friends, reviews, profiles, our site) | | | | | | | | | |
| Decides | | | | | | | | | |
| Buys | | | | | | | | | |
| Uses | | | | | | | | | |
| Comes back | | | | | | | | | |
| Recommends | | | | | | | | | |

**What we answer** is the words the buyer gets today, as we say them: they ask "How long does delivery take?", we answer "It depends." Write them for every satisfying or weak answer. Leave it empty where there is none.

**What validates it:**

- Reciprocity: something useful given first.
- Commitment and consistency: a small first step they have already taken.
- Social proof: customers like them who bought.
- Authority: an expert or body that knows.
- Liking: someone they like and who is like them.
- Scarcity: a limit on time or places.
- Unity: a group they belong to, and we do too.

**Loss** is money lost or a doubt left standing. **Leak** marks the biggest: repair it before sending more people through. Update the map each week from real buyers and refusals. The full map below is for later.

## Purpose

A customer journey map shows, stage by stage, what a customer is trying to get done, what they do, where they meet the business, how they feel, where things go wrong and who in the business owns each moment. Its job is to find the few points where friction loses customers or money, and to make sure each one has an owner and a measure. It also makes ownership explicit across functions, which the playbooks require: GTM owns acquisition and the commercial relationship, CX owns post-sale outcomes and support, Product owns the product experience, Finance owns billing and payment.

## When to use (and when not)

Use it when:

- conversion, activation or retention is below target and nobody can say where customers drop out;
- several functions or agents contact the same customers and you need clear ownership and contact rules;
- you are planning onboarding, lifecycle messaging or a campaign and need to know the real stage the audience is in;
- you are preparing a handover between GTM and CX (see the playbook's cross-functional handover template).

Do not use it when:

- in full before you have customer evidence: use the quick version above;
- you need a detailed screen-level flow for one feature. That is a Product user flow, not a journey map;
- the question is "who is the customer". Use the [ICP](IDEAL_CUSTOMER_PROFILE.md) and [personas](BUYER_PERSONAS.md) first.

## Inputs and evidence

| Source | What it gives you | Handling |
|---|---|---|
| Customer interviews (won, lost, churned) | Goals, emotions, triggers, the words customers use | Consent recorded; quotes anonymised in the map |
| Support tickets and complaints | Failure points, effort, recurring defects | Read through CX's case system; use counts and themes, not copies of records |
| Product analytics | Activation, feature adoption, drop-off by step | Consented, approved tracking only; state denominators and date range |
| Session data and recordings | Where people hesitate or give up | Only where consent and disclosure are in place; never personal data in the map |
| CRM and billing data | Conversion, renewal, failed payments, churn reasons | Aggregates from RevOps and Finance, with definitions |
| Sales call notes and win/loss | Objections, decision criteria, buying group | Summarised themes |
| Surveys and reviews | Satisfaction and effort by stage | Note response rate and selection bias |
| Staff walk-throughs | The journey as actually experienced (sign up, buy, cancel yourself) | Record date and version tested |

Every statement in the map is marked **[E]** evidence (with source reference and date) or **[A]** assumption. Emotions are only ever [E] if a customer said or showed them; otherwise they are [A] and become research questions.

## Template

### Header

| Field | Guidance |
|---|---|
| Persona and segment | One map per primary persona and segment; note who else is in the buying group |
| Scenario | The specific situation, for example "switching from paper in a busy season" |
| Scope | Stages covered and any excluded |
| Evidence base | Number and type of sources, date range |
| Map owner | Named human; usually the CX lead with the GTM lead as co-owner |
| Version and date | |
| Contact policy reference | Link to the CX-owned shared contact policy this map relies on |

### Stages

Use these stages and rename only if the business model needs it. The quick version's stages group them: life before us and first hears of us (1, 2), checks us out (3, 4), decides and buys (4, 5), uses (6 to 9), comes back (10, 12, 13), recommends (11). Support runs alongside every post-sale stage; record it separately so it is not hidden.

1. Unaware
2. Problem aware
3. Considering
4. Evaluating (trial, demo or quote)
5. Purchase
6. Onboarding
7. First value
8. Adoption and habit
9. Support (cross-cutting)
10. Renewal and expansion
11. Advocate
12. Churn
13. Win-back

### Per stage block

| Field | Guidance |
|---|---|
| Customer goal and job | What they are trying to get done, in their words |
| Trigger to enter | The event that moves them into this stage |
| Actions | What the customer actually does |
| Touchpoints and channels | Every place they meet the business or a third party (search, review sites, peers, email, app, phone) |
| Thoughts and emotions | Quotes or observed behaviour, marked [E] or [A] |
| Where they are and who they hear it from | Before the website too: friend, colleague, article, advert, social media, review, AI assistant |
| Questions they ask | Each with its answer: satisfying, weak or none |
| What validates it | The proof from the quick version's list, or none |
| Friction and failure points | Where effort is high, expectations are missed or people leave |
| Moment of truth | The single interaction that most decides whether they move on |
| Way to a fix | How the customer reaches a return, a refund, a complaint or a person, and in how many steps, counted in a test |
| Owning function | One accountable function (GTM, CX, Product, Finance); others listed as contributors |
| Metrics | One primary measure with definition, current value, target; one counter-metric |
| Improvement opportunities | Ranked ideas from the function's backlog, each with expected effect and status, owner only once marked do (common §10) |
| Contacts at this stage | Message types (marketing or service), sender function, consent basis, frequency cap |

### Ownership and contact rules

| Rule | Default |
|---|---|
| Contact policy owner | CX owns the shared contact policy by default, through the designated relationship owner, unless the business profile names someone else |
| Marketing consent | GTM owns marketing consent, preferences and suppression within that policy |
| Service and essential notices | Purpose-specific; never carry promotion; not blocked by a marketing opt-out |
| Conflicts | An open complaint or billing dispute holds discretionary reminders and marketing. The business's own written rule may name complaints that do not hold a reminder, never a billing dispute; marketing is always held. A new offer or quote waits for the relationship owner's yes. A notice that safety, the contract or the law requires is not held and goes under its qualified owner's authority. The hold lasts until the matter is resolved; the relationship owner decides when departments disagree about a customer, with a named deputy and deadline; the owner's one message goes first (step 7 of the recipe `one-job-several-departments` (`RECIPES/one-job-several-departments/RECIPE.md`)) |
| Frequency | One cap across all functions, checked against the central suppression and send record |

### Opportunity backlog

| Rank | Stage | Problem [E/A] | Change | Expected effect | Owner, only once marked do | Measure | Status |
|---|---|---|---|---|---|---|---|

## How an agent runs it

1. **Gather sources.** Pull approved personas and ICP. Request access to anonymised interview notes, support case themes from CX, funnel and retention aggregates from RevOps, and billing aggregates from Finance. Use only approved, consented data; no raw personal data enters the map.
2. **If prerequisites are missing.** If any of these is missing (the approved personas, ICP, interview notes or funnel data), proceed with labelled assumptions in its place, and list each missing prerequisite under "Open decisions and next actions", just before the completed checklist. An assumption never stands in for an approval: a missing approval blocks use, not drafting.
3. **Ask humans for what data cannot show.** Request three to five recent customer conversations per key stage (won, onboarded, churned), the current onboarding sequence, the cancellation flow, and who currently sends what to customers.
4. **Walk the journey.** In a sandbox or test account, sign up, onboard, raise a support request and cancel. Record date, version and every message received.
5. **Draft the map.** Fill each stage block. Mark every cell [E] or [A]. Where emotions are [A], add a research question to the backlog. Then, with an approved script and consent route, show the draft to a few customers of this persona and record what they change.
6. **Quantify.** Add stage conversion with denominators and date range from RevOps definitions. Flag any metric with unknown baseline as inconclusive rather than guessing.
7. **Assign owners.** Propose one accountable function per stage and per moment of truth; flag any stage with two claimants or none.
8. **What the agent may do alone (T0).** Analysis, drafting, walk-throughs in test accounts, non-sensitive internal record updates with no downstream effect, and backlog proposals. An update that touches sensitive data, or that can trigger a message or any other external action, takes the highest applicable tier instead (sensitive processing is T3; see [AUTHORITY.md](../OPERATIONS/AUTHORITY.md)).
9. **What the agent may not do.** Contact customers for research without an approved script and consent route, change onboarding, lifecycle or cancellation flows, alter contact rules, or read individual case records beyond its granted access. New customer-facing messages or flow changes are T2 and need exact approval; anything affecting pricing, terms or retention offers is T3.
10. **Review and approve.** The CX lead and GTM lead review jointly; Product and Finance confirm their stages. The relationship owner confirms the contact rules match the live policy. The map owner signs off.
11. **Store and maintain.** Save in the shared workspace named in the business profile with version and evidence log. Link from the CX and GTM records. Review quarterly, and immediately after a pricing, onboarding or product change, or when a stage metric moves outside its expected range.

## Quality checklist

A first draft must pass every draft quality item. Adoption gates stay open until the output is adopted, and nothing is used or published while any gate is open. A field marked Unknown, with how and from whom the answer will be obtained, passes draft quality; an invented value never does.

### Draft quality (a first draft must pass these)

- [ ] Every section of the template is present; a section that does not apply says why. The output ends with this checklist, filled in: PASS, FAIL or UNKNOWN for each line.
- [ ] One persona and scenario per map; buying group noted.
- [ ] All 13 stages addressed, or exclusions justified.
- [ ] Every cell is marked [E] with a dated source or [A].
- [ ] Every stage after purchase gives the steps to a fix, and the map says which customers checked the draft, or "none yet".
- [ ] Every stage has exactly one accountable owning function.
- [ ] Each stage metric has a definition, denominator, baseline and target; unknowns are labelled.
- [ ] Each stage has a counter-metric (for example complaints, refunds, unsubscribes).
- [ ] Contact rules cite the CX-owned contact policy and separate marketing from service messages.
- [ ] No personal data, real customer names or raw ticket text in the map.
- [ ] Opportunity items are in the function's one backlog, ranked and measured; owner only once marked do.
- [ ] Every ID cited (evidence, assumption, claim, interview) is defined in this output or in the source record it links to, and each source is described as exactly what it is, with its date.
- [ ] Evidence entries state only what their source says; anything inferred from a source is marked assumption and names the source it was inferred from.
- [ ] Missing prerequisites, pending approvals and open questions are listed under "Open decisions and next actions", each with an owner.

### Adoption gates (before the output is used or published)

- [ ] At least 60 per cent of friction points are [E].
- [ ] A review date and trigger events are set.

## Worked example

*Fictional. Fernhill and every figure below are invented for illustration.*

**Header.** Persona: owner-operator (decision maker) of a UK heating and plumbing firm, 4 to 15 staff, with the office manager as champion who runs the trial and the senior engineer as potential blocker (buyer personas, ICP v1.2). Scenario: moving off a paper diary and spreadsheet. Evidence base: 22 customer interviews (I-01 to I-22), 410 support cases (themes only), funnel data January to September 2026, 12 churn exit calls, staff walk-through on release 4.8. Map owner: CX lead, co-owner head of growth. Version 1.0, November 2026.

| Stage | Goal and job | Touchpoints | Thoughts and emotions | Friction | Moment of truth | Owner | Metric (current to target) | Top opportunity |
|---|---|---|---|---|---|---|---|---|
| Unaware | Get through the week | Trade forums, merchant counters, peers | "Paper works, mostly" [E: 13 of 22 interviews] | No reason to look | None yet | GTM | Branded search volume (tracked, no target) | Merchant counter partnership test |
| Problem aware | Stop losing jobs and evenings | Search "job diary for plumbers", peer advice | Embarrassment after a missed job [E: 9 interviews] | Assumes software is for big firms [E] | Seeing a firm their size using it | GTM | Visits from ICP searches, 2,100 to 2,800 per month | Peer stories from firms of 3 to 9 |
| Considering | Find something simple enough | Website, pricing page, review sites | Fear of wasted setup time [E: 12 interviews] | Price per user unclear with VAT [E: 31 tickets] | Pricing page | GTM | Pricing page to trial start, 9% to 12% | Show worked monthly price for 4 users, with VAT |
| Evaluating | Office manager: prove it works for our jobs | 14-day trial, demo for 10+ staff | Hope, then overwhelm on day 1 [E: session data] | Blank diary on first login; senior engineer field test stalls days 3 to 7 [E: personas, loss notes] | Entering the first real job | Product | Trial to paid, 22% to 27% | Import from photo or spreadsheet |
| Purchase | Pay without hassle | In-app checkout, invoice for larger firms | Wants no surprises [A] | Card required for team adds [E: 18 tickets] | First invoice matches the quote | Finance | Checkout completion, 81% to 88% | Clear invoice preview |
| Onboarding | Get the team using it | Onboarding emails, in-app checklist, setup call (10+ staff) | "My lads won't use it" [E: loss notes, interviews] | Engineers not invited in week 1 [E: analytics] | First engineer opens a job on their phone | CX | Firms with 2+ engineers active by day 7, 48% to 60% | "Invite your engineers" step before day 3 |
| First value | A week with nothing lost | App, invoice sent | Relief [E: 7 interviews] | Invoice template setup is fiddly [E: 42 tickets] | First invoice sent from a finished job | Product | First invoice within 14 days, 39% to 50% | Pre-filled invoice template |
| Adoption | Run the whole day from it | App daily, reminder texts to their customers | Confidence [A] | Texts to their customers fail on old numbers [E] | Customer turns up to a confirmed slot | CX | Weekly active firms, 71% to 76% | Number validation at job entry |
| Support | Get unstuck fast | In-app chat, email, phone callback | Frustration when waiting on a job site [E: CSAT comments] | Callback windows clash with site work [E] | First contact resolves it | CX | First contact resolution, 68% to 75%; counter: reopen rate | Callback time slots chosen by customer |
| Renewal and expansion | Keep paying if it earns its keep; add engineers | Monthly invoice (no contract), seat additions, upgrade offers | "Is this worth £39 a head?" [E: 6 churn calls] | Seat upgrade email arrives during an open complaint [E: 3 cases] | Month 3 invoice | GTM (offer); CX (health evidence) | Month 3 logo retention, best-fit segment, 94% to 96% | Hold commercial offers while a case is open |
| Advocate | Help a mate in the trade | Referral link, review sites | Pride in a tidy business [E: 5 interviews] | Never asked at the right time [A] | Asked right after a good week | GTM | Referrals per 100 active firms per quarter, 2.1 to 3.5 | Ask after first value milestone, with consent |
| Churn | Cut costs or go back to paper | Cancel in settings, exit call offer | Guilt about wasted setup [E: 4 exit calls] | Cancel button hard to find [E: walk-through] | Respectful, easy cancellation | CX (process); Finance (final bill) | Monthly logo churn, all segments, 2.4% (counter: complaints about cancellation, target zero) | Two-click cancel with optional reason |
| Win-back | Try again when ready | Email (only with marketing consent), seasonal reminder | Open if pain returns in busy season [A] | Account data deleted 30 days after cancelling; few export first [E: 5 exit calls] | Their old jobs are still there | GTM | Reactivation of lapsed firms within 6 months, 4% to 7% | Prompt export at cancel; consider 90-day retention (privacy owner to review) |

**Steps to a fix** (staff walk-through, release 4.8). After purchase, a person is two steps away: help button, then chat or callback. Cancelling takes four. Customers who checked the draft: none yet; CX lead to arrange.

**Contact rules applied.** CX lead is the relationship owner and owns the shared contact policy; head of growth owns marketing consent and suppression within it. Cap: no more than two marketing emails per firm per week across all senders; service emails are separate and promotion free. Any open complaint or billing dispute holds renewal offers, win-back and chasing until the relationship owner clears it (the renewal row's friction came from breaking this). Win-back email goes only to lapsed firms whose marketing consent is current; the rest receive nothing.

**Opportunity backlog (the top three, which the owner has marked do).**

| Rank | Stage | Change | Expected effect | Owner, once marked do | Measure |
|---|---|---|---|---|---|
| 1 | Evaluating | Import from photo or spreadsheet | Trial to paid +3 points | Product lead | Trial to paid by cohort |
| 2 | Onboarding | Engineer invite step before day 3 | Day 7 multi-engineer activation +8 points | CX lead | Firms with 2+ active engineers by day 7 |
| 3 | Renewal | Hold offers during open cases | Fewer renewal complaints | CX lead (owns the rule) | Complaints at renewal, retention month 3 |

Next review: February 2027, or after the import feature ships.

## Common mistakes

- **Mapping the funnel, not the customer.** Stages named after internal teams ("MQL", "SQL") instead of what the customer is doing.
- **Invented emotions.** Smiley and sad faces drawn from team guesses. Mark them [A] and go and ask.
- **Stopping at purchase.** Most revenue is lost after signup, in onboarding, support and renewal.
- **Shared ownership.** "GTM and CX" owning a stage means nobody does. Pick one accountable function.
- **Hiding support.** Treating support as a stage customers pass through once, instead of a thread that runs through every post-sale stage.
- **Ignoring contact collisions.** Marketing, success and finance each emailing the same unhappy customer in one week. Use the shared contact policy.
- **Personal data in the map.** Pasting ticket text or names into a document many people can read.
- **A poster, not a tool.** A map that is never updated after the workshop. Tie it to metrics and a review date.
