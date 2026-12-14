# Asset and SaaS register

Executes route IT01 (asset, software and SaaS inventory). Feeds IT05 baselines and [CYBER_ESSENTIALS_READINESS.md](CYBER_ESSENTIALS_READINESS.md), IT06 runtime monitoring, IT09 supplier review ([SUPPLIER_MODEL_PROVIDER_QUESTIONNAIRE.md](SUPPLIER_MODEL_PROVIDER_QUESTIONNAIRE.md)), IT10 classification, the standards in [OFFICE_AND_ENDPOINT_BASELINE.md](OFFICE_AND_ENDPOINT_BASELINE.md), the systems in [SYSTEM_ASSURANCE_AND_IT_PLAN.md](SYSTEM_ASSURANCE_AND_IT_PLAN.md) and the scope of [QUARTERLY_ACCESS_REVIEW.md](QUARTERLY_ACCESS_REVIEW.md).

## Purpose

You cannot protect, patch, back up, review or contain what you do not know you run. The register is one reconciled view of the business's devices, cloud accounts, SaaS tools, model providers and agent runtimes, each with an accountable owner, the data it holds, who and what can reach it, and how it is protected and recovered.

It is a view over existing sources, not a second CMDB (CORE_RULES rule 13). If the business already has an inventory, this template is the column standard and the reconciliation routine; the existing tool stays the system of record.

Agent runtimes and model providers are first-class rows. An agent runtime is an asset with an identity, credentials, a host, a scheduler and a cost; a model provider is a supplier that receives business data. Leaving them out is the most common gap in businesses that adopt agents.

## When to use (and when not)

Use it:

- on day one, as the first IT01 sync (read-only);
- monthly, and on every trigger: procurement handoff from Ops, a new connector, a new agent runtime, a finance subscription line with no matching row, a discovery finding;
- before any access review, restore drill, readiness check or tabletop, to fix the scope.

Do not use it:

- to delete or block an unknown tool. Shadow IT becomes an exception with an owner and a decision, not a deletion;
- as evidence of protection. A "yes" in a protection column is a pointer to a read-back, not the read-back itself;
- to store secrets, licence keys or recovery codes. Reference the secret store entry only.

## Inputs and evidence

| Input | Source | Note |
|---|---|---|
| Devices | Device management console export | Include unmanaged devices that sign in to company services (identity provider sign-in log) |
| Cloud accounts and environments | Cloud console account list | One row per account and environment |
| SaaS tools | Identity provider app list, SaaS admin consoles, finance subscriptions and card statements (Finance supplies a read-only list) | Reconcile all three; each source misses tools the others catch |
| Code repositories and CI | Code host organisation settings | Protection columns read back from the provider |
| Agent runtimes | Agent directory, credential issuer audit log, host user list | One row per runtime, not per agent role name |
| Model providers | Contract record, API key inventory by reference, finance subscriptions | Include consumer accounts used for work; they are shadow IT |
| Data classification | Data steward's scheme (IT10) | Highest class the asset holds |
| Recovery objectives | Security owner decisions (IT08) | Blank means not set, which is a gap |

## Template

### 1. Register header

| Field | Entry |
|---|---|
| Entity | |
| System of record for the inventory | |
| Sync date and sources read (with as-of time) | |
| Prepared by (agent identity) | |
| Reviewed by (separate identity) | |
| Rows added, changed, unresolved since last sync | |

### 2. Register columns (one row per asset)

