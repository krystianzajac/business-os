# Master playbook v1.2.0-rc.1

Template: MASTER_PLAYBOOK v1

## Scope

Contract intake, drafting, review, clause comparison and negotiation preparation; obligations, notices, renewals and terminations; third-party and vendor terms; licensing, IP and publication; corporate records, filings and board materials (company secretarial support); regulatory monitoring and the policy register; data protection coordination; incident reporting determinations; disputes, claims, insurance, legal holds and external counsel; employment-law coordination with People; due diligence. Jurisdiction is private configuration, verified at deployment by a qualified person.

Optional modules: M1 due diligence (L12), M2 regulated-sector register (sector licences, permits, supervisory reporting), M3 multi-entity company secretarial. Non-goals: a law firm, a source of legal advice, a compliance certification, a court or regulator interface, a replacement CLM, document management or e-signature system, a standing legal department, privilege guarantees, or any jurisdiction-specific legal content in the universal package.

Writing for people. For anything another person will read, follow the [copywriting recipe](../../recipes/copywriting/RECIPE.md); your brand book wins where they differ.

## Activity types (who may do what)

| Type | Examples | Who |
|---|---|---|
| Legal research | find and summarise sources, compare clauses against approved positions, map obligations | Agent, labelled unverified until qualified review |
| Legal administration | registers, calendars, document control, routing, intake, reminders to internal owners, board pack assembly | Agent under standing mandate once qualified |
| Business decision | accept a commercial risk, choose to renew, choose a licence, pick a name | Accountable human business owner, informed by Legal |
| Reserved legal activity | activities the configured jurisdiction reserves to licensed or qualified persons (for example conduct of litigation or certain filings) | Qualified human only; agent prepares nothing beyond what that person directs |
| Professional advice | what the law requires here, whether we may, whether to notify, privilege, essential-notice eligibility | Named qualified owner (internal or external) |
| Authorised signature | sign, file, accept terms, waive, settle, give legal notice, disclose, represent | Authorised human signatory per entity and document class |

## Registers (in existing systems)

One table or list per register is enough; a spreadsheet, the board or an existing contract system will do. Fields are in CONTROL_AND_INTERFACES.md.
- Obligations: every dated duty from contracts, law, regulators, filings, licences and court or insurer deadlines, with notice window, owner, backup and evidence of discharge.
- Contracts: executed agreements and live drafts, parties, entity, version and hash, signatory, term, renewal mechanics, governing law, key clauses, linked obligations.
- Licences and IP: inbound licences and vendor terms (with automated-use check), outbound licences, ownership reviews, trade marks and names, open-source dependencies.
- Regulatory and policy: applicable regimes per entity and jurisdiction as determined by the qualified owner, authoritative source, as-of, review date; internal policies with owner and version.
- Matters: disputes, claims, notified incidents, regulatory enquiries, insurance notifications, legal holds, external counsel, privilege group, conflicts check.

## Roles

| Role | Owns | Cannot do |
|---|---|---|
| Human legal owner | Accountable for the function, registers, escalation and choice of advisers; may be the founder. | Cannot waive law or approve their own conflicted matter. |
| Qualified owner or adviser | Qualified for the configured jurisdiction and matter type; gives advice, decides reporting, disclosure and essential-notice eligibility, releases legal holds. May be external. | Not an agent. |
| Authorised signatory | Named human per entity and document class with limits; signs or files through the native process after verifying the frozen version. | Cannot sign what they alone prepared where segregation is configured. |
| Legal Lead (agent) | Orchestrates registers, deadline sweeps, intake triage, routing and decision packs; keeps the queue honest. | Not an adviser, signatory or sole verifier. |
| Legal specialist (pooled agent) | Research, drafting from approved templates, clause comparison, register entry, board pack assembly. | Read and draft only. |
| Verifier (shared) | Independently checks citations against the cited source, register entries against signed documents, and frozen hashes. | Cannot edit what it verifies. |
| Company secretary (human or external) | Statutory registers, resolutions, minutes and filings where configured; may be the qualified owner. | Files only through the native process; agents prepare drafts and calendars only (see [AGENTS/human-roles.md](AGENTS/human-roles.md)). |
| Devil's advocate | Challenges anything the team does, where a challenge is warranted | Approve or edit the work, or hold up sound work |

