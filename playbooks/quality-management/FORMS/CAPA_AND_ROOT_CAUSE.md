# CAPA form and root cause worksheet

Executes route R06 (root cause, CAPA and effectiveness) in `../ROUTES.md`. Opened from an [NCR](NCR_FORM.md), audit finding or adverse trend; actions often change the [controlled document register](CONTROLLED_DOCUMENT_REGISTER.md), [risk register and FMEA](RISK_REGISTER_AND_FMEA.md), [training and competence matrix](TRAINING_AND_COMPETENCE_MATRIX.md) or a supplier through the [supplier quality questionnaire](SUPPLIER_QUALITY_QUESTIONNAIRE.md). Supports ISO 9001 clause 10.2 as a map only, not a claim of conformity.

## Purpose

A CAPA finds why a nonconformity happened and why it was not caught, changes the system, and proves the change worked. Correction and containment belong to the NCR and hold. The discipline is to keep apart the symptom, the suspected cause, the tested cause and the remaining uncertainty, and to close on effectiveness evidence over a window set in advance, never because actions were done.

## When to use (and when not)

Use it:

- for any systemic, repeated, high-consequence or unexplained material NCR;
- for major audit findings and adverse trends (complaints, escapes, supplier drift);
- when an escape occurred, to find why detection failed as well as why the defect occurred.

Do not use it:

- for an isolated low-impact correction; close that on the NCR with a documented rationale and trend link;
- to decide disposition or lift a hold (those stay with the NCR and hold record, CAPA status never changes them);
- to assign blame; the worksheet looks for process causes and treats a person only as a cause with proof.

## Inputs and evidence

| Input | Source |
|---|---|
| NCR, raw evidence and causal timeline | QMS |
| Process documents in force at the time, with revision | Controlled document register |
| Inspection, test, trace and calibration records | QMS, stock record, equipment register |
| Supplier statements and change history | Supplier record (data, not authority) |
| Prior NCRs and CAPAs for the same failure mode | QMS trend |

## Template

### 1. Header

| Field | Entry |
|---|---|
| CAPA ID, opened, source (NCR, audit, trend) | |
| Problem statement (what, where, when, how many, against which requirement) | |
| CAPA owner (process owner) and Quality verifier | |
| Risk label | |
| Correction and containment already in place (pointer to NCR and hold) | |

### 2. Timeline

| Date and time | Event | Source |
|---|---|---|
| | | |

### 3. Five whys (run twice: once for occurrence, once for escape)

| Why | Answer | Evidence for | Status |
|---|---|---|---|
| 1 | | | hypothesis / tested / rejected |
| 2 | | | |
| 3 | | | |
| 4 | | | |
| 5 | | | |

Stop when the answer is a cause the business can control and change. Five is a guide, not a rule.

### 4. Fishbone categories for a small product, service or software firm

| Category | Prompt | Candidate causes and status |
|---|---|---|
| Requirements and design | Was the requirement complete, and the critical characteristic identified? | |
| Suppliers and inputs | Did a supplier, part, data source or dependency change? | |
| Method and procedure | Did the SOP exist, say the right thing, and match practice? | |
| People and competence | Was the performer trained and observed competent for this task? | |
| Measurement and inspection | Was the check capable of detecting this failure? | |
| Tools, systems and environment | Did a system, configuration, tool or condition contribute? | |
| Communication and handoffs | Did information reach the right owner in time? | |

### 5. Cause register

| # | Cause | Type (direct, contributing, escape) | Test applied | Result | Status |
|---|---|---|---|---|---|
| | | | | | proved / probable / rejected / uncertain |

If the cause remains uncertain, record the residual risk and keep conservative containment; do not write certainty you do not have.

### 6. Actions

| # | Action | Addresses cause | Owner | Original due | Change route | Done (evidence) | Verified by |
|---|---|---|---|---|---|---|---|
| | | | | | | | |

Owner means the person who accepted the action; write the date beside the name. An action nobody has accepted stays open with Quality.

Extensions keep the original due date and record the new date with a risk assessment.

### 7. Effectiveness plan (set before any action closes)

