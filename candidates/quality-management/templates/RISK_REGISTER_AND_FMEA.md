# Risk register and FMEA worksheet

Executes route R02 (risk, FMEA, design and process change) in `../ROUTES.md`. Feeds the [supplier quality questionnaire](SUPPLIER_QUALITY_QUESTIONNAIRE.md), [training and competence matrix](TRAINING_AND_COMPETENCE_MATRIX.md) and [management review](MANAGEMENT_REVIEW.md); updated from any [NCR](NCR_FORM.md) or [CAPA](CAPA_AND_ROOT_CAUSE.md) revealing an unlisted failure mode.

## Purpose

Find out, before it happens, how a product, service or process could fail the customer, how bad that would be and what control would catch it, then put an owner and date against every gap. The **quality risk register** is the short list of business-level quality risks and opportunities. The **FMEA worksheet** analyses one product, service or process line by line: function, failure mode, effect, cause, controls, action.

Two rules shape both. Scoring is prioritisation, not acceptance. And a high severity cannot disappear into a low multiplied score: any failure mode at or above the severity threshold is actioned or explicitly accepted by a qualified human, whatever its risk priority number (RPN).

Clause references (ISO 9001:2015 structure: 6.1 risks and opportunities, 8.1 operational planning, 8.3 where design applies) are a map, not a claim of conformity. Certification is a separate external process by an accredited body; check against the edition you hold.

## When to use (and when not)

Use it:

- before a new product, service or process goes live, and before a design, supplier, software or process change takes effect;
- when an NCR, complaint or audit shows an unlisted failure mode or a control that did not work;
- at the scheduled review (at least annually) and when the context changes.

Do not use it:

- to accept residual risk (a qualified human does that);
- instead of a qualified safety, electrical or regulatory assessment; link to it;
- to make failed evidence pass retroactively: a changed specification is a change, not a reinterpretation;
- for risks with no quality effect (Finance, IT and Legal keep their own registers).

## Inputs and evidence

| Input | Source |
|---|---|
| Requirements and intended use | Product or Engineering record, current revision |
| Current controls as actually performed | Process owner walk-through; SOPs in the [controlled document register](CONTROLLED_DOCUMENT_REGISTER.md) |
| Failure history | NCRs, CAPAs, complaints, audits |
| Supplier evidence | [Supplier quality questionnaire](SUPPLIER_QUALITY_QUESTIONNAIRE.md) |
| Rating scales and severity threshold | Quality owner's approved scale (section 3) |
| Qualified safety or regulatory assessments | Named competent owner |

## Template

### 1. Quality risk register (one row per risk or opportunity)

Columns (one row per risk or opportunity):

- **A** Risk ID, RR-Q-NN, never reused. **B** Risk or opportunity as cause and effect ("if X, then Y"). **C** Linked FMEA lines, NCRs and CAPAs (pointers).
- **D** Severity (1 to 10, section 3) for the worst credible effect. **E** Likelihood (1 to 10) with its evidence. **F** Current controls as actually done.
- **G** Priority `=D*E`; **H** flag `=IF(D>=Threshold,"SEVERITY ACTION","")`.
- **I** Treatment (reduce, transfer, avoid, accept; accept only with K). **J** Action, one owner, due date.
- **K** Residual risk accepted by (qualified human, date, decision ID); blank means not accepted. **L** Status (open, treated, accepted, closed) and next review.

### 2. FMEA worksheet header

| Field | Entry |
|---|---|
| FMEA ID, title and revision | FMEA-[area]-NN, revision N |
| Scope (product, SKU, configuration revision, service, process steps) | |
| Team (roles; must include the process owner and one person who did not design it) | |
| Scale revision used (section 3) and severity threshold | |
| Trigger; prepared, challenged and approved by; effective and review dates | |

### 3. Rating scales (approve locally, record revision)

| Score | Severity (effect) | Occurrence (evidence) | Detection (before the customer) |
|---|---|---|---|
| 9 to 10 | Possible injury, fire, legal breach | Seen repeatedly, or recent cause with no control | None, or relies on customer or supplier |
| 7 to 8 | Unusable, customer work stopped | Seen more than once here | Sampled, visual only, or wrong characteristic |
| 4 to 6 | Degraded, workaround needed | Plausible, not yet seen here | Right characteristic, on a sample |
| 1 to 3 | Cosmetic or none | No credible mechanism | Every unit, cannot be bypassed |