| Column | Heading | Rule |
|---|---|---|
| A | Asset ID | Stable; from the system of record where one exists |
| B | Type | Device, cloud account, SaaS, repository, model provider, agent runtime, network service, backup store |
| C | Name and environment | Production, staging, internal |
| D | Business owner | Named role; blank is an exception |
| E | Technical owner | Named role or contracted partner |
| F | Entity | One entity per row; no cross-entity rows |
| G | Highest data classification held | From IT10 scheme |
| H | Identity type for access | Single sign-on, local accounts, API key, service identity, agent app identity |
| I | Human accounts (count) and admins (count) | From the provider, with as-of |
| J | Agent identities with access (references) | From issuer audit log; never "the agents" |
| K | Isolation profile proven (agent runtimes only) | P0, P1, P2 or none, with test reference; exact words for partial isolation |
| L | Multi-factor authentication enforced | Read back; "unknown" until read back |
| M | Protection status | For repositories: required review, required checks, no force push, restricted workflow permissions, environment protection; read-back date |
| N | Patch or support status | Supported until date; auto-update on or off; for devices, warranty or service contract end |
| O | Backup and last successful restore | Pointer to [BACKUP_RESTORE_TEST_RECORD.md](BACKUP_RESTORE_TEST_RECORD.md) entry; "not backed up" is allowed and visible |
| P | Recovery objective | From security owner; blank is a gap |
| Q | Supplier review | Pointer to questionnaire; date; approved data classes |
| R | Automation permitted by terms | Yes, no, unknown, with terms version and date checked |
| S | Scheduler, watchdog and machine health (agent runtimes) | Real scheduler or NOT AUTOMATED; watchdog location outside the runtime; for the machine, disk and memory: owner told, floors and fall set, last reading and time, or `NOT_AUTOMATED` as a gap with owner and date (IT06) |
| T | Cost and native cap | Monthly cost; native provider cap set (yes, no) |
| U | Status | Active, exception (reason), retiring (date), retired |
| V | Sources and last verified | Which sources agree; date |
| W | Purpose and criticality tier | Why the business uses it; tier one where loss stops revenue, safety or legal duties. Reviews and restore tests run in tier order |
| X | Retention, licence and continuity terms | Pointers only: retention schedule entry; licence or dependency obligations (Legal's IP and licence register ID); provider exit and continuity answers (questionnaire section 5) |
| Y | Next review due | Set by tier; past due is an exception |
| Z | Insurance (devices) | Policy or schedule reference in Finance's insurance register, or "not insured" with who decided and when; "unknown" is a gap |

### 3. Exceptions

| Asset ID | Exception | Risk | Owner | Decision needed | Due |
|---|---|---|---|---|---|

Typical exceptions: no owner, shadow IT, unsupported software, no multi-factor authentication, shared or human account used by an agent, model provider with unknown training terms, backup never restored.

### 4. Reconciliation summary

| Check | Result |
|---|---|
| Every finance subscription line maps to a row | |
| Every insured device is on the insurer's schedule, and every device on the schedule has a row | |
| Every identity provider app maps to a row | |
| Every agent identity in the issuer log maps to exactly one runtime row | |
| Every runtime row has an identity of its own (no human or shared account) | |
| Rows with blank owner | |
| Rows whose protection or MFA column is "unknown" | |

### 5. Approved AI tools and use cases

One row per approved use of a model provider or AI tool row above. A tool is approved only for the uses listed here; a new use, or a higher data class for an existing use, goes through IT09 ([SUPPLIER_MODEL_PROVIDER_QUESTIONNAIRE.md](SUPPLIER_MODEL_PROVIDER_QUESTIONNAIRE.md)) before any non-public data reaches it. An experiment the owner has marked do may run inside an approved row, or with public or synthetic data. Output is checked against authoritative sources before anyone relies on it, and sensitive actions keep their qualified human approval.

| Asset ID | Approved use case | Data classes allowed | Tenant or admin settings required (read back, date) | Retention and training terms (questionnaire reference; accepted by named human) | Identities and permissions | Review owner; next review |
|---|---|---|---|---|---|---|

### 6. Open decisions and next actions

Missing sources, pending verification and questions that are not asset exceptions.

| # | Decision or action | Owner | What it unblocks | Status (OPEN, PENDING approval, DONE) |
|---|---|---|---|---|

## How an agent runs it

1. **Read.** Using read-only scopes, export each source with its as-of time. Never sign in with another identity to see more.
2. **Reconcile.** Match rows across sources. Record disagreements as they are; do not choose the convenient answer.
3. **Read back.** For protection, MFA and admin counts, read the current setting from the provider. If the agent's scope cannot read it, the column is "unknown", not "yes".
4. **If prerequisites are missing.** If any of these is missing (a source export, the finance subscription list, read scope for a provider's settings, the data classification scheme, recovery objectives, or a separate verifier), do not wait silently: proceed with labelled assumptions in its place, and list each missing prerequisite under "Open decisions and next actions" at the end of the output, with the action, an owner and what it unblocks. If no independent reviewer or verifier is available, record your own check notes and list independent review as a next action with an owner; self-review never closes an adoption gate. An assumption never stands in for an approval or evidence: a missing approval blocks use, not drafting. A setting or state that could not be read back is "unknown" and treated as not in place (MFA not enforced, protection off, restore not proven), never as done.
5. **Raise exceptions.** One exception per gap, with owner and a suggested decision. Shared or human credentials used by an agent are raised to the security owner the same day and handled through IT03.
6. **Verify.** A separate identity samples at least the agent runtime rows, every admin count and every "yes" in the protection columns against the provider.
7. **Publish.** Update the system of record through its normal process and post the summary to the board.

**What the agent may do alone.** Read sources within its scope, draft and update register rows, flag exceptions, propose owners and remind owners of due items.

**What the agent may not do alone.** Change any account, permission, setting or subscription; disable, delete or block a tool, including shadow IT; sign in to a service as a human or with another identity; accept or check new terms on a supplier's behalf; approve a model provider for a data class; decide risk acceptance. Permission expansion, credential issuance policy and disclosure remain reserved human decisions.

## Quality checklist

A first draft must pass every draft quality item. Adoption gates stay open until the output is adopted, and nothing is used or published while any gate is open. A field marked Unknown, with how and from whom the answer will be obtained, passes draft quality; an invented value never does.

### Draft quality (a first draft must pass these)

- [ ] Every source is listed with its as-of time; sources that disagree are shown, not resolved silently.
- [ ] Every row has a business owner or is an open exception with an owner for the decision and a due date.
- [ ] Every agent runtime is its own row with its own identity reference and its proven isolation profile in exact words, or "none proven".
- [ ] Every model provider and AI tool found in use, including consumer accounts, appears as a row.
- [ ] Every AI tool in use maps to a section 5 row with data classes, read-back tenant settings, retention and training terms, permissions and a review owner; any other use is an exception.
- [ ] Every row has a purpose, criticality tier and next review date.
- [ ] Protection, MFA and admin columns were read back from the provider on this sync, with the date, or say "unknown".
- [ ] Backup and recovery columns point to restore evidence or say "not tested".
- [ ] No secret, key or recovery code appears anywhere.
- [ ] Missing sources, pending decisions and open questions are listed under "Open decisions and next actions", each with an owner.

### Adoption gates (before the output is used or published)

- [ ] A separate identity verified the sample (at least the agent runtime rows, every admin count and every "yes" in the protection columns) against the provider, and the result is recorded.
- [ ] Reviews due on this sync ran in tier order, tier-one rows first.
- [ ] Each section 5 row's retention and training terms were accepted by the named human, with the reference recorded.

## Worked example

*Fictional example. Fernhill Software Ltd and every detail below are invented for illustration.*

**Sync 2026-11, 26 November 2026, 09:30.** Sources: device management export, identity provider app list and sign-in log (last 30 days), cloud console, code host organisation settings, issuer audit log, finance subscription list supplied by the finance and operations manager. Prepared by the IT pooled specialist; verified by the shared independent reviewer.

Extract of 62 rows. The full register holds one row for each of the seven agent runtimes (A-040 to A-046). Every row shown has its purpose recorded in the register; the extract shows tier and next review.

| ID | Type | Name | Owner | Class | Tier; next review | Access | Isolation | MFA | Protection | Restore | Terms permit automation | Status |
|---|---|---|---|---|---|---|---|---|---|---|---|---|
| A-001 | SaaS | Office suite (identity provider) | CTO | Confidential | 1; Feb 2027 | SSO, 16 humans, 2 admins | n/a | Enforced, read back 26 Nov | n/a | Not tested (mail retention only) | n/a | Active |
| A-014 | Repository | Product app (production) | CTO | Confidential | 1; Feb 2027 | 4 humans, 2 agent app identities | n/a | Enforced via SSO (A-001), read back 26 Nov | Review 1, checks on, force push off, workflow write off; read back 26 Nov | n/a | n/a | Active |
| A-015 | Repository | Marketing site | Head of growth | Public | 2; May 2027 | 2 humans, 1 agent app identity | n/a | Enforced via SSO (A-001), read back 26 Nov | Required review off; read back 26 Nov | n/a | n/a | Exception E-07 |
| A-030 | Cloud account (managed database) | Production database | CTO | Confidential | 1; Feb 2027 | 2 admins, no agent identity | n/a | Enforced, read back 26 Nov | n/a | Restore test RT-2026-Q4-01, 12 Nov 2026, passed | n/a | Active |
| A-041 | Agent runtime | Coding implementer | CTO | Confidential | 1; Feb 2027 | App identity `fh-coding-impl`, 3 repositories | "P1: host files, sessions and keychains separated by OS user; same physical host as the IT and Coding lead runtimes; no kernel separation" (AIR-007, CI-01 to CI-10 run 18 Nov; parts not recorded, so P1 is claimed but not yet fully proven) | n/a | Writes through protected CI | n/a | Yes, provider A terms checked 3 Nov | Active |
| A-046 | Agent runtime | GTM content agent | Head of growth | Internal | 2; May 2027 | App identity `fh-gtm-content`, marketing site only | "P0: transport isolated, host not isolated" | n/a | Writes only by pull request; but see E-07 | n/a | Yes, provider A terms checked 3 Nov | Active, non-consequential only |
| A-052 | Model provider | Model provider A (business plan) | CTO | Confidential approved | 1; Feb 2027 | Per-runtime API keys by reference | n/a | Admin MFA on, read back 26 Nov | n/a | n/a | Yes, terms 3 Nov | Active |
| A-053 | Model provider | Model provider B | CX lead | None approved | 2; on IT09 decision | Trial account | n/a | Unknown: not readable with the agent's scope; CX lead to read back by 3 Dec | n/a | n/a | Unknown: IT09 questionnaire to establish | Exception E-09 |
| A-060 | SaaS | Meeting transcription tool | Unknown: CEO to name (E-10) | Unknown: owner to state what recordings it holds | Unknown until owner named | Two staff on personal sign-up | n/a | Unknown: no admin console access | n/a | Not tested | Unknown | Exception E-10 |

**Approved AI tools and use cases (section 5).**

| Asset ID | Approved use case | Data classes allowed | Tenant settings (read back) | Retention and training terms | Identities and permissions | Review owner; next review |
|---|---|---|---|---|---|---|
| A-052 | Coding and drafting by named agent runtimes | Internal, confidential | No training on business data, 30-day retention; read back 26 Nov | Questionnaire SQ-2026-004; accepted by the CTO 3 Nov 2026 | Per-runtime API keys, one per runtime | CTO; Feb 2027 |

**Reconciliation summary.** Every finance subscription line maps to a row except A-060, which was found on a card statement. Every identity provider app maps to a row. Every agent identity in the issuer log maps to exactly one runtime row, each with its own identity. Rows with blank owner: 1 (A-060). Rows with MFA or protection "unknown": 2 (A-053, A-060).

**Exceptions raised.** E-07: marketing site repository has required review off, so A-046's "writes only by pull request" is not an enforced boundary; the GTM content agent is held to drafts until the CTO restores required review and the reviewer reads it back. E-09: model provider B in trial with support transcripts proposed; no data until IT09 is complete. E-10: transcription tool found on a card statement and in the sign-in log, no owner; raised to the CEO to name an owner, no blocking action taken. Due dates: E-07 by 3 Dec 2026 (CTO); E-09 before any data reaches provider B (CX lead, with the CTO through IT09); E-10 by 3 Dec 2026 (CEO). E-11: a fifteenth device reading email (see below), owner CTO, due 4 Dec 2026.

**Honest gap.** Device management shows 14 laptops but the sign-in log shows a fifteenth device (a personal tablet) reading email. MFA protects the account; whether the device is in Cyber Essentials scope is a decision for the CTO, recorded as exception E-11.

**Verification.** The shared independent reviewer sampled all seven agent runtime rows, every admin count and every "yes" in the protection columns against the providers on 26 November 2026 and found no differences (record VR-2026-11-04).

**Open decisions and next actions.**

| # | Decision or action | Owner | What it unblocks | Status |
|---|---|---|---|---|
| 1 | Read back model provider B admin MFA | CX lead | MFA column for A-053 | OPEN |
| 2 | Name an owner and data class for the transcription tool (E-10) | CEO | A-060 row; decision on keep or retire | OPEN |
| 3 | Decide whether the personal tablet is in Cyber Essentials scope (E-11) | CTO | Device scope for readiness | OPEN |

## Common mistakes

- **Leaving out agents and model providers.** They hold credentials and receive data; they are assets and suppliers.
- **One row for "the agents".** Each runtime needs its own row, identity and profile, or attribution is lost.
- **Copying protection status from last quarter.** Settings drift; read back each sync.
- **Deleting shadow IT.** It breaks someone's work and hides the reason it appeared. Find the owner first.
- **Building a second register.** Reconcile into the existing inventory; two registers disagree within a month.
- **Treating "unknown" as "fine".** Unknown is a finding.
