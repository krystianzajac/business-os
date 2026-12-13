# Lessons learned record

Executes the learning step of the Close/benefits and Incident/recover routes in `../ROUTES.md` and the Learning section of `../MASTER_PLAYBOOK.md`. Takes evidence from [CLOSURE_AND_HANDOVER.md](CLOSURE_AND_HANDOVER.md), [WEEKLY_STATUS_REPORT.md](WEEKLY_STATUS_REPORT.md) history, [RAID_LOG.md](RAID_LOG.md) and [CHANGE_REQUEST.md](CHANGE_REQUEST.md). Material or cross-function lessons go to Executive's quarterly retrospective (route E10, `../../executive-management/templates/QUARTERLY_BUSINESS_REVIEW.md`).

## Purpose

A lessons record turns one thing that went wrong (or unusually right) into one small, testable change, with an owner, a measure and a date to check it worked. It is deliberately one lesson per record. A closure meeting that produces twenty observations and no changes has learned nothing; one record that adds a field to the board and halves a waiting time has.

The record keeps evidence and hypothesis apart, proposes the smallest fix that would have prevented the problem, and says how the fix will be verified and rolled back. A lesson that recurs becomes an enforceable check (a start-gate condition, a status rule line, a quality checklist item), not another reminder (`../MASTER_PLAYBOOK.md` Learning).

It never rewrites findings or weakens a control. If the fix would relax a rule, it goes to the rule's owner as a proposal, with evidence.

## When to use (and when not)

Use it:

- at project closure, for the one to three things most worth changing;
- after an incident, a missed committed milestone, a rejected acceptance or a rebaseline;
- when the same issue appears in two projects' RAID logs;
- when something worked well enough that other projects should copy it.

Do not use it:

- for blame or individual performance. Those are People matters, handled by humans;
- for an improvement idea with no event behind it; capture it in the backlog (common §10);
- to record every observation. Keep the RAID log for those;
- to change rules directly. A lesson proposes; the rule's owner decides;
- to share another entity's or customer's details. Share only authorised, sanitised learning.

## Inputs and evidence

| Input | Where it usually lives | Minimum useful amount |
|---|---|---|
| What happened, with dates | Status history, board, RAID, incident record | Timeline from records |
| Measures before | Board counts, scorecard | Baseline with source and as-of |
| Earlier lessons on the same theme | Lessons index | IDs |
| Affected rule or template | This package, other functions | File and section |
| Owner of the affected process | Charter, function owners | Named role |

## Template

### 1. Record

| Field | Value |
|---|---|
| LL ID | [LL-YYYY-NNN] |
| Source | [project, closure, incident, CR, RAID ID] |
| Date raised, by | |
| Kind | PROBLEM or WORKED_WELL |
| Scope | [this project, all projects, cross-function] |

### 2. Evidence (what happened, from records)

Timeline with dates and record references. No interpretation in this section.

### 3. Root cause hypothesis

One or two sentences. Mark as hypothesis; say what evidence would disprove it.

### 4. Smallest fix

| Field | Value |
|---|---|
| Change | [remove a step, add a field, add a check, merge a role; one change] |
| Where | [template, board rule, route, function process] |
| Owner of the change (agreed) | |
| Cost and time | |
| Rollback | [how to undo if it makes things worse] |
| Does it weaken any control? | [No, or: proposal to rule owner with evidence] |

### 5. Measure

| Measure | Baseline (source, as-of) | Target | Check date | Result | Verified by |
|---|---|---|---|---|---|

### 6. Status

PROPOSED, ACCEPTED (owner agreed), IN_PLACE, VERIFIED (measure met), NOT_EFFECTIVE (rolled back or replaced), PROMOTED (became an enforceable check), CLOSED.

### 7. Lessons index (one line each)

| LL ID | Theme | Fix | Status | Recurrences | Promoted to |
|---|---|---|---|---|---|

### 8. Open decisions and next actions

| # | Decision or action | Owner | What it unblocks | Status (OPEN, PENDING approval, DONE) |
|---|---|---|---|---|

