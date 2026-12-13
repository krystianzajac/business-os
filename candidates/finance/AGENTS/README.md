# Finance agent role files

One file per logical role in MASTER_PLAYBOOK "Architecture and roles". Frontmatter follows the Coding playbook's agent files; `tools` lists the minimum runtime tools and is not a permission grant. Real permissions (ledger, bank, payroll, data room) are enforced outside the agent by scoped identities and native controls (CONTROL_AND_INTERFACES).

| File | Role | Install when |
|---|---|---|
| [lead.md](lead.md) | Finance Lead | Always (main session) |
| [controller.md](controller.md) | Controller | Medium or larger teams; in a small team the Lead and the qualified human cover controller review |
| [bookkeeper-ap-ar.md](bookkeeper-ap-ar.md) | Bookkeeper, AP and AR | Medium or larger teams |
| [treasury-fpa.md](treasury-fpa.md) | Treasury and FP&A | Medium or larger teams |
| [tax-payroll-liaison.md](tax-payroll-liaison.md) | Tax and payroll liaison | Medium or larger teams |
| [pooled-specialist.md](pooled-specialist.md) | Small-team merge of the three above | Small team (replaces them) |
| [fundraising-specialist.md](fundraising-specialist.md) | Fundraising specialist | Only when R10 is mandated and enabled |
| [devils-advocate.md](devils-advocate.md) | Devil's Advocate | Always (may be the shared independent reviewer) |
| [verifier-reconciler.md](verifier-reconciler.md) | Verifier and reconciler | Always (may be the shared independent reviewer) |
| [executor-control-steward.md](executor-control-steward.md) | Executor and control steward | Only for routes past their installation gate |
| [human-roles.md](human-roles.md) | Finance owner; authorised signatory and qualified adviser | Human cards, never installed as agents |

**Small team (MASTER_PLAYBOOK).** Lead, pooled specialist and one shared independent reviewer (DA plus verifier), with the existing accountant, the finance owner and a separate eligible human bank checker and reconciler. The shared reviewer never reviews its own work, and no identity holds incompatible duties (approver, custodian, payment maker, checker, reconciler) on the same transaction.

**Scale up** by transaction volume and complexity: split the pooled specialist into its three files first, then add a controller agent, then entity pods, treasury or investor operations as justified.
