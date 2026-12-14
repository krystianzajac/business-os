# Agent role files

Template: AGENTS/README v2

## Agents

| File | Role | Install when |
|---|---|---|
| [executive-lead.md](executive-lead.md) | Executive Lead | Always (main session) |
| [analyst.md](analyst.md) | Executive analyst (pooled specialist) | When the portfolio is large enough to need a separate analyst for scorecards, scenarios and packs; in a small business there is no standing executive team (see "Small team and scaling up") |
| [devils-advocate.md](devils-advocate.md) | Standing Devil's Advocate | Always (may be the shared independent reviewer) |
| [verifier.md](verifier.md) | Executive verifier | Before any board, investor or quarterly review figure leaves the function; a different identity from the one that drafted the pack |

## People and routes

Each adopter names a person for every row before the first live draft:

| Person | What they do |
|---|---|
| Owner, with a deputy | Answers for this team and decides what is reserved for a person |
| Carrier, with a deputy | Reads every draft on the normal route and passes it on. Never the team's owner or the owner's deputy |
| Business owner, with a business deputy | Appoints the independent person |
| Incident commander, with a deputy | Acts for their own area |
| Finance owner | Acts for their own area |
| Legal owner | Acts for their own area |
| Quality owner | Acts for their own area |
| IT owner (identities, the runtime and the stop) | Acts for their own area |
| People owner | Acts for their own area |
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

The other human roles this playbook depends on are the human executive owner and the deputy. They are not agent roles; see the governance charter ([FORMS/GOVERNANCE_CHARTER.md](../FORMS/GOVERNANCE_CHARTER.md)), the deputy card ([FORMS/OWNER_UNAVAILABILITY_CARD.md](../FORMS/OWNER_UNAVAILABILITY_CARD.md)) and "Roles" in [MASTER_PLAYBOOK.md](../MASTER_PLAYBOOK.md). The owner holds the reserved decisions and the mandate. The deputy acts only within written scope and expiry when the owner is unavailable. The functional leads own their domain outcomes, capacity confirmation and protected controls. The least human cover this playbook needs is a named owner with a deputy: without a named owner the work stays at drafts (`OWNER_UNCONFIRMED`), and while the owner is unavailable and no deputy is named, reserved decisions wait.

## Small team and scaling up

Small business: founder, one Lead agent on a weekly loop, shared DA; no standing executive team. Larger: separate analyst and verifier, entity-level owners, board secretary in Legal. Scale by decision volume, not org chart.
