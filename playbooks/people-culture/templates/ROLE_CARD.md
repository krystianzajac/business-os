# Role card (humans and agents, one format)

Executes route R01 (workforce planning and role design). Feeds the [hiring scorecard](HIRING_SCORECARD_AND_INTERVIEW_KIT.md) (R02), the [agent qualification record](AGENT_QUALIFICATION_RECORD.md) (R03), the [onboarding plan](ONBOARDING_PLAN.md) (R04) and the [skills and succession matrix](SKILLS_AND_SUCCESSION_MATRIX.md) (R10).

## Purpose

A role card says what a role is for, what it must deliver, what it may decide, what it must never do, who it works with, and how anyone will know whether it is being done well. It is written about the role, not the holder, so the same card works whether the holder is a person, an AI agent or a mix. One format matters because in a mixed team the most common confusion is not "who is good" but "whose job is this": two holders both think a task is theirs, or neither does, or an agent quietly takes on decisions a human should make.

Each card becomes one entry in the role register (CONTROL_AND_INTERFACES "Records"). The register links to the identity directory by holder principal ID; IT owns the directory.

The card grants nothing. Authority comes from the authority record that IT provisions against. A card that lists a permission the authority record does not grant is a request, not a grant.

## When to use (and when not)

Use it:

- when a goal, project charter, leaver or capacity gap creates a new role or changes one;
- before any recruitment (human or agent) starts: no card, no requisition and no qualification run;
- when the role register has an entry with no owner, no criteria or no review date;
- when an agent role's required capabilities change (new wake mode, connector, persistence or data scope).

Do not use it:

- as a contract of employment or a job advert. The contract is Legal's; the advert is drafted from this card in R02;
- to describe one person's personal objectives for a period. Those go in the [one-to-one and performance review](ONE_TO_ONE_AND_PERFORMANCE_REVIEW.md);
- to widen an agent's authority. Widening follows the owning function's autonomy route and IT provisioning.

## Inputs and evidence

| Input | Where it usually lives | Minimum useful amount |
|---|---|---|
| Approved goal, charter or capacity gap | Executive decision log, PM board | One reference |
| Work the role will do, with consequence | Function playbook routes, task board | Top five recurring tasks |
| Reserved decisions and legal constraints | CORE_RULES rule 3, adviser, the function's own reserved list | Explicit list |
| Interfaces | Other functions' role cards | Named roles, not names |
| Existing capacity baseline | Last approved baseline (XFI-04) | Current revision |
| Budget or cost envelope | Finance | Approved figure or "not yet approved" |
| Platform capability (agent roles) | IT capability register | Verified, dated |

## Template

### 1. Identity

| Field | Entry |
|---|---|
| Role ID | [ROLE-FN-NN] |
| Role title | |
| Function | |
| Role owner (human) | [title] |
| Holder type | [human / agent / either / mixed: name the split] |
| Accountable role | [yes / no]. Yes means the holder answers for an outcome, approves or decides within a mandate. Assigning a yes role is a founder or owner decision |
| Current holder | [principal ID, or VACANT] |
| Card revision and date | |
| Trigger | [goal, charter, leaver or capacity gap, with its reference] |

### 2. Purpose and outcomes

| Field | Entry |
|---|---|
| Purpose (one sentence) | |
| Outcomes (observable) | [3 to 5, each with a measure and a denominator] |
| Not this role's job | [what neighbouring roles own] |

### 3. Required capabilities

Write each as something that can be demonstrated, not a trait.

| # | Capability | How it is demonstrated | Essential or desirable |
|---|---|---|---|
| C1 | | [work sample, probe, interview question, record] | |

For agent roles add runtime capabilities explicitly: wake mode (EVENT, SCHEDULED, SESSION or HUMAN_ASSISTED), unattended acknowledgement time, persistence, connectors, read and write scope, structured handoff format, WIP cap. A vendor claim is a hypothesis until a probe demonstrates it (CORE_RULES rule 6).

