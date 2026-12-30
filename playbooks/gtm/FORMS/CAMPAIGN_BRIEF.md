# Campaign brief

## Purpose

A campaign brief defines one campaign before any money is spent or any message goes out: what it must achieve, for whom, with what offer and proof, through which channels, at what cost, with whose approval, and how success will be judged. It is the input to the GTM playbook's cross-channel campaign route (`ROUTES/campaign-launch.md`) and the record approvers sign. A good brief makes the campaign easy to say no to early, and easy to judge honestly afterwards.

For anything another person will read, follow the [copywriting recipe](../../../recipes/copywriting/RECIPE.md); your brand book wins where they differ.

## When to use (and when not)

Use it for:

- any new campaign with paid spend, new creative, a new audience or a new offer;
- a repeat of a past campaign where audience, offer, claims or budget changes;
- a joint campaign with a partner.

Do not use it for:

- a single routine post or a repeat send of an already approved template under standing authority (log it in the channel plan instead);
- testing whether a market exists at all. Run a research or experiment route first;
- anything where positioning, ICP or the offer is not yet agreed. Settle those in the [positioning and messaging](POSITIONING_AND_MESSAGING.md) and [ICP](IDEAL_CUSTOMER_PROFILE.md) templates.

## Inputs and evidence

| Input | Source | Check |
|---|---|---|
| Business goal | Approved goals and strategy | Campaign objective must trace to one goal |
| ICP segment and persona | ICP and persona templates | Named segment, not "SMEs" |
| Positioning and message house | Positioning template | Key message comes from it |
| Journey stage | [Customer journey map](CUSTOMER_JOURNEY_MAP.md) | Campaign targets a stage and its moment of truth |
| Insight | Interviews, support themes, search data, win/loss | Marked evidence or assumption |
| Claims | Private claims register | Each claim has an ID and status; only APPROVED or APPROVED_WITH_LIMITS are usable |
| Brand rules | [Brand book](BRAND_BOOK.md) | Voice, visual and accessibility rules |
| Baselines | RevOps scorecard | Definitions, denominators, date range |
| Unit economics and capacity | Finance, sales and CX | Can the business serve the demand it creates |
| Consent and suppression | GTM marketing consent records within the CX-owned contact policy | Eligible audience size per channel |

## Template

### 1. Summary

| Field | Guidance |
|---|---|
| Campaign name and ID | ID used in UTMs and CRM |
| Owner | Named human accountable for the campaign |
| Lead agent and route | Usually the Lead agent on the campaign launch route |
| One-line summary | Who, what offer, what outcome, by when |
| Status | Draft, in review, approved, live, closed |

### 2. Objective and success measures

State one objective tied to a business goal. Then measures, each with definition, baseline (with source and date), target and the date it will be read.

| Type | Measure | Definition | Baseline | Target | Read on |
|---|---|---|---|---|---|
| Lagging (primary) | | | | | |
| Lagging (secondary) | | | | | |
| Leading | | | | | |
| Leading | | | | | |
| Counter-metric | | | | Threshold that stops the campaign | |

Use one to three primary outcomes. Clicks, impressions, engagement, event attendance and raw lead counts are diagnostics, not success; primary outcomes are qualified opportunities, revenue or return on spend.

### 3. Audience

Segment, persona, journey stage, geography, inclusions and exclusions (existing customers, open complaints, competitors, suppressed contacts), and estimated eligible reach per channel after consent and suppression.

### 4. Insight

One sentence of customer truth that the campaign acts on, with its evidence and source. If it is an assumption, say so and say how the campaign will test it.

How much to say follows the persona card: facts and detail for a buyer who weighs it up, one plain point and an easy way to try for a buyer who decides quickly. It stays an assumption until a test has shown it.

### 5. Proposition and offer

The value promised, the call to action and any offer (trial, discount, service). Include offer terms, eligibility, end date, fulfilment cost and capacity limit. New prices, discounts, guarantees or terms go to a human decision.

Name the first small step (a trial, a short guide, one question answered) and count the choices the visitor sees at that point. Not deciding is what you compete with most.

### 6. Key message and proof

| Message element | Wording | Claims register ID | Status | Qualifier required | Expiry |
|---|---|---|---|---|---|

Each asset has one lead message. Any other claim supports it, with the reason it is needed.

