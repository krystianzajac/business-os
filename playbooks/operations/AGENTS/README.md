# Agent role files

Template: AGENTS/README v4

## About these files

One file per logical role in MASTER_PLAYBOOK "Roles". Frontmatter follows the Coding playbook's agent files; `tools` lists the minimum runtime tools and is not a permission grant. Real permissions (stock record, purchasing, carrier and supplier portals, QMS read access) are enforced outside the agent by scoped identities, the authority record and the route's installation gate (`../DEPLOYMENT.md`).

All role files use the forms in `../FORMS/`; load only the form the task needs.

## Agents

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

## People and routes

Each adopter names a person for every row before the first live draft:

| Person | What they do |
|---|---|
| Owner, with a deputy | Answers for this team and decides what is reserved for a person |
| Carrier, with a deputy | Reads every draft on the normal route and passes it on. Never the team's owner or the owner's deputy |
| Business owner, with a business deputy | Appoints the independent person |
| Quality owner (holds and releases; suspect item notices and recall containment, received immediately) | Acts for their own area |
| Custodian of the physical stock | Acts for their own area |
| Competent person for health and safety, who may stop work (danger to a person) | Acts for their own area |
| Finance owner (bank and payment anomalies; a payroll cut-off; suspected fraud, with IT and security, reached directly by the procurement specialist) | Acts for their own area |
| Legal owner (a statutory or legal deadline, a legal hold) | Acts for their own area |
| IT and security owner (identities, the runtime and the stop; security or cyber exposure; suspected fraud) | Acts for their own area |
| The accountable Ops owner or their deputy for any urgent duty above; the business owner or their business deputy where the Ops owner, the Finance owner, the IT and security owner or the Legal owner may be the person concerned (suspected fraud, security exposure, a hold or a stop) | Receives an urgent warning when the usual recipient is, or may be, the person concerned. Never that person |
| Independent person | Takes every matter about the business's own people out of the agent team. Holds no other role here. Someone outside the daily business, such as an external adviser, an accountant or a board member |

The routes:

1. The carrier passes on urgent warnings first and at once, then the review and the main draft. If nobody confirms a warning, it goes to the next eligible recipient.
2. The people come from the private profile. A draft never decides who gets it.

**Not for cases about the business's own people.**

- **When to stop:** if a matter may be about what somebody in the business did, failed to do or hid, or could gain from, or if that is unsure, the agent stops work on that item. Being named in a record, a late task or an ordinary mistake is not enough to stop.
- **What the agent says:** it does not describe the matter or hint at it in any draft, review, warning or answer. For that item its final answer gives only the item's ID and "Stopped: a matter for the independent person."
- **What is kept:** the source records stay as they are. Only the reviewer, which is the verifier or the devil's advocate, saves what it has, in `protected-findings`. Only the independent person opens that place, and does so every working day.
- **What the carrier does:** passes on that ID and sentence to the independent person and nothing else, and holds the item until the business says how it goes on.
- **Who handles it:** the business, under its own policy, outside the agent team.
- **A case record the playbook assigns:** where a route of this playbook tells an agent to keep a case record, the agent may keep that record and nothing more. It never judges the matter, decides it or contacts anyone about it.
- **Urgent warnings still go out:** stopping never holds back an urgent duty. The agent still saves the normal urgent warning, with the danger or the deadline and the first step only, for: danger to a person, suspected fraud or theft, a statutory or legal deadline, a security or cyber exposure, a legal hold, a payroll cut-off, and any duty this playbook names as immediate. It goes to the recipient this playbook names for that duty. If that recipient is, or may be, the person concerned, it goes instead to the confidential fallback named for that duty in the table above, never to the person concerned. If the warning cannot be written without naming or hinting at someone, it still goes out at once, with the minimum detail, to the eligible recipient: an urgent warning is never held back because it cannot be made anonymous. If the agent cannot save it at all, it only stops. The independent person gets a copy of that warning, unless the agent said only "Stopped."
- **A matter about the independent person:** the agent saves nothing about the matter and says only "Stopped." If an urgent warning is also due, the rule on urgent warnings above still applies. The business needs its own route for this.

Known limits: the carrier learns that a matter exists on that item. What an agent other than the reviewer noticed reaches the independent person only if the carrier passes the message on. A matter about the independent person has no route through the agents.

The other human roles this playbook depends on are held by people, or by other functions under their own playbooks. What each decides, receives and cannot do is in [human-roles.md](human-roles.md):

- The accountable Ops owner and instructors set policy, objectives, resource priorities and escalation cover, and approve within their delegated authority.
- The Quality authority owns hold and release, NCR and CAPA, recall scope and acceptance criteria.
- The custodian and the qualified humans perform and sign every physical act.
- Finance owns the ledger, exposure, supplier bank details and payment.
- The other functions (GTM or the contracting owner, CX, Product or Engineering, PM, Legal, IT and Security, Executive) are listed in the same file.

Minimum human cover. A named Ops owner, a named custodian for any stock, a named qualified Quality owner for any goods, and named after-hours or explicit-absence cover. If any is missing, affected routes stay SHADOW.

The Legal owner row is new in this version. If the business names nobody for it, the accountable owner of this team counts as the named person for that row and receives the warning; the fallback row applies when that owner may be the person concerned. Every other row still needs its own named person.

## Small team and scaling up

**Small team (MASTER_PLAYBOOK).** Ops Lead (with planning and procurement coordination), one pooled specialist and one shared independent reviewer identity covering DA and verifier, with a named human custodian for physical stock, a named qualified Quality owner, and Finance's own payment controls. The shared reviewer never reviews its own drafts or challenge. Where one person controls every side of a transaction, keep that route human-executed or use genuine external verification; do not pretend to be independent.

**Scale up** by volume, sites and modules: split the pooled specialist into its four files first, then separate DA and verifier identities, then pods by region or site with exclusive resource owners and one shared decision queue. No idle specialists.
