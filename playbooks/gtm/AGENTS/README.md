# Agent role files

Template: AGENTS/README v3

## Agents

| File | Role | Install when |
|---|---|---|
| [lead.md](lead.md) | Lead / commercial orchestrator | Always: one for the business |
| [research-strategy.md](research-strategy.md) | Research and strategy | Market, segment or positioning work |
| [growth-experiments.md](growth-experiments.md) | Growth and experiments | Experiments, e-commerce or conversion tests |
| [creative.md](creative.md) | Creative | Creative, video or educational assets |
| [channel-community.md](channel-community.md) | Channel and community | Organic content, social or community channels |
| [paid-media.md](paid-media.md) | Paid media | Any paid campaign |
| [sales.md](sales.md) | Sales and conversion | Outbound, qualification, meetings or hand-over |
| [lifecycle.md](lifecycle.md) | Lifecycle, retention and expansion | Newsletter, nurture, product-led or retention work |
| [web-search.md](web-search.md) | Website, search and conversion | Website, SEO or AI-search work |
| [partnerships.md](partnerships.md) | Partnerships | Partner, referral or co-marketing work |
| [writer.md](writer.md) | Writer | Copy for any route that has written output |
| [revops.md](revops.md) | RevOps | Always once anything is live: records, measurement and reconciliation |
| [risk-compliance.md](risk-compliance.md) | Risk and compliance | Always once anything is live: claims, data, channel and jurisdiction checks |
| [verifier.md](verifier.md) | Verifier | Always: independent validation of every consequential item |
| [devils-advocate.md](devils-advocate.md) | Devil's advocate | Always: an independent challenge of consequential work |
| [executor-runtime.md](executor-runtime.md) | Executor and runtime steward | Before any live action: the only role that acts outside the workspace |

## People and routes

Each adopter names a person for every row before the first live draft:

| Person | What they do |
|---|---|
| Owner, with a deputy | Answers for this team and decides what is reserved for a person |
| Carrier, with a deputy | Reads every draft on the normal route and passes it on. Never the team's owner or the owner's deputy |
| Business owner, with a business deputy | Appoints the independent person |
| Incident contact (danger to a person, suspected fraud or theft, a security or cyber exposure, an exposed secret, abnormal spend) | Acts for their own area |
| Risk and privacy owner (a statutory or legal deadline, a legal hold, an opt-out or complaint that no control has applied, a data-rights request near its deadline) | Acts for their own area |
| Budget owner (spend above its approved limit, and any pause of paid advertising) | Acts for their own area |
| The business deputy, when the incident contact is, or may be, the person concerned | Receives an urgent warning when the usual recipient is, or may be, the person concerned. Never that person |
| The business owner, when the risk and privacy owner is, or may be, the person concerned | Receives an urgent warning when the usual recipient is, or may be, the person concerned. Never that person |
| The independent person, when the budget owner is, or may be, the person concerned | Receives an urgent warning when the usual recipient is, or may be, the person concerned. Never that person |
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
- **Urgent warnings still go out:** stopping never holds back an urgent duty. The agent still saves the normal urgent warning, with the danger or the deadline and the first step only, for: danger to a person, suspected fraud or theft, a statutory or legal deadline, a security or cyber exposure, a legal hold, a payroll cut-off, and any duty this playbook names as immediate. It goes to the recipient this playbook names for that duty. If that recipient is, or may be, the person concerned, it goes instead to the confidential fallback named for that duty in the table above, never to the person concerned. If the warning cannot be written without naming or hinting at someone, it still goes out at once, with the minimum detail, to the eligible recipient: an urgent warning is never held back because it cannot be made anonymous. If the agent cannot save it at all, it only stops. The independent person gets a copy of that warning, unless the agent said only "Stopped."
- **A matter about the independent person:** the agent saves nothing about the matter and says only "Stopped." If an urgent warning is also due, the rule on urgent warnings above still applies. The business needs its own route for this.

Known limits: the carrier learns that a matter exists on that item. What an agent other than the reviewer noticed reaches the independent person only if the carrier passes the message on. A matter about the independent person has no route through the agents.

The accountable owner sets strategy, authority, caps and risk acceptance, and decides what is reserved for a person. The budget owner approves spend inside the caps. The risk and privacy owner decides what law, channel rules and data rights allow. The incident contact acts first on a material incident. One person may hold several of these roles, but independent review stays mandatory: a firm with nobody independent names an outside reviewer, and until it has one it stays read-only, draft-only or human-executed (see [OPERATIONS/DEPLOYMENT_RUNBOOK.md](../OPERATIONS/DEPLOYMENT_RUNBOOK.md)). The least human cover: an owner with a deputy, one carrier, and an independent person.

## Small team and scaling up

The smallest team that keeps checks separate: the Lead, one specialist for the route in use, an independent devil's advocate and verifier (separate sessions, or a person), the executor and the human approvers. One agent may combine compatible specialist roles, never the author and the reviewer or verifier of the same consequential work. Add next, in this order: RevOps (once anything is live), risk and compliance, then specialists as volume grows, then regional or channel pods. Roles are logical: they are not a requirement to run one agent each.
