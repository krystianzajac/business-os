# Project charter

Executes the Intake/charter route in `../ROUTES.md`. Fills the `charter` and `goal` records in `../RECORDS.json`. Feeds [PLAN_AND_MILESTONE_TRACKER.md](PLAN_AND_MILESTONE_TRACKER.md), [RAID_LOG.md](RAID_LOG.md) and [DEPENDENCY_MAP.md](DEPENDENCY_MAP.md); its baseline is changed only through [CHANGE_REQUEST.md](CHANGE_REQUEST.md).

## Purpose

A charter turns a sponsor's request into a project that can be planned, resourced, accepted and closed. It names the outcome and the company objective it serves, the options considered (always including "do nothing"), scope and exclusions, the people who own each part, the acceptance criteria and who applies them, the cost estimate and its source, and the original baseline: the dates and scope everyone will later be measured against.

It stops three failures: work with no acceptance owner, so nobody can say it is finished; duplicate projects; and a baseline that drifts silently. Ratification freezes the original baseline; later changes go through a change request and the original stays on record (`../CORE_RULES.md` rule 2, `../MASTER_PLAYBOOK.md` work engine).

## When to use (and when not)

Use it when:

- a sponsor asks for temporary coordinated change with an outcome, more than one function or work package, and a closure (the MASTER_PLAYBOOK definition of a project);
- an Executive objective needs a delivery vehicle and none exists;
- existing work has grown into a project without a charter (record the original baseline as first recorded, not as now hoped).

Do not use it:

- for BAU or a single work package one function owns end to end. That goes straight on the board with owner and criteria;
- as approval to spend, contract or release. The charter records the Finance reference and domain approvals; it never replaces them;
- to promise a date to a customer. External commitments are made by their owners through their own routes.

## Inputs and evidence

| Input | Where it usually lives | Minimum useful amount |
|---|---|---|
| Sponsor's request and the problem it solves | Board item, email, meeting note | One paragraph |
| Company objective or key result served | Executive OKRs (`QUARTERLY_OKRS.md`) | Objective and KR ID |
| Existing projects and BAU in the same area | PM board, function scorecards | Overlap check result |
| Options, including do nothing | Sponsor, functions | Two or more, with cost |
| Cost estimate | Finance (estimate or reservation reference) | Range with source and as-of |
| Feasibility from each affected function | Function owners | Written yes, no or conditional |
| Acceptance owner and criteria | Sponsor, domain owners | Named owner per deliverable |
| Benefits owner and measure | Objective owner | Metric, baseline, target, window |
| Capacity available | Resource owners, WIP board | Confirmation, not assertion |

Every date and figure cites source and as-of. Unknown is written as unknown, never filled with a hopeful value.

## Template

### 1. Header

