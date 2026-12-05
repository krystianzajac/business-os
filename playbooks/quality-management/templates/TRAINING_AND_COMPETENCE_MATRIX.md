# Training and competence matrix

Executes route R01 (documents, process ownership and training) and the measuring equipment part of R08 (calibration and traceability) in `../ROUTES.md`. Revisions come from the [controlled document register](CONTROLLED_DOCUMENT_REGISTER.md); new competences from [CAPA](CAPA_AND_ROOT_CAUSE.md) and the [risk register and FMEA](RISK_REGISTER_AND_FMEA.md); gaps from the [internal audit checklist](INTERNAL_AUDIT_CHECKLIST.md).

## Purpose

Show, for every role that affects quality, who is competent to do what, on which procedure revision, on what evidence, until when, and who holds authority for qualified decisions. Before work starts anyone can see whether the person or agent is competent and authorised, and whether the equipment is in calibration.

Competence is evidence of doing the task correctly: observed performance, an assessed test or a valid required certificate. A read-and-sign or click-through is awareness at most, never competence. Authority is separate: competence to inspect does not grant the right to decide a disposition.

Clause references (ISO 9001:2015 structure: 7.2 competence, 7.3 awareness, 7.1.5 monitoring and measuring resources, 7.5 documented information) are a map, not a claim of conformity. Certification is a separate external process by an accredited body; check against the edition you hold.

## When to use (and when not)

Use it:

- when a person joins, changes role or leaves, or an agent role file is installed or changed;
- when a document revision changes how a task is done;
- before a route leaves SHADOW;
- when measuring equipment is added, calibrated, out of tolerance or withdrawn;
- at the monthly expiry sweep and before an audit.

Do not use it:

- as an employment or appraisal record (People owns those; the matrix holds a pointer);
- to grant authority (the authority record does; the matrix shows the reference);
- to sign anyone's training, or record competence from attendance alone.

## Inputs and evidence

| Input | Source |
|---|---|
| Roles and tasks | Role cards; SOP role tables; route step owners |
| Current revisions | Controlled document register |
| Competence evidence | Observation records signed by assessor and person; tests; certificates checked |
| Qualified authority | Authority record (authenticated top management decision) |
| Agent qualification | Role file version, acceptance tests, installation gate record |
| Calibration | Equipment register; provider certificates |

## Template

### 1. Competence levels

| Level | Meaning | Evidence required |
|---|---|---|
| 0 | Not trained | None |
| 1 | Aware: has read the current revision | Person's own acknowledgement (awareness only) |
| 2 | In training: performs under supervision | Named supervisor; each supervised task signed by the supervisor |
| 3 | Competent: performs alone | Observed or assessed correct performance on the current revision, signed by a competent assessor and the person |
| 4 | Can assess or train others | Level 3 plus appointment by the process owner |

Only level 3 or 4 may perform alone. A required certificate is an extra condition, not a replacement for observation.

### 2. Matrix (one row per person or agent per competence)

Columns: **A** person or agent (role title, no personal data beyond what People allows); **B** competence (an SOP or work instruction step); **C** document and revision trained on; **D** current register revision (lookup); **E** level; **F** evidence type (observed, assessed, certificate, acceptance test for agents, awareness); **G** evidence reference and date (pointer to the signed record); **H** assessor (competent, not the person assessed); **I** valid until (date or revision-bound); **J** authority to act for qualified decisions (authority record ID, scope, expiry; blank means none); **K** status.

Status formula (per row): `=IF(C<>D,"RETRAIN: REVISION CHANGED",IF(E<3,"NOT AUTHORISED ALONE",IF(I<TODAY(),"EXPIRED",IF(I<TODAY()+30,"DUE IN 30 DAYS","CURRENT"))))`.

Summary formulas: rows needing retraining `=COUNTIF(K:K,"RETRAIN*")`; expired `=COUNTIF(K:K,"EXPIRED")`; tasks with no competent performer `=COUNTIFS(B:B,task,E:E,">=3")=0` per task. A task with no current competent performer blocks the affected route step; it does not fall to whoever is available.

### 3. Qualified authority roles

For each qualified authority (hold issue and lift; disposition and concession; recall and field action scope; residual risk acceptance; approval of controlled documents) record holder role, deputy, basis (appointment and competence evidence), scope, authority record ID and expiry.

A holder never decides on their own failed output; the deputy or an independent higher authority does.

### 4. Agents

Agents are recorded by role, not trained. Evidence is the role file version, the acceptance tests passed (AGENT_ACCEPTANCE in VALIDATION.md) and the installation gate record for the route. An agent's level is capped at what its role file and route mode allow; an agent is never an assessor of humans, never signs for a human and never records a human's observation as its own. A role file change resets the row to "RETRAIN: REVISION CHANGED" until acceptance tests are rerun.

### 5. Measuring equipment (calibration status)

