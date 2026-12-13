# Ecosystem architecture

This document sets ecosystem boundaries and cross-product direction. The detailed operating contract is the common architecture; do not duplicate it here.

| Owner | Responsibility | Interface |
|---|---|---|
| Playbooks | Each function's rules, roles, bootstrap, procedures and templates; self-contained | Versioned packages pinning one core; declared interfaces with other functions |
| Recipes | Procedures shared across functions or tools | Recipe ids declared by the playbooks that use them; policy pins, capabilities and acceptance evidence |
| Packaging | Selective adoption | `packages.json` registry; one bundle per chosen set of packages, with integrity checks and a role-based load map |
| Business Connect (software) | Agent identity, structured messages, outbox, inbox and agent directory | Versioned message schema with validator; identity, acknowledgements, audit and reconciliation |
| Mission Control (software) | Source-backed dashboard: decisions, function KPIs, agents, work in progress and stalled work | Read-only projections from authoritative sources; separately authorised future actions |
| Adopting business | Mission, strategy, authority, policies, operational records | Private profile, tighter overlays and verified capabilities |

Playbooks, recipes, the common architecture and packaging live in this repository. Business Connect and Mission Control are separate software repositories.

MCP primarily connects agents to tools; A2A may support agent-to-agent interaction. Neither grants authority. Native APIs, webhooks, chat, task boards, documents and human handoffs remain valid. Distinguish delivery, acknowledgement, acceptance, execution authority and completion. Use scoped stable identities, bounded retries, deduplication, tenant isolation and verified wake modes.

Keep one authoritative system per record type. Share references, not copied private data. Mission Control does not replace CRM, ledger or task store. Business Connect is not mandatory where native controls qualify. Each package and each software product can be adopted on its own.

## Detailed contracts

The consolidated architecture, common operating contract and decision register hold the candidate v0.2 contracts. See also setup, collaboration, IMS and recipes, writing, software brief and packaging. Preserve existing release pins until reviewed migration.

Align quality, information security and AI governance with applicable ISO 9001, ISO/IEC 27001 and ISO/IEC 42001 requirements; verify editions and scope with qualified owners. No compliance or certification claim.

Functions: Coding and GTM are released; Executive management, Operations, Finance, Customer experience, Quality management, Project management, IT and cybersecurity, People and culture, and Legal and compliance are candidates. Planned: Product and innovation; optional Manufacturing, external Project Delivery, Hardware and systems engineering. A function is not necessarily a department or an agent. Preserve independent holds, financial exposure, authority and segregation when combining roles.

Cross-product contract changes need a named owner, version, compatibility assessment, negative tests, migration and rollback. Independent review and human maintainer approval precede protected governance changes. Releases follow the [release rule](../../GOVERNANCE.md#release-rule).
