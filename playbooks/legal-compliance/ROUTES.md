# Routes

Template: ROUTES v1

## Rules for every route

Every route: verify identity, entity, jurisdiction, epoch and authority -> read authoritative sources -> classify (LC0 to LC4) -> prepare with source pointers -> DA challenge if LC2 or LC3 -> freeze document, version and hash -> qualified review where required -> rightful human decision or signature through the native process -> register update -> handoff with acknowledgement -> verify the actual downstream effect. All routes are disabled by this document. Missing evidence holds the affected item with owner and due date; unrelated work continues.

Every route starts DISABLED or in SHADOW, as in [CONFIG.example.json](CONFIG.example.json), and needs the installation gate in [DEPLOYMENT.md](DEPLOYMENT.md) before live use. [CORE_RULES.md](CORE_RULES.md) and the safe action protocol in [MASTER_PLAYBOOK.md](MASTER_PLAYBOOK.md) apply to every route and are not repeated in a route. The owner shown in the index runs the route. The human decisions named in a route stay with the people named there.

## Route index

| ID | Route | Owner | Starting mode | Recipes | Forms |
|---|---|---|---|---|---|
| L01 | Contract intake, drafting, review and negotiation preparation | Legal Lead | SHADOW | none | [Contract request intake form](FORMS/CONTRACT_REQUEST_INTAKE.md), [contract review checklist](FORMS/CONTRACT_REVIEW_CHECKLIST.md), [clause positions record](FORMS/CLAUSE_POSITIONS_RECORD.md), [NDA playbook](FORMS/NDA_PLAYBOOK.md), [customer terms lifecycle record](FORMS/CUSTOMER_TERMS_LIFECYCLE.md) |
| L02 | Signature and execution | Legal Lead (an authorised signatory signs) | SHADOW | none | [Signature authority matrix](FORMS/SIGNATURE_AUTHORITY_MATRIX.md), [obligations and renewals register](FORMS/OBLIGATIONS_AND_RENEWALS_REGISTER.md) |
| L03 | Obligations, notices, renewals and terminations | Legal Lead | SHADOW | none | [Obligations and renewals register](FORMS/OBLIGATIONS_AND_RENEWALS_REGISTER.md), [customer terms lifecycle record](FORMS/CUSTOMER_TERMS_LIFECYCLE.md) |
| L04 | Third-party and vendor terms | Legal Lead (IT owns security review, Finance the spend) | SHADOW | none | [IP and licence register](FORMS/IP_AND_LICENCE_REGISTER.md), [privacy notice and DPA checklist](FORMS/PRIVACY_NOTICE_AND_DPA_CHECKLIST.md) |
| L05 | Licensing, IP, ownership and publication | Legal Lead | SHADOW | [trade-secret-capture](../../recipes/trade-secret-capture/RECIPE.md) | [IP and licence register](FORMS/IP_AND_LICENCE_REGISTER.md), [invention and know-how record](FORMS/INVENTION_AND_KNOW_HOW_RECORD.md) |
| L06 | Corporate records, filings and board materials | Legal Lead (company secretary where configured) | SHADOW | none | [obligations and renewals register](FORMS/OBLIGATIONS_AND_RENEWALS_REGISTER.md) |
| L07 | Regulatory monitoring and policy register | Legal Lead | SHADOW | none | [Regulatory horizon log](FORMS/REGULATORY_HORIZON_LOG.md), [regulator and authority correspondence log](FORMS/REGULATOR_CORRESPONDENCE_LOG.md) |
| L08 | Data protection and privacy coordination | Legal Lead (CX and People own rights requests) | SHADOW | none | [Record of processing and DPIA](FORMS/ROPA_AND_DPIA.md), [privacy notice and DPA checklist](FORMS/PRIVACY_NOTICE_AND_DPA_CHECKLIST.md) |
| L09 | Incidents, disclosures and notifications | Legal Lead (with the security owner) | SHADOW | none | [regulator and authority correspondence log](FORMS/REGULATOR_CORRESPONDENCE_LOG.md), [obligations and renewals register](FORMS/OBLIGATIONS_AND_RENEWALS_REGISTER.md), [record of processing](FORMS/ROPA_AND_DPIA.md) |
| L10 | Disputes, claims, insurance, legal holds and external counsel | Legal Lead (the human legal owner gives adviser instruction and budget) | SHADOW | none | [obligations and renewals register](FORMS/OBLIGATIONS_AND_RENEWALS_REGISTER.md) |
| L11 | Employment-law coordination | People (Legal or the qualified adviser advises) | SHADOW | none | none |
| L12 | Due diligence (optional module M1) | Legal Lead (optional module M1) | SHADOW | none | none |

