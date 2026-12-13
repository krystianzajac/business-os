# IT and cybersecurity templates

These templates execute the routes in `../ROUTES.md`. They implement the playbook's identity, isolation, containment and recovery controls; they never grant authority. A filled-in template is a record, not a permission. Filled-in copies belong in the business's own private workspace (incident record, board, inventory), never inside the installed package: editing installed files breaks the manifest and turns content into a supply-chain path (packaging notes, trust boundary; not yet published in this repository).

## Task to template

Find the request, open that one template, and start. "Needs first" lists what the template expects; if any of it is missing, follow the template's "If prerequisites are missing" step (draft with labelled assumptions and list each gap as a next action with an owner) rather than waiting or producing the prerequisites unasked. Drafting never grants, changes or removes access. The route and role column is a suggestion; confirm it in `../ROUTES.md`.

| If the task is | Use | Needs first | Likely route and accountable role |
|---|---|---|---|
| What devices, cloud services, SaaS tools and agents do we have, and who owns them? | [Asset and SaaS register](ASSET_AND_SAAS_REGISTER.md) | Read-only exports from device management, identity provider, cloud, code host and finance | IT01; security owner |
| Someone is joining, changing role or leaving; set up or remove their access | [Joiner, mover, leaver access checklist](JOINER_MOVER_LEAVER_CHECKLIST.md) | Authenticated People event (or agent request with credential owner approval), role baseline | IT02 (agents via IT03); security owner, provisioner executes |
| Give a new agent its own login or key, or change one | [Agent credential issuance record](AGENT_CREDENTIAL_ISSUANCE_RECORD.md) | Functional Lead request, issuance policy, credential owner | IT03 with IT04; credential owner approves |
| Check who has access to what, and remove what nobody approved | [Quarterly access review](QUARTERLY_ACCESS_REVIEW.md) | Permission exports, approved baselines, issuer audit log | IT02, IT03, IT10; security owner signs off |
| Something looks like a security incident; what do we do now? | [Security incident runbook](SECURITY_INCIDENT_RUNBOOK.md) | The signal, contacts and cover hours, allowlist state (do not wait for these to start) | IT07; incident commander |
| Prove we can get a system back from backup | [Backup and restore test record](BACKUP_RESTORE_TEST_RECORD.md) | Owner-set recovery objectives, drill approval, isolated restore target | IT08; system owner |
| Is this supplier or AI tool safe for our data? | [Supplier and model-provider security questionnaire](SUPPLIER_MODEL_PROVIDER_QUESTIONNAIRE.md) | Purpose and data list, data classification, supplier documents | IT09; security owner decides, Legal reviews terms |
| Are we ready for Cyber Essentials? | [Cyber Essentials readiness checklist (UK)](CYBER_ESSENTIALS_READINESS.md) | Current official requirements, scope decision, asset register | IT05; security owner, named human signatory |
| Rehearse how we would handle an incident or restore | [Tabletop exercise script](TABLETOP_EXERCISE_SCRIPT.md) | Incident runbook, restore record, contact list, a facilitator who did not write the runbook | IT07, IT08; security owner |
| What are our standards for laptops, networks, phones and office IT, and are we meeting them? | [Office and endpoint baseline](OFFICE_AND_ENDPOINT_BASELINE.md) | Asset register, read-only console access, owner's standards | IT05; security owner |
| Can we use this tool? Is this tool still worth paying for? How do we switch it off? | [Tool lifecycle record](TOOL_LIFECYCLE_RECORD.md) | The need, supplier terms, seat usage | IT09 with IT11; tool owner, security owner, Finance |
| Someone needs IT help, or staff need security or tools training | [Service desk and awareness programme](SERVICE_DESK_AND_AWARENESS.md) | One chosen intake, cover hours, training record | IT11; IT Lead, security owner approves the plan |
| Plan a penetration test, or handle a weakness an outsider reported | [Security test and vulnerability disclosure](SECURITY_TEST_AND_DISCLOSURE.md) | Question to answer, exact targets, signed scope, third-party permission | IT05; security owner authorises |
| Is this important system in good order? What should IT change next year? | [System assurance review and IT plan](SYSTEM_ASSURANCE_AND_IT_PLAN.md) | Register tiers, evidence owners, budget timetable | IT12; security owner, evidence owners answer |

## How to use a template

Every template has the same eight sections: purpose; when to use (and when not); inputs and evidence; the template; how an agent runs it (what it may and may not do alone, and who decides); quality checklist; worked example; common mistakes. Fill from authoritative systems: the identity provider, credential issuer audit log, code host, cloud console, device management, backup console, contract record. Record source and as-of time for every fact. Read permissions and protection settings back from the provider at the time of the review, never from memory, a previous report or an agent's summary (ADR-034). Mark assumptions and gaps in exact words. Each quality checklist has two parts. **Draft quality** is what a first draft must pass. **Adoption gates** (approvals, independent verification, read-backs and denials observed in the provider, restores and exercises actually run, external actions, sign-offs) stay open until the output is adopted; nothing is used, issued or relied on while a gate is open, and self-review never closes one. A field marked Unknown, with how and from whom the answer will be obtained, passes draft quality; an invented value never does, and an Unknown access, credential, backup or control state counts as the unsafe one. Every output ends with "Open decisions and next actions": each missing prerequisite, pending approval and open question, with an owner, what it unblocks and a status (OPEN, PENDING approval, DONE). A draft is finished when draft quality passes, not when every field has text.

Three rules apply to every template and are not repeated as permissions anywhere else:

