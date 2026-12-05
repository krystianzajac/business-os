# Strategy one-pager

## Purpose

The strategy one-pager states, on a single page, where the company is going for the next year, how it intends to win, and what it has chosen not to do. It is the readable face of the strategic baseline (../CORE_RULES.md rule 4): the objectives, OKRs, portfolio and WIP limit all trace back to it, and every material change is compared against the last approved revision of it, never against the last instruction (../ROUTES.md E02, Boiling Frog Protocol).

A good one-pager is short enough that every function lead can repeat it, specific enough to say no to good ideas, and honest about the bets that might fail. It is not a vision statement, a slide deck or a plan of work.

## When to use (and when not)

Use it when:

- setting or renewing annual direction (usually once a year, checked each quarter);
- a pivot the owner has marked do (before that captured, common §10): a new customer segment, product line, market, pricing model or funding path;
- functions are pulling in different directions and nobody can point to the written choice that settles it;
- a new board member, investor or senior hire needs the direction in ten minutes.

Do not use it:

- to record a decision already taken by someone without authority. Strategy is a reserved human decision (../MASTER_PLAYBOOK.md, governance charter); the one-pager records it, it does not make it;
- as a substitute for quarterly OKRs (QUARTERLY_OKRS.md) or the portfolio on the PM board;
- to restate each function's BAU scorecard. Reference those; do not copy them;
- for a small in-tolerance re-ordering of work. That is route E03, not a strategy change.

## Inputs and evidence

| Input | Where it usually lives | Minimum useful amount |
|---|---|---|
| Last approved strategic baseline revision | Baseline record (`strategic_baseline_ref`) | Current revision and the one before |
| Outcomes against last year's objectives | Owning functions' authoritative records | Every objective, with source and as-of |
| Customer and market evidence | GTM ICP, competitor analysis, CX data | Current approved revisions |
| Cash, burn and runway | Finance | Last three months actual and forecast |
| Capacity by function, including BAU and incident cover | Function leads, PM board | Confirmed, not estimated by Executive |
| Corporate risk register | CORPORATE_RISK_REGISTER.md | Current revision |
| Open and recent decisions | Decision register (DECISION_MEMO_AND_LOG.md) | Last 12 months |
| Lessons and retrospective findings | E10 lesson records | Last two quarters |

Mark every claim as **evidence** (with source reference and as-of) or **assumption** (with the test that would change it). Unknowns stay unknown (../CORE_RULES.md rule 12).

## Template

### 1. Header

Company and entity; baseline revision (for example BASE-2027.1); previous revision it replaces; status (draft, decision-ready, approved, superseded); decision reference; owner; next review date.

### 2. Mission

One sentence: who we serve and the change we make for them. Changes only by owner decision.

### 3. Where we are now

Three to five evidenced facts: revenue, retention, cash and runway, customer base, the one thing that is not working. Each with source and as-of.

### 4. Where we will be in twelve months

Three to five outcomes the year commits to, stated as results, not activity. These become annual objectives; quarterly OKRs cascade from them.

### 5. How we will win

| Choice | What it means in practice | Evidence or assumption |
|---|---|---|
| Who we serve first | | |
| What we offer them that alternatives do not | | |
| How we reach them | | |
| How we stay funded | | |

### 6. What we are not doing

| Not doing | Why | Until when, or what would reopen it | Decision reference |
|---|---|---|---|

At least three entries. A strategy that rules nothing out does not guide anyone.

### 7. Bets and how we will know

| Bet | Leading signal | Kill or rethink condition | Check date |
|---|---|---|---|

### 8. Constraints and guardrails

Budget envelope reference (Finance), risk appetite reference (CORPORATE_RISK_REGISTER.md), portfolio WIP limit, protected controls that bind regardless (Finance segregation, Quality holds, Legal determinations, Security, People decisions).

### 9. Change against the last approved baseline

| Element | Last approved (revision) | Proposed | Displaced or stopped commitments | Capacity and budget effect |
|---|---|---|---|---|

Required for any revision after the first. Covers cumulative drift, not only this change.

### 10. Decision and acknowledgement

Decision ID, decider, authenticated answer, effective date; Devil's Advocate findings and dispositions; list of function leads who acknowledged (acknowledgement is not approval).

Open decisions and next actions:

| # | Decision or action | Owner | What it unblocks | Status (OPEN, PENDING approval, DONE) |
|---|---|---|---|---|

## How an agent runs it

