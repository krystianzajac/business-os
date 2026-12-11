# Operations agent role files

One file per logical role in MASTER_PLAYBOOK "Role contracts". Frontmatter follows the Coding playbook's agent files; `tools` lists the minimum runtime tools and is not a permission grant. Real permissions (stock record, purchasing, carrier and supplier portals, QMS read access) are enforced outside the agent by scoped identities, the authority record and the route's installation gate (`../DEPLOYMENT.md`).

| File | Role | Install when |
|---|---|---|
| [lead.md](lead.md) | Ops Lead | Always (main session) |
| [planning-specialist.md](planning-specialist.md) | Planning specialist (demand, ATP and CTP, supply plan) | Medium or larger teams; in a small team the Lead covers it |
| [procurement-specialist.md](procurement-specialist.md) | Procurement specialist (suppliers, RFQ, PO, ETA) | Medium or larger teams; in a small team the Lead covers it |
| [inventory-fulfilment-specialist.md](inventory-fulfilment-specialist.md) | Inventory and fulfilment specialist | Warehouse or stock-holding businesses |
| [service-field-coordinator.md](service-field-coordinator.md) | Service and field coordinator | Field or on-site service module enabled |
| [pooled-specialist.md](pooled-specialist.md) | Small-team merge of the four specialists | Small team (replaces them) |
| [devils-advocate.md](devils-advocate.md) | Devil's Advocate | Always (may be the shared independent reviewer) |
| [verifier.md](verifier.md) | Verifier | Always (may be the shared independent reviewer, never on its own challenge or drafts) |
| [executor.md](executor.md) | Executor (scoped dispatch identity) | Only for routes past their installation gate |
| [human-roles.md](human-roles.md) | Ops owner and instructors, Quality authority, custodian and qualified humans, other functions | Human and other-function cards, never installed as Ops agents |

**Small team (MASTER_PLAYBOOK).** Ops Lead (with planning and procurement coordination), one pooled specialist and one shared independent reviewer identity covering DA and verifier, with a named human custodian for physical stock, a named qualified Quality owner, and Finance's own payment controls. The shared reviewer never reviews its own drafts or challenge. Where one person controls every side of a transaction, keep that route human-executed or use genuine external verification; do not pretend to be independent.

**Scale up** by volume, sites and modules: split the pooled specialist into its four files first, then separate DA and verifier identities, then pods by region or site with exclusive resource owners and one shared decision queue. No idle specialists.

All role files use the templates in `../templates/`; load only the template the task needs.
