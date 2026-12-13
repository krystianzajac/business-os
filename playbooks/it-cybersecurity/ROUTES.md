# IT routes v1.0.0

Every route: identify entity, environment, system of record and owner -> check your effective identity, current policy epoch, revocations and authority -> prepare with evidence pointers -> challenge early if novel or consequential -> freeze the exact change -> independent verification for I3 -> authorised dispatch -> independent read-back (provider audit log, identity provider, actual denial) -> record, monitor, learn. If evidence is missing, hold the item with owner and due date. No route is enabled by this document. Unknown outcomes are held and reconciled; no blind retries.

## IT01 Asset, software and SaaS inventory
Trigger: scheduled sync, procurement handoff from Ops, new connector, discovery finding. Reconcile existing sources (device management, cloud accounts, SaaS admin consoles, finance subscriptions, repository list) into the existing inventory; don't create a second register. Record owner, entity, environment, data classification, identity type, protection status and support end date. Unknown owner or shadow IT becomes an exception, not a deletion. Warranty, service contract and support end dates are kept on the device row and feed the yearly refresh plan. I0 to I1; read scopes only.

Templates: [Asset and SaaS register](templates/ASSET_AND_SAAS_REGISTER.md).

## IT02 Human identity and access lifecycle
Trigger: authenticated People event (joiner, mover, leaver) or access request. People owns employment facts; the requester's manager or record owner approves business need; IT provisions through the identity provider. Leavers: revoke on the effective date, including tokens, sessions, devices and shared-secret rotations, verified by denial. Movers lose old access before gaining new. Human account suspension or deletion is HUMAN_EXECUTED or SUPERVISED exact, never a standing agent action, except the containment allowlist cannot touch human accounts at all. Periodic access review samples by risk; the reviewer isn't the grantee.

Templates: [Joiner, mover, leaver access checklist](templates/JOINER_MOVER_LEAVER_CHECKLIST.md); [quarterly access review](templates/QUARTERLY_ACCESS_REVIEW.md).

