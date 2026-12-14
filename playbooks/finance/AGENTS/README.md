# Agent role files

Template: AGENTS/README v2

## About these files

One file per logical role in MASTER_PLAYBOOK "Roles". Frontmatter follows the Coding playbook's agent files; `tools` lists the minimum runtime tools and is not a permission grant. Real permissions (ledger, bank, payroll, data room) are enforced outside the agent by scoped identities and native controls (CONTROL_AND_INTERFACES).

## Agents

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

## People and routes

Each adopter names a person for every row before the first live draft:

| Person | What they do |
|---|---|
| Owner, with a deputy | Answers for this team and decides what is reserved for a person |
| Carrier, with a deputy | Reads every draft on the normal route and passes it on. Never the team's owner or the owner's deputy |
| Business owner, with a business deputy | Appoints the independent person |
| IT owner (identities, the runtime and the stop) | Acts for their own area |
| Bank maker, bank checker and reconciler (separate eligible humans) | Acts for their own area |
| Legal owner (counsel: required notices, legal holds, contracts) | Acts for their own area |
| Qualified accountant and advisers (tax, payroll, solvency questions) | Acts for their own area |
| Independent person | Takes every matter about the business's own people out of the agent team. Holds no other role here. Someone outside the daily business, such as an external adviser, an accountant or a board member |

The routes:

1. The carrier passes on urgent warnings first and at once, then the review and the main draft. If nobody confirms a warning, it goes to the deputy.
2. The people come from the private profile. A draft never decides who gets it.

**Not for cases about the business's own people.**

- **When to stop:** if a matter may be about what somebody in the business did, failed to do or hid, or could gain from, or if that is unsure, the agent stops work on that item. Being named in a record, a late task or an ordinary mistake is not enough to stop.
- **What the agent says:** it does not describe the matter or hint at it in any draft, review, warning or answer. For that item its final answer gives only the item's ID and "Stopped: a matter for the independent person."
- **What is kept:** the source records stay as they are. Only the reviewer, which is the verifier or the devil's advocate, saves what it has, in `protected-findings`. Only the independent person opens that place, and does so every working day.
- **What the carrier does:** passes on that ID and sentence to the independent person and nothing else, and holds the item until the business says how it goes on.
- **Who handles it:** the business, under its own policy, outside the agent team.
- **A case record the playbook assigns:** where a route of this playbook tells an agent to keep a case record, the agent may keep that record and nothing more. It never judges the matter, decides it or contacts anyone about it.
- **Urgent warnings still go out:** stopping never holds back an urgent duty. The agent still saves the normal urgent warning, with the danger or the deadline and the first step only, naming nobody and hinting at nobody, for: danger to a person, a statutory or legal deadline, a security or cyber exposure, a legal hold, or a payroll cut-off. If it cannot do that, it only stops. The independent person gets a copy of that warning, unless the agent said only "Stopped."
- **A matter about the independent person:** the agent saves nothing about the matter and says only "Stopped." If an urgent warning is also due, the rule on urgent warnings above still applies. The business needs its own route for this.

Known limits: the carrier learns that a matter exists on that item. What an agent other than the reviewer noticed reaches the independent person only if the carrier passes the message on. A matter about the independent person has no route through the agents.

The other human roles this playbook depends on are the accountable finance owner (CFO or founder) and the authorised signatory and qualified adviser. What each decides, receives and cannot do is in [human-roles.md](human-roles.md). Minimum human cover: at least two eligible humans for bank maker and checker, and a separate reconciler (which may be the external accountant with read-only access). If only one human or one bank identity exists, no payment is released through this playbook until a second eligible human or a separately controlled professional process is arranged; affected payments are held and the finance owner is told.

## Small team and scaling up

**Small team (MASTER_PLAYBOOK).** Lead, pooled specialist and one shared independent reviewer (DA plus verifier), with the existing accountant, the finance owner and a separate eligible human bank checker and reconciler. The shared reviewer never reviews its own work, and no identity holds incompatible duties (approver, custodian, payment maker, checker, reconciler) on the same transaction.

**Scale up** by transaction volume and complexity: split the pooled specialist into its three files first, then add a controller agent, then entity pods, treasury or investor operations as justified.
