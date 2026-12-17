# Record of processing and DPIA template

Executes route L08 (data protection and privacy coordination). Feeds [PRIVACY_NOTICE_AND_DPA_CHECKLIST.md](PRIVACY_NOTICE_AND_DPA_CHECKLIST.md), uses vendor verdicts from [IP_AND_LICENCE_REGISTER.md](IP_AND_LICENCE_REGISTER.md) and watches changes logged in [REGULATORY_HORIZON_LOG.md](REGULATORY_HORIZON_LOG.md).

**Legal status.** This template supports, and never replaces, advice from a qualified adviser. Data protection law differs by jurisdiction and changes over time. UK sources are cited generically (UK GDPR and the Data Protection Act 2018 on legislation.gov.uk; ICO guidance on records of processing and impact assessments). Nothing here states a current threshold, deadline or legal test as fact; retrieve the current text, record the retrieval date and have the qualified owner confirm it.

## Purpose

A business should be able to say, for each purpose it processes personal data for, what data it holds, about whom, why, on what lawful basis, who it shares it with, where it goes, how long it keeps it and how it protects it. That is the record of processing (often called a ROPA). Where a new or changed processing activity could carry high risk to people, the business should assess that risk before it starts, which is the data protection impact assessment (DPIA).

This template gives both in one place: part A is the record of processing, with separate views for processing as controller and as processor; part B is a DPIA screening; part C is a full DPIA draft for the qualified owner to review. The agent prepares and maintains the record and drafts; the privacy owner and the qualified owner decide.

## When to use (and when not)

Use it:

- at installation, to build the record by reference to the data steward's inventory (L08);
- when a product feature, vendor, data source, purpose or retention period is new or changes;
- when a processor or sub-processor is added, replaced or moves data to another country;
- at the quarterly policy register review, to check every entry is current.

Do not use it:

- as a substitute for the data steward's system inventory; the record points to it rather than copying it;
- to handle a data subject rights request (CX owns the customer relationship, People owns staff requests; Legal advises on exemptions and deadlines);
- to decide whether a personal data breach must be reported; that is L09 and a qualified decision;
- after processing has already started without assessment. That is a gap to report to the privacy owner at once, not a form to backfill.

## Inputs and evidence

| Input | Source |
|---|---|
| Systems, data fields and data flows | Data steward's inventory (IT) |
| Purpose, users and design of the feature | Product spec or task card |
| Processors and sub-processors, locations | Vendor terms and DPAs (L04, contracts register) |
| Retention periods | Retention schedule (policy register) |
| Security measures | IT security profile |
| Customer contract role (controller or processor) | Customer terms and DPA (contracts register) |
| Current guidance on records and DPIAs | ICO guidance, retrieved and dated |
| Qualified advice on lawful basis, DPIA need, transfers | Named qualified owner |

## Template

### Part A1: Record of processing, Fernhill as controller

| # | Field | Entry |
|---|---|---|
| A1 | Record ID, revision, date | |
| A2 | Entity and controller contact (role) | |
| A3 | Purpose of processing | |
| A4 | Categories of data subjects | |
| A5 | Categories of personal data (mark any special category or criminal offence data) | |
| A6 | Source of the data | |
| A7 | Lawful basis (and condition for special category data) as advised by the qualified owner, with advice reference | |
| A8 | Recipients (internal roles with access limited to this purpose, processors, other controllers) | |
| A9 | Transfers outside the UK: destination, mechanism, advice reference | |
| A10 | Retention period and trigger, schedule reference | |
| A11 | Security measures (pointer to IT profile) | |
| A12 | Systems (pointer to inventory entries) | |
| A13 | DPIA screening result and reference | |
| A14 | Privacy notice section covering this purpose | |
| A15 | Owner, last reviewed, next review | |
| A16 | Status (DRAFT, CURRENT, STALE, RETIRED) | |

### Part A2: Record of processing, Fernhill as processor

