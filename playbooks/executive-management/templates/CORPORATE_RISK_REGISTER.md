# Corporate risk register

## Purpose

The corporate risk register is the executive view of the few risks that could stop the company meeting its objectives, damage customers or breach the law. It answers three questions: what could go badly wrong at company level, who owns each risk and its controls, and which risks the human owner has knowingly accepted, for how long and on what terms.

It is a view by reference, not a second register. Detailed risks stay in the owning functions' registers (Finance, IT and Security, Quality, Legal, People, CX, Product). The corporate register lists only risks that are material at company level, links to the owning record, and records the executive decision: treat, tolerate within appetite, transfer or stop the activity. It implements route E08 in `../ROUTES.md` and core rule 11 in `../CORE_RULES.md`.

Risk acceptance is a human executive decision. It never waives a legal obligation, a mandatory safeguard or a qualified determination (for example a Legal opinion, a Quality hold or a Security finding). Contractual or statutory waivers go to Legal and the authorised signatory, not to this register.

## When to use (and when not)

Use it when:

- setting up Executive management, to build the first company-level view from existing function registers;
- at the monthly scorecard review and the quarterly business review (see OPERATING_RHYTHM.md and QUARTERLY_BUSINESS_REVIEW.md);
- a new material risk is raised by any function, an incident, a near miss or a Devil's Advocate finding;
- an accepted risk approaches its expiry or review date;
- a strategy, pivot or displacement decision changes the company's exposure (STRATEGY_ONE_PAGER.md, DECISION_MEMO_AND_LOG.md);
- preparing the board pack, which must show the top risks and any change since the last pack.

Do not use it:

- to hold every operational risk. If a risk can be fully handled inside one function's mandate and tolerance, it belongs in that function's register only;
- to accept a risk that breaches law, a contract term or a mandatory safeguard. That is not a risk acceptance; it is a hold and an escalation to Legal or the protected control owner;
- as an incident log. Live incidents follow route E09 and the incident commander; the register records the underlying risk and any change in rating afterwards;
- to copy sensitive details (personal data, security vulnerabilities, legal advice) into a widely read file. Link to the restricted owning record.

## Inputs and evidence

| Input | Where it usually lives | Minimum useful amount |
|---|---|---|
| Function risk registers | Finance, IT and Security, Quality, Legal, People, CX records | Current revision of each, with owner |
| Risk appetite statement | Governance charter (GOVERNANCE_CHARTER.md), owner-approved | One line per risk category |
| Strategic baseline and OKRs | STRATEGY_ONE_PAGER.md, QUARTERLY_OKRS.md | Current revision |
| Incident and near-miss records | IT, Quality, CX incident logs | Last two quarters |
| Finance exposure and cash | Finance forecast and exposure report | Latest frozen version with as-of date |
| Devil's Advocate findings | DA records | Open findings with a company-level consequence |
| Previous acceptance decisions | Decision log (DECISION_MEMO_AND_LOG.md) | All risk acceptances not yet expired |
| External context | Official sources, regulators, contracts | Dated and linked; mark assumptions |

Mark ratings and statements as **evidence** (with a source reference and as-of date) or **assumption** (with the test or owner who will confirm it). An unknown likelihood stays unknown; do not invent precision.

## Template

### 1. Header

- Entity, register revision, as-of date, owner (human executive), maintainer (Executive Lead), next review date.
- Risk appetite reference (charter revision) and baseline revision used.

### 2. Rating scale

Use one scale across the company, set in the charter. Default:

| Score | Likelihood (in the next 12 months) | Impact |
|---|---|---|
| 1 | Rare: not expected | Minor: absorbed in normal work |
| 2 | Possible: could happen | Moderate: one objective delayed, small customer effect |
| 3 | Likely: more likely than not | Major: objective missed, many customers affected, regulatory notice |
| 4 | Almost certain | Severe: survival, licence, serious harm or legal breach |

Rating is likelihood times impact (1 to 16). Default bands: 1 to 4 low, 5 to 8 medium, 9 to 12 high, 13 to 16 critical. Any risk with impact 4 is reviewed by the owner at least quarterly regardless of likelihood.

### 3. Register

