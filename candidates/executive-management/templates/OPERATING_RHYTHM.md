# Operating rhythm

## Purpose

The operating rhythm is the company's management calendar: which reviews happen, how often, who attends, what each one decides, and how long it may take. It puts the loops in ../MASTER_PLAYBOOK.md (work engine) and route E05 in ../ROUTES.md into a working schedule with agendas.

The rhythm runs on management by exception. Clean items are not discussed; meetings exist only to make or unblock decisions, and every commitment made goes on the PM board with an owner and due date, or it was not made (../CORE_RULES.md rules 7 and 8). The rhythm is measured by what it costs the human owner, in minutes per week, against the outcomes it protects.

## When to use (and when not)

Use it when:

- installing Executive management for the first time, after the governance charter (GOVERNANCE_CHARTER.md);
- the owner's time on management is rising without better outcomes;
- decisions are expiring, outputs are waiting with no next owner, or WIP is over the limit;
- the quarterly retrospective (route E10) proposes removing or merging a meeting.

Do not use it:

- to add meetings for visibility. Reporting that changes no decision belongs in a written note or nowhere;
- to run a function's internal cadence (sprint planning, month-end close). Functions own those and the rhythm references them;
- to claim unattended operation. If no scheduler is qualified, every automated loop is marked NOT AUTOMATED and runs when a human starts it.

## Inputs and evidence

| Input | Where it usually lives | Minimum useful amount |
|---|---|---|
| Governance charter and decision queue location | GOVERNANCE_CHARTER.md, configuration | Current revision |
| PM board with open work packages | PM board | Live read |
| WIP limit and tolerances | Strategic baseline, configuration | Current values |
| Function cadences already running | Function leads | Name, day, owner |
| Owner's diary time on Executive items | Owner's own record | Four weeks for a baseline |
| Decision latency and expiries | Decision register | Last quarter |
| Scheduler and wake-mode evidence | Capability register (IT) | Per loop |

The WIP unit is an owned work package in an open state (ADR-028): Executive sets the limit in the baseline; PM enforces it when work starts. Count BAU, incident cover and scarce reviewers and approvers as capacity.

## Template

### 1. Calendar

| Loop | When | Length | Owner | Attendees | Automated? (scheduler ref or NOT AUTOMATED) | Output |
|---|---|---|---|---|---|---|
| Exception sweep | Daily, business days | 0 min if clean | Executive Lead | none | | Exception list or silence |
| Portfolio and decision review | Weekly | 30 min | Owner | Owner, Lead, function leads as needed | | Decisions, displacement, owner note |
| Scorecard and risk review | Monthly | 45 min | Owner | Owner, Lead, Finance | | Scorecard, risk changes, role review |
| Investor update | Monthly | written | Owner | | | BOARD_AND_INVESTOR_UPDATE.md |
| Quarterly business review and board | Quarterly | 2 hours plus board | Owner | Owner, leads, board | | QUARTERLY_BUSINESS_REVIEW.md, OKR scores |
| Retrospective and drill | Quarterly | 60 min | Owner | Owner, Lead, IT | | Lesson record, drill result |

### 2. Daily exception sweep (agent only)

Check, and stay silent when clean:

1. Stalled roles past the stall tolerance.
2. Verified outputs with no next owner or due date, or past due (ADR-029: every finished output names its next owner and due date, or is explicitly final).
3. Open owned work packages in Now above the WIP limit.
4. Review queue above its limit.
5. Decisions within two business days of deadline, or expired.
6. Drift beyond tolerance against the last approved baseline.

Resolve inside mandate where possible (assign a next owner, re-sequence within tolerance); otherwise add one decision-ready item to the queue.

### 3. Weekly agenda (30 minutes, decisions only)

| Minutes | Item | Input | Rule |
|---|---|---|---|
| 5 | Exceptions since last week | Sweep log | Only unresolved ones |
| 10 | Decision queue | Decision-ready items in deadline order | Each gets decide, defer with new date, or reject |
| 10 | WIP limit review | Open owned work packages in Now versus limit | Over limit: finish, stop or one displacement decision |
| 5 | Commitments check | New commitments made this week | On the board with owner and due date, or withdrawn |

Close with one short owner note (five lines or fewer) written by the Lead.

### 4. Monthly agenda (45 minutes)

| Minutes | Item | Input |
|---|---|---|
| 10 | Scorecard against baseline | Balanced scorecard (../MASTER_PLAYBOOK.md) with source, as-of, denominator |
| 10 | Forecast quality and cash | Finance forecast versus actual |
| 10 | Risk register changes | CORPORATE_RISK_REGISTER.md |
| 10 | Role performance against criteria | Role records (ROLE_ASSIGNMENT_RECORD.md) |
| 5 | AI effectiveness and human minutes | Cost per accepted outcome; owner minutes per week |

### 5. Quarterly agenda

OKR scoring (QUARTERLY_OKRS.md); strategy check against the one-pager; QBR pack; board meeting; retrospective; recovery drill (stale restore, revoked mandate, owner unavailable, compromised agent, scheduler outage); deputy and entity delegation review (OWNER_UNAVAILABILITY_CARD.md).

