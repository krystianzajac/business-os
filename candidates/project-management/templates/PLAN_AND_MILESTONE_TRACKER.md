# Plan and milestone tracker with critical path

Executes the Plan/reserve route and supports Monitor/unblock in `../ROUTES.md`. Implements the GRAPHS part of the work engine in `../MASTER_PLAYBOOK.md` and the `graph_node` record in `../RECORDS.json`. Takes its baseline from [PROJECT_CHARTER.md](PROJECT_CHARTER.md), its capacity from [CAPACITY_AND_WIP_BOARD_RULES.md](CAPACITY_AND_WIP_BOARD_RULES.md) and its cross-function links from [DEPENDENCY_MAP.md](DEPENDENCY_MAP.md). Feeds [WEEKLY_STATUS_REPORT.md](WEEKLY_STATUS_REPORT.md).

## Purpose

The plan says what must happen in what order, who owns each step, how long it is likely to take, and which chain of steps decides the finish date (the critical path). The milestone tracker compares three dates for every milestone and never merges them: the **original baseline** (frozen at charter ratification), the **current approved baseline** (changed only by an approved change request) and the **forecast** (today's best estimate from evidence). A fourth column, **actual**, is filled only from evidence of acceptance.

Keeping these apart is the whole point. A plan that overwrites the baseline with the forecast always looks on time. A plan that shows only a single date cannot say whether the project is late, re-planned or simply uncertain.

The plan lives on the existing board as work packages with dependencies, owners and dates. This template is the view and the method, not a second tracker.

## When to use (and when not)

Use it:

- after a charter is ratified, to build the first plan and confirm the baseline is achievable;
- every week before the status report, to refresh forecasts from evidence;
- whenever a dependency, capacity reservation, hold or decision changes (event-driven update);
- when a change request needs its schedule impact calculated.

Do not use it:

- to plan a function's internal tasks inside one work package. The function owns that, for example a sprint board in Coding;
- to show percentage complete. Use evidence states (proposed, ready, running, blocked, in review, verified, completed) from `../RECORDS.json`;
- for earned value, unless Finance actuals and a reliable baseline exist (`../ROUTES.md` optional modules).

## Inputs and evidence

| Input | Where it usually lives | Minimum useful amount |
|---|---|---|
| Ratified charter and baseline | Charter record | BL ID and milestone dates |
| Work packages, owners, criteria | Board | One item per package |
| Estimates (optimistic, likely, pessimistic) | Execution owners | Three-point per package |
| Dependencies within the project | Execution owners | Predecessor IDs |
| Cross-function dependencies | DEPENDENCY_MAP.md | Need-by date and acknowledgement |
| Capacity reservations | Resource owners, WIP board | Reservation ID, status, expiry |
| Calendar | Company calendar | Working days, closures, known absences |
| Holds and open decisions | Quality, decision logs | Current state |

Estimates come from the execution owner. An estimate the PM Lead writes for someone else is an assumption and is labelled so.

## Template

### 1. Plan header

| Field | Value |
|---|---|
| Project | [PRJ ID] |
| Plan revision | [PLAN-NN rev N], as of [date and time] |
| Original baseline | [BL-NN.1] |
| Current approved baseline | [BL-NN.N] and change request that set it |
| Working calendar | [days, closures] |
| Tolerance | [business days of slip allowed on committed milestones before RED; from Executive baseline or charter] |

### 2. Network (one row per work package or step)

| ID | Step | Owner | Predecessors | O / L / P (business days) | Capacity ref and status | Ready conditions | Early start | Early finish | Late finish | Float | Critical? | State | Evidence ref |
|---|---|---|---|---|---|---|---|---|---|---|---|---|---|

Ready requires verified predecessors, owner acknowledgement, firm unexpired capacity, current policy and no relevant hold (`../MASTER_PLAYBOOK.md` work engine).

### 3. Critical path

- Path: [IDs in order]
- Length (likely): [days]; finish [date]
- Pessimistic finish: [date] (sum of pessimistic on the path, or a stated method)
- Near-critical paths (float of two days or less): [IDs]
- Assumptions: [list, copied to RAID]

### 4. Milestone tracker

| Milestone | Original baseline | Current approved baseline | Forecast | Actual (accepted, with evidence) | Variance to current baseline | Variance to original | Confidence | Evidence ref |
|---|---|---|---|---|---|---|---|---|

Variance is in business days. Confidence is HIGH (forecast on evidence fresher than seven days, firm capacity), MEDIUM (some conditional capacity or open dependency) or LOW (critical-path evidence stale or missing). Missing evidence makes the forecast UNKNOWN, not on time.

### 5. Recovery options (when forecast is past current baseline)

| Option | Effect on finish | Cost and risk | Within PM mandate? | Who decides |
|---|---|---|---|---|

### 6. Open decisions and next actions

| # | Missing prerequisite, pending approval or open question | Owner | What it unblocks | Status (OPEN, PENDING approval, DONE) |
|---|---|---|---|---|

## How an agent runs it

1. **Build the network** from board items and owners' estimates. Ask each owner for optimistic, likely and pessimistic durations and predecessors in one message.
2. **If prerequisites are missing.** If any of these is missing (a ratified charter and baseline, an owner's three-point estimate, a capacity reservation, the working calendar, or a cross-function need-by date), do not wait silently: proceed with labelled assumptions in their place (an estimate you write for an owner is an assumption), and list each missing prerequisite under "Open decisions and next actions" (section 6), with the action, an owner and what it unblocks. A step resting on an assumption lowers forecast confidence; missing critical-path evidence makes the forecast UNKNOWN. If no independent reviewer is available, record your own challenge notes and list independent review as a next action with an owner; self-review never closes an adoption gate. An assumption never stands in for an approval: a missing approval blocks use, not drafting.
3. **Check the graph.** Detect cycles and dangling dependencies (a predecessor that does not exist or has no owner). Either blocks the affected steps until fixed.
4. **Attach capacity.** For each step, link the reservation ID and its status. Conditional or expired capacity cannot make a step ready; it can be planned, marked so.
5. **Calculate.** Forward pass for early start and finish on the working calendar; backward pass from the current baseline end milestone for late finish; float is late finish minus early finish. The critical path is the chain with zero or least float. Show the pessimistic finish beside the likely one.
6. **Compare to baseline.** Fill the milestone tracker with all three dates. Never change baseline columns from this template.
7. **Find recovery options** inside mandate first: re-sequence, fast-track (overlap steps with stated rework risk), or move non-critical work out of the critical resource's way. Crashing (adding people or money) and descoping need their owners or a change request.
8. **Refresh weekly and on events.** Re-read evidence, update forecasts, recompute the path, and record the plan revision. A forecast older than seven days on the critical path drops confidence to LOW.
9. **What the agent may do alone.** Build and recompute the plan, record owners' estimates, flag cycles and stale evidence, re-sequence within the current baseline and tolerance where the affected owners agree, propose recovery options.
10. **What the agent may not do alone.** Change either baseline; assert capacity; commit a date externally; set an owner's estimate; mark a milestone actual without acceptance evidence; crash or descope.
11. **Decisions that stay with humans.** Baseline changes (sponsor, and Executive where beyond tolerance or affecting company key results); added spend (Finance); descoping protected criteria (domain owner).

## Quality checklist

A first draft must pass every draft quality item. Adoption gates stay open until the output is adopted, and nothing is used or published while any gate is open. A field marked Unknown, with how and from whom the answer will be obtained, passes draft quality; an invented value never does.

### Draft quality (a first draft must pass these)

- [ ] Every step has one owner, predecessors and a three-point estimate; an estimate not given by that owner is marked assumption.
- [ ] No cycles or dangling dependencies.
- [ ] Every step on the critical path has a capacity reference with status and expiry (or Unknown with who will confirm it).
- [ ] Original baseline, current approved baseline, forecast and actual are separate columns.
- [ ] No actual date without acceptance evidence.
- [ ] The critical path and float are calculated on the working calendar, with closures, and the arithmetic checks.
- [ ] Pessimistic finish is shown, not only the likely one.
- [ ] Every forecast cites evidence with as-of; stale critical-path evidence lowers confidence.
- [ ] Recovery options say who decides and whether they are within mandate.
- [ ] Plan revision and as-of are recorded, and every forecast shown belongs to that revision.
- [ ] Missing prerequisites, pending approvals and open questions are listed under "Open decisions and next actions", each with an owner.

### Adoption gates (before the output is used or published)

- [ ] Every estimate is the execution owner's own figure, confirmed by that owner.
- [ ] Every recovery option taken outside the PM Lead's mandate has its decider's authenticated decision; one inside mandate has the affected owners' recorded agreement.
- [ ] Any baseline change behind the current approved baseline column cites an approved change request.

## Worked example

*Fictional example. Fernhill and all roles, figures, dates and references below are invented for illustration.*

### 1. Header

PRJ-2026-07 Guided onboarding; PLAN-07 rev 3, as of 7 Dec 2026 09:00. Original baseline BL-07.1 (charter, 23 Nov). Current approved baseline BL-07.1 (no change approved yet). Calendar: Monday to Friday; office closed 24 Dec 2026 to 1 Jan 2027. Tolerance: 5 business days on M4 before RED (BASE-2026.3).

### 2. Network

Estimates: each execution owner's three-point figures (board items, 20 Nov, re-confirmed 4 Dec). Late finish is calculated backwards from the current baseline end milestone (M4, 29 Jan); float is late finish minus early finish in business days, so a negative float is the slip the path must recover.

| ID | Step | Owner | Predecessors | O / L / P | Capacity ref, status, expiry | Early start | Early finish | Late finish | Float | Critical? | State | Evidence ref |
|---|---|---|---|---|---|---|---|---|---|---|---|---|
| A | WP-135a import design | Engineering lead | None in project (WP-112 research summary verified 18 Nov) | 4 / 5 / 7 | CAP-2026-031, firm from 7 Dec, expires 22 Jan | 7 Dec | 11 Dec | 9 Dec | -2 | Yes | running | Board WP-135, 7 Dec |
| B | WP-135b engine build | Engineering lead (Coding agents) | A; DEP-07-03 IT review (need-by 11 Dec) | 12 / 15 / 20 | CAP-2026-031, firm, expires 22 Jan | 14 Dec | 12 Jan | 8 Jan | -2 | Yes | proposed | Board WP-135, 7 Dec |
| C | WP-135c independent verification | CTO | B | 2 / 3 / 5 | CAP-2026-034, conditional, confirm by 8 Jan | 13 Jan | 15 Jan | 13 Jan | -2 | Yes | proposed | Capacity record, 7 Dec |
| D | WP-136 import templates | Head of Product (contractor) | A | 6 / 8 / 10 | FIN-RES-022, firm, expires 31 Dec | 14 Dec | 23 Dec | 20 Jan | 13 | No | proposed | Board WP-136, 4 Dec |
| E | WP-137 help and macros | CX lead | C | 4 / 5 / 6 | CX lead confirmation for 18 to 22 Jan, firm, expires 22 Jan (board WP-137, 3 Dec) | 18 Jan | 22 Jan | 20 Jan | -2 | Yes | proposed | Board WP-137, 3 Dec |
| F | WP-138 email sequence | Head of Growth | A, DEP-07-04 Legal wording | 3 / 5 / 6 | Head of Growth confirmation for 4 to 8 Jan, firm (board WP-138, 3 Dec) | 4 Jan (first confirmed day) | 8 Jan | 20 Jan | 8 | No | blocked (Legal) | Dependency map, 7 Dec |
| G | WP-139 staged rollout | Engineering lead | C, D, E, F | 5 / 7 / 9 | CAP-2026-031 extension to 2 Feb requested 7 Dec; conditional until confirmed | 25 Jan | 2 Feb | 29 Jan | -2 | Yes | proposed | Capacity record, 7 Dec |

### 3. Critical path

A, B, C, E, G: 35 business days likely; finish 2 Feb 2027, float -2 against the 29 Jan baseline. Pessimistic: 47 business days, finish 18 Feb 2027. Near-critical: none. Assumptions: CTO verification capacity becomes firm by 8 Jan (A-07-02); no Legal change to import data handling (A-07-03).

### 4. Milestone tracker

Before recovery (PLAN-07 rev 3, 7 Dec 09:00):

| Milestone | Original baseline | Current baseline | Forecast | Actual | Variance to current | Variance to original | Confidence | Evidence ref |
|---|---|---|---|---|---|---|---|---|
| M1 Import design agreed | 4 Dec 2026 | 4 Dec 2026 | 11 Dec 2026 | | +5 | +5 | HIGH | Board WP-135, 7 Dec |
| M2 Engine verified | 8 Jan 2027 | 8 Jan 2027 | 15 Jan 2027 | | +5 | +5 | MEDIUM (CTO capacity conditional) | Capacity record, 7 Dec |
| M3 Help and macros accepted | 15 Jan 2027 | 15 Jan 2027 | 22 Jan 2027 | | +5 | +5 | MEDIUM | Board WP-137, 3 Dec |
| M4 Live for 100% of new sign-ups | 29 Jan 2027 | 29 Jan 2027 | 2 Feb 2027 | | +2 | +2 | MEDIUM | Capacity record, 7 Dec |

Cause: WP-135 could not start until a WIP slot opened (WP-131 completed 4 Dec); the baseline assumed 30 Nov. The original baseline had 3 days of float before the 29 Jan milestone; the one-week (5 business day) delay consumed it and left float of -2.

### 5. Recovery options

| Option | Effect | Cost and risk | Within mandate? | Who decides |
|---|---|---|---|---|
| R1 Fast-track E: CX drafts articles from the release candidate from 13 Jan, one-day delta check after C | M3 19 Jan, M4 28 Jan (float 1) | About 1 day CX rework if screens change | Yes, if CX lead agrees; no baseline change | CX lead and PM Lead |
| R2 Shorten rollout to 5 days (5%, then 100%) | M4 29 Jan | Less time to catch import errors at 25% | No: changes Engineering's stop criteria | Engineering lead |
| R3 Rebaseline M4 to 2 Feb | None | O2 deliverable misses 31 Jan | No | Head of Product, Executive (company KR) |

Taken: R1, agreed by the CX lead on 7 Dec (PDL-07-003). Recorded as PLAN-07 rev 4, 7 Dec 11:00: E starts 13 Jan with a one-day delta check on 18 Jan; M3 forecast 19 Jan (+2); G runs 20 to 28 Jan; M4 forecast 28 Jan (1 day ahead of baseline, float 1), confidence MEDIUM. M2 is unchanged at 15 Jan (+5); tolerance applies to M4 only.

### 6. Open decisions and next actions

| # | Missing prerequisite, pending approval or open question | Owner | What it unblocks | Status |
|---|---|---|---|---|
| 1 | Confirm CAP-2026-034 firm (A-07-02) | CTO | C ready; M2 confidence | OPEN, due 8 Jan |
| 2 | Confirm CAP-2026-031 extension to 2 Feb | Engineering lead | G ready | OPEN |
| 3 | IT accept or reject DEP-07-03 | CTO | B start 14 Dec | OPEN, need-by 11 Dec |
| 4 | Legal wording on LEG-2026-041 (DEP-07-04) | Legal | F unblocked | OPEN, expected 11 Dec |

Honest gap: the pessimistic finish (18 Feb) is a plain sum of pessimistic durations on the path, which overstates the tail; Fernhill has no history to do better yet. It is shown so the sponsor sees the range, not as a commitment.

## Common mistakes

- **One date column.** Without baseline and forecast side by side, lateness is invisible.
- **Overwriting the baseline with the forecast.** That is a silent rebaseline; use a change request.
- **Planned capacity counted as firm.** A conditional reservation cannot make a step ready.
- **Ignoring the calendar.** Closures and absences move the critical path.
- **Single reviewer on every path.** If one person verifies everything, verification is the critical path; plan a second reviewer.
- **Percentage complete.** "80% done" hides the hard part; use evidence states.
- **Owner estimates written by the PM.** Mark them as assumptions or get the owner's figure.
