# Quarterly business review pack

## Purpose

The quarterly business review (QBR) is where the management team looks back at the quarter honestly and decides what to change. It compares outcomes with the quarter's OKRs, reads the balanced scorecard, measures how well people and agents worked (including cost per accepted outcome and owner minutes per week), runs a short retrospective and turns the most important lesson into the smallest fix. It ends in a short list of decisions for the human owner. It implements routes E07 (reporting) and E10 (retrospectives, organisational design and AI effectiveness) in `../ROUTES.md`.

The QBR is internal. The board pack (BOARD_AND_INVESTOR_UPDATE.md) is built from its verified figures, not the other way round.

## When to use (and when not)

Use it when:

- a quarter has closed and frozen figures are available (default: within ten working days of quarter end, in the same week as the board pack);
- a repeated failure or a missing process needs a structured look (E10 trigger);
- before setting next quarter's OKRs (QUARTERLY_OKRS.md), so targets learn from results.

Do not use it:

- to reopen a decided pivot or strategy without new evidence (route E02);
- to assess an individual human's performance. That belongs to People and a human; the QBR reviews roles, processes and agent runtimes against fixed criteria only;
- as a status meeting. If an item needs no decision and shows no lesson, it goes in the appendix or nowhere;
- before figures are frozen. A QBR on moving numbers produces arguments, not decisions.

## Inputs and evidence

| Input | Source of truth | Minimum |
|---|---|---|
| OKR scores | QUARTERLY_OKRS.md, scored by owning functions | Every objective and key result |
| Balanced scorecard | MASTER_PLAYBOOK.md measures, monthly reviews | Three monthly reviews |
| Financials | Finance management accounts and forecast | Frozen quarter end |
| Portfolio and WIP | PM board | WIP versus limit by week, items started, finished, stopped |
| Decision log | DECISION_MEMO_AND_LOG.md | Decisions made, expired, latency |
| Incidents, holds and risks | Incident logs, CORPORATE_RISK_REGISTER.md | Quarter |
| Agent effectiveness | Agent cost records, accepted outcomes, escaped failures | By function |
| Owner minutes | Owner diary or calendar tagging | Weekly figures for the quarter |
| Role records | ROLE_ASSIGNMENT_RECORD.md | Changes and open improvement periods |
| Lessons | Lesson records from the quarter | All open |
| Process adoption and audit results | Quality internal audit and management review records; function reviews run as question, answer and supporting artefact | Critical processes rated documented, approved, in use, evidenced, effective; open actions with owner, due date and effectiveness test; missing evidence shown as unknown |

Every figure cites source, as-of and denominator. Self-reported figures (for example owner minutes from a diary) are labelled as such.

## Template

### 1. Header

Entity, quarter, pack revision, as-of, prepared by, verifier reference, meeting date, attendees.

### 2. One-page summary

Three outcomes that went well, three that did not, the main lesson, and the decisions requested. Write it last.

### 3. Outcomes against OKRs

| Objective | Key result | Baseline | Target | Actual | Score (0 to 1.0) | Owning function | Why (one line) | Evidence |
|---|---|---|---|---|---|---|---|---|

Use the scoring guide in QUARTERLY_OKRS.md. Do not rescore a key result the owning function has scored; record disagreement instead.

### 4. Balanced scorecard

| Measure | Quarter value | Previous quarter | Guardrail met? | Source and as-of | Denominator |
|---|---|---|---|---|---|

Rows: business outcomes, decision latency (median, p90, count expired), forecast quality, flow (WIP versus limit, median age of verified outputs awaiting next step, stalled role hours), avoidable incidents, human interruption (owner minutes per week), AI effectiveness, capacity health.

### 5. AI and team effectiveness

| Function | Accepted outcomes | Agent cost | Human time cost | Cost per accepted outcome | Escaped failures | Recovery time | Trend |
|---|---|---|---|---|---|---|---|

An accepted outcome is one the rightful owner accepted against its criteria; drafts, activity and rejected work do not count. Human time is costed at the rate the owner sets in the profile, or shown in hours if no rate is set.

### 6. Portfolio and flow

WIP limit and actual by week; items finished, stopped, displaced; orphaned outputs found; ceremony cost (meeting hours per week).

