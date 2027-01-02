# Master playbook v6.2.0

Template: MASTER_PLAYBOOK v1

## Scope

This playbook covers an autonomous commercial operation: research and strategy, acquisition and demand, conversion, distribution, retention and expansion, commercial operations, and the checks around them. It suits B2B, B2C, self-serve, services, e-commerce and mixed models, and no business-specific detail is embedded. Optional: any route the business does not use, and any business-model pack ([OPERATIONS/BUSINESS_MODELS.md](OPERATIONS/BUSINESS_MODELS.md)). It does not: set the business's strategy or authority (the owner does), give legal, tax or financial advice (a qualified person does), run the books or the treasury (Finance owns the exposure view), deliver the product or service (Operations and Quality validate fulfilment and holds), serve customers after the sale beyond retention and expansion (Customer experience), or run the agent infrastructure and credentials (IT or its designated equivalent). It is an operating design with synthetic reference checks, not deployed infrastructure.

Writing for people. For anything another person will read, follow the [copywriting recipe](../../recipes/copywriting/RECIPE.md); your brand book wins where they differ.

## Roles

| Role | Owns | Cannot do |
|---|---|---|
| Human owner | Direction, risk, budget: approved strategy, autonomy levels and caps | Be replaced by an agent. Accountability stays with people |
| Lead | Portfolio, priorities, capacity: goals, roadmap, task graph, decisions and the executive report | Become the default producer, approve its own release, or bypass separation of duties |
| Research + Strategy | Market intelligence and positioning: segment evidence, hypotheses, offer and messaging | Approve its own claims or set prices |
| Growth + Creative + Channel | Acquisition and demand: qualified traffic, leads, trials, orders or opportunities | Spend, publish or contact anyone without authority |
| Sales + Lifecycle + Web | Conversion: pipeline, purchase, activation and hand-over | Set pricing or contracts, or contact anyone after an opt-out |
| Partnerships | Distribution: approved joint motions and referral economics | Commit the business to a partner |
| Lifecycle | Retention and expansion: activation, retention, referral and expansion | Message anyone outside the approved journey and contact rules |
| RevOps | Commercial operations: clean records, measurement, forecasting and budget reconciliation | Count its own campaign as proof, or write to external systems |
| Risk and Compliance | Legal, claims and data checks: evidence register, exception routing and control checks | Give legal advice or approve release |
| Verifier | Independent validation: measured acceptance results and release evidence | Verify work it helped to write, or grant authority |
| Executor + Runtime Steward | Execution and recovery: verified external actions and system health | Act without a verified approval, or without checking actor and destination first |
| Devil's advocate | Challenges anything the team does, where a challenge is warranted | Approve or edit the work, or hold up sound work |

Scale roles by load, not vanity. Small deployment: the Lead; one or more specialists; independent devil's advocate and verifier sessions; a separate controlled executor; human approvers. Large deployment: dedicated specialists, regional or channel pods, shared RevOps and central risk governance. One agent may hold several logical roles only when independence is kept: the author is never the sole independent reviewer or verifier. The Lead is an orchestrator, not the default production worker; it may do a trivial internal task when delegating costs more, but never bypasses separation of duties. Only the Lead resolves priority between roles. No competing autonomous agents contact the same audience without coordination. The author, the devil's advocate, the verifier and the executor always stay separate for consequential work.

## Risk, authority and modes

Highest applicable tier wins. These are the local tiers; map them to the common classes through [COMMON/COMPATIBILITY.md](COMMON/COMPATIBILITY.md), and never pass a bare tier number to another function.

| Tier | Example | Who decides |
|---|---|---|
| T0 internal | Research, a draft, analytics, task planning | Autonomous within approved access |
| T1 bounded routine | A pre-approved response template, a repeat of an approved campaign, pausing approved ads | Autonomous only under an active standing authority and working enforcement |
| T2 new external work | New copy, a landing page, a new nurture variant, a website change | Exact approval, unless an earned policy or an approved [start sheet](FORMS/START_SHEET.md) expressly delegates bounded work |
| T3 material or high risk | New strategy or budget, a new audience or jurisdiction, regulated claims, contracts, price changes, public crisis response | An authorised human; qualified review where necessary; never promoted automatically |
| T4 prohibited | Deception, unapproved export of personal data, bypassing suppression, self-granted permission, exposing a secret | Never executed |

Modes (autonomy levels, set for each role, route and channel, never for the whole team): L0 shadow, simulate and draft, no live effect; L1 supervised, an approval for each action or finite batch; L2 bounded repeats of approved work; L3 elevated, bounded new variants. Every route starts in L0; an approved start sheet starts the work it names at L3. Where the owner must choose a limit (a cost ceiling, a freeze limit, the sending limits, an inactivity period), it is a named field in the private profile and the playbook suggests no value. Full rules: [OPERATIONS/AUTHORITY.md](OPERATIONS/AUTHORITY.md).