Unknown occurrence or detection is scored as high (8 or above) until evidence lowers it. **Severity threshold** (default 9): any line at or above it gets an action or a recorded qualified acceptance, whatever the RPN. Severity is never lowered by a control; only a design change reduces severity.

### 4. FMEA lines

Columns (one row per cause):

- **A to E** Line ID (FMEA ID plus number), item or step, function or requirement with revision, failure mode, effect on customer or user.
- **F** Severity (S). **G** Critical characteristic: Y when S is at or above the threshold; it must then appear in the inspection plan and supplier requirements.
- **H** Cause (one per row where controls differ). **I** Occurrence (O) with evidence. **J** Prevention control and **K** detection control, as performed. **L** Detection (D).
- **M** RPN `=F*I*L`. **N** Action flag `=IF(F>=Threshold,"ACTION OR QUALIFIED ACCEPTANCE",IF(M>=RPN_review,"REVIEW",""))`.
- **O** Action, owner, due, linked CAPA or change. **P** Action taken and evidence. **Q** Revised O and D (S only if the design changed). **R** Revised RPN.
- **S** Residual risk decision (qualified human, date, decision ID).

`RPN_review` is a local review prompt, not an acceptance line. Summary formulas: lines flagged `=COUNTIF(N:N,"ACTION*")`; flagged lines with no owner `=COUNTIFS(N:N,"ACTION*",O:O,"")`; open actions past due counted from the board, never from this sheet.

### 5. Change and revision record

| Revision | Date | Trigger | Lines added or changed | Affected documents, inspection plans, supplier requirements, training | Approved by |
|---|---|---|---|---|---|

A revision adding a critical characteristic is not effective until each downstream change has an owner and date.

### 6. Open decisions and next actions

| # | Decision or action | Owner | What it unblocks | Status |
|---|---|---|---|---|
| | | | | OPEN / PENDING approval / DONE |

List every missing prerequisite, data request, pending approval, qualified decision and open question, each with an owner.

## How an agent runs it

1. **Gather** requirements, SOPs, failure history and supplier evidence, with source and as-of.
2. **If prerequisites are missing.** If any of these is missing (requirements and intended use with revision, current controls as performed, failure history, supplier evidence, the approved rating scale, or a qualified safety or regulatory assessment), do not wait silently: proceed with labelled assumptions in its place, and list each missing prerequisite under "Open decisions and next actions" at the end of the output, with the action, an owner and what it unblocks. If no independent reviewer or verifier is available, record your own check notes and list independent review as a next action with an owner; self-review never closes an adoption gate. An assumption never stands in for an approval, an observation or a qualified human decision: a missing approval blocks use, not drafting. An Unknown hold, containment, custody or disposition state is treated as held and not contained, never as clear; only a named qualified human places a hold, lifts it or decides disposition, and no assumption, Unknown or self-review substitutes for that decision. Unknown occurrence or detection is scored high, never low.
3. **Draft lines**, including negative cases (supplier change, wrong revision, environmental extremes, foreseeable misuse). Mark each score with its evidence or `ASSUMPTION`.
4. **Walk the process** with the owner; an SOP saying "inspect" is not a detection control until someone shows what is checked.
5. **Flag** severity lines and critical characteristics, and the documents, inspection plans and supplier terms they touch.
6. **Challenge**: independent Devil's Advocate before approval.
7. **Route** actions to the board, residual risk to the qualified owner, cross-function effects as handoffs.
8. **Revise** on every trigger; never overwrite a past score.

**What the agent may do alone.** Draft and update the worksheet and register in the private workspace; propose scores with evidence; flag severity lines; propose actions and revisions; chase owners; prepare the residual risk decision pack.

**What the agent may not do alone.** Accept residual risk or mark a severity line as acceptable; lower a severity score; claim a control works without the process owner's evidence; approve or make the FMEA effective; change a specification or inspection plan; treat a low RPN as permission to proceed. Approvers: the qualified Quality owner for residual risk and approval of the FMEA; Product or Engineering for requirement changes; the process owner for control changes.

