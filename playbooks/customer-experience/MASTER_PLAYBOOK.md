# Master playbook v1.2.0-rc.1

Template: MASTER_PLAYBOOK v1

## Scope

Human accountable owner sets customer outcomes, service policy, risk appetite, actual coverage, budget and route-specific mandate. Lead orchestrates queues, dependencies, capacity and outcome acceptance, not routine production. Specialists own work; DA challenges early; verifier checks frozen evidence; scoped executor commits; independent runtime/IT monitors stops, access and recovery. See [routes](ROUTES.md) and [records](RECORDS_AND_CONTROLS.md).

Customer experience owns post-sale customer outcomes, not ticket volume. Optional: the model packs at the end of [ROUTES.md](ROUTES.md) (B2B, B2C, SaaS, IoT or physical, services) apply only to the kind of business that has them, and routes R3, R5, R10 and R11 apply only where the business does that work. Not done here, and owned elsewhere: reinventing the CRM, helpdesk, ERP, incident management, QMS or product analytics; replacing qualified emergency response; legal determinations; sales campaigns and the renewal or expansion offer (GTM); deploying software or firmware (Engineering); settlement and financial exposure (Finance); stock and dispatch (Ops); holds and controlled defect records (Quality).

Writing for people. For anything another person will read, follow the [copywriting recipe](../../recipes/copywriting/RECIPE.md); your brand book wins where they differ.

## Roles

| Role | Owns | Cannot do |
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
| Accountable CX owner | Sets customer outcomes, service policy, risk appetite, actual coverage, budget and route mandates. Approves the severity matrix, macro library and tone rules, complaint policy, health model, survey programme, route enablement and autonomy promotions | Waive safety, privacy or Finance controls, or approve a remedy on their own error |
| Relationship owner and contact policy owner (a named deputy) | Decides contact conflicts across CX, GTM and Finance within a deadline; applies and releases holds during complaints and disputes (XFI-06); checks holds before any GTM handover | Decide essential-notice eligibility (qualified owner) or suppress a notice the qualified owner has authorised |
| Qualified owners (essential-notice owner, incident owner and backup, communication owner, privacy and Legal owners, technical or safety owner) | Each decides the matter the title names, and the technical or safety owner executes or authorises any consequential remote action through protected controls (R3). Detail: [AGENTS/human-roles.md](AGENTS/human-roles.md) | Be replaced by an agent. Agents never act in these roles |
| Remedy register holders and the contracting owner | Holders grant remedies within the register's per-case, per-account and aggregate limits. The contracting owner approves the register and decides every remedy above a limit, refunds outside terms and contractual relief, with Legal where terms or rights are involved | Holders never grant a remedy on their own case or error |
| Complaint handler | A human independent of the cause; decides upheld, partly upheld or not upheld and sends final responses | Be involved in the cause |
| Devil's advocate | Challenges anything the team does, where a challenge is warranted | Approve or edit the work, or hold up sound work |

Human/qualified owners approve applicable classes under authenticated delegation and quorum. Shared Finance, Legal, Ops, Quality, Engineering, Product and IT retain their responsibilities. For small teams combine support, success and knowledge where practical; share Lead and fresh reviewer; human approves/executes reserved actions through separate controls. Never combine incompatible custody/approval/verification merely because one person or model is available. At scale split by product, locale or technical competency; use one case owner, incident coordination and capacity reserve. No idle agents for org-chart completeness.

## Risk, authority and modes

The five local classes and their crosswalk to the common semantic classes are written out in full in [RECORDS_AND_CONTROLS.md](RECORDS_AND_CONTROLS.md) ("Semantic crosswalk and route modes"), and that text stands. Summary: risk is the actual effect including aggregate and automation triggers, and unknown takes the stricter path. Risk, autonomy, execution mode and evidence are different things.

