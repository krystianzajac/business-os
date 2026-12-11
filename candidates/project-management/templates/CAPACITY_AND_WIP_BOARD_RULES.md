# Capacity and WIP board rules

Executes the Plan/reserve and Portfolio routes in `../ROUTES.md`. Implements ADR-028 (WIP is counted as owned work packages in an open state; Executive sets the limit, PM enforces it when work starts), common XFI-01 and XFI-04, and the `capacity`, `graph_node` and `task_states` records in `../RECORDS.json`. The limit itself comes from Executive (`../../executive-management/templates/OPERATING_RHYTHM.md`). Used by [PLAN_AND_MILESTONE_TRACKER.md](PLAN_AND_MILESTONE_TRACKER.md) and [WEEKLY_STATUS_REPORT.md](WEEKLY_STATUS_REPORT.md).

## Purpose

These rules make the existing board tell the truth about how much work is open, who can actually do it, and what is waiting. They fix four things: the **unit** WIP is counted in, the **start gate** where the limit is enforced, how **capacity reservations** are recorded and released, and how **review capacity** is counted so review does not become a hidden queue.

Programme evidence shows why each rule exists. WIP ran far above its cap because the limit was reported but not enforced at the moment work started. Review became a sequential bottleneck because one reviewer was assumed to be infinite. Finished work waited because the board had no field for who takes the next step. And a status page stayed green because work waiting on another function sat in an "in progress" column. The rules below close each gap at the board, where the work is.

This is a rules sheet for the board the business already uses. It creates no new tool.

## When to use (and when not)

Use it:

- at installation, to map the existing board's columns and fields to the states in `../RECORDS.json`;
- every time someone wants to start a work package (the start gate);
- when a capacity reservation is requested, confirmed, converted, expires or is cancelled;
- weekly, to count WIP and review queue for the status report and Executive's Monday review.

Do not use it:

- to set or change the WIP limit. Executive sets it; PM proposes evidence;
- to measure individual people. WIP is counted per work package and team, never as personal surveillance (`../WHY_THIS_PLAYBOOK_EXISTS.md`);
- to reallocate a resource owner's people. Resource owners reallocate; PM records.

## Inputs and evidence

| Input | Where it usually lives | Minimum useful amount |
|---|---|---|
| WIP limit and tolerances | Executive strategic baseline | Current value and revision |
| Board columns, fields and automations | Board configuration | Full list, with trigger effects tested |
| Open work packages and owners | Board | Live read |
| Capacity reservations | Resource owners | ID, quantity, window, status, expiry |
| BAU and incident cover | Function owners | Reserved share per team |
| Reviewers and their review load | Function owners, board | Named reviewers, open reviews |

## Template

### 1. State mapping (board column to record state)

| Board column or label | Record state | Counts as open WIP? | Counts as waiting? | Rule |
|---|---|---|---|---|
| Backlog, To do | proposed (ready only if proven) | No | No | |
| Ready | ready | No | No | All ready conditions met |
| In progress | running | Yes | No | Next step sits with the execution owner |
| Blocked | blocked | Yes | Yes | Cause and owner of the blocker recorded |
| In review | in_review | Yes | Yes | Reviewer named; counts against review queue |
| Waiting for decision | awaiting_authority | Yes | Yes | Decision ID recorded |
| Verified, Done (no acceptance yet) | verified | Yes | Yes, until next owner set | Next owner and due date, or FINAL |
| Accepted | completed | No | No | Evidence and required acknowledgement |
| Cancelled | cancelled | No | No | History kept |

**Waiting rule.** A package counts as waiting whenever its next step sits with anyone other than its execution owner: a reviewer, a decision, another function, a supplier or a customer. The column label does not decide this; the field "next step with" does. Work waiting on another function is waiting, even if the column says "in progress".

### 2. WIP counting

- Unit: one owned work package in an open state (running, blocked, in_review, awaiting_authority, verified without next owner). Tasks inside a package are not counted separately.
- Scope: portfolio Now, per BASE revision; per team if Executive sets team limits.
- Count includes BAU change work that occupies the same team; reserved BAU and incident cover is subtracted from capacity, not ignored.

| Date | Limit (BASE ref) | Open WIP | Of which waiting | Over by | Action |
|---|---|---|---|---|---|

### 3. Start gate (enforced when work starts)

A package may move to running only if all are true:

1. Open WIP is below the limit, or a package finishes at the same moment (one in, one out), or an Executive displacement decision names it.
2. It is ready: verified predecessors, owner acknowledgement, firm unexpired capacity, current policy, no relevant hold.
3. Its reviewer is named and the review queue for that reviewer is within its limit at the forecast review date.
4. It has a next owner for its output, or the output is marked final.

If any is false, the package stays ready or proposed and the reason is recorded. No exceptions by urgency alone; urgency goes to Executive as a decision.

### 4. Capacity reservations (XFI-01)

| CAP ID | Resource owner | Skill or team | Window | Quantity and unit | Project or WP | Status | Remaining | Expiry | Source revision |
|---|---|---|---|---|---|---|---|---|---|

