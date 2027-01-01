# Ideal customer profile

## Quick version: one page, one hour

Write it from what exists: customers, won and lost deals, the owner's answers, reviews, search words. With no customers, date it and call each line a guess.

| Line | Fill in | Source or guess |
|---|---|---|
| Buyer | Who pays, and what kind of business or household | |
| Trigger | What happens that makes them look | |
| Problem, in their words | | |
| What they use now | Nothing included | |
| Why they bought, or would | | |
| Who they ask and trust before buying | | |
| Where they first hear of firms like us | | |
| Where to reach them | Channels, places, search words | |
| Turn away | Two reasons to say no | |
| Confirm or kill | The number of conversations or orders that decides, and by when | |
| First ten to approach | Ten companies or people by name, or for consumers the three places where buyers already are | |

It decides who is contacted, what the offer says and where it shows. Update it each week from real buyers and refusals. The full profile below is for later.

## Purpose

An ideal customer profile (ICP) describes the organisations or households that get the most value from what you sell and that are worth the most to you in return. It answers two questions with evidence: who should we spend sales and marketing effort on, and who should we politely turn away. Every other GTM template depends on it: personas describe people inside the ICP, positioning is written for the ICP, and campaigns target it.

A good ICP is narrow enough to change behaviour (which leads you chase, which ads you run, which features you build) and honest enough to include the customers you should not serve.

## When to use (and when not)

Use it when:

- you have at least a handful of paying customers or serious prospects and want the full profile;
- win rates, retention or payback differ sharply between customer types and nobody has written down why;
- you are about to choose a channel, a campaign audience or an outbound list;
- the business has moved upmarket or downmarket and the old profile no longer matches the deals you close.

Do not use it:

- in full before the first sales: use the quick version above;
- to describe the whole addressable market. That is a market sizing exercise; the ICP is the best-fit slice of it;
- to justify a decision already made. If the evidence points elsewhere, the evidence wins.

## Inputs and evidence

| Input | Where it usually lives | Minimum useful amount |
|---|---|---|
| Customer list with revenue, start date, plan, churn date | Billing system, CRM | All active and churned accounts |
| Deal history: won, lost, reasons, cycle length | CRM, sales notes | Last 12 months |
| Customer interviews | Interview notes in the approved private store | At least 8 across best and worst fit; 8 to 15 is usually enough for a first profile, more as segments multiply |
| Churn or cancellation reasons | Exit survey, support tickets | Every cancellation in the period |
| Usage or activation data | Product analytics | Activation and retention by segment |
| Cost to serve | Support volume, onboarding time, payment fees | Rough per-segment estimate |
| Public market data | Official statistics, trade bodies, reputable research | Dated and linked |

Mark every statement in the finished ICP as **evidence** (with a source reference) or **assumption** (with a plan to test it). An evidence ID whose entry in section 8 gives source and date satisfies "source and date" for any row that cites it. The playbook's research role must distinguish verified facts, hypotheses and assumptions; this template makes that visible on the page.

## Template

### 1. Summary

One paragraph: who the best-fit customer is, what problem makes them buy, and why they are worth more to us than other segments. Write it last.

Below it, rank the candidate segments you considered, including those you chose not to pursue:

| Rank | Segment | Why chosen or not | Fit (section 9 score) | Buying route | Economics (section 7) | Evidence IDs |
|---|---|---|---|---|---|---|

A segment whose economics or fit score rests on Unknown values is still ranked, but marked "provisional" with the missing data named (see section 9).

### 2. Firmographics (B2B) or demographics and context (B2C)

| Attribute | Best fit | Acceptable | Poor fit | Evidence or assumption | Source |
|---|---|---|---|---|---|
| Sector or customer type | | | | | |
| Size (staff, revenue, household) | | | | | |
| Geography and jurisdiction | | | | | |
| Operating model | | | | | |
| Current tools or alternatives | | | | | |
| Ownership or decision structure | | | | | |

Guidance: only include attributes you can observe before a sale (from a form, public record or first call). For B2C, describe situation and behaviour, not protected characteristics. Do not use age, gender, ethnicity, health or similar as targeting attributes unless the playbook's risk owner has approved a lawful, documented reason; sensitive and inferred targeting needs heightened review.

### 3. Trigger events

Events that make a best-fit prospect start looking now.

| Trigger | Why it creates urgency | How we can observe it lawfully | Evidence or assumption |
|---|---|---|---|

### 4. Pains and jobs to be done

