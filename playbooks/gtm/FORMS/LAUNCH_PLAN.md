# Launch plan

## Purpose

A launch plan brings a new product, feature, plan or market entry to the right customers with the right message, at a time when the business can deliver what it promises. It sets the launch size, the audience, the readiness gates (product, claims, support, sales, billing, legal), the channel plan, the go or no-go decision, the stop and rollback plan, and the measures that show whether the launch worked.

It follows the playbook's campaign launch route: build the channel tasks and dependencies, align messaging and claims, coordinate frequency, test the landing path and opt-out, challenge the whole launch independently, verify per-channel authority and the global budget, launch via individual routes, and be able to stop everything at once.

## When to use (and when not)

Use it when:

- a feature, plan, integration or product becomes available to customers;
- entering a new segment or geography;
- re-launching after a repositioning or price change.

Do not use it:

- before the product owner confirms what is actually shipping and when. Never announce roadmap items as available;
- for small fixes. Those go in release notes;
- to bundle a price change into a feature announcement without the pricing decision having been made separately by an authorised human.

## Inputs and evidence

| Input | Source |
|---|---|
| What ships, when, known limits | Product owner, release plan, QA results |
| ICP, personas, journey stage affected | IDEAL_CUSTOMER_PROFILE.md, BUYER_PERSONAS.md, CUSTOMER_JOURNEY_MAP.md |
| Positioning and claims | POSITIONING_AND_MESSAGING.md, claims register |
| Pricing and packaging decision (if any) | PRICING_AND_PACKAGING.md, approved decision |
| Campaign briefs for paid elements | CAMPAIGN_BRIEF.md |
| Content plan | CONTENT_CALENDAR.md |
| Support and onboarding capacity | CX lead |
| Sales enablement | SALES_PLAYBOOK.md, battlecards, demo script |
| Budget | Approved budget owner |

## Template

### 1. Launch summary

| Field | Content |
|---|---|
| What is launching | |
| Launch size (major, standard, minor) and why | |
| Goal, metric, baseline, target, deadline | |
| Audience (segments, existing and new customers) | |
| Launch date and window | |
| Owner and approvers | |

Launch sizes: **major** (new product, plan, price or market; full plan with paid elements); **standard** (meaningful feature for existing segments; owned channels, sales and CX enablement); **minor** (improvement; release notes and help article only).

### 2. Message and claims

| Element | Content | Claim IDs | Status | Expiry |
|---|---|---|---|---|

The launch message is a new pillar or proof point in the message house, not a new story.

### 3. Readiness gates

| Gate | Criterion | Evidence | Owner | Status (pass, fail, waived with approval) |
|---|---|---|---|---|
| Product | Released to production; QA passed; limits documented | | | |
| Claims | Every launch claim APPROVED or APPROVED_WITH_LIMITS for its surfaces | | | |
| Help and support | Help articles live; support trained; macros reviewed | | | |
| Capacity | Support and onboarding can handle forecast demand | | | |
| Sales | Demo script, battlecard and FAQ updated | | | |
| Billing | Plans, prices and entitlements configured and tested (if relevant) | | | |
| Legal and terms | Terms updated and reviewed where needed | | | |
| Data and tracking | Consent-based tracking tested; events defined | | | |
| Accessibility | Assets checked: alt text, captions, contrast | | | |
| Rollback | Feature flag or rollback plan tested | | | |

### 4. Channel plan

| Channel | Audience | Asset | Date | Approval (exact or standing) | Frequency check | Owner |
|---|---|---|---|---|---|---|

### 5. Timeline

| When | What | Owner |
|---|---|---|
| Launch minus 4 weeks | | |
| Minus 2 weeks | | |
| Minus 1 week: go or no-go | | |
| Launch day | | |
| Plus 1 week | | |
| Plus 4 weeks: review | | |

### 6. Go or no-go

A named human decides on the date, from the readiness gates. Any failed gate without a recorded, approved waiver means no-go.

### 7. Stop and rollback

What triggers a stop (incident, defect, claim error, complaint spike, capacity overload), who can stop, how all channels are stopped together, and how claims are swept.

### 8. Measures and review

Adoption, activation, conversion, revenue where relevant, support contacts, counter-metrics (complaints, churn, refunds), with a review date and decision (scale, iterate, stop).

## How an agent runs it