### 7. Retrospective

| Question | Answer with evidence |
|---|---|
| What did we set out to do? | |
| What happened? | |
| Why the difference? | |
| What will we keep? | |
| What will we change? | |
| Which critical processes are written down but not in use, not evidenced or not effective? | Sampled transactions and exceptions; evidence not produced is recorded as unknown |

### 8. Lessons and smallest fixes

| Lesson ID | What failed or repeated | Evidence | Smallest fix (remove a step, merge roles, add a check) | Owner | Measure of effect next quarter | Needs owner decision? |
|---|---|---|---|---|---|---|

Apply the Ruthless Simplicity order: first try removing a step, then merging, then adding a check. A new process, role or tool is the last option.

### 9. Decisions requested

Each item decision-ready (DECISION_MEMO_AND_LOG.md): options including do nothing, recommendation, cost, evidence, consequences, deadline, owner.

### 10. Open decisions and next actions

| # | Decision or action | Owner | What it unblocks | Status (OPEN, PENDING approval, DONE) |
|---|---|---|---|---|

## How an agent runs it

1. **Confirm the cycle.** Verify identity, policy epoch, revocations and baseline revision. Confirm quarter-end figures are frozen; if not, set the meeting provisionally and work on other sections.
2. **If prerequisites are missing.** If any of these is missing (frozen Finance figures, OKR scores from owning functions, tagged agent cost records, the owner's minutes record, board history or the process audit results), do not wait silently: proceed with labelled assumptions or Unknown in its place, mark the pack as a draft on unfrozen figures, and list each missing prerequisite under "Open decisions and next actions" at the end of the output, with the action, an owner and what it unblocks. Never score a key result on a function's behalf or estimate a figure that a source has not supplied. If no independent reviewer is available, record your own challenge notes and list independent review as a next action with an owner; self-review never closes an adoption gate. An assumption never stands in for an approval: a missing approval blocks use, not drafting.
3. **Collect.** Pull OKR scores from owning functions, scorecard data from monthly reviews, Finance's frozen figures, board and decision log data. Record source and as-of for each.
4. **Compute flow and effectiveness.** From the board and cost records, calculate WIP by week, decision latency, cost per accepted outcome and owner minutes. Show method and denominator.
5. **Find exceptions.** Highlight guardrails missed, expired decisions, orphaned outputs, roles with stalls, repeated incidents.
6. **Draft the retrospective and lessons.** Propose at most three smallest fixes, each with a measure. Prefer deletion over addition.
7. **Verify and challenge.** Verifier reconciles figures against frozen sources. Devil's Advocate challenges the story: is a missed target being explained away, is a fix adding ceremony?
8. **Queue decisions.** One decision-ready item per change that exceeds the Lead's mandate.
9. **What the agent may do alone.** Collect, calculate, draft, reconcile, propose fixes, and apply in-mandate fixes that remove steps or re-sequence work within tolerance (E1), recording each.
10. **What the agent may not do alone.** Change OKR targets or scores set by functions; change the WIP limit, tolerances or cadence; promote or extend agent autonomy; change a role that widens permissions; draw conclusions about any human's performance; change protected policy or its own mandate.
11. **Decisions that stay with the human owner.** Next quarter's objectives, changes to the baseline, WIP limit and cadence, autonomy promotions, role changes beyond mandate, any lesson that touches a protected control. Functions keep their own domain decisions.
12. **Record and hand off.** Store the pack revision; write decisions to the log; give every fix a next owner, due date and effect measure (ADR-029); feed verified figures to the board pack.

## Quality checklist

A first draft must pass every draft quality item. Adoption gates stay open until the output is adopted, and nothing is used or published while any gate is open. A field marked Unknown, with how and from whom the answer will be obtained, passes draft quality; an invented value never does.

### Draft quality (a first draft must pass these)

- [ ] Every OKR shows baseline, target, actual and score as supplied by the owning function, or Unknown with the function owner and date it will be supplied; the agent never scores on a function's behalf.
- [ ] Scorecard rows have source, as-of and denominator; self-reported values are labelled; quarter-to-date values on unfrozen figures are labelled as such.
- [ ] Cost per accepted outcome counts only outcomes accepted by their rightful owner.
- [ ] Owner minutes per week are shown with trend and balanced against outcomes.
- [ ] The retrospective explains differences with evidence, not opinion alone.
- [ ] No more than three fixes; each is the smallest available and has a measure for next quarter.
- [ ] No individual human performance conclusions appear.
- [ ] Decisions requested are decision-ready and include do nothing.
- [ ] Every action has a next owner and due date, or is explicitly final.
- [ ] Process adoption is judged from sampled transactions and exceptions; absent evidence is unknown, and each gap has an owner, due date and effectiveness test.
- [ ] Missing prerequisites, pending approvals and open questions are listed under "Open decisions and next actions", each with an owner.

### Adoption gates (before the output is used or published)

- [ ] Quarter-end figures are frozen and every quarter-to-date value is replaced or confirmed.
- [ ] Verifier reconciliation against frozen sources is recorded.
- [ ] Devil's Advocate findings are recorded and closed or accepted by the owner.
- [ ] Decisions requested have authenticated owner answers before any change they propose takes effect.

## Worked example

*Fictional example. Fernhill and all figures and references below are invented for illustration. It shows an early draft of the Q4 2026 pack, written before quarter-end figures were frozen, as step 1 allows: quarter-to-date values are labelled, and what is not yet known is Unknown with an owner.*

### 1. Header

Fernhill Software Ltd (fictional); Q4 2026; pack revision 0.1, draft on unfrozen figures; as-of 9 December 2026 (quarter to date, 1 October to 6 December); prepared by the Executive Lead agent; verifier reference pending (open action 2); meeting 6 January 2027, provisional; attendees founder, Head of Growth, Head of Product, Customer success lead, Finance manager.

### 2. One-page summary (extract)

Went well: best-fit 12-month retention held at 88% (billing, cohort that started October 2024 to September 2025); runway about 16 months (Finance forecast, 31 October); owner minutes on Executive items fell from a 210 a week October average to 95 in the week of 30 November, against a target of 90 (owner diary, self-reported). Did not go well: WIP ran at 8 against a limit of 6 until DEC-2026-052 restored 6 on 30 November (PM board); one decision expired in October (three expired in Q3); cost per accepted outcome cannot yet be calculated. Main lesson: too much started, too little finished. Q4 OKR scores are Unknown until the owning functions score them after the freeze (open action 1). Decision requested: DEC-2027-002 (WIP limit for Q1). Q1 2027 OKRs were adopted under DEC-2026-059 and are not reopened here.

### 4. Balanced scorecard (extract)

| Measure | Quarter value (Q4 to date) | Previous quarter (Q3) | Guardrail met? | Source and as-of | Denominator |
|---|---|---|---|---|---|
| Decision latency | Median and p90 Unknown until the decision log extract at the freeze (Executive Lead, open action 3); 1 expired | Median 6 business days, p90 19, 3 expired | No (an expiry occurred) | Decision log and operating rhythm record, 6 Dec 2026; Q3 from decision log, 30 Sep 2026 | Decisions reaching decision-ready in the quarter |
| Flow: WIP versus limit | 8 against 6 before DEC-2026-052; 6 after 30 Nov | Unknown: board history not extracted (PM lead, open action 4) | No | PM board, 6 Dec 2026 | Open owned work packages in Now |
| Human interruption | 210 minutes a week (October average), 140 (w/c 23 Nov), 95 (w/c 30 Nov); trend falling, with no expiries in November | Unknown: diary started in October | Not yet (target 90 or fewer, set by the owner) | Owner diary, self-reported, 6 Dec 2026 | Minutes per week; October as a four-week average |
| Runway | About 16 months | Unknown in this extract (Finance manager to supply the 30 Sep figure) | Yes (12 months or more) | Finance forecast, 31 Oct 2026 | £610,000 cash / £38,000 average monthly net burn |

### 5. AI and team effectiveness (extract)

| Function | Accepted outcomes | Cost per accepted outcome | Escaped failures | Note |
|---|---|---|---|---|
| Executive | Unknown | Unknown | 0 known | Cost records not yet tagged by outcome; gap, owner: Executive Lead, due 31 Jan 2027 |

Honest gap: Fernhill cannot yet calculate cost per accepted outcome because agent costs are not tagged to outcomes. The QBR records this as unknown rather than estimating.

### 7. Retrospective (extract)

| Question | Answer with evidence |
|---|---|
| What happened? | WIP stayed above the limit for most of the quarter, and two verified outputs had no next owner in the week of 30 November (operating rhythm record) |
| Why the difference? | New work started without a displacement decision; the board had no start gate (PM board history, open action 4, will confirm how often) |
| Which critical processes are written down but not in use, not evidenced or not effective? | The weekly WIP check in the board rules: no check was logged in October (sample of 4 weekly reviews). Other critical processes: Unknown until the Quality internal audit sample (Quality lead, due 20 Dec 2026, effectiveness test: checks logged in every sampled week) |

### 8. Lessons and smallest fixes

| ID | Lesson | Evidence | Smallest fix | Owner | Measure next quarter | Owner decision? |
|---|---|---|---|---|---|---|
| LES-2026-11 | Decisions expired because the owner received status notes, not decision-ready items | Operating rhythm record: 1 expiry in October, 0 after the weekly review moved to decisions only on 23 Nov | Remove the weekly status note; send only the decision queue plus one-line exceptions | Executive Lead | Expired decisions 0; owner minutes under 120 | Yes (cadence change) |
| LES-2026-12 | Weekly exception sweep missed mornings when no session ran | RAR-2026-007: report by 07:30 on 9 of 20 business days | Already fixed: sweep owner moved to a scheduled runtime (RAR-2026-007, effective 7 Dec) | Executive Lead | Sweep ran on every business day | No (identical permissions) |
| LES-2026-13 | WIP above limit because new work started without a displacement decision | PM board, 6 Dec 2026: 8 against 6 until 30 Nov | PM board start gate checks WIP before a card moves to Now (ADR-028) | PM with Executive Lead | Weeks above limit: 0 | Yes (owner sets the limit) |

### 9. Decisions requested (extract)

DEC-2027-002: set the WIP limit for Q1 2027. Options: (a) do nothing: keep 6, so the referral scheme waits in Next until a package finishes; cost none, consequence a later referral start; (b) lower to 5 to protect onboarding (O2), moving the reporting dashboard refresh to Q2; cost a one-quarter delay to the dashboard; (c) raise to 8, the level WIP ran at for most of Q4, when outputs went unowned and a decision expired (operating rhythm record); cost the same risk again. Recommendation: (a), revisit at the March monthly review with flow evidence. Evidence: sections 4 and 8. Deadline: 12 January 2027. Owner: founder.

### 10. Open decisions and next actions

| # | Decision or action | Owner | What it unblocks | Status |
|---|---|---|---|---|
| 1 | Score Q4 OKRs from frozen figures | Each owning function lead | Section 3; summary | OPEN, due 5 Jan 2027 |
| 2 | Freeze Q4 figures; Verifier reconciles the pack | Finance manager; Verifier | Adoption; board pack | OPEN, due 5 Jan 2027 |
| 3 | Extract Q4 decision latency from the decision log | Executive Lead | Decision latency row | OPEN, at the freeze |
| 4 | Extract weekly WIP history for Q3 and Q4 | PM lead | Flow row; retrospective | OPEN, due 20 Dec 2026 |
| 5 | Devil's Advocate challenge of the frozen pack | Devil's Advocate | Adoption | OPEN |
| 6 | Tag agent costs to outcomes | Executive Lead | Section 5 | OPEN, due 31 Jan 2027 |
| 7 | Owner decision on DEC-2027-002 | Founder | Q1 WIP limit | PENDING approval, due 12 Jan 2027 |

## Common mistakes

- **Status theatre.** A QBR that lists activity and makes no decision has failed.
- **Explaining away misses.** Record why, then decide what changes; a missed key result is information, not blame.
- **Counting drafts as outcomes.** Cost per accepted outcome only counts what the rightful owner accepted.
- **Adding process as the fix.** Remove or merge first; add a check only when that fails.
- **Judging people.** Human performance belongs to People and a human, never the QBR pack.
- **Rescoring other functions' OKRs.** Record disagreement; the owning function scores.
- **Ignoring owner minutes.** If the owner spends more time each quarter, management by exception is not working.