| Job the customer is trying to get done | Pain with current approach | Cost of the pain (time, money, risk) | Evidence or assumption |
|---|---|---|---|

### 5. Buying process

- Who starts the search, who decides, who pays, who can block (detail goes in BUYER_PERSONAS.md).
- Typical cycle length, from first touch to paid.
- Channels where they look and the steps they take (trial, demo, reference call, procurement).
- What must be true for them to buy (budget, approval, integration, data migration).

Mark each point evidence or assumption, with its ID.

### 6. Disqualifiers (who not to sell to)

| Disqualifier | Why | What we do instead (refer, self-serve only, decline) | Evidence |
|---|---|---|---|

Include customers who would buy but churn, cost too much to serve, need something we do not do, or would require claims we cannot support.

### 7. Economic fit

| Measure | Best fit | Acceptable | Poor fit | Type (evidence, assumption or Unknown) | Source |
|---|---|---|---|---|---|
| Typical contract value per month or year | | | | | |
| Willingness to pay (stated and observed) | | | | | |
| Retention at 12 months | | | | | |
| Cost to acquire | | | | | |
| Cost to serve (onboarding, support) | | | | | |
| Payback period | | | | | |
| Expansion potential | | | | | |

Where a measure is not known, write Unknown with how and from whom it will be obtained. A figure calculated from other evidence (for example a retention rate from the starting customer count, joiners and leavers) is shown with its calculation and the IDs it uses.

### 8. Evidence table

| ID | Statement | Type (evidence or assumption) | Source and date | Sample size | Confidence (high, medium, low) | Test to raise confidence |
|---|---|---|---|---|---|---|

IDs and dates follow the README's shared conventions: this table is an extract of the business's single evidence register, so IDs are reused across documents, never renumbered; a source with no date of its own is recorded as "undated, received <date>".

### 9. Scoring rubric

Score each prospect from 0 to 3 on each criterion, multiply by the weight, and sum. State the maximum, which is the sum of the weights multiplied by 3, and check it before setting thresholds for "pursue", "self-serve only" and "do not pursue". Any single hard disqualifier overrides the score; a section 6 disqualifier never earns points in the rubric.

| Criterion | Weight | Basis for the weight (evidence or assumption ID) | 0 | 1 | 2 | 3 |
|---|---|---|---|---|---|---|

**When a criterion is Unknown** (common for cost to serve, willingness to pay or revenue in a new adoption): score only the known criteria; show the score against the maximum achievable with the Unknown criteria excluded (for example 18 of 24, with 6 points Unknown); compare it with the thresholds as a share of that maximum; and mark the score, and any segment ranked on it, "provisional" until the data arrives. Never treat Unknown as 0 or as full marks. List each Unknown as a data request in section 10.

### 10. Validation and refresh