Each missing record or baseline, each fix awaiting its owner's agreement, each proposal to a rule owner and each check still to run, with an owner.

## How an agent runs it

1. **Pick the few that matter.** From closure or incident evidence, choose at most three lessons: the ones that cost the most time or risk, or recur.
2. **If prerequisites are missing.** If any of these is missing (dated records of what happened, a baseline measure, the lessons index, the named owner of the affected process), do not wait silently: draft with labelled assumptions or Unknown in their place (for example "baseline Unknown: field did not exist; PM Lead to count weekly from 8 Dec"), and list each missing prerequisite in section 8 with the action, an owner and what it unblocks. If no independent reviewer is available, record your own challenge notes and list independent review as a next action with an owner; self-review never closes an adoption gate. An assumption never stands in for an approval: a fix without its owner's agreement stays PROPOSED, which blocks making the change, not drafting.
3. **Search the index** for the same theme. A recurrence is linked and counts towards promotion to an enforceable check.
4. **Write the evidence** from records only, with dates and IDs.
5. **State a hypothesis** and what would disprove it.
6. **Propose the smallest fix.** Prefer removing a step or adding a field over adding a meeting or a report. One change per record.
7. **Get the owner's agreement** to make the change. For a change to this package's rules or another function's process, send a proposal to that owner; do not edit it.
8. **Set the measure** with baseline, target and check date.
9. **Check on the date.** Record the result. Verified fixes that address a recurring failure are proposed for promotion to an enforceable check.
10. **What the agent may do alone.** Draft records, search the index, link recurrences, propose fixes, apply fixes to PM-owned templates in the business's private copy where the owner agreed, measure and record results.
11. **What the agent may not do alone.** Change a rule or control; edit another function's process; rewrite findings or evidence; name individuals as causes; share learning outside the entity.
12. **Decisions that stay with humans.** Changes to rules or controls (rule owner, through authenticated scoped policy); cross-function changes (Executive at the quarterly retrospective).

## Quality checklist

A first draft must pass every draft quality item. Adoption gates stay open until the output is adopted, and nothing is used or published while any gate is open. A field marked Unknown, with how and from whom the answer will be obtained, passes draft quality; an invented value never does.

### Draft quality (a first draft must pass these)

- [ ] One lesson per record.
- [ ] Evidence is from records, dated, with IDs, and separate from the hypothesis.
- [ ] The fix is one change, with a named owner, a cost, and a rollback.
- [ ] The fix does not weaken a control, or is routed as a proposal to the rule owner.
- [ ] The measure has a baseline with source and as-of (or Unknown with how it will be obtained), a target and a check date, and the baseline measures the same thing as the measure.
- [ ] Recurrences are linked; a recurring material failure is proposed as an enforceable check.
- [ ] No individual is named as a cause.
- [ ] The status matches the evidence: nothing is ACCEPTED or IN_PLACE without the owner's agreement recorded, or VERIFIED without a result.
- [ ] Missing prerequisites, pending approvals and open questions are listed under "Open decisions and next actions", each with an owner.

### Adoption gates (before the output is used or published)

- [ ] The owner of the change has agreed it, with a reference, before it is made.
- [ ] Any change to a rule, control or another function's process has the rule owner's or Executive's decision reference.
- [ ] The result on the check date is recorded and verified by someone other than the maker of the fix.

## Worked example

*Fictional example. Fernhill and all roles, figures, dates and references below are invented for illustration.*

### LL-2026-011 Finished work waited with no next owner

| Field | Value |
|---|---|
| Source | PRJ-2026-07 RAID I-07-01 (27 Nov); PRJ-2026-05 closure (4 Dec), linked as a recurrence |
| Date raised, by | 27 Nov 2026, PM Lead agent |
| Kind | PROBLEM |
| Scope | All projects |

**Evidence.** The import research summary (WP-112 output R2) was verified on 18 Nov and sat 7 business days, until 27 Nov, with no next owner (RAID I-07-01). On 27 Nov the board held 4 verified outputs across projects with no next owner; median age 5 business days (board, 27 Nov). The old status page counted none of them, because "verified" sat in a done column.

