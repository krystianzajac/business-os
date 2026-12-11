# Signature authority matrix

Executes route L02 (signature and execution). Fed by [CONTRACT_REQUEST_INTAKE.md](CONTRACT_REQUEST_INTAKE.md) and [CONTRACT_REVIEW_CHECKLIST.md](CONTRACT_REVIEW_CHECKLIST.md); executed contracts feed [OBLIGATIONS_AND_RENEWALS_REGISTER.md](OBLIGATIONS_AND_RENEWALS_REGISTER.md). Aligned with the Finance delegated authority matrix (`../../finance/templates/SPEND_REQUEST_AND_SUPPLIER_SETUP.md`).

**Legal status.** This matrix supports qualified legal advice and never replaces it. Who may bind a company, and how documents must be executed (for example deeds, or documents needing two officers or a witness), depends on the jurisdiction, the company's constitution and the document type, and the rules change. Check the company's articles and filings at Companies House and the relevant law on legislation.gov.uk with the qualified owner; never treat a rule summarised here as current fact.

## Purpose

A contract is a firm commitment (XFI-01). This matrix says, before anything is signature-ready, which named human may sign which class of document, for which entity, up to what value, and with what checks. It exists so that:

- nobody signs above their authority or for the wrong entity;
- spend is reserved by Finance before signature;
- the document signed is exactly the document that was reviewed (frozen hash);
- the executed copy that comes back is checked for tampering and a genuine signer;
- absence of a signatory near a deadline is planned for, not improvised.

Agents never sign. They hold no e-signature, filing or vendor sign-up credentials, no browser session logged in as a signatory, and never trigger a signature or an "I agree" control on anyone's behalf (CORE_RULES 2, CONTROL_AND_INTERFACES control boundary). A click-through acceptance is a signature and sits in this matrix like any other.

## When to use (and when not)

Use it:

- at intake, to name the likely signatory and approval level;
- before sending any document for signature, to confirm the signatory is authorised for entity, class and value;
- for every acceptance of third-party terms, including online terms, API terms and free tiers;
- for notices that change legal position (termination, renewal refusal, claims);
- when a signatory is absent, leaves or changes role.

Do not use it:

- as the source of the delegation itself: the board or owner delegation is the authority; this matrix records it;
- to approve spend (Finance approves spend under its own matrix; both must agree);
- to decide whether a document should be signed at all (business owner, with qualified advice where required).

## Inputs and evidence

| Input | Source |
|---|---|
| Board resolution or owner delegation of signing authority | Minutes and resolutions (L06) |
| Company constitution and officer list | Statutory registers; Companies House |
| Finance delegated authority matrix | Finance profile |
| Document classes and their execution requirements | Qualified owner |
| E-signature tool accounts and roles | IT (identity owner) |
| Trusted contact details for counterparty signers | Contracts register, prior signed documents, official registers; never the returned document |

## Template

### Part A: Matrix

| # | Document class | Examples | Signatory (title) | Value limit (worst-case exposure, from Finance) | Also required before signing | Segregation |
|---|---|---|---|---|---|---|
| A1 | NDA on approved template | Mutual NDA | | n/a | Within NDA playbook positions | |
| A2 | Third-party terms (online, API, free tier) | Tool sign-up, API key terms | | | L04 automated-use verdict, Finance reservation | |
| A3 | Supplier contract | SaaS, services | | | Finance reservation; review checklist | |
| A4 | Customer contract on our standard paper | Order form under MSA | | | Within clause positions | |
| A5 | Customer contract outside position | Negotiated MSA | | | Qualified owner review, business owner decision | |
| A6 | Data processing terms | DPA | | | DPA checklist, privacy owner | |
| A7 | Legal notice | Termination, non-renewal, claim | | | Qualified owner confirms method and date | |
| A8 | Settlement, waiver, release, admission | | | | Qualified advice | |
| A9 | Employment documents | Offer, contract, settlement | | | People process, qualified advice where required | |
| A10 | Statutory filings and resolutions | Annual filing, officer change | | | L06; company secretary | |
| A11 | Deeds and documents with special execution requirements | Deed of assignment, guarantee | | | Qualified owner confirms execution method | |
| A12 | Anything not listed | | Board or owner | | Qualified owner | |

### Part B: Signatories

| Signatory (title) | Entity | Classes | Value limit | E-signature account (yes/no, owner) | Backup | Delegation ref and expiry |
|---|---|---|---|---|---|---|

### Part C: Execution record (per document)

