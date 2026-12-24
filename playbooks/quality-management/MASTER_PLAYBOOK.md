# Master playbook v1.2.0-rc.1

Template: MASTER_PLAYBOOK v1

## Scope

Quality owns quality management system assurance, the controlled specifications and procedures, and dispositions. Engineering owns design verification and its protected release mechanisms, Ops owns execution and physical custody, and CX owns customer communication. Legal or a qualified adviser owns legal determinations and reporting, IT owns identity, runtime and the protected hold store, and Finance owns the exposure ledger. Quality links their evidence and does not repeat their tests or copy their records.

Optional parts: the sector modules (R10) in [ROUTES.md](ROUTES.md) apply only where the business does that kind of work. Not done here: replacing ERP, MES, ticketing, source control, certification bodies, legal advice, laboratory systems, engineering gates or incident command.

Writing for people. For anything another person will read, follow the [copywriting recipe](../../recipes/copywriting/RECIPE.md); your brand book wins where they differ.

## Architecture and ownership

Common v0.2 candidate -> Quality universal rules -> authenticated tightening-only business overlay -> private profile and actual enforcement. Pinned by COMMON_PIN.md. Main retains v0.1 and existing Coding and GTM pins. No live deployment on this dependency. A legal entity may use multiple tools, not multiple authoritative copies of the same record.

Executive accountable leadership / independent Quality authority
  | protected escalation and disposition (outside delivery control)
Quality Lead -> risk/quality specialist -> process owner (Ops/Engineering/CX)
  | independent DA + evidence verifier -> qualified authority / controlled executor
  | QMS record and status -> downstream release / allocation / dispatch gates
  | Finance exposure + PM dependencies + Legal/IT/People where applicable

## Roles

| Role | Owns | Cannot do |
|---|---|---|
| Accountable Quality human/deputy | Authenticated mandate, competence, dispositions, stop/restart, review of systemic risks | Independent of the affected production outcome; cannot waive law; route conflicts to independent higher authority or external qualified delegate |
| Lead | Goals, priority, assignment, resource bounds, exceptions, scorecard, accepted handoffs | Orchestrator, not sole author/approver/verifier; no hold override |
| QMS steward / specialist | Controlled record index, NCR triage, risk analysis, CAPA preparation, sampling and audit planning | Cannot manufacture measurements, alter signed records, approve own changes or close own major CAPA |
| Process owner | Actual control execution, inspection, evidence, correction and action implementation | Owns performance; no disposition of own NCR or lift of hold |
| Inspector / technical specialist | Valid observations from qualified people/instruments; sample provenance and method | Qualifications checked; does not approve own failed output; independent witness where required |
| Standing Devil's Advocate (Quality) | Early challenge, systemic risk, recurrence, material findings | No edit of reviewed artefact, no release; protected direct escalation |
| Independent verifier/auditor | Compare requirements with original evidence, negative tests, frozen scope; audit unbiased samples | Separate from work, direct evidence access, read-only apart from append-only findings; no execution/approval |
| Executor | Scoped record writes and containment/release through tested gateway; receipts | Not broad admin, no decision rights; no bypass through integrations |
| Runtime/data steward (IT/shared) | Identity, health, backup, recovery and access proofs | Outside departmental permission control |
| Devil's advocate | Challenges anything the team does, where a challenge is warranted | Approve or edit the work, or hold up sound work |

Small: human quality authority plus process owner, shared Lead/specialist, on-demand independent DA/verifier (human/external if needed), controlled executor. Combine compatible analysis roles only. Large: supplier quality, field quality, audit and technical pods; independence stays protected at each site. Never allow conflicted auditors to audit their own work. If independent reviewer unavailable, record BLOCKED for material release and advance analysis. No permanently running role simply to fill a chart.

## Risk, authority and modes

Use common semantic classes in every handoff; local labels Q0-Q4 are not convertible by number to Coding or GTM.

| Local | Common | Examples and minimum review |
|---|---|---|
| Q0 | INTERNAL_LOW | Non-sensitive draft analysis, deterministic checks; no material effects |
| Q1 | ROUTINE_BOUNDED | Existing controlled evidence capture, routine conforming low-impact dispositions where eligible; validated checks plus DA sampling |
| Q2 | NEW_OR_CHANGED | New method, proposed SOP or sampling change; early independent challenge and verification before consequential use |
| Q3 | CONSEQUENTIAL | Failed batch, suspected harm, hold/lift, recall, material deviation, safety release, records with consequential triggers; independent DA and verifier, qualified decisions as required; urgent containment does not wait for debate |
| Q4 | PROHIBITED | Fabrication, unsafe/unlawful waiver, falsified training, unauthorised data/access, release despite hold; never execute |