1. **Confirm the trigger and authority.** Check there is an authorised E02 task (annual cycle, quarterly check or a pivot the owner marked do), the named human executive owner, and the current baseline revision. If the owner or baseline is missing, raise one item in the decision queue and continue other ready work; nothing can be made decision-ready until both exist.
2. **If prerequisites are missing.** If any of these is missing (last year's outcomes, Finance cash and runway figures, confirmed capacity from function leads, the corporate risk register, GTM customer evidence or the budget envelope reference), do not wait silently: proceed with labelled assumptions in its place, and list each missing prerequisite under "Open decisions and next actions" at the end of the output, with the action, an owner and what it unblocks. Budget envelope and risk appetite are never invented: write Unknown and name Finance or the owner as the source. If no independent reviewer is available, record your own challenge notes and list independent review as a next action with an owner; self-review never closes an adoption gate. An assumption never stands in for an approval: a missing approval blocks use, not drafting.
3. **Read, do not invent.** Pull outcomes, cash, capacity and risk from the owning functions' records. Cite source, as-of and denominator for every figure. Never invent an approved policy or a target nobody set.
4. **Draft current versus proposed.** Fill sections 2 to 8. For a revision, fill section 9 against the last approved revision, including the sum of all changes since then, so that a series of small moves cannot add up to an unapproved pivot.
5. **Prepare alternatives.** For each material choice, include at least "keep the current baseline" and one credible alternative, with opportunity cost, displaced commitments, capacity, budget, risks, transition and rollback.
6. **Ask functions, do not assign.** Ask each function lead to confirm capacity and flag conflicts with their protected controls. Record their answers; do not overwrite them.
7. **Independent challenge.** Send the frozen draft to the Devil's Advocate: are assumptions dressed as facts, is the "not doing" list real, is cash runway consistent with the bets, has the baseline comparison been done honestly? Record findings and dispositions.
8. **Freeze and queue.** Freeze the pack and put one decision-ready item in the decision queue (DECISION_MEMO_AND_LOG.md) with options, recommendation, cost, evidence, consequences and deadline.
9. **What the agent may do alone.** Research, analysis, drafting, consistency checks against the baseline, and preparing the decision item (E0 internal work).
10. **What the agent may not do alone.** Approve or publish a strategy, mission, pivot, annual objective, budget envelope or risk appetite; treat a strategy choice as spend authority; reopen a decided pivot without new evidence; edit function scorecards.
11. **Decisions that stay with the human owner.** Mission, vision and values; strategy and pivots; annual objectives; budget envelope (with Finance); risk appetite. Silence is not approval: on deadline with no authenticated answer the current baseline stays in force.
12. **Publish the revision.** After the authenticated decision, write the new baseline revision, retain the old one, notify function leads and collect acknowledgements. Every downstream change (OKRs, portfolio) gets a next owner and due date.

## Quality checklist

A first draft must pass every draft quality item. Adoption gates stay open until the output is adopted, and nothing is used or published while any gate is open. A field marked Unknown, with how and from whom the answer will be obtained, passes draft quality; an invented value never does.

### Draft quality (a first draft must pass these)

- [ ] Fits on one page when printed (about 500 words of body text).
- [ ] Every figure in section 3 has source, as-of and denominator, and every claim elsewhere is marked evidence or assumption.
- [ ] Outcomes in section 4 are results, not activity or output counts.
- [ ] At least three "not doing" entries, each with a reopen condition.
- [ ] Every bet has a kill or rethink condition and a check date.
- [ ] Section 9 compares against the last approved revision, including cumulative change.
- [ ] Budget envelope and risk appetite are referenced, not invented here.
- [ ] No real customer names or personal data.
- [ ] Missing prerequisites, pending approvals and open questions are listed under "Open decisions and next actions", each with an owner.

### Adoption gates (before the output is used or published)

- [ ] Function leads have confirmed capacity and any conflicts with their protected controls are recorded.
- [ ] Devil's Advocate findings are recorded with dispositions.
- [ ] The decision record shows an authenticated owner answer; acknowledgements are listed separately.
- [ ] The next review date is set.

## Worked example

*Fictional example. Fernhill and all figures, decisions and references below are invented for illustration.*

### 1. Header

Fernhill Software Ltd. Baseline BASE-2027.1, replaces BASE-2026.3. Status: approved. Decision DEC-2026-058. Owner: founder and CEO. Next review: quarterly check in April 2027.

### 2. Mission

Give small trades firms their evenings back by making the day's jobs run themselves.

### 3. Where we are now (as-of 31 October 2026)

- MRR £104,000; about 900 paying customers; average 3.2 users per customer (billing export, all paying accounts, evidence).
- Gross logo retention at 12 months 82% overall, 88% for best-fit firms (billing, accounts that started October 2024 to September 2025, evidence).
- Cash £610,000; average monthly net burn £38,000 over August to October; runway about 16 months, £610,000 / £38,000 (Finance manager, evidence).
- New customers take a median 6 days from sign-up to first scheduled job (product analytics, October 2026 sign-ups, evidence); the support team says most delay is importing customer lists (assumption, to be tested by the guided import bet).
- Portfolio WIP is 8 against a limit of 6 (PM board, 30 November 2026, evidence).

### 4. Where we will be in twelve months

1. Best-fit firms (heating and plumbing, 4 to 15 staff) are the clear majority of new revenue.
2. New customers schedule their first job within two days of sign-up.
3. Retention of new best-fit customers holds at 95% or better at 90 days.
4. Runway never falls below 12 months without an owner decision on funding.

### 5. How we will win

| Choice | In practice | Type |
|---|---|---|
| Who first | UK heating and plumbing firms, 4 to 15 staff, with office support (GTM ICP, APR-2026-031) | Evidence |
| Offer | Fastest set-up in the category; offline mobile app; landlord servicing bundle that keeps visit records (records only; no compliance guarantee, claims register FH-C-009 BLOCKED) | Assumption for set-up speed advantage |
| Reach | Self-serve trial; inside sales only for firms over 10 staff | Evidence |
| Funding | Grow on existing cash in 2027 H1; owner decides by September whether to raise | Assumption: runway holds above 12 months on the Finance forecast (open action 1) |

### 6. What we are not doing

| Not doing | Why | Reopen when | Decision |
|---|---|---|---|
| Multi-depot routing for firms over 25 staff | Large build, poor retention evidence, outside ICP | Two quarters of over 85% retention in 16 to 25 segment | DEC-2026-041 |
| International expansion | No VAT or support coverage; cash | Not before 2028 strategy cycle | DEC-2026-058 |
| A second product | WIP already over limit | Annual review | DEC-2026-058 |

### 7. Bets and how we will know

| Bet | Leading signal | Kill or rethink | Check |
|---|---|---|---|
| Guided import cuts time to first job | Median days falls below 4 by end of February | Still 5 or more by 31 March: rethink onboarding approach | April 2027 |
| Landlord bundle wins best-fit firms | 20 bundle trials in Q1 | Fewer than 8 trials: stop promotion, keep feature | April 2027 |

### 8. Constraints and guardrails

Budget envelope FIN-RES-014 (Finance). Risk appetite per CORPORATE_RISK_REGISTER.md revision 4; RSK-02 runway below 12 months triggers an owner decision. Portfolio WIP limit 6 open owned work packages in Now. Finance, Legal and Security controls bind regardless of priority.

### 9. Change against the last approved baseline (BASE-2026.3)

| Element | Last approved | Now | Displaced | Effect |
|---|---|---|---|---|
| Segment | Trades firms 2 to 25 staff | Best fit 4 to 15 first | Paid acquisition for sole traders stopped | Marketing budget moved within envelope, Finance confirmed |
| Routing | "Explore larger firms" | Not doing (DEC-2026-041) | Routing discovery package closed | Frees two engineering weeks a month |

Honest gap: the cumulative effect of three small marketing re-allocations made under the Lead's mandate in Q3 was not totalled at the time; it is totalled here and is within tolerance.

### 10. Decision and acknowledgement

DEC-2026-058, decided by the founder through the authenticated decision queue, 12 December 2026, effective 1 January 2027. Devil's Advocate findings DA-2026-030 recorded with dispositions: set-up speed advantage relabelled assumption; the Q3 re-allocations totalled in section 9. Acknowledged by Head of Product, Head of Growth, Engineering lead, Customer success lead and Finance manager.

| # | Decision or action | Owner | What it unblocks | Status |
|---|---|---|---|---|
| 1 | Decide whether to raise funding, on the Finance forecast | Founder | Funding choice in section 5 | OPEN, due September 2027 |
| 2 | Test whether customer list import causes most onboarding delay | Head of Product | Section 3 cause; guided import bet | OPEN, check April 2027 |

## Common mistakes

- **Activity as outcome.** "Launch the landlord bundle" is a task; "best-fit firms are the majority of new revenue" is a result.
- **No "not doing" list.** Without it every good idea becomes Now work and the WIP limit is breached by stealth.
- **Comparing with last week.** Small moves look harmless one at a time; compare with the last approved revision.
- **Copying scorecards in.** BAU measures belong to functions; reference them or they drift.
- **Treating the strategy as a budget.** Priority is not spend; Finance reserves money.
- **Agent-approved strategy.** A polished draft is not a decision until the owner answers through the authenticated channel.
- **Reopening a decided pivot without new evidence.** It burns owner time and signals that decisions do not stick.
