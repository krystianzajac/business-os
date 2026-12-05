# Project closure and handover record

Executes the Accept/handover and Close/benefits routes in `../ROUTES.md`. Implements ADR-029 (every finished output names its next owner and due date, or is final) and XFI-03 (PM closure is administrative, not delivery, billing eligibility, resolution or settlement). Uses `handoff`, `receiver_ack` and the task states in `../RECORDS.json`. Reads [PROJECT_CHARTER.md](PROJECT_CHARTER.md), [PLAN_AND_MILESTONE_TRACKER.md](PLAN_AND_MILESTONE_TRACKER.md), [RAID_LOG.md](RAID_LOG.md) and [CAPACITY_AND_WIP_BOARD_RULES.md](CAPACITY_AND_WIP_BOARD_RULES.md). Feeds [LESSONS_LEARNED.md](LESSONS_LEARNED.md).

## Purpose

Closure ends the project's temporary organisation without losing anything it produced. The record proves each deliverable was accepted against the criteria agreed at the start, by its rightful owner, from an exact revision; hands every output, open issue, asset and support duty to a named receiving owner who has agreed, with a due date for the next step; releases capacity that was verifiably not used; keeps the benefits window open with its owner; and captures lessons.

Programme evidence shows the failure this prevents. Finished work packages waited in draft because nobody owned the next step. Each looked done to its maker and invisible to everyone else. The handover table below allows no row without a next owner and due date, or an explicit FINAL with a reason.

Closure is administrative. It does not mean the outcome is achieved, an invoice may be raised, a customer issue is resolved or a contract is settled. Those belong to their owners and their evidence (XFI-03). The benefits owner reports the outcome separately, in its window.

## When to use (and when not)

Use it when:

- every work package is completed, cancelled with reason, or explicitly handed over as residual;
- the sponsor or Executive stops a project early (closure records partial delivery honestly);
- a phase of a programme ends and its outputs pass to BAU or another project.

Do not use it:

- to accept a single work package mid-project. Use the board's verified and completed states with evidence;
- to declare benefits achieved. The benefits owner does that later, from evidence;
- to waive a protected gate. The sponsor accepts closure but cannot waive Quality, Legal, Finance or Engineering controls.

## Inputs and evidence

| Input | Where it usually lives | Minimum useful amount |
|---|---|---|
| Charter acceptance criteria (original and current) | Charter, change history | Criteria per deliverable |
| Verification and domain acceptance evidence | Board, domain records | Exact revision and reference |
| Open RAID entries | RAID log | All not CLOSED |
| Capacity reservations | WIP board, resource owners | Status and remaining |
| Finance and contract status | Finance, Legal | Pointers only |
| Receiving owners | BAU function owners | Named and agreed |
| Benefits measure | Charter | Metric, baseline, target, window, owner |

## Template

### 1. Header

| Field | Value |
|---|---|
| Project | [PRJ ID] |
| Closure record revision | |
| Closure type | COMPLETE, PARTIAL, STOPPED |
| Original and final baseline | [BL IDs] |
| Sponsor | |
| Prepared by, date | |

### 2. Acceptance evidence

| Deliverable | Criteria (as agreed, BL ref) | Exact revision accepted | Independent verification ref | Domain acceptance by and ref | Recipient acknowledgement | State |
|---|---|---|---|---|---|---|

State: completed (verified, acknowledged, domain sign-off), partial (named gaps), rejected, cancelled. Acknowledgement is not acceptance; a hold blocks acceptance.

### 3. Handover (every output, issue, asset and duty)

| Item | Type (output, residual issue or outstanding defect, asset, support duty, document, customer training, handover information) | Receiving owner (agreed) | Next step | Due date | Or FINAL with reason | Receiver ack ref |
|---|---|---|---|---|---|---|

No row may be blank in both "next owner and due date" and "FINAL".

### 4. Delivery against baseline

| Milestone | Original baseline | Final approved baseline | Actual (accepted) | Variance to original |
|---|---|---|---|---|

Rebaselines: [count and CR IDs]. Predictability counts against the original.

### 5. Capacity and money

| Reservation or ref | Owner | Used | Verified unused | Released | Retained (unknown) |
|---|---|---|---|---|---|

Financial and contractual closure: [Finance and Legal pointers]. PM closure does not trigger invoices or settlement.

### 6. Benefits

| Metric | Baseline | Target | Window | Benefits owner (agreed) | First reading due |
|---|---|---|---|---|---|

### 7. Closure decision

Sponsor accepts closure: [authenticated reference, date]. Protected gates not waived: [list]. Lessons record: [LL IDs]. Board items archived with history: [yes].