| Local class | Common class | Example | Candidate default after proof, and who decides |
|---|---|---|---|
| C0 | INTERNAL_LOW | A non-sensitive internal draft with no trigger | Scoped read and draft in L0, and internal writes with assessed triggers on an authorised route. Review: deterministic checks or the Lead |
| C1 | ROUTINE_BOUNDED | A verified approved service reply | L1 SUPERVISED exact, or L2 CONTROLLED_AUTONOMOUS bounded standing. Review: a combined reviewer for a new pattern, a tested deterministic repeat gate and DA samples |
| C2 | NEW_OR_CHANGED | Novel bounded advice | L1 exact. Eligible L3 only with independent enforcement and an explicitly earned narrow mandate. Review: early challenge and a fresh independent check |
| C3 | CONSEQUENTIAL | Sensitive telemetry, money, significant harm, an unsafe service change or a legal obligation | HUMAN_EXECUTED, or the downstream owner's protected route; sensitive read-only diagnostics may be independently scoped under approved policy, not generic writes. Review: independent DA, a separate verifier and a qualified or human decision as applicable |
| C4 | PROHIBITED | Unlawful disclosure, identity bypass, deception or an unsupported dangerous action | Prohibited in all modes. Stop and report |

Every route starts in SHADOW: all modes are DISABLED/SHADOW for writes at install. Limits the owner must choose (remedy limits, staffed hours and any response time promised) are named fields in the owner's private profile ([PROFILE.template.json](PROFILE.template.json)) and are asked in [BOOTSTRAP/FIRST_HOUR.md](BOOTSTRAP/FIRST_HOUR.md). This playbook suggests no policy for them.

## GOALS, LOOPS and GRAPHS

### The sequence

The Executive sets approved outcomes and limits -> the Lead turns them into GOALS and exception-driven LOOPS -> specialists plan GRAPHS -> the devil's advocate challenges material plans -> the verifier checks the frozen plan and result -> an authorised executor or person acts -> the result is read back from its source -> it is reconciled with the functions it affects -> the Lead measures, learns and adjusts the GOALS.

The accountable CX owner sets approved outcomes and limits. The Lead turns them into GOALS and into LOOPS that start on a due time or an event, and holds the one decision queue. Specialists plan the GRAPH on the existing board, one case owner for each case. The standing devil's advocate challenges each novel or consequential plan before the owner relies on it. The verifier checks the frozen plan and the result. A scoped executor, or a qualified human for reserved actions, acts. The result is read back from its source, and the Lead reconciles it with Finance, Ops, Engineering, Quality, Legal, IT and the other owners it affects. The Lead then measures, learns and adjusts the GOALS. Proof of a result is independently checked outcome evidence and an actual-state read-back, never a sent message or an accepted handoff (rule 12 in [CORE_RULES.md](CORE_RULES.md)).