Process adoption check: for each critical process the owning function states whether it is documented, approved, in use, evidenced and effective, judged from a sample of real transactions plus at least one exception (Quality's internal audit and management review records where they exist; Executive does not audit again). Each gap gets an owner, a corrective action and a retest after the next procedure change, absence of the usual performer or peak period. A procedure nobody uses is restored or withdrawn by decision, never left to lapse.

Offering lifecycle check: each offering has a current introduce, retain or retire decision citing market evidence and lifetime cost, and each roadmap risk has a named contingency owner.

### 6. Human minutes per week

| Week | Owner minutes on Executive items | Of which waiting time | Decisions made | Decisions expired | Notes |
|---|---|---|---|---|---|

Definition: minutes the human owner spends reading, deciding or meeting on Executive items, from the owner's own record, with waiting time shown separately. Target set by the owner. Balance it against outcomes: falling minutes with rising expiries or a breached guardrail is not improvement.

### 7. Change log

Revision, change, reason, decision reference.

### 8. Open decisions and next actions

| # | Missing prerequisite, pending approval or open question | Owner | What it unblocks | Status (OPEN, PENDING approval, DONE) |
|---|---|---|---|---|

## How an agent runs it

1. **Inventory what exists.** List the meetings and cadences already running, with owner and purpose. Keep what works; do not add a parallel rhythm.
2. **If prerequisites are missing.** If any prerequisite is missing (the owner's diary, the capability register for schedulers, an approved WIP limit and tolerances, function cadences, or four weeks of owner minutes), do not wait silently: draft with labelled assumptions or Unknown in its place (a loop with no scheduler evidence is NOT AUTOMATED), and list each missing prerequisite under "Open decisions and next actions" with the action, an owner and what it unblocks. If no independent reviewer is available, record your own challenge notes and list independent review as a next action with an owner; self-review never closes an adoption gate. An assumption never stands in for an approval: a missing approval blocks use of the rhythm, not drafting.
3. **Check automation honestly.** For each loop, read the capability register. Without a qualified scheduler, mark the loop NOT AUTOMATED and name the human who starts it.
4. **Draft the calendar.** Fill sections 1 to 8, fitted to the owner's diary. Merge meetings whose decisions overlap.
5. **Set the measure.** Ask the owner to record minutes on Executive items for four weeks, or use an existing diary record, to set the baseline.
6. **Run the sweep.** Each business day (or when started), check the six exception types and stay silent when clean. Deduplicate: one item per decision across channels.
7. **Prepare each review.** Before every weekly review, freeze the decision queue in deadline order and the WIP count. Send nothing that needs no decision.
8. **Record commitments.** After each review, put every commitment on the PM board with owner and due date; write the owner note.
9. **What the agent may do alone.** Run the sweep; assign a next owner or re-sequence within tolerance; enforce the WIP limit by holding new starts; prepare agendas and notes; compute the minutes measure from the owner's record (E1 within mandate, E0 for drafts).
10. **What the agent may not do alone.** Approve displacement beyond mandate; change the WIP limit, tolerances or cadence; cancel a function's cadence; treat silence or an expired deadline as approval (an expired deadline holds the affected action); claim a loop is automated without scheduler evidence.
11. **Decisions that stay with the human owner.** The cadence itself and any change to it; the WIP limit and tolerances; the human minutes target; displacement beyond the Lead's mandate.
12. **Review the rhythm.** At the quarterly retrospective, propose the smallest fix: remove a meeting, shorten one, or add a check. Measure the effect next quarter.

## Quality checklist

A first draft must pass every draft quality item. Adoption gates stay open until the output is adopted, and nothing is used or published while any gate is open. A field marked Unknown, with how and from whom the answer will be obtained, passes draft quality; an invented value never does.

### Draft quality (a first draft must pass these)

- [ ] Every loop has an owner, attendees, a frequency, a length and a named output.
- [ ] Every loop says which scheduler runs it, or NOT AUTOMATED and who starts it.
- [ ] The weekly agenda is decisions only and fits in 30 minutes.
- [ ] The WIP review uses owned work packages in an open state as the unit.
- [ ] The sweep checks verified outputs for next owner and due date, or final.
- [ ] Every commitment from a review is on the board with owner and due date.
- [ ] Owner minutes per week has a baseline and target, or each is marked Unknown with how and from whom it will be obtained; waiting time is shown separately.
- [ ] The minutes measure is read alongside expiries and outcomes, not on its own.
- [ ] The quarterly adoption check and offering lifecycle check are scheduled, each with an owner and the evidence it will use (sampled transactions plus at least one exception; market evidence and lifetime cost).
- [ ] No new tracker or dashboard was created.
- [ ] Missing prerequisites, pending approvals and open questions are listed under "Open decisions and next actions", each with an owner.

### Adoption gates (before the output is used or published)

- [ ] The owner's authenticated decision approves the cadence, the WIP limit and tolerances, and the human minutes target.
- [ ] The owner minutes baseline rests on four weeks of the owner's own record.
- [ ] Any loop marked automated cites qualified scheduler evidence.
- [ ] The quarterly adoption check, once run, rests on sampled transactions and exceptions, not on a document existing or a task being ticked; each unused procedure has a restore or withdraw decision.
- [ ] Every offering has a current introduce, retain or retire decision with market evidence and lifetime cost; every roadmap risk has a contingency owner.

## Worked example

*Fictional example. Fernhill and all figures, decisions and references below are invented for illustration.*

### 1. Calendar

| Loop | When | Length | Owner | Attendees | Automated? | Output |
|---|---|---|---|---|---|---|
| Exception sweep | 07:00 business days | 0 min if clean | Executive Lead agent | None | NOT AUTOMATED until scheduler qualified; Head of Product starts the session at 08:30 meanwhile | Exception list in the Decisions list |
| Portfolio and decision review | Monday 09:30 | 30 min | Founder and CEO | Founder, Executive Lead agent, function leads as needed | NOT AUTOMATED: human meeting | Decisions, owner note |
| Scorecard and risk review | First Tuesday of the month | 45 min | Founder and CEO | Founder, Executive Lead agent, Finance manager | NOT AUTOMATED: human meeting | Scorecard, risk changes, role review |
| Investor update | By 10th working day | Written | Founder and CEO | None | NOT AUTOMATED: agent drafts when the founder asks; founder signs off | Update to about 20 investors |
| QBR and board | Second week after quarter end | 2 hours plus board | Founder and CEO | Founder, function leads, three directors | NOT AUTOMATED: human meetings | QBR pack, OKR scores |
| Retrospective and drill | Same week as QBR | 60 min | Founder and CEO | Founder, Executive Lead agent, engineering lead | NOT AUTOMATED: human meeting | Lesson record, drill result |

Honest gap: the sweep is a 07:00 loop on paper only. Until the scheduled runtime is qualified (RAR-2026-007), it runs late morning and misses overnight items.

### 3. Weekly review, Monday 30 November 2026

- Exceptions: two verified outputs with no next owner (pricing page copy; churn analysis). Lead assigned next owners within mandate before the meeting; reported, not discussed.
- Decision queue: DEC-2026-052 displacement to bring WIP from 8 to 6 (move the referral scheme and the pricing page test to Next). Founder decided: option B, authenticated in the decision queue. DEC-2026-057 landlord bundle wording: deferred to 7 December pending Legal view on claim FH-C-009.
- WIP: 8 against 6; after DEC-2026-052, 6. No new Now starts until a package finishes.
- Commitments, all on the board: Head of Growth to re-plan the referral scheme and pricing page test for January by 9 December (DEC-2026-052); Head of Growth to brief inside sales on the bundle, excluding the wording still with Legal, by 4 December.

Owner note: "WIP back to 6. Bundle wording waits for Legal. Nothing else needs you this week."

### 5. Quarterly checks

First process adoption check and offering lifecycle check: at the January 2027 QBR. Owners: each function lead states its critical processes from sampled transactions plus one exception (Quality's audit records where they exist); Head of Product brings the introduce, retain or retire decision for each offering with market evidence and lifetime cost.

### 6. Human minutes per week

| Week | Owner minutes | Waiting | Made | Expired | Notes |
|---|---|---|---|---|---|
| Oct 2026 average | 210 | Unknown: not captured in the owner diary before November; captured from w/c 23 Nov | 3 | 1 | Baseline from owner diary, four weeks |
| w/c 23 Nov | 140 | 25 | 4 | 0 | Weekly review moved to decisions only |
| w/c 30 Nov | 95 | 10 | 2 | 0 | Target 90 or fewer, set by the founder (DEC-2026-048) |

### 7. Change log

| Revision | Change | Reason | Decision reference |
|---|---|---|---|
| OR-2026.2 | Weekly review cut to decisions only, 30 minutes | Owner minutes 210 a week in October | DEC-2026-048 |

### 8. Open decisions and next actions

| # | Item | Owner | What it unblocks | Status |
|---|---|---|---|---|
| 1 | Qualify the scheduled runtime for the sweep (RAR-2026-007) | Engineering lead | Sweep marked automated | OPEN |
| 2 | First quarterly adoption and offering lifecycle checks | Function leads; Head of Product | Adoption gates for those checks | OPEN, due January 2027 QBR |

## Common mistakes

- **Status meetings.** If nothing is decided, send a note or nothing.
- **Pretending loops are automated.** A loop with no scheduler evidence is NOT AUTOMATED; say who starts it.
- **Counting tasks as WIP.** The unit is owned work packages in an open state; tasks inside a package do not count separately.
- **Ignoring BAU in capacity.** A team at its WIP limit on change work with full BAU is over capacity.
- **Commitments that never reach the board.** A promise made in a meeting and not recorded was not made.
- **Celebrating fewer owner minutes alone.** Fewer minutes with more expired decisions is worse, not better.
- **Adding a meeting to fix a failed meeting.** Remove or shorten first.
- **Reading silence as approval.** An expired deadline holds the action; it never approves it.
