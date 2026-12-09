# Project decision log

Serves every route in `../ROUTES.md`. Fills the `decision` record in `../RECORDS.json` for project-level decisions only. Links to, and never duplicates, Executive's decision memo and log (`../../executive-management/templates/DECISION_MEMO_AND_LOG.md`), which is the company's one decision queue and register. Used by [CHANGE_REQUEST.md](CHANGE_REQUEST.md), [WEEKLY_STATUS_REPORT.md](WEEKLY_STATUS_REPORT.md) and [CLOSURE_AND_HANDOVER.md](CLOSURE_AND_HANDOVER.md).

## Purpose

Projects take many small decisions that never need the human owner: which package goes first within tolerance, which reviewer takes which package, how a dependency is sequenced. They also depend on larger decisions taken elsewhere: Executive priorities, Finance reservations, Legal positions. The project decision log records the first kind in full and the second kind as **pointers only**, with the project-level effect.

This keeps one source of truth. Executive's register holds every decision that goes through the company's decision queue, and each authority owner owns its own entries (ADR-026). If the project log restated those decisions, the two would drift and someone would act on the wrong one. So for an external decision the project log holds the ID, the decider, the one-line effect on this project, and the next owner and due date for the project's part of it (ADR-029).

## When to use (and when not)

Use it:

- for every decision the PM Lead or sponsor takes within mandate about this project (sequence, reviewer allocation, recovery options inside tolerance, closing a RAID entry with its owner);
- for a pointer whenever a decision recorded elsewhere changes this project;
- to find what was decided, by whom, and what the project must now do.

Do not use it:

- as a decision queue. Decisions needing a human owner, a displacement or a reserved authority go into Executive's one queue as a memo; this log then points to it;
- to record Finance, Legal, Quality or Engineering decisions in full. Point to their records;
- as authority. A logged entry is evidence of a decision; authority comes from the authenticated answer.

## Inputs and evidence

| Input | Where it usually lives | Minimum useful amount |
|---|---|---|
| PM Lead's standing mandate | Charter, authority record | Current revision |
| Sponsor's delegation for the project | Charter | What the sponsor decides |
| Executive register | Executive's decision queue | Entry ID and status |
| Domain decisions affecting the project | Finance, Legal, Quality, Engineering records | Reference and status |
| Affected work packages | Board | IDs and owners |

## Template

### 1. Decision rights for this project

| Decision type | Decided by | Recorded where |
|---|---|---|
| Re-sequence inside current baseline and tolerance, owners agree | PM Lead | This log, full entry |
| Reviewer allocation within named reviewers | Function owner, proposed by PM Lead | This log, full entry |
| Recovery option inside tolerance | PM Lead with affected owners | This log, full entry |
| Baseline change within tolerance, no company KR effect | Sponsor | This log, full entry, plus change request |
| Baseline change beyond tolerance or affecting a company KR | Executive (human owner) | Executive register; pointer here |
| Priority, displacement, WIP limit | Executive | Executive register; pointer here |
| Spend, reservation | Finance | Finance record; pointer here |
| Legal position, consent, contract | Legal | Legal record; pointer here |
| Release, hold, security | Engineering, Quality, IT | Their records; pointer here |

### 2. Log

| PDL ID | Date | Kind (FULL or POINTER) | Decision or pointer | Decided by (authenticated) | Authority or source ref | Affected WP | Effect on this project (one line) | Next owner | Next due | Final? | Status |
|---|---|---|---|---|---|---|---|---|---|---|---|

Status values: OPEN (needs a decision; for POINTER, waiting on the external entry), DECIDED, SUPERSEDED, CLOSED.

For POINTER rows: never copy the options, recommendation or reasoning. If the external entry changes, update the status here and recompute the effect.

### 3. Open decisions and next actions

Gaps in the log itself (a missing mandate reference, an unconfirmed decision, an external answer not yet given), with owner, what each unblocks and status (OPEN, PENDING approval, DONE).

| # | Missing prerequisite, pending approval or open question | Owner | What it unblocks | Status |
|---|---|---|---|---|

## How an agent runs it

