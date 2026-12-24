# Agent role files

Template: AGENTS/README v4

## About these files

One file per logical role in MASTER_PLAYBOOK "Roles". Frontmatter follows the Coding playbook's agent files; `tools` lists the minimum runtime tools and is not a permission grant. Real permissions (QMS register, hold store, evidence store, stock record read access) are enforced outside the agent by scoped identities, the authority registry and the route's installation gate (`../DEPLOYMENT.md`).

All role files use the forms in `../FORMS/`; load only the form the task needs.

## Agents

| File | Role | Install when |
|---|---|---|
| [lead.md](lead.md) | Quality Lead | Always (main session) |
| [qms-steward.md](qms-steward.md) | QMS steward and quality specialist (NCR triage, risk, CAPA preparation, sampling, audit planning) | Medium or larger teams; in a small team the Lead covers it |
| [devils-advocate.md](devils-advocate.md) | Standing Devil's Advocate | Always (may be the shared independent reviewer) |
| [verifier-auditor.md](verifier-auditor.md) | Independent verifier and audit support | Always (may be the shared independent reviewer, never on its own challenge or drafts) |
| [executor.md](executor.md) | Executor (scoped QMS writer) | Only for routes past their installation gate |
| [human-roles.md](human-roles.md) | Accountable Quality human and deputy, process owner, inspector and technical specialist, runtime and data steward, other functions | Human and other-function cards, never installed as Quality agents |

## People and routes

Each adopter names a person for every row before the first live draft:

| Person | What they do |
|---|---|
| Owner, with a deputy | Answers for this team and decides what is reserved for a person |
| Carrier, with a deputy | Reads every draft on the normal route and passes it on. Never the team's owner or the owner's deputy |
| Business owner, with a business deputy | Appoints the independent person |
| Accountable Quality human, with a deputy (serious risk or harm, a hold or containment deadline, a safety-critical release, suspected falsified evidence) | Acts for their own area |
| Incident commander, with a deputy (R07: a serious incident, a recall, a statutory or legal reporting deadline) | Acts for their own area |
| IT runtime and data steward (a security or cyber exposure, a legal hold on records, loss of the protected hold store) | Acts for their own area |
| Finance owner (suspected fraud or theft; a payroll cut-off) | Acts for their own area |
| Independent escalation, or an external qualified delegate (question 4 in [BOOTSTRAP/FIRST_HOUR.md](../BOOTSTRAP/FIRST_HOUR.md)), for each urgent duty above: if the accountable Quality human and the deputy are the person concerned, conflicted or unavailable; the Executive for the incident commander and IT steward duties; for the Finance owner duties, the accountable Quality human, then the deputy, then the independent escalation, taking the first who can receive it and is not the person concerned | Receives an urgent warning when the usual recipient is, or may be, the person concerned. Never that person |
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

The other human roles this playbook depends on are the accountable Quality human and deputy, the process owner, the inspector and technical specialist, the internal auditor, the runtime and data steward (IT) and the other functions. What each decides, receives and cannot do is in [human-roles.md](human-roles.md).

- **Accountable Quality human and deputy:** decide hold issue and lift, scope narrowing, disposition and concession, residual risk, recall scope, safety-critical release, verified restart and CAPA closure. Independent of the affected production outcome. Cannot waive a statutory or safety requirement, lift a hold by timeout, or be overruled by Production, Sales, PM, Executive priority or an incident commander.
- **Process owner:** owns the process and its performance. Cannot disposition their own NCR, lift a hold or close their own CAPA.
- **Inspector and technical specialist:** perform and sign inspection, test and measurement. Cannot approve their own failed output.
- **Internal auditor:** independent of the area audited, and signs the audit conclusion. Cannot audit their own work.
- **Runtime and data steward (IT):** owns identity, access, evidence integrity, backup, recovery and the protected hold store.

Independent escalation in this playbook (question 4 in [BOOTSTRAP/FIRST_HOUR.md](../BOOTSTRAP/FIRST_HOUR.md)) is for a conflict between the Quality owner and the delivery line. It is a different role from the independent person above, who takes matters about the business's own people out of the agent team.

Least human cover: a named qualified Quality human, a named deputy, independent escalation and an auditor independent of each area. If any is missing, affected routes stay SHADOW and material releases are BLOCKED.

## Reserved to qualified humans

**Reserved to qualified humans, in every file.** Hold issue in their own name, hold lift, narrowing of hold scope, disposition and concession, acceptance of residual risk, recall scope, verified restart, CAPA closure, document approval, audit conclusions signed by the auditor, and attestation of their own training. An agent may draft, check, chase and request any of these; it never makes them, even with an exact approval, because a human-only decision cannot be converted into an agent decision (MASTER_PLAYBOOK). A controlled executor may apply an exact recorded human decision only where the route allows and an independent check passes.

The Finance owner row is new in this version. If the business names nobody for it, the accountable owner of this team counts as the named person for that row and receives the warning; the fallback row applies when that owner may be the person concerned. Every other row still needs its own named person.

## Small team and scaling up

**Small team (MASTER_PLAYBOOK).** Qualified Quality human plus process owner, a Quality Lead agent that also acts as QMS steward, one shared independent reviewer identity covering DA and verifier, and an external or human auditor for internal audit where nobody in-house is independent of the area. The shared reviewer never reviews its own drafts or challenge. If no independent reviewer is available, record BLOCKED for material release and keep advancing analysis.

**Scale up** by volume, sites and risk: separate the QMS steward first, then the DA and verifier, then supplier, field and audit pods with independence protected at each site.