| ID | Risk (cause, event, consequence) | Category | Owning function and record | Risk owner (human) | Inherent rating | Key controls (by reference) | Control status | Residual rating | Appetite | Decision (treat, tolerate, transfer, stop) | Actions with owner and due date | Acceptance ref, scope, expiry | Trend | Evidence or assumption | Last reviewed |
|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|

Write each risk as cause, event and consequence: "Because X, Y may happen, leading to Z." A risk without a cause cannot be controlled.

### 4. Risk acceptances in force

| Acceptance ref | Risk ID | What is accepted (scope) | What is not accepted | Conditions and triggers that end it | Decided by | Date | Expiry | Review date |
|---|---|---|---|---|---|---|---|---|

Every acceptance has a scope, an expiry and a review date. "What is not accepted" states explicitly that law, mandatory safeguards and qualified determinations still apply.

### 5. Changes since last review

New risks, closed risks, rating changes, expired or renewed acceptances, with one line of reason each.

### 6. Decisions requested from the owner

Each as a decision-ready item in the decision queue (DECISION_MEMO_AND_LOG.md): options including do nothing, recommendation, cost, evidence, consequences, deadline.

### 7. Open decisions and next actions

| # | Missing prerequisite, pending approval or open question | Owner | What it unblocks | Status (OPEN, PENDING approval, DONE) |
|---|---|---|---|---|

## How an agent runs it

