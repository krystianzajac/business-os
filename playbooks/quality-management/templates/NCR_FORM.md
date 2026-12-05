# Non-conformance report (NCR) form

Executes route R05 (non-conformance, stop-ship and disposition) and feeds R06 and R07 in `../ROUTES.md`. Scope and containment live in the [hold and release record](HOLD_AND_RELEASE_RECORD.md); systemic or repeated causes go to the [CAPA and root cause worksheet](CAPA_AND_ROOT_CAUSE.md). Supports ISO 9001 clauses 8.7 (control of nonconforming outputs) and 10.2 (nonconformity and corrective action).

## Purpose

An NCR carries one credible signal that something does not, or may not, meet its requirement from first signal to a recorded, qualified disposition: what was observed against which requirement, how bad it could be, what is affected or plausibly affected, what stopped it spreading, and who decided what happens, on what evidence. It preserves the original signal and every original failure.

An NCR is not the hold (the hold record is the enforceable control) and not a CAPA. Severity comes from potential harm and extent, never from a proven cause.

Clause references are a map for businesses using ISO 9001, not a claim of conformity; certification is a separate external process by an accredited certification body.

## When to use (and when not)

Use it:

- for any credible or suspected failure of a product, service, software release or process output against a stated requirement, including supplier notices, defect complaints, failed inspections, out-of-calibration instruments, trace gaps and audit findings;
- whenever a hold is requested, so the hold has a reason and an owner.

Do not use it:

- to record an opinion or improvement idea with no requirement behind it (capture it in the backlog, common §10);
- as the customer case (CX owns it, linked by pointer);
- to change a specification or acceptance criterion (that is R02 change control); a concession on an NCR is never a specification change.

## Inputs and evidence

| Input | Source |
|---|---|
| Original signal, verbatim, with time received and channel | Supplier notice, CX case, inspection record, audit finding, monitoring alert |
| Requirement breached or at risk, with revision | Specification, datasheet, SOP, contract acceptance criteria |
| Affected items: SKU, lot, serial, build, job, version, location | Stock record, trace record, build or job record |
| Current hold register revision and any existing hold | QMS register |
| Inspection and test results, including failures and inconclusive results | Raw results with instrument ID and calibration status at time of test |
| Distribution: what has left, to whom | Ops shipment records; CX holds customer identity |

## Template

### 1. Header

| Field | Entry |
|---|---|
| NCR ID | NCR-YYYY-NN |
| Raised (UTC time), by | |
| Original signal (verbatim or pointer to immutable copy) | |
| Source type | Supplier, customer, internal inspection, audit, monitoring, other |
| Requirement and revision | |
| Local risk label and common class | Q3 CONSEQUENTIAL by default until triaged |
| Linked records | Hold ID, CX case, Ops exceptions, CAPA, supplier record |
| NCR owner (Quality) and qualified disposition authority | |

### 2. Description and severity

| Field | Entry |
|---|---|
| What was observed (facts only, with source and time) | |
| Suspected cause, if any (labelled hypothesis until tested in the CAPA) | |
| Status | Suspected / confirmed nonconforming / not nonconforming (with evidence) |
| Potential harm (safety, legal, customer, financial, data) | |
| Severity | Critical / major / minor, set by potential harm and extent, not by proven cause |
| Reason for severity | |
| Escalated to Quality owner or deputy (time, acknowledgement) | |

### 3. Scope

| Item | Affected (evidence) | Plausibly affected (reason) | Out of scope (evidence, decided by) | Location or custody |
|---|---|---|---|---|
| | | | | |

Expand scope conservatively when trace is incomplete; out of scope needs evidence and a named Quality decision.

### 4. Containment summary

Detail lives in the hold record. Summarise: hold ID and revision; units contained, not confirmed contained and unknown; time from first signal to verified containment.

### 5. Investigation evidence

| # | Test or check | Method and instrument (calibration valid at test time) | Sample and selection | Result (raw, including failures) | By, witness | Date |
|---|---|---|---|---|---|---|
| | | | | | | |

