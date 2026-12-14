# RAID log

Executes the Monitor/unblock route in `../ROUTES.md` and serves every other route. Fills the `raid` record in `../RECORDS.json`. Takes assumptions from [PROJECT_CHARTER.md](PROJECT_CHARTER.md), dependencies from [DEPENDENCY_MAP.md](DEPENDENCY_MAP.md) and schedule effects from [PLAN_AND_MILESTONE_TRACKER.md](PLAN_AND_MILESTONE_TRACKER.md). Feeds [WEEKLY_STATUS_REPORT.md](WEEKLY_STATUS_REPORT.md) and, for material risks, the owning function's and Executive's risk registers by reference.

## Purpose

The RAID log is the project's single list of things that could go wrong (risks), things it is relying on without proof (assumptions), things that have gone wrong (issues) and things it needs from outside (dependencies). Each entry has one owner, a response and a date by which something will happen.

It is a working list, not a record of worry. An entry without an owner and a due date is noise. An assumption that is never tested becomes a surprise. A risk scored by gut feeling with no evidence gives false comfort. The log therefore insists on evidence, an owner who agreed, and a dated next action, and it hands a risk to its rightful owner when PM cannot manage it.

Dependencies live in the dependency map; the RAID log carries a pointer row for each critical one so that the project has one place to see everything that can move the finish date.

## When to use (and when not)

Use it:

- from charter ratification to closure, for every project;
- when anyone raises a concern, when an assumption is written into a plan, when something fails, and when a dependency is late;
- in the daily sweep for overdue responses, and weekly to refresh and summarise.

Do not use it:

- for a function's own risks that do not touch the project. Those live in that function's register;
- to accept a risk. Risk acceptance belongs to the risk owner within appetite, and to Executive above it (`../../executive-management/templates/CORPORATE_RISK_REGISTER.md`);
- to record quality holds, legal matters or security incidents in full. Point to the owning record; Quality owns holds (XFI-02).

## Inputs and evidence

| Input | Where it usually lives | Minimum useful amount |
|---|---|---|
| Charter assumptions and constraints | Charter | List with IDs |
| Plan critical path and float | Plan tracker | Current revision |
| Dependency status | Dependency map | Late or unaccepted rows |
| Issues raised | Board, sweep, incidents | Description and evidence |
| Function risk registers | Owning functions | Pointer and current rating |
| Holds | Quality hold record | State and source revision |

## Template

### 1. Scoring

