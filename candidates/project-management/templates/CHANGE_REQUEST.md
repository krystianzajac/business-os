# Change request

Executes the Change/rebaseline route in `../ROUTES.md`. Fills the `change` record in `../RECORDS.json`. Changes the baseline set in [PROJECT_CHARTER.md](PROJECT_CHARTER.md) and tracked in [PLAN_AND_MILESTONE_TRACKER.md](PLAN_AND_MILESTONE_TRACKER.md). Decisions are recorded in [PROJECT_DECISION_LOG.md](PROJECT_DECISION_LOG.md) or, beyond PM mandate, in Executive's register.

## Purpose

A change request is the only way a ratified project's scope, acceptance criteria, milestones, cost or benefits change. It freezes the old and the proposed intent side by side, works out the impact on everything the project touches, sends each part of the decision to its rightful owner, and, if approved, creates a new baseline revision while keeping the original and every previous one on record.

The rule it enforces is simple: **no silent rebaseline**. A project whose dates move quietly to match the forecast always looks on time and never learns. Predictability is measured against the original committed date (`../MASTER_PLAYBOOK.md` balanced scorecard), with rebaselines reported separately, so a rebaseline is visible, decided and counted.

A change request is also where scope creep stops. A request that adds work without moving dates, money or other work is a request to hide its cost.

## When to use (and when not)

Use it when:

- anyone asks to add, remove or change scope or acceptance criteria after ratification;
- the forecast for a committed milestone is beyond tolerance and no in-mandate recovery works (the status report is RED);
- cost at completion is forecast to exceed the Finance reference;
- a dependency, hold, decision or external event makes the current baseline unachievable;
- the benefits case changes materially.

Do not use it:

- for re-sequencing inside the current baseline and tolerance that the affected owners agree. Record that in the project decision log;
- for changes inside one work package that do not change its criteria or dates. The owner manages them;
- to approve spend or contract changes. The change request carries the Finance and Legal references; it never replaces their approvals.

## Inputs and evidence

| Input | Where it usually lives | Minimum useful amount |
|---|---|---|
| The request and who raised it | Board, sponsor, function | One paragraph with reason |
| Original and current baseline | Charter, change history | BL IDs |
| Plan with critical path | Plan tracker | Current revision |
| Impact from each affected owner | Owners | Written answer |
| Cost impact | Finance | Reference |
| Contract, legal, safety, release, quality implications | Legal, Quality, Engineering | Yes or no, with reference |
| Other projects affected | Portfolio, dependency maps | IDs |
| Existing approvals that the change could invalidate | Decision logs, domain records | List with references |

## Template

### 1. Header

| Field | Value |
|---|---|
| CR ID | [CR-NN-NN] |
| Project | [PRJ ID] |
| Raised by and date | |
| Original baseline | [BL-NN.1] |
| Previous (current) baseline | [BL-NN.N] |
| Proposed baseline | [BL-NN.N+1] (draft until decided) |
| Risk class | [NEW_OR_CHANGED or CONSEQUENTIAL] and reason |
| Decision deadline and what holds if missed | |

### 2. Frozen intent

| Item | Current baseline | Proposed | Reason |
|---|---|---|---|
| Scope | | | |
| Acceptance criteria | | | |
| Milestones | | | |
| Cost (Finance ref) | | | |
| Benefits (metric, target, window) | | | |

### 3. Impact

| Area | Impact | Evidence and owner |
|---|---|---|
| Critical path and end milestone | | Plan revision |
| Acceptance criteria and domain acceptance | | Domain owner |
| Benefits and the key result served | | Benefits owner |
| Cost and exposure | | Finance |
| Contract or customer commitment | | Legal, relationship owner |
| Who bears any added cost or time (customer, us, supplier), per contract | | Finance, Legal, relationship owner |
| Safety, quality, security | | Quality, IT |
| Engineering release | | Engineering |
| Other projects and WIP | | PM, Executive |
| Approvals invalidated | | List with references |

### 4. Options

