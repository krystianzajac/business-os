# Dependency map across functions

Executes the cross-function parts of the Plan/reserve and Monitor/unblock routes and the Interfaces paragraph in `../ROUTES.md`. Each row is a `handoff` with a `receiver_ack` in `../RECORDS.json`. Feeds [PLAN_AND_MILESTONE_TRACKER.md](PLAN_AND_MILESTONE_TRACKER.md) (predecessors), [RAID_LOG.md](RAID_LOG.md) (dependency pointers) and [WEEKLY_STATUS_REPORT.md](WEEKLY_STATUS_REPORT.md) (waiting count).

## Purpose

Most project delay in a small business is not slow work; it is work waiting for another function. The dependency map lists every place where the project needs something from a function outside the execution owner's team, or gives something to one: what is needed, from whom, by when, in what form, whether the provider has accepted it, and how long it has been waiting.

It makes waiting visible. A status page that counts only the project's own work packages will stay green while the critical path waits on Legal, Finance or a release slot. Every row in this map with an unmet need-by date is waiting work, and the status report counts it.

It also keeps PM in its lane. PM coordinates dependencies; it never does another function's work, approves it, or contacts a customer or supplier on that function's behalf (`../CORE_RULES.md` rule 3, XFI-06).

## When to use (and when not)

Use it:

- when building the first plan, for every predecessor outside the project's own owners;
- when a function asks the project for something (an outbound dependency);
- in the daily sweep, for overdue acknowledgements and need-by dates;
- in portfolio review, to see which functions are bottlenecks across projects.

Do not use it:

- for dependencies inside one work package; its owner manages those;
- as a request channel. The request goes through the provider's own intake (their board, queue or route); this map points to it;
- to record another function's private details (contract terms, personal data, ledger entries). Record pointers and revisions only.

## Inputs and evidence

| Input | Where it usually lives | Minimum useful amount |
|---|---|---|
| Plan network with external predecessors | Plan tracker | Step IDs and need-by dates |
| Provider function's intake and owner | Function's board or queue | Named owner and request reference |
| What exactly is needed | Execution owner | Deliverable, revision, acceptance criteria |
| Provider's acknowledgement and answer | Provider's record | accepted, rejected, blocked or needs_clarification, with date |
| Provider's SLA or usual turnaround | Function playbook or owner | Business days |

## Template

### 1. Header

Project [PRJ ID]; map revision [DEPMAP-NN rev N] as of [date].

### 2. Dependency register

| DEP ID | Direction (in or out) | Provider function and owner | Receiver (WP and owner) | What is needed (deliverable, revision, criteria) | Provider request ref | Need-by | Provider ack (decision, date) | Promised date | Status | Days waiting | On critical path? | Next action, owner, due |
|---|---|---|---|---|---|---|---|---|---|---|---|---|

Status values: NOT_REQUESTED, REQUESTED, ACKNOWLEDGED (not accepted), ACCEPTED (provider will deliver by promised date), DELIVERED (received, not yet checked), MET (received and checked against criteria), BLOCKED, REJECTED, CANCELLED.

Days waiting counts business days from request (or need-by, if later requested) until MET. ACKNOWLEDGED is not ACCEPTED, and DELIVERED is not MET.

### 3. Function view (portfolio)

| Function | Open inbound dependencies (all projects) | Overdue | Oldest (days) | Critical-path count | Note |
|---|---|---|---|---|---|

### 4. Escalation ladder for a late dependency

1. Need-by minus 3 business days, not ACCEPTED: PM Lead asks the provider owner once, through their intake.
2. Need-by passed, not MET: RAID issue raised with the provider owner as issue owner; plan recomputed.
3. On critical path and 2 business days past need-by: one decision-ready item to the sponsor, or to Executive if a trade-off between functions is needed.

### 5. Open decisions and next actions

| # | Decision or action | Owner | What it unblocks | Status (OPEN, PENDING approval, DONE) |
|---|---|---|---|---|

Each dependency not yet requested or accepted, each provider owner or SLA not known, each escalation awaiting a decision, with an owner.

## How an agent runs it

