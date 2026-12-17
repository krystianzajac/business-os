# Sales playbook

## Purpose

A sales playbook is how the business sells when a person (or an agent supporting one) is in the conversation: who is worth sales time, how deals move through stages, what must be true to move from one stage to the next, how deals are forecast, and how a won customer is handed to the customer experience (CX) team without losing what was promised. It makes selling repeatable and honest, so forecasts mean something and customers get what they were told.

It sits on top of the ICP, personas, positioning and battlecards. It does not replace sales judgement; it gives it a shared frame.

## When to use (and when not)

Use it when:

- a business has any assisted sales motion (inside sales, field sales, founder-led selling, partner-assisted deals);
- forecasts are routinely wrong, or deals stall at the same stage;
- a new salesperson or sales-support agent starts;
- onboarding complains that sales promised things the product or team cannot deliver.

Do not use it:

- for purely self-serve customers who never speak to sales. Use the journey map and lifecycle routes instead;
- as a script to read at prospects. It is a framework for judgement;
- to authorise anything. Prices, discounts, terms and contracts remain human decisions under the playbook.

## Inputs and evidence

| Input | Source |
|---|---|
| ICP, scoring rubric and disqualifiers | IDEAL_CUSTOMER_PROFILE.md |
| Buying group and personas | BUYER_PERSONAS.md |
| Positioning, pitches, approved claims | POSITIONING_AND_MESSAGING.md and the claims register |
| Objections and battlecards | OBJECTION_HANDLING_AND_BATTLECARDS.md |
| Discovery guide and demo script | DISCOVERY_AND_DEMO.md |
| Price list and discount policy | PRICING_AND_PACKAGING.md (approved version) |
| Historic deal data: stage dates, outcomes, cycle times | CRM |
| Onboarding requirements | CX lead, CX playbook handover requirements |

## Template

### 1. Scope and motion

