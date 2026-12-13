# First hour: set up Quality without inventing authority, evidence or release status

Use this when installing the package, or when a business with an existing QMS adopts it. For a business that already runs holds, NCRs and audits, audit only the gaps and keep what works and any stronger safeguard. The first hour changes nothing outside the private workspace: read access only, no live writes, every route DISABLED/SHADOW (`../CONFIG.template.json`, `../DEPLOYMENT.md`).

## Twelve decisions, with safe defaults

| # | Owner question | Default if unanswered |
|---|---|---|
| 1 | Which legal entity, and what products, services and software releases are in scope of quality control? | One entity per installation. Treat as controlled everything the business sells, installs or releases to customers, plus the procedures, records and measuring equipment used to accept it; nothing is out of scope until the owner says so in writing |
| 2 | Who is the qualified Quality owner, and who is the deputy? | No owner assumed, and never Ops, Production or Sales by default (XFI-07). Until both are named by authenticated decision, the Lead records a SHADOW finding `QUALITY_OWNER_UNCONFIRMED` and the package's own automation treats nothing as accepted or released. This places no live hold and changes no decision in an existing QMS; any real hold on suspect items is a human decision |
| 3 | Who is independent escalation if the Quality owner and deputy are conflicted or unavailable? | The most senior person outside the affected delivery line, recorded as an assumption until confirmed; they may escalate and allocate resources but never lift a hold |
| 4 | Where is the hold record, and who may write to it? | The existing hold or quarantine list, unchanged, is authoritative; if none exists, create a private draft register using `../templates/HOLD_AND_RELEASE_RECORD.md` that only the Quality owner may approve. A hold source that is missing, stale or conflicting blocks the affected release (XFI-02) |
| 5 | For each fulfilment route, what is the last reversible step and who can stop it there? | Ask Ops; until named and demonstrated, no automated dispatch of anything that could be held. Typical answers: carrier handover, on-site handover, restock of a return, production deploy |
| 6 | What document control system holds current procedures, and how are obsolete copies withdrawn? | The existing library with its current revisions; where none exists, a restricted-edit folder plus `../templates/CONTROLLED_DOCUMENT_REGISTER.md`. A draft never becomes effective by upload; uncontrolled copies are labelled "reference only" |
| 7 | Where are NCRs, complaints and CAPAs recorded today? | The existing records, unchanged; no second tracker. Open items are listed, not re-graded, until the Quality owner reviews them |
| 8 | What is the internal audit cadence, and who can audit independently? | Each QMS area at least once a year, higher-risk areas (holds, supplier quality, release) first; the auditor must be independent of the area, which in a small business usually means an external auditor (`../templates/INTERNAL_AUDIT_CHECKLIST.md`). Management review at least twice a year and after any major incident (`../templates/MANAGEMENT_REVIEW.md`) |
| 9 | Which suppliers and inputs are critical to quality? | Every supplier of goods sold or installed, and every outsourced process affecting acceptance; evidence checked through `../templates/SUPPLIER_QUALITY_QUESTIONNAIRE.md` before new scope |
| 10 | Who performs inspection and test, with what equipment and competence? | Only people shown competent in the matrix (`../templates/TRAINING_AND_COMPETENCE_MATRIX.md`) by observation; equipment without current calibration status cannot produce release evidence |
| 11 | Which legal or sector obligations apply (product safety, reporting, retention)? | Unknown until a qualified owner (Legal or adviser) confirms; agents make no legal determination; regulated modules stay DISABLED |
| 12 | What may Quality agents write, and where? | Nothing live. Drafts, analysis and SHADOW comparisons in the private workspace only. Holds and lifts are human decisions |

**The owner need not fill a form before useful work starts.** The Quality Lead derives answers from existing holds, NCRs, complaints, documents and supplier records, labels missing facts, and asks only the blocking question. Usually the first blocking questions are 2 (who decides) and 5 (where the hold is enforced). ISO 9001 certification, where wanted, is a separate external process; nothing here claims conformity.

## Day-one minimum

- [ ] Entity, qualified Quality owner, deputy and independent escalation identified, or recorded as missing; Quality Lead identity recorded
- [ ] Read-only access to the QMS, stock record, support cases, document library and board confirmed; credential isolation checked (CREDENTIAL_ISOLATION.md of the common architecture v0.2 candidate (a companion document of the common architecture v0.2; not included in this repository))
- [ ] Active, unknown and recently lifted holds listed with scope, revision and owner; shipped units of held scope listed as not confirmed contained
- [ ] Open NCRs, complaints with possible harm, open CAPAs (with original due dates) and overdue actions listed
- [ ] Document register checked: current revisions, owners, review dates; uncontrolled point-of-use copies noted
- [ ] Expired or missing calibration and competence noted for anyone or anything producing release evidence
- [ ] Last reversible step per fulfilment route requested from Ops
- [ ] One prioritised gap list on the existing board; credible harm first
- [ ] First safe work chosen: usually the hold sweep, NCR triage and the document register gap check

## Before any route leaves SHADOW (not prerequisites for drafts)

- [ ] Quality owner, deputy, independent escalation and out-of-hours or explicit-absence cover named by authenticated decision
- [ ] Hold store protected from delivery identities; hold epoch read at the last reversible step demonstrated with a synthetic hold, including a stale and an unavailable source
- [ ] Qualified lift demonstrated as a separate exact transition, with no replay of the blocked action
- [ ] Independent reviewer identity separate from the Lead; independent auditor named
- [ ] SOPs for the route's recurring work controlled in the register and walked through by a first-time performer
- [ ] `node ../policy-model.js` and `node ../check-package.js` pass and the route's negative scenarios are exercised (`../VALIDATION.md`)
- [ ] Owner-signed, finite launch record per route; recovery drill scheduled

Ticking a box grants nothing. Evidence goes on the board; enablement stays in the protected authority record.