## Routes

Each route below gives its trigger and what it does, and what counts as accepted. What stops a route and what needs a person are in the chain above and in the route, and the handoff names the next owner. Forms execute the routes; they grant no authority and change no rule here (index in [FORMS/README.md](FORMS/README.md)). Every route starts in SHADOW.

### L01 Contract intake, drafting, review and negotiation preparation
Trigger: request from any function, inbound counterparty draft. Record entity, counterparty, purpose, value and exposure, governing law and jurisdiction, deadline and business owner. Draft only from approved templates and positions; compare counterparty drafts clause by clause against the approved positions record, marking each as within position, outside position or not covered. Prepare a negotiation pack: issues ranked by consequence, fallback positions already approved, open questions for the qualified owner. Hidden terms check: auto-renewal, minimum term, unilateral variation, exclusivity, liability caps, indemnities, IP assignment, data processing, governing law changes and terms incorporated by reference (fetch and register them). Agents may send nothing external; the business owner or authorised negotiator sends approved positions. Acceptance: frozen draft hash, issue list, qualified review where any item is outside position or LC3, business owner decision recorded. Every function uses the contract request form. Legal acknowledges the request to the sender with a reviewer and an answer date, and reports the executed copy's reference back.

Customer and website terms. Review every set of customer terms yearly and on any change of product, price model, market, sales channel or law. The qualified owner approves the text, the business owner accepts its effect, and Customer experience places it at the right point. Test each channel to prove that version, time and customer are stored. Existing customers get notice as the terms and the law require. The terms register here is the only one; Customer experience records where each version is shown and how it was accepted, using the register IDs.

Forms: [Contract request intake form](FORMS/CONTRACT_REQUEST_INTAKE.md); [contract review checklist](FORMS/CONTRACT_REVIEW_CHECKLIST.md) (hidden-terms list); [clause positions record](FORMS/CLAUSE_POSITIONS_RECORD.md) (MSA and customer terms); [NDA playbook](FORMS/NDA_PLAYBOOK.md); [customer terms lifecycle record](FORMS/CUSTOMER_TERMS_LIFECYCLE.md).

### L02 Signature and execution
Trigger: signature-ready contract. Check Finance has reserved the exposure where the contract commits spend (XFI-01) and that the signatory is authorised for the entity, document class and value. The signatory signs through the native e-signature or wet-ink process; no agent holds signing credentials or triggers signature on anyone's behalf. On return, verify the executed copy's text matches the approved hash, the signer identity through a trusted channel (not contact details in the returned document), date and counterparty entity. Mismatch, unexpected signer or altered text holds as suspected tampering or fraud and goes to the legal owner and IT. Acceptance: executed copy stored once, contract and obligations registers populated, Finance and the business owner notified; signed is not performed (XFI-03).

Forms: [Signature authority matrix](FORMS/SIGNATURE_AUTHORITY_MATRIX.md) (executed-copy verification); [obligations and renewals register](FORMS/OBLIGATIONS_AND_RENEWALS_REGISTER.md) (population on signature).

### L03 Obligations, notices, renewals and terminations
Trigger: register entry, daily sweep, notice received. For each obligation compute the action date (for renewals: end date minus notice period minus configured lead time) and alert the owner and backup. Hidden auto-renewal found after signature is registered immediately with the earliest available notice date. The human owner decides renew, renegotiate or terminate; the authorised signatory issues any notice that changes legal position, by the contractually required method, and keeps proof of service. Inbound notices are logged with receipt time and routed the same day; computed response deadlines are confirmed by the qualified owner. Acceptance: discharge evidence or a recorded human decision before the deadline; a passed deadline is an incident, not a status.