For human roles list only job-related requirements. Do not list age, years since qualification, "native speaker", "recent graduate", physical attributes, availability for unlimited hours or any proxy for a protected characteristic. Qualifications are listed only where the work legally or genuinely requires them.

### 4. Authority

| Field | Entry |
|---|---|
| May do without asking | |
| Must ask first (and whom) | |
| Must never do | [include CORE_RULES rule 3 reserved decisions where relevant] |
| Authority record reference | [AUTH-NNN or "none yet": then nothing is delegated] |
| Separation of duties | [roles this holder must not also hold] |
| Independent reviewer (material work) | [different identity; for agents preferably a different vendor] |

### 5. Interfaces

| Works with | Gives | Receives | Channel |
|---|---|---|---|

### 6. Evaluation and review

| Field | Entry |
|---|---|
| Evaluation criteria source | [this card section 2, frozen per period] |
| Evidence sources | [source records only; never activity counts or monitoring] |
| Review policy | [for humans: one-to-one cadence and review cycle; for agents: evaluation period length and who decides] |
| Next review date | |
| Backup or deputy | [named role; see succession matrix] |
| Management overhead budget (agent roles) | [human minutes per week expected, from the [management overhead log](MANAGEMENT_OVERHEAD_LOG.md)] |

### 7. Approval

| Field | Entry |
|---|---|
| Drafted by | |
| Role owner approval (definition) | [decision ID] |
| Executive approval (new headcount or new accountable role) | [decision ID or not required] |
| Adviser check (human roles with new legal requirements) | [date or not required] |

### 8. Open decisions and next actions

| # | Decision or action | Owner | What it unblocks | Status (OPEN, PENDING approval, DONE) |
|---|---|---|---|---|

List each missing input, Unknown field, pending approval and open question here, with an owner.

## How an agent runs it