## Quality checklist

A first draft must pass every draft quality item. Adoption gates stay open until the output is adopted, and nothing is used or published while any gate is open. A field marked Unknown, with how and from whom the answer will be obtained, passes draft quality; an invented value never does.

### Draft quality (a first draft must pass these)

- [ ] Scope stated, with revisions.
- [ ] Team includes the process owner and someone independent, or the missing role is listed as an open decision.
- [ ] Scale revision and severity threshold recorded; unknowns scored high; every score marked with its evidence or ASSUMPTION.
- [ ] RPN and priority arithmetic is correct.
- [ ] Every line at or above the threshold has an action with an owner and due date, or is marked "awaiting qualified acceptance".
- [ ] Every critical characteristic appears in the inspection plan and supplier requirements, or has an owned action to put it there.
- [ ] No residual risk shown as accepted without a named qualified human and decision ID.
- [ ] Revision record lists the trigger and downstream changes; no past score overwritten.
- [ ] Every Unknown names how and from whom the answer will be obtained; no value is invented, and every cited ID is defined in this output or in the record it links to.
- [ ] Missing prerequisites, pending approvals, qualified decisions and open questions are listed under "Open decisions and next actions", each with an owner and status.

### Adoption gates (before the output is used or published)

- [ ] Devil's Advocate challenge recorded and answered.
- [ ] Controls confirmed by the process owner's walk-through evidence.
- [ ] Residual risk accepted only by a named qualified human with a decision ID.
- [ ] FMEA approved by the qualified Quality owner, with effective date; any requirement change approved by Product or Engineering.
- [ ] A revision adding a critical characteristic is effective only once each downstream change has an owner and date.

## Worked example

*Fictional example. Fernhill Software Ltd, its suppliers and every figure below are invented for illustration.*