1. **Confirm the brief.** Owner, what ships, launch size, and whether any part is T3 (new price, plan, market, budget). T3 items need their own human decision before the launch plan can rely on them.
2. **If prerequisites are missing.** If any of these is missing (the positioning, campaign brief, content calendar or written product facts), do not wait silently: proceed with labelled assumptions in its place, and list each missing prerequisite under "Open decisions and next actions", just before the completed checklist, with the action, an owner and what it unblocks. If no claims register or named claims approver exists yet, draft a starter claims register in the output with every claim PROPOSED, label any copy that uses those claims "draft: claims not yet approved", and list naming the claims approver as the first open decision; nothing built on them is used externally until the claims are approved (see POSITIONING_AND_MESSAGING.md). If no independent reviewer is available, record your own challenge notes and list independent review as a next action with an owner; self-review never closes the adoption gate. An assumption never stands in for an approval: a missing approval blocks use, not drafting.
3. **Confirm product facts** with the product owner in writing: release date, scope, limits. Use real screenshots on dummy data; never mock up screens that do not exist.
4. **Draft message and claims**, creating PROPOSED claims for anything new, with evidence from QA or data.
5. **Build the readiness gates and channel plan**, linking each channel to its route (newsletter, organic social, paid campaign, website) and its approval.
6. **Check frequency across programmes** so launch emails do not push anyone over the business's caps.
7. **Independent challenge** of the whole launch: Devil's Advocate checks for over-claiming, capacity risk, timing clashes, and whether the stop plan actually stops everything.
8. **What the agent may do alone (T0).** Planning, drafting assets and help articles, checking gates, preparing manifests, tracking readiness.
9. **What it may not do alone.** Announce, publish, send or schedule anything external (T2, exact approval per asset or approved standing template), spend budget, change prices or plans (T3), mark a gate passed that it cannot evidence, or decide go or no-go.
10. **Launch day.** Executors run each channel through its route with preflight checks and read-back. The agent reconciles what went out against the plan and logs evidence.
11. **Monitor and stop.** Watch defect reports, complaints and support load; trigger the stop procedure if thresholds are crossed, and notify the owner.
12. **Review** at plus 4 weeks, record lessons and retire temporary claims and assets.

## Quality checklist

A first draft must pass every draft quality item. Adoption gates stay open until the output is adopted, and nothing is used or published while any gate is open. A field marked Unknown, with how and from whom the answer will be obtained, passes draft quality; an invented value never does.

### Draft quality (a first draft must pass these)

- [ ] Every section of the template is present; a section that does not apply says why. The output ends with this checklist, filled in: PASS, FAIL or UNKNOWN for each line.
- [ ] Launch size chosen and justified.
- [ ] Every launch claim has an ID and its status shown; anything using a claim not yet approved is labelled "draft: claims not yet approved".
- [ ] Every readiness gate has an owner and states the evidence it needs.
- [ ] Support capacity covers forecast demand.
- [ ] Channel plan lists approval type and frequency check for each item.
- [ ] Go or no-go owner named.
- [ ] Stop plan covers all channels and the claims sweep.
- [ ] Measures include counter-metrics.
- [ ] Every ID cited (evidence, assumption, claim, interview) is defined in this output or in the source record it links to, and each source is described as exactly what it is, with its date.
- [ ] Evidence entries state only what their source says; anything inferred from a source is marked assumption and names the source it was inferred from.
- [ ] Missing prerequisites, pending approvals and open questions are listed under "Open decisions and next actions", each with an owner.

### Adoption gates (before the output is used or published)

- [ ] Product scope, date and limits confirmed in writing by the product owner.
- [ ] Every launch claim has a valid status for its surfaces.
- [ ] All readiness gates have evidence and an owner; waivers are approved and recorded.
- [ ] Go or no-go decision recorded.
- [ ] A review date is set.

## Worked example

*Fictional example. Fernhill, its release, figures and approvals are invented for illustration.*

### 1. Launch summary

| Field | Content |
|---|---|
| What | On-site quotes: engineers create a quote on the phone, the customer signs it, and an accepted quote becomes a scheduled job. Release 5.0 |
| Size | Standard: meaningful new capability for existing segments; no price change; included in Core and Plus |
| Goal | 30% of active best-fit firms create at least one quote within 60 days of launch (baseline 0; feature new) |
| Audience | Existing customers first (in-app, email to customers as a service update where it is a material change to their product, newsletter for subscribers); prospects via website and sales |
| Date | Tuesday 11 May 2027, window 11 May to 30 June |
| Owner | Head of growth; product owner; CX lead. Go or no-go: founder |

