# Supplier quality questionnaire

Executes route R03 (supplier quality and incoming inspection) in `../ROUTES.md`. It is the Quality evidence behind check 6 of the Operations [supplier onboarding and due diligence](../../operations/templates/SUPPLIER_ONBOARDING_AND_DUE_DILIGENCE.md) and the quality rows of the Operations [supplier scorecard](../../operations/templates/SUPPLIER_SCORECARD.md). Critical characteristics come from the [risk register and FMEA](RISK_REGISTER_AND_FMEA.md); failures go to an [NCR](NCR_FORM.md) and, where systemic, a [CAPA](CAPA_AND_ROOT_CAUSE.md).

## Purpose

Decide, on evidence, whether a supplier can reliably supply a defined scope to the business's requirements, and on what conditions. The supplier says what it does and attaches proof; Quality records how it checked that proof without relying on the supplier's say-so. The output is a Quality decision (approved, approved with conditions, not approved) with scope and review date, plus the incoming inspection plan that follows.

Ops owns the relationship, purchasing and vendor record; Finance owns bank details; Legal owns terms. Quality owns the quality evidence, acceptance criteria and approved quality scope. A supplier statement is not authority.

Clause references (ISO 9001:2015 structure: 8.4 externally provided processes, products and services; 8.5.2 traceability; 8.7 nonconforming outputs) are a map, not a claim of conformity. Certification is a separate external process by an accredited body; check against the edition you hold. A supplier's certificate is evidence to verify, not a substitute for this questionnaire.

## When to use (and when not)

Use it:

- for a new supplier of anything that affects what the customer receives (Ops onboarding check 6);
- for requalification after a supplier NCR, an undeclared change, an At risk rating or certificate expiry;
- when scope changes, and at the review date.

Do not use it:

- for suppliers with no effect on product or service quality;
- to verify identity, insurance, sanctions or bank details (Ops and Finance);
- as the incoming inspection itself (section 5 runs at every receipt);
- to approve a purchase, price or volume (Ops).

## Inputs and evidence

| Input | Source |
|---|---|
| Scope requested | Ops onboarding record or requalification trigger |
| Requirements and critical characteristics | Specification revision; FMEA critical lines |
| Answers and documents | Returned through the verified supplier contact |
| Independent verification | Issuing body register; own sample tests; independently sourced references |
| Performance history | Supplier scorecard, receipts, NCRs |
| Agreement terms | Quality agreement or purchase terms (Legal) |

## Template

### 1. Header

| Field | Entry |
|---|---|
| Questionnaire ID | SQ-YYYY-NN |
| Supplier ID and legal name | From the vendor master (Ops) |
| Reason | New, requalification, scope change, periodic |
| Scope requested (parts, revisions, site); critical characteristics (FMEA lines) | |
| Sent (date, verified contact); returned; verified by; decided by | |

### 2. Questionnaire

The supplier fills in its answer and attaches the evidence for each row; Quality records the verification result and score in two further columns.

| # | Question | Evidence requested | Independent verification |
|---|---|---|---|
| 1 | Who is accountable for quality, and how do we reach them? | Role and contact route | Contact tested through an independently sourced number |
| 2 | Which management system certificate do you hold (scope, site, body, expiry)? | Certificate copy | Issuing body's own register; scope covers the parts and site |
| 3 | Are you the manufacturer? If not, who is, and how do you control them? | Manufacturer, site, controls | Manufacturer confirmation or trace document |
| C4 | How do you verify our critical characteristics (units, method, limit)? | Method, sample plan, records | Records cover recent lots; Fernhill sample test where critical |
| C5 | How do you identify lots and trace components to them? | Labelling, trace for one lot | Fernhill traces one received lot with the supplier |
| C6 | How and when do you notify customers of changes to design, components, sub-suppliers, process or site? | Written procedure, notice example | Procedure read; commitment in quality agreement |
| 7 | How do you handle a nonconforming lot and notify escapes? | Procedure, last notice | Compared with NCRs on record |
| 8 | How is test equipment calibrated? | Certificate for equipment testing our characteristics | Validity at test dates |
| 9 | Which compliance declarations and test reports apply? | Declarations, report summaries | Applicability to exact model and revision checked by a competent person |
| 10 | What do you need from us? | Forecast, specification, packaging | Ops review |

Add sector questions only where they apply, set by a competent owner.

### 3. Scoring (Quality applies; the supplier never self-scores)

| Score | Meaning |
|---|---|
| 2 | Answer verified against independent evidence |
| 1 | Evidence supplied but not independently verified, or a gap with an agreed action |
| 0 | No answer, no evidence, or evidence contradicts the answer |
| C | Critical (C4 to C6): any score below 2 caps the decision at "approved with conditions" |

With question numbers in column A and scores in column F: total `=SUM(F2:F11)`; verified share `=COUNTIF(F2:F11,2)/COUNT(F2:F11)`; critical gaps `=COUNTIFS(A2:A11,"C*",F2:F11,"<2")`. The decision rests on critical gaps and evidence, not the total.