Impact (on the project's accepted outcome, cost, date or a protected control): 1 minor, 2 moderate (within tolerance), 3 major (breaks tolerance or a committed milestone), 4 severe (safety, legal, customer harm, company key result).

Probability: 1 unlikely, 2 possible, 3 likely, 4 near certain, or UNKNOWN with the evidence needed to estimate it. UNKNOWN is rated as the higher of 3 or the impact score for escalation purposes until evidence arrives.

Rating = impact multiplied by probability. 9 or above, or impact 4 at any probability: tell the sponsor and point to the owning function's register.

### 2. Log

| ID | Type (R, A, I, D) | Title | Description and evidence ref | Owner (agreed) | Impact | Probability | Rating | Response (avoid, reduce, transfer, accept by owner; for A: test; for I: fix) | Next action | Due | Escalation (to whom, when) | Linked IDs (WP, DEP, DEC, CR) | Status | Last reviewed |
|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|

Status values: OPEN, MONITORING, ESCALATED, CLOSED (with reason), CONVERTED (risk became issue, or assumption failed and became issue).

### 3. Rules

- **One owner who agreed.** The owner is the person who can act on the response, not the PM Lead by default.
- **Assumptions are tested.** Each has a test, an owner and a date. A failed test converts it to an issue.
- **Issues have a fix date**, not only a description.
- **Dependencies are pointers.** Type D rows link to a DEP ID; status is read from the map.
- **Risk acceptance** is recorded only with the risk owner's authenticated decision, scope and expiry. PM never accepts risk.
- **Closed entries stay.** Close with a reason; never delete.

### 4. Open decisions and next actions

Gaps in the log itself (an owner not yet agreed, evidence not yet supplied, a register pointer not yet available), with owner, what each unblocks and status (OPEN, PENDING approval, DONE).

| # | Missing prerequisite, pending approval or open question | Owner | What it unblocks | Status |
|---|---|---|---|---|

## How an agent runs it

1. **Seed at ratification**: copy charter assumptions and constraints, and add a D row for each critical-path dependency.
2. **If prerequisites are missing.** If any of these is missing (a ratified charter, the plan's critical path, the dependency map, an owner's agreement, evidence for a probability, or the owning function's register), do not wait silently: proceed with labelled assumptions in their place (an unagreed owner is shown as "proposed", a probability without evidence as UNKNOWN), and list each missing prerequisite under "Open decisions and next actions" (section 4), with the action, an owner and what it unblocks. If no independent reviewer is available, record your own challenge notes and list independent review as a next action with an owner; self-review never closes an adoption gate. An assumption never stands in for an approval: a missing approval blocks use, not drafting.
3. **Take entries from anyone**, through the board or sweep. Rewrite into the format, keep the raiser's words in the evidence field.
4. **Find the owner.** Propose the person who can act; record their agreement. Unowned entries are an exception in the next sweep.
5. **Score from evidence.** Cite what supports the probability. Where there is none, use UNKNOWN and add the evidence needed as the next action.
6. **Set the response and next action** with a due date. For an assumption, the response is a test.
7. **Escalate by rule.** Rating 9 or above, impact 4, or an issue on the critical path past its due date goes to the sponsor as one item, and to the owning function's register by pointer.
8. **Sweep daily** for overdue next actions, unowned entries and assumptions past their test date. Weekly, review every OPEN entry and update "last reviewed".
9. **What the agent may do alone.** Record, format, score with cited evidence, propose owners, set PM-owned next actions, convert failed assumptions to issues, escalate by rule, close entries whose owner confirms closure.
10. **What the agent may not do alone.** Accept a risk; downgrade a rating without new evidence; close an entry another owner owns without their confirmation; record a hold as lifted; delete an entry.
11. **Decisions that stay with humans.** Risk acceptance (risk owner within appetite; Executive above it); responses that spend money (Finance) or change scope or baseline (sponsor through a change request).

## Quality checklist

A first draft must pass every draft quality item. Adoption gates stay open until the output is adopted, and nothing is used or published while any gate is open. A field marked Unknown, with how and from whom the answer will be obtained, passes draft quality; an invented value never does.

### Draft quality (a first draft must pass these)

- [ ] Every entry has a named owner (agreed, or marked proposed), a next action and a due date.
- [ ] Every probability cites evidence, or is UNKNOWN with the evidence needed; every rating follows the section 1 rule, including UNKNOWN.
- [ ] Every assumption has a test, an owner and a date.
- [ ] Every critical-path dependency has a D row pointing to the dependency map.
- [ ] Entries rated 9 or above, or impact 4, are escalated by rule and pointed to the owning register.
- [ ] Closed entries have a reason and remain in the log.
- [ ] Every OPEN entry was reviewed in the last seven days, and no entry cites an event after the log's as-of date.
- [ ] Missing prerequisites, pending approvals and open questions are listed under "Open decisions and next actions", each with an owner.

### Adoption gates (before the output is used or published)

- [ ] Every owner has agreed to their entry; none remains "proposed".
- [ ] No risk is recorded as accepted without the risk owner's authenticated decision, scope and expiry.

## Worked example

*Fictional example. Fernhill and all roles, figures, dates and references below are invented for illustration.*

RAID log, PRJ-2026-07 Guided onboarding, as of 30 Nov 2026.

| ID | Type | Title | Description and evidence | Owner | I | P | Rating | Response and next action | Due | Escalation | Linked | Status | Last reviewed |
|---|---|---|---|---|---|---|---|---|---|---|---|---|---|
| R-07-01 | R | Customer files malformed | Sample of 20 anonymised files from CX: 7 had merged cells or mixed date formats (CX sample, 18 Nov). Sample chosen by CX, likely skewed to harder files | Engineering lead | 3 | 3 | 9 | Reduce: row-level rejection with reasons; templates guide layout. Next: confirm rejection design in M1 | 11 Dec | Sponsor told 30 Nov (rating 9); Engineering risk register by pointer | WP-135, WP-136 | OPEN | 30 Nov |
| R-07-02 | R | Imported client lists include personal data | Customers' clients' names, addresses and phone numbers (import field list, WP-135 design draft, 26 Nov) | Legal (via LEG-2026-041) | 4 | UNKNOWN (rated 4) | 16 | Transfer to Legal's matter. Next: PM Lead reads LEG-2026-041 status; PM tracks pointer only | 11 Dec | Sponsor and Legal told 30 Nov (impact 4); Legal register by pointer | DEP-07-04, DEP-07-03 | ESCALATED | 30 Nov |
| A-07-01 | A | Spreadsheet is the commonest source | Assumed from 12 onboarding calls (CX notes, Oct 2026); not measured | Head of Product | 3 | 2 | 6 | Test: ask the next 30 sign-ups their source in the welcome survey | 18 Dec | | WP-136 | OPEN | 30 Nov |
| A-07-02 | A | CTO verification capacity available 13 to 15 Jan | CAP-2026-034 conditional (capacity record, 30 Nov) | CTO | 3 | 2 | 6 | Test: CTO confirms firm | 8 Jan | Sponsor if not firm by 8 Jan | WP-135c | OPEN | 30 Nov |
| A-07-03 | A | No Legal change to import handling | Legal accepted review 20 Nov; answer not yet given (LEG-2026-041) | Legal | 3 | UNKNOWN (rated 3) | 9 | Test: Legal answer on LEG-2026-041 | 11 Dec | Sponsor told 30 Nov with R-07-02 (rating 9); Legal register by pointer | DEP-07-04 | OPEN | 30 Nov |
| I-07-01 | I | IT security review missing from the first plan | Planners assumed that it was part of WP-135; found on 24 Nov when the Devil's Advocate asked who reviews storage of personal data | PM Lead | 2 | n/a | n/a | Fixed: added as DEP-07-03 and to the plan on 24 Nov. Prevent: one planning question (LL-2026-011) | 24 Nov | | DEP-07-03, WP-135 | CLOSED: fixed; lesson raised | 27 Nov |
| I-07-02 | I | WP-135 cannot start on the baseline date | WIP 6 of 6 after DEC-2026-052 (30 Nov); WP-131 forecast to be accepted 4 Dec (board, 30 Nov) | PM Lead | 2 | n/a | n/a | Fix: start on the first free slot through the start gate. Next: recompute the plan and propose recovery options once the start date is known | 7 Dec | Sponsor if no slot by 7 Dec | PLAN-07, WP-131 | OPEN | 30 Nov |
| D-07-02 | D | Firm engineering capacity for WP-135 | See DEP-07-02; ACCEPTED, conditional on a WIP slot | Engineering lead | 3 | 2 | 6 | Confirm CAP-2026-031 firm when the slot opens | 7 Dec | Sponsor with I-07-02 | DEP-07-02, CAP-2026-031 | OPEN | 30 Nov |
| D-07-03 | D | IT security review of file storage | See DEP-07-03; ACKNOWLEDGED only, 4 business days | CTO | 3 | 2 | 6 | Ask once for accept or reject | 2 Dec | Sponsor 15 Dec if not MET (critical path) | DEP-07-03 | OPEN | 30 Nov |

Owners: each owner agreed in the linked board item; Legal's ownership of R-07-02 and A-07-03 rests on its acceptance of LEG-2026-041 on 20 Nov. No risk is recorded as accepted.

Open decisions and next actions:

| # | Missing prerequisite, pending approval or open question | Owner | What it unblocks | Status |
|---|---|---|---|---|
| 1 | Re-rate R-07-01 on a representative sample after the first 5% rollout | Engineering lead | A rating not based on a skewed sample | OPEN |

Honest gap: R-07-01's probability rests on a sample of 20 files chosen by CX, likely the more troublesome ones. It is marked as such in the evidence field and listed as open action 1.

## Common mistakes

- **PM as default owner.** The owner is whoever can act on the response.
- **Scores without evidence.** "Medium" with no reason is not a rating.
- **Untested assumptions.** Each needs a test and a date, or it is a hidden risk.
- **Accepting risk in the log.** Only the risk owner accepts, by authenticated decision with expiry.
- **Copying Legal or Quality records.** Point to the matter or hold; do not restate it.
- **Deleting closed entries.** History is how the next project learns.
- **A log reviewed only at the steering meeting.** Overdue actions are found in the daily sweep.
