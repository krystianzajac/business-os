# Agent role files

Template: AGENTS/README v4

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
| Accountable finance owner, with the named deputy (`incident_backup`): receives the incident path for suspected fraud (including suspected payroll fraud), a bank detail change request or lookalike sender, a cash floor, payroll, tax or covenant risk, an unknown payment outcome, out-of-band spend, a material misstatement, a data leak and danger to a person | Acts for their own area |
| IT owner (identities, the runtime and the stop; a security or cyber exposure) | Acts for their own area |
| Bank maker, bank checker and reconciler (separate eligible humans) | Acts for their own area |
| Legal owner (counsel: required notices, legal holds, statutory or legal deadlines, contracts) | Acts for their own area |
| Qualified accountant and advisers (tax, payroll, solvency questions) | Acts for their own area |
| Confidential fallback for each urgent duty. Suspected fraud, and any other incident-path warning, where the Lead is implicated or a finding is being suppressed: the finance owner or the board, direct, by the Devil's Advocate's protected route, never through the Lead. Where the finance owner is implicated (always, for an exception on a one-signer line): the exception reviewer named in the one-signer enablement decision, otherwise the board or an external reviewer, never through the owner. For every other urgent duty (a payroll cut-off, a statutory deadline, a security or cyber exposure, a legal hold, danger to a person), and where the named deputy is the person concerned: the finance owner or the named deputy, whichever is not concerned, or the board if both are | Receives an urgent warning when the usual recipient is, or may be, the person concerned. Never that person |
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

The other human roles this playbook depends on are the accountable finance owner (CFO or founder) and the authorised signatory and qualified adviser. What each decides, receives and cannot do is in [human-roles.md](human-roles.md). Minimum human cover: at least two eligible humans for bank maker and checker, and a separate reconciler (which may be the external accountant with read-only access). If only one human or one bank identity exists, no payment is released through this playbook until a second eligible human or a separately controlled professional process is arranged; affected payments are held and the finance owner is told.

## Small team and scaling up

**Small team (MASTER_PLAYBOOK).** Lead, pooled specialist and one shared independent reviewer (DA plus verifier), with the existing accountant, the finance owner and a separate eligible human bank checker and reconciler. The shared reviewer never reviews its own work, and no identity holds incompatible duties (approver, custodian, payment maker, checker, reconciler) on the same transaction.

**Scale up** by transaction volume and complexity: split the pooled specialist into its three files first, then add a controller agent, then entity pods, treasury or investor operations as justified.