1. **Extract dependencies** from the plan: every predecessor whose owner is outside the project, and every output another function is waiting for.
2. **If prerequisites are missing.** If any of these is missing (a current plan network, a provider function's intake or named owner, a precise need from the execution owner, the provider's SLA), do not wait silently: record the row with labelled assumptions or Unknown in its place (for example "SLA Unknown: ask the CTO"), keep its status NOT_REQUESTED until the request is made, and list each missing prerequisite in section 5 with the action, an owner and what it unblocks. If no independent reviewer is available, record your own challenge notes (for example, which reviews may be hidden inside work packages) and list independent review as a next action with an owner; self-review never closes an adoption gate. An assumption never stands in for a provider's answer: an unrequested or unaccepted dependency blocks the step that needs it, not drafting.
3. **Define each need precisely**: deliverable, revision, acceptance criteria, need-by date. A vague need ("Legal to look at it") is rejected back to the execution owner to sharpen.
4. **Request through the provider's intake.** Record the request reference. Never send a request through a personal channel or a customer-facing one.
5. **Record the provider's answer** from their record: accepted, rejected, blocked or needs_clarification, with the date and promised date. An acknowledgement alone stays ACKNOWLEDGED.
6. **Check delivery** against the criteria before marking MET; ask the receiver to confirm.
7. **Sweep daily**: dependencies within three days of need-by not ACCEPTED, past need-by not MET, and ACKNOWLEDGED rows older than the provider's SLA. Apply the escalation ladder once per step; do not chase repeatedly.
8. **Feed the plan and status.** Recompute the critical path on any change; report waiting counts and oldest age.
9. **What the agent may do alone.** Extract, define and record dependencies; request through intakes in SHADOW or within the board write scope; record answers; run the sweep; raise RAID issues; prepare escalations.
10. **What the agent may not do alone.** Do or approve the provider's work; mark MET without the receiver's check; contact customers, suppliers or external advisers; move another function's priorities; treat an acknowledgement as acceptance.
11. **Decisions that stay with humans.** Trade-offs between functions (Executive); the provider's own acceptance and priority (provider owner); any external contact (relationship owner).

## Quality checklist

A first draft must pass every draft quality item. Adoption gates stay open until the output is adopted, and nothing is used or published while any gate is open. A field marked Unknown, with how and from whom the answer will be obtained, passes draft quality; an invented value never does.

### Draft quality (a first draft must pass these)

- [ ] Every external predecessor in the plan has a row, and every row maps to a plan step.
- [ ] Each need states deliverable, revision, criteria and need-by date.
- [ ] Each row has a provider request reference and request date in the provider's own system, or is NOT_REQUESTED with the request listed as a next action.
- [ ] Acknowledged, accepted, delivered and met are kept distinct, and each answer is taken from the provider's record with its date.
- [ ] Days waiting is calculated from the request date, not estimated.
- [ ] Critical-path dependencies are flagged, and the flag agrees with the plan's float.
- [ ] Every overdue row (past need-by, or promised after need-by) has a next action, owner and due date.
- [ ] No private records of another function are copied.
- [ ] Missing prerequisites, pending approvals and open questions are listed under "Open decisions and next actions", each with an owner.

### Adoption gates (before the output is used or published)

- [ ] Every row the plan relies on is ACCEPTED by its provider owner, with a promised date, in the provider's own record.
- [ ] Every row marked MET has the receiver's confirmation against the criteria.
- [ ] Every escalation that needs a trade-off between functions has a decision reference from the sponsor or Executive.

## Worked example

*Fictional example. Fernhill and all roles, figures, dates and references below are invented for illustration.*

### 2. Dependency register, PRJ-2026-07, DEPMAP-07 rev 4, as of 30 Nov 2026

| DEP ID | Dir | Provider | Receiver | What is needed | Request ref | Need-by | Ack | Promised | Status | Days waiting | Critical? | Next action |
|---|---|---|---|---|---|---|---|---|---|---|---|---|
Days waiting are business days from the request date to MET, or to 30 Nov for rows not yet MET.