Highest aggregate actual consequence wins, even for a record write with automated triggers. Risk is not authority. Unknown rises to Q3 pending triage. L0 shadow; L1 supervised exact finite operations with independent safety controls and coordinated exclusive writer; L2 controlled bounded repeat actions; L3 eligible new bounded internal/procedural work under explicit mandate, not new protected disposition or safety policy. Route modes DISABLED/SHADOW, SUPERVISED, CONTROLLED_AUTONOMOUS, HUMAN_EXECUTED per common contract. All live writes disabled initially. Human-only decisions cannot be converted to agent decisions by exact approval; a controlled executor may apply the exact human decision only if allowed and independently checked. Exact authority binds immutable item/manifest and one-use per row; standing binds finite route scope, cap, expiry, revision and revocation. Instructors cannot approve merely by assigning tasks. Owner can tighten quorum/mandatory reviews. Review evidence and permission separate.

Limits the owner must choose (exposure, number of actions and attempts, expiry, and who may approve) are named fields in the owner's private profile, [CONFIG.template.json](CONFIG.template.json), and this playbook suggests no policy for them. Every route starts DISABLED/SHADOW.

## GOALS, LOOPS and GRAPHS

### The sequence

The Executive sets approved outcomes and limits -> the Lead turns them into GOALS and exception-driven LOOPS -> specialists plan GRAPHS -> the devil's advocate challenges material plans -> the verifier checks the frozen plan and result -> an authorised executor or person acts -> the result is read back from its source -> it is reconciled with the functions it affects -> the Lead measures, learns and adjusts the GOALS.

The Executive sets approved outcomes and limits. The Quality Lead turns them into GOALS and into LOOPS that start on an exception, and holds the decision queue. The QMS steward (the Lead in a small team) and the process owners plan the GRAPH. The standing Devil's Advocate challenges each novel or consequential plan before a qualified human relies on it. The independent verifier checks the frozen plan and the result against the original evidence. A controlled executor or a qualified person acts. The result is read back from the QMS and from each downstream gate, and the Lead reconciles it with Ops, Engineering, CX, Finance and the other functions it affects. The Lead then measures, learns and proposes changes to the GOALS. Proof of a result is the independently verified evidence and the qualified decision for the exact revision, never an acknowledgement or a status colour.

