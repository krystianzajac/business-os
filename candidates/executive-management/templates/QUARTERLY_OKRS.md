# Quarterly OKRs with scoring guide

## Purpose

Quarterly objectives and key results (OKRs) turn the annual outcomes in the strategy one-pager (STRATEGY_ONE_PAGER.md) into a small set of measurable results for the next quarter, each with one accountable owner. They are part of the strategic baseline (../CORE_RULES.md rule 4) and are maintained once: functions reference the company set rather than keeping their own copies (../ROUTES.md E02).

This template also fixes how OKRs are scored, so that a 0.7 means the same thing in every function, and how functions cascade their own OKRs without inventing vanity metrics or counting the same result twice.

## When to use (and when not)

Use it when:

- the quarter is about to start and the annual objectives are approved;
- a quarterly strategy check changes an annual objective;
- scoring the quarter that has just ended, before the quarterly business review (QUARTERLY_BUSINESS_REVIEW.md).

Do not use it:

- for business-as-usual health measures (uptime, support response time, month-end close). Those are BAU scorecards owned by functions and referenced here, not OKRs;
- as a task list. Key results are outcomes; the work that moves them lives on the PM board;
- to set objectives the owner has not approved. Annual and quarterly objectives are reserved human decisions;
- to reward people or agents. Scores measure the plan, not individual performance; role performance runs through route E06 on criteria fixed in advance.

## Inputs and evidence

| Input | Where it usually lives | Minimum useful amount |
|---|---|---|
| Approved strategy one-pager and baseline revision | Baseline record | Current revision |
| Last quarter's OKRs and scores | Baseline record | Final scores with evidence |
| Baseline values for each proposed key result | Owning function's authoritative record | Value, source, as-of, denominator |
| Functions' proposed OKRs | Function leads | One proposal per function |
| BAU scorecard definitions | Each function | Reference only |
| Confirmed capacity | Function leads, PM board | Including BAU and incident cover |
| Budget envelope | Finance | Reservation reference |

A key result with no baseline is a hypothesis: mark it **assumption**, set a measurement task first, and do not score it until the baseline exists.

## Template

### 1. Header

Quarter; baseline revision; status (draft, decision-ready, approved, scored); decision reference; owner; scoring date.

### 2. Company objectives (three to five at most)

| ID | Objective (qualitative, one line) | Annual outcome it serves | Owner |
|---|---|---|---|

### 3. Key results (two to four per objective)

| KR ID | Key result | Baseline (value, source, as-of) | Target | Denominator | Measured by | Owner | Guardrail |
|---|---|---|---|---|---|---|---|

The guardrail is the measure that must not get worse while the key result improves (for example retention while acquisition rises).

### 4. Function cascade

| Function | Function KR | Contributes to company KR | Counted where | BAU measures referenced (not copied) |
|---|---|---|---|---|

Rules:

- A function KR must move a company KR or protect a guardrail. If it does neither, it is BAU or it is not needed.
- Each result is counted once. If two functions both contribute to "net new customers", the company KR counts customers once; function KRs measure their distinct inputs (for example trial starts, sales-assisted conversions), never the same customers again.
- A function may keep KRs of its own only for its BAU-linked improvement, and lists them as function KRs, not company KRs.
- No vanity metrics: counts of activity (emails sent, features shipped, meetings held, approvals given, documents written) are not key results unless the strategy names the activity itself as the outcome.

### 5. Capacity check

Portfolio WIP against the limit, confirmed capacity against the work packages needed to move each KR, and any displacement needed (route E03).

### 6. Scoring guide

| Score | Meaning |
|---|---|
| 0.0 | No movement, or worse than baseline |
| 0.3 | Some progress; well short of target |
| 0.7 | Target substantially met; this is a good result for a stretch target |
| 1.0 | Target met or exceeded |