| DEP ID | Dir | Provider | Receiver | What is needed | Request ref and date | Need-by | Ack | Promised | Status | Days waiting | Critical? | Next action |
|---|---|---|---|---|---|---|---|---|---|---|---|---|
| DEP-07-01 | in | Finance, Finance and operations manager | WP-136, Head of Product | Contractor reservation £6,000 | DEC-2026-050, FIN-RES-022, 20 Nov | 4 Dec | accepted 25 Nov | 25 Nov | MET (receiver confirmed 25 Nov) | 3 | No | none |
| DEP-07-02 | in | Engineering, Engineering lead | WP-135, Engineering lead | Firm engineering capacity, 20 days from start | CAP-2026-031, 19 Nov | 30 Nov | accepted 20 Nov, conditional on WIP slot | 7 Dec | ACCEPTED (promised after need-by) | 7 | Yes | Late against need-by: RAID I-07-02 raised; Engineering lead confirms firm when the slot opens, due 7 Dec |
| DEP-07-03 | in | IT, CTO | WP-135, Engineering lead | Security review of import file storage and retention | IT-REQ-088, 24 Nov | 11 Dec | acknowledged 24 Nov | none yet | ACKNOWLEDGED | 4 | Yes | Acknowledged longer than IT's usual 3 business days: PM Lead asks CTO once for accept or reject, due 2 Dec |
| DEP-07-04 | in | Legal, Legal owner | WP-138 and WP-135, Head of Growth and Engineering lead | Consent wording for emails; confirmation of processing basis for imported client lists | LEG-2026-041, 18 Nov | 18 Dec | accepted 20 Nov | 11 Dec | ACCEPTED | 8 | No: promised 5 business days before need-by (WP-138 float 10) | Wait; PM Lead rechecks 9 Dec |
| DEP-07-05 | out | PRJ-2026-07 (WP-137 owner) to CX | CX BAU, CX lead | Release notes and import error list for support | via WP-137, 19 Nov | 22 Jan | accepted 19 Nov | 22 Jan | ACCEPTED | 7 | Yes | none: on schedule |
| DEP-07-06 | in | GTM, Head of Growth | WP-138, Head of Growth | Approved claims for "import in minutes" message | GTM claims register CLM-031, 25 Nov | 4 Jan | rejected 27 Nov: claim not evidenced | n/a | REJECTED | n/a | No | Head of Growth rewrites copy without the claim, due 11 Dec |

### 3. Function view, 30 Nov 2026 (all Fernhill projects; source: every project's current dependency map)

| Function | Open inbound | Overdue | Oldest | Critical-path |
|---|---|---|---|---|
| Engineering (review) | 4 | 1 | 6 days | 2 |
| Legal | 3 | 0 | 8 days | 0 |
| IT | 1 | 0 | 4 days | 1 |
| Finance | 0 | 0 | n/a | 0 |

Reading: Engineering review is the cross-project bottleneck, not Legal, although Legal items are older. This fed the second-reviewer proposal (CAPACITY_AND_WIP_BOARD_RULES.md section 5).

Honest gap: DEP-07-03 was missed in the first plan because the security review was assumed to sit inside WP-135. It was added on 24 Nov after the Devil's Advocate asked who reviews storage of customers' personal data. It is on the critical path for M1, and the IT answer is still only an acknowledgement.

### 5. Open decisions and next actions

| # | Decision or action | Owner | What it unblocks | Status |
|---|---|---|---|---|
| 1 | IT accepts or rejects DEP-07-03 with a promised date | CTO | M1 and WP-135 storage design | OPEN, ask due 2 Dec |
| 2 | Confirm CAP-2026-031 firm when the slot opens (DEP-07-02) | Engineering lead | WP-135 start | OPEN, due 7 Dec |
| 3 | Rewrite WP-138 copy without the rejected claim (DEP-07-06) | Head of Growth | WP-138 emails | OPEN, due 11 Dec |

## Common mistakes

- **Acknowledgement treated as commitment.** "Got it" is ACKNOWLEDGED; only a promised date is ACCEPTED.
- **Delivered treated as met.** Check the deliverable against the criteria first.
- **Dependencies hidden inside work packages.** If another function must act, it is a row here.
- **Chasing by repetition.** One request, one reminder at the ladder step, then escalate.
- **PM doing the provider's work.** Drafting Legal's wording or IT's review is not coordination.
- **Copying private records.** Point to Legal's matter, Finance's reservation; never paste them.
- **No outbound rows.** What the project owes other functions can block them, and it belongs here too.