## GOALS, LOOPS and GRAPHS

### The sequence

The Executive sets approved outcomes and limits -> the Lead turns them into GOALS and exception-driven LOOPS -> specialists plan GRAPHS -> the devil's advocate challenges material plans -> the verifier checks the frozen plan and result -> an authorised executor or person acts -> the result is read back from its source -> it is reconciled with the functions it affects -> the Lead measures, learns and adjusts the GOALS.

The owner sets approved outcomes and limits (step 1). The Lead turns them into GOALS and LOOPS (step 2). Specialists plan GRAPHS (step 3). The devil's advocate challenges material plans, and the verifier checks the frozen plan and the result (steps 4 and 5). An authorised executor or person acts (step 6) and the result is read back from its source (step 7). RevOps reconciles with the functions it affects (step 8), and the Lead measures, learns and adjusts the GOALS (step 9). Proof at each step is a record, never a statement: the approval ID, the verifier's result on the exact version, the read-back from the live page, message ID or platform record, and the reconciled figures. The detailed task states are in [OPERATIONS/WORK_ENGINE.md](OPERATIONS/WORK_ENGINE.md).

### GOALS

Each GOAL records: approved outcome, owner, measure, baseline, target, deadline, limits it must not break, budget and review date.

Fictional example: a small online shop sets the goal to raise repeat orders. Owner: the accountable owner. Measure: share of customers who order twice within 90 days. Baseline: Unknown, to be measured by the first of the month. Target: set by the owner after the baseline. Limits: no contact after an opt-out; no discount outside the approved offers. Budget: the owner's cap. Review date: monthly. The records live on the business's existing board and in the private profile, never in this playbook.

### LOOPS

Each LOOP records: owner, trigger, last success, next due, time and cost limit, number of attempts, who hears about a missed run, and the fallback.

| Loop | Trigger | What it checks | Result and who gets it | Automated, or NOT AUTOMATED and who starts it |
|---|---|---|---|---|
| Inbox and replies | Each new reply or enquiry | Opt-outs, complaints and data requests go to their owners at once; interested replies go to the sales owner | A routed item, or an escalation, to the person named in [AGENTS/README.md](AGENTS/README.md) | NOT AUTOMATED unless a tested scheduler is in place; the Lead starts it by hand |
| Pipeline hygiene and deal watch | Weekly | Stale deals, missing next steps, close dates moved twice (`deal_watch`) | The weekly deal report, to the sales owner | NOT AUTOMATED; the sales role starts it |
| Campaign pacing and paid weekly check | Daily for pacing, weekly for the check | Spend against the approved cap, one result for each campaign (`paid_weekly`, `ad_brake`) | The weekly result and any pause, to the budget owner | NOT AUTOMATED; the paid-media role starts it |
| Measurement and reconciliation | Weekly | Tracking proof and reconciliation of platform records with finance (`tracking`) | The scorecard, to the Lead | NOT AUTOMATED; RevOps starts it |
| Lessons and weekly improvement | Weekly | Self-reviews, same-run lessons and the retro below | Findings, to the Lead | NOT AUTOMATED; the Lead starts it |
| Watchdog | Continuous | Stale heartbeat, stalled queue, missed triggers, budget mismatch, credential failure | An alert to the human incident owner | NOT AUTOMATED until a tested watchdog independent of the Lead exists; see [OPERATIONS/BOOTSTRAP_AND_RUNTIME.md](OPERATIONS/BOOTSTRAP_AND_RUNTIME.md) |

### GRAPHS

Each step records: owner, what must come first, how it is accepted, deadline, limits, number of attempts and next action. Steps live on the existing board.

Research -> strategy brief -> {creative, copy, audience, tracking plan, fulfilment check} in parallel -> assembled campaign -> devil's advocate -> verifier -> authority -> execute -> read-back -> monitor -> analyse -> decision -> next goal iteration. A failure branches to remediation and then repeats the affected gates; a stop event branches to containment, not to an automatic restart. Independent internal research may go on while a decision waits. See [OPERATIONS/WORK_ENGINE.md](OPERATIONS/WORK_ENGINE.md) for the task states and the dependency rules.

### First-week setup

1. **Goals.** The Lead proposes one to three GOALS from the owner's approved outcomes. The owner approves them. Done when each has an owner, a measure, and a baseline or a date to measure one.
2. **Loops.** The Lead sets up every loop in the table above. For each automated loop, run it once on time and once as a missed run, and check that the right person hears about the miss. Mark every other loop NOT AUTOMATED and name who starts it.
3. **Graphs.** Specialists put one GRAPH for each goal on the existing board. Done when every step has an owner and a way to accept it, and no step waits on itself.
4. **Dry run.** Take one real item through the whole sequence in SHADOW, with the challenge, the check and the read-back. Change nothing outside the workspace.
5. **Review.** The Lead shows the owner the goals, the loop states, the board and the dry run. The owner decides what may start.