Status values: available, conditional, firm, partially_converted, expired, cancelled, unknown. Only firm, unexpired capacity with remaining quantity supports a promise. Release only verified unused quantity; unknown is retained. Acknowledgement of a request is not capacity.

### 5. Review capacity

| Reviewer | Packages reviewable (skills) | Review queue limit | Open reviews | Median wait (business days, last 4 weeks) | Backup reviewer |
|---|---|---|---|---|---|

Rules: every package names a reviewer at start; no reviewer holds more open reviews than the limit; independent packages are reviewed in parallel by different reviewers where skills allow; a reviewer never reviews their own work.

### 6. Finished-but-unowned check

Every verified output has a next owner and due date, or FINAL with a reason (ADR-029). Daily sweep lists any without; within one business day the PM Lead names a next owner from existing owners within mandate, or raises one decision.

### 7. Open decisions and next actions

| # | Decision or action | Owner | What it unblocks | Status (OPEN, PENDING approval, DONE) |
|---|---|---|---|---|

Each missing input (WIP limit revision, reservation confirmation, reviewer, backup, untested automation), pending approval and open question, with an owner.

## How an agent runs it

1. **Map the board.** Read every column, label and automation. Fill section 1. Test what each automation triggers in a test space; an automation that sends messages, purchases or releases blocks agent writes until proven (`../DEPLOYMENT.md`).
2. **If prerequisites are missing.** If any of these is missing (the current WIP limit and BASE revision from Executive, board access or a test space, resource owner confirmations, named reviewers and backups, review queue limits), do not wait silently: proceed with labelled assumptions in their place (for example "limit assumed 6 from BASE-2026.3, revision not confirmed"), and list each missing prerequisite in section 7 with the action, an owner and what it unblocks. An automation not yet tested is recorded as Unknown effect, and agent writes stay blocked until it is proven. If no independent reviewer is available, record your own challenge notes and list independent review as a next action with an owner; self-review never closes an adoption gate. An assumption never stands in for an approval or a confirmation: a missing limit, reservation or agreement blocks a start or a promise, not drafting.
3. **Add two fields** if the board allows, with the owner's agreement: "next step with" and "next owner and due date". Where it does not, keep them in the item description in a fixed format.
4. **Count daily** in the exception sweep: open WIP, waiting, review queue per reviewer, finished-but-unowned. Stay silent when clean.
5. **Run the start gate** whenever a start is requested or detected. Detected starts that bypassed the gate are reported as exceptions, not reversed by the agent.
6. **Record reservations** only from the resource owner's confirmation. Track expiry and conversions; ask the owner before expiry.
7. **Report weekly** the counts and trend to the status report and Executive's review.
8. **What the agent may do alone.** Count; run the start gate and hold a start that fails it; record reservations from owner confirmations; name a next owner from existing owners within mandate; flag over-limit and over-queue states; propose a second reviewer.
9. **What the agent may not do alone.** Change the WIP limit or review queue limit; start work over the limit; assert or release capacity; reassign people; stop running work (that is a displacement decision); change board automations.
10. **Decisions that stay with humans.** WIP limit and tolerances (Executive); displacement of running work (Executive); capacity allocation (resource owners); review queue limits (function owners, proposed by PM).

## Quality checklist

A first draft must pass every draft quality item. Adoption gates stay open until the output is adopted, and nothing is used or published while any gate is open. A field marked Unknown, with how and from whom the answer will be obtained, passes draft quality; an invented value never does.

### Draft quality (a first draft must pass these)

- [ ] Every board column maps to one record state.
- [ ] Waiting is determined by where the next step sits, not by column.
- [ ] WIP is counted in owned work packages in an open state, against the current BASE limit (with its revision), or the limit is marked Unknown with a request to Executive.
- [ ] Verified packages without a next owner count as open and waiting.
- [ ] The start gate checks limit, readiness, reviewer and next owner, and each result is recorded with its date.
- [ ] Every reservation has a status, expiry, remaining quantity with its as-of date, and the reference of the resource owner's confirmation, or is marked requested or unknown.
- [ ] Review queue per reviewer is counted against a limit; any reviewer over the limit or without a backup is listed as a next action.
- [ ] Board automations are listed, each with its tested effect or marked Unknown with a test as a next action.
- [ ] No individual surveillance measure is recorded.
- [ ] Missing prerequisites, pending approvals and open questions are listed under "Open decisions and next actions", each with an owner.

### Adoption gates (before the output is used or published)

- [ ] Every reservation relied on for a promise or a start is confirmed firm by its resource owner.
- [ ] Every automation that sends messages, purchases or releases is proven in a test space before agent writes are enabled.
- [ ] Review queue limits are agreed by the function owners, and every reviewer has a named backup.
- [ ] The board owner has agreed the state mapping and the two added fields.

## Worked example

*Fictional example. Fernhill and all roles, figures, dates and references below are invented for illustration.*

### 1. State mapping (extract)

| Board column or label | Record state | Counts as open WIP? | Counts as waiting? | Rule |
|---|---|---|---|---|
| Doing | running | Yes | Only if "next step with" names someone other than the execution owner | First line of description gives "next step with" |
| Awaiting sign-off | in_review | Yes | Yes | Reviewer named |