**Capture before closing.** Before the Lead closes a piece of work, it asks: did we invent a process that is ours and hard to copy, such as a way of winning back an unhappy customer, a triage rule or a reply recipe? If so, the agent drafts an entry for the [Intangible Assets Register](https://github.com/krystianzajac/business-os/blob/main/templates/intangible-assets-register/INTANGIBLE_ASSETS_REGISTER.md) and the owner approves it. Legal checks the protection of each entry, and Finance reviews the cost-to-rebuild figures every quarter. The register is private. Its contents never go in a public repository.

### GOALS

Each GOAL records: approved outcome, owner, measure, baseline, target, deadline, limits it must not break, budget and review date.

GOALS: outcome, owner, baseline/cohort, target, deadline, guardrails, budget, dependencies. Example fictional goal: reduce repeat contacts from measured baseline without rising reopened/unsafe closures; do not fabricate baseline. BAU remains visible even during strategic work.

Fictional example (Fernhill, see [FORMS/README.md](FORMS/README.md)): reduce repeat contacts about invoice set-up. Owner: the CX lead. Baseline: Unknown, to be measured in shadow by a date the accountable CX owner sets. Target: set by the accountable CX owner after the baseline. Limit: no rise in reopened or unsafe closures. Records live on the existing board and in the helpdesk, never in a new tracker.

### LOOPS

Each LOOP records: owner, trigger, last success, next due, time and cost limit, number of attempts, who hears about a missed run, and the fallback.

| Loop | Trigger | What it checks | Result and who gets it | Automated, or NOT AUTOMATED and who starts it |
|---|---|---|---|---|
| Event triage | An approved inbound or telemetry event | Deduplicated case or incident triage | A triaged case with one case owner, in the Lead's queue | NOT AUTOMATED until a tested scheduler or event delivery exists. The named human on shift starts it |
| Due-time reminder | A due time on a case | The next update, SLA or dependency reminder | The case owner | NOT AUTOMATED. The Lead starts it |
| Shift start and end | Staffed shift start and end | Queue, handover, unknown actions and coverage | The next person on shift, with unknown actions first | NOT AUTOMATED. The Lead starts it |
| Daily staffed review | Every staffed day | Aged cases, health exceptions, capacity and verified commitments | The aged-case and breach list goes to the Lead | NOT AUTOMATED. The Lead starts it |
| Weekly review | Weekly | Scorecard, repeat clusters, KB expiry, DA sample and learning | The weekly exceptions digest goes to the accountable CX owner | NOT AUTOMATED. The Lead starts it |
| Monthly review | Monthly | Entitlement and service quality, costs and autonomy evidence | The accountable CX owner | NOT AUTOMATED. The Lead starts it |
| Quarterly drill and strategy | Quarterly | The recovery and access drill, and strategy | The accountable CX owner | NOT AUTOMATED. The Lead starts it |
| Weekly self-improvement retro | Weekly, once the shared rule and recipe are approved | The failure signals and the metric below | The Lead and the accountable CX owner | NOT AUTOMATED. The duty starts only when the shared rule and recipe are approved |

### Cadence defaults

LOOPS (defaults to propose, not service promises): approved inbound/telemetry event -> deduplicated case/incident triage; due-time event -> next update, SLA or dependency reminder; at staffed shift start/end -> queue, handover, unknown actions, coverage; daily staffed review -> aged cases, health exceptions, capacity and verified commitments; weekly -> scorecard, repeat clusters, KB expiry, DA sample and learning; monthly -> entitlement/service quality, costs and autonomy evidence; quarterly -> recovery/access drill and strategy. For each persist trigger source, timezone/coverage, owner, last success, next due, heartbeat, time/cost/attempt cap, backoff, escalation and actual scheduler receipt. If absent label NOT AUTOMATED; named human performs scheduled checks. Do not poll continuously by default; avoid treating missing telemetry as healthy.

### GRAPHS

Each step records: owner, what must come first, how it is accepted, deadline, limits, number of attempts and next action. Steps live on the existing board.

GRAPHS: intake -> identity + entitlement -> severity and scope -> evidence/hypotheses -> plan -> risk gate -> safe action -> independent effect check -> customer confirmation/disposition -> follow-up and learning.

Branch to Finance/Ops/Engineering/Quality/IT/etc. as needed; dependency acceptance, deadline, owner, evidence and resource caps per node. Lease work; next ready node runs independently unless safety/uncertain state blocks it. Default propose one evidence refresh and one safe hypothesis test at a time; retry only when no prior write or definitely not executed and permitted. Set explicit attempt/time/cost caps privately. At limit escalate with what was learned, not repeated attempts.

### First-week setup

1. **Goals.** The Lead proposes one to three GOALS from the owner's approved outcomes. The owner approves them. Done when each has an owner, a measure, and a baseline or a date to measure one.
2. **Loops.** The Lead sets up every loop in the table above. For each automated loop, run it once on time and once as a missed run, and check that the right person hears about the miss. Mark every other loop NOT AUTOMATED and name who starts it.
3. **Graphs.** Specialists put one GRAPH for each goal on the existing board. Done when every step has an owner and a way to accept it, and no step waits on itself.
4. **Dry run.** Take one real item through the whole sequence in SHADOW, with the challenge, the check and the read-back. Change nothing outside the workspace.
5. **Review.** The Lead shows the owner the goals, the loop states, the board and the dry run. The owner decides what may start.

The first goal area is repeat contacts and reopened cases, because the old goal example and the retro metric already name them. The first loops to set up are the daily staffed review and the shift start and end handover. The item for the dry run is one real ordinary support case (route R1) taken from the first-hour inventory, taken through challenge, check and read-back in SHADOW, with no message sent to the customer.

## Priorities and decision queue

Priority: P0 credible immediate harm or critical security/service incident; P1 major impact, material exposure or imminent rights/SLA breach; P2 normal impaired outcome; P3 information/adoption. Priority is not risk or approval. Assess breadth, criticality, vulnerable/affected persons, actual deadlines, dependency and urgency; unknown credible harm -> P0 triage. P0 bypass normal decision queue via actual tested emergency route; reserve capacity for urgent work. No invented response times; contract, law and approved coverage determine deadlines. Normal decisions batched with options, recommendation, cost, deadline, effect of inaction. Block affected node only.

One decision queue, held by the Lead. Each entry has the question, options, a recommendation, evidence, cost, the deadline and the effect of delay. Silence is never consent. The urgent path is the P0 route above, through the actual tested emergency route.

## Safe action protocol

The protocol is the one in [RECORDS_AND_CONTROLS.md](RECORDS_AND_CONTROLS.md) ("Authority and preflight" and "Write lifecycle"), which stands word for word. In order: (1) freeze the full intent, including destination, parameters, attachments, downstream triggers, exposure, review and authority (rule 8); (2) confirm identity, entitlement, purpose, current authority and limits (rule 2); (3) reserve use, contact slot, stock and worst-case financial exposure in the authoritative systems; (4) recheck revocation, stop, lease, limits and customer authority just before acting; (5) act once, through the scoped gateway or a human; (6) read back the actual state from its source, separately from the provider receipt; (7) reconcile and close. While a result is unknown, exposure, approval consumption and conflicting actions are held, and nothing is retried blindly. Reserved actions (consequential remote, financial and legal) are executed by qualified humans or the downstream owner's protected route, never by a generic CX agent (rule 6).

## Balanced scorecard (definitions before targets)

Use ticket/CRM/telemetry/Finance pointers and cohort/window, timezone, exclusions and completeness. Report medians and p90 by severity, product and channel; disclose low volumes and censoring; no missing values as zero. Establish baseline in shadow then agree targets with owner.

## Measures

| Measure | Formula and source | What it must not hide |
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

## Weekly reporting and autonomy

Weekly Lead reports exceptions, root causes and next actions, not dashboard duplication. Propose autonomy by route, actor, channel, entity, data and effect; evidence of representative successes and negative controls, customer outcomes, human time, incident history, cost, expiry and rollback. Initial pilot suggestion: two review cycles and 20 representative verified outcomes where volume supports it; low-volume use sandbox evidence and accountable judgement. No automatic promotion, no trade-off of hard safeguards.

## Weekly self-improvement retro

- **Failure signals:** missed SLAs; updates promised to a customer but not sent; reopened tickets and repeat contacts; cases closed without proof of the outcome, or with no reply recorded as satisfied; stale knowledge articles; replies the owner had to correct.
- **Metric:** tickets closed in the agreed window that were reopened, out of all tickets closed in that window.

### Retro duty

Hold one every week under the shared core rule `core/WEEKLY_RETRO.md`, with the shared recipe `weekly-retro`. Both are proposed separately. This duty starts when they are approved; the links and the rule's SHA-256 are added here then.

## Learning and knowledge

One authoritative KB and incident/lesson record. KB entry: supported product/version, jurisdiction/entitlement where relevant, source and test evidence, known limitations, audience, author and reviewer, effective/expiry date, supersedes, approved customer wording and rollback. Stale/conflicting guidance blocked from external use; check actual version. Review first use after change. Repeated failure -> root-cause evidence, smallest enforceable check or justified alternative, accountable owner, baseline/metric, bounded cost/time, rollback, verification. Distinguish one-off feedback, authenticated scoped durable policy with supersession, and proposal. No agent changes protected rules or deletes findings. Share only authorised sanitised learning.