Score each KR as progress from baseline to target: (actual minus baseline) divided by (target minus baseline), capped at 0 and 1, rounded to one decimal. For a "stay below" KR (for example burn), score 1.0 if held and scale down by how far over. An objective's score is the plain average of its KRs. A KR whose guardrail was breached is reported with the breach next to its score; the breach is not averaged away. Unknown actuals are reported as unknown, never as zero or as estimated.

### 7. Mid-quarter check

At week six: forecast score per KR, the one action most likely to change it, and whether any exception has been raised.

### 8. End-of-quarter score

| KR ID | Actual (source, as-of) | Score | Guardrail held | What we learned |
|---|---|---|---|---|

### 9. Decision and acknowledgement

Decision ID, decider, authenticated answer, effective date; function leads who acknowledged; Devil's Advocate findings and dispositions.

Open decisions and next actions:

| # | Decision or action | Owner | What it unblocks | Status (OPEN, PENDING approval, DONE) |
|---|---|---|---|---|

## How an agent runs it

1. **Confirm the basis.** Check the strategy one-pager is approved and the baseline revision is current. Without approved annual objectives, the set stays a draft: it cannot become decision-ready for approval, and the missing approval is raised as one decision item.
2. **If prerequisites are missing.** If any of these is missing (approved annual objectives, last quarter's scores, a baseline for a proposed KR, a function's proposal, confirmed capacity or the Finance budget envelope), do not wait silently: proceed with labelled assumptions in its place, and list each missing prerequisite under "Open decisions and next actions" at the end of the output, with the action, an owner and what it unblocks. A missing baseline makes the KR an assumption with a measurement task; a missing function proposal is requested from that function lead, never written for them. If no independent reviewer is available, record your own challenge notes and list independent review as a next action with an owner; self-review never closes an adoption gate. An assumption never stands in for an approval: a missing approval blocks use, not drafting.
3. **Collect proposals.** Ask each function lead for proposed objectives and KRs that serve the annual outcomes. Functions propose; Executive reconciles. Do not write function KRs on their behalf.
4. **Pull baselines.** For every KR, read the value from the owning function's authoritative record with source, as-of and denominator. Mark missing baselines as assumption and add a measurement task.
5. **Reconcile to one set.** Remove duplicates, collapse overlapping KRs, check each result is counted once, and move BAU measures out to references. Flag any KR that is an activity count.
6. **Check capacity.** Compare the work needed against confirmed capacity and the WIP limit. If the set does not fit, prepare one displacement decision through route E03, not a silent trim.
7. **Set guardrails.** Give every KR a guardrail. Where none is obvious, ask the owning function.
8. **Independent challenge.** Send the frozen set to the Devil's Advocate: are targets honest stretch or sandbagged, are there vanity metrics, is anything double counted, are guardrails real?
9. **Queue the decision.** Put one decision-ready item (DECISION_MEMO_AND_LOG.md) with the set, options and deadline in the decision queue.
10. **What the agent may do alone.** Collect proposals, pull baselines, reconcile, draft, check capacity, run mid-quarter forecasts and compute end-of-quarter scores from authoritative data (E0 internal work).
11. **What the agent may not do alone.** Approve objectives or targets; change a target mid-quarter; mark a KR achieved from an estimate; edit a function's BAU scorecard; treat an OKR as spend authority.
12. **Decisions that stay with the human owner.** Company objectives and their targets; any mid-quarter change to them; accepting a KR score where the source is disputed.
13. **Score honestly.** At quarter end, compute scores with the formula above, attach evidence, and send the scored sheet to the Verifier before it goes into the QBR pack.

## Quality checklist

A first draft must pass every draft quality item. Adoption gates stay open until the output is adopted, and nothing is used or published while any gate is open. A field marked Unknown, with how and from whom the answer will be obtained, passes draft quality; an invented value never does.

### Draft quality (a first draft must pass these)

