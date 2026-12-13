# Controlled document register and document header

Executes the document control part of route R01 (controlled documents, process ownership and training). The procedure body of any SOP uses the Operations [SOP meta-template](../../operations/templates/SOP_TEMPLATE.md); this template adds the control layer around it: the register, the controlled header, the change request and the withdrawal of obsolete copies. Training needs raised by a change go to the [training and competence matrix](TRAINING_AND_COMPETENCE_MATRIX.md).

## Purpose

Make sure everyone uses the current approved version of each document, nobody uses an obsolete one by accident, and every change is assessed, approved, communicated and trained before it takes effect. The register is the single list of what is controlled, who owns it, which revision is current and where it is used.

This maps to ISO 9001 clause 7.5 on documented information (ISO 9001:2015 numbering), and supports 7.2 and 7.3 through the training link. The mapping helps a business that uses ISO 9001; it is not a claim of conformity. Certification is a separate external process by an accredited certification body. Check against the edition you hold.

## When to use (and when not)

Use it:

- whenever a procedure, work instruction, form, specification or policy is created, changed, reviewed or withdrawn, including after an NCR, audit or CAPA;
- when an external document the business relies on (datasheet, supplier quality agreement) arrives or changes.

Do not use it:

- for records (completed forms, results, signed sheets): they are evidence, never revised; corrections are appended;
- for drafts, which stay out of point-of-use locations;
- to make a change effective by uploading it: effectiveness needs approval, a date, communication and training.

## Inputs and evidence

| Input | Source |
|---|---|
| Current register and library | Controlled document library (restricted edit rights) |
| Route or rule implemented | `../ROUTES.md`, owning function's routes |
| Change trigger | NCR, CAPA, audit finding, lesson, review due |
| Affected processes, products, people, documents and point-of-use copies | Process owner, register cross-references, competence matrix, site walk-round |
| External documents | Issuer, through a verified channel |
| Retention and legal hold policy | Private profile reference |

## Template

### 1. Register (one row per controlled document)

| Column | Heading | Rule |
|---|---|---|
| A | Document ID | QM-, SOP-, WI-, FRM-, SPEC-, EXT- prefix and number |
| B | Title | Verb and object for procedures |
| C | Type | Policy, SOP, work instruction, form, specification, external |
| D | Owning function and route | for example Quality R03 |
| E | Owner (role) | |
| F | Approver (role) | Independent of the author for material content |
| G | Current revision | |
| H | Effective date | |
| I | Review interval (months) | At most 12 unless the owner records a reason |
| J | Review due | `=EDATE(H2,I2)` |
| K | Review status | `=IF(TODAY()>J2,"OVERDUE",IF(TODAY()>J2-30,"DUE SOON","OK"))` |
| L | Point-of-use locations | Library path; physical locations with copy numbers |
| M | Training required (Y/N) and matrix reference | |
| N | Supersedes | Previous revision |
| O | Status | Draft, in review, approved awaiting effect, effective, superseded, withdrawn |
| P | Issuer (external documents only) and how verified | |

Overdue reviews: `=COUNTIF(K:K,"OVERDUE")`. Never delete a row; a withdrawn document keeps its row and history.

### 2. Controlled document header (top of every controlled document)

| Field | Entry |
|---|---|
| Document ID and title | |
| Revision and status | |
| Effective date and review due | |
| Owner and approver (roles), approval record reference | |
| Applies to (entity, site, products or services, systems) | |
| Does not apply to | |
| Route and rules implemented | |
| Supersedes | |
| Related documents and forms | |
| Training required | Who, by when, how competence is shown |
| Uncontrolled when printed | "Printed copies are uncontrolled unless stamped with a copy number on the register" |

For an SOP, this header replaces the header table in section 1 of the SOP meta-template; sections 2 onwards of the meta-template follow unchanged.

### 3. Change request and impact assessment

| Field | Entry |
|---|---|
| Change request ID | DCR-YYYY-NN |
| Document(s) and current revision | |
| Trigger and linked record (NCR, CAPA, audit, lesson) | |
| Proposed change (summary and marked-up draft link) | |
| Reason and expected effect | |
| Impact: other documents, forms, systems, products, lots in progress, suppliers, customers, training, equipment | |
| Risk class (Q0 to Q4) and whether independent review is needed | |
| Devil's Advocate challenge (material changes) | |
| Verification of draft against actual practice (walk-through by a first-time performer) | |
| Approver decision, date, effective date | |
| Communication sent to (roles) and acknowledgement | |
| Training completed and competence observed before effective date (Y/N) | |
| Obsolete copies withdrawn (list, by whom, when) | |
| Read-back at each point of use | |

### 4. Withdrawal record (per obsolete copy)

Record copy location, revision found, who removed it, date and time, and whether destroyed, archived marked SUPERSEDED or retained for legal hold.

### 5. Records retention pointer

Each document lists the records it produces, with their retention period and owner from the business's retention policy. The register does not set retention; the policy and qualified counsel do.

