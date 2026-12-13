# Master playbook v1.0 candidate

## Scope
Contract intake, drafting, review, clause comparison and negotiation preparation; obligations, notices, renewals and terminations; third-party and vendor terms; licensing, IP and publication; corporate records, filings and board materials (company secretarial support); regulatory monitoring and the policy register; data protection coordination; incident reporting determinations; disputes, claims, insurance, legal holds and external counsel; employment-law coordination with People; due diligence. Jurisdiction is private configuration, verified at deployment by a qualified person.

Optional modules: M1 due diligence (L12), M2 regulated-sector register (sector licences, permits, supervisory reporting), M3 multi-entity company secretarial. Non-goals: a law firm, a source of legal advice, a compliance certification, a court or regulator interface, a replacement CLM, document management or e-signature system, a standing legal department, privilege guarantees, or any jurisdiction-specific legal content in the universal package.

## Activity types (who may do what)
| Type | Examples | Who |
|---|---|---|
| Legal research | find and summarise sources, compare clauses against approved positions, map obligations | Agent, labelled unverified until qualified review |
| Legal administration | registers, calendars, document control, routing, intake, reminders to internal owners, board pack assembly | Agent under standing mandate once qualified |
| Business decision | accept a commercial risk, choose to renew, choose a licence, pick a name | Accountable human business owner, informed by Legal |
| Reserved legal activity | activities the configured jurisdiction reserves to licensed or qualified persons (for example conduct of litigation or certain filings) | Qualified human only; agent prepares nothing beyond what that person directs |
| Professional advice | what the law requires here, whether we may, whether to notify, privilege, essential-notice eligibility | Named qualified owner (internal or external) |
| Authorised signature | sign, file, accept terms, waive, settle, give legal notice, disclose, represent | Authorised human signatory per entity and document class |

## Roles
| Logical role | Accountability and limits |
|---|---|
| Human legal owner | Accountable for the function, registers, escalation and choice of advisers; may be the founder. Cannot waive law or approve their own conflicted matter. |
| Qualified owner or adviser | Qualified for the configured jurisdiction and matter type; gives advice, decides reporting, disclosure and essential-notice eligibility, releases legal holds. May be external. Not an agent. |
| Authorised signatory | Named human per entity and document class with limits; signs or files through the native process after verifying the frozen version. Cannot sign what they alone prepared where segregation is configured. |
| Legal Lead (agent) | Orchestrates registers, deadline sweeps, intake triage, routing and decision packs; keeps the queue honest. Not an adviser, signatory or sole verifier. |
| Legal specialist (pooled agent) | Research, drafting from approved templates, clause comparison, register entry, board pack assembly. Read and draft only. |
| Devil's Advocate (shared) | Challenges consequential positions, novel jurisdictions, management-pressure cases and publication decisions; samples routine work; protected direct route to the legal owner. |
| Verifier (shared) | Independently checks citations against the cited source, register entries against signed documents, and frozen hashes; cannot edit what it verifies. |
| Company secretary (human or external) | Statutory registers, resolutions, minutes and filings where configured; may be the qualified owner. |

Small business: founder as legal owner and signatory, an external adviser on call for consequential matters, one Legal Lead agent on event and weekly triggers, shared DA and verifier. Larger: in-house counsel as qualified owner, company secretary, entity-level signatories, a privacy owner, panel counsel. Scale by matter volume, entities and regulatory exposure, not by agent count.

## Risk, authority and modes
Local labels map to common classes: LC0 INTERNAL_LOW (register hygiene, internal research notes); LC1 ROUTINE_BOUNDED (internal deadline reminders, register entries from signed documents, comparison of a standard inbound NDA against approved positions); LC2 NEW_OR_CHANGED (new template, new clause position, research in a new jurisdiction); LC3 CONSEQUENTIAL (anything external or binding, negotiation positions sent out, notices, filings, disclosures, licence publication, privilege decisions, legal hold release, employment-law matters, regulatory submissions); LC4 PROHIBITED (agent signature, filing, acceptance, waiver, settlement, representation, advice presented as fact, fabricated citation, deletion under hold, concealment). Recalculate on receipt; an internal register update that triggers an automated notice is LC3.

