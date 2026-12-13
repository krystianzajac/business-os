# Quality management templates

These templates execute the routes in `../ROUTES.md`. They implement CORE_RULES, the role contracts in MASTER_PLAYBOOK and the record field sets in RECORDS.md; they never grant authority, lift a hold, decide a disposition, accept residual risk or close a CAPA. Those decisions belong to the named qualified Quality human (or deputy) through the authenticated decision interface. Filled-in templates belong in the business's own QMS or controlled document library, never inside the installed package. Where a template touches a hold, a release, a customer notice, stock or money, CORE_RULES decides who acts and the route's installation gate in DEPLOYMENT.md decides whether an agent may write at all.

## Task to template

Find the request, open that one template, and start. "Needs first" lists what the template expects; if any of it is missing, follow the template's "If prerequisites are missing" step (draft with labelled assumptions and list each gap as a next action with an owner) rather than waiting or producing the prerequisites unasked. A missing prerequisite never delays escalation, a hold request or pre-authorised containment. The route and role column is a suggestion; confirm it in `../ROUTES.md`.

| If the task is | Use | Needs first | Likely route and accountable role |
|---|---|---|---|
| Something may be wrong with what we sold or are about to send | [NCR form](NCR_FORM.md) | The original signal and the requirement it may breach | R05; Quality owner |
| Stop affected stock, orders or releases moving, or decide whether they can move again | [Hold and release record](HOLD_AND_RELEASE_RECORD.md) | NCR, stock and trace records, each route's last reversible step | R05, R04, R07; Quality owner (hold, lift and disposition are human only) |
| Why did this happen, and how do we stop it happening again? | [CAPA form and root cause worksheet](CAPA_AND_ROOT_CAUSE.md) | NCR, raw evidence, documents in force at the time | R06; process owner, verified by independent Quality |
| Write, change or withdraw a procedure, form or work instruction | [Controlled document register](CONTROLLED_DOCUMENT_REGISTER.md) | Change trigger, current register, named approver | R01; document owner and approver |
| Who is competent and authorised to do this task, and is the equipment in calibration? | [Training and competence matrix](TRAINING_AND_COMPETENCE_MATRIX.md) | Role cards, current revisions, signed competence records, calibration certificates | R01, R08; process owner |
| What could go wrong with this product, service or change, and how bad would it be? | [Risk register and FMEA](RISK_REGISTER_AND_FMEA.md) | Requirements with revision, current controls, failure history | R02; Quality owner with Product or Engineering |
| Can we rely on this supplier's quality, and on what conditions? | [Supplier quality questionnaire](SUPPLIER_QUALITY_QUESTIONNAIRE.md) | Scope from Ops, FMEA critical lines, verified supplier contact | R03; Quality owner, with Ops |
| Check that our quality system works as written | [Internal audit checklist](INTERNAL_AUDIT_CHECKLIST.md) | Approved programme, an independent auditor, full record populations | R09; Quality owner, auditor grades |
| Prepare the leadership review of quality | [Management review](MANAGEMENT_REVIEW.md) | Measures with sources, audit, NCR and CAPA records, previous actions | R09; top management chairs |
| Audit a whole department, with its head | [Functional audit pack](FUNCTIONAL_AUDIT_PACK.md) | Independent auditor, the head's memo, responsibilities list | R09; Quality owner, auditor grades |
| What must this product meet, and are its certificates in order? | [Product compliance and certification file](PRODUCT_COMPLIANCE_FILE.md) | Markets, product version, qualified advice | R10; Quality owner with Product or Engineering |
| Should we go for ISO 27001, and how far off are we? | [Information security management readiness](INFORMATION_SECURITY_MANAGEMENT_READINESS.md) | Owner's reason, IT records, a bought copy of the standard | R09; owner decides, with IT |

## How to use a template

Every template has the same eight sections: purpose; when to use (and when not); inputs and evidence; the template; how an agent runs it (what the agent may and may not do alone, and who approves); quality checklist; worked example; common mistakes. Fill from authoritative sources (QMS register, stock record, inspection and test records, supplier evidence, support cases, Finance exposure ledger), record source and as-of time for every figure, and mark assumptions as assumptions. Each quality checklist has two parts. **Draft quality** is what a first draft must pass; a field marked Unknown, with how and from whom the answer will be obtained, passes it, and an invented value never does. **Adoption gates** (qualified human decisions, approvals, independent verification, external actions, holds, lifts, dispositions and checks that need data not yet supplied) stay open until the output is adopted; nothing is used, released or closed while a gate is open, and self-review never closes one. A draft is finished when draft quality passes, not when every field has text. Every output ends with "Open decisions and next actions": each missing prerequisite, pending approval, qualified decision and open question, with an owner, what it unblocks and a status (OPEN, PENDING approval, DONE). An Unknown hold, custody or containment state is always treated as held and not contained. Keep observations and conclusions apart: a measured result, a supplier statement and a hypothesis are three kinds of evidence, and the templates give them separate fields.

**ISO 9001 references.** Several templates map their fields to ISO 9001 clause numbers (2015 structure) so a business that uses the standard can see where each record fits. The map is a convenience, not a claim of conformity. Certification is a separate external process carried out by an accredited certification body; nothing in this package certifies, or prepares a certificate for, any business. Check clause numbers against the edition you hold, and do not copy the standard's text into your records.

**Procedures.** Write recurring Quality procedures (for example hold and release, goods-in inspection) in the Operations [SOP meta-template](../../operations/templates/SOP_TEMPLATE.md) and control them through the [controlled document register](CONTROLLED_DOCUMENT_REGISTER.md). Copying the SOP format carries no Operations authority.

