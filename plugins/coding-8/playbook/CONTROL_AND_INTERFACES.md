# Control, records and interfaces

Template: CONTROL_AND_INTERFACES v1

## Control boundary

What enforces the boundary is outside the agent. The target branch has required status checks that coding agents cannot bypass, and force pushes are refused. A trusted controller checks scope, mandate, risk tier and test proof. No coding agent can edit the release controller, forge the required check identity, reach production credentials or change branch rules, and secrets stay outside the coding identity. These are the conditions for labelling auto-release ENFORCED (MASTER_PLAYBOOK.md section 12; [CONTROL/RELEASE_ENFORCEMENT.md](CONTROL/RELEASE_ENFORCEMENT.md)).

What a prompt or a local control is not. Local hooks, worktrees and permission-bypass flags are not security boundaries. The supplied scripts are local tripwires and validators: `risk_tier.py` checks declared file-based tier floors only, `role_write_guard.py` checks direct Write and Edit paths and not the shell, MCP tools or the operating system ([CONTROL/REVIEWER_WRITE_FENCE.md](CONTROL/REVIEWER_WRITE_FENCE.md)), `review_gate.py` refuses a builder start or a merge without a committed, independent, evidenced review record, and is a tripwire unless the lead's account cannot edit it, the hook settings or the record folders (CODEOWNERS and branch protection; if a reviewer's key sits in the lead's account the lead could forge a pass; [CONTROL/README.md](CONTROL/README.md), step 8), and the cost, security and health probes validate self-attested snapshots. Separate chats and agents sharing one OS account are independent thinkers, not independent security identities.

## Records

All records live in the project's existing systems: the board, the repository and the protected settings. No second tracker is created.

- The standing mandate, in an owner-controlled protected record ([FORMS/MANDATE_TEMPLATE.md](FORMS/MANDATE_TEMPLATE.md)), and the capabilities register without secrets ([FORMS/CAPABILITIES_TEMPLATE.md](FORMS/CAPABILITIES_TEMPLATE.md)).
- The task card ([FORMS/TASK_CARD.md](FORMS/TASK_CARD.md)), and where needed the product brief, the feature spec and the scout brief ([FORMS/SCOUT_BRIEF.md](FORMS/SCOUT_BRIEF.md)).
- The reviewers' durable findings, one file per actionable finding with the exact SHA or tree, in the role's own folder under `.playbook/reviews/` ([FORMS/DA_FINDING.md](FORMS/DA_FINDING.md)). The review records that the gates read live in the same folders: each names its author and challenger, is bound to the exact plan sha256 or commit SHA and lists the attacks tried with evidence.
- The cost envelope ([FORMS/COST_ENVELOPE.md](FORMS/COST_ENVELOPE.md)), the security profile ([FORMS/SECURITY_PROFILE.md](FORMS/SECURITY_PROFILE.md)), the self-attested setup record ([FORMS/PROJECT_SETUP_RECORD.json](FORMS/PROJECT_SETUP_RECORD.json)) and the product release notes ([FORMS/PRODUCT_RELEASE_NOTES.md](FORMS/PRODUCT_RELEASE_NOTES.md)).
- Lessons ([FORMS/LESSON_ENTRY.md](FORMS/LESSON_ENTRY.md)), the memory index and the resume point ([FORMS/MEMORY_INDEX.md](FORMS/MEMORY_INDEX.md), [FORMS/RESUME_POINT.md](FORMS/RESUME_POINT.md)).

A handover, and every important task result, contains the committed SHA or tree, the tests and CI links, the devil's advocate's disposition and the deployed revision where relevant. At a compaction or a task handover, persist the current goal, next action, pending test job, SHA or tree, unsettled findings, blockers and outstanding costs.

## Interfaces

| Function | This function gives | This function receives | Boundary |
|---|---|---|---|
| Project owner | Status, blockers, weekly cost actuals and the "Waiting on you" queue | The standing mandate, the ratified brief and decisions | A receipt is not acceptance, and an agent-written or repository-held "approved" is not authority |
| Billing owner (finance) | The run-rate, actual-versus-budget and forecast report | The spending envelope, the approved cap and the provider's hard cap | An agent cannot raise a cap or approve its own limit |
| IT and cybersecurity (the security incident owner) | Scan snapshots, scanner status and urgent findings on deployed versions | Triage, incident ownership and waiver decisions | No model-written waiver is authoritative, and no unapproved production target is scanned |
| Support team, where there is one | Release notes, and notice before a release that changes what customers see or do | Concerns raised before rollout | The person who answers customers is told first ([CONTROL/RELEASE_ENFORCEMENT.md](CONTROL/RELEASE_ENFORCEMENT.md), S7) |
| On call, only where a response time is promised | Alerts that need a person now | Acknowledgement within the agreed time, then the back-up | A named person and a named back-up for every covered hour ([OPERATIONS/OBSERVABILITY_AND_RECOVERY.md](OPERATIONS/OBSERVABILITY_AND_RECOVERY.md), section 9) |
| Legal and compliance, where personal data is involved | The data-handling facts the project holds | Decisions on UK data protection duties | The playbook page is not legal advice ([SECURITY/UK_DATA_PROTECTION.md](SECURITY/UK_DATA_PROTECTION.md)) |

## Who decides conflicts

Inside the function, the lead decides reversible in-mandate engineering details, records them and informs the owner afterwards. A critical, reproducible devil's advocate finding blocks the affected release, and the lead cannot close it by summarising it away. Under the two-round limit a T1 finding or a critical finding needs the owner ([OPERATIONS/AGENT_TEAM_CONVENTIONS.md](OPERATIONS/AGENT_TEAM_CONVENTIONS.md), convention 17). The owner decides new product direction and any relaxation of trusted rules.

Between functions, and where a protected control is involved: if a page of this playbook conflicts with a protected project mandate or technical release policy, the protected policy governs the action, and a stronger existing project control is preserved. The control stands until the owner decides.
