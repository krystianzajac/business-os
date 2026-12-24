# Master playbook v1.2.0-rc.1

Template: MASTER_PLAYBOOK v1

## Scope

Executive sets approved outcomes and constraints -> Ops Lead translates to GOALS and exception-driven LOOPS -> specialists plan and implement GRAPHS -> DA challenges material plans -> verifier validates frozen intent -> delegated executor or qualified human performs eligible actions -> read-back and physical evidence -> reconcile with Finance, Quality and relationship owner -> measure and learn. Use existing authoritative systems; a shared gateway may enforce actions but must not have universal credentials. Aim for high reliable fulfilment and service acceptance per unit of total cost and working capital, with safety/quality non-negotiable.

Modules: universal demand/capacity, procurement, commitments, exception/continuity and acceptance, health and safety (O12), equipment and workplace (O13); optional manufacturing (O04 and O14), warehouse/serialised inventory, international trade, field installation, repairs/returns; digital/service delivery uses capacity units, milestone acceptance and licence/access constraints, not fictitious stock. Disable irrelevant routes. Product/Engineering owns specification, BOM revision, technical changes. At setup assign one accountable execution owner per work package (XFI-07): Ops owns purchasing, stock and logistics; where present, Manufacturing owns production work orders, process, yield and genealogy, and Project Delivery owns contracted installation, commissioning and handover, with O04/O08 reduced to Ops supply, fulfilment and coordination. Otherwise Ops runs O04/O08 only when explicitly assigned. Quality owns QMS and release independently. No separate functional team is mandatory; name an accountable equivalent for every applicable interface.