### 7. Channels and mix

| Channel | Role (reach, convert, nurture) | Audience basis (consent, interest targeting, existing customer) | Budget | Frequency cap | Owner |
|---|---|---|---|---|---|

### 8. Creative requirements

Formats and sizes per channel, approved variants, when to swap them (*owner decides*; pause and ask when none is left), brand book version, accessibility (alt text, captions, contrast), real assets required (screenshots, customer stories with signed permission), landing page, tracking and disclosure needs.

### 9. Budget and approvals

| Item | Amount or scope | Risk tier | Approver | Approval reference |
|---|---|---|---|---|
| Total spend cap and daily cap | | T3 (new budget) | | |
| Highest cost per primary outcome, and the spend after which it is read | | T3 | | |
| Period acquisition budget drawn from (owner; remaining after this campaign) | | | | |
| New creative and landing page | | T2 | | |
| Each public claim | | per claims register | | |
| Offer or terms | | T3 | | |
| New audience or jurisdiction | | T3 | | |

A cap without an approved campaign is not permission, and an approved campaign without a cap is not permission to spend. Editing approved content after approval means re-approval.

### 10. Timeline

Milestones: brief approved, creative ready, claims approved, preflight, launch, mid-point review, end, review published.

### 11. Measurement and attribution plan

Campaign ID and UTM taxonomy, conversion events, CRM source field, attribution window and model, holdout or control if feasible, who reconciles to finance (RevOps, not the campaign author), dashboard location, refresh frequency, stopping rules.

### 12. Risks and compliance

| Risk | Control | Owner |
|---|---|---|
| Consent and lawful basis per channel | | |
| Suppression checked at queue and at send | | |
| Contact arbitration with CX contact policy | | |
| Claims and qualifiers | | |
| Capacity (sales, onboarding, support) | | |
| Spend exposure | | |
| Brand and accessibility | | |

### 12a. Paid search plan (only if paid search is a channel)

| Part | Write |
|---|---|
| Intent tiers | Group searches by what the person is ready to do: learn, compare, buy, fix. Start with buy; add the others only with their own cap |
| Ad groups | One tight theme per group, with its phrases and an ad that repeats them |
| Negative keywords | Searches to exclude, such as free, jobs, or a product you do not sell |
| Landing page per group | The page that answers that search; ad and page say the same thing |
| Budget ceiling | Daily and total, and the most you will pay per result. Reaching it pauses the group |

### 13. Post-campaign review

Results against each measure, with confidence; cost and CAC; counter-metrics; what was learned; decision (scale, iterate, stop, inconclusive); follow-up tasks with owners and deadlines; claims and assets to retire.

## How an agent runs it

1. **Collect sources.** Load the approved goal, ICP, persona, positioning, journey map, brand book and claims register. Pull baselines and definitions from RevOps.
2. **If prerequisites are missing.** If any of these is missing (the approved goal, ICP, persona, positioning, journey map, brand book or baselines), do not wait silently: proceed with labelled assumptions in its place, and list each missing prerequisite under "Open decisions and next actions", just before the completed checklist, with the action, an owner and what it unblocks. If no claims register or named claims approver exists yet, draft a starter claims register in the output with every claim PROPOSED, label any copy that uses those claims "draft: claims not yet approved", and list naming the claims approver as the first open decision; nothing built on them is used externally until the claims are approved (see POSITIONING_AND_MESSAGING.md). If no independent reviewer is available, record your own challenge notes and list independent review as a next action with an owner; self-review never closes the adoption gate. An assumption never stands in for an approval: a missing approval blocks use, not drafting.
3. **Request from humans.** Budget ceiling and who holds it, any offer the business is willing to make, capacity of sales, onboarding and support for the campaign period, customer stories with permission, and any dates to avoid.
4. **Draft the brief.** Fill every section. Mark the insight and any figure as evidence or assumption. Use only claims with APPROVED or APPROVED_WITH_LIMITS status; list any needed claim as PROPOSED with its evidence for the approver.
5. **Size the eligible audience.** Count contacts per channel after marketing consent and central suppression, and after the CX contact policy exclusions (open complaints, disputes, frequency caps). Report counts, not lists.
6. **Challenge it.** Ask the devil's advocate role to argue against the insight, offer and targets; record the response.
7. **What the agent may do alone (T0).** Research, drafting, modelling, audience counts, mock creative for internal review, dashboard set-up in draft.
8. **What the agent may not do.** Spend, launch, send, publish, change offers or prices, add audiences, upload contact lists to ad platforms, or approve its own brief. New creative and landing pages need exact approval (T2). New budget, new audience or jurisdiction, offers, pricing and regulated claims are T3: an authorised human decides, every time.
9. **Approvals.** Budget owner approves spend cap; campaign owner approves the brief; claims approver signs each claim; CX relationship owner confirms contact rules; risk or privacy owner reviews consent basis for any new channel or audience. Record each in the approval registry with the exact artefact version.
10. **Preflight and launch.** Follow the campaign launch route: verify links, tracking, opt-out, suppression and caps at commit; read back after launch.
11. **Store.** Keep the brief, approvals, manifests and review in the campaign record in the GTM workspace named in the business profile, linked by campaign ID.

