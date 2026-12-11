# Internal audit checklist

Executes the audit half of route R09 (audit and management review). Findings feed the [NCR form](NCR_FORM.md) and the [CAPA and root cause worksheet](CAPA_AND_ROOT_CAUSE.md); the audit summary is an input to the [management review](MANAGEMENT_REVIEW.md). Auditor competence is evidenced in the [training and competence matrix](TRAINING_AND_COMPETENCE_MATRIX.md).

## Purpose

An internal audit tests, from evidence the auditee did not choose, whether the quality system works as written: whether people use the documented controls and whether the records show the outcome the route requires. It finds gaps before a customer or regulator does.

The checklist below is mapped to ISO 9001 clause topics (ISO 9001:2015 numbering) so that a business using that standard can see coverage. The mapping is a navigation aid, not a claim of conformity. An internal audit is assurance for the business; it is not a certification statement. Certification is a separate external process carried out by an accredited certification body. Check clause numbers against the edition you hold, and do not copy the standard's text into the checklist: write the question in your own words.

## When to use (and when not)

Use it:

- for every audit on the approved risk-based programme;
- for an extra audit after a material NCR, recurrence or significant change;
- to check CAPA actions are in place (effectiveness stays in the CAPA record).

Do not use it:

- instead of an external audit or legally required inspection;
- to audit your own work (performed, approved or verified);
- to investigate a live nonconformance (open an NCR).

## Inputs and evidence

| Input | Source |
|---|---|
| Audit programme, scope and criteria | QMS audit programme (Quality owner) |
| Current documents in scope | [Controlled document register](CONTROLLED_DOCUMENT_REGISTER.md) |
| Records to sample: NCRs, holds, CAPAs, inspection, training, supplier files | QMS, stock record, competence matrix |
| Previous findings, risks and incidents | QMS audit log, [risk register](RISK_REGISTER_AND_FMEA.md) |
| Full population lists for the period | Extracted by the audit side, not supplied by the auditee |
| Auditor competence and independence | Competence matrix, declaration of interests |

## Template

### 1. Audit programme row (one per planned audit)

Columns: A audit ID (IA-YYYY-NN); B processes and routes in scope; C clause topics; D risk basis (incidents, changes, last result); E planned month; F auditor role and independence confirmed; G status (planned, in progress, reported, follow-up open, closed); H last audit of this scope; I overdue flag `=IF(AND(G2<>"closed",TODAY()>EOMONTH(E2,0)),"OVERDUE","")`. An overdue audit is reported to management review, never moved silently.

### 2. Audit plan

| Field | Entry |
|---|---|
| Audit ID, dates, locations or systems | |
| Scope and period sampled | |
| Criteria (documents and revisions, obligations) | |
| Auditor; independence (did not perform, approve or verify sampled work) | |
| Competence reference | |
| Population and sampling method (random from the full list, plus at least one known exception; depth set by the risk basis) | |
| Read-only access confirmed | |

### 3. Checklist (adapt rows to scope; keep the negative evidence column)

Add Answer given (what the auditee actually said), Result (C conforms, NC, OBS observation, NS not sampled with reason, UNKNOWN evidence requested but not produced, with request date and owner) and Ref columns when copying. Every C cites the record seen; an answer with no artefact behind it is UNKNOWN, never C.

| # | Clause topic | Question (own words) | Evidence to sample | Negative evidence to seek |
|---|---|---|---|---|
| 1 | 4 Context | Does the QMS scope match what is actually sold? | Scope statement, recent orders | Product sold outside scope |
| 2 | 5 Leadership | Is there a named Quality owner and deputy, independent of delivery pressure? | Authority record | Hold overridden by delivery priority |
| 3 | 6.1 Risks | Are risks rated and actioned, high severity regardless of score? | Risk register, FMEA | Recent NCR failure mode missing from FMEA |
| 4 | 6.2 Objectives | Are objectives measurable, owned and current? | Scorecard | Stale data shown as met |
| 5 | 7.1.5 Measuring resources | Was each acceptance instrument registered and in calibration at time of use? | Equipment register, certificates, test records | Unregistered or expired instrument used |
| 6 | 7.2 Competence | Did each performer hold observed competence at the time? | Competence matrix, sampled records | Unsupervised task by someone in training |
| 7 | 7.5 Documented information | Is the current revision at every point of use? | Register, physical and digital copies | Obsolete printed copy |
| 8 | 8.4 External providers | Are suppliers approved for scope, evidence verified, changes notified? | Supplier files, receipts | Unnotified supplier change |
| 9 | 8.5.2 Traceability | Can sampled units be traced forward and back? | Order to lot, lot to orders | Missing link or unreconciled quantity |
| 10 | 8.6 Release | Was each release on complete current evidence, no active hold? | Release records, hold revisions at boundary | Stale hold check |
| 11 | 8.7 Nonconforming outputs | Were items contained with physical evidence and dispositioned by the qualified owner? | NCRs, hold records, quarantine evidence | Containment on acknowledgement only |
| 12 | 9.1 Monitoring | Do measures show source, denominator, freshness and unknowns? | Scorecard, review pack | Zero entered for missing data |
| 13 | 9.2 Internal audit | Is the programme on time, past findings verified closed? | Audit log | Finding closed without verification |
| 14 | 9.3 Management review | Were decisions and actions followed up? | Minutes, action log | Overdue action, no extension decision |
| 15 | 10.2 Corrective action | Do CAPAs separate hypothesis from proven cause and define effectiveness first? | CAPA records | CAPA closed on task completion |
| 16 | 4.4 Process interactions | Do handoffs to and from other functions arrive with a named owner and an acknowledgement, and do both sides' records agree? | Handoff records on both sides | Item sent but never acknowledged, or the two records disagree |