### 8. Open decisions and next actions

| # | Decision or action | Owner | What it unblocks | Status (OPEN, PENDING approval, DONE) |
|---|---|---|---|---|

Each missing acceptance, receiving-owner agreement, capacity figure, benefits owner and pending decision, with an owner.

## How an agent runs it

1. **List every deliverable** from the current baseline and check each has verification and domain acceptance against the agreed criteria, for the exact revision. Missing evidence keeps the item open.
2. **If prerequisites are missing.** If any of these is missing (verification or domain acceptance evidence, the RAID log, a receiving owner's agreement, resource owners' used and unused figures, Finance and Legal pointers, a benefits owner), do not wait silently: draft the record with each gap marked Unknown or open and labelled assumptions where needed, and list each missing prerequisite in section 8 with the action, an owner and what it unblocks. If no independent verifier is available, record your own checks and list independent verification as a next action with an owner; self-review never closes an adoption gate. An assumption never stands in for an approval or an agreement: a missing acceptance or agreement keeps the item open and blocks closure, not drafting.
3. **Find every loose end**: open RAID entries, outputs not yet in use, documents, access, assets, support duties, outbound dependencies.
4. **Find a receiving owner for each**, and ask them in one message with the item, next step and proposed due date. Record their agreement; acknowledgement alone is not enough for a residual issue.
5. **Mark FINAL** only where nothing further is needed, with the reason.
6. **Reconcile capacity**: ask resource owners for used and verified unused quantities; release only verified unused; retain unknown.
7. **Point to Finance and Legal** for financial and contractual closure; never state that billing or settlement may proceed.
8. **Confirm the benefits owner** and the first reading date.
9. **Draft lessons** (LESSONS_LEARNED.md) from the status history, RAID and change requests.
10. **Put closure to the sponsor** as one decision.
11. **What the agent may do alone.** Assemble evidence, list loose ends, request receiving owners and record agreements, propose FINAL with reasons, reconcile capacity records from owners' figures, draft lessons, archive board items with history after the sponsor's decision.
12. **What the agent may not do alone.** Accept deliverables; close with a row lacking both next owner and FINAL; release capacity not verified unused; declare benefits achieved; trigger invoices; waive a gate; delete board history.
13. **Decisions that stay with humans.** Domain acceptance (domain owners); closure acceptance (sponsor); early stop (sponsor or Executive); benefits achievement (benefits owner, later).

## Quality checklist

A first draft must pass every draft quality item. Adoption gates stay open until the output is adopted, and nothing is used or published while any gate is open. A field marked Unknown, with how and from whom the answer will be obtained, passes draft quality; an invented value never does.

### Draft quality (a first draft must pass these)

- [ ] Every deliverable cites the exact revision and its verification and domain acceptance references, or is marked partial, rejected or cancelled, or the missing evidence is listed as a next action; the closure type matches the deliverable states.
- [ ] Every handover row has a proposed receiving owner and due date, or FINAL with a reason.
- [ ] Every open RAID entry is listed against a handover row or as closed with its owner.
- [ ] For external delivery: objective delivery evidence, customer training and usable handover information recorded; a post-delivery feedback request is owned by the relationship owner or CX, with a named owner for acting on it; administrative completion is not recorded as customer acceptance. For internal delivery, this is stated.
- [ ] Delivery is reported against the original baseline, with rebaselines counted and variance in stated units.
- [ ] Only verified unused capacity is shown as released; unknown is retained.
- [ ] Closure makes no claim about billing, resolution or settlement; Finance and Legal are pointers only.
- [ ] A benefits owner, window and first reading date are proposed.
- [ ] Lessons are drafted.
- [ ] Missing prerequisites, pending approvals and open questions are listed under "Open decisions and next actions", each with an owner.

### Adoption gates (before the output is used or published)

- [ ] Independent verification and domain acceptance are recorded by their owners for every completed deliverable.
- [ ] Every receiving owner has agreed the item and due date (acknowledgement alone is not enough for a residual issue).
- [ ] Resource owners have confirmed used and verified unused quantities before any release.
- [ ] The benefits owner has agreed the metric, window and first reading date.
- [ ] Sponsor's closure acceptance is authenticated; no protected gate was waived.

## Worked example

*Fictional example. Fernhill and all roles, figures, dates and references below are invented for illustration.*

### 1. Header

PRJ-2026-05 Support macros refresh (WP-131). Closure record revision 1. Closure type: PARTIAL (one deliverable not delivered, handed over as a residual issue). Baselines: BL-05.1 original, BL-05.1 final. Sponsor: CX lead. Prepared by PM Lead agent, 4 Dec 2026.

### 2. Acceptance evidence

