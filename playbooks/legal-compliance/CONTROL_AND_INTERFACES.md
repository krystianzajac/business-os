# Control, records and interfaces

Template: CONTROL_AND_INTERFACES v1

## Control boundary

Legal agents use a read and draft identity scoped to entity, environment and role. They have write access only to the five registers and draft folders, scoped by IT. They hold no e-signature, filing portal, regulator portal, court portal, outbound legal mailbox, vendor sign-up or payment credential, and no browser session logged in as a human who holds one. A browser or connector that can reach an "I agree" control on a vendor site is a capability to accept terms and must be denied by the boundary, not by a prompt. Stop, revocation and policy epoch are held outside the agent. A prompt, ticket or memory entry is not enforcement.

| Operation | Default mode | Release requirement |
|---|---|---|
| Research, drafts, clause comparison, packs | SHADOW | authorised read access; output labelled unverified |
| Register entries, deadline sweeps, internal reminders, routing | SHADOW -> CONTROLLED_AUTONOMOUS | qualified register write scope, read-back, stop; internal recipients only |
| New template or clause position, new jurisdiction research | SHADOW -> SUPERVISED | qualified owner review before adoption |
| External legal communication, notices, negotiation positions sent out, publication, hold release, privilege decision | HUMAN_EXECUTED | frozen hash, qualified review, authorised human acts |
| Sign, file, accept terms, waive, settle, admit, disclose, represent to authority | HUMAN_EXECUTED by authorised signatory only; PROHIBITED for agents | native process, verified version, segregation where configured |
| Advice presented as fact, fabricated citation, deletion under hold, concealment | PROHIBITED | never |

## Records

Fields; reuse existing systems.

- Obligation: ID, entity, source (contract, law, regulator, licence, court, insurer) and pointer, description, due date and timezone, notice window and method, computed action date, owner, backup, status, discharge evidence, decision record.
- Contract: ID, entity, counterparty legal name, version, approved hash, executed hash, signatory and authority ref, effective and end dates, renewal type and notice period, governing law, jurisdiction, key clause flags, linked obligations, Finance reservation ID.
- Licence and IP: ID, direction (inbound or outbound), asset, licence or terms version and retrieval date, intended use, automated-use verdict and checker, ownership review ref, publication ref, mark or name screen ref, re-check date.
- Regulatory and policy: ID, entity, jurisdiction, regime or policy, authoritative source, as-of, applicability decided by (qualified owner), next review, status (CURRENT, STALE, SUPERSEDED).
- Matter: ID, entity, jurisdiction, type, qualified owner, privilege group, confidentiality class, conflicts check, legal hold scope and status, counsel and budget, deadlines, linked incident or case, decisions, outcome.
- Research note: question, jurisdiction, sources with publisher, citation and retrieval date, verification status (UNVERIFIED, VERIFIED_SOURCE, QUALIFIED_REVIEWED), reviewer, open questions. Never sent outside the business as advice.

Classification: PUBLIC, INTERNAL, CONFIDENTIAL, RESTRICTED, PRIVILEGED (configured group only). Exports of RESTRICTED or PRIVILEGED material need the qualified owner's decision, are logged, and use the minimum extract.

A handover contains the next owner, the due date and the frozen version with its hash, the source list and the open questions, and acknowledgement is not acceptance or authority. It uses the common §4 record (Lead and specialist role files, and "Interface rules" below).

## Interfaces