Forms: [Obligations and renewals register](FORMS/OBLIGATIONS_AND_RENEWALS_REGISTER.md); [customer terms lifecycle record](FORMS/CUSTOMER_TERMS_LIFECYCLE.md) (next review dates).

### L04 Third-party and vendor terms
Trigger: any new tool, provider, API, data source, marketplace or platform, and any change to how an existing one is used (for example moving from interactive to automated or agent use). Retrieve current terms, acceptable use and data terms; record version, retrieval date and the intended use. Check explicitly for automation, agent, scraping, rate, resale, data training, confidentiality, liability, auto-renewal and jurisdiction clauses. Verdicts: PERMITS (with conditions), PROHIBITS, UNCLEAR (needs qualified review or vendor confirmation in writing). Agents never accept terms; an authorised human accepts after the check. Automated reliance on UNCHECKED or UNCLEAR terms is flagged to the owner and blocked for unattended routes; PROHIBITS blocks. Re-check on vendor change notices and monthly for automated routes. IT owns security review and Finance the spend.

Forms: [IP and licence register](FORMS/IP_AND_LICENCE_REGISTER.md) (inbound terms and automated-use verdict); [privacy notice and DPA checklist](FORMS/PRIVACY_NOTICE_AND_DPA_CHECKLIST.md) (vendor processing terms).

### L05 Licensing, IP, ownership and publication
Trigger: proposal to publish code, documents or data; new name, brand or slogan; inbound contribution; new dependency. Ownership review first: authorship of each contribution, employment and contractor terms, agent-generated material and the terms of the tools that generated it, third-party content and dependency licences, standards copyright. The authorised owner chooses the outbound licence (for example separate licences for documentation and for software) and records that it applies only on publication. Name or trade mark screen: search configured registers and common use, record results as a screen, not clearance; the qualified owner advises and the business owner decides. Publication gate is separate from private merges: ownership review complete, licence decision recorded, notices present, secrets and personal data scan clean, maintainer approval, then publication by an authorised human or a separately qualified publishing route. Acceptance: licences and IP register updated with ownership evidence and publication reference.

Inventions, designs and know-how. Ask "is there anything new here?" at design reviews and project closes, and before anything new is shown outside. Record it confidentially, take a patent attorney's advice, then the business owner chooses: file, register, keep secret, publish or do nothing. Every date comes from the attorney. Check protection quarterly. A disclosure form sent by Research and development counts as section 1 of the record, so the inventor is not asked twice. Return the decision and dates to the sender.

Forms: [IP and licence register](FORMS/IP_AND_LICENCE_REGISTER.md) (ownership review, name screen, publication gate); [invention and know-how record](FORMS/INVENTION_AND_KNOW_HOW_RECORD.md).

### L06 Corporate records, filings and board materials
Trigger: statutory calendar, board cycle, change of officers, shareholders or registered details. Maintain statutory registers, resolutions and minutes in the existing system; Legal owns statutory minutes and resolutions, Executive owns decision content. Assemble board packs from authoritative sources with as-of dates; draft minutes for the chair or company secretary to approve. Filing calendar per entity and jurisdiction, verified by the qualified owner; prepare filings, the authorised human files and the receipt is stored. Acceptance: approved minutes and resolutions, filing receipt, register updated.

Forms: none specific; statutory filing dates go in the [obligations and renewals register](FORMS/OBLIGATIONS_AND_RENEWALS_REGISTER.md); board materials use the Executive [board and investor update](../executive-management/templates/BOARD_AND_INVESTOR_UPDATE.md) template.

### L07 Regulatory monitoring and policy register
Trigger: configured source feeds, quarterly review, new product, market or entity. Monitor only sources the qualified owner has listed as authoritative for each regime. A detected change becomes a matter with impact notes, labelled unverified; the qualified owner confirms applicability and effective date. Every register entry carries source, as-of and next review; past review date marks it STALE and blocks reliance for new decisions. Internal policies have owner, version, effective date, jurisdiction, review trigger (for example a law change, incident, new entity or reorganisation) and supersession; only the approved current version is relied on. The business never states it complies with a regime on the strength of this register.

