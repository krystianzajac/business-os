# Agent role files

Template: AGENTS/README v2

## About these files

One file per logical role in MASTER_PLAYBOOK "Roles". Frontmatter follows the Coding playbook's agent files; `tools` lists the minimum runtime tools and is not a permission grant. Real permissions (board writes, connectors, reservations) are enforced outside the agent by scoped identities and the authority record (`../DEPLOYMENT.md`).

All role files use the templates in `../FORMS/`; load only the template the task needs.

## Agents

| File | Role | Install when |
|---|---|---|
| [lead.md](lead.md) | PM Lead | Always (main session) |
| [planner-controller.md](planner-controller.md) | Planner and controller | Programmes or several concurrent projects; in a small team the Lead covers it |
| [devils-advocate.md](devils-advocate.md) | Standing Devil's Advocate | Always (may be the shared independent reviewer) |
| [verifier.md](verifier.md) | Verifier | Always (may be the shared independent reviewer, never on its own challenge or drafts) |
| [executor.md](executor.md) | Executor (permitted identity) | Only for routes past their installation gate |
| [human-roles.md](human-roles.md) | Sponsor, Executive owner, acceptance and benefits owners, resource and functional owners | Human and other-function cards, never installed as PM agents |

## People and routes

Each adopter names a person for every row before the first live draft:

| Person | What they do |
|---|---|
| Owner, with a deputy | Answers for this team and decides what is reserved for a person |
| Carrier, with a deputy | Reads every draft on the normal route and passes it on. Never the team's owner or the owner's deputy |
| Business owner, with a business deputy | Appoints the independent person |
| Quality owner | Acts for their own area |
| IT owner (identities, the runtime and the stop) | Acts for their own area |
| Safety and incident owner, for danger to a person and for customer delivery | Acts for their own area |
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

The other human roles this playbook depends on are the sponsor, the Executive owner, the acceptance and domain owners, the benefits owner, the resource owner and one functional owner for each work package. What each decides, receives and cannot do is in [human-roles.md](human-roles.md). At least a named sponsor and acceptance owner per project, and a named Executive owner for WIP and priority. If none is named, the project stays DRAFT: plans and drafts only, nothing starts.

## Small team and scaling up

**Small team (MASTER_PLAYBOOK).** PM Lead (with planner duties) plus one shared independent reviewer identity covering DA and verifier, with functional owners executing their own work packages. The shared reviewer never reviews its own drafts; routine low-risk checks may be combined in one fresh review, but consequential work needs separate challenge and verification, and stricter mandatory review always binds.

**Scale up** by number of concurrent projects and cross-function dependencies: add a dedicated planner and controller first, then separate DA and verifier identities, then programme coordinators per programme with one shared decision queue. No idle specialists.