### 6. Open decisions and next actions

| # | Decision or action | Owner | What it unblocks | Status |
|---|---|---|---|---|
| | | | | OPEN / PENDING approval / DONE |

List every missing prerequisite, data request, pending approval, qualified decision and open question, each with an owner.

## How an agent runs it

1. **Open the change** from the trigger; list affected items and draft the impact assessment.
2. **If prerequisites are missing.** If any of these is missing (the current register, the change trigger and linked record, the affected processes and point-of-use copies, the named approver, the training needs, or a verified channel for an external document), do not wait silently: proceed with labelled assumptions in its place, and list each missing prerequisite under "Open decisions and next actions" at the end of the output, with the action, an owner and what it unblocks. If no independent reviewer or verifier is available, record your own check notes and list independent review as a next action with an owner; self-review never closes an adoption gate. An assumption never stands in for an approval, an observation or a qualified human decision: a missing approval blocks use, not drafting. An Unknown hold, containment, custody or disposition state is treated as held and not contained, never as clear; only a named qualified human places a hold, lifts it or decides disposition, and no assumption, Unknown or self-review substitutes for that decision. A missing prerequisite never makes a draft effective.
3. **Draft** in the draft area using the header and, for procedures, the SOP meta-template.
4. **Arrange challenge and verification.** For material changes request the Devil's Advocate and a walk-through by someone who has not done the task.
5. **Present for approval** to the named approver with impact, training plan and withdrawal list.
6. **After approval, and only under a separate live-write authority record and frozen action envelope** (CORE_RULES.md rule 4, RECORDS.md), update the register, publish the approved revision to the library, list physical copies to withdraw, and send communication. Approval of the document is not authority to execute these writes; without the authority record the agent prepares them and stops. Track acknowledgements and training to the matrix.
7. **Read back.** Confirm the current revision at every listed point of use, with evidence from the person there for physical locations.
8. **Monitor reviews** weekly and report due or overdue documents.

**What the agent may do alone.** Maintain the register fields it is permitted to write; draft documents and change requests; compute review dates; list affected items; prepare approved communications and send them only when a live-write authority record and action envelope authorise that send; track acknowledgements; report overdue reviews and missing training.

**What the agent may not do alone.** Approve a document or its own draft; set an effective date; publish a draft to a point-of-use location; physically remove or destroy a printed copy (a person does, and records it); mark training complete or competence observed for anyone; edit a superseded revision; accept an external document without verifying its source; treat upload as effectiveness. Approvers: the register's named approver for each document; the Quality owner for QMS documents; the process owner confirms practice matches.

## Quality checklist

A first draft must pass every draft quality item. Adoption gates stay open until the output is adopted, and nothing is used or published while any gate is open. A field marked Unknown, with how and from whom the answer will be obtained, passes draft quality; an invented value never does.

### Draft quality (a first draft must pass these)

- [ ] Every controlled document known to be in use appears on the register with owner, revision and review due; documents whose location or revision is not yet known are marked Unknown, with who will find out.
- [ ] Header complete; "does not apply to" filled.
- [ ] Change request links its trigger and lists impact on lots in progress, training and other documents.
- [ ] A named approver independent of the author for material content is proposed.
- [ ] Every point-of-use copy, physical and digital, is listed for withdrawal or read-back.
- [ ] External documents show issuer and how they were, or will be, verified.
- [ ] The draft stays in the draft area; no draft is shown as effective.
- [ ] Every Unknown names how and from whom the answer will be obtained; no value is invented, and every cited ID is defined in this output or in the record it links to.
- [ ] Missing prerequisites, pending approvals, qualified decisions and open questions are listed under "Open decisions and next actions", each with an owner and status.

### Adoption gates (before the output is used or published)

- [ ] Devil's Advocate challenge recorded for material changes.
- [ ] Draft verified against actual practice by a first-time performer.
- [ ] Approved by the independent approver, with approval record and effective date; publication only under a separate live-write authority record.
- [ ] Communication sent and acknowledged.
- [ ] Training done and competence observed before the effective date where required.
- [ ] Every obsolete copy withdrawn and recorded by a named person.
- [ ] Read-back evidence for each point of use.
- [ ] Superseded revisions retained and locked.

## Worked example

*Fictional example. Fernhill Software Ltd, its people, suppliers and every record below are invented for illustration.*

**Change request DCR-2026-04, opened 8 December 2026 by the Quality Lead agent.** Trigger: CAPA-2026-07 action A2 (charger thermal behaviour not checked at goods-in; see NCR-2026-11). Documents: new WI-QMS-004 v1.0 "Check vehicle charger temperature at goods-in"; SOP-QMS-003 v1.0 to v1.1 "Goods-in inspection for Field Kit items", adding a step to run WI-QMS-004 for every FK-ACC charger lot and stating which characteristics are checked at what sample size. Risk class: Q2 (changed method).