| Field | Value |
|---|---|
| Project ID | [PRJ-YYYY-NN] |
| Charter revision | [CHR-NN rev N] |
| Entity | |
| Sponsor | [role] |
| Outcome owner | [role; owns the outcome after closure] |
| Benefits owner | [role; observes the benefit in its window] |
| Acceptance owner | [role; accepts the project outcome] |
| PM Lead | [agent or human] |
| Objective and key result served | [O#.KR#] |
| Risk class | [INTERNAL_LOW, ROUTINE_BOUNDED, NEW_OR_CHANGED, CONSEQUENTIAL] with reason |
| Status | DRAFT, PROPOSED, RATIFIED, SUPERSEDED |

### 2. Problem and outcome

- Problem (evidence, source, as-of):
- Outcome (observable, one sentence):
- How we will know (metric, baseline, target, window, measured by):
- Overlap check (what was searched, result, date):

### 3. Options

| Option | What happens | Cost and capacity | Main risk | Benefit |
|---|---|---|---|---|
| A. Do nothing | | | | |
| B. | | | | |
| C. | | | | |

Recommendation and the single strongest reason.

### 4. Scope

| In scope | Out of scope (exclusions) |
|---|---|

### 5. Work packages and owners

One accountable execution owner per work package (XFI-07).

| WP ID | Work package | Execution owner | Domain acceptance by | Acceptance criteria (testable) | Function route that governs it |
|---|---|---|---|---|---|

### 6. Original baseline

| Milestone | Baseline date | Basis (estimate range, capacity reference) |
|---|---|---|

Baseline ID: [BL-NN.1]. Frozen at ratification. Changed only through CHANGE_REQUEST.md; this revision stays on record.

### 7. Constraints, assumptions and dependencies

Constraints (dates, budget envelope, regulatory, protected controls); assumptions marked as such and copied to the RAID log; cross-function dependencies listed by ID in DEPENDENCY_MAP.md. For external delivery, also record named contacts on both sides, the agreed communication cadence and a readiness confirmation (site, access, inputs, approvals) before work starts; the charter stays the single brief and points to authoritative records rather than copying them.

### 8. Cost and authority references

| Item | Reference | Owner |
|---|---|---|
| Cost estimate or reservation | [Finance ref] | Finance |
| Executive priority decision | [DEC ID] | Executive |
| Other domain approvals needed | [Legal, Quality, Engineering release, IT] | Domain owner |

### 9. Feasibility and ratification

| Function | Feasibility answer | By | Date |
|---|---|---|---|

Devil's Advocate (NEW_OR_CHANGED or CONSEQUENTIAL only): [review reference, date, findings and how each was closed].

Ratified by sponsor: [authenticated reference, date]. Executive priority: [DEC ID or "within PM mandate" with reason].

Open decisions and next actions:

| # | Missing prerequisite, pending approval or open question | Owner | What it unblocks | Status (OPEN, PENDING approval, DONE) |
|---|---|---|---|---|

## How an agent runs it

1. **Check for overlap** with existing projects, BAU and work packages. If one exists, propose merging or linking; do not open a second.
2. **If prerequisites are missing.** If any of these is missing (the sponsor's written request, the key result served, a Finance estimate, feasibility answers from affected functions, an agreed acceptance owner, or confirmed capacity), do not wait silently: proceed with labelled assumptions in their place, and list each missing prerequisite under "Open decisions and next actions" in section 9, with the action, an owner and what it unblocks. A missing cost is written Unknown with the request to Finance, never estimated by the agent. If no Devil's Advocate is available, record your own challenge notes and list independent review as a next action with an owner; self-review never closes an adoption gate. An assumption never stands in for an approval: a missing approval blocks ratification and use, not drafting.
3. **Link the objective** (company key result). If none, record "no objective"; the sponsor or Executive decides whether to proceed.
4. **Draft from evidence.** Fill sections 1 to 4 from the request and authoritative records. Mark every assumption.
5. **Name one owner per work package**, agreed by the function; a missing function gets a named accountable human, or N/A with a reason.
6. **Ask each function for feasibility** in one message with scope, criteria and dates. Acknowledgement is not feasibility.
7. **Get the cost from Finance.** Record the reference; never copy ledger figures or estimate money yourself as if it were Finance's figure.
8. **Set the original baseline** from estimate ranges and confirmed capacity, not the wished date; where they differ, show both and let the sponsor decide. Capacity that is still conditional is marked as an assumption with the date it must clear, and keeps the capacity gate open.
9. **Challenge.** For NEW_OR_CHANGED or CONSEQUENTIAL projects, send the frozen draft to the Devil's Advocate before ratification and record findings.
10. **Put it to the sponsor as one decision**: ratify, change, or reject. Priority beyond PM mandate goes to Executive's decision queue as one item.
11. **Freeze on ratification**: record the authenticated reference, freeze BL-NN.1, create board items, copy assumptions to the RAID log.
12. **What the agent may do alone.** Draft, search for overlap, request feasibility and cost, record answers, freeze the ratified revision, create board items in SHADOW or within the board write scope.
13. **What the agent may not do alone.** Ratify; set or change priority beyond mandate; commit capacity, money or customer dates; name an acceptance owner without their agreement; edit a ratified charter except through a change request.
14. **Decisions that stay with humans.** Ratification (sponsor); portfolio priority and displacement (Executive); spend and exposure (Finance); domain acceptance criteria for protected work (Engineering release, Quality, Legal).

## Quality checklist

A first draft must pass every draft quality item. Adoption gates stay open until the output is adopted, and nothing is used or published while any gate is open. A field marked Unknown, with how and from whom the answer will be obtained, passes draft quality; an invented value never does.

### Draft quality (a first draft must pass these)

- [ ] The project serves a named key result, or "no objective" is stated and the decision on it is listed as an open decision.
- [ ] The overlap check is recorded with its result; any overlap found is resolved or listed as an open decision.
- [ ] "Do nothing" is an option with its real cost.
- [ ] Sponsor, outcome owner, benefits owner and acceptance owner are named roles.
- [ ] Every work package has exactly one execution owner and testable acceptance criteria.
- [ ] Exclusions are written down.
- [ ] For external delivery: named contacts on both sides and the communication cadence are recorded (or Unknown with who will supply them); "not applicable" is stated for internal projects.
- [ ] Every baseline date has a basis (estimate range and a capacity reference with its status), not only a wish; capacity not yet confirmed is marked as an assumption with the date it must clear.
- [ ] The cost figure is a Finance reference, or Unknown with the request to Finance listed; never an agent estimate.
- [ ] Each feasibility answer is recorded as given (yes, no or conditional, with the condition); an acknowledgement is never recorded as feasibility, and missing answers are listed as next actions.
- [ ] Every assumption is marked and copied to the RAID log, and every DEP, DEC, CAP or Finance ID cited exists in its source record.
- [ ] Missing prerequisites, pending approvals and open questions are listed under "Open decisions and next actions", each with an owner.

### Adoption gates (before the output is used or published)

- [ ] Any overlap is resolved, and a "no objective" project has the sponsor's or Executive's decision to proceed.
- [ ] Sponsor, outcome owner, benefits owner, acceptance owner and every execution owner have agreed.
- [ ] Every affected function gave a feasibility answer, not an acknowledgement.
- [ ] Capacity behind every baseline date is confirmed, not conditional.
- [ ] For external delivery: readiness (site, access, inputs, approvals) is confirmed before work starts.
- [ ] For NEW_OR_CHANGED or CONSEQUENTIAL projects, Devil's Advocate findings are recorded and closed or accepted by the sponsor before ratification.
- [ ] Ratification cites an authenticated reference; the original baseline is frozen.

## Worked example

*Fictional example. Fernhill and all roles, figures, dates and references below are invented for illustration.*

### 1. Header

| Field | Value |
|---|---|
| Project ID | PRJ-2026-07 Guided onboarding |
| Charter revision | CHR-07 rev 1 |
| Entity | Fernhill Software Ltd (fictional) |
| Sponsor | Head of Product |
| Outcome owner | Head of Product |
| Benefits owner | Head of Product (O2.KR1); Customer success lead (O2.KR2) |
| Acceptance owner | Head of Product |
| PM Lead | PM Lead agent |
| Objective and key result served | O2 Get customers to value faster; O2.KR1 median days from sign-up to first scheduled job, 6 (Oct 2026, product analytics) to 2 |
| Risk class | CONSEQUENTIAL: imports customers' own client lists (personal data) and changes the sign-up flow for all new customers |
| Status | RATIFIED 23 Nov 2026 |

### 2. Problem and outcome

- Problem: new customers re-type clients and jobs by hand; 41% of October sign-ups had no scheduled job after 7 days (evidence: product analytics, 31 Oct 2026).
- Outcome: a new customer can import clients and jobs from a spreadsheet during sign-up.
- How we will know: O2.KR1, median days from sign-up to first scheduled job, baseline 6 (Oct 2026), target 2, measured monthly by the Head of Product from product analytics, window February and March 2027.
- Overlap check: board and function scorecards searched, 19 Nov 2026. CX's concierge help with large imports is BAU and stays BAU (linked, not merged); no other project touches sign-up import.

### 3. Options

| Option | What happens | Cost and capacity | Main risk | Benefit |
|---|---|---|---|---|
| A. Do nothing | Manual entry continues | None | O2.KR1 not met; churn in first 90 days stays | None |
| B. Guided spreadsheet import | Import from CSV and spreadsheet templates | About 35 business days on the critical path (owners' estimates, section 6), £6,000 contractor (Finance estimate FIN-EST-019, 21 Nov) | Data quality of customer files | Main lever on O2.KR1 |
| C. Concierge import by CX | CX imports for each new firm | About 1.5 CX days per week ongoing | Does not scale; personal data handled manually | Partial, BAU cost |

Recommendation: B. It removes the manual step for every sign-up; C adds permanent BAU load.

### 4. Scope

| In scope | Out of scope (exclusions) |
|---|---|
| Import of clients, sites and jobs from Fernhill's spreadsheet templates and CSV during sign-up | Import from other platforms' export formats |
| Help articles, macros and onboarding emails for the import | Concierge import by CX (stays BAU) |
| Staged rollout to new sign-ups | Changes for existing customers' data |

### 5. Work packages and owners

| WP ID | Work package | Execution owner | Domain acceptance by | Acceptance criteria | Function route |
|---|---|---|---|---|---|
| WP-135 | Guided import engine | Engineering lead | Engineering lead (Coding protected release) | Imports the three templates; rejects malformed rows with a reason; verified against 20 anonymised sample files | Coding release route |
| WP-136 | Spreadsheet import templates | Head of Product (contractor) | Head of Product | Templates for clients, sites, jobs; tested on sample files | Product route |
| WP-137 | Help articles and macros | CX lead | CX lead | Articles live; macros for the five commonest import errors | CX knowledge route |
| WP-138 | Onboarding email sequence | Head of Growth | Head of Growth, Legal for consent wording | Approved claims only; consent wording cleared by Legal | GTM lifecycle route |
| WP-139 | Staged rollout | Engineering lead | Engineering lead | 5%, 25%, 100% of new sign-ups with stop criteria | Coding release route |

Owners agreed in the charter board item, 20 Nov 2026 (sponsor, outcome, benefits, acceptance and every execution owner).

### 6. Original baseline BL-07.1 (frozen 23 Nov 2026)

| Milestone | Baseline date | Basis |
|---|---|---|
| M1 Import design agreed | 4 Dec 2026 | 4 to 7 business days, likely 5; start 30 Nov is an **assumption** (CAP-2026-031 conditional on a WIP slot) |
| M2 Engine verified | 8 Jan 2027 | Build 12 to 20 days, likely 15; verification 2 to 5, likely 3; office closed 24 Dec to 1 Jan; CAP-2026-031 **conditional** |
| M3 Help and macros accepted | 15 Jan 2027 | 4 to 6 days, likely 5, after M2; CX lead confirmed |
| M4 Live for 100% of new sign-ups | 29 Jan 2027 | Staged rollout 5 to 9 days, likely 7 (likely finish 26 Jan, 3 days of float); last business day before the Sunday 31 Jan KR deliverable |

Estimates are the execution owners' three-point figures, 20 Nov 2026.

### 7. Constraints, assumptions and dependencies

Constraints: O2.KR1 deliverable 31 Jan 2027; contractor spend within the Finance estimate; imported client lists are personal data (Legal, protected control). Assumptions (copied to the RAID log): start 30 Nov on a free WIP slot; spreadsheets are the commonest source (A-07-01). Dependencies at ratification: DEP-07-01 Finance reservation, DEP-07-02 Engineering capacity, DEP-07-04 Legal consent wording and processing basis. External delivery: not applicable (internal project).

### 8. Cost and authority references

| Item | Reference | Owner |
|---|---|---|
| Cost estimate or reservation | FIN-EST-019, £6,000 contractor (21 Nov); reservation requested | Finance |
| Executive priority decision | O2 in BASE-2026.3; WIP slot decision DEC-2026-052 raised 23 Nov | Executive |
| Other domain approvals needed | Legal LEG-2026-041; Engineering protected release for WP-135 and WP-139 | Domain owner |

### 9. Feasibility and ratification

| Function | Feasibility answer | By | Date |
|---|---|---|---|
| Engineering | Yes, conditional on a WIP slot | Engineering lead | 20 Nov |
| CX | Yes | CX lead | 19 Nov |
| GTM | Yes | Head of Growth | 19 Nov |
| Legal | Conditional on review of consent wording and import data processing (DEP-07-04) | Legal | 20 Nov |
| Finance | Estimate given, FIN-EST-019; reservation to follow | Finance and operations manager | 21 Nov |

Devil's Advocate: review of the frozen draft, 20 Nov 2026; two findings (do-nothing cost understated; concierge option missing) closed by adding the churn effect to option A and adding option C.

Ratified by the Head of Product in the decision queue, 23 Nov 2026 (authenticated answer). Executive priority: O2 is a company objective in BASE-2026.3; starting WP-135 needs a WIP slot (see CAPACITY_AND_WIP_BOARD_RULES.md).

Open decisions and next actions at ratification:

| # | Missing prerequisite, pending approval or open question | Owner | What it unblocks | Status |
|---|---|---|---|---|
| 1 | Free a WIP slot (DEC-2026-052) | Founder and CEO | WP-135 start | PENDING approval |
| 2 | Confirm CAP-2026-031 firm | Engineering lead | Capacity gate; M1 to M4 dates | OPEN |
| 3 | Reserve the contractor budget | Finance and operations manager | WP-136 contractor start | PENDING approval |
| 4 | Legal answer on consent wording and processing basis (LEG-2026-041) | Legal | WP-138; import data handling | OPEN |

Honest gap, shown so it is not copied: the charter was ratified while the capacity gate was open. The baseline assumed a 30 November start, but Engineering's answer was conditional on a WIP slot that did not exist until DEC-2026-052. The condition was recorded, but the dates were not set from it; the charter should have stayed PROPOSED until CAP-2026-031 was firm, or been dated from the first free slot. The plan later shows the consequence.

## Common mistakes

- **Baseline from the wish, not the evidence.** The sponsor's date is an input; the baseline needs estimate ranges and confirmed capacity.
- **Conditional answers treated as yes.** Record the condition and the date it must clear.
- **No acceptance owner.** Then no one can say the project is finished, and finished work waits.
- **Shared ownership of a work package.** Two owners means none (XFI-07).
- **Rewriting the charter after ratification.** Use a change request; the original stays on record.
- **Charter as spending approval.** Money moves only through Finance's own route.