| # | Field | Entry |
|---|---|---|
| C1 | Contract ID, entity, counterparty legal name | |
| C2 | Document class (Part A row) | |
| C3 | Worst-case exposure and Finance reservation ID | |
| C4 | Approved version and frozen SHA-256 hash | |
| C5 | Qualified review ref (if required) and business owner decision ref | |
| C6 | Signatory and authority check (Part B row, limit not exceeded, delegation in date) | |
| C7 | Segregation check (signatory did not alone prepare it, where configured) | |
| C8 | Sent for signature by (human), date, native process used | |
| C9 | Executed copy hash; text matches C4 (yes/no, differences) | |
| C10 | Counterparty signer identity and authority, verified how (trusted channel, source of contact) | |
| C11 | Dates, entity names and signature blocks correct | |
| C12 | Stored at (single location), registers updated, Finance and business owner told | |

Any mismatch in C9 to C11 holds the contract as suspected tampering or fraud and goes to the legal owner and IT (L02).

### Open decisions and next actions

| # | Decision, question or missing input | Owner | What it unblocks | Status (OPEN, PENDING approval, DONE) |
|---|---|---|---|---|

## How an agent runs it

1. **If prerequisites are missing.** If any of these is missing (the board resolution or owner delegation, the constitution and officer list, the Finance delegated authority matrix, the qualified owner's execution requirements per document class, IT's list of e-signature accounts, or trusted counterparty contact details), do not wait silently: proceed with labelled assumptions in its place (a signatory or limit not yet delegated is marked Unknown or "proposed, not delegated"), and list each missing prerequisite under "Open decisions and next actions" with the action, an owner and what it unblocks. A proposed signatory never signs: nothing is sent for signature until the delegation exists. If no independent reviewer is available, record your own challenge notes and list independent review as a next action with an owner; self-review never closes an adoption gate. An assumption never stands in for an approval or legal advice: a missing approval blocks use, not drafting.
2. **At intake.** Read the matrix and name the class, likely signatory and pre-signature requirements on the intake form.
3. **Before signature.** Check the exposure and reservation with Finance, the qualified review and business owner decision where needed, the signatory's class and limit, delegation expiry and segregation. Freeze the approved version and record its hash. Prepare the execution record C1 to C7 and hand it to the signatory.
4. **After signature.** Compare the executed copy with the frozen hash and text; check entity names, dates and signature blocks; ask a human to verify the counterparty signer through a trusted channel (contact details from the contracts register or an official source, never from the returned document). Record C9 to C12.
5. **Register.** Populate contracts and obligations registers from the executed copy, not the draft. Signed is not performed (XFI-03).
6. **Absence.** Watch Part B delegation expiries and planned absences against upcoming deadlines; alert the legal owner early.

**What the agent may do alone.** Legal administration and research only: classify the document, check limits and expiries, prepare execution records, compare executed text with the frozen version, populate registers and remind internal owners.

**What the agent may not do.** Sign, click "I agree", upload a signature, send an envelope that triggers signature, use or hold an e-signature or vendor sign-up credential, accept terms in a browser, waive a check, extend a delegation or change the matrix. Signing is for the authorised signatory through the native process; changes to the matrix are for the board or owner; whether to sign is the business owner's decision with qualified advice where required.

## Quality checklist

A first draft must pass every draft quality item. Adoption gates stay open until the output is adopted, and nothing is used or published while any gate is open. A field marked Unknown, with how and from whom the answer will be obtained, passes draft quality; an invented value never does.

### Draft quality (a first draft must pass these)

- [ ] Every class has a named signatory by title, a value limit (or n/a) and a backup; where there is no individual backup, the gap is stated.
- [ ] Value limits match the Finance delegated authority on worst-case exposure, not monthly price.
- [ ] Click-through and API terms appear as a class.
- [ ] Each delegation has a source reference and expiry.
- [ ] No agent identity appears in Part B.
- [ ] Execution record shows the frozen hash before signature.
- [ ] Special execution requirements are marked for qualified owner confirmation, not assumed.
- [ ] Missing prerequisites, pending approvals and open questions are listed under "Open decisions and next actions", each with an owner.

### Adoption gates (before the output is used or published)

- [ ] The board or owner has made the delegation the matrix records, and changes to the matrix are theirs.
- [ ] IT confirms no agent identity holds an e-signature account or can reach an "I agree" control.
- [ ] Special execution requirements confirmed by the qualified owner.
- [ ] After signature, the executed hash matches the frozen hash, or differences are resolved before registering.
- [ ] Counterparty signer verified by a human through a trusted channel, source recorded.

## Worked example

*Fictional example. Fernhill Software Ltd, its people, contracts and every figure below are invented for illustration.*

**Fernhill matrix SAM-2026-01, recording board resolution BR-2026-09 and Finance DA-2026-02.**