**FMEA-FK-01 Field Kit, revision 2**, effective 16 December 2026, next review 30 June 2027. Scope: FK-T8 tablet configuration revision C, FK-ACC pack (case and vehicle charger), device enrolment, and the Setup Day hand-over. Out of scope: the app (Engineering's release controls) and courier damage (Ops). Team: finance and operations manager (goods-in process owner), Head of Product, operations assistant, CTO, and the customer success lead as the member who did not design the process. Prepared by the Quality Lead agent, challenged by the shared reviewer agent (findings answered 15 December), controls walked through with the operations assistant on 15 December, approved by the Head of Product on 16 December. Scale revision 1, severity threshold 9, RPN review prompt 100.

**Trigger.** NCR-2026-11 and CAPA-2026-07 (action A3). Revision 1 (October 2026) covered the tablet and enrolment only; the FK-ACC pack had no lines, so charger thermal behaviour was never identified as a critical characteristic.

**Selected lines.**

- **FK-01-07** FK-ACC vehicle charger: case overheats in use; effect possible burn or fire in a customer's van; S 9, critical. Cause: supplier changes PCB or components without notice. O 7 (it happened, NCR-2026-11). Detection: certificate plus visual and function check on 20%, D 9. RPN 567, flag ACTION. Action: WI-QMS-004 thermal check on 100% of the first three receipts after any change, then per plan (CAPA A2, Head of Product, 14 December 2026); change notice clause in QA-SUP-022 (CAPA A1, Head of Product, 15 January 2027).
- **FK-01-08** Same failure mode and effect, S 9, critical. Cause: design inadequate for a hot parked cab. O 8 (unknown, so scored high). No detection control before revision 2, D 9. RPN 648, flag ACTION. Action: ask SUP-022 for the design temperature rating (SQ-2026-04 question 9), Head of Product, 15 January 2027; qualified electrical review if not supplied, owner Head of Product, decision by 31 March 2027.
- **FK-01-03** FK-T8 enrolment: tablet not enrolled in device management; effect a lost tablet cannot be wiped and customer data is exposed; S 8, not critical. Cause: enrolment step skipped. O 3; detection: enrolment report checked before dispatch, D 3. RPN 72, no flag. Kept from revision 1.

Revised after actions (evidence: A-2615 receipt, 60 of 60 chargers within limit under the draft WI-QMS-004 method approved in DSP-2026-05, 10 December; QA-SUP-022 still awaiting signature): FK-01-07 occurrence stays 7 until the supplier's change notice clause is signed and three receipts pass; detection revised to 3 (100% thermal check of the right characteristic), revised RPN 189. Severity stays 9: a better check does not make the charger safer. The line remains flagged; the Head of Product recorded on 16 December (decision QD-2026-14) that residual risk is **not yet accepted** and will be decided after the third receipt and the signed agreement.

**Risk register extract (RR-Q).**

- **RR-Q-03** If tablets stay single source (SUP-014), a shortage stops kit sales. S 6, L 6 (ASSUMPTION: no shortage seen yet; one approved source until November), priority 36. Reduce: alternate source SUP-045 (Ops ON-2026-06), finance and operations manager, done 23 November 2026. Treated; next review 30 June 2027.
- **RR-Q-07** If a supplier changes a part without notice, nonconforming items reach customers. S 9, L 7, priority 63, SEVERITY ACTION. L 7 evidence: NCR-2026-11, plus one earlier change without notice (Q3 price rise). Reduce: change notice clause and questionnaire for every Field Kit supplier; Head of Product, 15 January 2027. Open; next review 31 March 2027.
- **RR-Q-08** If detection depends on a supplier notice, units ship before we know. S 9, L 6 (ASSUMPTION: one escape so far, NCR-2026-11), priority 54, SEVERITY ACTION. Reduce: goods-in thermal check (CAPA A2, Head of Product, 14 December 2026); dispatch boundary hold check stays. Open; next review 31 March 2027.
- **RR-Q-09** If the stock record cannot block a pick by lot, a held lot can be picked when an attended check is missed. S 9, L 4 (ASSUMPTION: attended checks held on 2 December), priority 36, SEVERITY ACTION. Reduce: attended checks meanwhile; cost an enforced lot block, finance and operations manager with the CTO, 31 January 2027. Open; next review 31 January 2027.

RR-Q-07 scores only 63 of 100; the severity flag, not the score, puts it at the top of the management review list.

**Revision record.**

| Revision | Date | Trigger | Lines added or changed | Affected documents, inspection plans, supplier requirements, training | Approved by |
|---|---|---|---|---|---|
| 1 | Oct 2026 | Field Kit launch | Tablet and enrolment lines | SOP-QMS-003 v1.0 | Head of Product |
| 2 | 16 Dec 2026 | NCR-2026-11, CAPA-2026-07 A3 | FK-01-07, FK-01-08 added (FK-ACC); revision 1 scores kept | SOP-QMS-003 v1.1 and WI-QMS-004 v1.0 (Head of Product, effective 14 Dec); operations assistant thermal check competence (TCM-01, done 13 Dec); EQ-Q-01 on the equipment register (done 14 Dec); temperature rating and change notice questions in SQ-2026-04 (Head of Product, 15 Jan 2027) | Head of Product |

**Honest gap:** SUP-022 says the original design never overheated, but Fernhill has not tested it in a parked van in summer conditions, so FK-01-08 keeps occurrence 8 under the unknown rule rather than the low score the supplier's statement would suggest. The Head of Product has asked for the design rating. Owner: Head of Product; review 31 March 2027 with the CAPA effectiveness check.

**Open decisions and next actions, 16 December.**

| # | Decision or action | Owner | What it unblocks | Status |
|---|---|---|---|---|
| 1 | Residual risk decision on FK-01-07 after the third receipt and signed agreement | Head of Product | Line FK-01-07 | PENDING approval |
| 2 | Obtain the charger design temperature rating, or commission a qualified electrical review | Head of Product | FK-01-08 occurrence | OPEN |
| 3 | Cost an enforced lot block | Finance and operations manager with CTO | RR-Q-09 | OPEN |

## Common mistakes

- **Treating a low RPN as acceptance.** A severity 9 multiplied by small numbers is still a possible fire.
- **Lowering severity because the check improved.** Controls change occurrence and detection; only design changes severity.
- **Agent "accepting" residual risk.** Only a named qualified human accepts, on the record.
- **No downstream changes.** A new critical characteristic that never reaches the inspection plan or supplier terms changes nothing.
