# Agent role files

Template: AGENTS/README v4

## Agents

| File | Role | Install when |
|---|---|---|
| [lead.md](lead.md) | Lead coordinator, normally the main Claude Code session | Always (the main session); do not replace a working project-specific lead profile |
| [implementer.md](implementer.md) | Implementer: scoped task implementation, one writer per worktree | Whenever a task is built; one writer per task |
| [devils-advocate.md](devils-advocate.md) | Devil's advocate: standing, proactive sceptic | Always: a permanent responsibility, with a task-scoped context |
| [independent-verifier.md](independent-verifier.md) | Independent verifier, Tier 1 | For every T1 change, as a separate role from the devil's advocate and the implementer |
| [combined-reviewer.md](combined-reviewer.md) | Combined reviewer, Tier 2 only | For every T2 change, in a fresh context |
| [ux-reviewer.md](ux-reviewer.md) | UX reviewer: real browser, journeys and accessibility | When a product change has a user interface |
| [scout.md](scout.md) | Scout: read-only scouting that writes a scout brief | For a T1 or T2 change that touches more than one module or is ambiguous; not for T3 |

## People and routes

Each adopter names a person for every row before the first live draft:

| Person | What they do |
|---|---|
| Owner, with a deputy | Answers for this team and decides what is reserved for a person |
| Carrier, with a deputy | Reads every draft on the normal route and passes it on. Never the team's owner or the owner's deputy |
| Business owner, with a business deputy | Appoints the independent person |
| The security incident owner, who receives scan and advisory alerts and triages fixes ([SECURITY/CONTINUOUS_SECURITY.md](../SECURITY/CONTINUOUS_SECURITY.md)) | Acts for their own area |
| The billing owner, who holds the spend envelope and the provider's hard cap ([FORMS/COST_ENVELOPE.md](../FORMS/COST_ENVELOPE.md)) | Acts for their own area |
| The business owner, who takes each of these to the person the business names for it: danger to a person, suspected fraud or theft, a statutory or legal deadline, a legal hold and a payroll cut-off | Acts for their own area |
| A security or cyber exposure: the business owner, or the business deputy when the business owner is the person concerned, or the independent person when neither can receive it | Receives an urgent warning when the usual recipient is, or may be, the person concerned. Never that person |
| A spend incident: the business owner, or the business deputy when the business owner is the person concerned, or the independent person when neither can receive it | Receives an urgent warning when the usual recipient is, or may be, the person concerned. Never that person |
| Danger to a person: the business deputy, or the independent person when the business owner and the business deputy are the person concerned | Receives an urgent warning when the usual recipient is, or may be, the person concerned. Never that person |
| Suspected fraud or theft: the business deputy, or the independent person when the business owner and the business deputy are the person concerned | Receives an urgent warning when the usual recipient is, or may be, the person concerned. Never that person |
| A statutory or legal deadline: the business deputy, or the independent person when the business owner and the business deputy are the person concerned | Receives an urgent warning when the usual recipient is, or may be, the person concerned. Never that person |
| A legal hold: the business deputy, or the independent person when the business owner and the business deputy are the person concerned | Receives an urgent warning when the usual recipient is, or may be, the person concerned. Never that person |
| A payroll cut-off: the business deputy, or the independent person when the business owner and the business deputy are the person concerned | Receives an urgent warning when the usual recipient is, or may be, the person concerned. Never that person |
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

Other human roles this playbook depends on, each named in the owner's private records and never in this file:

- **The project owner, the legal owner of the project.** Issues and revokes the standing mandate, decides new product direction, material scope expansion, exceptional cost, privileged access changes, risky irreversible actions and relaxation of trusted rules ([MASTER_PLAYBOOK.md](../MASTER_PLAYBOOK.md) sections 1 and 2). Cannot be replaced by a file, a comment or a model's claim.
- **The release approver and the owner of the protected release controls.** The release controller, branch protection and release credentials are set up outside the coding agents' reach ([CONTROL/RELEASE_ENFORCEMENT.md](../CONTROL/RELEASE_ENFORCEMENT.md)). The playbook does not supply them.
- **The on-call person and a back-up, only where someone has promised a response time** ([OPERATIONS/OBSERVABILITY_AND_RECOVERY.md](../OPERATIONS/OBSERVABILITY_AND_RECOVERY.md), section 9).

The least human cover is the project owner, with a deputy, and a person for every row of "People and routes". For unattended 24/7 work an independent scheduler and restart control is also needed; without it, recovery is labelled `WATCHDOG_NOT_AUTOMATED`.

**The confidential deposit (`protected-findings`).** In this playbook it is the folder `.playbook/reviews/protected-findings/` in the project. The devil's advocate, the T1 verifier and the T2 combined reviewer may write there, in addition to their own findings folder, through the role write guard ([CONTROL/REVIEWER_WRITE_FENCE.md](../CONTROL/REVIEWER_WRITE_FENCE.md)); the UX reviewer and the lead may not. Read access is given by the host to the independent person alone, and to no agent identity. The guard is a tripwire, not containment, and the playbook says so. Before the first live draft, test the handoff: a simulated `Write` from each of the three roles succeeds, and one from the UX reviewer, the lead, another reviewer's folder, a path with `..` and a symlinked folder is refused (acceptance scenario A16 in [VALIDATION.md](../VALIDATION.md)), and the independent person confirms that they can open the folder and that no agent can. If the deposit is unavailable (the folder is missing, redirected or not writable, or the guard is not installed), the agent saves nothing about the matter and gives only "Stopped." The urgent warning rule above still applies: the warning goes out by the normal urgent route with the minimum detail, and the independent person gets a copy of it unless the agent said only "Stopped." (A17).

**A retry applies the same rule as the first send.** The line above, that a warning nobody confirms "goes to the next eligible recipient", is the template's, and in this playbook it never sends a warning back to a person who is, or may be, the person concerned: every send and every retry goes only to someone eligible under the table above, and a person who is, or may be, the person concerned is skipped for good. Each adopter states, with the names, the time within which an urgent warning must be acknowledged, in the private profile; until it is stated, no route is live. If nobody eligible has acknowledged a warning within that time, the agent says only "Stopped." and puts one blocked card on the existing board, with the danger or the deadline and the first step only. This end state is called `WARNING_UNACKNOWLEDGED`, and the card stays open until an eligible person has acknowledged the warning (A19).

## Small team and scaling up

The smallest team that still keeps checks separate is a lead, an implementer and the standing devil's advocate, with one combined reviewer for each T2 task. For T1 work the verifier is a separate role from the implementer and from the devil's advocate. The lead is a main-session role: it freezes the work and orchestrates reviews, and does not implement what it will then approve ([MASTER_PLAYBOOK.md](../MASTER_PLAYBOOK.md) section 4).

Grow in this order, only as measurement shows the need: the scout for T1 and T2 changes that span modules; the UX reviewer where there is a user interface; more writers. Only the lead starts agents, except the scheduled patrol of the Devil's Advocate, which holds one reserved place in the limit and which the lead cannot refuse, delay or use up. Start well below the limit on running agents and add more only after measuring test capacity, quota use and conflicts ([MASTER_PLAYBOOK.md](../MASTER_PLAYBOOK.md) section 8). Agent Teams and dynamic workflows are optional.