| Field | Entry |
|---|---|
| Criteria | |
| Cohort and denominator | |
| Window | |
| Leading indicators | |
| Recurrence test | |
| Review date and reviewer | |

### 8. Closure

| Field | Entry |
|---|---|
| Effectiveness result against criteria, with evidence | |
| Residual risk and acceptance (qualified human) | |
| Closed by (independent Quality), date | |
| Reopen history | |

### 9. Open decisions and next actions

| # | Decision or action | Owner | What it unblocks | Status |
|---|---|---|---|---|
| | | | | OPEN / PENDING approval / DONE |

List every missing prerequisite, data request, pending approval, qualified decision and open question, each with an owner.

## How an agent runs it

1. **Rebuild the timeline** from raw records, not memory; mark gaps.
2. **If prerequisites are missing.** If any of these is missing (the NCR and its raw evidence, the documents in force at the time with revisions, inspection, trace and calibration records, supplier statements, the process owner or the people who did the work), do not wait silently: proceed with labelled assumptions in its place, and list each missing prerequisite under "Open decisions and next actions" at the end of the output, with the action, an owner and what it unblocks. If no independent reviewer or verifier is available, record your own check notes and list independent review as a next action with an owner; self-review never closes an adoption gate. An assumption never stands in for an approval, an observation or a qualified human decision: a missing approval blocks use, not drafting. An Unknown hold, containment, custody or disposition state is treated as held and not contained, never as clear; only a named qualified human places a hold, lifts it or decides disposition, and no assumption, Unknown or self-review substitutes for that decision.
3. **Facilitate the worksheet.** Run five whys for occurrence and escape, fill the fishbone with the process owner and people who did the work, and write each cause with the evidence and test that would prove or reject it.
4. **Test causes.** Compare against records, controlled comparisons or retained samples; mark each cause proved, probable, rejected or uncertain.
5. **Draft actions** that remove or detect each proved or probable cause, each with owner, original due date and the change route (document, FMEA, supplier, training).
6. **Draft the effectiveness plan** before actions start and get it agreed.
7. **Track and report.** Chase evidence, record extensions honestly, and present the effectiveness result on the review date to the independent Quality verifier.

**What the agent may do alone.** Build timelines; facilitate and record the worksheet; propose and test cause hypotheses against records; draft actions and effectiveness plans; track due dates; prepare the closure pack; reopen a CAPA and alert the owner when recurrence evidence appears.

**What the agent may not do alone.** Declare a cause proved without the evidence and Quality's agreement; attribute fault to a person; approve a document, FMEA or supplier change (each follows its own route); mark an action done without its evidence; change an original due date; accept residual risk; close a CAPA. Approvers: the process owner for actions; the independent Quality owner (Fernhill: Head of Product, deputy CTO) for cause status, effectiveness and closure; where the Quality owner owns the affected process, the deputy or the contracted external quality auditor verifies.

## Quality checklist

A first draft must pass every draft quality item. Adoption gates stay open until the output is adopted, and nothing is used or published while any gate is open. A field marked Unknown, with how and from whom the answer will be obtained, passes draft quality; an invented value never does.

### Draft quality (a first draft must pass these)

- [ ] Problem statement is specific: what, where, when, how many, against which requirement.
- [ ] Symptom, suspected cause, tested cause and uncertainty are kept apart; inferences are marked as such.
- [ ] Timeline rebuilt from raw records, with sources and gaps marked.
- [ ] Five whys run for both occurrence and escape, each answer with its evidence and status.
- [ ] Every fishbone category considered; empty ones marked "considered, none found".
- [ ] Each cause has a test and a status; no person blamed without proof.
- [ ] Every proved or probable cause has at least one action; every action names its cause, owner, original due date and change route.
- [ ] Effectiveness criteria, cohort, denominator and window drafted before any action closes.
- [ ] Original due dates preserved; extensions risk-assessed; reopen rule stated.
- [ ] Every Unknown names how and from whom the answer will be obtained; no value is invented, and every cited ID is defined in this output or in the record it links to.
- [ ] Missing prerequisites, pending approvals, qualified decisions and open questions are listed under "Open decisions and next actions", each with an owner and status.

### Adoption gates (before the output is used or published)

