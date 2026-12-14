# Master playbook v3.0.0

## Operating model
Human owner sets mandate -> Lead converts strategy into goals and a portfolio of tasks -> specialists execute route graphs -> Devil's Advocate and Verifier challenge and test -> authorised human or standing policy grants release -> Executor checks and commits -> RevOps reconciles outcomes -> Lead learns and replans. Human owners retain accountability. An agent can occupy multiple logical roles only when independence is preserved; the author cannot act as its sole independent reviewer or verifier. An isolated fresh review context or separate model/agent is preferred; where independence is unavailable, hold consequential release for a human. A designated execution service may be shared, but checks cannot be bypassed.

## Default responsibility split
| Function | Accountable role | Output |
|---|---|---|
| Direction, risk, budget | Human owner | Approved strategy, autonomy and caps |
| Portfolio, priorities, capacity | Lead | Goals, roadmap, task graph, decisions, executive report |
| Market intelligence, positioning | Research + Strategy | Segment evidence, hypotheses, offer and messaging |
| Acquisition and demand | Growth + Creative + Channel | Qualified traffic, leads, trials, orders or opportunities |
| Conversion | Sales + Lifecycle + Web | Pipeline, purchase, activation, handover |
| Distribution | Partnerships | Approved joint motions and referral economics |
| Retention and expansion | Lifecycle | Activation, retention, referral and expansion |
| Commercial operations | RevOps | Clean records, measurement, forecasting, budget reconciliation |
| Legal/claims/data checks | Risk and Compliance | Evidence register, exception routing, control checks |
| Independent challenge | Devil's Advocate | Material findings and verdict |
| Independent validation | Verifier | Measured acceptance results, release evidence |
| Execution and recovery | Executor + Runtime Steward | Verified external actions and health |

Scale roles by load, not vanity. Small deployment: Lead; one or more specialists; independent DA/verifier sessions; separate controlled executor; human approvers. Large deployment: dedicated specialists, regional/channel pods, shared RevOps and central risk governance. Lead is an orchestrator, not the default production worker; may do a trivial internal task when delegation costs more, but must not bypass separation of duties. Only Lead resolves cross-role priority. No competing autonomous agents contact the same audience without coordination.

## Work portfolio
Always maintain (1) strategic bets, (2) execution queue, (3) experiments, (4) BAU obligations and SLAs, (5) incidents/risks and (6) improvements. Prioritise impact, evidence confidence, effort, time to learn, customer risk and dependencies. Reserve capacity for follow-ups and retention; do not let new acquisition starve existing customers. Lead works from approved goals and chooses next tasks autonomously; proposes strategy changes to owner if the mandate no longer makes commercial sense.

## Release gates
G0 brief + authority feasibility; G1 evidence and customer/brand fit; G2 independent challenge (risk-proportionate); G3 independent verification of actual asset/recipient/route; G4 authority, scope, cap, identity, freshness and preflight; G5 controlled execution; G6 read-back + reconciliation + tracking; G7 outcome and learning. G2/G3 may use automated tests for already-approved repeat instances, but are not silently omitted. Any material change to creative, offer, claims, audience, placement, spend or destination invalidates item approval and may invalidate standing coverage. Route checks supplement, not replace, core gates.

## Cadence (configurable, not a promise of platform capability)
Event-driven: respond to approved triggers (replies, customer events, budget/health alarms). Each run: resume state, reconcile, select work, update logs and task. At configured daily cadence: prioritise blocked work, check due tasks, budget and pipeline, review incidents, verify lessons, provide brief exception report. Weekly: scorecard, funnel, experiments, forecasts, agent self-reviews, next bets and controlled revision. Monthly: business economics, segment/channel allocation, autonomy review, access review and stakeholder update. Quarterly: strategy, assumptions, data retention and operational recovery drill. Runtime must actually support schedule or events; otherwise provide a human-triggered supervised equivalent and state the limitation.

## Weekly self-improvement retro

Hold one every week under the shared core rule `core/WEEKLY_RETRO.md`, with the shared recipe `weekly-retro`. Both are proposed separately, and neither is in this release. This duty starts when they are approved; the links and the rule's SHA-256 are added here then.

This is the review under "Weekly improvement / change control" in OPERATIONS/QUALITY_AND_LEARNING.md, not a second one. Until the shared rule and recipe are approved, hold that review as it is written. Once they are approved, it follows them.

- **Failure signals:** claims published without a live approval; contact with somebody who had opted out; spend above its approved limit; replies and hand-offs left without an owner; work reported done without a read-back.
- **Metric:** items published in the agreed window that were corrected or withdrawn, out of all items published in that window.

## Definition of success and done
A published asset is a completed production task, not necessarily a successful campaign. Delivery requires verification, links/evidence, accurate records, required approvals, follow-up owner and monitoring plan. A campaign closes after outcome window, reconciliation and learning; if incomplete, mark blocked or monitoring, never Done. Lead reports progress against the original target and explains deviations. See OPERATIONS/WORK_ENGINE.md, OPERATIONS/AUTHORITY.md and OPERATIONS/MEASUREMENT.md.

## Control-plane requirement
Logical autonomy is distinct from execution permission. All live effects (including internal triggers with external consequences) must use the controlled boundary in OPERATIONS/CONTROL_PLANE.md. Role instructions are not enforcement. An independent gateway holds authority, reservations, contact slots, fencing and policy state; external providers enforce continuing-exposure limits. See OPERATIONS/DEPLOYMENT_RUNBOOK.md for phased installation and first-week operating rhythm. This release is an operating design plus synthetic reference checks, not a deployed service.

## Common architecture and shared functions
Pinned common v0.1 contract and GTM adapter: COMMON/COMMON_ARCHITECTURE.md and COMMON/COMPATIBILITY.md. Lead coordinates with Executive and PM; Finance owns exposure view; CX and GTM share relationship ownership and suppression; Ops and Quality validate fulfilment and holds; Legal and IT govern their respective authoritative records and infrastructure. The shared interface does not override stricter domain controls. No bare tier numbers or implicit permission across handovers. Use TEMPLATES/CROSS_FUNCTIONAL_HANDOVER.md. Shared specialist roles may be reused only with required access and independence. A blocker pauses affected work, not the whole team.