| # | Field | Entry |
|---|---|---|
| P1 | Record ID, revision, date | |
| P2 | Controllers (customer class, contract reference) | |
| P3 | Kinds of processing we do for each controller (UK GDPR Article 30(2)(b)) | |
| P4 | Sub-processors and their locations | |
| P5 | Transfers outside the UK and mechanism | |
| P6 | Security measures | |
| P7 | Instruction source (DPA clause, product settings) | |
| P8 | Owner, last reviewed, next review, status | |

### Part B: DPIA screening

Answer each question Y, N or UNKNOWN with evidence. Screening is research; the qualified owner decides whether a DPIA is required.

| # | Question | Answer and evidence |
|---|---|---|
| B1 | Does the activity use new technology or a new use of existing technology (including AI or automated analysis)? | |
| B2 | Does it involve special category, criminal offence or other sensitive data (for example access instructions to a home)? | |
| B3 | Does it make or support automated decisions with legal or similarly significant effects? | |
| B4 | Does it involve large scale processing or systematic monitoring, as described in current ICO guidance? | |
| B5 | Does it combine datasets in ways people would not expect? | |
| B6 | Are the people affected vulnerable, or unaware of the processing? | |
| B7 | Does it transfer data outside the UK or add a new processor or sub-processor? | |
| B8 | Does it appear on the ICO's published list of processing likely to need a DPIA (retrieve and date the list)? | |
| B9 | Screening summary for the qualified owner | |
| B10 | Qualified owner decision (DPIA required, not required with reasons), date, reference | |

### Part C: DPIA draft

| Section | Content |
|---|---|
| C1 Description | Nature, scope, context and purposes; data flow diagram pointer |
| C2 Consultation | Who was consulted (product, IT, CX, customers where appropriate, processor) |
| C3 Necessity and proportionality | Lawful basis as advised, data minimisation, accuracy, retention, transparency, rights, processor terms, transfers |
| C4 Risks to individuals | Each risk: source, likelihood, severity, overall rating (scale set by the privacy owner) |
| C5 Measures | Each measure: risk addressed, effect, residual risk, owner, evidence it is in place |
| C6 Residual risk and sign-off | Privacy owner review; qualified owner advice; business owner decision; whether prior consultation with the regulator may be needed (qualified decision only) |
| C7 Review | Trigger and date for review; link to record of processing |

### Open decisions and next actions

| # | Decision, question or missing input | Owner | What it unblocks | Status (OPEN, PENDING approval, DONE) |
|---|---|---|---|---|

## How an agent runs it