1. **Classify the decision** against section 1. If it needs the human owner or another authority, write the memo in Executive's queue (or ask the domain owner through their route), then add a POINTER row with status OPEN.
2. **If prerequisites are missing.** If any of these is missing (the ratified charter, the PM Lead's current mandate reference, the sponsor's delegation, access to Executive's register, or the owning record for a domain decision), do not wait silently: proceed with labelled assumptions in their place (fill section 1 from the template defaults and mark each unconfirmed line), and list each missing prerequisite under "Open decisions and next actions" (section 3), with the action, an owner and what it unblocks. A decision whose authority is unclear is a POINTER with status OPEN, never a FULL row. If no independent reviewer is available, record your own challenge notes and list independent review as a next action with an owner; self-review never closes an adoption gate. An assumption never stands in for an approval: a missing approval blocks use, not drafting.
3. **Deduplicate.** Before adding, search this log and Executive's register for the same question. One item per decision.
4. **Decide within mandate** where section 1 allows, with the affected owners' agreement recorded. Write a FULL row with the reason in one line.
5. **Record external answers** as they arrive: update the POINTER status, write the project effect and set the next owner and due date for the project's part.
6. **Set the next step** for every row: next owner and due date, or FINAL with a reason. Put the resulting work on the board.
7. **Verify downstream.** At each next due date, check the effect happened; if not, raise it in the daily sweep.
8. **What the agent may do alone.** Take in-mandate decisions with owners' agreement; add pointers; update status from authoritative records; set next owners within existing owners; supersede its own in-mandate decisions with a new row.
9. **What the agent may not do alone.** Record a decision for an authority that has not made it; copy external decision content; edit an answer after recording; treat silence or an expired deadline as a decision; decide anything section 1 assigns elsewhere.
10. **Decisions that stay with humans.** Everything in section 1 marked sponsor, Executive or a domain owner.

## Quality checklist

A first draft must pass every draft quality item. Adoption gates stay open until the output is adopted, and nothing is used or published while any gate is open. A field marked Unknown, with how and from whom the answer will be obtained, passes draft quality; an invented value never does.

### Draft quality (a first draft must pass these)

- [ ] Every row is FULL or POINTER, and only in-mandate decisions are FULL.
- [ ] POINTER rows hold an ID, decider and one-line effect, with no copied reasoning.
- [ ] Every row has a next owner and due date, or FINAL with a reason.
- [ ] Every DECIDED row cites the reference of its decision; a row without one stays OPEN.
- [ ] No duplicate of an Executive register entry exists.
- [ ] Superseded rows remain, linked to the row that supersedes them.
- [ ] Section 1 is filled from the charter and the PM Lead's mandate, with any missing reference marked Unknown.
- [ ] Missing prerequisites, pending approvals and open questions are listed under "Open decisions and next actions", each with an owner.

### Adoption gates (before the output is used or published)

- [ ] Every DECIDED row's reference is the decider's authenticated answer (decision queue, board confirmation or the owning record), not a relay or chat message.
- [ ] Section 1 is confirmed against the ratified charter and the PM Lead's current mandate reference.

## Worked example

*Fictional example. Fernhill and all roles, figures, dates and references below are invented for illustration.*

Project decision log, PRJ-2026-07 Guided onboarding, as of 7 Dec 2026.

Section 1 decision rights: as in the template table, checked against CHR-07 rev 1 (23 Nov). The PM Lead's mandate reference is Unknown in this log's sources; the PM Lead will obtain it from the Executive Lead (open action 1).

| PDL ID | Date | Kind | Decision or pointer | Decided by | Ref | WP | Effect on this project | Next owner | Next due | Final? | Status |
|---|---|---|---|---|---|---|---|---|---|---|---|
| PDL-07-001 | 25 Nov | POINTER | DEC-2026-050 £6,000 contractor reservation | Finance and operations manager and Founder | FIN-RES-022 | WP-136 | Contractor can start when WP-136 is ready | Head of Product | 14 Dec | No | DECIDED |
| PDL-07-002 | 1 Dec | FULL | CTO reviews WP-135; independent packages reviewed in parallel | Engineering lead and CTO, proposed by PM Lead | Engineering lead's reviewer allocation; both confirmed in board item WP-135, 1 Dec | WP-135 | Engineering lead review queue back to 2 | CTO | confirm CAP-2026-034 by 8 Jan | No | DECIDED |
| PDL-07-003 | 7 Dec | FULL | Recovery R1: fast-track WP-137 from release candidate | PM Lead with CX lead | PM mandate (within BL-07.1 and tolerance); CX lead agreed in board item WP-137, 7 Dec | WP-137 | M4 forecast 28 Jan | CX lead | start 13 Jan | No | DECIDED |
| PDL-07-004 | 7 Dec | POINTER | DEC-2026-061 CR-07-01 option B | Founder and CEO | DEC-2026-061, authenticated in the decision queue | WP-141 | BL-07.2: adds WP-141 and M5 26 Feb | Engineering lead | scope WP-141 by 18 Dec | No | DECIDED |
| PDL-07-005 | 30 Nov | POINTER | DEC-2026-052 WIP back to 6 | Founder and CEO | DEC-2026-052, authenticated in the decision queue | WP-135 | WP-135 starts on first free slot | PM Lead | start gate on WP-131 acceptance | No | CLOSED (WP-135 started 7 Dec) |
| PDL-07-006 | 7 Dec | POINTER | LEG-2026-041 consent wording | Legal (answer pending) | Legal matter LEG-2026-041 | WP-138 | Wording due 11 Dec | Head of Growth | 14 Dec | No | OPEN |

What the log does not hold: the options, costs and DA findings for DEC-2026-061. They live in Executive's memo; anyone needing them follows the ID.

Open decisions and next actions:

| # | Missing prerequisite, pending approval or open question | Owner | What it unblocks | Status |
|---|---|---|---|---|
| 1 | Obtain the PM Lead's mandate reference | PM Lead, from the Executive Lead | Section 1 confirmation gate | OPEN |
| 2 | Legal answer on LEG-2026-041 | Legal | PDL-07-006; WP-138 | OPEN, due 11 Dec |

Dates are decision dates (for an OPEN row, the date it was logged); IDs are in logging order. PDL-07-005 was logged on 7 Dec, after the decision of 30 Nov; it should have been added as an OPEN pointer when DEC-2026-052 was raised on 23 Nov (step 1). Recorded so it is not copied.

Honest gap: PDL-07-002 was agreed in a chat thread between the Engineering lead and CTO before it was logged. The PM Lead recorded it from the thread and asked both to confirm in the board item; the authenticated reference is their confirmation, dated 1 Dec.

## Common mistakes

- **Two registers for one decision.** Point to Executive's entry; do not copy it.
- **Logging what was not decided.** A proposal is not a decision; wait for the authenticated answer.
- **No next owner.** A decided change with no owner waits in draft (ADR-029).
- **PM deciding beyond mandate because the owner is busy.** Queue it; an expired deadline holds the action.
- **Editing old rows.** Supersede with a new row.
- **Decisions made in chat.** Record them from the thread and get the decider's confirmation where the work is.