| Option | What happens | Effect on end milestone | Cost | Risk | Who decides |
|---|---|---|---|---|---|
| A. Reject (keep current baseline) | | | | | |
| B. | | | | | |
| C. | | | | | |

Recommendation and the single strongest reason.

### 5. Challenge

DA findings and dispositions (mandatory for CONSEQUENTIAL; recommended for NEW_OR_CHANGED).

### 6. Decision and new baseline

| Field | Value |
|---|---|
| Decision (option) | |
| Baseline decision by (authenticated) | [sponsor; Executive where beyond tolerance or affecting company key results] |
| Domain approvals (each its own) | [Finance ref, Legal ref, Engineering release ref] |
| New baseline ID and effective date | |
| Original baseline retained | [BL-NN.1] unchanged |
| Approvals invalidated and re-requested | |
| Capacity rechecked | [CAP refs] |
| Next owner and due date | |

### 7. Baseline history (append only)

| BL ID | Effective | Changed by CR | Decision ref | End milestone | Note |
|---|---|---|---|---|---|

### 8. Open decisions and next actions

| # | Decision or action | Owner | What it unblocks | Status (OPEN, PENDING approval, DONE) |
|---|---|---|---|---|

Each missing impact answer, pending decision or domain approval, approval to re-request and capacity still to confirm, with an owner.

## How an agent runs it