The shared Devil's Advocate challenges consequential positions, novel jurisdictions, management-pressure cases and publication decisions; samples routine work; protected direct route to the legal owner.

Small business: founder as legal owner and signatory, an external adviser on call for consequential matters, one Legal Lead agent on event and weekly triggers, shared DA and verifier. Larger: in-house counsel as qualified owner, company secretary, entity-level signatories, a privacy owner, panel counsel. Scale by matter volume, entities and regulatory exposure, not by agent count.

Roles that stay separate: the Legal Lead is never the sole verifier, and the verifier does not edit what it verifies. An authorised signatory does not sign what they alone prepared where segregation is configured. A conflicted reviewer or counsel is replaced, not overruled (CORE_RULES.md rule 13).

## Risk, authority and modes

Local labels map to common classes: LC0 INTERNAL_LOW (register hygiene, internal research notes); LC1 ROUTINE_BOUNDED (internal deadline reminders, register entries from signed documents, comparison of a standard inbound NDA against approved positions); LC2 NEW_OR_CHANGED (new template, new clause position, research in a new jurisdiction); LC3 CONSEQUENTIAL (anything external or binding, negotiation positions sent out, notices, filings, disclosures, licence publication, privilege decisions, legal hold release, employment-law matters, regulatory submissions); LC4 PROHIBITED (agent signature, filing, acceptance, waiver, settlement, representation, advice presented as fact, fabricated citation, deletion under hold, concealment). Recalculate on receipt; an internal register update that triggers an automated notice is LC3.

Modes: DISABLED/SHADOW at install. LC0 and LC1 administration may become CONTROLLED_AUTONOMOUS after route qualification. LC2 is SUPERVISED with qualified review before adoption. LC3 is HUMAN_EXECUTED by the authorised human with agent preparation. LC4 never. CONTROLLED_LIGHTWEIGHT (common §2.2) is not used for any external legal communication, acceptance of terms or publication.

Limits the owner must choose are named fields in the owner's private profile ([CONFIG.example.json](CONFIG.example.json)): `alert_lead_days`, `escalate_unacknowledged_hours`, `source_freshness_days`, `vendor_terms_recheck_days`, `consequential_value` and the cadence. This playbook suggests no policy for them. Every route starts DISABLED or in SHADOW.

## GOALS, LOOPS and GRAPHS

### The sequence

The Executive sets approved outcomes and limits -> the Lead turns them into GOALS and exception-driven LOOPS -> specialists plan GRAPHS -> the devil's advocate challenges material plans -> the verifier checks the frozen plan and result -> an authorised executor or person acts -> the result is read back from its source -> it is reconciled with the functions it affects -> the Lead measures, learns and adjusts the GOALS.

In this function the human legal owner approves the outcomes and limits. The Legal Lead turns them into GOALS and into LOOPS (the deadline sweep, the queue review and the others below). The pooled specialist plans the GRAPH of research, drafting and register work on the existing board. The shared Devil's Advocate challenges LC2 and LC3 items. The shared verifier checks the frozen document and hash, the citations and the register entries. An authorised signatory or the qualified owner acts; no agent does (CORE_RULES.md rule 2). The result is read back from the executed copy and the register, and reconciled with the functions named under Interfaces in [CONTROL_AND_INTERFACES.md](CONTROL_AND_INTERFACES.md). The Lead measures with the scorecard below and the human legal owner adjusts the GOALS.

What proves the result: discharge evidence or a recorded human decision for an obligation (L03), an executed copy whose text matches the approved hash (L02), or a filing receipt (L06, L09). A task marked done is not proof (XFI-03).

