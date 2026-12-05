# Customer experience agent role files

One file per logical role in MASTER_PLAYBOOK "Operating model and responsibilities", plus a small-team pooled specialist and one card for the human roles. Frontmatter follows the Coding playbook's agent files; `tools` lists the minimum runtime tools and is not a permission grant. Real permissions (helpdesk, CRM, billing, telemetry, status page) are enforced outside the agent by scoped identities and the controls in RECORDS_AND_CONTROLS.md. Every route starts DISABLED/SHADOW; a role file never enables one.

| File | Role | Install when |
|---|---|---|
| [lead.md](lead.md) | CX Lead | Always (main session) |
| [support-specialist.md](support-specialist.md) | Support L1 specialist | Medium or larger teams |
| [advanced-support.md](advanced-support.md) | Advanced support L2/L3 specialist | When the product needs technical investigation (R2, R3 preparation); on demand in small teams |
| [success-specialist.md](success-specialist.md) | Success specialist | Medium or larger teams |
| [knowledge-quality-analyst.md](knowledge-quality-analyst.md) | Knowledge and quality analyst | Medium or larger teams |
| [pooled-specialist.md](pooled-specialist.md) | Small-team merge of support, success and knowledge | Small team (replaces the three above) |
| [service-recovery-specialist.md](service-recovery-specialist.md) | Service recovery specialist | When R6 or R7 volume justifies it; otherwise the pooled specialist drafts and a human handles |
| [incident-coordinator.md](incident-coordinator.md) | Incident coordinator (customer side) | When R4 is in scope; in small teams the Lead takes this role under the human incident owner |
| [devils-advocate.md](devils-advocate.md) | Standing Devil's Advocate | Always (may be the shared independent reviewer) |
| [verifier.md](verifier.md) | Verifier | Always (may be the shared independent reviewer, never on work it challenged as DA in the same review) |
| [executor-runtime-steward.md](executor-runtime-steward.md) | Executor and runtime steward | Only for routes past their installation gate |
| [human-roles.md](human-roles.md) | Accountable CX owner, relationship and contact policy owner, qualified owners, remedy holders | Human cards, never installed as agents |

**Contact arbitration (XFI-06, ADR-024), for every role.** Relationship, case and commercial ownership are separate. One contact policy owner is named at setup (CX by default); GTM owns marketing consent within it; the designated relationship owner arbitrates conflicts with a named deputy, deadline and escalation path. An open complaint or billing dispute holds discretionary chasing and marketing. Essential safety, service or contractual notices go only under the qualified owner's purpose-specific authority (exact approval or a scoped, expiring class ruling); an opt-out or a missing commercial owner neither grants nor removes eligibility. No role sends around a hold.

**Small team (MASTER_PLAYBOOK).** Lead, pooled specialist and one shared independent reviewer (DA plus verifier, separate identity), with humans approving and executing reserved actions. The shared reviewer never reviews its own work. Never combine author, approver and verifier on the same consequential item because only one model or person is available.

**Scale up** by volume, product, locale or technical competency: split the pooled specialist first, then add service recovery and advanced support, then pods by product. No idle agents for org-chart completeness.