Retests require an approved rationale. Never delete or overwrite an original failure. Before a failed result counts as a product defect, record whether the instrument and method were confirmed sound; a fault in the test itself is recorded against the measuring resource, so test reliability is tracked apart from product defects.

### 6. Disposition

| Field | Entry |
|---|---|
| Option per scope line | Reject and return / scrap / rework or repair with revalidation / use as is under concession / field action via R07 |
| Rationale and evidence | |
| Conditions, permitted quantity, expiry | |
| Other approvals required (Engineering, Legal, customer) | |
| Disposition decision ID, decided by (qualified human), date | |
| Independent check of evidence (verifier, date) | |
| Execution owner and receipt (Ops, CX, Finance) | |

A concession cannot waive a safety or legal requirement and does not approve future lots.

### 7. Closure

| Field | Entry |
|---|---|
| Disposition executed and verified (receipts) | |
| Hold status (active, lifted per scope line, with hold revision) | |
| CAPA required? If no, documented rationale and trend link | |
| Linked customer, supplier and stock records updated (references) | |
| Closed by, date; reopen history | |

Register formulas (one row per NCR): open `=COUNTIF(Status,"<>closed")`; open over 30 days `=COUNTIFS(Status,"<>closed",Raised,"<"&TODAY()-30)`. For low volume report counts with exposure, not rates.

### 8. Open decisions and next actions

| # | Decision or action | Owner | What it unblocks | Status |
|---|---|---|---|---|
| | | | | OPEN / PENDING approval / DONE |

List every missing prerequisite, data request, pending approval, qualified decision and open question, each with an owner.

## How an agent runs it

1. **Open on signal.** Create the NCR at once, store the original signal immutably, set Q3 until triaged.
2. **Escalate first, analyse second.** Notify the Quality owner and deputy through the tested path immediately for any potential safety or customer harm; draft the hold request in the [hold and release record](HOLD_AND_RELEASE_RECORD.md) without waiting for review.
3. **If prerequisites are missing.** If any of these is missing (the original signal copy, the requirement and its revision, stock and trace records, the current hold register revision, raw test results with calibration status, or a reachable Quality owner or deputy), do not wait silently: proceed with labelled assumptions in its place, and list each missing prerequisite under "Open decisions and next actions" at the end of the output, with the action, an owner and what it unblocks. If no independent reviewer or verifier is available, record your own check notes and list independent review as a next action with an owner; self-review never closes an adoption gate. An assumption never stands in for an approval, an observation or a qualified human decision: a missing approval blocks use, not drafting. An Unknown hold, containment, custody or disposition state is treated as held and not contained, never as clear; only a named qualified human places a hold, lifts it or decides disposition, and no assumption, Unknown or self-review substitutes for that decision. Missing prerequisites and open gates never delay escalation, a hold request or pre-authorised containment.
4. **Scope from records.** Pull lots, serials and shipments from the stock and trace records; list affected, plausibly affected and candidate out-of-scope lines with the evidence for each.
5. **Collect evidence** exactly as produced, including failures, inconclusive results and calibration status.
6. **Prepare the disposition pack** (options, evidence, residual risk, cost, other approvers) for independent challenge and verification before the qualified human decides.
7. **Track execution.** Chase Ops, CX and Finance receipts; close only when the checklist passes and the CAPA decision is recorded.

**What the agent may do alone.** Open and update the NCR, draft hold requests, initiate pre-authorised safe containment requests (stop allocation, pick and dispatch of affected items through Ops), collect and organise evidence, compute scope from records, prepare options and recommendations, chase acknowledgements, and propose closure.

**What the agent may not do alone.** Set severity below the default without the Quality owner; declare items out of scope; decide disposition, concession or recall scope; lift or narrow a hold; perform or sign a physical inspection; contact customers (CX does, XFI-06) or suppliers outside the procurement owner's channel; close an NCR; edit an original result. Approvers: the named qualified Quality owner (Fernhill: Head of Product, deputy CTO) for severity, scope and disposition; Engineering, Legal or the customer where the disposition requires it.