## Quality checklist

A first draft must pass every draft quality item. Adoption gates stay open until the output is adopted, and nothing is used or published while any gate is open. A field marked Unknown, with how and from whom the answer will be obtained, passes draft quality; an invented value never does.

### Draft quality (a first draft must pass these)

- [ ] Every section of the template is present; a section that does not apply says why. The output ends with this checklist, filled in: PASS, FAIL or UNKNOWN for each line.
- [ ] Objective traces to one approved business goal.
- [ ] Every measure has a definition, baseline with source, target and read date.
- [ ] At least one counter-metric with a stop threshold.
- [ ] Audience names an ICP segment, persona and journey stage, with exclusions.
- [ ] Eligible reach per channel is counted after consent, suppression and contact policy rules.
- [ ] Insight is marked evidence or assumption with a source.
- [ ] Every claim has a register ID with its status shown, and is the register's whole sentence with its qualifier inside; anything using a claim not yet approved is labelled "draft: claims not yet approved".
- [ ] Each expired, blocked or corrected claim has a sweep of everything already in use, with an owner and a date.
- [ ] Each step falls on a day when its named owner works, and each review date falls after the last step it reviews.
- [ ] Offer terms, end date, fulfilment cost and capacity limit are stated.
- [ ] Spend has a total and daily cap, and a cost ceiling or "hold".
- [ ] Each asset has one lead message, and the swap point is set or marked "hold".
- [ ] Attribution plan names the reconciler, window and control.
- [ ] Every ID cited (evidence, assumption, claim, interview) is defined in this output or in the source record it links to, and each source is described as exactly what it is, with its date.
- [ ] Evidence entries state only what their source says; anything inferred from a source is marked assumption and names the source it was inferred from.
- [ ] Missing prerequisites, pending approvals and open questions are listed under "Open decisions and next actions", each with an owner.

### Adoption gates (before the output is used or published)

- [ ] Every claim is APPROVED or APPROVED_WITH_LIMITS for the campaign's surfaces.
- [ ] The spend cap is approved by the budget owner.
- [ ] Each approval has a named approver and registry reference.
- [ ] Post-campaign review date and owner are set before launch.

## Worked example

*Fictional. Fernhill and every figure below are invented for illustration.*

### 1. Summary

**Campaign:** "Off the paper diary by spring", ID FH-2027-Q1-PAPER. **Owner:** head of growth. **Route:** campaign launch, Lead agent coordinating. **Summary:** persuade heating and plumbing firms of 4 to 15 staff still on paper to start a trial between 1 February and 31 March 2027, using a free diary import service, and convert them to paid within 30 days. **Status:** in review.

### 2. Objective and success measures

Objective: add paying firms in the core segment ahead of the spring and summer installation season (business goal G2: 1,200 paying firms by end of 2027).