### 4. Finding grades and routing

| Grade | Meaning | Route |
|---|---|---|
| Major | Required control absent or failed so nonconforming output could be released, or a repeated minor | NCR in one working day; CAPA; Quality owner told same day |
| Minor | Control exists; a sampled instance missed it; no escaped harm seen | NCR; correction; CAPA if systemic |
| Observation | No breach, but a weakness likely to cause one | Risk register with owner |
| Positive | Control demonstrably worked | Recorded |

### 5. Finding record

One row per finding: finding ID (IA-YYYY-NN-F#), grade, clause topic and criterion, evidence (record IDs, location, time), requirement not met stated factually, linked NCR or CAPA, owner and due date, effectiveness test (what will show the fix works, and when), verification date and evidence, status. An UNKNOWN result stays open as a request for evidence with its owner and due date until the evidence is produced and graded.

### 6. Open decisions and next actions

| # | Decision or action | Owner | What it unblocks | Status |
|---|---|---|---|---|
| | | | | OPEN / PENDING approval / DONE |

List every missing prerequisite, data request, pending approval, qualified decision and open question, each with an owner.

## How an agent runs it

1. **Plan.** Draft the programme row and audit plan from the risk register, NCR log and last audit dates. Confirm the auditor's independence and competence against the matrix and flag any conflict.
2. **If prerequisites are missing.** If any of these is missing (the approved audit programme, current documents in scope, complete populations for the period, previous findings, or the auditor's competence and independence record), do not wait silently: proceed with labelled assumptions in its place, and list each missing prerequisite under "Open decisions and next actions" at the end of the output, with the action, an owner and what it unblocks. If no independent reviewer or verifier is available, record your own check notes and list independent review as a next action with an owner; self-review never closes an adoption gate. An assumption never stands in for an approval, an observation or a qualified human decision: a missing approval blocks use, not drafting. An Unknown hold, containment, custody or disposition state is treated as held and not contained, never as clear; only a named qualified human places a hold, lifts it or decides disposition, and no assumption, Unknown or self-review substitutes for that decision. An agent never grades a finding, whatever is missing.
3. **Extract populations.** With read-only access, pull complete lists (receipts, holds, releases, CAPAs) for the period so the auditor samples from the whole population, not from examples offered by the auditee.
4. **Prepare the checklist.** Pre-fill criteria with current document revisions and candidate negative evidence searches.
5. **Support the audit.** Record what the auditor observes, verbatim with references; do not grade.
6. **Draft the report and findings**; open draft NCRs for NC findings and link them.
7. **Follow up.** Chase owners, present verification evidence to the auditor, report overdue findings.

**What the agent may do alone.** Draft the programme and plan; extract populations and generate random samples; prepare the checklist; record observations as told; draft findings, NCRs and the report; chase owners; compute overdue flags.

**What the agent may not do alone.** Act as the auditor for any decision on conformity or grade; audit work it prepared, analysed or verified; choose samples to avoid known failures; downgrade or delete a finding; close a finding without the auditor's or an independent verifier's evidence; describe the audit as certification or conformity with ISO 9001. Approvers: the auditor grades findings; the Quality owner approves the programme and accepts the report; process owners own corrections.

## Quality checklist

A first draft must pass every draft quality item. Adoption gates stay open until the output is adopted, and nothing is used or published while any gate is open. A field marked Unknown, with how and from whom the answer will be obtained, passes draft quality; an invented value never does.

### Draft quality (a first draft must pass these)

- [ ] Auditor independence and competence recorded before fieldwork; any conflict flagged.
- [ ] Samples drawn from complete populations extracted by the audit side, with the method recorded.
- [ ] At least one known exception or failure sampled in each process.
- [ ] Every C result cites the record seen; every NC states requirement, evidence and gap.
- [ ] Evidence asked for and not produced is recorded as UNKNOWN with request date and owner, never as C.
- [ ] Every NC has an NCR ID, owner and due date.
- [ ] Every finding action has an owner, due date and effectiveness test.
- [ ] At least one cross-functional handoff in scope was traced on both sides.
- [ ] The report states it is internal assurance, not certification.
- [ ] Overdue audits and findings reported, not rescheduled silently.
- [ ] Missing prerequisites, pending approvals, qualified decisions and open questions are listed under "Open decisions and next actions", each with an owner and status.

### Adoption gates (before the output is used or published)

- [ ] Programme and plan approved by the Quality owner.
- [ ] Every grade set by the auditor, never by an agent.
- [ ] Majors notified to the Quality owner the same day.
- [ ] No finding downgraded after the closing meeting without a recorded reason.
- [ ] Report accepted by the Quality owner.
- [ ] Each finding closed only when the auditor or an independent verifier has verified it against its effectiveness test.

## Worked example

*Fictional example. Fernhill Software Ltd, its people, suppliers and every record below are invented for illustration.*

**Audit IA-2027-01, 20 January 2027.** Scope: R03 incoming inspection and R05 hold and disposition, period 1 November 2026 to 15 January 2027. Criteria: SOP-QMS-001 (hold and release), SOP-QMS-002 (NCR and disposition), SOP-QMS-003 v1.1 (goods-in inspection), WI-QMS-004 v1.0 (charger thermal check), SOP-OPS-002 (courier dispatch). Auditor: the contracted external quality auditor. Independence: no part in NCR-2026-11, the hold or the re-kit; the Head of Product and CTO were auditees. Competence on file in TCM-01. The Quality Lead agent extracted populations; the shared reviewer agent could not audit because it had verified the re-kit record.

**Populations and samples.** Extracted by the Quality Lead agent from the stock record and QMS for the period. Goods-in receipts: population 7; sampled 4 at random plus A-2611 and A-2615 deliberately (known failure and its replacement). Holds: population 2; both sampled (QH-2026-03 and one earlier test hold). Courier dispatches: population 46; 10 at random plus ORD-2026-1184 (the blocked order). Re-kit records A-2611-RK: population 51; all sampled.

**Results and findings extract.**

| Row | Result | Evidence | Finding, link, owner, due and effectiveness test |
|---|---|---|---|
| 5 (7.1.5) | C | EQ-Q-01 registered 14 Dec, certificate CAL-24117 to 30 June 2027; all 60 A-2615 results cite it | none |
| 6 (7.2) | C | Operations assistant observed competent 13 Dec (OBS-2026-22); supervised first use 10 Dec recorded | none |
| 7 (7.5) | NC | Printed SOP-OPS-002 v1.0 at packing bench, 10:20 | F2 minor, NCR-2027-02, finance and operations manager, 27 Jan; test: next change walk-round finds no unregistered copy, checked at the July 2027 audit |
| 8 (8.4) | C | SUP-022 requalified with conditions 12 Jan (QD-2027-02); QA-SUP-022 signed 11 Jan | none |
| 9 (8.5.2) | C | 9 field units traced to ORD-2026-1171 to 1181 | none |
| 10 (8.6) | Positive | Boundary check blocked ORD-2026-1184 at QMS revision 15 | F4 positive |
| 11 (8.7) | NC | Re-kit record A-2611-RK line 37: verifier time blank | F1 minor, NCR-2027-01, Head of Product, 3 Feb; test: next 20 re-kit or lift records all carry verifier times, sampled by the auditor |
| 11 (8.7) | OBS | Stock record cannot block a pick by lot | F3 observation, RR-Q-09, finance and operations manager with CTO, 31 Mar 2027 (MR-2027-01-A3); test: costed option presented at the next management review |
| 16 (4.4) | C | Hold QH-2026-03 revision 1 (QMS, 14:10) and Ops exception EX-2026-041 (hold at dispatch, ORD-2026-1184, 12 packs of lot A-2611 quarantined) agree on lot and quantity; the Ops owner is named on both | none |

The auditor rechecked re-kit line 37 against the serial list: it matches, but the record cannot show the check preceded the lift. Whether the obsolete print was used since December is UNKNOWN; NCR-2027-02 investigates (owner: finance and operations manager, requested 20 January). Grades were set by the auditor; the report was accepted by the Head of Product on 22 January 2027. No finding was major, so no same-day notice was needed.

**Report statement.** "This internal audit gives assurance on sampled records only. It is not a certification audit and makes no claim of conformity with ISO 9001."

**Honest gap:** with only 7 receipts in the period, the sample cannot show that SOP-QMS-003 v1.1 works across seasons or new suppliers. Next audit of R03 is brought forward to July 2027. Owner: Head of Product; review 31 July 2027.

**Open decisions and next actions, 22 January 2027.**

| # | Decision or action | Owner | What it unblocks | Status |
|---|---|---|---|---|
| 1 | Correct and verify F1 (NCR-2027-01) | Head of Product; auditor verifies | F1 closure | OPEN, due 3 Feb |
| 2 | Correct and verify F2 (NCR-2027-02) | Finance and operations manager; auditor verifies | F2 closure | OPEN, due 27 Jan |
| 3 | Cost a lot-level pick block (F3) | CTO | RR-Q-09 treatment | OPEN, due 31 Mar |
| 4 | Bring the R03 audit forward to July 2027 | Head of Product | Audit programme | DONE |

## Common mistakes

- **Auditing your own process.** Independence is not "a different afternoon"; it is someone who did not do the work.
- **Sampling what the auditee hands over.** Pull the full list yourself and include a known failure.
- **"Conforms" without a reference.** A tick with no record seen is an opinion.
- **Closing findings on promises.** Verify the correction and its evidence first.
- **Calling it certification.** Internal audit is assurance; certification is external.