## Index

| Template | Route | Output | ISO 9001 topic (map only) | Depends on |
|---|---|---|---|---|
| [Non-conformance report (NCR) form](NCR_FORM.md) | R05 (with R03, R04, R07, R08) | Logged signal, severity, scope, containment pointer, qualified disposition | 8.7, 10.2 | Original signal, trace, hold record |
| [Hold and release record](HOLD_AND_RELEASE_RECORD.md) | R05, R04, R07 | Hold epoch, scope, last reversible step per route, containment status per unit, qualified lift with fresh checks (XFI-02) | 8.5.2, 8.6, 8.7 | NCR, stock record, Ops boundary check |
| [CAPA form and root cause worksheet](CAPA_AND_ROOT_CAUSE.md) | R06 | Tested cause, actions, effectiveness criteria set before closure | 10.2, 10.3 | NCR, timeline, raw evidence |
| [Internal audit checklist](INTERNAL_AUDIT_CHECKLIST.md) | R09 | Independent audit with clause map, samples and graded findings | 9.2 | Document register, records sampled |
| [Management review agenda and minutes](MANAGEMENT_REVIEW.md) | R09 | Decisions, resources and owned actions approved by top management | 9.3 | Scorecard, audit, CAPA, supplier and customer inputs |
| [Controlled document register and document header](CONTROLLED_DOCUMENT_REGISTER.md) | R01 | One register of current revisions, owners, review dates and withdrawn copies | 7.5 | SOP meta-template, competence matrix |
| [Risk register and FMEA worksheet](RISK_REGISTER_AND_FMEA.md) | R02 | Rated failure modes, severity rule, actions, residual risk decision | 6.1, 8.1 | Specifications, NCR and complaint history |
| [Supplier quality questionnaire](SUPPLIER_QUALITY_QUESTIONNAIRE.md) | R03 | Verified supplier quality evidence and Quality decision for Ops onboarding | 8.4 | Ops supplier onboarding, scorecard |
| [Training and competence matrix](TRAINING_AND_COMPETENCE_MATRIX.md) | R01, R08 | Observed competence by role and document revision; equipment calibration status | 7.1.5, 7.2, 7.3 | Document register, equipment register |
| [Functional audit pack](FUNCTIONAL_AUDIT_PACK.md) | R09 | Department audit with agreed, owned actions | 9.2 | Audit checklist, responsibilities list |
| [Product compliance and certification file](PRODUCT_COMPLIANCE_FILE.md) | R10 | Requirements, test plan, technical file, certificate register | 8.1, 8.3, 8.6 | Qualified adviser, test reports, supplier evidence |
| [Information security management readiness](INFORMATION_SECURITY_MANAGEMENT_READINESS.md) | R09 | Decision, scope, gap list and path to an outside audit | none (ISO/IEC 27001) | IT records, risk register, audit, management review |

Suggested order for a new business: hold and release record and NCR form first (so a credible problem has somewhere to go on day one), controlled document register, training and competence matrix, risk register and FMEA for the highest-risk product or service, supplier quality questionnaire for critical suppliers, CAPA when the first systemic NCR arrives, internal audit and management review within the first two quarters. Start the product compliance file with the first product idea; add department audits after the first year, and the security readiness check only when someone needs it. A pure software or service business keeps the hold record (for release holds) and drops sampling and calibration fields that do not apply.

## Interfaces

- **Operations** executes physical quarantine, returns, re-kitting and dispatch, and runs the hold recheck at the last reversible step ([order-to-delivery](../../operations/templates/ORDER_TO_DELIVERY_AND_EXCEPTION_LOG.md) step 9; [SOP-OPS-003 example](../../operations/templates/SOP_TEMPLATE.md) for Setup Days). Quality owns hold scope, revision and lift.
- **Customer experience** owns customer contact and essential notices using Quality-approved wording (XFI-06).
- **Finance** owns exposure reservations and cost of poor quality figures; **Legal** determines reporting obligations; **Engineering** keeps its own release gates.

## The worked example company (fictional)

All worked examples use **Fernhill Software Ltd**, the fictional UK trades scheduling software company from `../../../playbooks/gtm/TEMPLATES/README.md` and the Operations, Finance and CX templates: 14 staff, about 900 customers, selling software plus the Field Kit (FK-T8 rugged tablet, configuration revision C, from SUP-014; FK-ACC case and vehicle charger pack from SUP-022) and on-site Setup Day visits. Fernhill has no Quality team: the Head of Product is the named qualified Quality owner for Field Kit acceptance, holds and disposition, with the CTO as deputy and the CEO as independent escalation (who cannot override a hold). The operations assistant is store room custodian and performs goods-in inspection. A contracted external quality auditor (part-time) performs internal audits. Agents: a Quality Lead agent (also QMS steward) and a shared independent reviewer agent (Devil's Advocate and verifier, separate identity).

The examples follow one event and reuse the Operations record IDs: SUP-022 warns on 2 December 2026 that vehicle chargers in FK-ACC lot A-2611 may overheat; NCR-2026-11 and hold QH-2026-03 follow; Ops blocks ORD-2026-1184 at the dispatch boundary; 51 units are quarantined in QUAR-01 and 9 already shipped are not confirmed contained; testing confirms the fault; disposition DSP-2026-05, CAPA-2026-07, re-kitted lot A-2611-RK, internal audit IA-2027-01 and management review MR-2027-01 complete the story.

Fernhill, its people, suppliers, customers and every figure, date and record ID are invented for illustration.