## Quality checklist

A first draft must pass every draft quality item. Adoption gates stay open until the NCR is adopted, and no disposition is executed and nothing is closed or relied on while any gate is open. A field marked Unknown, with how and from whom the answer will be obtained, passes draft quality; an invented value never does. An open gate never delays escalation, a hold request or pre-authorised containment.

### Draft quality (a first draft must pass these)

- [ ] Original signal preserved verbatim with time and source; escalation to the Quality owner and deputy sent, with the time.
- [ ] Requirement and revision named; severity based on potential harm and extent, with reason; a severity the Quality owner has not confirmed is shown as proposed.
- [ ] Scope lists affected, plausibly affected and candidate out-of-scope lines, each with its evidence; scope is expanded conservatively where trace is incomplete.
- [ ] Linked hold record shows contained, not confirmed contained and unknown units separately; unknown is treated as not confirmed contained.
- [ ] All test results recorded, including failures and inconclusive results, with instrument calibration status at test time; no result from an instrument of invalid or Unknown calibration is relied on.
- [ ] Observed condition kept apart from any suspected cause, which stays labelled hypothesis until verified.
- [ ] Failed tests show whether the instrument and method were checked; test faults are recorded apart from product defects.
- [ ] The disposition pack lists options, evidence, residual risk, conditions and the approvers each option needs; no disposition is recorded as decided without the qualified human's decision ID.
- [ ] Whether a CAPA is needed is proposed, with a rationale.
- [ ] Every Unknown names how and from whom the answer will be obtained; no value is invented, and every cited ID is defined in this output or in the record it links to.
- [ ] Missing prerequisites, pending approvals, qualified decisions and open questions are listed under "Open decisions and next actions", each with an owner and status.

### Adoption gates (before a disposition is executed or the NCR is closed)

- [ ] Escalation acknowledged by the Quality owner or deputy, with the time.
- [ ] Severity (and any setting below the default), and every out-of-scope line, are decided by the named qualified Quality owner, with evidence and a named decision.
- [ ] Disposition decided by the named qualified human (never by an agent), independently verified, with conditions and execution receipts.
- [ ] CAPA decision recorded by the Quality owner, with rationale if no CAPA.
- [ ] Linked customer, supplier and stock records updated before closure.
- [ ] No closure while any scope line has an active hold without a recorded owner and next review; any lift is the qualified human's separate decision on the hold record.

## Worked example

*Fictional example. Fernhill Software Ltd, its suppliers, customers and every figure below are invented for illustration.*

**NCR-2026-11.** Raised 2 December 2026 at 14:11 by the Quality Lead agent. Original signal: SUP-022's email to the Head of Product received at 14:10, "some vehicle chargers in batch A-2611 may overheat", stored as an immutable copy. Source type: supplier. Requirement: FK-ACC specification revision B, which calls up the charger datasheet's case surface temperature limit. Risk label Q3 CONSEQUENTIAL. Linked: hold QH-2026-03, Ops exceptions EX-2026-041 to EX-2026-044, CAPA-2026-07 (from 4 December), CX cases for nine customers. Owner and disposition authority: Head of Product; deputy: CTO.

**Description and severity.** Observed: a supplier statement only. Status: suspected. Potential harm: an overheating charger in a parked van could damage property or injure a user. Severity: critical (safety hazard, units already with customers), proposed by the agent and confirmed by the Head of Product at 14:20. The Head of Product read the notice at 14:10 and issued the hold at once; the agent sent the escalation to the CTO as deputy at 14:12 (acknowledged 14:15).

**Scope.**

