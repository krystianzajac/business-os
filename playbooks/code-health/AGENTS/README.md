# Agent role files

Template: AGENTS/README v4

## Agents

| File | Role | Install when |
|---|---|---|
| [code-steward.md](code-steward.md) | Code steward (the Lead): inventory, scans, triage, fix lane, routed tasks, debt register, monthly report | Always (main session) |
| [fix-reviewer.md](fix-reviewer.md) | Fix reviewer: independent check of each fix-lane pull request | Before the fix lane leaves DISABLED. Never the author of the change |
| [estate-reviewer.md](estate-reviewer.md) | Estate reviewer: deep review of each repository | Only when R07 is switched on |
| [devils-advocate.md](devils-advocate.md) | Standing devil's advocate | Always (may be the shared independent reviewer; on a different model from the estate reviewer) |
| [human-roles.md](human-roles.md) | Human owner, project agents, the Foreman, IT and cybersecurity, Quality | Cards for people and other functions, never installed as agents of this team |

## People and routes

Each adopter names a person for every row before the first live draft:

| Person | What they do |
|---|---|
| Owner, with a deputy | Answers for this team and decides what is reserved for a person |
| Carrier, with a deputy | Reads every draft on the normal route and passes it on. Never the team's owner or the owner's deputy |
| Business owner, with a business deputy | Appoints the independent person |
| Human owner, with a deputy (an exposed secret, an actively exploited critical finding, a missed critical date, anything touching production, money or customer data) | Acts for their own area |
| Independent fallback for each urgent duty above: the business owner, or an external security adviser the business names, when the human owner and the deputy are the person concerned or cannot be reached | Receives an urgent warning when the usual recipient is, or may be, the person concerned. Never that person |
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

The other roles this playbook depends on are the human owner and deputy, the project agents (Coding playbook), the Foreman (engineering head), IT and cybersecurity, and Quality. What each decides, receives and cannot do is in [human-roles.md](human-roles.md).

- **Human owner and deputy:** approve every accepted risk and every security exception, and decide anything touching production, money or customer data, and the items marked *owner decides*. Cannot be replaced by an agent decision or by silence.
- **Foreman:** decides when maintenance and new features compete, and receives every missed severity date. Cannot accept a risk.
- **Project agents:** own behaviour-changing fixes in their project. Cannot close a routed task without a read-back.

Least human cover: a named human owner, a named deputy and, for each repository, a named owner. If any is missing, the routes that depend on it stay SHADOW and no routed task is issued.

## Small team and scaling up

**Small team.** One human owner, the code steward agent, one shared independent reviewer identity that is both fix reviewer and devil's advocate (never on its own work), and the project agents already in place. The estate reviewer and the whole-estate review wait until the first quarter's baseline exists. If no independent reviewer is available, the fix lane is BLOCKED and scanning and routing carry on.

**Scale up** by the number of repositories and the risk: first a separate estate reviewer, then a second steward for a second group of repositories, then a separate devil's advocate on another model.