Timing: after the spring campaign ends 31 March and after the outbound pilot's response window, so sales and onboarding are not stretched. Not during a cold snap: if the CX lead calls a peak, launch moves by a week.

### 2. Message and claims

| Element | Content | Claim | Status |
|---|---|---|---|
| Headline | "You can create a quote on your phone, get it signed and turn it into a job." | FH-C-015 | PROPOSED: QA passed 22 April; approver product owner |
| Proof | A short video of the real product doing exactly that | FH-C-015 | As above |
| Offline | "You can create quotes with no signal; they sync when the phone is back online." | FH-C-003 extended | PROPOSED: requires QA evidence for quotes specifically |
| Not claimed | "Win more jobs", "close quotes faster" | None | No evidence; not used |

### 3. Readiness gates (status at minus 1 week)

| Gate | Evidence | Status |
|---|---|---|
| Product | Release 5.0 in production behind a flag since 28 April; QA log | Pass |
| Claims | FH-C-015 approved 30 April; FH-C-003 extension approved 3 May after offline QA | Pass |
| Help and support | 4 help articles live; support trained 29 April | Pass |
| Capacity | Forecast 120 extra tickets in first fortnight; CX can absorb 150 | Pass |
| Sales | Demo script scene added; battlecard unchanged | Pass |
| Billing | No change | Not applicable |
| Legal and terms | No terms change; customer signature on quotes reviewed as a record, not a contract template we provide | Pass, adviser note 25 April |
| Tracking | "Quote created" and "quote accepted" events tested with consent-based analytics | Pass |
| Accessibility | Video captions; alt text; contrast checked | Pass |
| Rollback | Feature flag off in under 5 minutes, tested 30 April | Pass |

### 4. Channel plan

| Channel | Audience | Asset | Date | Approval | Frequency |
|---|---|---|---|---|---|
| In-app message | Active users, office roles | Short announcement | 11 May | Exact, APR-2027-021 | n/a |
| Service email | All account owners | What is new, how to turn it on | 11 May | Exact | Service update, not marketing; no offers in it |
| Newsletter | Marketing subscribers | Feature section | 18 May | Standing newsletter template | Counted in 2-a-week cap |
| Website | Prospects | Quotes page; updated feature list | 11 May | Exact, staging validated | n/a |
| Organic social | Followers | 45-second video, captions | 12, 19 May | Exact | 3 posts a week cap |
| Sales | Open deals | Demo scene | 11 May | Internal | n/a |
| Partners | Accountant partners | One-page update | 25 May | Exact; partner collateral register updated | n/a |

No paid media at this launch size.

### 5. Timeline

Minus 4 weeks: scope frozen, claims drafted. Minus 2 weeks: QA evidence, help articles, staging pages. Minus 1 week (4 May): go or no-go, founder: **go**, recorded APR-2027-020. Launch day: flag on for all, channels released in sequence, read-back recorded. Plus 1 week: defect and ticket review. Plus 4 weeks (8 June): adoption review.

### 6. Stop and rollback

Stop triggers: a defect that loses quote data; complaints above 5 in a day; support backlog over 2 working days. Head of growth or CX lead can stop: flag off, scheduled social and newsletter paused through each route, website section hidden, FH-C-015 blocked and swept from site, newsletter template and partner page.

### 7. Review (plus 4 weeks, fictional)

22% of active best-fit firms created a quote (target 30% by day 60, on track to be reviewed again on 10 July). Tickets: 96 extra in the first fortnight. One sync bug in the first week, fixed in 5.0.1; no data loss. Counter-metrics: no complaint spike, no change in churn. Decision: iterate (add quote templates to onboarding).

## Common mistakes

- **Launching the roadmap.** Announcing before release, or describing features that are not finished, breaches truth rules and trust.
- **Marketing ahead of support.** A launch that floods support undoes the message.
- **Hiding a price change in a feature launch.** Prices are their own decision and their own notice.
- **Marketing dressed as a service email.** Service updates inform; they do not carry offers.
- **No stop plan.** Pausing one channel while three others keep sending is not a stop.
- **Never retiring launch claims.** "New" claims age; set an expiry and sweep.
- **Measuring announcements, not adoption.** Opens and views say little; usage says whether the launch worked.