**Capture before closing.** Before the Lead closes a piece of work, it asks: did we invent a process that is ours and hard to copy, such as an inspection method, a sampling plan or a way of tracing a fault? If so, the agent drafts an entry for the [Intangible Assets Register](https://github.com/krystianzajac/business-os/blob/main/templates/intangible-assets-register/INTANGIBLE_ASSETS_REGISTER.md) and the owner approves it. Legal checks the protection of each entry, and Finance reviews the cost-to-rebuild figures every quarter. The register is private. Its contents never go in a public repository.

### GOALS

Each GOAL records: approved outcome, owner, measure, baseline, target, deadline, limits it must not break, budget and review date.

GOALS: goal ID, approved outcome, baseline, denominator, target, deadline, owner, resources, constraints, guardrail and evaluation window. E.g. reduce recurrence in a defined cohort without slower containment or suppressed reporting. Use existing PM/strategy board and QMS references; Quality confirms its own BAU, incident and scarce reviewer capacity for the single outcome roadmap, and inclusion implies no authority (XFI-04).

Fictional example (Fernhill): reduce repeat confirmed failures of the same failure mode among the corrective actions closed in the last two quarters, without slower containment or suppressed reporting. Owner: the accountable Quality human. Baseline: Unknown, to be measured from the QMS by the QMS steward by the end of January 2027. Target and deadline: set by the owner once the baseline exists. Limits: no hold lifted or narrowed by an agent, and no complaint left unreported. Review: monthly. Records live in the existing board and QMS, with their fields in [RECORDS.md](RECORDS.md).

### LOOPS

Each LOOP records: owner, trigger, last success, next due, time and cost limit, number of attempts, who hears about a missed run, and the fallback.

| Loop | Trigger | What it checks | Result and who gets it | Automated, or NOT AUTOMATED and who starts it |
|---|---|---|---|---|
| Event check | A complaint, test failure, hold or change | Current evidence and due obligations for the item | The Quality Lead and the owner of the item hear of it at once | NOT AUTOMATED until an event source is installed and tested. The Quality Lead starts it |
| Daily sweep (proposed) | Every working day | Open holds, overdue actions, calibration and training expiries, dropped acknowledgements | The exception list goes to the Quality Lead, then into the one decision queue | NOT AUTOMATED until a scheduler is installed and tested. The Quality Lead starts it |
| Weekly review | Weekly | Trends, CAPA verification, audit schedule and capacity | Findings go to the Quality Lead and the accountable Quality human | NOT AUTOMATED. The Quality Lead starts it |
| Monthly review | Monthly | Management review input, supplier performance and cost of poor quality | The accountable Quality human and the Executive owner | NOT AUTOMATED. The Quality Lead starts it |
| Quarterly review | Quarterly | Controls, competencies, recovery and autonomy | The accountable Quality human and the Executive owner | NOT AUTOMATED. The Quality Lead starts it |
| Weekly self-improvement retro | Weekly, once the shared rule and recipe are approved (see below) | This function's failure signals and its metric | The Quality Lead and the accountable Quality human | NOT AUTOMATED. The Quality Lead starts it |

### Loop rules

LOOPS: event-triggered complaint/test failure/hold/change; each run checks current evidence and due obligations; daily (proposed) review open holds, overdue actions, calibration/training expiries and dropped acknowledgements; weekly trends, CAPA verification, audit schedule and capacity; monthly management review input, supplier performance and cost of poor quality; quarterly review controls, competencies, recovery and autonomy. Configure frequencies from risk/obligations, not as a guarantee. Store owner, last successful run, next due, heartbeat, deadline, retry bound and escalation. Install and test event source/scheduler or mark NOT AUTOMATED and assign manual coverage. Alert independently on missed runs. Never treat absence of incoming data as absence of defects.

### GRAPHS

Each step records: owner, what must come first, how it is accepted, deadline, limits, number of attempts and next action. Steps live on the existing board.

The main graph runs: event -> scope/triage -> contain -> evidence -> independent challenge -> disposition decision -> apply/read-back -> corrective action -> effectiveness -> close/acknowledge; parallel safe tasks remain ready.

Every node owner, dependency revision, criteria, max time/attempt/cost, lease and next action. Bound rework (proposed two attempts then escalation; immediate serious-risk escalation). A blocked node does not complete or authorise a dependent node.

### First-week setup

1. **Goals.** The Lead proposes one to three GOALS from the owner's approved outcomes. The owner approves them. Done when each has an owner, a measure, and a baseline or a date to measure one.
2. **Loops.** The Lead sets up every loop in the table above. For each automated loop, run it once on time and once as a missed run, and check that the right person hears about the miss. Mark every other loop NOT AUTOMATED and name who starts it.
3. **Graphs.** Specialists put one GRAPH for each goal on the existing board. Done when every step has an owner and a way to accept it, and no step waits on itself.
4. **Dry run.** Take one real item through the whole sequence in SHADOW, with the challenge, the check and the read-back. Change nothing outside the workspace.
5. **Review.** The Lead shows the owner the goals, the loop states, the board and the dry run. The owner decides what may start.

The first goal area is the one with the most credible harm on the prioritised gap list from the first hour ([BOOTSTRAP/FIRST_HOUR.md](BOOTSTRAP/FIRST_HOUR.md)). The first loops to set up are the daily sweep and the event check. The item for the dry run is one real open NCR taken through triage, challenge, check and read-back in SHADOW, with no change to any live hold.

## Priorities and decision queue

Reserve urgent capacity. Prioritise credible harm, containment deadlines, escaped/systemic risk, then severity-adjusted cost/customer effects.

Decision queue: one accountable owner queue with risk, evidence, options, recommendation, cost, deadline and consequence of delay; urgent independent incident path bypasses ordinary queue. Escalate if Lead conflicted/suppressing/unavailable or material risk emerges after approval. Settled low-impact disagreements advisory. No automatic approvals from silence.

## Safe action protocol

Any action that changes something outside the workspace follows the action envelope and ledger in [RECORDS.md](RECORDS.md) and the controls in [DEPLOYMENT.md](DEPLOYMENT.md):

1. Freeze the intent: the canonical operation, with the exact item, quantity, revision and payload digest.
2. Confirm authority and limits: an exact approval binds the frozen item or finite manifest once; a standing one binds a finite route scope, cap, expiry and revision. A qualified human decision stays with that human.
3. Reserve the action and the aggregate exposure with Finance where relevant.
4. Check again just before acting: current policy, revocations, hold epoch, lease and limits, at the actual dispatch or last reversible boundary and not only at preflight (rule 10 in [CORE_RULES.md](CORE_RULES.md), XFI-02).
5. Act once, through the route's scoped identity.
6. Read back independently from the QMS and from each downstream gate that must see the change.
7. Reconcile with the physical and downstream state and close.

States: prepared -> reserved -> dispatching -> confirmed / definitely_not_executed / unknown -> reconciled. While a result is unknown, the reservation and the approval consumption are kept, the affected scope is treated as held and not contained, dependent actions are frozen, and there is no blind retry and no automatic clearing of a hold.

## Measures

| Measure | Formula and source | What it must not hide |
|---|---|---|
| Escaped defect rate | confirmed externally detected nonconforming delivered units/jobs / eligible delivered cohort; QMS + Ops/CX | report severity, suspected signals, lag and exposure; never suppress complaints |
| First-pass yield (where relevant) | conforming first attempts / all first attempts; MES/test/service | include failed/aborted attempts; separate rework and sampling coverage |
| Recurrence | linked repeated confirmed failure modes / eligible prior closed CAPAs in defined follow-up window; QMS | publish cohort size and open monitoring; no forced reclassification |
| Customer harm | count and severity of verified/suspected harms separately, affected population; CX/QMS | no offset by volume or cost |
| Time to contain | detection to verified effective containment; median, tail and breaches; incident logs | clock starts at first credible signal; distinguish partial containment |
| Audit findings | open by severity, repeat rate, overdue / due findings; QMS | independent sample, no reward for fewer reports |
| Cost of poor quality | scrap + rework + warranty + recall + confirmed failure losses, labour with allocation and estimates labelled; Finance | no double counts; separate prevention/investment and uncertain costs |
| Actions overdue | overdue open actions / due actions, by risk and ageing; QMS | freeze original due date; track extensions |
| Assurance and productivity | held-release violations, evidence gaps, qualification coverage, recovery drills, accepted outcomes per labour/agent cost, human interruption hours, approval latency | no autonomy promotion on speed alone; compare quality, risk, management time and cost |

## Measurement and management review

Use cohort/time window, source, owner, data freshness, coverage, baseline and target approved in profile. Publish unknowns, not zeros. Quality steward computes, independent verifier samples source and missingness; Finance reconciles costs. Suggested metrics are in the Measures table above.

Review weekly exceptions and monthly trends, management review at locally mandated intervals: performance versus goals, risk, complaints, supplier and audit status, effectiveness, changes, resources and decisions. Accountable human owns decisions with minutes/actions/due date. For low volume, counts with exposure and qualitative review, no misleading rates.

## Weekly self-improvement retro

- **Failure signals:** escaped defects; corrective actions overdue or found ineffective; expired calibration or training; holds missed or lifted without evidence; pass results that a recheck overturned.
- **Metric:** escaped defects confirmed that week, each with the week it was released.

### Retro duty

Hold one every week under the shared core rule `core/WEEKLY_RETRO.md`, with the shared recipe `weekly-retro`. Both are proposed separately. This duty starts when they are approved; the links and the rule's SHA-256 are added here then.

## Learning and adaptation

Record evidence and hypotheses in existing NCR/CAPA or lesson record; identify smallest fix, owner, cost, baseline/target, evaluation, rollback. Repeated material failures produce an enforceable check or justified independently verified alternative. Use bounded improvement experiments and predeclared guardrails. A single feedback item is not policy; distinguish task correction, authenticated scoped durable policy and proposal. Protect findings from alteration. Review evidence of improvement and unintended overhead. Sanitised cross-business learning only if authorised. Promote by scope with incident history, negative cases, verified outcomes, management time/cost, rollback and owner expiry; material incident or missing control suspends affected autonomy. Reauthorise after correction.
