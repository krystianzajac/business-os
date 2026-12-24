# Operational record templates

Copy into the private task system; IDs are placeholders. Never paste secrets, private contacts or customer records into a shared playbook. Use references to restricted source records. Every record has business ID, record ID, timestamp/time zone, owner, version and evidence links where applicable.

## Goal / strategy brief
Outcome | segment / buyer / user | baseline | metric definition | target and deadline | why this matters | hypothesis | dependencies / capacity | budget and limits | guardrails | human approval | review cadence | status / actual.

## Task card
Goal ID | route | actor | owner | due / SLA | priority | tier / autonomy | dependencies | input revisions and comments | acceptance criteria | lessons | artifact version/hash | checks | approval ID | state | lease / next check | output | next action.

## Hand-off
Lessons checked: [IDs and actual changes]
Principles used: [principle and concrete application]
Task, current version and restricted links; what changed; acceptance evidence; known limitations; reviewer/verifier verdict and findings; authority state (not implied by review); decision needed, owner and due; follow-up.

## Approval / standing mandate
Authorised approver identity / role and authenticated record | policy version | business / route / channel / actor / allowed destinations | risk ceiling / autonomy | exact artifact hash or bounded template/variant rule | audience and jurisdiction | permitted claims / offers | legal review references | per-action/day/period/total limits | effective and expiry time | required checks | revocation/rollback | status. Omitted boundary is not permission.

## Claims entry
Claim ID | exact wording | evidence / date / source owner | qualifiers | context / audience / geography | approved surfaces | rights | reviewer | authorised approver | expiry | status | live usage inventory and sweep owner.

## Experiment brief / result
Goal | hypothesis | cohort | baseline | primary metric/guardrails | sample rationale | randomisation / control | planned duration and cost | stop rules | eligibility and tracking | owner and approval | actual data and costs | uncertainty | limitations | decision / next action.

## Action ledger
Action ID / idempotency key | task | immutable payload hash | actual actor / destination | policy and approval | lease/fencing token | cap reservation | preflight results | intent timestamp | commit state | external ID | read-back | cost reconciliation | incident if ambiguous | follow-up. Store sensitive fields in restricted ledger.

## Buyer reaction
Date | what was said or shown to the buyer (price, message, offer or feature) | how they reacted, in their words only if verbatim | source record | buyer type | recorded by | confirmed by. Private. A real reaction outranks a simulated one in the [buyer lens check](../../../recipes/buyer-lens-check/RECIPE.md). Never invent one, and keep the buyer's name in the approved system, not here.

## Meeting / reply handover
Source record | summary / qualification | decisions | owner | actions / deadlines | eligibility or consent status | acknowledgement | next follow-up. Keep personal details in approved system.

## DA finding / verification
Scope and artifact hash | independence | severity | observation / evidence | business or safety consequence | required remediation | test ID and result | verdict PASS/FAIL/BLOCKED/NOT_APPLICABLE | owner / due | retest proof | residual limitations.

## Lesson / change proposal
Incident or feedback ID | evidence | root cause | affected role/route | proposed rule/test | owner | risk tier | success measure | test and proof | approval | version | rollback | status (OPEN, TESTING, CLOSED, NO_CHANGE, RETIRED) | closure reason.

## Weekly review / executive report
Goals actual vs target / trend and confidence | funnel and forecast | spend/cost and economics | experiment results and next bets | customer/operational guardrails | SLA and handovers | incidents and repeated lessons | autonomy changes proposed | decisions needed with deadline/recommendation | planned work next week | accountable owners.

## Incident / launch record
Incident: detected at, affected business/action/channel, severity, known vs unknown impact, stopped scope, evidence, owner notified, containment, remedial tests, authority to resume, lesson. Launch: profile/version, capabilities and actor evidence, route tests, autonomy/caps/expiry, independent verification, human sign-off, rollback/kill switch, monitoring and limitations.

## Extended control records (required for live routes)
Approval: EXACT / STANDING | operation class | canonical full-envelope hash / immutable manifest rows | one-use key or finite use/frequency cap | policy epoch | allowed substitutions | validity interval | exposure ceilings and applicable currency | approval/revocation record. Review evidence: immutable operation hash | author, DA and verifier execution-context IDs | primary evidence links | verdict time/expiry | finding closure and retest. Action: canonical envelope reference | approval use / contact slot | global and subordinate exposure reservations | dispatch state | provider idempotency support | current epoch/fence | final read-back or UNKNOWN | reconciliation evidence. Contact coordination: scoped identity key | consent purpose/channel | current journey and owner | pending/unknown slots | suppression and frequency decision | last event time. Exposure: cap hierarchy | realised cost | open worst-case commitment | unconverted reservations | source freshness | provider-side bound/end time | currency/fees assumptions | reconciliation owner. Restore: new epoch | independent current authority/suppression source | provider reconciliation | unresolved actions | signed clearance.

For cross-functional handovers, shared state and evidence level records, use FORMS/CROSS_FUNCTIONAL_HANDOVER.md; retain the existing GTM task/approval/action record and link by immutable ID. Shared semantic classification and receiver assessment do not replace the local tier.