| Item | Affected | Plausibly affected | Out of scope | Custody |
|---|---|---|---|---|
| FK-ACC lot A-2611 (60 packs) | All 60, named in the supplier notice | | | 39 shelf, 12 packed for ORD-2026-1184, 9 shipped |
| FK-ACC lot A-2610 | | Considered: same supplier and part | Yes, decided by Head of Product 16:15: supplier traceability statement plus a direct check of PCB date codes on 3 chargers, all before the sub-supplier change | Store room |
| FK-T8 tablets | | | Yes, decided by Head of Product 16:15: separate part and supplier, no shared component (bill of materials FK-T8 revision C) | Store room |

**Containment summary.** Hold QH-2026-03 revision 1 issued 14:10 (QMS revision 15). By 15:55: 51 contained in QUAR-01 with photographed labels; 9 not confirmed contained (shipped in ORD-2026-1171 to ORD-2026-1181); 0 unknown; Setup Day van and returns shelf physically checked empty of A-2611. First signal to verified containment of on-site stock: 1 hour 45 minutes.

**Investigation evidence.** 3 to 4 December: thermal test of 10 quarantined chargers (every fifth by shelf position), 2-hour charge in a warmed enclosure simulating a parked cab, EQ-Q-01 calibrated to 30 June 2027, by the Head of Product witnessed by the operations assistant: 3 of 10 exceeded the datasheet case surface limit. Date code check of all 51 in QUAR-01 by the operations assistant, witnessed by the Head of Product, 3 December: all carry the new PCB date code. The 9 shipped chargers were not checked; they are assumed to carry it (same lot). SUP-022 confirmed by email on 4 December that it changed PCB sub-supplier in early November without a change notice (a supplier statement, recorded as such).

Status changed to confirmed nonconforming on 4 December. The seven passing chargers were not treated as conforming: they share the changed design and the test shows the lot cannot be relied on.

**Disposition DSP-2026-05**, 7 December, by the Head of Product; CTO reviewed; shared reviewer agent verified evidence against raw results on 7 December. (a) 51 quarantined chargers: reject and return to SUP-022 (Ops executes, Finance credits). (b) 51 cases: re-kit with chargers from lot A-2615 after a 100% thermal check by the draft WI-QMS-004 method, approved in this disposition for lot A-2615 only, new identity A-2611-RK, released only by a separate qualified lift. (c) 9 field units: R07 field action, replace the charger; CX lead sends the essential safety notice in Quality-approved wording; the external legal adviser determines any authority notification (LEG-2026-052); Finance reserves exposure.

**Closure status, 18 December.** Return receipt read back 11 December; 51 A-2611-RK packs lifted under hold revision 3; field action: 7 returned and in QUAR-01; 1 customer confirmed disposal in writing, which is a statement, not custody evidence, so that unit stays not confirmed contained until the Head of Product decides whether to accept it; 1 customer unreachable (unknown, treated as not confirmed contained). The NCR stays open. CAPA required: yes (CAPA-2026-07, systemic supplier change and escape).

**Honest gap:** the thermal method was devised on the day and was not a validated method when the test ran; the results justified rejection, not release. WI-QMS-004 now defines it. Owner: Head of Product; method review with the CAPA effectiveness check on 31 March 2027.

**Open decisions and next actions, 18 December.**

| # | Decision or action | Owner | What it unblocks | Status |
|---|---|---|---|---|
| 1 | Keep trying to reach the last field customer through CX's process | CX lead | Field scope line for 1 unit | OPEN |
| 2 | Decide whether the written disposal confirmation is accepted as closure evidence | Head of Product | Field scope line for 1 unit | PENDING approval |
| 3 | Review the WI-QMS-004 method with the CAPA effectiveness check | Head of Product | Method validation status | OPEN |
| 4 | Close the NCR once every scope line is resolved | Head of Product | NCR closure | OPEN |

## Common mistakes

- **Waiting for proof before holding.** Severity comes from potential harm; the cause can come later.
- **Rating severity by the passing samples.** Seven good chargers did not make the lot safe.
- **Narrowing scope by assumption.** "Earlier lots are fine" needs evidence and a named decision.
- **Overwriting the first result.** A passing retest sits beside the failure, never over it.
- **Closing on the return note.** Closure needs every scope line resolved, including units still in the field.