| Column | Heading | Rule |
|---|---|---|
| A | Equipment ID | EQ-[area]-NN |
| B | Description, range, resolution | |
| C | Used for (characteristic, work instruction) | |
| D | Calibration provider and certificate reference | Provider competence checked |
| E | Calibrated on, valid until | Never backdated |
| F | Uncertainty or limitation relevant to the acceptance limit | |
| G | Status | `=IF(E_valid<TODAY(),"OUT OF CALIBRATION: DO NOT USE","IN CALIBRATION")` |
| H | Out-of-tolerance history and impact assessment reference | Links to NCR |

If equipment is found out of tolerance or past its date, every measurement since the last known valid calibration is suspect: raise an NCR and consider a hold ([hold and release record](HOLD_AND_RELEASE_RECORD.md)).

### 6. Open decisions and next actions

| # | Decision or action | Owner | What it unblocks | Status |
|---|---|---|---|---|
| | | | | OPEN / PENDING approval / DONE |

List every missing prerequisite, data request, pending approval, qualified decision and open question, each with an owner.

## How an agent runs it

1. **Build** the matrix from role cards, SOP step owners and the register.
2. **If prerequisites are missing.** If any of these is missing (role cards and route step owners, current revisions from the register, signed competence records, authority records, agent acceptance test records, or calibration certificates), do not wait silently: proceed with labelled assumptions in its place, and list each missing prerequisite under "Open decisions and next actions" at the end of the output, with the action, an owner and what it unblocks. If no independent reviewer or verifier is available, record your own check notes and list independent review as a next action with an owner; self-review never closes an adoption gate. An assumption never stands in for an approval, an observation or a qualified human decision: a missing approval blocks use, not drafting. An Unknown hold, containment, custody or disposition state is treated as held and not contained, never as clear; only a named qualified human places a hold, lifts it or decides disposition, and no assumption, Unknown or self-review substitutes for that decision. A missing competence record or calibration certificate means the step does not run; it is never assumed.
3. **Sweep** monthly and on every register change; list retraining, expiries and tasks without a competent performer.
4. **Route** retraining to the process owner, authority expiries to top management, calibration dues to the equipment owner.
5. **Check before work.** When a route step is about to run, confirm the performer's row is CURRENT and any equipment is IN CALIBRATION; if not, stop that step and report.
6. **Record** evidence only as pointers to records signed by the assessor and the person.

**What the agent may do alone.** Maintain the matrix layout and formulas; run sweeps; flag revision changes, expiries and gaps; stop a route step for a missing competence or out-of-calibration equipment; draft training plans; prepare observation forms for the assessor.

**What the agent may not do alone.** Mark anyone competent; sign, complete or back-date training or observation for anyone; grant or extend authority; treat awareness as competence; calibrate or declare equipment fit; store personal data beyond the pointer People allows. Approvers: the process owner and a competent assessor for competence; top management for qualified authority appointments; the equipment owner and calibration provider for calibration; the Quality owner for out-of-tolerance impact.

## Quality checklist

A first draft must pass every draft quality item. Adoption gates stay open until the output is adopted, and nothing is used or published while any gate is open. A field marked Unknown, with how and from whom the answer will be obtained, passes draft quality; an invented value never does.

### Draft quality (a first draft must pass these)

- [ ] Every route step owner appears with a level and evidence, or Unknown with who will supply it.
- [ ] No row shows level 3 or 4 without a pointer to observed, assessed or certificate evidence and its date; no competence rests on read-and-sign alone.
- [ ] Every row shows the document revision; revision changes flagged.
- [ ] Every qualified authority has a holder, deputy, record ID, scope and expiry, or Unknown with who will supply it.
- [ ] Agent rows reference role file version and acceptance tests, not training.
- [ ] Every measuring instrument in use shows certificate reference, valid-until date and status.
- [ ] Out-of-tolerance events link to an NCR with impact assessment.
- [ ] No task with zero competent performers is shown as running.
- [ ] Missing prerequisites, pending approvals, qualified decisions and open questions are listed under "Open decisions and next actions", each with an owner and status.

### Adoption gates (before the output is used or published)

- [ ] Each level 3 or 4 evidence record is signed by a competent assessor other than the person, and by the person.
- [ ] Qualified authority appointments confirmed by an authority record from top management.
- [ ] All measuring equipment in use is in calibration, confirmed by the equipment owner against the provider's certificate.
- [ ] Out-of-tolerance impact assessed by the Quality owner.

## Worked example

*Fictional example. Fernhill Software Ltd, its people and every figure below are invented for illustration.*

**TCM-01 Field Kit and Quality, extract as at 16 December 2026.** Maintained by the Quality Lead agent; owner Head of Product. The extract shows the Field Kit goods-in and hold rows; the full matrix lists every route step owner. Trigger: SOP-QMS-003 v1.1 and new WI-QMS-004 v1.0, both effective 14 December 2026, from CAPA-2026-07 actions A2 and A4.

**Matrix extract.**

