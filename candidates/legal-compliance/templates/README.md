# Legal and compliance templates

These templates execute the routes in `../ROUTES.md`. They implement the playbook's activity types, registers and controls; they never grant authority and they are not legal advice. A template supports a qualified adviser; it never replaces one. Law differs between jurisdictions (including between England and Wales, Scotland and Northern Ireland) and changes over time, so every position, threshold, deadline and source in a filled template is checked by the named qualified owner for the configured jurisdiction before anyone relies on it. Filled-in templates belong in the business's own private registers and document store, never inside the installed package.

## Task to template

Find the request, open that one template, and start. "Needs first" lists what the template expects; if any of it is missing, follow the template's "If prerequisites are missing" step (draft with labelled assumptions and list each gap as a next action with an owner) rather than producing the prerequisites unasked or waiting. Drafting never needs an approval; using, sending or publishing the output does.

| If the owner asks | Use | Needs first | Route |
|---|---|---|---|
| Someone wants us to sign a contract: what happens next? | [Contract request intake form](CONTRACT_REQUEST_INTAKE.md) | Business owner's request; signature authority matrix | L01 |
| Review this contract (or their terms) for us | [Contract review checklist](CONTRACT_REVIEW_CHECKLIST.md) | Intake record; clause positions record | L01 |
| Can we sign this NDA? | [NDA playbook](NDA_PLAYBOOK.md) | Approved NDA template and positions | L01 |
| What will we accept, and where do we walk away, on our MSA and terms? | [Clause positions record](CLAUSE_POSITIONS_RECORD.md) | Qualified owner advice; business owner decisions | L01 |
| Who is allowed to sign what? | [Signature authority matrix](SIGNATURE_AUTHORITY_MATRIX.md) | Board or owner delegation; Finance delegated authority | L02 |
| What renewals, notice dates and obligations are coming up? | [Obligations and renewals register](OBLIGATIONS_AND_RENEWALS_REGISTER.md) | Contracts register; statutory calendar | L03 |
| Do we own our code and content, and are our licences in order? | [IP and licence register](IP_AND_LICENCE_REGISTER.md) | Vendor terms; contributor terms; dependency lists | L05 (L04) |
| What new laws or rules affect us? | [Regulatory horizon log](REGULATORY_HORIZON_LOG.md) | Authoritative source list from the qualified owner | L07 |
| What personal data do we process, and is this new use high risk? | [Record of processing and DPIA](ROPA_AND_DPIA.md) | Data steward's inventory; product specs | L08 |
| Check our privacy notice, or a customer's or supplier's data processing terms | [Privacy notice and DPA checklist](PRIVACY_NOTICE_AND_DPA_CHECKLIST.md) | Record of processing; contracts | L08 (L01, L04) |
| Are the terms our customers see right, and can we prove they agreed? | [Customer terms lifecycle record](CUSTOMER_TERMS_LIFECYCLE.md) | Live terms in each sales channel; qualified owner | L01 (L03) |
| We made something new: protect it, keep it secret or publish it? | [Invention and know-how record](INVENTION_AND_KNOW_HOW_RECORD.md) | Inventor's account; contributors' contracts; patent attorney | L05 |
| A regulator or authority has written, called or is visiting | [Regulator and authority correspondence log](REGULATOR_CORRESPONDENCE_LOG.md) | The original letter; proof that it is genuine; qualified owner | L09 (L07) |

## How to use a template

Every template has the same eight sections: purpose; when to use (and when not); inputs and evidence; the template; how an agent runs it; quality checklist; worked example; common mistakes. Fill from authoritative sources (the signed document, the official register, the publisher of the legislation or guidance), record source, version and retrieval date for every fact, and mark assumptions and open questions. Each quality checklist has two parts. **Draft quality** is what a first draft must pass; a field marked Unknown, with how and from whom the answer will be obtained, passes it, and an invented value never does. **Adoption gates** (approvals, independent review, acknowledgements, external actions and checks that need data the business has not yet supplied) stay open until the output is adopted, and nothing is used, sent or published while a gate is open. A draft is finished when draft quality passes, not when every field has text. The worked example in each template shows a draft that passes its own checklist: copy its patterns, not its figures.

**The split of work is the same in every template.** Agents do legal research (labelled UNVERIFIED until qualified review) and legal administration (registers, calendars, intake, routing, document control, internal reminders). Business decisions belong to the accountable human business owner. Professional advice and reserved legal activities belong to the named qualified owner. Signing, filing, accepting third-party terms (including click-through), waiving, settling, giving legal notice, disclosing to an authority or counterparty and representing the business belong to an authorised human signatory through the native process. Agents send nothing external. CORE_RULES.md and CONTROL_AND_INTERFACES.md decide who acts; a template never does.

**UK sources.** UK worked examples cite sources generically: legislation from legislation.gov.uk, data protection guidance from the Information Commissioner's Office (ICO), company filings from Companies House, trade marks from the UK Intellectual Property Office. No template states a current threshold, fee, deadline or limit as fact; retrieve the current text, record the retrieval date and have the qualified owner confirm it.

## Index