1. **Confirm authority and baseline.** Verify identity, policy epoch, revocations, charter revision and strategic baseline revision. If the risk appetite is not owner-approved, draft with the appetite marked as an assumption and list its approval as the first open decision.
2. **If prerequisites are missing.** If any prerequisite is missing (an owning function's current register, the owner-approved risk appetite, the strategic baseline, incident records, the Finance exposure report or previous acceptance decisions), do not wait silently: proceed with labelled assumptions or Unknown in its place, and list each missing prerequisite under "Open decisions and next actions" with the action, an owner and what it unblocks. If no Devil's Advocate is available, record your own challenge notes and list independent challenge as a next action with an owner; self-review never closes an adoption gate. An assumption never stands in for an approval: a missing acceptance or appetite approval blocks use, not drafting.
3. **Collect by reference.** Read the current revision of each owning function's register with the read access granted. Record the reference and as-of date; do not copy restricted content (personal data, vulnerability details, legal advice).
4. **Select company-level risks.** Include a risk if its impact is 3 or 4, if it threatens an objective in the baseline, if it spans functions, or if a function asks to escalate it. Leave the rest in the owning register.
5. **Rate consistently.** Apply the charter scale. Where the owning function's rating differs, record both and ask the function to reconcile; never overwrite the owning function's rating.
6. **Check controls.** For each key control, record whether evidence shows it operating (for example a tested backup restore, a completed access review) or merely designed. A control with no evidence is "not evidenced", not "effective".
7. **Check acceptances.** List acceptances within 30 days of expiry, any whose conditions have been breached, and any that appear to waive law or a safeguard. The last group is an exception: hold the affected action and escalate to Legal or the protected owner.
8. **Challenge.** Send new high or critical risks, proposed acceptances and rating reductions to the Devil's Advocate.
9. **Prepare decisions.** Queue one decision-ready item per acceptance, renewal or treatment choice that exceeds the Lead's mandate.
10. **What the agent may do alone.** Maintain the register view, references and ratings drafts; chase owning functions for updates; assign next owner and due date to actions within mandate; flag expiring acceptances; prepare packs. This is E0 and E1 work.
11. **What the agent may not do alone.** Accept, renew or extend any risk; change risk appetite; lower a rating set by an owning function; close a risk an owner has not closed; treat a risk acceptance as a legal or contractual waiver; remove a risk from the board pack.
12. **Decisions that stay with the human owner.** Risk appetite; acceptance of any risk at or above delegated tolerance, with scope, expiry and review date; choice to stop an activity; which risks go to the board. Legal and the authorised signatory decide any waiver; protected control owners decide on their controls.
13. **Record and hand off.** Write decisions to the decision log, update the register revision, and give every action a next owner and due date (ADR-029).

## Quality checklist

A first draft must pass every draft quality item. Adoption gates stay open until the output is adopted, and nothing is used or published while any gate is open. A field marked Unknown, with how and from whom the answer will be obtained, passes draft quality; an invented value never does.

### Draft quality (a first draft must pass these)

- [ ] Every risk is written as cause, event and consequence and links to the owning function's record.
- [ ] Every risk has a named human risk owner and a last-reviewed date within the review cycle.
- [ ] Ratings use the charter scale; disagreements with owning functions are shown, not overwritten; a residual rating is never higher than the inherent rating, and a control that is not evidenced does not reduce it.
- [ ] Each key control is marked evidenced or not evidenced, with the evidence reference.
- [ ] Every acceptance has scope, what is not accepted, conditions, decider, expiry and review date.
- [ ] No acceptance waives law, a mandatory safeguard or a qualified determination.
- [ ] Every action has a next owner and due date, or is explicitly final.
- [ ] Assumptions are marked and unknowns are shown as unknown, with how and from whom they will be obtained.
- [ ] No restricted detail (personal data, vulnerability specifics, legal advice) is copied into the register.
- [ ] Changes since last review and decisions requested are listed.
- [ ] Missing prerequisites, pending approvals and open questions are listed under "Open decisions and next actions", each with an owner.

### Adoption gates (before the output is used or published)

- [ ] Devil's Advocate findings on new high or critical risks, proposed acceptances and rating reductions are recorded and closed or accepted by the owner.
- [ ] Every acceptance in force cites an authenticated owner decision in the decision log; the risk appetite used is owner-approved.
- [ ] Owner approval of the register revision and the next review date are recorded.

## Worked example

*Fictional example. Fernhill and all figures, risks and references below are invented for illustration.*

### 1. Header

Entity: Fernhill Software Ltd. Register revision RR-2026.4, as-of 30 November 2026. Owner: founder and CEO. Maintainer: Executive Lead agent. Next review: first Tuesday of January 2027 (monthly scorecard). Appetite reference: charter revision GC-2026.1. Baseline BASE-2027.1 (draft).

### 3. Register (extract)

| ID | Risk | Category | Owning record | Risk owner | Inherent | Key controls | Control status (evidence) | Residual | Appetite | Decision | Actions | Acceptance | Trend | Evidence or assumption | Last reviewed |
|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|
| RSK-01 | Because the founder holds most supplier, bank and investor relationships, prolonged absence may stall reserved decisions, delaying objectives and payments | People | People register P-04 | Founder | 3 x 4 = 12 | Deputy card (OWNER_UNAVAILABILITY_CARD.md), second bank signatory | Second signatory evidenced (bank mandate, Sep 2026); deputy card not evidenced (drafted, not tested) | 2 x 4 = 8 | Medium | Treat | Test deputy card during February leave; owner: founder; due 28 Feb 2027 | None | Steady | Evidence: P-04, as-of 30 Nov 2026 | 30 Nov 2026 |
| RSK-02 | Because net burn is £38,000 a month against £610,000 cash, slower growth may take runway below 12 months, forcing an unplanned raise | Financial | Finance register F-01 | Finance manager | 2 x 4 = 8 | 13-week cash forecast, monthly burn review, O3 key results | Evidenced (forecast FC-2026-10 frozen 31 Oct 2026) | 2 x 4 = 8 | Medium | Treat | Burn target in O3; owner: finance manager; due 31 Mar 2027 | None | Steady | Evidence: F-01 and FC-2026-10, as-of 31 Oct 2026 | 30 Nov 2026 |
| RSK-03 | Because job records hold end customers' addresses and access notes, a breach may expose personal data, causing harm, regulatory notification and churn | Personal data | IT and Security register S-02 | Engineering lead | 3 x 4 = 12 | Access review, encryption at rest, breach procedure | Access review not evidenced (overdue by 3 weeks); encryption evidenced (S-02 test, Aug 2026) | 3 x 4 = 12 | Medium | Treat | Complete access review; owner: engineering lead; due 13 Dec 2026 | None; not acceptable while review overdue | Worse | Evidence: S-02, as-of 30 Nov 2026 | 30 Nov 2026 |
| RSK-04 | Because agents hold write access to the board and drafts, an agent may act outside mandate, causing an unauthorised commitment | Operational | IT register S-05 | Founder | 2 x 3 = 6 | Scoped identities, no payment or signing access, revocation drill | Scoped identities evidenced (access list, Nov 2026); revocation drill not evidenced (not yet run) | 2 x 3 = 6 | Medium | Treat | Run drill before any route leaves SHADOW; owner: engineering lead; due 31 Jan 2027 | None | New | Evidence: S-05 and DA finding DA-2026-014 | 30 Nov 2026 |
| RSK-05 | Because all subscription income runs through one payments provider, an outage or account hold may stop collections for days | Financial | Finance register F-06 | Finance manager | 2 x 3 = 6 | Two months' cash buffer, provider status monitoring | Evidenced (management accounts 31 Oct 2026; monitoring alert log, Oct 2026) | 2 x 3 = 6 | Medium | Tolerate | Review at QBR; owner: finance manager; due 12 Jan 2027 | ACC-2026-02 | Steady | Evidence: F-06, as-of 31 Oct 2026 | 30 Nov 2026 |
| RSK-06 | Because a large field-service platform could launch a low-price small-firm tier, best-fit win rates may fall | Strategic | GTM register G-03 | Head of Growth | 2 x 3 = 6 | Competitor watch, onboarding speed bet (O2) | Not evidenced (designed, not yet run) | 2 x 3 = 6 | Medium | Treat | Quarterly competitor check; owner: Head of Growth; due 31 Jan 2027 | None | Steady | Assumption: likelihood is the Head of Growth's view, to be tested by the first competitor check | 30 Nov 2026 |
| RSK-07 | Because heating sector rules may change, customers' record needs may shift faster than the product | Regulatory | Product register PR-02 (escalated by Product as cross-function) | Head of Product | Unknown x 2 | Legal watch via external solicitor | Not evidenced | Unknown | Medium | Treat | Ask Legal for a dated summary; owner: Head of Product; due 31 Jan 2027 | None | New | Unknown: likelihood to come from the external solicitor's dated summary, requested by Legal | 30 Nov 2026 |

### 4. Risk acceptances in force

| Ref | Risk | Scope | Not accepted | Ends if | Decided by | Date | Expiry | Review |
|---|---|---|---|---|---|---|---|---|
| ACC-2026-02 | RSK-05 | Single payments provider for UK subscriptions until a second provider is costed | Any breach of law, payment card rules, mandatory safeguards, qualified determinations or customer refund duties; these still apply in full | Provider places a hold, or outage over 48 hours | Founder (DEC-2026-033, authenticated) | 2 Jul 2026 | 30 Jun 2027 | QBR, January 2027 |

### 5. Changes since last review

RSK-03 inherent and residual ratings raised from 8 to 12 because the access review is overdue, so likelihood is now 3; Executive Lead flagged it as an exception. RSK-04 added after Devil's Advocate finding DA-2026-014 on agent write scope. RSK-07 added on Product's escalation with unknown likelihood; no source yet.

### 6. Decisions requested

DEC-2026-060: whether to delay the landlord servicing bundle until the RSK-03 access review completes (recommended: yes, one-week delay; do nothing leaves residual 12 above appetite for personal data, which the charter sets at medium). Evidence: S-02. Deadline 9 December 2026; owner: founder.

### 7. Open decisions and next actions

| # | Item | Owner | What it unblocks | Status |
|---|---|---|---|---|
| 1 | Decide DEC-2026-060 | Founder | RSK-03 treatment; landlord bundle date | PENDING approval |
| 2 | Devil's Advocate review of the RSK-03 rating change and new RSK-04 and RSK-07 | Devil's Advocate | Register revision RR-2026.4 adoption | OPEN |
| 3 | Dated summary of heating sector rule changes | Head of Product, through Legal | RSK-07 likelihood | OPEN |
| 4 | Approve register revision RR-2026.4 | Founder | Board pack top risks | PENDING approval |

## Common mistakes

- **Copying function registers.** The corporate view references; it does not duplicate. Two copies drift and nobody knows which is right.
- **Acceptance as waiver.** Accepting a risk never switches off a legal duty, a Quality hold or a Security finding.
- **Acceptances with no expiry.** Open-ended acceptance becomes permanent policy by drift.
- **Controls marked effective without evidence.** A documented procedure that has never been tested is designed, not operating.
- **Agent lowering ratings to keep the pack green.** Only the owning function and the human owner change ratings and acceptances.
- **Risks without a cause.** "Cyber attack" cannot be managed; "unreviewed access to job records" can.
- **Hiding a worsening trend.** A rating that rose since the last pack must be shown in the board pack.