1. **If prerequisites are missing.** If any of these is missing (the data steward's inventory, the product spec, vendor terms and DPAs with locations, the retention schedule, the IT security profile, the customer contract role, current ICO guidance, or a named qualified owner), do not wait silently: proceed with labelled assumptions in its place, record UNKNOWN in the affected fields, and list each missing prerequisite under "Open decisions and next actions" with the action, an owner and what it unblocks. A lawful basis, role or DPIA decision is never assumed: it stays "awaiting qualified owner". If processing has already started without assessment, report the gap to the privacy owner at once rather than backfilling. If no independent reviewer is available, record your own challenge notes and list independent review as a next action with an owner; self-review never closes an adoption gate. An assumption never stands in for an approval or legal advice: a missing approval blocks use, not drafting.
2. **Build part A from the inventory.** For each purpose, fill fields from the data steward's inventory, contracts register and retention schedule, with a pointer per field. Never infer a lawful basis; leave A7 as "awaiting qualified owner" until advised.
3. **Separate the roles.** Use A1 where the business decides purposes and means and A2 where it acts on customers' instructions. Where the role is unclear, record UNKNOWN and route to the qualified owner.
4. **Screen on change.** When a product spec, vendor change or new purpose arrives, complete part B with evidence and send it to the privacy owner and qualified owner. Retrieve the current ICO guidance and list, recording retrieval date.
5. **Draft part C if asked.** Prepare the description, flows and a draft risk table from the spec and IT profile, labelled UNVERIFIED. Every risk rating is a draft for the privacy owner.
6. **Track measures.** Turn each agreed measure into a task with owner and due date; record evidence when it is done, not when it is promised.
7. **Keep it current.** Mark entries STALE past their review date; stale entries block reliance for new decisions until reviewed.

**What the agent may do alone.** Legal research (retrieve and summarise guidance, screen against it, draft the DPIA) and legal administration (maintain the record, link evidence, create tasks, send internal reminders, mark entries stale).

**What the agent may not do.** Decide a lawful basis, controller or processor role, whether a DPIA is required, whether residual risk is acceptable, whether to consult the regulator, or whether a transfer is lawful: those belong to the qualified owner and, for accepting residual risk, the business owner. Approve the feature to launch. Accept a vendor's terms or DPA (authorised signatory only). Contact the regulator, a customer or a data subject. State that the business complies with data protection law.

## Quality checklist

A first draft must pass every draft quality item. Adoption gates stay open until the output is adopted, and nothing is used or published while any gate is open. A field marked Unknown, with how and from whom the answer will be obtained, passes draft quality; an invented value never does.

### Draft quality (a first draft must pass these)

- [ ] Every purpose in the inventory has a record entry, and every entry points to its systems.
- [ ] Controller and processor processing are recorded separately.
- [ ] Lawful basis entries carry a qualified owner advice reference, or say "awaiting".
- [ ] Every processor and sub-processor has a DPA reference and location, or UNKNOWN with who will obtain it.
- [ ] Transfers outside the UK name the mechanism and the advice reference, or say "awaiting".
- [ ] Retention points to the schedule, not a free-text guess.
- [ ] DPIA screening answers have evidence; UNKNOWN is used rather than guessed.
- [ ] Every DPIA measure has an owner and states the evidence that will show it is in place; risk ratings are labelled draft.
- [ ] A8 lists the internal roles with access to each purpose's data.
- [ ] Guidance cited has publisher and retrieval date.
- [ ] No statement claims compliance.
- [ ] Missing prerequisites, pending approvals and open questions are listed under "Open decisions and next actions", each with an owner.

### Adoption gates (before the output is used or published)

- [ ] The DPIA decision is recorded by the qualified owner before launch.
- [ ] Measures are evidenced as in place, not planned.
- [ ] Residual risk: privacy owner review, qualified owner advice and business owner decision recorded (C6).
- [ ] Internal access to personal data (staff data especially) matches the roles in A8, read back from the system by IT, not assumed from policy.

## Worked example

*Fictional example. Fernhill Software Ltd, its people, the feature, suppliers and record IDs are invented for illustration.*

**Trigger.** The CTO's product spec PS-2026-19 proposes an AI-assisted job notes summary for Plus customers: when an engineer finishes a job, free-text notes and photo captions are sent to a third-party model provider, which returns a short summary for the customer's office staff and the householder's job record.

**Part A2 entry (processor).** ROPA-P-07, rev 1, 27 November 2026. Controllers: Plus customers under the MSA and online terms, both with the incorporated DPA (contracts register CT-2026-003 and CT-2026-004). Processing: storage and display of job records, plus (proposed) automated summary of notes. Sub-processors: hosting provider (UK region; DPA in order form HO-2026-004), SMS provider (UK and one other region; DPA version 4.2 with side letter signed 27 November 2026, SR-2026-071), proposed model provider (LI-0021; DPA not yet obtained and location of processing UNKNOWN, terms say data "may be processed in other regions": CTO to obtain both in writing from the provider). Transfers: SMS provider under the transfer terms named in its side letter; model provider awaiting qualified owner. Security: pointer to the IT security profile. Instruction source: DPA clause on sub-processors and the feature setting a customer switches on. Owner: finance and operations manager (privacy owner). Last reviewed 27 November 2026; next review at launch decision or 27 February 2027, whichever is sooner. Status DRAFT.

**Part A1 entry (controller).** No change to Fernhill's own controller processing, except that Fernhill would use anonymised feature usage counts to improve the product (ROPA-C-04 updated, lawful basis "awaiting qualified owner" as at 27 November 2026; question routed to the external solicitor).

**Part B screening.** B1 Y (new AI use, spec PS-2026-19). B2 Y: job notes sometimes contain key safe codes, alarm codes and health remarks ("householder uses a wheelchair, ramp at back"). B3 N (summaries inform staff; no decision about the householder). B4 UNKNOWN (around 900 customers; scale against current ICO guidance is for the qualified owner). B5 N (spec PS-2026-19: notes are summarised alone, not combined with other datasets). B6 Y: householders do not know their engineer's notes go to a model provider. B7 Y: new sub-processor, location UNKNOWN. B8: the ICO list retrieved 27 November 2026 includes innovative technology combined with other criteria; agent notes possible match, UNVERIFIED. B9 summary sent to the privacy owner and external solicitor.

**Decision.** The external solicitor advised (advice ref LA-2026-31) that a DPIA should be completed before launch, that the customer DPA's sub-processor notice clause must be followed, and that the transfer mechanism depends on where the provider actually processes data. B10 recorded on 27 November 2026: DPIA required (LA-2026-31).

**Part C extract** (overall ratings shown; likelihood and severity for each sit in the full draft, on the privacy owner's scale).

| Risk | Rating (draft) | Measure | Evidence it is in place | Residual (draft) | Owner |
|---|---|---|---|---|---|
| Access codes in notes reach provider and summaries | High | Pattern filter strips likely codes before sending; summaries exclude them; test set of synthetic notes | Not yet: test results on the synthetic set | Medium | CTO |
| Provider uses inputs to train models | High | Choose a plan whose terms exclude training (IP register LI-0021: proposed verdict PERMITS on the business plan only; acceptance by the CTO pending) | Not yet: accepted business plan terms | Low if the business plan terms are accepted | Finance and operations manager |
| Householders unaware | Medium | Customer-facing notice text and template wording for customers' own notices (privacy notice checklist) | Not yet: published notice and template wording | Low | CX lead |
| Data processed outside the UK | Medium | Confirm region in writing; qualified owner advises mechanism | Not yet: written region confirmation and advice | Open | External solicitor |

**Sign-off path.** Privacy owner reviews; external solicitor advises on residual risk and whether prior consultation could be needed; founder and CEO decides whether to proceed. Launch held until all four measures show evidence.

**Honest gap.** The pattern filter will miss codes written in unusual ways; the synthetic test set covers common formats only. The draft residual rating assumes the filter works, and the privacy owner has asked for a sample review of real summaries (within the customer DPA) in the first month.

**Open decisions and next actions.**

| # | Decision, question or missing input | Owner | What it unblocks | Status |
|---|---|---|---|---|
| 1 | Obtain the model provider's DPA and processing location in writing | CTO | P4, P5, B7 and the transfer risk | OPEN |
| 2 | Accept the business plan terms for LI-0021, or decline | CTO as authorised human | Training risk measure | PENDING approval |
| 3 | Advise on the lawful basis for ROPA-C-04 | External solicitor | A7 for ROPA-C-04 | OPEN |
| 4 | Read back internal access to job notes from the system | IT (CTO) | A8 access gate | OPEN |
| 5 | Evidence each Part C measure in place | Measure owners above | Launch decision | OPEN |
| 6 | Review residual risk and decide whether to proceed | Privacy owner, external solicitor, then founder and CEO | Launch | OPEN |

## Common mistakes

- **Copying the inventory.** The record should point to systems, not become a second inventory that drifts.
- **One record for both roles.** Controller and processor duties differ; mixing them hides sub-processor obligations to customers.
- **Guessing the lawful basis.** An agent picking "legitimate interests" because it is common is advice presented as fact.
- **Screening after build.** The DPIA should shape the design, not decorate a finished feature.
- **Forgetting free text.** Notes fields carry the riskiest data; the field list alone looks harmless.
- **Measures as promises.** A risk is mitigated when evidence shows the control works, not when someone agrees to add it.
- **Stale guidance.** ICO guidance and lists change; an undated citation cannot be relied on.
