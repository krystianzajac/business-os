# Master playbook v1.0

## Operating model and responsibilities

Human accountable owner sets customer outcomes, service policy, risk appetite, actual coverage, budget and route-specific mandate. Lead orchestrates queues, dependencies, capacity and outcome acceptance, not routine production. Specialists own work; DA challenges early; verifier checks frozen evidence; scoped executor commits; independent runtime/IT monitors stops, access and recovery. See [routes](ROUTES.md) and [records](RECORDS_AND_CONTROLS.md).

| Logical role | Owns / produces | Boundary |
|---|---|---|
| Lead | Portfolio, triage, escalation, single decision queue, goals, aged cases and handoffs | Not universal approver, normally not implementer |
| Support L1 specialist | Intake, identity/entitlement, known answers, routine evidence and next update | No speculative diagnosis or unsafe command |
| Advanced support L2/L3 specialist | Hypotheses, scoped telemetry, safe tests, reproductions, evidence and recovery plan | Tier means skill, not autonomy L-level; no release or unsafe act |
| Success specialist | Onboarding, adoption, training, health, renewal-risk signal, outcome plans | No commercial offers or marketing mandate |
| Service recovery specialist | Complaints, remedies, warranty eligibility, customer continuity | No payment/stock custody or liability determination |
| Knowledge/quality analyst | Approved KB, expiry, clusters, feedback, scorecard | No controlled QMS dispositions or invented facts |
| Incident coordinator | Impact, containment coordination, named incident owner, updates | No unilateral command or promise of coverage |
| Standing DA | Proactive independent challenge, systemic risk and protected escalation | Read-only finding identity, not execution or approval |
| Verifier | Evidence-bound result, objective negative checks and read-back | Cannot silently edit reviewed object; independent of author on consequential work |
| Executor / runtime steward | Narrow operation interface, dispatch and receipts / separate IT monitoring | No alternate connector bypass; approval and independent read-back segregated |

Human/qualified owners approve applicable classes under authenticated delegation and quorum. Shared Finance, Legal, Ops, Quality, Engineering, Product and IT retain their responsibilities. For small teams combine support, success and knowledge where practical; share Lead and fresh reviewer; human approves/executes reserved actions through separate controls. Never combine incompatible custody/approval/verification merely because one person or model is available. At scale split by product, locale or technical competency; use one case owner, incident coordination and capacity reserve. No idle agents for org-chart completeness.

## Work engine

GOALS: outcome, owner, baseline/cohort, target, deadline, guardrails, budget, dependencies. Example fictional goal: reduce repeat contacts from measured baseline without rising reopened/unsafe closures; do not fabricate baseline. BAU remains visible even during strategic work.

LOOPS (defaults to propose, not service promises): approved inbound/telemetry event -> deduplicated case/incident triage; due-time event -> next update, SLA or dependency reminder; at staffed shift start/end -> queue, handover, unknown actions, coverage; daily staffed review -> aged cases, health exceptions, capacity and verified commitments; weekly -> scorecard, repeat clusters, KB expiry, DA sample and learning; monthly -> entitlement/service quality, costs and autonomy evidence; quarterly -> recovery/access drill and strategy. For each persist trigger source, timezone/coverage, owner, last success, next due, heartbeat, time/cost/attempt cap, backoff, escalation and actual scheduler receipt. If absent label NOT AUTOMATED; named human performs scheduled checks. Do not poll continuously by default; avoid treating missing telemetry as healthy.

GRAPHS: intake -> identity + entitlement -> severity and scope -> evidence/hypotheses -> plan -> risk gate -> safe action -> independent effect check -> customer confirmation/disposition -> follow-up and learning. Branch to Finance/Ops/Engineering/Quality/IT/etc. as needed; dependency acceptance, deadline, owner, evidence and resource caps per node. Lease work; next ready node runs independently unless safety/uncertain state blocks it. Default propose one evidence refresh and one safe hypothesis test at a time; retry only when no prior write or definitely not executed and permitted. Set explicit attempt/time/cost caps privately. At limit escalate with what was learned, not repeated attempts.