- [ ] Three to five objectives, each with two to four KRs, and each objective names the annual outcome it serves.
- [ ] Every KR has a baseline with source, as-of and denominator, or is marked assumption with a measurement task.
- [ ] Every KR has a target, an owner, a measurement source and a guardrail.
- [ ] No KR is an activity count unless the strategy names the activity as the outcome.
- [ ] Each result is counted once across company and function KRs.
- [ ] BAU measures are referenced, not copied.
- [ ] The capacity check is filled, and any displacement it needs is named with its decision reference or listed as an open decision.
- [ ] Scores use the formula, with the arithmetic shown; unknowns are shown as unknown; guardrail breaches sit next to their scores.
- [ ] Missing prerequisites, pending approvals and open questions are listed under "Open decisions and next actions", each with an owner.

### Adoption gates (before the output is used or published)

- [ ] Devil's Advocate findings are recorded and closed or accepted by the owner.
- [ ] The owner decision approving objectives and targets is authenticated, with its decision reference, and function leads' acknowledgements are listed.
- [ ] Any displacement the capacity check needs has its own authenticated decision.
- [ ] End-of-quarter scores are checked by the Verifier before they go into the QBR pack.

## Worked example

*Fictional example. Fernhill and all figures, decisions and references below are invented for illustration.*

### 1. Header

Q1 2027. Baseline BASE-2027.1. Status: scored (approved under decision DEC-2026-059; scores in section 8). Owner: founder and CEO. Scoring date: 8 April 2027.

### 2. Company objectives

| ID | Objective | Annual outcome it serves (STRATEGY_ONE_PAGER.md, BASE-2027.1) | Owner |
|---|---|---|---|
| O1 | Win more best-fit firms | 1: best-fit firms are the clear majority of new revenue | Head of Growth |
| O2 | Get customers to value faster | 2: first job within two days; 3: 90-day retention of new best-fit customers at 95% or better | Head of Product |
| O3 | Grow on the cash we have | 4: runway never below 12 months without an owner decision | Founder and CEO |

### 3. Key results

| KR ID | Key result | Baseline (value, source, as-of) | Target | Denominator | Measured by | Owner | Guardrail |
|---|---|---|---|---|---|---|---|
| O1.KR1 | Net new best-fit customers in the quarter | 61 (billing export, Q3 2026, as-of 30 Sep 2026) | 90 | Count of best-fit firms paying at quarter end that were not paying at quarter start | Billing export | Head of Growth | Best-fit share of new customers does not fall |
| O1.KR2 | Best-fit trial-to-paid conversion | 26% (CRM, Q3 2026 trials, as-of 30 Oct 2026) | 32% | Best-fit trials started in the quarter; numerator those paid within 30 days | CRM trial report | Head of Growth | Refund requests stay at or below Q3 level |
| O2.KR1 | Median days from sign-up to first scheduled job | 6 days (product analytics, October 2026 sign-ups, as-of 31 Oct 2026) | 2 days | New sign-ups in the quarter that scheduled a job | Product analytics | Head of Product | Support tickets per new customer do not rise |
| O2.KR2 | 90-day logo retention, new best-fit customers | 91% (billing, Q2 2026 joiners, the latest cohort to complete 90 days, as-of 30 Sep 2026) | 95% | Best-fit firms that started paying in the quarter | Billing export | Customer success lead | Refund and downgrade requests from new best-fit customers stay at or below Q3 level |
| O3.KR1 | Average monthly net burn | £38,000 (Finance management accounts, Aug to Oct 2026, as-of 31 Oct 2026) | £35,000 or less | Three-month average | Finance management accounts | Finance manager | No cut to support staffing |
| O3.KR2 | Runway at quarter end | About 16 months (Finance forecast, as-of 31 Oct 2026: cash £610,000 / net burn £38,000) | 15 months or more | Months of cash at the trailing three-month burn | Finance forecast | Finance manager | Best-fit trial starts stay on the GTM plan (no cut to acquisition to protect runway) |

### 4. Function cascade (extract)