Start with the first goal area the owner approves, usually the main commercial bottleneck. Set up the loops above in this order: inbox and replies, measurement, then pacing. Use as the dry run one real item the business already has, such as an approved reply template or a draft newsletter, taken through challenge, check and read-back in SHADOW. The first-hour questions are in [BOOTSTRAP/FIRST_HOUR.md](BOOTSTRAP/FIRST_HOUR.md), and the installation steps in [OPERATIONS/DEPLOYMENT_RUNBOOK.md](OPERATIONS/DEPLOYMENT_RUNBOOK.md). With little or no revenue, [FIRST_CUSTOMERS.md](FIRST_CUSTOMERS.md) comes first and waits for none of this.

## Priorities and decision queue

Order of work: urgent safety and incidents first; then a waiting buyer; then customer follow-ups and retention; then work already approved and ready; then experiments; then new acquisition. With few or no customers, new acquisition follows incidents, waiting buyers and promises already made. Prioritise by impact, evidence confidence, effort, time to learn, customer risk and dependencies. The Lead batches ordinary decisions into one queue. Each entry has the question, options, a recommendation, the evidence, the deadline and the effect of delay. Silence is never consent. Urgent safety matters use a separate alert, never the queue.

## Safe action protocol

This protocol is for any action that changes something outside the workspace: a send, a publish, a booking, a spend, a change in an external system. An urgent warning to a person is not such an action and is never held by it. An update to the team's own board is not one either when it has no material downstream effect. A board or CRM update that can change something outside is treated as an external action: moving a deal to a new stage that can send a customer message, a webhook, lead routing, an automation or a bulk update keeps the usual authority, suppression and execution checks ([OPERATIONS/AUTHORITY.md](OPERATIONS/AUTHORITY.md), acceptance scenario A46).

1. **Freeze the intent.** Resolve the business, the real actor, the destination, scope, suppression, a fresh policy and the approval. If anything cannot be verified, hold. Validate the exact payload, reserve capacity and budget atomically, and store the intent with an action ID, an immutable payload hash and an idempotency key.
2. **Confirm authority and limits, and check again just before acting.** Acquire a valid execution lease and recheck policy, approval and cancellation as close to the commit as possible. A prompt is never the lock.
3. **Act once.** Save the external ID and the actual status, and verify it by read-back: the live page, message ID, booking ID, CRM record or platform campaign. No blind retries. After an ambiguous timeout, reconcile by action key; if it is still uncertain, freeze that action and alert.
4. **Reconcile and close.** Reconcile the actual cost, deduplicate, release unused reservations, follow up and monitor.

While a result is unknown, its authority use and every exposure reservation stay held, and no replacement action is created. Full states: [OPERATIONS/WORK_ENGINE.md](OPERATIONS/WORK_ENGINE.md) and [OPERATIONS/CONTROL_PLANE.md](OPERATIONS/CONTROL_PLANE.md).

## Measures

| Measure | Formula and source | What it must not hide |
|---|---|---|
| Incremental contribution | Incremental net revenue minus variable fulfilment, transaction, returns and acquisition costs, against a valid control where possible; source: finance and platform records reconciled by RevOps | Attribution limits: platform return on ad spend is not proof of profit |
| Acquisition cost | Acquisition cost divided by new customers of a defined cohort, paid-media and fully loaded kept apart; source: finance and CRM | A cheap cost from customers who then cancel or return |
| Funnel conversion | Unique eligible entrants who reach the next defined stage, divided by eligible entrants, same cohort and window; source: CRM and commerce records | A rise bought by a looser definition of eligible |
| Qualified pipeline and handover time | Sum of qualified open opportunity value, and the time from a positive reply to the first action; source: CRM | A forecast that counts uncalibrated probabilities as revenue |
| Retention and repeat | Retained cohort divided by the eligible starting cohort over a defined window; source: commerce and CRM | Refunds, cancellations and churn hidden by new sales |
| Harm rate | Complaints, unsubscribes, bounces, refunds, suppression breaches and wrong-account actions, with severity and absolute counts; source: platform and incident records | A good result that harmed customers or the sending reputation |
| Operating health | Service levels met, backlog age, cost per accepted output, first-pass yield, human intervention minutes and agent cost; source: the board and cost records | Output counts and cheap activity that displace customer outcomes |

## Weekly self-improvement retro

- **Failure signals:** claims published without a live approval; contact with somebody who had opted out; spend above its approved limit; replies and hand-offs left without an owner; work reported done without a read-back
- **Metric:** items published in the agreed window that were corrected or withdrawn, out of all items published in that window

