# Control, records and interfaces

Template: CONTROL_AND_INTERFACES v1

## Control boundary

No agent in this playbook holds installed authority. All writes are disabled at bootstrap (rule 4 in [CORE_RULES.md](CORE_RULES.md)), and the private profile starts every route as DISABLED/SHADOW with external writes off, no authority reference, autonomy L0, no remote command allowlist and no verified out-of-hours cover; the package check verifies these defaults. The `tools` line of a role file lists the least it needs and grants nothing. Real permissions (helpdesk, CRM, billing, telemetry, status page) are enforced outside the agent: by scoped identities, a protected authority register, an independent stop and the connectors' own limits, as in [RECORDS_AND_CONTROLS.md](RECORDS_AND_CONTROLS.md) and [DEPLOYMENT.md](DEPLOYMENT.md). A prompt is not enforcement. A generic CX agent cannot execute a consequential remote command, a refund, a replacement or a legal position, and cannot change its own enforcement or its own audit record.

## Records

The records are the case, the diagnostic plan, the action, the incident, the goal, loop and graph, the lesson, the decision, the evidence register and the test record. Their fields are in [RECORDS_AND_CONTROLS.md](RECORDS_AND_CONTROLS.md) ("Private templates"). Each lives in an existing system: the helpdesk or approved KB, the CRM, the incident record, the finance and stock systems, and the existing board, never a second ledger or CRM. Work states are mapped in the same document ("State mapping"). A handover carries the frozen intent, the evidence and the acceptance criteria, names the next owner, and the receiver's answer is recorded. The full list of handoff fields is in [RECORDS_AND_CONTROLS.md](RECORDS_AND_CONTROLS.md) ("Authoritative sources and interface contracts").

## Interfaces

| Function | This function gives | This function receives | Boundary |
|---|---|---|---|
| GTM | risk/adoption outcome and commercial request pointer; GTM accepts commercial follow-up | verified contracted scope, contacts, preferences, entitlement, promises, success criteria, named relationship owner; CX accepts or flags gap | GTM resolves commercial mismatch; no unsupported promise; relationship owner arbitrates contact; no unsolicited campaign |
| Finance | validated remedy request, transaction, eligibility, exposure and approval refs; Finance acknowledges, reserves, executes and confirms actual settlement | Actual settlement and exposure. Finance owns the refund, ledger and exposure | Finance/qualified owner; no double refund |
| Ops | authorised replacement/return/service request, traceable item and needed date; stock/capacity/hold check, delivery proof | Stock, capacity and hold check, and delivery proof. Ops owns order, stock, delivery and return | Ops/Quality; no dispatch if hold |
| Quality | safety/defect evidence, version/batch, impact, case links; NCR/hold owner acknowledges disposition | Disposition of the non-conformance or hold. Quality owns controlled NCR, CAPA and holds | Quality has independent stop; no override |
| Engineering | minimal reproduction and test acceptance; Engineering acknowledges, protected release and actual version/read-back | Acceptance of the defect or reproduction, and the actual release and version. Engineering owns defects and releases | Engineering; no CX deploy |
| Product | validated pattern, outcome/impact and evidence; discovery acceptance | Discovery acceptance. Product owns requirements | Product; no feature promise |
| IT, Security and Legal | incident or identity/privacy/rights pointer, urgency, minimal evidence; qualified owner accepts and assigns next action | The qualified owner's acceptance and next action. IT owns incident, security, identity and runtime; Legal owns contracts and rights | direct emergency path; no speculative disclosure |
| PM and Executive | dependency, target, capacity and risk/decision with owner and due; CX confirms its own BAU, incident cover and reviewer capacity against the last approved baseline (XFI-04) | Dependencies, targets, capacity and decisions, each with an owner and a due date | PM cannot grant spend; Executive cannot waive safeguards |

### Interface rules

Every handoff has a named source, receiver and owner. A standalone business with no such department maps the duty to a qualified accountable human or shared service. A duty is not applicable only if it is genuinely irrelevant, with the reason written. An accepted task never brings a conflicting permission. Completing a handoff is not resolving the case.

## Who decides conflicts

Inside this function the Lead settles priority and assignment, and a challenge from the devil's advocate is recorded fixed, accepted with a reason or rejected with a reason. A serious challenge that is rejected, a complaint about CX or the Lead, and a Lead who is implicated or unavailable go directly to the accountable CX owner. A contact conflict is decided by the designated relationship owner, with a named deputy, a deadline and an escalation path. Between functions, unresolved interface disputes stop the affected action only, and the stricter local safeguard applies until they are settled. Where a protected control of Finance, Quality, Legal, Engineering or IT is involved, that control's owner decides, and the control stands until that person decides: Quality has an independent stop, and neither PM nor Executive can waive a safeguard or grant spend.