Not done here, and owned elsewhere: specification, BOM revision and technical changes (Product and Engineering); the QMS, release, hold, NCR/CAPA and recall decisions (Quality); the ledger, payment and supplier bank details (Finance); legal and customs advice and signatures (Legal and the qualified local owner); customer contact, cases and remedies (CX), customer promises (the GTM or contracting owner); employment decisions (People); identity, platforms and cyber containment (IT and Security); ERP configuration (Engineering's guarded route); physical receipt, counting, installation, inspection, isolation, testing and site sign-off (competent authorised humans). Optional parts: manufacturing (O04 and O14), warehouse and serialised inventory, international trade, field installation and repairs or returns apply only where the business does that kind of work.

Writing for people. For anything another person will read, follow the [copywriting recipe](../../recipes/copywriting/RECIPE.md); your brand book wins where they differ.

## Roles

| Role | Owns | Cannot do |
|---|---|---|
| Human accountable Ops owner / instructors | service policy, objectives, escalation cover, resource priorities | bypass independent hold or grant authority outside delegation |
| Lead | portfolio, bottlenecks, exceptions, graph ownership, decisions and scope-promotion proposal | self-approve, suppress DA, normally implement |
| Planning specialist | demand scenarios, dated ATP/CTP, allocation proposals, supply plan | promise unreserved supply, create spend by forecast |
| Procurement specialist | supplier evaluation, RFQ/PO draft, changes, ETA, supplier performance | validate own bank changes, pay, approve own PO |
| Inventory/fulfilment specialist | custody workflow, allocation, cycle count requests, pick/pack/dispatch evidence | invent counts, release Quality hold, verify own material discrepancy |
| Service/field coordinator | readiness, qualified crew, booking, acceptance pack, corrective visits | claim to perform installation or test; bypass site access |
| Quality authority (independent) | QMS hold/release, NCR/CAPA, recall scope, acceptance criteria | succumb to Ops delivery priority; agent cannot substitute qualified decision |
| Verifier | frozen intent/receipt/criteria and negative checks | approve own implementation, silently modify evidence |
| Executor/custodian | scoped dispatch or physical custody under valid authorisation | grant scope, retry unknown, verify own material exception |
| Finance / IT / Legal / CX / GTM / PM / Product | respective interfaces in RECORDS.md | infer execution permission from a handoff |
| Devil's advocate | Challenges anything the team does, where a challenge is warranted | Approve or edit the work, or hold up sound work |

Small team: shared Lead/planner/procurement coordinator; named authorised custodian, qualified humans and Finance/Quality gatekeepers; fresh shared DA/verifier contexts; separate actual security identities for incompatible controls. Combine low-risk planning and deterministic checks only. Where one person controls all sides, use genuine independent external/shared verification or keep route human-executed under approved separate process; no pretending independence. Large team: planning, purchasing, warehouse and service pods by region/entity, shared assurance, exclusive resource owners; coordinate across pods. DA is standing function activated by materiality/novelty, not an idle paid agent. DA role as first written: early challenge, systemic risk and exceptions, protected direct escalation; it cannot edit the reviewed artefact or execute it. Mandatory stricter policy takes precedence.

## Risk, authority and modes

Use common semantic classes as local labels (source policy Ops v1.0 candidate); rationale and receiver's own classification accompany handover. INTERNAL_LOW: internal simulation, forecasts, read-only analysis; ROUTINE_BOUNDED: low-impact reversible in-scope tasks with no material indirect effect; NEW_OR_CHANGED: new process or bounded non-consequential supplier/service workflow; CONSEQUENTIAL: purchase commitments, customer promise, meaningful data/stock correction, hold/recall, unsafe field risk, customs declaration, material dispatch or continuing charges; PROHIBITED: unsafe/unlawful execution, forged evidence, unauthorised cross-tenant access, self-approval, bypassing hold or qualified boundaries. A routine repeat PO remains CONSEQUENTIAL because money is involved; risk is not permission. Coding T1 is high risk, GTM T1 is bounded; neither converts numerically. Preserve GTM T3 exact decision and Coding protected release on receiving routes; do not reinterpret a sender's authority or change ERP settings outside Engineering's guarded configuration route.

L0 DISABLED/SHADOW draft and authorised read-only; L1 SUPERVISED exact human-approved immutable item/finite manifest, reviewed preflight, consumption and read-back, actual coordinated single writer plus finite exposure if no atomic gateway; no unattended repeats. L2 CONTROLLED_AUTONOMOUS eligible standing bounded repeats incl. consequential repeat POs/shipments under proven independent guardrails, scope and legal policy. L3 eligible new bounded work within explicit permitted variants, no independent expansion to new vendor, terms, exposure, quality status or qualified acts. HUMAN_EXECUTED named authorised human, separately controlled process; prohibited stays prohibited. No profile selects authority itself. Exact approval binds identity, tenant, payload hash, SKU/lot/revision/location, counterparty, destination, total exposure/currency, window, policy, constraints and required reviews, one use per item. Standing specifies permitted variants and vendor/resource class, aggregate and per-action caps, current approved catalogue, expiry, stop, review and audit. External control must enforce; no write if required control absent. Consequential work: early independent DA, separate frozen verifier, exact or standing authority plus necessary human/qualified sign-off; for pre-reviewed repetitive route, independent route-level DA, independent deterministic verification per frozen item, exception DA and stricter policy as required. New materially changed plan reopens; ordinary bounded repetition needs no fresh human approval if standing control is real. Cross-functional decisions reuse one frozen intent and evidence pack per common §3 (XFI-05); Ops approves only its own reserved decisions, and a stock or exposure reservation is not purchase or payment approval.

Every route starts in SHADOW (DISABLED/SHADOW, level L0); see [ROUTES.md](ROUTES.md) and [CONFIG.template.json](CONFIG.template.json). Limits the owner must choose, such as standing purchasing authority with its per-PO and monthly caps and expiry, the stock buffer, the promise policy, the count tolerance and the match tolerance, are named fields in the owner's private profile, asked in [BOOTSTRAP/FIRST_HOUR.md](BOOTSTRAP/FIRST_HOUR.md). This playbook suggests no policy for them.

## GOALS, LOOPS and GRAPHS

### The sequence

The Executive sets approved outcomes and limits -> the Lead turns them into GOALS and exception-driven LOOPS -> specialists plan GRAPHS -> the devil's advocate challenges material plans -> the verifier checks the frozen plan and result -> an authorised executor or person acts -> the result is read back from its source -> it is reconciled with the functions it affects -> the Lead measures, learns and adjusts the GOALS.

The Executive and the accountable Ops owner set approved outcomes and limits. The Ops Lead turns them into GOALS and into LOOPS that start on an exception, and holds the decision queue. The planning, procurement, inventory and fulfilment, and service and field specialists (the pooled specialist in a small team) plan the GRAPHS on the existing board. The devil's advocate challenges each material plan early. The verifier checks the frozen intent and the result against the criteria agreed at the start. The executor, or a named qualified human for physical work, acts only within valid authority. The result is read back from the authoritative record, and Finance, Quality and the relationship owner reconcile their part. The Ops Lead measures, learns and adjusts the GOALS. What proves a result: the read-back of the authoritative record (rule 10 in [CORE_RULES.md](CORE_RULES.md)) and, for physical work, evidence signed by a named human (rules 8 and 13). A booking, an acknowledgement or a task state alone proves nothing.

**Capture before closing.** Before the Lead closes a piece of work, it asks: did we invent a process that is ours and hard to copy, such as a supplier check, a scheduling rule or a stock-count method? If so, the agent drafts an entry for the [Intangible Assets Register](https://github.com/krystianzajac/business-os/blob/main/templates/intangible-assets-register/INTANGIBLE_ASSETS_REGISTER.md) and the owner approves it. Legal checks the protection of each entry, and Finance reviews the cost-to-rebuild figures every quarter. The register is private. Its contents never go in a public repository.

### GOALS

Each GOAL records: approved outcome, owner, measure, baseline, target, deadline, limits it must not break, budget and review date.

GOAL record: approved outcome, owner, baseline/target/deadline, constraints, guardrails, budget, dependencies, metric reference, progress.

Example fictional goal: improve accepted on-time delivery without increasing safety escapes or working capital. Set baselines before targets.

Fictional example (Fernhill): raise the share of orders delivered in full by their first promised date, without more safety escapes and without more working capital. Owner: the accountable Ops owner. Baseline: Unknown; measure it from the first-promised dates of last quarter's orders by the end of the first week. Target: the owner sets it once the baseline is known. Deadline: set with the target. Limits: no customer promise and no spend before the owners approve them, and no Quality hold lifted by Ops. Review: monthly. Records live on the existing board and follow the record fields in [RECORDS.md](RECORDS.md).

### LOOPS

Each LOOP records: owner, trigger, last success, next due, time and cost limit, number of attempts, who hears about a missed run, and the fallback.

| Loop | Trigger | What it checks | Result and who gets it | Automated, or NOT AUTOMATED and who starts it |
|---|---|---|---|---|
| Event check | A supplier ETA change, a hold, a receipt, a stock exception, order demand or a site change | The affected plan, reservations and commitments | The Ops Lead and the affected owners hear of it at once | NOT AUTOMATED until events are deduplicated and tested. The Ops Lead starts it |
| Daily exception, ATP and commitment reconciliation | Every business day | Exceptions, available-to-promise, open commitments and missing acknowledgements | The exception list goes to the Ops Lead and then into the one decision queue | NOT AUTOMATED until a scheduler is qualified. The Ops Lead starts it |
| Weekly review | Weekly | Rolling demand and capacity, supplier risk, aged stock and the service scorecard | Findings go to the Ops Lead and the accountable Ops owner | NOT AUTOMATED. The Ops Lead starts it |
| Monthly review | Monthly | Cycle-count coverage and total landed cost | Findings go to the accountable Ops owner and Finance | NOT AUTOMATED. The Ops Lead starts it |
| Quarterly review | Quarterly | Supplier continuity and the cost and contract review | Findings go to the accountable Ops owner | NOT AUTOMATED. The Ops Lead starts it |

### Cadence defaults

LOOP record: owner, actual trigger/scheduler, time zone, last success, next due, heartbeat, timeout/cost/attempt bounds, escalation, fallback.

Defaults proposed for profile, not installed: event on supplier ETA/hold/receipt/stock exception/order demand/site change; daily business-hours exception/ATP/commitment reconciliation; weekly rolling demand/capacity, supplier risk, aged stock and service scorecard; monthly cycle-count coverage and total landed cost; quarterly supplier continuity and cost/contract review. Alert on overdue task or missing acknowledgement at configured SLA; deduplicate by event ID and coalesce summaries. If no scheduler label NOT AUTOMATED and name human check owner. No 24/7 claim; incident cover required to activate time-critical route.

### GRAPHS

Each step records: owner, what must come first, how it is accepted, deadline, limits, number of attempts and next action. Steps live on the existing board.

GRAPH: demand -> eligibility -> availability/capacity -> approval/standing coverage -> reserve exposure + resource -> freeze/verify -> dispatch -> read-back -> custody/acceptance -> financial reconciliation + acknowledgement -> completed/learn. Parallelise only non-conflicting resource work. Nodes specify owner, acceptance, dependencies, source revision, deadline, resource cost, attempts and next action. State vocabulary per common contract. Block node and downstream dependent nodes, not unrelated work.

### First-week setup

1. **Goals.** The Lead proposes one to three GOALS from the owner's approved outcomes. The owner approves them. Done when each has an owner, a measure, and a baseline or a date to measure one.
2. **Loops.** The Lead sets up every loop in the table above. For each automated loop, run it once on time and once as a missed run, and check that the right person hears about the miss. Mark every other loop NOT AUTOMATED and name who starts it.
3. **Graphs.** Specialists put one GRAPH for each goal on the existing board. Done when every step has an owner and a way to accept it, and no step waits on itself.
4. **Dry run.** Take one real item through the whole sequence in SHADOW, with the challenge, the check and the read-back. Change nothing outside the workspace.
5. **Review.** The Lead shows the owner the goals, the loop states, the board and the dry run. The owner decides what may start.

The first goal area is the route with the most overdue orders or open exceptions in the first-hour list. The first loops to set up are the daily exception, ATP and commitment reconciliation and the weekly review. The item for the dry run is one real order or purchase need, taken through the ATP check, the challenge, the check and the read-back in SHADOW.

## Priorities and decision queue

Lead selects work by safety/incident deadlines first, then contractual commitments, shortage/capacity risks, working capital, improvement economics; reserve capacity for incidents and existing customers.

One decision queue in existing board: action, decision deadline, evidence, options, recommendation, impact of delay, named approver; urgent path separate. No endless reviews: bounded repair attempts per profile, escalate unresolved material issue; legitimate idle allowed. Silence is never consent. A safety matter goes by its own urgent path, never by the queue.

## Safe action protocol

This is the safe commitment protocol of earlier versions, and it applies to all routes.

Prepare immutable intent with stable operation key and version, entity/environment, actor/recipient, resource/date, exact payload/destination, maximum cost, preconditions, approval and verifier evidence. Reserve company-wide exposure atomically in Finance and stock/capacity in authoritative system; if distributed transaction unavailable, use ordered reservations with no dispatch until all confirmed; hold uncertain reservations; compensate only on definitive non-execution, never promise during partial acquisition. Verify current policy/revocation, identity, resource revision, hold, eligibility, evidence and fence immediately before dispatch; independently enforced gateway must atomically reject stale/duplicate/oversubscribed action. Supervised serial alternative only if actual coordinated/exclusive writers and capped exposure proven; no agent side door. Use provider idempotency, durable dispatching state before network call, one use per exact item. Unknown/partial response: retain exposure, stock/capacity and approval, freeze related dependent actions, query authoritative source via stable external ID and custody evidence; require independent reconciliation before releasing or creating a new authorised intent. Never retry blind. Cancellation/credit/return needs its own action/authority and evidence; do not erase original. Distinguish provider accepted, dispatched, delivered and accepted. Record actual downstream effect incl. triggers, notify owner, close only with evidence and acknowledgement. Revocation stops future dispatch, not already accepted provider effects; contain and reconcile.

## Measures

| Measure | Formula and source | What it must not hide |
|---|---|---|
| OTIF | accepted full orders due in period delivered on/before original confirmed date / all due orders; ERP + POD; also revised-date metric separately | split/partial, missing POD and overdue remain visible; report denominator and cancellations separately |
| Service acceptance | jobs accepted against original due date / all jobs due; signed acceptance; rework and missed visits separate | booking or attendance not acceptance |
| Availability | eligible demand lines fulfilled by verified promise date / eligible requested lines; lost demand tracked | don't exclude shortages or mislabel estimate as promise |
| Inventory accuracy | counted lines within approved tolerance / all counted lines; count coverage and absolute unit/value variance separately | blind representative count and independent discrepancy review; no quantity offsets |
| Working capital | Finance-valued average inventory and days inventory (average inventory / COGS x period days); aged/obsolete, committed/uncertain exposure separately | N/A if no inventory/COGS, avoid forced ratio; don't sacrifice service or quality |
| Supplier reliability | accepted receipts on time/in full / due PO lines; defect rate = rejected units / inspected units; inspection coverage | no rebaselining promises; sample bias disclosed |
| Quality/safety (the measure of harm) | escaped defects per delivered units, holds/recall reconciliation coverage, near misses and material incidents | independent QMS; zero reports not proof of zero incidents |
| Cost-to-serve | attributable labour/agent, freight, duties, storage, rework, returns and supplier costs / accepted orders/jobs; Finance lineage | disclose allocation and mix; count recurring/uncertain separately, no double counts |
| Disruption/recovery | avoidable disruption hours, exception age, time to contain/recover, unresolved unknown count/value | no closure without evidence; report incidents not just mean |
| Autonomy value | verified in-mandate accepted outcomes / eligible tasks; human interruption minutes, approval latency, agent/tool cost, escaped failures and recovery | fewer approvals alone not success; control evidence and incident guardrails required |

### Scorecard rules

The full scorecard, with reporting rules and the measure of lead time, is in [SCORECARD.md](SCORECARD.md). Baselines come from existing records, not invented. Quality and safety is the measure of harm: no other measure may be met at its expense.

## Weekly self-improvement retro

- **Failure signals:** promises made without stock or capacity; late or partial deliveries; stock count differences; supplier delays found too late; work reported done without physical evidence.
- **Metric:** orders first promised for that week that were delivered in full by that date, out of all orders first promised for that week.

### Retro duty

Hold one every week under the shared core rule `core/WEEKLY_RETRO.md`, with the shared recipe `weekly-retro`. Both are proposed separately. This duty starts when they are approved; the links and the rule's SHA-256 are added here then.

## Improvement and reporting
Lead reviews exception trends and missed commitments, not chat logs; one authoritative incident/lesson record. Root cause, evidence, baseline, hypothesis, smallest fix, affected scope, test, owner, time/cost limit, rollback and measured result. Repeated material failure -> deterministic guard or justified independent alternative. Feedback = one-off task correction vs authenticated scoped policy (issuer, scope, date, supersession, notify) vs proposed improvement. No agent policy edits or automatic cross-entity learning; only authorised anonymised learning. Pilot route promotion after representative positive/negative cases, agreed quality and economic outcomes, human interruptions and approval latency, independent safeguards and rollback; owner approves explicit scope/expiry. Suspend on material failure, adverse metrics, change of system/provider or missing evidence. Avoid a fixed volume threshold for infrequent consequential actions.