Which segments get sales time (in the ICP's ranked order), which stay self-serve, and the entry route (inbound demo request, trial with assist, partner referral, approved outbound). Name the commercial owner and the finite acquisition budget for the period (set through Finance) that campaigns, events and outbound for these segments draw from.

### 2. Qualification framework

| Criterion | Question it answers | Evidence that it is met | Disqualifies when |
|---|---|---|---|
| Fit | Does the account match the ICP? | ICP score and attributes | Hard disqualifier present |
| Pain | Is there a problem we solve, in their words? | Pain stated by a buying-group member | No pain, only curiosity |
| People | Do we know the decision maker, champion and likely blocker? | Named roles (in CRM, not in this file) | Nobody with authority will engage |
| Timing | Is there a trigger or a date? | Trigger event or stated deadline | "Maybe next year" with no trigger |
| Process | Do we know the steps to a yes? | Trial plan, who signs, how they pay | Steps require something we do not do |
| Commercial fit | Can they buy at our approved prices and terms? | Plan and user count discussed | Need terms outside policy |

Record each criterion as met, partly met or unknown. Unknowns are tasks, not guesses. Every opportunity has one named owner in the CRM, which is the authoritative pipeline; deals tracked only elsewhere are not forecast. Every closed deal records a win or loss reason from the agreed list.

### 3. Stages with entry and exit criteria

| Stage | Entry criteria | Exit criteria (evidence needed to move on) | Typical duration | Owner | Exit to lost when |
|---|---|---|---|---|---|

Exit criteria must be things the buyer did or said, not things the seller did. "Sent proposal" is an activity; "owner confirmed plan and start date" is evidence.

### 4. Forecast categories

| Category | Definition | Evidence required |
|---|---|---|
| Commit | Will close this period unless something unusual happens | All qualification criteria met; buyer has confirmed date and plan |
| Best case | Could close this period if open items resolve | Most criteria met; named open items with owners |
| Pipeline | Real opportunity, not this period or too many unknowns | Fit and pain met |
| Omitted | Not counted | Disqualified, stalled past threshold, or no evidence |

Forecast with numbers of deals and MRR, not only totals. Report forecast against outcome every period so the categories stay honest.

**Weekly deal watch.** Each week compare every open deal with these limits and report only what fired. If nothing fired, say so in one line. A missing date is reported as unknown, never as fine. The owner confirms or changes each limit first; all are our starting point, not measured.

| Signal | Suggested limit |
|---|---|
| Too long in the stage | More than 2 times the usual days for that stage, from your own closed deals |
| No buyer contact | More than 14 days since the buyer last wrote or spoke |
| No next step | No dated next step, or its date has passed |
| Close date moved | 2 times or more |
| One contact only | Fewer than 2 named people at the buyer |

A deal that fires is a question for its owner, not a verdict. "Stalled" in the table above means that the first signal fired and the deal's owner has no dated next step. Run `deal_watch` in [ROUTE_ADDITIONS.md](../OPERATIONS/ROUTE_ADDITIONS.md).

### 5. Activities and assets per stage

What the seller does and which approved assets (only APPROVED or APPROVED_WITH_LIMITS claims) are used at each stage.

### 6. Pricing, discounts and contracts in deals

Sellers quote the approved price list only. Discounts follow the approved discount policy and its named approvers. Non-standard terms go to the human owner and, where needed, legal review.

### 7. Handover to customer experience

| Field | Content |
|---|---|
| Account ID and plan | |
| Buying group roles and who the champion is | |
| Pains and outcomes the customer expects, in their words | |
| What was promised (exact wording) and the claim IDs used | |
| Commercial terms and any approved discount with approval reference | |
| Onboarding needs: data import, number of engineers, integrations | |
| Risks: blocker concerns, open objections | |
| Requested start date | |
| Capacity (and stock, where relevant) confirmed for promised dates and quantities: by whom, reference | |
| Post-delivery evaluation: who requests it, when, and who acts on the result | |

Send it through the cross-functional handover envelope ([CROSS_FUNCTIONAL_HANDOVER.md](CROSS_FUNCTIONAL_HANDOVER.md)). The deal is not complete until CX acknowledges.

### 8. Measures

Stage conversion rates, cycle time by stage, win rate by segment and source, win and loss reasons, forecast accuracy, discount rate, gross margin by segment (from Finance), acquisition spend against qualified opportunities and won revenue by source (not leads or event attendance), early churn of sales-assisted accounts (a counter-metric for over-selling).

## How an agent runs it

1. **Confirm brief and owner.** The head of sales or growth owns the playbook; the founder approves it as a strategy document (T3) when it sets which segments get sales time.
2. **If prerequisites are missing.** If any of these is missing (the ICP, personas, positioning, pricing or historic deal data), do not wait silently: proceed with labelled assumptions in its place, and list each missing prerequisite under "Open decisions and next actions", just before the completed checklist, with the action, an owner and what it unblocks. Without deal history, the back-test becomes a next action naming the data needed and who will supply it. If no claims register or named claims approver exists yet, draft a starter claims register in the output with every claim PROPOSED, label any copy that uses those claims "draft: claims not yet approved", and list naming the claims approver as the first open decision; nothing built on them is used externally until the claims are approved (see POSITIONING_AND_MESSAGING.md). If no independent reviewer is available, record your own challenge notes and list independent review as a next action with an owner; self-review never closes the adoption gate. An assumption never stands in for an approval: a missing approval blocks use, not drafting.
3. **Analyse historic deals.** From the CRM, with read access for this task, compute conversion and duration by stage, win rate by segment, and the reasons deals were lost. Use account IDs; keep contact details in the CRM.
4. **Draft qualification and stages** from evidence. Where criteria are invented, mark them assumption and set a review date.
5. **Back-test.** Apply the stage and forecast rules to last year's deals: would Commit have been right? Adjust before adoption.
6. **Agree the handover** with the CX lead: fields, timing, acknowledgement.
7. **Independent challenge.** Devil's Advocate checks for exit criteria that are really activities, forecast categories that rely on seller optimism, and handovers that hide promises.
8. **What an agent may do alone (T0).** Analyse the pipeline, draft call preparation, summarise calls the customer agreed could be recorded, update non-sensitive internal CRM fields with no downstream effect within granted access, flag stalled deals, prepare forecasts for human review. An update that touches sensitive data, or that can trigger a message or any other external action, takes the highest applicable tier instead (sensitive processing is T3; see [AUTHORITY.md](../OPERATIONS/AUTHORITY.md)).
9. **What it may not do alone.** Send new external messages or proposals (T2, exact approval), agree prices, discounts, terms or contracts (T3), start outreach (approved outbound route only), promise features, or mark a deal won without billing evidence.
10. **Run the forecast** each week from CRM evidence, showing category movements and reasons, and send to the owner.
11. **Store** the approved playbook in the private workspace with version and approval reference.

## Quality checklist

A first draft must pass every draft quality item. Adoption gates stay open until the output is adopted, and nothing is used or published while any gate is open. A field marked Unknown, with how and from whom the answer will be obtained, passes draft quality; an invented value never does.

### Draft quality (a first draft must pass these)

- [ ] Every section of the template is present; a section that does not apply says why. The output ends with this checklist, filled in: PASS, FAIL or UNKNOWN for each line.
- [ ] Qualification criteria link to the ICP and personas.
- [ ] Every stage has entry and exit criteria based on buyer evidence.
- [ ] Forecast categories have definitions and required evidence, and last period's accuracy is reported.
- [ ] The back-test on historic deals is either recorded, or listed as a next action naming the data needed and who will supply it.
- [ ] Stage assets use claims register IDs only, with status shown; any asset using a claim not yet approved is labelled "draft: claims not yet approved".
- [ ] Discounts and terms reference the approved policy and approvers.
- [ ] The playbook requires promises to be checked against capacity before commit, and names a requester for the post-delivery evaluation and an owner who acts on it.
- [ ] The playbook requires every opportunity to have a CRM owner and every closed deal a win or loss reason, and says how margin is measured.
- [ ] The playbook says how early churn of sales-assisted accounts is tracked.
- [ ] Every ID cited (evidence, assumption, claim, interview) is defined in this output or in the source record it links to, and each source is described as exactly what it is, with its date.
- [ ] Evidence entries state only what their source says; anything inferred from a source is marked assumption and names the source it was inferred from.
- [ ] Missing prerequisites, pending approvals and open questions are listed under "Open decisions and next actions", each with an owner.

### Adoption gates (before the output is used or published)

- [ ] Back-test on historic deals is recorded.
- [ ] Only approved claims appear in stage assets.
- [ ] Handover fields are agreed with CX, including exact promises and claim IDs.
- [ ] Owner, version and approval reference are recorded.

## Worked example

*Fictional example. Fernhill, its team, deals and figures are invented for illustration.*

### 1. Scope and motion

Fernhill's inside-sales team (two account executives, fictional roles) handles firms over 10 staff and any best-fit firm that requests a call. Everyone else is self-serve with a 14-day trial. Entry routes: demo request (61% of 2026 sales-assisted deals), trial with assist (27%), accountant referral (12%). No outbound at the time of writing; see OUTBOUND_SEQUENCES.md for the proposed pilot.

### 2. Qualification

| Criterion | Met when | Disqualifies when |
|---|---|---|
| Fit | ICP score 22 or more (ICP v1.2) | Over 25 staff with multi-depot dispatch; project-based construction |
| Pain | Owner or office manager names the pain (finding engineers, lost job sheets, late invoices) | Only "having a look" |
| People | Owner, office manager and senior engineer identified | Owner will not join any call or trial review |
| Timing | Trigger in last 3 months (office hire, fifth engineer, maintenance contract) | No trigger and no date |
| Process | Trial plan agreed, including senior engineer field test | Needs custom workflows built for them |
| Commercial fit | Accepts per-user monthly plan at list price | Requires annual contract with custom terms, or free use |

### 3. Stages

| Stage | Entry | Exit evidence | Median days (2026) | Lost when |
|---|---|---|---|---|
| 1 Qualify | Demo request or referral | Fit and pain met | 2 | Disqualifier |
| 2 Discovery | Call booked | Buying group known; trial plan agreed | 3 | No owner engagement in 10 days |
| 3 Trial and field test | Trial started | Senior engineer closed at least two real jobs on the app; import done | 9 | Field test fails twice |
| 4 Decision | Owner review booked | Owner confirms plan, users and start date | 6 | Price outside policy |
| 5 Won | Payment set up | First paid invoice in billing | 4 | n/a |
| 6 Handover | Won | CX acknowledges handover | 1 | n/a |

Total median 24 days, matching the ICP (E2). Stage 3 is where 11 of 38 losses happened (engineer adoption, competitor analysis).

### 4. Forecast

December 2026 forecast for new sales-assisted MRR:

| Category | Deals | MRR | Note |
|---|---|---|---|
| Commit | 6 | £2,730 | All criteria met, start dates confirmed |
| Best case | 4 | £1,560 | Two waiting on field test; two on owner review |
| Pipeline | 11 | £3,900 | Not counted in the month |
| Omitted | 3 | n/a | Over 25 staff, routing needs |

November accuracy: Commit forecast £2,900, actual £2,610 (90%). One Commit deal slipped because the senior engineer was on leave; rule added: field test date must be in the calendar before a deal enters Commit.

### 5. Assets per stage

Stage 2: discovery guide, one-page overview using FH-C-002, FH-C-003, FH-C-004. Stage 3: import guide, offline app demo. Stage 4: price and terms sheet (FH-C-001, FH-C-010), sales comparison sheet (FH-C-011, sales only, re-verified every 60 days). Not used anywhere: FH-C-006 (PROPOSED), FH-C-007 and FH-C-009 (BLOCKED).

### 6. Pricing in deals

Account executives quote list price. Under the proposed discount policy, a 5% 12-month discount for 16 to 25 staff needs the head of growth; anything else needs the founder. The sales-support agent drafts quotes but never sends them without approval of the exact version.

### 7. Handover to CX (example record)

Account FH-A-0912. Plus plan, 12 users. Champion: office manager; senior engineer completed field test on 3 real jobs. Expected outcomes: "stop ringing round in the morning"; invoices out same day. Promised: first job scheduled within days (FH-C-002, qualifier stated), offline app (FH-C-003), import from their spreadsheet (FH-C-004). No discount. Onboarding: 840-row customer spreadsheet, two engineers on older phones (check storage, FH-C-003 limit). Risk: senior engineer worried about location tracking; told it shows only during working hours and is configurable. Start date 6 January 2027. Sent as handover envelope; CX acknowledged 19 December 2026.

### 8. Measures

Win rate on qualified deals 2026: 41%. Early churn counter-metric: sales-assisted accounts cancelling within 90 days, target under 4%, last quarter 3.1%.

## Common mistakes

- **Activity as exit criteria.** "Demo done" moves nothing; buyer evidence does.
- **Happy-ears forecasting.** Commit without the owner's confirmed date is Best case at most.
- **Skipping the blocker.** Deals stall when the senior engineer meets the app for the first time after the owner has said yes.
- **Off-policy discounts to hit a month.** They become the price the next customer expects.
- **Promises lost at handover.** If CX does not know what was said, the customer feels misled.
- **Agents sending proposals or terms.** Drafting is fine; sending and agreeing are human or approved actions.
- **Ignoring early churn.** A sales team that closes the wrong customers looks good for one quarter.