| Template | Route | Output | Depends on |
|---|---|---|---|
| [Contract request intake form](CONTRACT_REQUEST_INTAKE.md) | L01 | Classified, registered request with owner, deadline and next step | Business owner's request, signature authority matrix |
| [Contract review checklist](CONTRACT_REVIEW_CHECKLIST.md) | L01 | Clause-by-clause issue list with hidden-terms check, frozen hash and routing | Clause positions record, intake form |
| [NDA playbook](NDA_PLAYBOOK.md) | L01 | NDA comparison against positions, fallbacks and walk-aways | Approved NDA template and positions |
| [Clause positions record](CLAUSE_POSITIONS_RECORD.md) | L01 | Approved standard, fallback and walk-away per clause for MSA and customer terms | Qualified owner, business owner decisions |
| [Signature authority matrix](SIGNATURE_AUTHORITY_MATRIX.md) | L02 | Who may sign what, for which entity, up to what value | Board or owner delegation, Finance delegated authority |
| [Obligations and renewals register](OBLIGATIONS_AND_RENEWALS_REGISTER.md) | L03 | Dated obligations with computed action dates, owners and discharge evidence | Contracts register, statutory calendar |
| [IP and licence register](IP_AND_LICENCE_REGISTER.md) | L05 (L04) | Inbound and outbound licences, ownership reviews, publication gate record | Vendor terms, contributor terms, dependency lists |
| [Regulatory horizon log](REGULATORY_HORIZON_LOG.md) | L07 | Monitored changes with source, as-of, applicability decision and next review | Authoritative source list from the qualified owner |
| [Record of processing and DPIA](ROPA_AND_DPIA.md) | L08 | UK GDPR record of processing entries and impact assessment drafts | Data steward's inventory, product specs |
| [Privacy notice and DPA checklist](PRIVACY_NOTICE_AND_DPA_CHECKLIST.md) | L08 (L01, L04) | Privacy notice review and processing terms check | Record of processing, contracts |
| [Customer terms lifecycle record](CUSTOMER_TERMS_LIFECYCLE.md) | L01 (L03) | Terms register, yearly review, approved publication, tested proof of acceptance | Clause positions record, CX practice |
| [Invention and know-how record](INVENTION_AND_KNOW_HOW_RECORD.md) | L05 | Confidential disclosure, decision, filing path, quarterly protection check | Ownership review, trade secret register |
| [Regulator and authority correspondence log](REGULATOR_CORRESPONDENCE_LOG.md) | L09 (L07) | Logged item, confirmed deadline, approved reply, tracked promises | Obligations register, facts from their owner |

Suggested order for a new business: signature authority matrix, obligations and renewals register, contract request intake, clause positions record, contract review checklist, NDA playbook, record of processing, privacy notice and DPA checklist, IP and licence register, regulatory horizon log. Review the customer terms before the first sale; start the regulator log with the first letter, and the invention record before anything new is shown.

## The worked example company (fictional)

All worked examples use **Fernhill Software Ltd**, the fictional UK trades scheduling software company from `../../../playbooks/gtm/TEMPLATES/README.md` and the Finance templates (`../../finance/templates/README.md`). Fernhill, its people, contracts, suppliers, record IDs and every figure and date below are invented for illustration. Roles are named by title only.

- **Entity.** One private company limited by shares, registered in England and Wales; no subsidiaries. 14 staff (16 from January 2027), about 900 paying customers, almost all trades businesses in Great Britain, a handful in Northern Ireland. No customers outside the UK. Year end 31 March.
- **Customer contracts.** Self-serve customers accept Fernhill's online subscription terms when they sign up (Core £39, Plus £55 per user per month plus VAT). Firms over 10 staff buy through inside sales on a master services agreement (MSA) plus order form; 85 of them pay on 30-day invoice terms. Some sole traders may be consumers for some purposes; the qualified owner has been asked to advise (open question LQ-2026-03).
- **Personal data.** Fernhill is controller for its own account, billing and marketing data and processor for the job data its customers enter (householders' names, addresses, phone numbers, job notes, photos and sometimes access instructions). A data processing addendum is incorporated into both sets of customer terms.
- **People in legal roles.** Founder and CEO: human legal owner and authorised signatory (limits in the signature authority matrix). CTO: security owner and signatory for NDAs and low-value vendor terms. Finance and operations manager: privacy owner and data protection lead (not a designated data protection officer; whether one is needed is a qualified question), company secretarial administration, register owner of record. Head of growth and CX lead: business owners for sales and customer contracts. External solicitor (a commercial law firm on a fixed-fee retainer, referred to as "the external solicitor"): qualified owner for contracts, data protection, IP and employment in England and Wales; Scotland and Northern Ireland questions are referred onward. External accountant: Finance adviser. Investor director: board member.
- **Systems.** Contracts in one shared drive folder plus the existing e-signature tool (CEO and CTO accounts only); the five registers as tabs in one spreadsheet; legal work on the existing task board; insurance (professional indemnity and cyber) through a broker, policy wording held by the finance and operations manager.
- **Agents.** Legal Lead and one pooled Legal specialist, with the shared Devil's Advocate and verifier used by Finance and Executive. All in SHADOW except the L03 deadline sweep, which runs weekly on a human-started trigger because no scheduler is qualified.
- **Linked records from other packs.** SMS provider contract SR-2026-071 (Finance spend request: 24 months, 90 days' notice, auto-renews for 12 months, board approved 24 November 2026); delegated authority DA-2026-02 (Finance).