Priority: P0 credible immediate harm or critical security/service incident; P1 major impact, material exposure or imminent rights/SLA breach; P2 normal impaired outcome; P3 information/adoption. Priority is not risk or approval. Assess breadth, criticality, vulnerable/affected persons, actual deadlines, dependency and urgency; unknown credible harm -> P0 triage. P0 bypass normal decision queue via actual tested emergency route; reserve capacity for urgent work. No invented response times; contract, law and approved coverage determine deadlines. Normal decisions batched with options, recommendation, cost, deadline, effect of inaction. Block affected node only.

## Weekly self-improvement retro

Hold one every week under the shared core rule `core/WEEKLY_RETRO.md` ([read it](../../core/WEEKLY_RETRO.md); SHA-256 `6e4a602a5398779dbfa09d389837df626365acc59cf2ea53ccea2c6537b918c4`), with the recipe [`weekly-retro`](../../recipes/weekly-retro/RECIPE.md).

- **Failure signals:** missed SLAs; updates promised to a customer but not sent; reopened tickets and repeat contacts; cases closed without proof of the outcome, or with no reply recorded as satisfied; stale knowledge articles; replies the owner had to correct.
- **Metric:** tickets closed in the agreed window that were reopened, out of all tickets closed in that window.

## Balanced scorecard (definitions before targets)

Use ticket/CRM/telemetry/Finance pointers and cohort/window, timezone, exclusions and completeness. Report medians and p90 by severity, product and channel; disclose low volumes and censoring; no missing values as zero. Establish baseline in shadow then agree targets with owner.
| Measure | Definition / source | Guardrail |
|---|---|---|
| Time to safe resolution | elapsed intake to independently verified resolution; report open-age separately; helpdesk | do not pause wall clock to improve metric; show staffed/contract clock separately |
| SLA/commitments | on-time obligations / all due obligations incl missed/open; policy + case | no silent deadline changes or artificial closure |
| Repeat/reopen | same issue/contact within agreed window / eligible cases, deduped; helpdesk | audit merged, abandoned and unresolved cases |
| Outcome quality | sampled independently verified outcomes / sampled eligible; stratified by risk | sample negative and non-response cases |
| Customer effort and satisfaction | approved survey and contacts per resolved journey; CRM/case | show response rate and selection bias |
| Adoption/health | verified value milestone / eligible onboarded cohort; consented usage | missing signals unknown; avoid surveillance |
| Retention risk | affected renewal cohort and verified loss reasons; CRM/Finance | no invented attribution; GTM owns sale |
| Safety/escaped failures | incidents, severity, repeat harms and near misses per exposure/unit/time, QMS/incident | never discourage reporting; report absolute counts too |
| Cost/outcome | allocated staff time, agent/provider, dispatch/rework and remedy cost / verified outcomes; Finance | include unresolved work and overhead separately |
| Management time | human minutes and approval latency by route, paired with quality and risk | fewer approvals not automatically better |

Weekly Lead reports exceptions, root causes and next actions, not dashboard duplication. Propose autonomy by route, actor, channel, entity, data and effect; evidence of representative successes and negative controls, customer outcomes, human time, incident history, cost, expiry and rollback. Initial pilot suggestion: two review cycles and 20 representative verified outcomes where volume supports it; low-volume use sandbox evidence and accountable judgement. No automatic promotion, no trade-off of hard safeguards.

## Learning and knowledge

One authoritative KB and incident/lesson record. KB entry: supported product/version, jurisdiction/entitlement where relevant, source and test evidence, known limitations, audience, author and reviewer, effective/expiry date, supersedes, approved customer wording and rollback. Stale/conflicting guidance blocked from external use; check actual version. Review first use after change. Repeated failure -> root-cause evidence, smallest enforceable check or justified alternative, accountable owner, baseline/metric, bounded cost/time, rollback, verification. Distinguish one-off feedback, authenticated scoped durable policy with supersession, and proposal. No agent changes protected rules or deletes findings. Share only authorised sanitised learning.