Automations (tested in the test board, 20 Nov 2026): "move to Done notifies the channel" posts internally only; "move to Done closes linked tickets" was not yet tested and is recorded as Unknown effect, so agent moves to Done stay blocked (action 4).

### 2. WIP counting (source: board count in the daily sweep, each date)

| Date | Limit | Open WIP | Of which waiting | Over by | Action |
|---|---|---|---|---|---|
| 23 Nov 2026 | 6 (BASE-2026.3) | 8 | 4 | 2 | Executive Lead raised DEC-2026-052 |
| 30 Nov 2026 | 6 | 6 | 3 | 0 | WP-124 and WP-130 moved to Next (DEC-2026-052) |
| 4 Dec 2026 | 6 | 5 | 2 | 0 | WP-131 accepted; one slot free |
| 7 Dec 2026 | 6 | 6 | 2 | 0 | WP-135 started through the gate |

Before these rules, the board showed 3 items "waiting". Counting by "next step with" found 4 on 23 November: WP-138's predecessor wording sat with Legal but was in the "in progress" column.

### 3. Start gate, 30 Nov 2026: WP-135 guided import engine

1. WIP 6 of 6 after DEC-2026-052: **fail**.
2. Ready: predecessors none; owner acknowledged; CAP-2026-031 conditional: **fail**.
3. Reviewer: CTO proposed, pending the review split (PDL-07-002): **fail**.
4. Next owner of output: CX lead for WP-137: pass.

Held in Ready. Recorded: "Starts when a Now package completes; WP-131 forecast 4 Dec." On 1 Dec PDL-07-002 named the CTO as reviewer (queue 1 of 2). On 4 Dec WP-131 was accepted (WIP 5 of 6). On 7 Dec the Engineering lead confirmed CAP-2026-031 firm, the gate was rerun and all four checks passed, and WP-135 started.

### 4. Capacity reservations

Remaining quantities as of 7 Dec 2026.

| CAP ID | Resource owner | Team | Window | Quantity | WP | Status | Remaining | Expiry | Source revision |
|---|---|---|---|---|---|---|---|---|---|
| CAP-2026-031 | Engineering lead | Engineering | 7 Dec 2026 to 22 Jan 2027 | 20 days | WP-135 | firm | 20 days | 22 Jan 2027 | Engineering lead confirmation, 7 Dec 2026 |
| CAP-2026-034 | CTO | Review | 13 to 15 Jan 2027 | 3 days | WP-135 (review stage) | conditional | 3 days | 8 Jan 2027 (confirm by) | CTO reply "likely available", 1 Dec 2026; not a promise (action 3) |
| FIN-RES-022 | Finance and operations manager | Contractor | Dec 2026 | £6,000 | WP-136 | firm (Finance ref, not copied) | Unknown: held in the Finance record; PM asks Finance before relying on it | 31 Dec 2026 | Finance reservation record, revision as given there |

### 5. Review capacity

As of 30 Nov 2026; median wait in business days over the last 4 weeks (board).

| Reviewer | Packages reviewable | Queue limit | Open reviews | Median wait | Backup |
|---|---|---|---|---|---|
| Engineering lead | Engineering | 2 | 3 (over limit by 1) | 4.5 days | None: listed as action 2 |
| CTO | Engineering, security | 2 | 1 | 1 day | Engineering lead |

The Engineering lead was reviewer for every engineering package and also on the incident rota. Proposed to the Engineering lead and CTO: CTO reviews WP-135; independent packages reviewed in parallel. Accepted by both on 1 Dec (PDL-07-002). The Engineering lead's queue is still over its limit until one open review closes; no new package naming them as reviewer starts until then.

Honest gap: Fernhill's board has no "next step with" field; it is kept as the first line of each item's description, which the sweep parses. A malformed line is reported as unknown.

### 7. Open decisions and next actions

| # | Decision or action | Owner | What it unblocks | Status |
|---|---|---|---|---|
| 1 | Bring the Engineering lead's review queue within its limit of 2 | Engineering lead | Starts that name them as reviewer | OPEN |
| 2 | Name a backup reviewer for the Engineering lead | Engineering lead, with the CTO | Review capacity gate | OPEN |
| 3 | Confirm CAP-2026-034 firm or release it by 8 Jan 2027 | CTO | WP-135 review window | OPEN |
| 4 | Test "move to Done closes linked tickets" in the test board | PM Lead, with the board owner | Agent moves to Done | OPEN |
| 5 | Agree review queue limits of 2 | Engineering lead and CTO | Review capacity gate | PENDING approval |

## Common mistakes

- **Counting tasks.** WIP is work packages; ten tasks in one package are one item.
- **Reporting the limit instead of enforcing it.** The control is at start, not in the weekly chart.
- **Column equals state.** "In progress" while waiting on Legal is waiting.
- **Acknowledgement as capacity.** "Noted" is not a reservation.
- **Forgetting review.** A reviewer with three open reviews and an incident rota is the bottleneck.
- **Verified means done.** Verified without a next owner is still open work.
- **Stopping running work to obey the limit.** That is a displacement decision for Executive, not a PM action.