### 4. Decision (qualified Quality owner)

| Field | Entry |
|---|---|
| Decision | Approved / approved with conditions / not approved |
| Approved quality scope (exact parts, revisions, site) | Anything outside it is unapproved |
| Conditions, owner, due date, consequence if not met | |
| Change notification requirement in agreement (Y/N, reference) | Required where a critical characteristic is in scope |
| Review date | No later than certificate expiry or 12 months |
| Decided by, date, decision ID; Ops acknowledgement | |

### 5. Incoming inspection plan (follows from the decision)

| Characteristic (FMEA line) | Method and work instruction | Equipment | Sample plan and rationale | Accept and reject criteria | Who performs |
|---|---|---|---|---|---|

The qualified owner approves the sample plan and its rationale. Do not invent sampling tables; record untested characteristics as untested.

### 6. Open decisions and next actions

| # | Decision or action | Owner | What it unblocks | Status |
|---|---|---|---|---|
| | | | | OPEN / PENDING approval / DONE |

List every missing prerequisite, data request, pending approval, qualified decision and open question, each with an owner.

## How an agent runs it

1. **Frame the scope** from Ops and the critical characteristics from the FMEA.
2. **If prerequisites are missing.** If any of these is missing (the scope from Ops, the specification revision and FMEA critical lines, the verified supplier contact, independent verification sources, performance history, or agreement terms), do not wait silently: proceed with labelled assumptions in its place, and list each missing prerequisite under "Open decisions and next actions" at the end of the output, with the action, an owner and what it unblocks. If no independent reviewer or verifier is available, record your own check notes and list independent review as a next action with an owner; self-review never closes an adoption gate. An assumption never stands in for an approval, an observation or a qualified human decision: a missing approval blocks use, not drafting. An Unknown hold, containment, custody or disposition state is treated as held and not contained, never as clear; only a named qualified human places a hold, lifts it or decides disposition, and no assumption, Unknown or self-review substitutes for that decision. Never send to an unverified address while the verified contact is missing.
3. **Send** only through the contact verified by Ops onboarding, never to an address from an unsolicited message.
4. **Check evidence** from sources the supplier does not control; mark anything unverified as unverified.
5. **Score and summarise** critical gaps, past NCRs and scorecard history; propose conditions and an inspection plan.
6. **Challenge.** The independent reviewer checks the evidence against the scores before decision.
7. **Route.** Send the decision pack to the qualified Quality owner; send the signed decision to Ops for check 6 or the scorecard; send contract changes to Legal.

**What the agent may do alone.** Send the questionnaire through the verified channel; request evidence; check public registers; score with reasons; propose conditions and an inspection plan; chase returns.

**What the agent may not do alone.** Decide approval, conditions or scope; accept a certificate or declaration as applicable without a competent person's check; approve a sample plan; promise a supplier volume, price or status; change the vendor master or purchase terms; send bank or payment details anywhere. Approvers: the qualified Quality owner for the decision and inspection plan; Ops for the relationship and purchasing; Legal for agreement terms.

## Quality checklist

A first draft must pass every draft quality item. Adoption gates stay open until the output is adopted, and nothing is used or published while any gate is open. A field marked Unknown, with how and from whom the answer will be obtained, passes draft quality; an invented value never does.

### Draft quality (a first draft must pass these)

- [ ] Scope names exact parts, revisions and site; critical characteristics listed with FMEA lines.
- [ ] If sent, sent and received only through the verified supplier contact; if not yet sent, the verified contact is named or listed as a next action for Ops.
- [ ] Every score has a verification method; no score of 2 rests on the supplier's word alone.
- [ ] Score arithmetic correct; critical questions below 2 cap the proposed decision.
- [ ] A change notification requirement is proposed where a critical characteristic is in scope.
- [ ] An incoming inspection plan is drafted with its rationale; untested characteristics recorded as untested.
- [ ] Proposed conditions each have an owner, due date and consequence.
- [ ] Every Unknown names how and from whom the answer will be obtained; no value is invented, and every cited ID is defined in this output or in the record it links to.
- [ ] Missing prerequisites, pending approvals, qualified decisions and open questions are listed under "Open decisions and next actions", each with an owner and status.

### Adoption gates (before the output is used or published)

- [ ] Independent reviewer checked the evidence against the scores.
- [ ] Applicability of each certificate and declaration checked by a competent person.
- [ ] Change notification requirement agreed in terms reviewed by Legal, where a critical characteristic is in scope.
- [ ] Incoming inspection plan and sample plan approved by the qualified owner.
- [ ] Decision, conditions, owners, dates and review date recorded with an ID by the qualified Quality owner; Ops acknowledged.

## Worked example

*Fictional example. Fernhill Software Ltd, its suppliers and every figure below are invented for illustration.*