| Type | Measure | Definition | Baseline | Target | Read on |
|---|---|---|---|---|---|
| Lagging (primary) | Incremental paying firms | Segment firms paying within 30 days of trial start, deduplicated in CRM, minus the rate expected from the geographic holdout | 38 per month from all segment sources, Q4 2026 (RevOps scorecard) | 40 incremental over the campaign | 30 April 2027 |
| Lagging (secondary) | Campaign CAC and 90-day retention | Campaign spend plus import staff time / incremental paying firms; paying at day 90 / converted firms | CAC £410 best-fit segment, Q3 2026 (ICP v1.2); month 3 retention 94% (journey map v1.0) | CAC at most £330; retention at least 94% | 30 June 2027 |
| Leading | Trial starts in segment | Unique firms starting trial with campaign ID | 160 per month | 400 over 8 weeks | Weekly |
| Leading | Jobs imported by day 3 | Campaign trials with jobs imported (by our team or self-serve) by day 3 / campaign trials | Not measured (new) | 50% | Weekly |
| Counter-metric | Support load and complaints | Tickets per trial; complaints mentioning the campaign | 0.6 tickets per trial | Stop new spend if above 1.0 for a week or any complaint about misleading terms | Weekly |

### 3. Audience

Segment: UK heating and plumbing firms, 4 to 15 staff, with office help, still running the diary on paper or spreadsheets (ICP v1.2 best fit). Personas: owner-operator (decision maker); office manager (champion, runs the trial). Firms over 10 staff are routed to inside sales for a demo. Journey stage: problem aware and considering. Exclusions: current customers, firms with an open trial, contacts with an open complaint or billing dispute, anyone on central suppression. Eligible reach: about 60,000 in paid social interest targeting (platform estimate); 2,340 lapsed trialists with current marketing consent; 1,180 newsletter subscribers in segment.

### 4. Insight

Owners know paper is costing them, but they put off switching because they dread re-typing weeks of booked jobs during a busy period. *Evidence: 12 of 22 interviews cite setup time as the main reason for delay; the office manager persona says "if I can't import the customer list, it's a non-starter" (I-19); trial session data shows 41% of trials never enter a second job.*

### 5. Proposition and offer

Proposition: "Send us a photo of your diary. We'll put your next eight weeks of jobs into Fernhill." Offer: free import by Fernhill's onboarding team for firms starting a trial in the window; standard 14-day trial; normal pricing from £39 per user per month plus VAT. Limits: up to 8 weeks or 200 jobs per firm, 120 imports in total, ends 31 March 2027. Fulfilment cost: about 25 minutes of onboarding time per import (CX estimate), on top of the 2.5 hours typical best-fit onboarding (ICP v1.2). Capacity: two onboarding staff can handle 15 imports per working day. Trials beyond the cap use the self-serve spreadsheet import (FH-C-004). **Escalated:** the free import is a new offer, so it goes to the founder as a T3 decision.

### 6. Key message and proof

| Message element | Wording | Claims register ID | Status | Qualifier | Expiry |
|---|---|---|---|---|---|
| Headline | "Get the diary off the dashboard." | n/a (no claim) | n/a | none | n/a |
| Speed to start | "Most new customers schedule their first job within two days of signing up (median, 2026 sign-ups)." | FH-C-002 | APPROVED_WITH_LIMITS | "median, 2026 sign-ups" | **31 Mar 2027, the campaign's last day: re-verify before launch** |
| Price and terms | "Prices start at £39 per user per month, plus VAT. The plan is monthly with no setup fee, and you can cancel any time; the notice period is in our terms." | FH-C-001, FH-C-010 | APPROVED | "plus VAT"; "the notice period is in our terms" | On price or terms change |
| Import | "You can import your customer list from a spreadsheet in one of the listed formats." | FH-C-004 | APPROVED | "in one of the listed formats" | On release |
| Free import offer | Offer wording above | New entry FH-C-013 | PROPOSED, needs founder decision | Limits and end date inside the sentence | 31 Mar 2027 |
| Speed of payment | "Get paid faster." | FH-C-006 | PROPOSED, self-reported only | n/a | **Not usable; removed from creative** |
| Testimonial | Owner quote from I-07 | FH-C-008 | PROPOSED until written permission arrives (requested 5 Nov 2026) | Name only with consent | **Creative variant held until approved** |

### 7. Channels and mix

| Channel | Role | Audience basis | Budget | Frequency cap | Owner |
|---|---|---|---|---|---|
| Paid social | Reach and trial starts | Interest and job title targeting; no uploaded lists | £7,000 | 3 impressions per person per week | Paid media agent, head of growth approves |
| Paid search | Capture "plumber diary app" intent | Keyword targeting | £4,000 | n/a | Paid media agent |
| Email to lapsed trialists | Win-back | Current marketing consent only | £0 | 2 emails over 8 weeks; within 2 marketing emails per week overall | Lifecycle agent |
| Newsletter feature | Nurture | Subscribers | £0 | One feature | Head of growth |
| Merchant counter flyers (pilot, 5 branches) | Local reach | Partner agreement | £1,000 | n/a | Partnerships lead |