| Class | Signatory | Value limit (worst-case exposure) | Also required | Backup |
|---|---|---|---|---|
| A1 NDA on approved template | CTO or CEO | n/a | Within NDA playbook | Each backs up the other |
| A2 Third-party terms | Budget holder up to £1,000; CEO up to £25,000; board above | As Finance | L04 verdict PERMITS; reservation | CEO for budget holders; board for the CEO |
| A3 Supplier contract | Budget holder up to £1,000; CEO up to £25,000; board resolution above, CEO signs | As Finance | Review checklist; reservation | CEO for budget holders; no individual backup for the CEO (see honest gap) |
| A4 Customer, standard paper | CEO; head of growth for order forms within positions up to £25,000 annual value | As stated | Clause positions WITHIN | CEO for the head of growth; no individual backup for the CEO |
| A5 Customer, outside position | CEO | Board above £25,000 exposure | External solicitor review | No individual backup |
| A6 DPA | CEO | n/a | Privacy owner checklist | No individual backup |
| A7 Legal notice | CEO | n/a | External solicitor confirms method and date | No individual backup |
| A8 Settlement, waiver | CEO; board above £25,000 | As Finance | External solicitor advice | Board |
| A9 Employment | CEO | n/a | People process | No individual backup |
| A10 Filings, resolutions | CEO as director; finance and operations manager prepares | n/a | L06 | Any other director |
| A11 Deeds | CEO plus a second director or witness, method per document confirmed by the external solicitor | n/a | External solicitor | Any other director |
| A12 Anything not listed | Board | n/a | External solicitor | None needed |

**Part B extract.**

| Signatory | Entity | Classes | Value limit | E-signature account | Backup | Delegation ref and expiry |
|---|---|---|---|---|---|---|
| Founder and CEO | Fernhill Software Ltd | A1 to A11 | £25,000 worst-case exposure; above that, on board resolution | Yes, owner IT (CTO) | Board | BR-2026-09, expires 30 September 2027 |
| CTO | Fernhill Software Ltd | A1; A2 and A3 up to £1,000 as budget holder | £1,000 | Yes, owner IT (CTO) | CEO | BR-2026-09, expires 30 September 2027 |
| Head of growth | Fernhill Software Ltd | A4 order forms within positions; A2 and A3 up to £1,000 | £25,000 annual value (A4); £1,000 (A2, A3) | No | CEO | BR-2026-09, expires 30 September 2027 |

Only the CEO and CTO hold e-signature accounts; IT confirmed on 20 November 2026 that no agent identity can reach the e-signature tool or any vendor "I agree" control (denial test recorded). Segregation: the head of growth may not sign an order form they negotiated outside position.

**Execution record for the SMS provider contract (SR-2026-071).** Class A3, with the incorporated DPA checked under A6. Exposure £54,500 (above £25,000), so board resolution BR-2026-14 on 24 November 2026; reservation RES-2026-044. Approved version hash frozen by the Legal specialist agent after the external solicitor's advice on the DPA (LA-2026-29). Segregation: the contract was prepared by the CTO and the Legal specialist agent, not by the CEO. Sent for signature by the CTO through the e-signature tool; the CEO signed on 26 November 2026. The executed copy's hash differed from the frozen hash; the agent compared text and found the provider had changed the start date field from 1 December to 1 January. The contract was held, the legal owner and CTO told. The CEO called the provider on the number in the provider's earlier signed quote, confirmed 1 December was agreed and the change was an error in their system, and confirmed on the same call the provider's signer and their authority to sign; a corrected copy matching the frozen text was executed on 27 November 2026, together with the DPA side letter. Registers populated from the corrected copy; Finance and the CTO notified.

**Honest gap.** The CEO is the only signatory above £1,000 apart from the board. A planned two-week absence in February 2027 has no delegation yet; the agent raised it as a decision for the CEO and board, with the obligations due in that window listed.

**Open decisions and next actions.**

| # | Decision, question or missing input | Owner | What it unblocks | Status |
|---|---|---|---|---|
| 1 | Delegate signing cover for the CEO's February 2027 absence, or record that the board signs in that window | Board, on the CEO's proposal | Deadlines due in February 2027 | OPEN |
| 2 | Decide whether to name an individual backup above £1,000 | Board | Backup gaps in A3 to A7 and A9 | OPEN |

## Common mistakes

- **Treating click-through as not signing.** Accepting online terms binds the business.
- **Limits on monthly price.** Use worst-case exposure, as Finance does.
- **Trusting the returned document.** Verify signer and contact details through a source you already hold.
- **Skipping the hash comparison.** Small changes after approval are how wrong dates and terms slip in.
- **Agents near signing tools.** A browser session logged in as a signatory is a signing credential.
- **No absence cover.** A deadline does not wait for a signatory's holiday.
- **Matrix as authority.** It records a delegation; the board or owner gives it.