**Impact assessment.** SOP-OPS-002 unaffected; FMEA-FK-01 revision 2 (A3) sources the critical characteristic; EQ-Q-01 must be registered first (A5, done 14 Dec). Lots in progress: replacement lot A-2615 arriving 10 Dec would be checked before the effective date, so the Head of Product approved a supervised use of the draft method for that lot only, recorded on the CAPA and the hold record, not as an effective document. Training: operations assistant, then a second person (later MR-2027-01 action).

**Challenge and verification.** The shared reviewer agent, as Devil's Advocate, asked what happens if the meter is out of calibration on receipt day: WI-QMS-004 step 1 now checks the EQ-Q-01 calibration status and stops if expired. The customer success lead, who had never checked a charger, followed the draft on 9 December; the warm-up time was unclear, so step 4 now states the enclosure temperature to reach before timing starts.

**Approval.** The CTO, as deputy, approved both on 11 December, effective 14 December 2026 (approval record QA-AR-2026-12), because the Head of Product co-authored the method and may not approve it. Communication sent on 11 December to the operations assistant, finance and operations manager and customer success lead; all three acknowledged by 12 December. Training before the effective date: operations assistant trained 12 December, observed competent 13 December by the Head of Product (TCM-01, OBS-2026-21 and OBS-2026-22).

**Header extract, WI-QMS-004.**

| Field | Entry |
|---|---|
| Document ID and title | WI-QMS-004 Check vehicle charger temperature at goods-in |
| Revision and status | 1.0, effective |
| Effective date and review due | 14 December 2026; 14 June 2027 |
| Owner and approver, approval record | Head of Product; CTO; QA-AR-2026-12 |
| Applies to | FK-ACC vehicle chargers at goods-in, Fernhill store room |
| Does not apply to | FK-T8 tablets; chargers returned from the field (they go to QUAR-01 under the hold record) |
| Route and rules implemented | R03; FMEA-FK-01 line FK-01-07 |
| Supersedes | None (new) |
| Related documents and forms | SOP-QMS-003 v1.1; EQ-Q-01 |
| Training required | Goods-in performers, observed competent before first unsupervised use |
| Uncontrolled when printed | Footer as standard |

**Register extract after approval.**

| ID | Title | Owner | Rev | Effective | Review due | Point of use | Training | Status |
|---|---|---|---|---|---|---|---|---|
| SOP-QMS-003 | Goods-in inspection for Field Kit items | Head of Product | 1.1 | 14 Dec 2026 | 14 Dec 2027 | Library; goods-in bench copy 1 | Y, TCM-01 | Effective |
| WI-QMS-004 | Check vehicle charger temperature at goods-in | Head of Product | 1.0 | 14 Dec 2026 | 14 Jun 2027 | Library; goods-in bench copy 1 | Y, TCM-01 | Effective |
| SOP-OPS-002 | Courier dispatch of Field Kits | Finance and operations manager | 1.1 | 1 Dec 2026 | 1 Dec 2027 | Library; packing bench copy 1 | Y | Effective |
| EXT-022-01 | Vehicle charger datasheet (SUP-022) | Head of Product | Issue 3 | 4 Dec 2026 | On supplier change | Library | N | Effective; verified with SUP-022 by phone on a known number |

**Withdrawal.** SOP-QMS-003 v1.0 bench copy 1 removed by the operations assistant on 14 December at 09:05, marked SUPERSEDED and archived. Read-back: the operations assistant confirmed by photo that the bench now holds v1.1 copy 1 and WI-QMS-004 copy 1; the Quality Lead agent read back the library on 14 December: both current revisions published, v1.0 locked as superseded with its history kept.

**Later: the obsolete SOP-OPS-002 copy.** Internal audit IA-2027-01 on 20 January 2027 found a printed SOP-OPS-002 v1.0 at the packing bench (NCR-2027-02). v1.1 had been effective since 1 December, but its change request listed only the library copy; nobody had recorded an October print. The auditor removed it at 10:20; the finance and operations manager recorded the withdrawal, and every change now requires a walk-round of the store room and benches.

**Honest gap:** the register cannot detect copies printed without being recorded; the "uncontrolled when printed" footer and the walk-round reduce, but do not remove, that risk. Owner: Head of Product with the finance and operations manager; review at the July 2027 audit.

**Open decisions and next actions, 20 January 2027.**

| # | Decision or action | Owner | What it unblocks | Status |
|---|---|---|---|---|
| 1 | Investigate whether the obsolete SOP-OPS-002 print was used (NCR-2027-02) | Finance and operations manager | NCR-2027-02 closure | OPEN |
| 2 | Train and observe a second goods-in performer on WI-QMS-004 (MR-2027-01-A2) | Head of Product | Holiday cover | OPEN |

## Common mistakes

- **Effective on upload.** A file in the library is not trained, communicated or approved.
- **Forgetting the printed copy.** The obsolete version on the bench is the one people use.
- **Author approves own material change.** Use an independent approver or the deputy.
- **Editing a record as if it were a document.** Records are evidence; append corrections.
- **No impact on lots in progress.** A new method mid-lot needs a recorded decision.