### 8. Creative requirements

Brand book v1.0. Paid social: 3 variants, square and vertical, real photo of a diary on a van dashboard (staff photo, no synthetic images), captions on all video. Swap at the mid-point review; after the third variant, pause and ask. Search: 2 responsive ads. Landing page: price in the words of FH-C-001, import terms and limits in plain words next to the offer, real screenshots on dummy data, one action ("Start trial and book your import"). Alt text on every image. Ink on Hi-vis or White on Fern only.

### 9. Budget and approvals

| Item | Amount or scope | Tier | Approver | Reference |
|---|---|---|---|---|
| Spend cap | £12,000 total, £300 per day, platform caps set | T3 | Founder (budget owner) | APR-2027-007 |
| Cost ceiling | £330 per paying firm, read weekly after £3,000 | T3 | Founder | APR-2027-007 |
| Free import offer and claim FH-C-013 | 120 imports, ends 31 Mar | T3 | Founder | APR-2027-008 |
| New creative and landing page | Exact versions and hashes | T2 | Head of growth | APR-2027-009 |
| Claims FH-C-001, 002, 004, 010 | As worded | Claims register | Named approver per entry | In register |
| Win-back email | 2 sends, exact copy | T2 | Head of growth; CX lead confirms contact rules | APR-2027-010 |

### 10. Timeline

Brief approved 20 December 2026; creative and claims ready 15 January 2027; preflight 27 January; launch 1 February; mid-point review 1 March; offer ends 31 March; primary read 30 April; retention read 30 June; review published 7 July.

### 11. Measurement and attribution plan

UTM campaign `fh-2027-q1-paper`, source and medium per channel. Conversion events: trial start, import requested, import completed, paid conversion (first-party, deduplicated in CRM). Attribution: 30-day click window, last non-direct touch for reporting, with a geographic holdout (no paid spend in two comparable regions) to estimate incremental conversions. RevOps reconciles to Finance billing records. Dashboard in the GTM workspace, refreshed daily. Stop rules: counter-metric breach, import backlog over 3 working days, or spend pacing above cap.

### 12. Risks and compliance

| Risk | Control | Owner |
|---|---|---|
| Emailing lapsed trialists without consent | Send only to current marketing consent; suppression checked at queue and at send | Head of growth |
| Collision with service or billing contact | CX relationship owner's contact policy applied: open complaints and disputes excluded; overall weekly cap | CX lead |
| Unsupported or expiring claims | FH-C-006 and FH-C-008 excluded until approved; FH-C-002 re-verified before launch and swept from all surfaces if it lapses | Claims approver |
| Import demand exceeds capacity | 120 cap, waitlist message when full, daily backlog check | CX lead |
| Imported data accuracy | Customer reviews imported jobs before use; photos deleted after 30 days per retention rule | CX lead |
| Spend overrun | Native platform caps plus daily ledger check | Paid media agent, founder |

### 13. Post-campaign review

Owner: head of growth, with RevOps. Due 7 July 2027. Will report each measure against target with holdout-based estimate and confidence, CAC and payback against the £39 per user price, counter-metrics, import cost actuals, and the decision on whether import becomes a standard onboarding service (a T3 decision for the founder).

## Common mistakes

- **Vanity objectives.** "Raise awareness" with impressions as the target. Tie it to a business outcome.
- **No baseline.** Without one, any result looks like success. If the baseline is unknown, say so and plan to label the result inconclusive.
- **Using claims that are not yet approved.** A PROPOSED claim in live creative breaches the claims control, however true it feels.
- **Forgetting capacity.** An offer that floods onboarding or support damages the customers it just won.
- **Treating opt-in as a formality.** Emailing everyone who ever trialled, or uploading lists to ad platforms without a lawful basis.
- **Ignoring the contact policy.** Marketing emails landing on customers with open complaints. Check with the CX relationship owner.
- **Self-graded results.** The campaign author reporting platform-attributed conversions as proof. RevOps reconciles, and a holdout beats a guess.
- **No review.** Closing the campaign without a written decision, so the same mistakes repeat next quarter.
