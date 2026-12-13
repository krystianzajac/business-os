# Quality agent role files

One file per logical role in MASTER_PLAYBOOK "Logical role contracts". Frontmatter follows the Coding playbook's agent files; `tools` lists the minimum runtime tools and is not a permission grant. Real permissions (QMS register, hold store, evidence store, stock record read access) are enforced outside the agent by scoped identities, the authority registry and the route's installation gate (`../DEPLOYMENT.md`).

| File | Role | Install when |
|---|---|---|
| [lead.md](lead.md) | Quality Lead | Always (main session) |
| [qms-steward.md](qms-steward.md) | QMS steward and quality specialist (NCR triage, risk, CAPA preparation, sampling, audit planning) | Medium or larger teams; in a small team the Lead covers it |
| [devils-advocate.md](devils-advocate.md) | Standing Devil's Advocate | Always (may be the shared independent reviewer) |
| [verifier-auditor.md](verifier-auditor.md) | Independent verifier and audit support | Always (may be the shared independent reviewer, never on its own challenge or drafts) |
| [executor.md](executor.md) | Executor (scoped QMS writer) | Only for routes past their installation gate |
| [human-roles.md](human-roles.md) | Accountable Quality human and deputy, process owner, inspector and technical specialist, runtime and data steward, other functions | Human and other-function cards, never installed as Quality agents |

**Reserved to qualified humans, in every file.** Hold issue in their own name, hold lift, narrowing of hold scope, disposition and concession, acceptance of residual risk, recall scope, verified restart, CAPA closure, document approval, audit conclusions signed by the auditor, and attestation of their own training. An agent may draft, check, chase and request any of these; it never makes them, even with an exact approval, because a human-only decision cannot be converted into an agent decision (MASTER_PLAYBOOK). A controlled executor may apply an exact recorded human decision only where the route allows and an independent check passes.

**Small team (MASTER_PLAYBOOK).** Qualified Quality human plus process owner, a Quality Lead agent that also acts as QMS steward, one shared independent reviewer identity covering DA and verifier, and an external or human auditor for internal audit where nobody in-house is independent of the area. The shared reviewer never reviews its own drafts or challenge. If no independent reviewer is available, record BLOCKED for material release and keep advancing analysis.

**Scale up** by volume, sites and risk: separate the QMS steward first, then the DA and verifier, then supplier, field and audit pods with independence protected at each site.

All role files use the templates in `../templates/`; load only the template the task needs.