## IT03 Agent identity and credential lifecycle (central route)
Onboard: the functional Lead proves eligibility and the needed scope; the credential owner approves against issuance policy; IT provisions a dedicated service identity per agent runtime (for example a narrowly installed app identity per agent), with an attributable git and commit identity. Tokens are short-lived, issued by a broker or issuer agents can't modify, and down-scoped per repository or resource and per permission. The broker refuses any fallback to human or shared credentials and rejects callers whose identity doesn't match the requested token. Before first use run the ten credential isolation tests, CI-01 to CI-10, in the actual execution context: canary denial for foreign paths, wrong-resource denial, fail-closed on expiry, and revocation followed by a verified authentication failure. The ten tests and their expected results are in [templates/AGENT_CREDENTIAL_ISSUANCE_RECORD.md](templates/AGENT_CREDENTIAL_ISSUANCE_RECORD.md), section 5. Record "transport isolated" separately from "host isolated".
Renew: same identity, same or narrower scope, I1. Any widening is a new I3 request with exact human approval by someone other than the requester.
Revoke: on retirement, role change, suspected exposure or owner decision. Revoke at the issuer, reconcile cached tokens and queued work, record provider revocation latency.
Suspected exposure (an agent can reach a credential it wasn't issued): stop affected access, don't use or inspect the credential, notify the credential owner, open IT07, review authorised audit records, rotate where warranted, retest before restart.

Templates: [Agent credential issuance record](templates/AGENT_CREDENTIAL_ISSUANCE_RECORD.md) (wraps `recipes/onboard-agent-identity/`); [joiner, mover, leaver access checklist](templates/JOINER_MOVER_LEAVER_CHECKLIST.md) (agent onboard, role change, retirement); [quarterly access review](templates/QUARTERLY_ACCESS_REVIEW.md).

## IT04 Secrets and key custody
Secrets live in the approved secret store, injected at runtime, never printed. Signing and root keys stay with the credential owner or an isolated issuer. Rotation on schedule, on exposure and on leaver events touching shared secrets. Secret scanning on repositories and logs; a finding is IT07, and the fix is rotation, not history rewriting alone. Direct key custody by an agent is a non-consequential pilot only.

Templates: [Agent credential issuance record](templates/AGENT_CREDENTIAL_ISSUANCE_RECORD.md) (custody, rotation log); [security incident runbook](templates/SECURITY_INCIDENT_RUNBOOK.md) (secret findings).

## IT05 Baseline, patching, vulnerabilities and protection
Configuration baselines for endpoints, cloud, SaaS and repositories. Repository and CI protection (required review, required checks, no force push to protected branches, restricted workflow permissions, environment protection) is checked as inventory monthly and on change; missing protection blocks any route that cites it as a boundary. Patching runs in rings with rollback; emergency patching of an actively exploited issue may use a standing mandate for the tested ring only. Vulnerability findings are triaged by exploitability and exposure, owner and SLA set by the security owner. Authorised testing only, under an exact scope (targets, window, techniques, stop contact, data handling); no third-party systems without their permission.

**Office and endpoint baseline.** The owner sets a short list of standards: equipment catalogue, device set-up image, no local admin by default, endpoint files and spares, home and remote access, network segments and guest Wi-Fi, internet redundancy, telephone numbers, email signature, and our equipment at other people's sites. IT reads the real state back, monthly for network and admin rights, quarterly for the rest, and raises each gap. Changes follow their own approval.

**Security tests and disclosure.** Yearly, and before a major launch, plan a test around one question, with a signed scope, and close findings only after a retest. Keep a public route for outside researchers, with a person who reads it. Whether to pay for reports (a bug bounty) is a yearly owner decision.

Templates: [Cyber Essentials readiness checklist (UK)](templates/CYBER_ESSENTIALS_READINESS.md); [asset and SaaS register](templates/ASSET_AND_SAAS_REGISTER.md) (protection read-back); [office and endpoint baseline](templates/OFFICE_AND_ENDPOINT_BASELINE.md); [security test and vulnerability disclosure](templates/SECURITY_TEST_AND_DISCLOSURE.md).

## IT06 Observability, agent runtime, scheduler, watchdog and cost
Collect security and audit logs to a store agents can append to but not alter. Monitor agent identities for unusual scope use, denial spikes, new destinations and cost. The watchdog runs outside the agents it watches, checks useful progress and missed loops, and alerts out of band. Schedulers are real or the loop is NOT AUTOMATED. Provider failover only between approved providers whose terms, data policy and capability were checked; never switch accounts silently. Cost caps are native provider limits where possible; an agent counter isn't a cap. Logs keep minimum necessary data, with retention set by the data steward. An agent runtime upgrade follows the shared recipe [agent-runtime-upgrade](../../recipes/agent-runtime-upgrade/RECIPE.md): real topology first, a restart hand-off outside the agent, a migration gate, recovery material outside the installation, a verifier scheduled before the stop, and completion only on a live read-back.

**Machine health.** Every machine that agents run on, whoever owns it, reports to a named owner: free disk on each volume in use, and memory pressure, each with the time it was read. The owner sets a low floor and a fastest acceptable fall for both, early enough to act before work fails; crossing either alerts out of band. A missing, unreadable or late reading is unknown, and unknown alerts: it is never fine. Something off the machine (another machine, a service or a person) notices a late or missing reading, because a machine that has failed cannot report it. Heavy work, in every function, checks both before it starts and while it runs, stops itself at a stop floor, and its stop or refusal to start is reported to the owner. On a shared machine one heavy job runs at a time, whichever function it belongs to. The order is alert, then stop, then failure: the stop floor is below the alert floor, and both are well above the point where work fails. An alert grants nothing: nobody deletes what they did not create or restarts a machine because of it (restart stays M1). The operating system's own figures are enough, on any system; in a team without agents or tools, a person reads them on a set schedule and records figures, time and name. Where nothing is installed or nobody reads them, the machine is `NOT_AUTOMATED` and a visible gap in the register, with an owner and a date. Reference check: none adopted yet.

Templates: [Asset and SaaS register](templates/ASSET_AND_SAAS_REGISTER.md) (agent runtime, scheduler, watchdog, machine health and cost columns).

## IT07 Security incident and cyber containment
Trigger: alert, report, exposure finding, supplier notice, a Customer experience case, DA or any agent. Open one incident record; notify the commander and deputy through the out-of-band channel. IT triages scope and severity, preserves evidence, and contains within XFI-02. Standing allowlist (CONTROLLED_AUTONOMOUS once qualified): revoke or suspend a token or identity IT issued to an agent, pause a route, isolate an agent host or container, block a known malicious destination at an IT-administered control. Each action must be reversible, rate-limited, logged, notified and must not remove the last break-glass path. Everything else (human accounts, production shutdown, data deletion, wiping, customer-facing service suspension, external notification) needs exact human authority. Report containment exactly: "connector stopped at 10:02" is not "orders contained". Legal decides reporting and disclosure with the security owner; CX owns customer messages. False positive: restore through a human-approved reversal, record cost, tune the detector without disabling prevention. Closure needs root cause, evidence, lesson and verified remediation.

Templates: [Security incident runbook](templates/SECURITY_INCIDENT_RUNBOOK.md); [tabletop exercise script](templates/TABLETOP_EXERCISE_SCRIPT.md).

## IT08 Backup, restore, continuity and recovery
Backups are immutable or held under an identity the protected systems can't reach, encrypted, tested by restore. Recovery objectives per system are owner decisions. Restore is I3: restore data, never old authority. After any restore, apply current revocations, policy epoch and leases before anything resumes; stale tokens, approvals and schedules stay dead. Continuity plan names manual fallbacks for each critical system and the out-of-band contact path. Drill quarterly; a restore not drilled is unknown.

Templates: [Backup and restore test record](templates/BACKUP_RESTORE_TEST_RECORD.md); [tabletop exercise script](templates/TABLETOP_EXERCISE_SCRIPT.md) (scenario B).

## IT09 Supplier, SaaS and model-provider security
Before connecting a supplier, SaaS tool or model provider: entity and contract owner, data classification allowed, processing location, retention, training use, sub-processors, terms on automation, security evidence, exit plan. Legal reviews terms; Finance reserves spend; the security owner approves providers for sensitive data. Model choice follows measured accepted outcomes and cost within approved providers.

**Tool lifecycle.** Every tool, free ones included, is compared with what we already have, approved before use, given an owner and a one-page guide, checked monthly for licences, reviewed for value before renewal, and retired on purpose. Single sign-on is expected; an exception is recorded and goes on the leaver list. Tier-one tools need a written service level or an accepted gap.

Templates: [Supplier and model-provider security questionnaire](templates/SUPPLIER_MODEL_PROVIDER_QUESTIONNAIRE.md); [asset and SaaS register](templates/ASSET_AND_SAAS_REGISTER.md) (supplier and terms columns); [tool lifecycle record](templates/TOOL_LIFECYCLE_RECORD.md).

## IT10 Data governance and access-controlled knowledge search
The data steward runs classification and retention as a shared service. Knowledge search must enforce the source system's access rights at query time; no indexing of records the caller can't read, no cross-entity index. Record owners decide access. Retention and deletion follow the schedule, with legal holds from Legal; deletion is I3 and logged. Data leaving the business follows the classification and owner approval.

Templates: [Quarterly access review](templates/QUARTERLY_ACCESS_REVIEW.md) (knowledge search lines); [asset and SaaS register](templates/ASSET_AND_SAAS_REGISTER.md) (classification column).

## IT11 Service desk, tools help and awareness
Trigger: an internal request, a joiner, the monthly review or the quarterly awareness date. One intake with an owner, cover hours and reply targets. Verify the requester through the identity provider before anything touching access; a possible incident leaves for IT07 at once. Remote help needs the user's consent in each session. Repeats are fixed at the cause, written into a guide or taught. Each quarter runs one short awareness topic chosen from evidence, with a check that people can do it; People keeps the training record, Legal checks data protection content, and phishing simulation stays in module M2. I0 to I1; access and credential changes follow IT02 and IT03.

Templates: [Service desk and awareness programme](templates/SERVICE_DESK_AND_AWARENESS.md); [tool lifecycle record](templates/TOOL_LIFECYCLE_RECORD.md) (guides).

## IT12 System assurance and the yearly IT plan
Trigger: quarterly for tier-one systems, a major change, a plan to take card payments, or the budget calendar. Ask each evidence owner the same short questions about data protection, action logs, suspicious behaviour alerts, trade secret access, sector rules, design decisions, tests, performance, databases, card data and insurance, and, where we supply devices, about tampering, updates, test rigs, outages and certificates. IT records evidence; Engineering, Legal, Quality and Finance own their answers and the work. Unknown counts as a gap. Once a year the gaps, support end dates and growth needs become a costed one-year plan for the owner. I0 to I1; any resulting change, test or spend follows its own route.

Templates: [System assurance review and IT plan](templates/SYSTEM_ASSURANCE_AND_IT_PLAN.md); [asset and SaaS register](templates/ASSET_AND_SAAS_REGISTER.md) (tiers).

## Optional modules
M1 host reboot: off by default. Adopt Coding v6.10 principles: prove manual recovery first, then single-writer resume; preserve disk encryption; exact allowed command only, never broad admin; host-wide quiescence of every writer on the host; rate limits and blackout windows; supervisor outside the agent session; independent receipt after reboot. Owner-approved per host. Hosted platforms may not allow host operations at all; don't assume they do.
M2 phishing simulation and awareness: People and Legal agree scope; no deception that harms trust or collects real credentials.
M3 security operations at scale: on-call rota, detection engineering, threat intelligence.
M4 data platform: specialist pipelines, lineage tooling, warehouse access control.