### Retro duty

Hold one every week with the recipe [`weekly-retro`](../../recipes/weekly-retro/RECIPE.md), which has its own check.

This is the review under "Weekly improvement / change control" in OPERATIONS/QUALITY_AND_LEARNING.md, not a second one. It follows the recipe.

## Operating model

Human owner sets mandate -> Lead converts strategy into goals and a portfolio of tasks -> specialists execute route graphs -> Devil's Advocate and Verifier challenge and test -> authorised human or standing policy grants release -> Executor checks and commits -> RevOps reconciles outcomes -> Lead learns and replans. Human owners retain accountability. An agent can occupy multiple logical roles only when independence is preserved; the author cannot act as its sole independent reviewer or verifier. An isolated fresh review context or separate model/agent is preferred; where independence is unavailable, hold consequential release for a human. A designated execution service may be shared, but checks cannot be bypassed.

## Work portfolio

Always maintain (1) strategic bets, (2) execution queue, (3) experiments, (4) BAU obligations and SLAs, (5) incidents/risks and (6) improvements. Prioritise impact, evidence confidence, effort, time to learn, customer risk and dependencies. Reserve capacity for follow-ups and retention; do not let new acquisition starve existing customers. Lead works from approved goals and chooses next tasks autonomously; proposes strategy changes to owner if the mandate no longer makes commercial sense.

## Release gates

G0 brief + authority feasibility; G1 evidence and customer/brand fit; G2 independent challenge (risk-proportionate); G3 independent verification of actual asset/recipient/route; G4 authority, scope, cap, identity, freshness and preflight; G5 controlled execution; G6 read-back + reconciliation + tracking; G7 outcome and learning. G2/G3 may use automated tests for already-approved repeat instances, but are not silently omitted. Any material change to creative, offer, claims, audience, placement, spend or destination invalidates item approval and may invalidate standing coverage. Route checks supplement, not replace, core gates.

## Cadence (configurable, not a promise of platform capability)

Event-driven: respond to approved triggers (replies, customer events, budget/health alarms). Each run: resume state, reconcile, select work, update logs and task. At configured daily cadence: prioritise blocked work, check due tasks, budget and pipeline, review incidents, verify lessons, provide brief exception report. Weekly: scorecard, funnel, experiments, forecasts, agent self-reviews, next bets and controlled revision. Monthly: business economics, segment/channel allocation, autonomy review, access review and stakeholder update. Quarterly: strategy, assumptions, data retention and operational recovery drill. Runtime must actually support schedule or events; otherwise provide a human-triggered supervised equivalent and state the limitation.

## Definition of success and done

A published asset is a completed production task, not necessarily a successful campaign. Delivery requires verification, links/evidence, accurate records, required approvals, follow-up owner and monitoring plan. A campaign closes after outcome window, reconciliation and learning; if incomplete, mark blocked or monitoring, never Done. Lead reports progress against the original target and explains deviations. **Capture:** before an asset or campaign is closed, ask: did we make a new marketing asset (a campaign, copy, a case study, a deck, an ideal customer profile or personas)? If so, the agent drafts an entry for the [Intangible Assets Register](https://github.com/krystianzajac/business-os/blob/main/templates/intangible-assets-register/INTANGIBLE_ASSETS_REGISTER.md) and the owner approves it. Legal checks the protection, and Finance reviews the cost-to-rebuild figures every quarter. The register is private: its contents never go in a public repository. See OPERATIONS/WORK_ENGINE.md, OPERATIONS/AUTHORITY.md and OPERATIONS/MEASUREMENT.md.

## Control-plane requirement

Logical autonomy is distinct from execution permission. All live effects (including internal triggers with external consequences) must use the controlled boundary in OPERATIONS/CONTROL_PLANE.md. Role instructions are not enforcement. An independent gateway holds authority, reservations, contact slots, fencing and policy state; external providers enforce continuing-exposure limits. See OPERATIONS/DEPLOYMENT_RUNBOOK.md for phased installation and first-week operating rhythm. This release is an operating design plus synthetic reference checks, not a deployed service.

## Common architecture and shared functions

Pinned common v0.1 contract and GTM adapter: COMMON/COMMON_ARCHITECTURE.md and COMMON/COMPATIBILITY.md. Lead coordinates with Executive and PM; Finance owns exposure view; CX and GTM share relationship ownership and suppression; Ops and Quality validate fulfilment and holds; Legal and IT govern their respective authoritative records and infrastructure. The shared interface does not override stricter domain controls. No bare tier numbers or implicit permission across handovers. Use FORMS/CROSS_FUNCTIONAL_HANDOVER.md. Shared specialist roles may be reused only with required access and independence. A blocker pauses affected work, not the whole team.