| Function | Function KR | Contributes to | Counted where |
|---|---|---|---|
| GTM | Best-fit trial starts 280 | O1.KR1 input | Trials, not customers |
| GTM (inside sales) | Sales-assisted conversions for firms over 10 staff 18 | O1.KR1 input | Conversions; the customers count once in O1.KR1 |
| Product and Engineering | Guided import live for 100% of new sign-ups by 31 January | O2.KR1 input | Release, then measured by O2.KR1 |
| CX | New best-fit firms with two or more engineers active by day 7: 60% (from 48%, product analytics, October 2026) | O2.KR2 input | Activated firms / new best-fit customers. The day-3 onboarding call reach rate (80%) is CX's input measure for this KR and stays on the CX scorecard, because a call count is activity, not a result |

Rejected in reconciliation: "publish 12 blog posts" (activity count, moved to the GTM work plan); "support first response under 2 hours" (BAU, referenced from the CX scorecard); a second "new customers" KR in CX (double count).

### 5. Capacity check

WIP was 8 against a limit of 6 (PM board, 30 November 2026). The set needs the guided import and landlord bundle packages in Now. Displacement decision DEC-2026-052 (30 November) moved the referral scheme and the pricing page test to Next, bringing WIP to 6; guided import sits inside the onboarding package and the landlord bundle is already in Now, so the set fits without a further displacement.

### 8. End-of-quarter score (illustration of scoring)

| KR ID | Actual (source, as-of) | Score | Guardrail held | What we learned |
|---|---|---|---|---|
| O1.KR1 | 79 (billing export, 31 Mar 2027) | (79 minus 61) / (90 minus 61) = 18 / 29 = 0.62, shown as 0.6 | Held | Trial volume was on plan; conversion limited the result |
| O2.KR1 | 3 days (product analytics, 31 Mar 2027) | (3 minus 6) / (2 minus 6) = 0.75, shown as 0.8 | Breached: tickets per new customer rose 15% (helpdesk, Q1 2027); shown next to score | Guided import moved questions to support instead of removing them |
| O3.KR1 | £36,500 (Finance management accounts, Jan to Mar 2027) | Stay-below KR: 1.0 minus (36,500 minus 35,000) / (38,000 minus 35,000) = 0.5 | Held | Hiring in January raised burn as forecast |
| O2.KR2 | Unknown at scoring date | Unknown | Unknown | Cohort completes 90 days after quarter end; the Customer success lead scores it at the next QBR |

O1.KR2 and O3.KR2 are scored the same way and are not shown in this extract. Honest gap: O2.KR2 cannot be scored at quarter end for customers who joined late in the quarter; this was known when approved and is reported as unknown rather than estimated.

### 9. Decision and acknowledgement

DEC-2026-059, decided by the founder through the authenticated decision queue on 16 December 2026, effective 1 January 2027. Acknowledged by Head of Growth, Head of Product, Customer success lead and Finance manager. Devil's Advocate findings DA-2026-031: the CX call reach rate was an activity measure (closed by replacing it with the day-7 activation KR); the O3.KR2 guardrail was missing (closed). Scored sheet checked by the Verifier on 8 April 2027.

| # | Decision or action | Owner | What it unblocks | Status |
|---|---|---|---|---|
| 1 | Score O2.KR2 once the Q1 cohort completes 90 days | Customer success lead | O2 objective score | OPEN |
| 2 | Find why guided import raised tickets before Q2 targets are set | Head of Product | O2.KR1 guardrail; Q2 OKRs | OPEN |

## Common mistakes

- **Too many OKRs.** Twelve objectives means no priorities; three to five forces a choice.
- **Activity as key results.** Shipped features and sent emails measure effort, not results.
- **Counting the same customers in three functions.** Inflates progress and hides who really moved the number.
- **Copying BAU into OKRs.** Health measures become stretch targets and then drift between copies.
- **Moving targets mid-quarter.** Changes go through the owner as a decision; otherwise the score means nothing.
- **Scoring from estimates.** Unknown is unknown; an estimated 1.0 is worse than an honest blank.
- **No guardrails.** Growth bought with churn or burn looks like success until the next quarter.
- **Using scores to judge agents or people.** Role performance runs on criteria fixed in advance (ROLE_ASSIGNMENT_RECORD.md).