**Hypothesis.** The board has no place to record who takes the next step, so verified feels like finished to the maker. Disproved if outputs with a named next owner wait as long.

**Smallest fix.**

| Field | Value |
|---|---|
| Change | Add "next owner and due date, or FINAL" as a fixed line at the top of every board item description, under the "next step with" line; the daily sweep checks it |
| Where | CAPACITY_AND_WIP_BOARD_RULES.md section 6 (Fernhill's private copy); WEEKLY_STATUS_REPORT.md rule line already covers it |
| Owner of the change (agreed) | Head of Product (board owner), agreed 30 Nov in the board item for this lesson |
| Cost and time | About 30 minutes to update open items; no tool change |
| Rollback | Remove the line; the sweep reverts to column-based counting |
| Does it weaken any control? | No |

**Measure.**

| Measure | Baseline (source, as-of) | Target | Check date | Result | Verified by |
|---|---|---|---|---|---|
| Verified outputs with no next owner, older than 1 business day | 4 (board, 27 Nov) | 0 | 8 Jan 2027 | Pending | Verifier, on the check date |
| Median age in business days of verified outputs with no next step started | 5 (board, 27 Nov) | 2 or fewer | 8 Jan 2027 | Pending | Verifier, on the check date |

Status: IN_PLACE from 1 Dec 2026. Promotion to start gate condition 4 is proposed, not yet decided.

### LL-2026-012 Single reviewer as a sequential bottleneck (summary)

Evidence: Engineering lead reviewed every engineering package and also covered incidents; review queue 3 against 2; median wait 4.5 business days (board, 30 Nov); WP-131 slipped 4 business days in review (PRJ-2026-05 closure). Fix (one change): independent packages are reviewed in parallel by a second named reviewer, the CTO, starting with WP-135. Owner: Engineering lead and CTO, agreed 1 Dec (PDL-07-002). Cost: CTO review time inside CAP-2026-034; no tool change. Rollback: return to a single reviewer. Weakens a control? No: a reviewer still never reviews their own work. Measure: median review wait, baseline 4.5 business days (board, 30 Nov), target 2 or fewer, check 8 Jan 2027, verified by the Verifier. Status: IN_PLACE from 1 Dec. A backup reviewer for the Engineering lead is a separate open action (CAPACITY_AND_WIP_BOARD_RULES.md example, action 2), not part of this fix.

### Lessons index (extract)

| LL ID | Theme | Fix | Status | Recurrences | Promoted to |
|---|---|---|---|---|---|
| LL-2026-008 | Status page green while work waited on Legal | Count waiting by "next step with" | VERIFIED | 1 | Status report RAG rule line (waiting over 3 business days) |
| LL-2026-011 | Finished but unowned | Next owner line on every item | IN_PLACE | 2 (PRJ-2026-05, PRJ-2026-07) | Proposed: start gate condition 4 |
| LL-2026-012 | Single reviewer bottleneck | Second reviewer for independent packages | IN_PLACE | 1 | |

Honest gap: the baseline count of 4 unowned outputs is a single day's snapshot. A four-week baseline would be better; it was not available because the field did not exist before.

### Open decisions and next actions

| # | Decision or action | Owner | What it unblocks | Status |
|---|---|---|---|---|
| 1 | Decide promotion of the next-owner check to start gate condition 4 | Head of Product, as rule owner for Fernhill's board | LL-2026-011 PROMOTED | PENDING approval |
| 2 | Record results for both lessons on 8 Jan 2027 | PM Lead, verified by the Verifier | VERIFIED or NOT_EFFECTIVE | OPEN |

## Common mistakes

- **Twenty lessons, no changes.** Pick the few that matter and change one thing each.
- **Blame.** Lessons fix processes; people matters go to People and humans.
- **A meeting as the fix.** Remove a step or add a field before adding a ceremony.
- **No measure.** Without a baseline and check date, nobody knows whether it worked.
- **Editing rules directly.** Propose to the rule owner; never weaken a control through a lesson.
- **Recurring lessons left as reminders.** The second time, propose an enforceable check.