Forms: [Regulatory horizon log](FORMS/REGULATORY_HORIZON_LOG.md); [regulator and authority correspondence log](FORMS/REGULATOR_CORRESPONDENCE_LOG.md) (bodies we deal with, and what they tell us).

### L08 Data protection and privacy coordination
Trigger: new processing, vendor, product feature, rights request, retention review. Maintain records of processing by reference to the data steward's inventory; flag where an impact assessment may be required for the qualified owner to decide. Rights requests are owned by CX for the customer relationship and People for staff; Legal advises on exemptions and deadlines. Retention and deletion follow the schedule; legal holds win. Data processing terms are checked under L01 or L04. Cross-border transfers and new lawful bases need qualified review.

Forms: [Record of processing and DPIA](FORMS/ROPA_AND_DPIA.md); [privacy notice and DPA checklist](FORMS/PRIVACY_NOTICE_AND_DPA_CHECKLIST.md).

### L09 Incidents, disclosures and notifications
Trigger: IT or Quality incident, health and safety incident from Operations that may need reporting, complaint alleging a legal breach, regulator or authority contact. Open or link one matter to the incident record; receive facts and evidence from IT (cyber), Quality (product) or CX (customer). Record any candidate notification duty and its deadline from the moment of awareness as the qualified owner determines it. Legal and the security owner decide reporting and disclosure; Legal decides essential-notice eligibility (XFI-06); CX owns the customer message; an authorised human submits to the authority. If the decision isn't made as the deadline approaches, escalate directly to the legal owner and beyond; never auto-submit and never let it lapse silently. Acceptance: decision record, submission receipt or recorded decision not to notify with reasons, linked to the incident.

Letters, calls and visits from an authority. Log them the same day, check through independent contact details that they are genuine, and confirm the deadline with the qualified owner. Answer what was asked, from evidence; an authorised human approves and sends. No record is changed or deleted once a request is known or expected.

Forms: [regulator and authority correspondence log](FORMS/REGULATOR_CORRESPONDENCE_LOG.md); candidate notification duties and deadlines go in the [obligations and renewals register](FORMS/OBLIGATIONS_AND_RENEWALS_REGISTER.md); processing context from the [record of processing](FORMS/ROPA_AND_DPIA.md).

### L10 Disputes, claims, insurance, legal holds and external counsel
Trigger: threatened or actual claim, property damage reported by Customer experience, demand letter, court or tribunal document, insurer notice requirement. Open a matter; apply a legal hold on request of the qualified owner across affected systems and confirm with owners; notify insurers within policy terms through the authorised human, with the insurance owner named in Finance's insurance register. Run a conflicts check before instructing counsel; conflicted counsel or reviewers are replaced. Privileged material stays in the privilege group with access logged; the agent never asserts privilege applies. External counsel instructions, budgets and invoices are tracked against the matter. No agent communicates with the other side, a court or a tribunal. Settlement, admission and waiver are decided by the authorised human after qualified advice. Acceptance: hold confirmations, matter record current, outcome and lessons.

Forms: none specific; insurer notification conditions and court or tribunal deadlines go in the [obligations and renewals register](FORMS/OBLIGATIONS_AND_RENEWALS_REGISTER.md).

### L11 Employment-law coordination
Trigger: People route needing legal input (contracts, right to work, investigations, restructuring, dismissal). People leads and owns the process and records; humans make every employment decision; Legal or the qualified adviser advises on jurisdiction, process and risk. Minimum necessary personal data; case material restricted. Legal never decides the employment outcome.

Forms: none in this package; People owns the process and its records.

### L12 Due diligence (optional module M1)
Trigger: financing, acquisition, major customer or supplier onboarding. Build the request list, map responses to registers, flag gaps and red flags for the qualified owner. Data room access is named, scoped and expiring with Finance and IT; disclosure of restricted material is a human decision per scope. Findings are labelled by verification status. Acceptance: issue list with owners, qualified sign-off on the legal findings.

Forms: due diligence uses the Finance [investor data room index](../finance/templates/INVESTOR_DATA_ROOM_INDEX.md) with this package's registers as sources.