- [ ] Cause status (proved, probable, rejected, uncertain) agreed by the independent Quality verifier.
- [ ] Actions agreed by the process owner; each change follows its own route (document, FMEA, supplier, training).
- [ ] Effectiveness plan agreed by the independent Quality verifier before any action closes.
- [ ] Each action marked done only on its evidence, verified by a named verifier.
- [ ] Residual risk accepted by a named qualified human, where any remains.
- [ ] Closure on effectiveness evidence against the pre-set criteria, by independent Quality; hold and restart decisions stay separate from CAPA status.

## Worked example

*Fictional example. Fernhill Software Ltd, its suppliers, customers and every figure below are invented for illustration.*

**CAPA-2026-07**, opened 4 December 2026 from NCR-2026-11. Problem: FK-ACC lot A-2611 (60 vehicle chargers, received 24 November from SUP-022) was built with a changed PCB; all 51 chargers checked in quarantine carry the new PCB date code, and the 9 shipped are assumed to (same lot, not checked); 3 of 10 tested exceeded the datasheet case surface temperature limit of FK-ACC specification revision B; 9 reached customers before the supplier's notice on 2 December. CAPA owner: finance and operations manager (goods-in process owner); Quality: Head of Product. Because the Head of Product owns the FK-ACC requirement, the CTO verifies cause status and closure. Correction and containment: hold QH-2026-03, disposition DSP-2026-05.

**Timeline.**

| Date and time | Event | Source |
|---|---|---|
| Early Nov 2026 | SUP-022 changes PCB sub-supplier, no notice | SUP-022 email, 4 Dec |
| 24 Nov | Lot A-2611 received and passed at goods-in | Goods-in record |
| 25 Nov to 2 Dec | 9 packs shipped in ORD-2026-1171 to ORD-2026-1181 | Carrier PODs |
| 2 Dec 14:10 | Supplier notice; hold QH-2026-03 issued | NCR-2026-11, hold record |
| 3 to 4 Dec | Thermal test: 3 of 10 over the limit | NCR-2026-11 investigation evidence |
| Gap | When SUP-022 itself found the fault is not recorded | Asked in SQ-2026-04 |

**Five whys, occurrence.**

| Why | Answer | Evidence for | Status |
|---|---|---|---|
| 1 Why did chargers overheat? | Changed PCB from a new sub-supplier | Date codes on 51 units; SUP-022 email, 4 Dec | Tested |
| 2 Why did a changed design reach Fernhill? | SUP-022 changed sub-supplier without telling customers | SUP-022 email, 4 Dec | Tested |
| 3 Why was Fernhill not told? | Fernhill's supplier terms contain no change notification requirement | Terms reviewed by the finance and operations manager, 5 Dec | Tested |
| 4 Why not? | Accessories were treated as low risk; no FMEA for FK-ACC existed | FMEA-FK-01 revision 1 covers tablet and enrolment only | Tested |

**Five whys, escape.**

| Why | Answer | Evidence for | Status |
|---|---|---|---|
| 1 Why did 9 ship? | Goods-in passed the lot | Goods-in record, 24 Nov | Tested |
| 2 Why did goods-in pass it? | Check was certificate plus visual and function only | SOP-QMS-003 v1.0 | Tested |
| 3 Why no thermal check? | Thermal behaviour not identified as a critical characteristic | No FMEA entry | Tested |
| 4 Why did detection come from the supplier? | Fernhill had no independent detection for this mode | Whys 1 to 3 | Tested |

**Cause register (fishbone summary).**

| # | Cause | Type | Test applied | Result | Status |
|---|---|---|---|---|---|
| K1 | Requirements: thermal limit not a critical characteristic | Escape | FMEA revision 1 reviewed | No FK-ACC lines | Proved |
| K2 | Suppliers: undisclosed PCB change | Direct | Date codes; supplier email | Change confirmed | Proved |
| K3 | Method: goods-in could not detect the mode | Escape | SOP-QMS-003 v1.0 read and walked through | No temperature step | Proved |
| K4 | People: operations assistant followed SOP-QMS-003 correctly | Considered | Goods-in record against the SOP | Steps followed | Rejected |
| K5 | Measurement: no thermal instrument on the register | Contributing | Equipment register reviewed | None listed | Proved |
| K6 | Environment: van cab heat raises charger load | Contributing | Supplier's own data only; cab temperatures not measured | Not yet tested | Probable |
| K7 | Communication: SUP-022's earlier price rise without notice was a weak signal of informal change practice | Contributing | Ops supplier scorecard, Q3 2026 | One earlier change without notice (a £36 price rise) | Probable |

