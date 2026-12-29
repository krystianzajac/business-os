# Agent role files

Template: AGENTS/README v4

## About these files

One file per logical role in MASTER_PLAYBOOK "Roles", plus a small-team pooled specialist and one card for the human roles. Frontmatter follows the Coding playbook's agent files; `tools` lists the minimum runtime tools and is not a permission grant. Real permissions (helpdesk, CRM, billing, telemetry, status page) are enforced outside the agent by scoped identities and the controls in RECORDS_AND_CONTROLS.md. Every route starts DISABLED/SHADOW; a role file never enables one.

## Agents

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

## People and routes

Each adopter names a person for every row before the first live draft:

| Person | What they do |
|---|---|
| Owner, with a deputy | Answers for this team and decides what is reserved for a person |
| Carrier, with a deputy | Reads every draft on the normal route and passes it on. Never the team's owner or the owner's deputy |
| Business owner, with a business deputy | Appoints the independent person |
| Incident owner, with a tested backup, for any credible immediate harm (P0/P1), suspected breach, systemic outage, dangerous failure or missed coverage | Acts for their own area |
| Essential-notice owner | Acts for their own area |
| Quality owner, for product safety holds | Acts for their own area |
| Qualified technical or safety owner, for any consequential remote action | Acts for their own area |
| Privacy and Legal owners, for a personal data request, a rights, contract or complaint deadline and a legal hold | Acts for their own area |
| Finance owner, for suspected fraud or theft and a payroll cut-off | Acts for their own area |
| Accountable CX owner for every urgent duty above and for a complaint about CX or the Lead, an unknown remedy outcome and a P0 escalation; if the accountable CX owner is absent or is the person concerned, their deputy; if that is unsure, the independent person | Receives an urgent warning when the usual recipient is, or may be, the person concerned. Never that person |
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

The other human roles this playbook depends on are the relationship owner and contact policy owner, the communication owner, the privacy and Legal owners, the remedy register holders and the contracting owner, and the complaint handler. What each decides, receives and cannot do is in [human-roles.md](human-roles.md). Those cards also describe the accountable CX owner, the essential-notice owner and the incident owner shown in the table above. At least one human who can answer customers in staffed hours, one named incident owner with a tested backup, and a remedy holder other than the person who handles the case. If any is missing, the affected route stays in SHADOW and the gap goes to the accountable CX owner.

## Contact arbitration

**Contact arbitration (XFI-06), for every role.** Relationship, case and commercial ownership are separate. One contact policy owner is named at setup (CX by default); GTM owns marketing consent within it; the designated relationship owner decides when departments disagree about a customer, with a named deputy, deadline and escalation path, and the owner's one message goes first (step 7 of the recipe `one-job-several-departments` (`RECIPES/one-job-several-departments/RECIPE.md`)). An open complaint or billing dispute holds discretionary reminders and marketing. The business's own written rule may name complaints that do not hold a reminder, never a billing dispute; marketing is always held. A new offer or quote waits for the relationship owner's yes. A notice that safety, the contract or the law requires is not held and goes under its qualified owner's authority. Essential safety, service or contractual notices go only under the qualified owner's purpose-specific authority (exact approval or a scoped, expiring class ruling); an opt-out or a missing commercial owner neither grants nor removes eligibility. No role sends around a hold.

The Finance owner row is new in this version. If the business names nobody for it, the accountable owner of this team counts as the named person for that row and receives the warning; the fallback row applies when that owner may be the person concerned. Every other row still needs its own named person.

## Small team and scaling up

**Small team (MASTER_PLAYBOOK).** Lead, pooled specialist and one shared independent reviewer (DA plus verifier, separate identity), with humans approving and executing reserved actions. The shared reviewer never reviews its own work. Never combine author, approver and verifier on the same consequential item because only one model or person is available.

**Scale up** by volume, product, locale or technical competency: split the pooled specialist first, then add service recovery and advanced support, then pods by product. No idle agents for org-chart completeness.