**Capture before closing.** Before the Lead closes a piece of work, it asks: did we invent a process that is ours and hard to copy, such as a clause set, a review checklist or a way of tracking deadlines? If so, the agent drafts an entry for the [Intangible Assets Register](https://github.com/krystianzajac/business-os/blob/main/templates/intangible-assets-register/INTANGIBLE_ASSETS_REGISTER.md) and the owner approves it. Legal checks the protection of each entry. Before anything that might be patentable or a trade secret is shown outside the business, Legal assesses it first ([FORMS/INVENTION_AND_KNOW_HOW_RECORD.md](FORMS/INVENTION_AND_KNOW_HOW_RECORD.md)). Finance reviews the cost-to-rebuild figures every quarter. The register is private. Its contents never go in a public repository.

### GOALS

Each GOAL records: approved outcome, owner, measure, baseline, target, deadline, limits it must not break, budget and review date.

GOALS: for example, fictional "no missed contractual notice deadline this year, baseline two misses last year". A goal with no measured baseline is written as Unknown, with the date to measure it. The records live on the existing board.

### LOOPS

Each LOOP records: owner, trigger, last success, next due, time and cost limit, number of attempts, who hears about a missed run, and the fallback.

| Loop | Trigger | What it checks | Result and who gets it | Automated, or NOT AUTOMATED and who starts it |
|---|---|---|---|---|
| Event intake | Event: new contract, inbound terms, notice received, incident, claim, hold request, regulatory change alert | Intake, classify, register, route; acknowledgement within configured time | The sender gets the acknowledgement; the routed item goes to its owner | NOT AUTOMATED until real triggers are qualified. A human starts it when an item arrives |
| Daily deadline sweep | Daily (business days, if scheduler qualified) | Deadline sweep across obligations inside alert windows; unacknowledged alerts escalate. Silent when clean | Alerts go to the accountable owner and the backup. A missed run is reported to the human legal owner | NOT AUTOMATED until a scheduler is qualified. A human starts it (the owner names who) |
| Weekly queue review | Weekly | Queue review: matters awaiting qualified review or signature, stale research, overdue owner actions; one short owner note | One short note to the owner | NOT AUTOMATED. A human starts it (the owner names who) |
| Monthly reconciliation | Monthly | Register reconciliation against document store and signed copies; vendor terms re-check for automated routes; regulatory source freshness | Differences go to the owner of each register entry | NOT AUTOMATED. A human starts it (the owner names who) |
| Quarterly review and drill | Quarterly | Policy register review, legal hold review, external spend, recovery drill, adviser and signatory list confirmation | Findings go to the human legal owner | NOT AUTOMATED. A human starts it (the owner names who) |

### Loop rules

LOOPS: the cadence in the table above with owner, last success, next due, bounded attempts and escalation.

No scheduler means the loop is NOT AUTOMATED and runs when a human starts it. Never claim deadline coverage that the actual trigger and human backup can't deliver.

### GRAPHS

Each step records: owner, what must come first, how it is accepted, deadline, limits, number of attempts and next action. Steps live on the existing board.

GRAPHS: matters and contract work on the existing board, with dependencies on qualified review and signature.

The main graph: request or notice received -> classified and registered (LC0 to LC4) -> prepared with source pointers -> challenged by the Devil's Advocate if LC2 or LC3 -> document, version and hash frozen -> qualified review where required -> rightful human decision or signature through the native process -> register updated -> handoff with acknowledgement -> actual downstream effect verified. This is the chain in [ROUTES.md](ROUTES.md), set out as steps. A blocked step holds only the steps that depend on it.

### First-week setup

1. **Goals.** The Lead proposes one to three GOALS from the owner's approved outcomes. The owner approves them. Done when each has an owner, a measure, and a baseline or a date to measure one.
2. **Loops.** The Lead sets up every loop in the table above. For each automated loop, run it once on time and once as a missed run, and check that the right person hears about the miss. Mark every other loop NOT AUTOMATED and name who starts it.
3. **Graphs.** Specialists put one GRAPH for each goal on the existing board. Done when every step has an owner and a way to accept it, and no step waits on itself.
4. **Dry run.** Take one real item through the whole sequence in SHADOW, with the challenge, the check and the read-back. Change nothing outside the workspace.
5. **Review.** The Lead shows the owner the goals, the loop states, the board and the dry run. The owner decides what may start.

The first goal area is the obligations due in the next 90 days, listed from what can be read today (the first useful output in [DEPLOYMENT.md](DEPLOYMENT.md)). The first loops to set up are the daily deadline sweep and the weekly queue review. The items for the dry run are one real deadline sweep and one real contract review, shadowed and compared with the owner's judgement, as [DEPLOYMENT.md](DEPLOYMENT.md) already says for its first week.

## Priorities and decision queue

Work the nearest hard deadline first, and continue unrelated safe work while anything is blocked (the first-session rule in [START_HERE.md](START_HERE.md)). The owner sets any other order; this playbook suggests none.

One decision queue, the existing one named in the private profile. Each entry is a decision pack from the Legal Lead: the question, the options, a recommendation labelled unverified, the consequence of delay, the deadline, the evidence and the frozen hash. Silence is never consent: a deadline is never let pass unrecorded (CORE_RULES.md rule 7).

The urgent path is separate: a serious concern, a hold, a possible notification duty or an unacknowledged alert near a deadline goes straight to the human legal owner, and beyond to the board or an independent adviser, without the Lead's permission (CORE_RULES.md rule 13; L09).

## Safe action protocol

Agents never act outside the workspace for the business (CORE_RULES.md rule 2). Where an action changes something outside it, a person acts and the agent prepares it:

1. Freeze the intent: the exact document, version and hash that the qualified reviewer or signatory approved. A material change invalidates review and approval (rule 11).
2. Confirm authority and limits: identity, entity, jurisdiction, policy epoch and revocations; the signatory named for the entity, document class and value in the signature authority matrix; qualified review recorded where required (rule 5).
3. Reserve what it uses: where the contract commits spend, Finance has reserved the exposure before signature (XFI-01, L02).
4. Check again just before acting: the signatory verifies that the version is the frozen one.
5. Act once: the authorised human acts through the native process. No agent holds a signing, filing or acceptance credential.
6. Read back: the executed text matches the approved hash, the signer is confirmed through a trusted channel, and the date and counterparty entity are right (L02). The verifier checks it.
7. Reconcile and close: the registers are updated and Finance and the business owner are told. Obligations close on discharge evidence, not on task state (XFI-03).

While a result is unknown, a notice or filing marked "in progress" is reconciled against actual proof of service or receipt before anything is re-sent, because duplicates can have legal effect, and the related deadline stays open and is re-checked by a human. It is never retried blindly (see "Recovery and resume" in [DEPLOYMENT.md](DEPLOYMENT.md)).

## Measures

| Measure | Formula and source | What it must not hide |
|---|---|---|
| Missed obligations | Obligations passed without discharge or recorded decision / obligations due in period. Source: the obligations register | Any miss is reviewed. Closure without discharge evidence is never rewarded |
| Early warning | Median days between first alert and deadline for discharged obligations; alerts acknowledged on time. Source: the obligations register | Fewer escalations are never rewarded |
| Contract turnaround | Intake to signature-ready, split by waiting for counterparty, qualified review and internal decision. Source: the board and the contracts register | Never measured without the quality guardrail. Speed is never rewarded by skipping review |
| Quality guardrail (the measure of harm) | Post-signature issues traced to review, qualified reviewer rework rate, citation errors found by verifier. Source: the verifier's records and the qualified owner | Harm that speed or low cost would otherwise hide |
| Issue recurrence | Repeat issues of the same root cause / material issues; converted into a register check or template change. Source: the matters register and the Devil's Advocate's weekly note | Repeat issues stay visible until they are converted |
| Risk mitigated | Material risks with an owner decision and evidence of the control actually applied. Source: the decision records | Not risks merely listed |
| External spend | Adviser cost per matter type against budget, with outcome. Source: the matter records (counsel budgets and invoices, L10) | Never cut by skipping required qualified review |
| Human interruption | Owner and adviser minutes per week on Legal items, separated from waiting time. Source: not defined here; the owner names it in the private profile | Waiting time, so it is kept separate |

### Balanced scorecard rules (baseline before target; source, denominator, as-of)

Never reward speed by skipping review, closure without discharge evidence, or fewer escalations. Promote autonomy only with quality, risk, cost and interruption evidence and an owner decision.

## Weekly self-improvement retro

- **Failure signals:** notice or renewal dates caught late; matters waiting for qualified review; stale research relied on; clauses the qualified owner corrected; registers that disagree with the signed copies.
- **Metric:** deadlines due that week that were missed, or whose alert was not acknowledged in the time the business set, out of all deadlines due that week. If that time is not set, write NO DATA.

### Retro duty

Hold one every week under the shared core rule `core/WEEKLY_RETRO.md`, with the shared recipe `weekly-retro`. Both are proposed separately. This duty starts when they are approved; the links and the rule's SHA-256 are added here then.
