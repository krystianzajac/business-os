# Master playbook, v1.0 candidate

## Architecture and ownership
Common v0.2 candidate -> Quality universal rules -> authenticated tightening-only business overlay -> private profile and actual enforcement. Pinned by COMMON_PIN.md. Main retains v0.1 and existing Coding v6.10/GTM v1.2 pins. No live deployment on this dependency. A legal entity may use multiple tools, not multiple authoritative copies of the same record.

Executive accountable leadership / independent Quality authority
  | protected escalation and disposition (outside delivery control)
Quality Lead -> risk/quality specialist -> process owner (Ops/Engineering/CX)
  | independent DA + evidence verifier -> qualified authority / controlled executor
  | QMS record and status -> downstream release / allocation / dispatch gates
  | Finance exposure + PM dependencies + Legal/IT/People where applicable

## Logical role contracts
| Role | Inputs and deliverables | Boundary |
|---|---|---|
| Accountable Quality human/deputy | Authenticated mandate, competence, dispositions, stop/restart, review of systemic risks | Independent of the affected production outcome; cannot waive law; route conflicts to independent higher authority or external qualified delegate |
| Lead | Goals, priority, assignment, resource bounds, exceptions, scorecard, accepted handoffs | Orchestrator, not sole author/approver/verifier; no hold override |
| QMS steward / specialist | Controlled record index, NCR triage, risk analysis, CAPA preparation, sampling and audit planning | Cannot manufacture measurements, alter signed records, approve own changes or close own major CAPA |
| Process owner | Actual control execution, inspection, evidence, correction and action implementation | Owns performance; no disposition of own NCR or lift of hold |
| Inspector / technical specialist | Valid observations from qualified people/instruments; sample provenance and method | Qualifications checked; does not approve own failed output; independent witness where required |
| Standing Devil's Advocate | Early challenge, systemic risk, recurrence, material findings | No edit of reviewed artefact, no release; protected direct escalation |
| Independent verifier/auditor | Compare requirements with original evidence, negative tests, frozen scope; audit unbiased samples | Separate from work, direct evidence access, read-only apart from append-only findings; no execution/approval |
| Executor | Scoped record writes and containment/release through tested gateway; receipts | Not broad admin, no decision rights; no bypass through integrations |
| Runtime/data steward (IT/shared) | Identity, health, backup, recovery and access proofs | Outside departmental permission control |

Small: human quality authority plus process owner, shared Lead/specialist, on-demand independent DA/verifier (human/external if needed), controlled executor. Combine compatible analysis roles only. Large: supplier quality, field quality, audit and technical pods; independence stays protected at each site. Never allow conflicted auditors to audit their own work. If independent reviewer unavailable, record BLOCKED for material release and advance analysis. No permanently running role simply to fill a chart.

## Risk, autonomy, execution
Use common semantic classes in every handoff; local labels Q0-Q4 are not convertible by number to Coding or GTM.
| Local | Common | Examples and minimum review |
|---|---|---|
| Q0 | INTERNAL_LOW | Non-sensitive draft analysis, deterministic checks; no material effects |
| Q1 | ROUTINE_BOUNDED | Existing controlled evidence capture, routine conforming low-impact dispositions where eligible; validated checks plus DA sampling |
| Q2 | NEW_OR_CHANGED | New method, proposed SOP or sampling change; early independent challenge and verification before consequential use |
| Q3 | CONSEQUENTIAL | Failed batch, suspected harm, hold/lift, recall, material deviation, safety release, records with consequential triggers; independent DA and verifier, qualified decisions as required; urgent containment does not wait for debate |
| Q4 | PROHIBITED | Fabrication, unsafe/unlawful waiver, falsified training, unauthorised data/access, release despite hold; never execute |
Highest aggregate actual consequence wins, even for a record write with automated triggers. Risk is not authority. Unknown rises to Q3 pending triage. L0 shadow; L1 supervised exact finite operations with independent safety controls and coordinated exclusive writer; L2 controlled bounded repeat actions; L3 eligible new bounded internal/procedural work under explicit mandate, not new protected disposition or safety policy. Route modes DISABLED/SHADOW, SUPERVISED, CONTROLLED_AUTONOMOUS, HUMAN_EXECUTED per common contract. All live writes disabled initially. Human-only decisions cannot be converted to agent decisions by exact approval; a controlled executor may apply the exact human decision only if allowed and independently checked. Exact authority binds immutable item/manifest and one-use per row; standing binds finite route scope, cap, expiry, revision and revocation. Instructors cannot approve merely by assigning tasks. Owner can tighten quorum/mandatory reviews. Review evidence and permission separate.