1. **Start from the trigger.** Link the goal, charter, leaver or gap. If none exists, stop: role design without a reason creates roles nobody needs.
2. **If prerequisites are missing.** If any of these is missing (the approved goal or capacity gap reference, the function's task list, the authority record, the capacity baseline, the budget figure, or a verified platform capability for an agent role), do not wait silently: proceed with labelled assumptions in its place, and list each missing prerequisite under "Open decisions and next actions" at the end of the output, with the action, an owner and what it unblocks. A missing authority record is written "none yet", never filled from the last holder or a vendor sheet. If no independent reviewer or verifier is available, record your own check notes and list independent review as a next action with an owner; self-review never closes an adoption gate. An assumption never stands in for an approval or evidence: a missing approval blocks use, not drafting.
3. **List the work.** Pull the top recurring tasks from the function's routes and the task board, with the consequence class of each (P0 to P4 in MASTER_PLAYBOOK).
4. **Decide the holder type as a recommendation.** Use consequence, legal reservations and demonstrated capability, not cost alone (R01). Anything with a reserved decision keeps a human decider even if an agent prepares.
5. **Write capabilities as demonstrable.** For each, say how it will be tested. Remove anything that is a trait, a proxy or a preference.
6. **Copy authority, do not invent it.** Take "may do" from the authority record. If none exists, write "none yet" and leave the role at SHADOW.
7. **Check concentration.** If the proposed holder already holds another role, or this role makes material decisions, name the independent reviewer (CORE_RULES rule 11).
8. **Run the capacity check.** Compare cumulative demand with the last approved baseline and raise one trade-off to Executive rather than silently rebaselining (XFI-04).
9. **Send for approval.** Role owner approves the definition; Executive approves headcount and any new accountable role.

**What the agent may do.** Draft the card, propose holder type with reasons, pull tasks and interfaces, flag concentration, run the capacity check, keep the register entry current.

**What the agent may not do.** Approve the card, set the accountable flag on its own authority, assign any holder, widen any permission, or write a card for a role it intends to hold. Humans decide: the role owner approves the definition; Executive approves headcount; the founder or owner assigns accountable roles.

## Quality checklist

A first draft must pass every draft quality item. Adoption gates stay open until the output is adopted, and nothing is used or published while any gate is open. A field marked Unknown, with how and from whom the answer will be obtained, passes draft quality; an invented value never does.

### Draft quality (a first draft must pass these)

- [ ] The trigger is linked.
- [ ] Every outcome has a measure and a denominator.
- [ ] Every capability states how it is demonstrated.
- [ ] No requirement is a protected characteristic or a proxy for one.
- [ ] Agent roles list wake mode, acknowledgement time, persistence, connectors and scope.
- [ ] Authority is copied from an authority record, or says "none yet".
- [ ] Reserved decisions are listed under "must never do" or "must ask first".
- [ ] The accountable flag is set, with the reason, and if yes the founder or owner is named as the decider.
- [ ] An independent reviewer is named where the role makes material decisions or concentrates roles.
- [ ] Evidence sources are source records, not activity counts.
- [ ] Next review date and backup are set.
- [ ] Every record ID cited is defined in this card or in the record it links to.
- [ ] Missing inputs, pending approvals and open questions are listed under "Open decisions and next actions", each with an owner.

### Adoption gates (before the output is used or published)

- [ ] The role owner has approved the definition, with a decision ID in section 7.
- [ ] Executive has approved any new headcount or new accountable role, and the founder or owner has made any accountable role assignment, with decision IDs.
- [ ] The adviser check is recorded where a human role has new legal requirements.
- [ ] Any capacity trade-off against the approved baseline has been raised to Executive and decided (XFI-04).

## Worked example

*Fictional example. Fernhill and all roles, figures and references below are invented for illustration.*

Two cards in the same format: one agent role and one human role.

### Card A: daily figures checker

| Field | Entry |
|---|---|
| Role ID | ROLE-EX-04 |
| Role title | Daily figures checker |
| Function | Executive |
| Role owner | Founder and CEO |
| Holder type | Agent |
| Accountable role | No. Reports differences; decides nothing |
| Current holder | Runtime A (until 4 Dec 2026, when its access for this role was revoked); Runtime B from 7 Dec 2026 (RAR-2026-007) |
| Card revision | v2, 24 Nov 2026 (v1 did not list reading a whole list as a required capability) |
| Trigger | Holder fit finding: probe P-A-03 on 23 Nov showed that Runtime A's connector reads only the first 100 rows of a list (recorded in PQR-2026-011), so the card was revised before candidates were compared on RAR-2026-007 |
| Purpose | Before the daily figures sheet goes to the founder, check each figure against its source and list every difference, or say "no differences" |
| Outcomes | O1 every figure checked against the complete source list in at least 95% of reports (denominator: reports in period); O2 no wrong figure later found in a weekly sample that the checker had passed (denominator: weekly samples) |
| Not this role's job | Correcting a source (its owner does); explaining or forecasting the figures (Finance) |

Capabilities: C1 reads every row of a list, whatever its length (probe: test list of 1,250 rows with planted errors, essential); C2 connectors and scope: read access to the four source lists only, write access to difference notes only (IT read-back and denial test, essential); C3 carries open differences from one report to the next (probe, essential); C4 difference note in the agreed format (sample review, essential); C5 states how many rows were read and how many the source holds (probe, desirable). Wake mode: SCHEDULED, 07:00 on business days. Acknowledgement time: none set, because the role takes no questions; they go to the Executive Lead. WIP cap 1 (one sheet at a time).

Authority: may read the source lists and write difference notes; must ask the Executive Lead before contacting any source owner directly; must never change a source, a figure or the sheet. AUTH-014. Independent reviewer: the shared independent reviewer agent samples two reports a week for four weeks after the change. Evidence: reports, source totals and weekly samples. Review policy: four-week evaluation periods, criteria frozen at period start; role owner decides. Next review: 4 Jan 2027, after the first evaluation period. Overhead budget: 10 human minutes a week. Backup: the finance and operations manager checks the sheet by hand, marked NOT AUTOMATED.

Approval: role owner approved v2 on 24 Nov 2026 (DEC-2026-051); not accountable, so no founder assignment beyond the role owner decision; no adviser check needed. Capacity: no change to headcount or the approved baseline (a holder change only).

| # | Decision or action | Owner | What it unblocks | Status |
|---|---|---|---|---|
| 1 | Decide whether the row count (C5) becomes essential after the first period | Founder and CEO | C5 kept or revised for the next period | OPEN |

### Card B: support and onboarding adviser

| Field | Entry |
|---|---|
| Role ID | ROLE-CX-03 |
| Role title | Support and onboarding adviser |
| Function | Customer experience |
| Role owner | CX lead |
| Holder type | Human, prepared for by the CX pooled specialist agent |
| Accountable role | No |
| Current holder | VACANT (REQ-2026-03, start 4 Jan 2027) |
| Card revision | v1, 2 Oct 2026 |
| Trigger | Capacity gap: onboarding volume above the CX team's approved capacity baseline, raised to Executive and decided with the requisition (REQ-2026-03, DEC-2026-046) |
| Purpose | Help small trades firms get their first jobs scheduled and solve their problems clearly and kindly |
| Outcomes | O1 first contact resolution at or above the CX team target (denominator: cases the adviser closed in the month, from the case system; sample basis Unknown until agreed, see open action 1); O2 firms they onboard with two or more engineers active by day 7, against the team baseline (denominator: firms they onboarded in the period, from the CX record); O3 quality review pass on a monthly sample of five cases (denominator: five sampled cases a month) |
| Not this role's job | Refunds above the CX limit (CX lead); incident communications (CTO and CX lead) |

Capabilities: C1 explains a technical step in plain words to a non-technical customer (written work sample, essential); C2 diagnoses a scheduling problem from incomplete information (structured scenario question, essential); C3 knows when to escalate and to whom (scenario, essential); C4 keeps accurate case notes (work sample, essential); C5 phone confidence (role play, desirable). Not listed: a degree, years of experience, or any reference to age.

Authority: may resolve cases and apply remedies within the CX remedy table; must ask the CX lead for remedies above the table; must never change billing or access data directly. Authority record: none yet, so nothing is delegated until a holder starts; approved access list for IT: case system, help centre editor, chat tool, phone tool, company email, and read-only billing. Independent reviewer: not required (no material decisions, no concentration). Interfaces: CX pooled specialist agent (prepares drafts the adviser approves), engineering (bug reports), customer success lead (larger accounts). Evidence sources: case system, CX onboarding record and the monthly quality review; never cases closed per day. Review policy: weekly one-to-ones with the CX lead for the first 90 days, then fortnightly; reviews at three and six months. Next review of this card: 2 Apr 2027. Backup: the other two advisers.

Approval: CX lead approved v1 on 2 Oct 2026, recorded with the requisition; Executive approved the new headcount on DEC-2026-046; adviser check not required (no new legal requirement).

**Honest gap.** O1 for an individual adviser can drift into an activity metric if read as "cases closed per day". The CX lead and the adviser will agree the sample basis in the first one-to-one; until then O1 is reported at team level only.

| # | Decision or action | Owner | What it unblocks | Status |
|---|---|---|---|---|
| 1 | Agree the O1 sample basis with the new adviser at the first one-to-one | CX lead | O1 reported per adviser | OPEN |

## Common mistakes

- **Writing about the person, not the role.** "Needs to be more proactive" is not a role requirement.
- **Traits instead of demonstrations.** "Self-starter" cannot be tested; "completes a scheduled run with no human session" can.
- **Trusting the vendor sheet.** Claimed persistence or scheduling is a hypothesis until a probe shows it.
- **Silent accountability.** A role that approves things but is flagged "not accountable" avoids the founder's decision. Set the flag honestly.
- **Proxies in requirements.** "Recent graduate", "digital native" or "able to work any hours" exclude groups without being job-related.
- **Copying permissions from the last holder.** The new holder gets provisioned authority, never inherited credentials.
- **No review date.** Roles drift; a card without a review date is out of date within a quarter.