**SQ-2026-04, SUP-022 requalification.** Reason: NCR-2026-11 (lot A-2611 chargers overheating after an undeclared PCB sub-supplier change) and CAPA-2026-07 action A1. Scope requested: FK-ACC case and charger with the original PCB (as in replacement lot A-2615), SUP-022's assembly site. Critical characteristics: FK-01-07 and FK-01-08 (charger case temperature), FK-01-05 (lot traceability). Sent 18 December 2026 by the Quality Lead agent to the contact verified at Ops onboarding; returned 8 January 2027 from the same verified contact; verified by the Head of Product, and scores checked against the evidence by the shared reviewer agent on 11 January.

**Results (extract).**

- **1** Quality manager named; called on the number from the supplier's long-standing website, 9 January. Score 2.
- **2** Certificate found on the issuing body's register, but its scope is "distribution", not assembly. Score 1.
- **3** SUP-022 assembles; PCB from a named sub-supplier; the November change confirmed in writing. Verified independently: the sub-supplier's marking matches the PCBs on quarantined A-2611 chargers, checked by the Head of Product on 9 January. Score 2.
- **C4** Final test is a function test on 5 per lot, no temperature test; records for three recent lots match the NCR finding. Score 1.
- **C5** Lot label on each pack and PCB date code on each charger; Fernhill traced A-2615 to its date code with SUP-022 on 10 January. Score 2.
- **C6** No written change procedure before December; draft read; no notice existed for the November change. Score 1.
- **7** Notified Fernhill of A-2611 within a day of its own finding, matching the NCR-2026-11 timeline. Score 2.
- **8** Test equipment calibration certificate valid at the test dates; certificate number confirmed with the issuing calibration laboratory by email on 9 January. Score 2.
- **9** Declaration names the current model and design (checked by the Head of Product); no temperature rating stated. Score 1.
- **10** Wants a three-month forecast; passed to Ops. Not scored.

Total 14 of 18; verified share 56%; critical gaps 2 (C4, C6).

**Decision QD-2027-02, 12 January 2027: approved with conditions.** Approved quality scope: FK-ACC case and vehicle charger with the original PCB design only; any other PCB source is unapproved until notified and re-qualified. Conditions: (1) quality agreement QA-SUP-022 with a change notification clause (notice before shipment of any change to design, components, sub-supplier, process or site), reviewed by Legal and signed by SUP-022 on 11 January 2027, before this decision; it must stay in force; (2) 100% thermal check under WI-QMS-004 on the next three FK-ACC receipts, performed by the operations assistant with EQ-Q-01 (owner: Head of Product; due: each receipt); (3) supplier to state the charger's design temperature rating by 28 February 2027 (owner: Head of Product to chase). Consequence if any condition lapses or is not met: no new FK-ACC purchase orders from SUP-022 (Ops informed, acknowledged 12 January). Review date 30 June 2027.

**Incoming inspection plan, approved by the Head of Product in QD-2027-02.** Charger case temperature (FK-01-07): WI-QMS-004, EQ-Q-01, 100% for three receipts, then a plan the Head of Product will set from those results; reject any unit over the datasheet limit, and hold the lot on any reject. Lot and PCB date code (FK-01-05): every charger, any date code not on the approved list holds the lot. Visual and function: 20% spread across the delivery, as in Q4 (rationale: catches transit damage and dead units; not a critical characteristic). The charger's design temperature rating is untested by Fernhill and recorded as untested.

**Feed to Ops.** The Q4 2026 scorecard records the confirmed NCR and conditions; the Q3 "Preferred" rating does not carry over.

**Honest gap:** the certificate's scope is distribution, not assembly, so no third party has assessed how SUP-022 assembles chargers. Fernhill's thermal checks test outcomes, not the supplier's process. The Head of Product will ask at review whether an on-site visit is proportionate. Owner: Head of Product; review 30 June 2027.

**Open decisions and next actions, 12 January 2027.**

| # | Decision or action | Owner | What it unblocks | Status |
|---|---|---|---|---|
| 1 | Obtain the charger design temperature rating (condition 3) | Head of Product | FK-01-08 occurrence, question 9 score | OPEN, due 28 Feb 2027 |
| 2 | Record thermal results for the next three receipts (condition 2) | Head of Product | Sample plan after three receipts | OPEN |
| 3 | Decide whether an on-site visit is proportionate | Head of Product | Question 2 gap | OPEN, at review |

## Common mistakes

- **Taking the answer as the evidence.** "Yes, we test" is a claim until the records or a sample test show it.
- **Checking the certificate exists, not what it covers.** Scope, site and expiry decide relevance.
- **Approving the supplier rather than a scope.** Approval covers exact parts, revisions and site.
- **No change notice clause.** Without one, the next undeclared change ships just as A-2611 did.
- **Letting a good scorecard carry over.** A 0% defect rate on a 20% sample said little about later lots.