## Work engine
GOALS: goal ID, approved outcome, baseline, denominator, target, deadline, owner, resources, constraints, guardrail and evaluation window. E.g. reduce recurrence in a defined cohort without slower containment or suppressed reporting. Use existing PM/strategy board and QMS references; Quality confirms its own BAU, incident and scarce reviewer capacity for the single outcome roadmap, and inclusion implies no authority (XFI-04).
LOOPS: event-triggered complaint/test failure/hold/change; each run checks current evidence and due obligations; daily (proposed) review open holds, overdue actions, calibration/training expiries and dropped acknowledgements; weekly trends, CAPA verification, audit schedule and capacity; monthly management review input, supplier performance and cost of poor quality; quarterly review controls, competencies, recovery and autonomy. Configure frequencies from risk/obligations, not as a guarantee. Store owner, last successful run, next due, heartbeat, deadline, retry bound and escalation. Install and test event source/scheduler or mark NOT AUTOMATED and assign manual coverage. Alert independently on missed runs. Never treat absence of incoming data as absence of defects.
GRAPHS: event -> scope/triage -> contain -> evidence -> independent challenge -> disposition decision -> apply/read-back -> corrective action -> effectiveness -> close/acknowledge; parallel safe tasks remain ready. Every node owner, dependency revision, criteria, max time/attempt/cost, lease and next action. Reserve urgent capacity. Prioritise credible harm, containment deadlines, escaped/systemic risk, then severity-adjusted cost/customer effects. Bound rework (proposed two attempts then escalation; immediate serious-risk escalation). A blocked node does not complete or authorise a dependent node.

Decision queue: one accountable owner queue with risk, evidence, options, recommendation, cost, deadline and consequence of delay; urgent independent incident path bypasses ordinary queue. Escalate if Lead conflicted/suppressing/unavailable or material risk emerges after approval. Settled low-impact disagreements advisory. No automatic approvals from silence.

## Weekly self-improvement retro

Hold one every week under the shared core rule `core/WEEKLY_RETRO.md` ([read it](../../core/WEEKLY_RETRO.md); SHA-256 `6e4a602a5398779dbfa09d389837df626365acc59cf2ea53ccea2c6537b918c4`), with the recipe [`weekly-retro`](../../recipes/weekly-retro/RECIPE.md).

- **Failure signals:** escaped defects; corrective actions overdue or found ineffective; expired calibration or training; holds missed or lifted without evidence; pass results that a recheck overturned.
- **Metric:** escaped defects confirmed that week, with the number of units or jobs released.

## Measures and management review
Use cohort/time window, source, owner, data freshness, coverage, baseline and target approved in profile. Publish unknowns, not zeros. Quality steward computes, independent verifier samples source and missingness; Finance reconciles costs. Suggested metrics:
| Measure | Definition / source | Anti-gaming |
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
Review weekly exceptions and monthly trends, management review at locally mandated intervals: performance versus goals, risk, complaints, supplier and audit status, effectiveness, changes, resources and decisions. Accountable human owns decisions with minutes/actions/due date. For low volume, counts with exposure and qualitative review, no misleading rates.

## Learning and adaptation
Record evidence and hypotheses in existing NCR/CAPA or lesson record; identify smallest fix, owner, cost, baseline/target, evaluation, rollback. Repeated material failures produce an enforceable check or justified independently verified alternative. Use bounded improvement experiments and predeclared guardrails. A single feedback item is not policy; distinguish task correction, authenticated scoped durable policy and proposal. Protect findings from alteration. Review evidence of improvement and unintended overhead. Sanitised cross-business learning only if authorised. Promote by scope with incident history, negative cases, verified outcomes, management time/cost, rollback and owner expiry; material incident or missing control suspends affected autonomy. Reauthorise after correction.