- No agent expands a permission, sets or changes credential issuance policy, or decides incident disclosure. Those are reserved human decisions (`../CORE_RULES.md` rule 7).
- No template contains a secret value. Refer to credentials by identity reference, issuer and fingerprint or key ID only.
- No template authorises a security test. Testing needs an exact written scope (IT05, CORE_RULES rule 10).

## Index

| Template | Route | Output | Depends on |
|---|---|---|---|
| [Asset and SaaS register](ASSET_AND_SAAS_REGISTER.md) | IT01 (feeds IT06, IT09, IT10) | One reconciled view of devices, cloud, SaaS, model providers and agent runtimes with owners | Device management, cloud and SaaS admin consoles, finance subscriptions, code host |
| [Joiner, mover, leaver access checklist](JOINER_MOVER_LEAVER_CHECKLIST.md) | IT02 (agents via IT03) | Access granted, changed or removed per event, verified by read-back or denial | Authenticated People event or agent onboarding or retirement request, role access baseline |
| [Agent credential issuance record](AGENT_CREDENTIAL_ISSUANCE_RECORD.md) | IT03 (with IT04) | One record per agent runtime identity: approval, profile proven, negative tests, revocation tested | `recipes/onboard-agent-identity/`, CREDENTIAL_ISOLATION CI-01 to CI-10 |
| [Quarterly access review](QUARTERLY_ACCESS_REVIEW.md) | IT02, IT03 (and IT10) | Read-back of actual permissions against approved baseline; drift and removals | Identity provider, issuer audit log, code host, SaaS admin exports |
| [Security incident runbook](SECURITY_INCIDENT_RUNBOOK.md) | IT07 | Severity, containment within the allowlist, evidence, exact containment state, closure | Incident record, out-of-band channel, allowlist, XFI-02 interfaces |
| [Backup and restore test record](BACKUP_RESTORE_TEST_RECORD.md) | IT08 | Proven restore with integrity checks and authority not restored | Backup console, recovery objectives, revocation list |
| [Supplier and model-provider security questionnaire](SUPPLIER_MODEL_PROVIDER_QUESTIONNAIRE.md) | IT09 | Evidence-based recommendation for the security owner and Legal | Contract and terms, supplier evidence, data classification |
| [Cyber Essentials readiness checklist (UK)](CYBER_ESSENTIALS_READINESS.md) | IT05 | Gap list against the five control themes, owners and dates | Asset register, configuration baselines, patch records |
| [Tabletop exercise script](TABLETOP_EXERCISE_SCRIPT.md) | IT07, IT08 | Rehearsed decisions, gaps and lessons, including a prompt-injection scenario | Incident runbook, restore record, contact list |
| [Office and endpoint baseline](OFFICE_AND_ENDPOINT_BASELINE.md) | IT05 | Approved standards with their real state, refresh plan, network and number registers | Asset register, device management, network consoles |
| [Tool lifecycle record](TOOL_LIFECYCLE_RECORD.md) | IT09, IT11 | One record per tool from request to retirement | Supplier questionnaire, admin consoles, finance subscriptions |
| [Service desk and awareness programme](SERVICE_DESK_AND_AWARENESS.md) | IT11 | Answered requests, fixed causes, a quarterly topic people can act on | Identity provider, training record, incident themes |
| [Security test and vulnerability disclosure](SECURITY_TEST_AND_DISCLOSURE.md) | IT05 | Signed test scope, retested findings, a working disclosure route | Asset register, third-party permissions |
| [System assurance review and IT plan](SYSTEM_ASSURANCE_AND_IT_PLAN.md) | IT12 | Evidence and gaps per system; costed one-year plan | Asset register, Legal, Engineering, Quality and Finance answers |

Suggested order for a new business: asset and SaaS register, agent credential issuance record (for agents already running), joiner, mover, leaver checklist, backup and restore test, incident runbook, quarterly access review, supplier questionnaire, Cyber Essentials readiness, then the first tabletop. After that: service desk, office and endpoint baseline, tool lifecycle, system assurance, then the first security test.

## The worked example company (fictional)

All worked examples use one fictional business so the templates connect: **Fernhill Software Ltd**, the UK trades scheduling software company from the GTM and Finance templates. 14 staff, about 900 paying customers. Every person is named by role, never by name.

- **Humans.** CEO and founder (incident commander, People events owner); CTO (security owner); finance and operations manager (incident deputy); head of growth; CX lead; four engineers; a contracted IT support partner (credential owner: holds issuer custody and provisions agent identities, never requests them); an external accountant.
- **Systems.** One cloud office suite as identity provider with single sign-on and enforced multi-factor authentication; one code host organisation with 11 repositories; one cloud hosting account with production and staging; a managed production database with point-in-time recovery plus a nightly export to a separate backup account; device management on 14 company laptops; CRM, support desk, accounting and payment provider.
- **Agent runtimes (seven).** IT Lead, IT pooled specialist and a shared independent reviewer (DA plus verifier) on agent host 1; Coding lead and Coding implementer on agent host 1; Finance Lead and GTM content agent on a hosted runtime. Agent host 1 gives each runtime its own OS user and scoped secret store (P1). The hosted runtime shares an OS account but each agent has its own platform identity and writes only through protected CI or drafts (P0: transport isolated, host not isolated). The containment executor identity exists in SHADOW only.
- **Model providers.** Model provider A (business plan, approved for internal and confidential data) and model provider B (under assessment for support summaries).
- **Recovery objectives** (security owner decisions): production database recovery within 4 hours, data loss no more than 15 minutes.

Fernhill, its people, systems, providers and every figure are invented for illustration.