1. **Log the request** as a change request even if it looks small. Check it is not a re-sequence the owners can agree inside tolerance.
2. **If prerequisites are missing.** If any of these is missing (the original or current baseline record, a current plan revision, an affected owner's impact answer, the Finance cost reference, Legal, Quality or Engineering implications, the list of existing approvals), do not wait silently: proceed with labelled assumptions in their place, mark each unanswered impact area Unknown with who was asked and when, and list each missing prerequisite in section 8 with the action, an owner and what it unblocks. If no Devil's Advocate is available, record your own challenge notes and list independent review as a next action with an owner; self-review never closes an adoption gate. An assumption never stands in for an approval: a missing decision or domain approval blocks the new baseline and any revised date or price given to a customer, not drafting.
3. **Freeze both intents** in section 2. From now on the request text is fixed; a new idea is a new revision of the CR.
4. **Calculate schedule impact** on the plan (a copy, not the live baseline).
5. **Ask each affected owner** for impact in one message, with the frozen intent. Record answers, not acknowledgements.
6. **List invalidated approvals**: any domain approval, review or reservation given for the old intent that the change touches. These must be re-requested if the change is approved.
7. **Write options**, always including reject. For a scope addition, include "defer to a later phase" where it exists.
8. **Challenge.** Send CONSEQUENTIAL requests to the Devil's Advocate before the decision.
9. **Route the decision.** Baseline decision to the sponsor; to Executive's queue as one item if beyond tolerance, displacing other work or affecting a company key result. Domain approvals go separately to each authority (XFI-05: one frozen evidence pack, each authority decides its own part).
10. **On approval**, create the new baseline revision, append to the baseline history, keep the original unchanged, update the plan's current baseline column, re-request invalidated approvals and recheck capacity. On rejection, record it and keep the baseline.
11. **What the agent may do alone.** Log, freeze, calculate impact, gather owners' answers, list invalidated approvals, draft options, queue the decision, apply an authenticated decision to the baseline record.
12. **What the agent may not do alone.** Approve or reject; change a baseline without an authenticated decision; edit the original baseline; treat a sponsor's approval as Finance, Legal or Engineering approval; reuse an approval given for the old intent.
13. **Decisions that stay with humans.** The baseline decision (sponsor, Executive where required); each domain approval (its owner).

## Quality checklist

A first draft must pass every draft quality item. Adoption gates stay open until the output is adopted, and nothing is used or published while any gate is open. A field marked Unknown, with how and from whom the answer will be obtained, passes draft quality; an invented value never does.

### Draft quality (a first draft must pass these)

- [ ] Old and proposed intent are frozen side by side, for every item in section 2.
- [ ] Impact covers every area in section 3, each with the owner's answer and its date, or Unknown with who was asked and when.
- [ ] Schedule impact is calculated on a copy of the plan, and dates agree with the stated day counts.
- [ ] "Reject" is an option with its real consequence.
- [ ] Invalidated approvals are listed.
- [ ] Baseline decision and domain approvals are routed separately, each to its owner.
- [ ] The original baseline is unchanged and the history is append-only.
- [ ] Who bears any added cost or time is recorded, or marked Unknown with the owner asked.
- [ ] Predictability continues to be measured against the original baseline.
- [ ] Missing prerequisites, pending approvals and open questions are listed under "Open decisions and next actions", each with an owner.

### Adoption gates (before the output is used or published)

- [ ] Devil's Advocate findings are recorded with dispositions (mandatory for CONSEQUENTIAL).
- [ ] The baseline decision cites an authenticated reference from its rightful owner, and each domain approval its own reference from its owner.
- [ ] Invalidated approvals are re-requested on approval.
- [ ] Capacity was rechecked for the new baseline, with firm reservations before dependent work starts.
- [ ] Who bears any added cost or time is confirmed by Finance, Legal and the relationship owner before any revised date or price is given to the customer.

## Worked example

*Fictional example. Fernhill and all roles, figures, dates and references below are invented for illustration.*

### 1. Header

| Field | Value |
|---|---|
| CR ID | CR-07-01 |
| Project | PRJ-2026-07 Guided onboarding |
| Raised by and date | Head of Growth, 2 Dec 2026 |
| Original baseline | BL-07.1 |
| Previous (current) baseline | BL-07.1 |
| Proposed baseline | BL-07.2 |
| Risk class | CONSEQUENTIAL: affects the O2 deliverable date and a GTM claim |
| Decision deadline and what holds if missed | 7 Dec 2026 weekly review; if missed, CR held, current baseline continues |

### 2. Frozen intent

| Item | Current | Proposed | Reason |
|---|---|---|---|
| Scope | Spreadsheet and CSV import using Fernhill templates | Add import from the CSV exports of the two larger field-service platforms | Inside sales says switching firms ask for it (6 requests, CRM, 31 Oct 2026) |
| Acceptance criteria | WP-135 criteria as ratified | WP-135 criteria unchanged; new criteria for the two formats, to be written by the Engineering lead | New scope needs its own criteria |
| Milestones | M4 29 Jan 2027 (baseline; forecast 28 Jan, PLAN-07 rev 4) | M4 unchanged if option B; 9 Feb if option C | Option C adds 8 working days to the 28 Jan forecast |
| Cost | FIN-RES-022 £6,000 | Plus about 8 engineering days (Engineering lead estimate, 3 Dec 2026) | Internal staff time |
| Benefits | O2.KR1 | O2.KR1 plus O1.KR2 conversion for switching firms (assumption: not yet measured) | |

### 3. Impact

Schedule calculated on a copy of PLAN-07 rev 4 (7 Dec 2026 11:00, after recovery R1, before the weekly review); other answers as given by each owner on 3 or 4 Dec 2026.

| Area | Impact | Evidence and owner |
|---|---|---|
| Critical path and end milestone | Adding the formats inside WP-135 (option C) adds 8 working days to the critical path: M4 forecast 9 Feb, beyond the 31 Jan KR deliverable. Option B leaves M4 at 28 Jan forecast | Plan copy, PLAN-07 rev 4; PM Lead |
| Acceptance criteria and domain acceptance | Option C changes WP-135 criteria; option B adds new criteria for WP-141 only | Head of Product |
| Benefits and the key result served | O2.KR1 at risk under option C; O1.KR2 gain is an assumption | Head of Growth |
| Cost and exposure | No new spend: 8 days of internal engineering time inside the current budget | Finance and operations manager, 4 Dec |
| Contract or customer commitment | None: no customer has been promised the formats | CX lead, Head of Growth |
| Who bears any added cost or time | Fernhill; no customer or supplier cost | Finance and operations manager, CX lead |
| Safety, quality, security | Other platforms' export files may contain their own customers' data fields; IT storage review needed | CTO |
| Engineering release | Option B means two releases | Engineering lead |
| Other projects and WIP | None if done after M4; needs a WIP slot in February | PM Lead; Executive |
| Approvals invalidated | If added to WP-135: the IT storage review scope (DEP-07-03) and WP-135 acceptance criteria. Legal processing basis to be confirmed (LEG-2026-041 extended) | Legal, CTO |

### 4. Options

| Option | What happens | M4 | Cost | Risk | Who decides |
|---|---|---|---|---|---|
| A. Reject | Templates only | 28 Jan forecast | None | Switching firms re-key | Sponsor |
| B. New WP-141 after M4, milestone M5 26 Feb | Current scope unchanged; formats follow | 28 Jan forecast | 8 days in Feb, new reservation | Two releases | Sponsor; Executive (WIP slot in Feb) |
| C. Add to WP-135 | One release | 9 Feb forecast | 8 days now | Misses O2 deliverable | Executive (company KR) |

Recommendation: B. Keeps the company KR date and tests demand for the formats with the welcome-survey question on import source (RAID A-07-01) first.

### 5. Challenge

DA: "Is the demand evidenced?" Inside sales notes show 6 requests in October from firms over 10 staff (CRM, 31 Oct); not tested more widely. Disposition: B proceeds; WP-141 start is conditional on the survey result.

### 6. Decision and new baseline

| Field | Value |
|---|---|
| Decision (option) | B |
| Baseline decision by (authenticated) | Founder and CEO at the weekly review, 7 Dec 2026 (DEC-2026-061, authenticated in the decision queue), because M5 needs a WIP slot in February. Sponsor concurred (PDL-07-004) |
| Domain approvals (each its own) | Finance: no new spend, confirmed 4 Dec (FIN-2026-118). Legal processing basis and IT storage review for WP-141: requested as new dependencies, not yet given |
| New baseline ID and effective date | BL-07.2, 7 Dec 2026: adds WP-141 and M5 26 Feb 2027; M1 to M4 unchanged |
| Original baseline retained | BL-07.1 unchanged |
| Approvals invalidated and re-requested | None for WP-135 under option B |
| Capacity rechecked | CAP-2027-004 requested, conditional: WP-141 does not start until it is firm |
| Next owner and due date | Engineering lead, scope WP-141 by 18 Dec 2026 |

### 7. Baseline history

| BL ID | Effective | CR | Decision | End milestone | Note |
|---|---|---|---|---|---|
| BL-07.1 | 23 Nov 2026 | charter | CHR-07 rev 1 | M4 29 Jan 2027 | Original |
| BL-07.2 | 7 Dec 2026 | CR-07-01 | DEC-2026-061 | M4 29 Jan 2027; M5 26 Feb 2027 | Added WP-141 |

Honest gap: M1 had already slipped from 4 to 11 December under BL-07.1. That slip was not rebaselined and stays visible as a variance against the original; the change request did not, and must not, absorb it.

### 8. Open decisions and next actions

| # | Decision or action | Owner | What it unblocks | Status |
|---|---|---|---|---|
| 1 | Confirm CAP-2027-004 firm | Engineering lead | WP-141 start | OPEN |
| 2 | Legal processing basis for other platforms' export files (LEG-2026-041 extended) | Legal | WP-141 start | PENDING approval |
| 3 | IT storage review for WP-141 | CTO | WP-141 start | PENDING approval |
| 4 | Welcome-survey result on import source (RAID A-07-01) | Head of Product | WP-141 start condition | OPEN |
| 5 | Write WP-141 scope and acceptance criteria | Engineering lead | WP-141 ready, by 18 Dec 2026 | OPEN |

## Common mistakes

- **Forecast copied over the baseline.** That is a silent rebaseline.
- **One approval for everything.** The sponsor's yes does not approve spend, legal processing or a release.
- **Reusing old approvals.** An approval for the old intent does not cover the new one.
- **No "reject" option.** The decider must see what saying no costs.
- **Absorbing old slips.** A change request records the new change; earlier variance stays on the original.
- **Small changes skipped.** Several small unlogged changes are one large silent one.
- **Editing the request mid-review.** A new idea is a new revision.