- Owner, last reviewed date, next review date.
- What would make us change the ICP (for example, a segment's retention crossing a threshold).
- Open hypotheses and the experiment or interview that tests each.
- Open decisions and next actions: each missing input, data request and pending approval, with an owner and status (OPEN, PENDING approval, DONE).

## Using the profile in other work

The approved profile is the one source of fit. These rules apply to every skill and agent that uses it.

- **A gate, not background reading.** Sales, marketing and product work reads the approved profile before it starts. If the profile cannot be read, the skill says so and stops. It never goes on from memory or from a copy in a prompt.
- **Two files, not one.** Keep an external-safe file (products, personas, positioning, approved client names) apart from an internal-only file (objections, competitors, company figures, roadmap). Anything written for outside readers uses the first and never quotes the second.
- **A middle band.** Between "pursue" and "do not pursue" there is a band. Size limits can also differ by region. Where a prospect falls in the band, or near a limit, the skill says so and a person decides. It does not round up or down.
- **One profile per buyer type.** A product that sells to a different buyer gets its own profile. A test built for the first buyer is marked "not applicable" for the second, not stretched to fit.

## How an agent runs it

1. **Confirm the brief.** Check there is an authorised task, an accountable human owner and a defined question (for example "which customer segment should outbound target next quarter?"). If not, ask the Lead once and work on other ready tasks meanwhile.
2. **If prerequisites are missing.** If any of these is missing (customer and deal data, interviews, cost-to-serve figures or account-level data for the back-test), proceed with labelled assumptions in its place, and list each missing prerequisite under "Open decisions and next actions", just before the completed checklist. Without account data, the back-test becomes a next action naming the data needed and who will supply it. If no independent reviewer is available, record your own challenge notes and list independent review as a next action with an owner; self-review never closes the adoption gate. An assumption never stands in for an approval: a missing approval blocks use, not drafting.
3. **Pull internal data.** With read access granted for this task, export aggregate data from billing, CRM and analytics: revenue, retention, deal outcomes and cycle length by segment. Work with aggregates and account IDs, not personal contact details. Keep exports in the approved private workspace.
4. **Research public sources.** Use official statistics, trade bodies and reputable published research for market context. Record URL, publisher and access date for each figure. Never present a public figure without its source.
5. **Request human input.** Ask the owner or sales team for: access to interview notes or permission to schedule interviews, the top five best and worst customers in their view (and why), and any known cost-to-serve figures. Interviews with real people follow the playbook's data rules: lawful basis, minimal personal data, notes in the approved store.
6. **Draft.** Fill every section, marking each statement as evidence or assumption and logging it in the evidence table. Derive what the data supplied allows (for example an annual loss rate from the starting customer count, joiners and leavers), show the calculation, and cite the IDs it uses; write Unknown only for what cannot be derived.
7. **Score historic accounts.** Apply the draft rubric to past won, lost and churned accounts. If the rubric does not separate good outcomes from bad ones, revise the weights before going further. If no account-level data is available yet, record the back-test as not done and list it as a next action naming the data needed and who will supply it.
8. **Independent challenge.** Send the draft for Devil's Advocate review: is the sample biased towards happy customers, are disqualifiers missing, are assumptions dressed as facts?
9. **What the agent may do alone.** Research, analysis, drafting and non-sensitive internal record updates with no downstream effect are internal work (tier T0 in the playbook) and can run within approved access. An update that touches sensitive data, or that can trigger a message or any other external action, takes the highest applicable tier instead (sensitive processing is T3; see [AUTHORITY.md](../OPERATIONS/AUTHORITY.md)).
10. **What the agent may not do alone.** Adopting the ICP as the basis for targeting, budget or a new audience or jurisdiction is a strategy decision (T3): the accountable human owner decides. The agent may not build or buy contact lists, scrape personal data, or start outreach from this file.
11. **Store and version.** Save the approved ICP in the private workspace with version, date, owner and approval reference. Link the evidence table to restricted source records rather than copying customer data into it.

## Quality checklist

A first draft must pass every draft quality item. Adoption gates stay open until the output is adopted, and nothing is used or published while any gate is open. A field marked Unknown, with how and from whom the answer will be obtained, passes draft quality; an invented value never does.

### Draft quality (a first draft must pass these)

- [ ] Every section of the template is present; a section that does not apply says why. The output ends with this checklist, filled in: PASS, FAIL or UNKNOWN for each line.
- [ ] Every row or point in sections 2 to 7 is marked evidence, assumption or Unknown, and every evidence row has a source and date, either inline or through an evidence ID whose entry in section 8 gives both.
- [ ] The evidence table includes sample sizes, and no conclusion rests on fewer than five data points without being marked low confidence.
- [ ] At least three disqualifiers are listed, each with a reason and a next action.
- [ ] Economic fit includes cost to serve, not only revenue.
- [ ] Candidate segments are ranked with a reason, buying route, economics and evidence for each, including those not pursued.
- [ ] The rubric agrees with sections 1, 2 and 6: an attribute called acceptable does not score 0, a section 6 disqualifier earns no points, the section 1 ranking does not contradict the scores without a stated reason, and every weight cites the evidence or assumption ID it rests on.
- [ ] The stated rubric maximum equals the sum of the weights multiplied by 3; Unknown criteria are excluded from the achievable maximum, never scored as 0 or full marks, and scores or segments that rest on them are marked provisional.
- [ ] The rubric back-test is either done and recorded, or listed as a next action naming the data needed and who will supply it.
- [ ] Attributes are observable before a sale; no protected or sensitive characteristics are used without documented approval.
- [ ] No real customer names or personal data appear in the document; accounts are referenced by ID.
- [ ] Every ID cited (evidence, assumption, claim, interview) is defined in this output or in the source record it links to, and each source is described as exactly what it is, with its date.
- [ ] Evidence entries state only what their source says; anything inferred from a source is marked assumption and names the source it was inferred from.
- [ ] Missing prerequisites, pending approvals and open questions are listed under "Open decisions and next actions", each with an owner.

### Adoption gates (before the output is used or published)

- [ ] The rubric was back-tested on historic accounts and the result is recorded.
- [ ] Devil's Advocate findings are recorded and closed or accepted by the owner.
- [ ] Owner, approval reference and next review date are filled in.

## Worked example

*Fictional example. Fernhill and all figures, customers and sources below are invented for illustration. Evidence and assumption IDs come from Fernhill's single evidence register, so other templates' examples cite the same IDs.*

### 1. Summary

Fernhill's best-fit customer is a UK owner-managed heating and plumbing firm with 4 to 15 staff, at least one person doing office or admin work, and a mix of planned servicing and reactive call-outs (E1, E3). They start looking when the owner can no longer hold the schedule in their head; 9 of 22 interviewed firms started after hiring an office manager (E3). Firms of 4 to 15 staff are 41% of our customers (369 of 900 accounts) but 63% of monthly recurring revenue, with 88% 12-month retention against 71% for sole traders (E1).

Fit is the rubric score of each segment's typical profile with the trigger criterion excluded, because a trigger belongs to a prospect, not a segment (maximum 24).

| Rank | Segment | Why chosen or not | Fit | Buying route | Economics | Evidence IDs |
|---|---|---|---|---|---|---|
| 1 | Heating and plumbing, 4 to 15 staff, dedicated office help | Highest revenue share and retention | 24 of 24 | Self-serve trial; inside sales over 10 staff | £234 a month typical, 88% retention, payback about 1.8 months | E1, E2, E3, E4 |
| 2 | Heating and plumbing, 16 to 25 staff | Good retention; needs inside sales | 21 of 24 | Inside sales | £702 a month typical, 81% retention; cost to acquire Unknown. **Provisional** | E1, E2 |
| 3 | Electrical and general maintenance, 4 to 15 staff | Same workflow, smaller group | 19 of 21, planned work share Unknown. **Provisional**; ranked below 2 despite the higher share because its economics are mostly Unknown | Self-serve trial | 84% retention by trade; revenue and cost to acquire not split by trade: Unknown. **Provisional** | E1 |
| 4 | Heating and plumbing, 2 to 3 staff | Lower value; acceptable retention | 16 of 24 | Self-serve with nurture emails | £117 a month typical, 79% retention, payback about 2.6 months | E1, E4 |
| Not pursued | Sole traders with no admin help | Low value, high churn | Not scored: section 6 disqualifier | Self-serve only | £39 a month, 71% retention, payback about 4.6 months | E1, E4 |
| Not pursued | Over 25 staff with multi-depot dispatch | Needs routing we do not have | Not scored: section 6 disqualifier | Decline and refer | Not collected; ruled out by product fit | E2 |
| Not pursued | Construction projects lasting weeks | Product built for short visits | Not scored: section 6 disqualifier | Self-serve only | 52% retention | E1 |

### 2. Firmographics

| Attribute | Best fit | Acceptable | Poor fit | Type | Source |
|---|---|---|---|---|---|
| Sector | Heating, plumbing, gas | Electrical, general maintenance | Construction projects lasting weeks | Evidence | E1 (retention by trade) |
| Staff | 4 to 15 | 2 to 3, or 16 to 25 | Sole trader, or over 25 | Evidence | E1, E2 |
| Geography | UK | None | Outside UK | Evidence | E1 (all accounts billed in the UK) |
| Work mix | Over 30% planned servicing | Mostly reactive | Single long projects | Evidence | E3 |
| Office support | Dedicated admin or office manager | Part-time admin, often a family member | Nobody but the owner | Evidence | E3 |
| Current tool | Paper diary, whiteboard, spreadsheet | Generic calendar app | Large field-service platform with recent contract | Assumption | A1 |

### 3. Trigger events

| Trigger | Why it creates urgency | How we observe it | Type |
|---|---|---|---|
| Hires first office manager | New hire needs a system, not the owner's memory | They tell us on the sign-up form; job adverts are public | Evidence (E3: 9 of 22 interviews) |
| Grows past 5 engineers | Owner stops being able to dispatch from the van | Sign-up form staff count | Evidence (E3: 7 of 22) |
| Wins a landlord or housing maintenance contract | Volume of planned visits and proof-of-visit demands rise | Discovery call | Evidence (E3: 6 of 22) |
| Lost job sheet causes a payment dispute | Pain is fresh and costly | Discovery call only | Assumption (A2) |

### 4. Pains and jobs

| Job | Pain now | Cost | Type |
|---|---|---|---|
| Know where every engineer is today | Calls and messages all morning | Office managers estimate 1 to 2 hours a day | Evidence (E3, self-reported) |
| Prove a job was done | Paper sheets lost or illegible | Delayed payment, disputes | Evidence (E3, self-reported) |
| Get invoices out the same week | Re-typing job sheets into accounting software | Invoices sent 1 to 2 weeks late | Evidence (E3, self-reported) |
| Remember annual service dates | Spreadsheet nobody updates | Lost repeat work | Assumption (A3) |

### 5. Buying process

- The office manager starts the search and runs the free trial in most firms; the owner decides and pays. Evidence: E3, office manager led the search in 17 of 22 firms.
- A senior engineer can block if the mobile app feels slow. Evidence: E2, senior engineer named in 11 of 38 lost deals.
- Self-serve firms buy in 9 days median from trial start; firms over 10 staff that use inside sales take 24 days median and usually ask to see the mobile app working offline. Evidence: E2.
- Must be true to buy: price clear before the trial and the customer list imports. Evidence: E3.

### 6. Disqualifiers

| Disqualifier | Why | Instead | Evidence |
|---|---|---|---|
| Over 25 staff with multi-depot dispatch | Needs routing and asset features we do not have | Decline politely; refer to larger platforms | E2: 7 of 9 lost deals over 25 staff cited this |
| Project-based construction firms | Product built for short visits, not multi-week projects | Self-serve only, no sales time | E1: 12-month retention 52% |
| Sole trader with no admin help | Low value, high churn | Self-serve only, no paid acquisition | E1: £39 a month, 71% retention |
| Wants us to state their gas safety compliance is guaranteed | We store records; we do not certify compliance | Explain limits; do not make the claim | Claims register FH-C-009 (BLOCKED) |

### 7. Economic fit

| Measure | Best fit (4 to 15 staff) | Acceptable (2 to 3 staff) | Poor fit (sole trader) | Type | Source |
|---|---|---|---|---|---|
| Typical revenue | 6 users, £234 per month | 3 users, £117 | 1 user, £39 | Evidence | E1 |
| Willingness to pay | Unknown | Unknown | Unknown | Unknown: Finance lead to test through the pricing and packaging work | Open action 3 |
| Retention at 12 months | 88% | 79% | 71% | Evidence | E1 |
| Cost to acquire | £410 | £300 | £180 | Evidence | E4 |
| Cost to serve (onboarding staff time) | 2.5 hours | 1 hour | 0.3 hours | Evidence | E4 |
| Payback (cost to acquire divided by monthly revenue, before gross margin) | About 1.8 months | About 2.6 months | About 4.6 months | Evidence (calculated) | E1, E4 |
| Expansion potential | Unknown | Unknown | Unknown | Unknown: Head of Growth to extract user growth per account from billing | Open action 6 |

16 to 25 staff: £702 per month typical and 81% retention (E1); cost to acquire Unknown because inside-sales time is not costed (open action 2).

### 8. Evidence table (extract from the evidence register)

| ID | Statement | Type | Source and date | Sample | Confidence | Test |
|---|---|---|---|---|---|---|
| E1 | Firms of 4 to 15 staff are 369 of 900 accounts (41%) and 63% of MRR. Typical users and 12-month retention by size: 4 to 15, 6 users, 88%; 16 to 25, 18 users, 81%; 2 to 3, 3 users, 79%; sole trader, 1 user, 71%. Retention by trade: heating and plumbing 87%, electrical and maintenance 84% (96 accounts), construction projects 52%. All accounts are billed in the UK | Evidence | Billing and CRM segment export, 14 Oct 2026; retention for accounts that started Oct 2024 to Sep 2025 | 900 accounts | High | Refresh quarterly |
| E2 | 74 noted wins and 38 lost-deal notes. Median 9 days trial to paid self-serve, 24 days with inside sales; inside-sales prospects usually asked to see offline working. 7 of 9 lost deals over 25 staff cited routing; senior engineer named in 11 of 38 losses | Evidence | CRM deal export, Nov 2025 to Oct 2026, exported 3 Nov 2026 | 112 deals | Medium | Add loss interviews |
| E3 | Coded findings of 22 customer interviews, I-01 to I-22, as cited in this file (for example the search started after an office manager hire in 9 of 22) | Evidence | Interview evidence log, Sep to Oct 2026 | 22 interviews | Medium | Add trigger question to sign-up form |
| E4 | Cost to acquire by segment (marketing spend divided by new customers) and onboarding staff time | Evidence | Marketing spend report and support logs, Q3 2026 | 214 new customers | Medium | Repeat for Q4 |
| E5 | Firms scoring 22 or more had 90% 12-month retention against 68% for those under 12 | Evidence | Rubric back-test on E1 accounts, run 20 Oct 2026 | 412 scoreable accounts | Medium | Repeat after Q1 2027 |
| E13 | Alternatives named at sign-up: paper 46%, spreadsheet 21%, calendar app 17%, Platform A 9%, Platform B 5%, another office hire 2% | Evidence | Sign-up form "what do you use now?", Jul to Oct 2026 | 310 responses | Medium | Split by segment |
| A1 | Best-fit firms mostly use paper or spreadsheets before us | Assumption | Inferred from E13, which covers all sign-ups, not best-fit firms only | 310, not split | Low | Split E13 by segment |
| A2 | A recent disputed payment raises urgency | Assumption | Inferred from two anecdotes in E3 (I-04, I-16) | 2 | Low | Ask in next 10 interviews |
| A3 | Missed service reminders lose repeat revenue | Assumption | Founder's view, undated, received 10 Oct 2026 | None | Low | Ask in interviews; check use of reminders |
| A4 | A higher share of planned work predicts better retention | Assumption | Inferred from E3 (owners describe servicing as steady work); not tested against E1 | None | Low | Add work mix to sign-up form, then test against retention |

### 9. Scoring rubric

| Criterion | Weight | Basis | 0 | 1 | 2 | 3 |
|---|---|---|---|---|---|---|
| Staff count | 3 | E1 (retention by size) | 1, or over 25 | 2 to 3 | 16 to 25 | 4 to 15 |
| Trade | 2 | E1 (retention by trade) | Construction projects | Other trades | Electrical or general maintenance | Heating and plumbing |
| Office support | 2 | E3 | Nobody but the owner | Occasional help | Part-time admin, including a family member | Dedicated admin or office manager |
| Planned work share | 1 | A4 (low weight until tested) | Single long projects only | Under 10% | 10 to 30% | Over 30% |
| Trigger present | 2 | E3 | None | Vague | Expected within 3 months | Happened in last 3 months |

Maximum 30: the weights sum to 10, multiplied by 3. 22 or more (73% of the achievable maximum): sales follow-up for firms over 10 staff, priority onboarding for others. 12 to 21 (40% to 72%): self-serve with nurture emails. Under 12, or any hard disqualifier: self-serve only, no paid acquisition. Back-test: firms scoring 22 or more had 90% 12-month retention against 68% for those under 12 (E5).

Unknown criteria: a sign-up that leaves work mix blank is scored out of 27, with planned work share excluded. A score of 21 of 27 (78%) is above the 73% line, so it is routed as pursue, marked provisional, and work mix is asked on the first call.

### 10. Validation and refresh

Owner: Head of Growth (fictional). Approved by the founder as accountable owner, approval reference APR-2026-031, after Devil's Advocate findings were closed. Next review: February 2027, or sooner if the 16 to 25 segment's retention passes 85% for two quarters.

| # | Decision or action | Owner | What it unblocks | Status |
|---|---|---|---|---|
| 1 | Split sign-up answers (E13) by segment to test A1 | Head of Growth | Current tool row | OPEN |
| 2 | Cost inside-sales time per deal | Finance lead | Cost to acquire for 16 to 25 staff; rank 2 no longer provisional | OPEN |
| 3 | Willingness to pay by segment, through the pricing and packaging work | Finance lead | Section 7 willingness to pay | OPEN |
| 4 | Add work mix to the sign-up form, then test A4 against retention | Head of Growth | Planned work weight; rank 3 | OPEN |
| 5 | Ask about A2 and A3 in the next ten interviews | Head of Growth | Trigger and pain rows | OPEN |
| 6 | Extract user growth per account from billing | Head of Growth | Expansion potential | OPEN |

## Common mistakes

- **Describing the customers you have, not the ones you want.** Weight by retention and margin, not count.
- **Interviewing only happy customers.** Include churned and lost accounts or the ICP will flatter you.
- **No disqualifiers.** An ICP that excludes nobody does not guide decisions.
- **Revenue without cost to serve.** Big accounts that need constant support can be worse than mid-sized ones.
- **Unobservable attributes.** "Values innovation" cannot be checked before a sale; "has an office manager" can.
- **Assumptions presented as facts.** Unmarked guesses become folklore that later strategy relies on.
- **Treating the ICP as permission to target.** Using it to build audiences or lists still needs the playbook's data, channel and approval controls.
- **Never refreshing.** Set a review date and a trigger that reopens the decision.