| Person or agent | Competence | Doc and rev | Register rev | Level | Evidence | Assessor | Valid until | Authority | Status |
|---|---|---|---|---|---|---|---|---|---|
| Operations assistant | Goods-in inspection, Field Kit | SOP-QMS-003 v1.1 | v1.1 | 3 | Observed, v1.1 walk-through on a synthetic receipt, 13 Dec (record OBS-2026-21) | Head of Product | 14 Dec 2027 | None | CURRENT |
| Operations assistant | Charger thermal check | WI-QMS-004 v1.0 | v1.0 | 3 | Observed: 5 chargers, results matched the assessor's repeat, 13 Dec (OBS-2026-22) | Head of Product | 14 Dec 2027 | None | CURRENT |
| Operations assistant | Quarantine and labelling | SOP-QMS-001 v1.0 | v1.0 | 3 | Observed on 2 Dec containment of lot A-2611 (photo and QUAR-01 record) | Head of Product | 2 Dec 2027 | None | CURRENT |
| Onboarding specialist 1 | Setup Day kit hold check | SOP-OPS-003 v1.1 | v1.1 | 3 | Observed on visit SD-118, 1 Dec 2026 | Customer success lead | 1 Dec 2027 | None | CURRENT |
| Onboarding specialist 2 | Setup Day kit hold check | SOP-OPS-003 v1.0 | v1.1 | 3 | Observed on v1.0 only, 1 Oct 2026 | Customer success lead | 1 Oct 2027 | None | RETRAIN: REVISION CHANGED |
| Finance and operations manager | Goods-in inspection, Field Kit | SOP-QMS-003 v1.0 | v1.1 | 3 | Observed, 3 Nov 2026 (OBS-2026-17) | Head of Product | 3 Nov 2027 | None | RETRAIN: REVISION CHANGED |
| Head of Product | Charger thermal check (WI-QMS-004 author and assessor) | WI-QMS-004 v1.0 | v1.0 | Unknown | Unknown: no independent observation on file; the external quality auditor to observe at IA-2027-01 | None yet | Unknown | AR-Q-2026-01 (decisions, not this task) | OPEN: evidence requested |
| Quality Lead agent | NCR drafting and hold request drafting | Role file v1.0 | v1.0 | 3 (capped by SHADOW mode) | Acceptance tests (VALIDATION.md, synthetic cases), run 20 Nov 2026 | Not applicable | Role file revision | None | CURRENT |

The 10 December thermal check of the 60 replacement chargers in lot A-2615 came before WI-QMS-004 was effective, so the operations assistant performed it at level 2, under the Head of Product's direct supervision, with each result countersigned; the matrix records that as supervised work, not as competence.

Onboarding specialist 2 does not perform the hold check alone until observed on v1.1. The finance and operations manager is the goods-in backup; until observed on v1.1 they may not do charger thermal checks, so on the operations assistant's days off FK-ACC receipts wait unreleased.

**Qualified authority.**

| Authority | Holder | Deputy | Basis | Record | Expiry |
|---|---|---|---|---|---|
| Hold issue and lift; disposition and concession; field action scope; residual risk; document approval (quality) | Head of Product | CTO | Appointed by the CEO; product knowledge; internal course on nonconformity handling | AR-Q-2026-01 | 30 Sep 2027 |

**Measuring equipment.**

| ID | Description | Used for | Certificate | Valid until | Status |
|---|---|---|---|---|---|
| EQ-Q-01 | Thermocouple temperature meter with surface probe | Charger case temperature, WI-QMS-004 | Calibration provider certificate CAL-24117, calibrated 12 Nov 2026; provider's accreditation checked on the accreditation body's register, 14 Dec | 30 Jun 2027 | IN CALIBRATION |

EQ-Q-01 was in calibration for the 3 to 4 December tests on lot A-2611, as the NCR records; no result sat close enough to the limit for the stated uncertainty to make it inconclusive.

**Honest gap:** the Head of Product's authority rests on appointment and product knowledge, not a formal quality qualification, and the same person assesses for most Field Kit tasks, so those assessments are not independently checked. The contracted external quality auditor will sample observation records at IA-2027-01; the CEO will decide on formal training at management review. Owner: CEO; review 27 January 2027.

**Open decisions and next actions, 16 December.**

| # | Decision or action | Owner | What it unblocks | Status |
|---|---|---|---|---|
| 1 | Observe onboarding specialist 2 on SOP-OPS-003 v1.1 | Customer success lead | Setup Day hold check cover | OPEN |
| 2 | Observe the finance and operations manager on SOP-QMS-003 v1.1 and WI-QMS-004 | Head of Product | Goods-in backup | OPEN |
| 3 | Independent observation of the Head of Product as thermal check assessor | External quality auditor | Assessor evidence | OPEN, at IA-2027-01 |
| 4 | Decide on formal quality training for the authority holder | CEO | AR-Q-2026-01 basis | OPEN, MR-2027-01 |

## Common mistakes

- **Read-and-sign as competence.** Opening a document proves nothing about doing the task.
- **Missing the revision.** Competent on v1.0 is not competent on v1.1 when the steps changed.
- **Competence mistaken for authority.** The best inspector may still have no right to decide disposition.
- **Agent signing for people.** An agent records pointers; people sign their own records.
- **Using equipment without checking its date.** A measurement from an out-of-calibration meter is not evidence.
- **Filling gaps with whoever is around.** No competent performer, no step.