| Deliverable | Criteria | Revision | Verification | Domain acceptance | Ack | State |
|---|---|---|---|---|---|---|
| 42 revised macros | Tone rules met; links valid; tested on 10 tickets each (BL-05.1) | Helpdesk macro set rev 7 | Shared reviewer agent, VER-2026-118 | CX lead, 4 Dec (CX-ACC-204) | Support team lead (CX-ACK-311) | completed |
| Macro usage guide | One page, linked from helpdesk (BL-05.1) | Guide rev 3 | VER-2026-118 | CX lead, 4 Dec (CX-ACC-204) | Support team lead (CX-ACK-312) | completed |
| Billing-dispute macros (5) | Wording cleared by Finance (BL-05.1) | not delivered | n/a | n/a | n/a | partial: Finance wording pending |

Not external delivery: the outputs are internal support tools, so the external delivery items do not apply.

### 3. Handover

| Item | Type | Receiving owner | Next step | Due | Or FINAL | Ack |
|---|---|---|---|---|---|---|
| Macro set rev 7 | output | CX lead (BAU) | Monthly review in CX scorecard | 8 Jan 2027 | | CX-ACK-311 |
| Macro usage guide | document | Support team lead | Add to new starter onboarding | 18 Dec 2026 | | CX-ACK-312 |
| Billing-dispute macros (RAID I-05-03) | residual issue | CX lead with Finance and operations manager | Finance clears wording; CX publishes | 15 Jan 2027 | | CX-ACK-313 (CX lead agreed); FIN-ACK-077 (Finance and operations manager agreed) |
| Ticket sample used in testing | document | | | | FINAL: anonymised, retained 90 days by retention policy, no further use | |
| Project board column | asset | | | | FINAL: archived with history | |
| Import error macros | output (outbound to PRJ-2026-07) | CX lead via WP-137 | Extend for import errors | 22 Jan 2027 | | DEP-07-05 |

### 4. Delivery

| Milestone | Original | Final | Actual | Variance |
|---|---|---|---|---|
| Macros accepted | 27 Nov 2026 | 27 Nov 2026 | 4 Dec 2026 | +5 business days |

RAID (log read 4 Dec 2026): one entry open, I-05-03 billing-dispute wording, handed over as the residual issue row; all others CLOSED by their owners.

Rebaselines: none. Cause of variance: review waited 4 business days in the Engineering lead's queue for a link-checking script; logged as a lesson.

### 5. Capacity

| Reservation or ref | Owner | Used | Verified unused | Released | Retained (unknown) |
|---|---|---|---|---|---|
| CAP-2026-027 CX contractor hours (40 reserved) | CX lead | 34 | 6 (CX lead confirmed, 4 Dec) | 6 | 0 |

Financial and contractual closure: contractor hours are paid by Finance under the contractor's terms (Finance record pointer only); PM closure triggers no invoice or payment.

### 6. Benefits

| Metric | Baseline | Target | Window | Owner | First reading |
|---|---|---|---|---|---|
| Median handling time per ticket | 14 min (Oct 2026, helpdesk) | 11 min | Jan and Feb 2027 | CX lead (agreed 4 Dec, CX-ACK-314) | 5 Feb 2027 |

### 7. Closure decision

CX lead accepted closure in the decision queue, 4 Dec 2026 (authenticated, PDL-05-006). No gate waived; the billing-dispute macros wait for Finance. Lessons LL-2026-011 and LL-2026-012. WP-131 completed; WIP slot freed for WP-135.

Honest gap: the support team lead first acknowledged the guide without agreeing the 18 December date. Acknowledgement is not agreement, so closure was put to the sponsor only after the date was agreed later on 4 December (CX-ACK-312).

### 8. Open decisions and next actions

| # | Decision or action | Owner | What it unblocks | Status |
|---|---|---|---|---|
| 1 | Finance clears billing-dispute macro wording; CX publishes | Finance and operations manager, then CX lead | Residual issue I-05-03, by 15 Jan 2027 | OPEN |
| 2 | First benefits reading | CX lead | Benefits evidence, 5 Feb 2027 | OPEN |

## Common mistakes

- **Closure as success.** Closure is administrative; the benefit is measured later by its owner.
- **Residual issues with no owner.** Partial delivery is fine when visible; unowned is not.
- **"Done" with no exact revision.** Accept a specific revision, not "the latest".
- **Releasing all reserved capacity.** Release only what is verified unused.
- **Implying billing.** Invoices follow contract triggers through Finance, not PM closure.
- **Deleting the board.** Archive with history; the next project learns from it.
- **FINAL without a reason.** Then nobody can tell final from forgotten.