**Actions.**

| # | Action | Cause | Owner | Original due | Change route | Status 18 Dec | Verified by |
|---|---|---|---|---|---|---|---|
| A1 | Supplier quality questionnaire SQ-2026-04 and quality agreement QA-SUP-022 with change notice clause | K2, K7 | Head of Product | 15 Jan 2027 | Supplier (R03), Legal | Questionnaire sent 18 Dec | Pending, CTO |
| A2 | WI-QMS-004 charger thermal check (warmed enclosure simulating a parked cab) and SOP-QMS-003 v1.1 | K3, K6 | Head of Product | 14 Dec | Document control (DCR-2026-04) | Done, effective 14 Dec | Pending, CTO |
| A3 | FMEA-FK-01 revision 2 adding FK-ACC failure modes | K1 | Head of Product with CTO | 18 Dec | FMEA (R02) | Done 16 Dec | Pending, external quality auditor (the CTO co-authored it) |
| A4 | Train and observe the operations assistant on WI-QMS-004 | K3 | Head of Product | 18 Dec | Training matrix TCM-01 | Done 13 Dec | Pending, CTO |
| A5 | Add EQ-Q-01 to the equipment register | K5 | Head of Product | 14 Dec | Training matrix TCM-01 | Done 14 Dec | Pending, CTO |
| A6 | Measure cab temperatures in a parked van on a warm day to test K6 | K6 | Customer success lead | 30 Jun 2027 | None (test) | Open | Pending, CTO |

**Effectiveness plan, agreed 7 December by the CAPA owner and the CTO as verifier.** Criteria: the next three FK-ACC receipts 100% thermal tested with zero failures; any SUP-022 change notified before shipment; no confirmed charger overheating complaint in the 90 days after 14 December. Cohort: every FK-ACC unit received or in the field in that window, reported as a count with exposure (units in the field), not as a rate. Window: 14 December 2026 to 14 March 2027. Leading indicator: SQ-2026-04 returned and verified. Recurrence test: any thermal failure at goods-in or in the field reopens the CAPA. Review: 31 March 2027, CTO.

**Status.** Four of six actions done, none yet verified; the CAPA stays open until the effectiveness evidence is in and the CTO closes it.

**Open decisions and next actions, 18 December.**

| # | Decision or action | Owner | What it unblocks | Status |
|---|---|---|---|---|
| 1 | Verify actions A2 to A5 against their evidence | CTO (A3: external quality auditor) | Action status | PENDING approval |
| 2 | Agree cause status K1 to K7 | CTO | Cause register | PENDING approval |
| 3 | Return and verify SQ-2026-04; sign QA-SUP-022 | Head of Product with Legal | A1, leading indicator | OPEN |
| 4 | Measure cab temperatures (A6) | Customer success lead | K6 status | OPEN |
| 5 | Effectiveness review | CTO | Closure | OPEN, 31 March 2027 |

**Honest gap:** "no complaints in 90 days" is weak evidence with a few hundred chargers in use and customers who may not report warm chargers; the effectiveness case rests mainly on goods-in results and the supplier change notice. The van cab heat cause is probable, not proved, because Fernhill has not measured cab temperatures (action A6). Owner: Head of Product; review 31 March 2027.

## Common mistakes

- **Stopping at "supplier error".** The supplier's change explains occurrence, not why Fernhill could not detect it.
- **Root cause is "human error".** Ask why the process let a competent person miss it.
- **Writing hypotheses as facts.** A cause without a test is still a hypothesis.
- **Closing on done.** Training delivered and SOP edited prove activity, not effect.
- **Setting the effectiveness window after the results.** Decide the cohort and window first.
- **Moving the due date quietly.** Keep the original; record the extension and why.