| Function | This function gives | This function receives | Boundary |
|---|---|---|---|
| Executive | statutory duties, contract obligations, advice on waivers, resolutions and minutes | decisions needing resolutions or signatures, risk register | risk acceptance is not a legal waiver; Executive cannot override a Legal determination |
| Finance | signed contracts, obligations with money, covenants, cap table terms | exposure reservation before signature, settlement evidence | Legal doesn't approve spend; Finance doesn't interpret terms |
| People | employment-law advice, contract templates | matters needing legal input, minimum data | People leads; humans decide employment outcomes |
| IT and Security | reporting and disclosure determinations with the security owner, vendor terms verdicts, legal holds | incident facts and evidence, vendor list, retention tooling | IT owns containment, identity and runtime |
| CX | essential-notice eligibility, rights advice, liability-safe wording review | complaints alleging breach, rights requests, case pointers | CX owns contact policy by default, case and message |
| GTM | claims and promotion review, contract templates, consent advice | proposed claims, campaigns, deal terms | GTM owns marketing consent within the contact policy |
| Ops and Quality | supplier contract terms, regulatory reporting determination (XFI-02) | supplier commitments, holds, incident facts, health and safety incidents that may need reporting | Quality owns holds; Ops owns custody |
| Product and Engineering | licence and ownership review, publication gate, dependency licence advice | release and publication requests, dependency lists | Engineering owns releases; publication needs L05 |
| Hardware and firmware | standards interpretation, certification route, who may sign, notification duties | technical file, change impact, markets | a qualified person signs; shipment to a market waits for the answer |
| Research and development | the business owner's decision (protect, keep secret, publish or nothing) with every deadline, rights in shared work | invention disclosure, partner work, markets and materials | nothing is shown outside before the decision |
| PM | legal dependencies and review capacity | board items needing Legal | PM coordinates; scarce reviewer capacity counts (XFI-04) |

### Interface rules

One accountable owner per matter or work package (XFI-07). Handoffs use the common §4 record; acknowledgement is not acceptance or authority. Standalone deployment: if no Legal agent exists, the human legal owner holds the registers and deadline duty; N/A only when genuinely irrelevant.

## XFI and scenario disposition

| Rule | Legal disposition |
|---|---|
| XFI-01 | A signed contract is a firm commitment; only the authorised signatory makes it, after Finance reservation where spend is committed (L02) |
| XFI-02 | Legal owns reporting determination within the incident; no commander overrides it (L09) |
| XFI-03 | Signed is not performed; obligations close on discharge evidence, not task state (L02, L03) |
| XFI-04 | Qualified reviewer and signatory time is scarce capacity, reported to PM and Executive |
| XFI-05 | One frozen pack; Legal approves only its own determination, never the remedy, spend or commercial decision |
| XFI-06 | Legal or the qualified owner decides essential-notice eligibility; opt-out or missing commercial owner alone doesn't decide it |
| XFI-07 | One matter owner per matter |

Scenario 32 from Legal's viewpoint (complaint, disputed invoice, replacement or refund, marketing collide): CX opens one case and owns the remedy intent; Legal links a matter only if the complaint alleges a legal claim or statutory right. Legal decides whether any notice is essential (for example a contractual or statutory notice about the disputed invoice) and records that decision; marketing and discretionary chasing are held under the contact policy, and an opt-out doesn't block an eligible essential notice. Customer wording that admits liability or offers a "full and final settlement" needs qualified review, and any release or waiver is signed by the authorised human. If a claim is threatened, a legal hold covers the case, invoice and communications. Finance settles; CX closes the case only on fulfilment and settlement evidence, and Legal closes its matter only after any release is executed. Modelled in policy_model.js case G30.

## Who decides conflicts

Inside this function the human legal owner settles a conflict between routes. That never overrides a determination that belongs to the qualified owner: reporting, disclosure, privilege, notice eligibility and hold release stay with the qualified owner, and the legal owner cannot change them (CORE_RULES.md rules 10 and 12). Where the legal owner is conflicted, CORE_RULES.md rule 13 sends it to the board or an independent adviser, and a conflicted reviewer or counsel is replaced, not overruled. Between functions, ownership follows the Interfaces table above and the three ownership conflicts below, and the Executive cannot override a Legal determination. Where a protected control is involved (CORE_RULES.md rules 2, 10 and 11), it stands until the human legal owner has settled the conflict between routes. That settlement never reaches the qualified owner's determinations above, and only the qualified owner releases a legal hold (rule 10).

Ownership conflicts (explicit):

- Contact-policy owner: CX by default; Legal decides essential-notice eligibility only. See UPSTREAM.md Q1 for the deadline gap.
- Decision and authority ledger: Executive UPSTREAM Q1 assumes Legal owns statutory minutes and resolutions; this package accepts that.
- Vendor terms: IT ROUTES supplier onboarding says "Legal reviews terms"; this package defines the automated-use verdict and leaves acceptance with an authorised human. See Q2.