Modes: DISABLED/SHADOW at install. LC0 and LC1 administration may become CONTROLLED_AUTONOMOUS after route qualification. LC2 is SUPERVISED with qualified review before adoption. LC3 is HUMAN_EXECUTED by the authorised human with agent preparation. LC4 never. CONTROLLED_LIGHTWEIGHT (common §2.2) is not used for any external legal communication, acceptance of terms or publication.

## Registers (in existing systems)
One table or list per register is enough; a spreadsheet, the board or an existing contract system will do. Fields are in CONTROL_AND_INTERFACES.md.
- Obligations: every dated duty from contracts, law, regulators, filings, licences and court or insurer deadlines, with notice window, owner, backup and evidence of discharge.
- Contracts: executed agreements and live drafts, parties, entity, version and hash, signatory, term, renewal mechanics, governing law, key clauses, linked obligations.
- Licences and IP: inbound licences and vendor terms (with automated-use check), outbound licences, ownership reviews, trade marks and names, open-source dependencies.
- Regulatory and policy: applicable regimes per entity and jurisdiction as determined by the qualified owner, authoritative source, as-of, review date; internal policies with owner and version.
- Matters: disputes, claims, notified incidents, regulatory enquiries, insurance notifications, legal holds, external counsel, privilege group, conflicts check.

## Work engine
GOALS: for example, fictional "no missed contractual notice deadline this year, baseline two misses last year". LOOPS: the cadence below with owner, last success, next due, bounded attempts and escalation. GRAPHS: matters and contract work on the existing board, with dependencies on qualified review and signature.

| Trigger | Loop and acceptance |
|---|---|
| Event: new contract, inbound terms, notice received, incident, claim, hold request, regulatory change alert | Intake, classify, register, route; acknowledgement within configured time |
| Daily (business days, if scheduler qualified) | Deadline sweep across obligations inside alert windows; unacknowledged alerts escalate. Silent when clean |
| Weekly | Queue review: matters awaiting qualified review or signature, stale research, overdue owner actions; one short owner note |
| Monthly | Register reconciliation against document store and signed copies; vendor terms re-check for automated routes; regulatory source freshness |
| Quarterly | Policy register review, legal hold review, external spend, recovery drill, adviser and signatory list confirmation |

No scheduler means the loop is NOT AUTOMATED and runs when a human starts it. Never claim deadline coverage that the actual trigger and human backup can't deliver.

## Weekly self-improvement retro

Hold one every week under the shared core rule `core/WEEKLY_RETRO.md` ([read it](../../core/WEEKLY_RETRO.md); SHA-256 `6e4a602a5398779dbfa09d389837df626365acc59cf2ea53ccea2c6537b918c4`), with the recipe [`weekly-retro`](../../recipes/weekly-retro/RECIPE.md).

- **Failure signals:** notice or renewal dates caught late; matters waiting for qualified review; stale research relied on; clauses the qualified owner corrected; registers that disagree with the signed copies.
- **Metric:** deadlines due that week that were missed, or whose alert was not acknowledged in the time the business set, out of all deadlines due that week. If that time is not set, write NO DATA.

## Balanced scorecard (baseline before target; source, denominator, as-of)
| Measure | Definition and guardrail |
|---|---|
| Missed obligations | Obligations passed without discharge or recorded decision / obligations due in period; any miss is reviewed |
| Early warning | Median days between first alert and deadline for discharged obligations; alerts acknowledged on time |
| Contract turnaround | Intake to signature-ready, split by waiting for counterparty, qualified review and internal decision; never measured without the quality guardrail |
| Quality guardrail | Post-signature issues traced to review, qualified reviewer rework rate, citation errors found by verifier |
| Issue recurrence | Repeat issues of the same root cause / material issues; converted into a register check or template change |
| Risk mitigated | Material risks with an owner decision and evidence of the control actually applied; not risks merely listed |
| External spend | Adviser cost per matter type against budget, with outcome; never cut by skipping required qualified review |
| Human interruption | Owner and adviser minutes per week on Legal items, separated from waiting time |

Never reward speed by skipping review, closure without discharge evidence, or fewer escalations. Promote autonomy only with quality, risk, cost and interruption evidence and an owner decision.
