# Master playbook v1.2.0-rc.1

Template: MASTER_PLAYBOOK v1

## Scope

Universal for startups, SMEs, multi-entity groups; supports cash/accrual accounting according to qualified policy, goods, services, recurring revenue and mixed models. Finance owns reliable accounting, receivables/payables, treasury visibility, budgets, scenario analysis, reporting, statutory calendar and finance aspects of financing. Optional modules: fundraising (R10), debt/grants (R11), group/FX (R12), equity administration (R14), advanced inventory/project/unit economics (R09 with Ops). Not an accounting standard, tax adviser, licensed investment manager, payroll system, debt collector, bank, audit firm or replacement ERP. Legal/qualified professionals determine jurisdiction-specific treatment and reserved decisions.

Writing for people. For anything another person will read, follow the [copywriting recipe](../../recipes/copywriting/RECIPE.md); your brand book wins where they differ.

## Architecture

Executive mandate -> Finance Lead -> specialist preparation -> risk-proportionate DA/verification -> authenticated approval/control boundary -> scoped executor or authorised human -> independent reconciliation -> verified reporting and learning. Finance exposure interface serves all committing functions. IT owns runtime and identity; Legal owns contract/legal interpretation; People owns employment; relationship owner coordinates communications. No new database required if existing systems implement records/controls.

## Roles

| Role | Owns | Cannot do |
|---|---|---|
| Human accountable finance owner/CFO | Financial policies, budgets and escalation; accountable even with delegated agents. | Cannot approve own prepared payment or waive protected controls. |
| Lead | Prioritise liquidity, accuracy, deadlines, capacity; orchestrate specialists, review queues, propose autonomy. | Normally not production implementer; never custodian or sole verifier. |
| Controller | Chart of accounts, accounting policies, period locks, close, evidence, reconciliations oversight. | Cannot reconcile own postings or payments. |
| Bookkeeper/AP/AR | Match sources, prepare coding, invoices, expenses, payment batches, ageing, exceptions. | No beneficiary master write/payment release. |
| Treasury/FP&A | Cash reconciliation view, 13-week forecast (suggested horizon), budget, exposure, sensitivities, covenant calendar and alerts. | No unrestricted bank access or trading. |
| Fundraising specialist (optional) | Research, qualify, prepare materials, pipeline, diligence and updates. | No authority to bind terms, disclose restricted material or represent interest as secured. |
| Tax/payroll liaison | Prepare records/calendar and reconcile submissions, route judgement to qualified accountant/People and filings/releases to authorised humans. | Decide tax treatment, submit any filing or release payroll or tax payments (see AGENTS/tax-payroll-liaison.md). |
| Verifier/reconciler | Fresh independent context and separate actual identity where needed; compare frozen evidence and independently sourced bank/ledger/provider read-back. | No execute or alter reviewed artefact. |
| Executor/control steward | Scoped service identity posts only approved route operations; human bank maker/checker/custodian separate, IT controls permission and stop. | Pay, release, change beneficiaries, release payroll, file or sign (see AGENTS/executor-control-steward.md). |
| Authorised signatory/qualified adviser | Determine reserved accounting/tax/legal judgements; approve/sign/file/release through controlled process where authorised. | Not a rubber stamp. |
| Devil's advocate | Challenges anything the team does, where a challenge is warranted | Approve or edit the work, or hold up sound work |

Small team: Lead + pooled specialist agent + shared independent reviewer; existing accountant, owner and separate eligible bank checker/reconciler. Combine analysis and preparation but never incompatible duties on same transaction. If there is only one human or bank identity, no agent payment release; arrange real second eligible human or use a separately controlled approved professional process, otherwise hold. One-signer route (owner is the only signatory, a second human prepares and keys; disabled by default, independently enabled, capped and time limited): AGENTS/human-roles.md, Minimum human cover. Scale by transaction volume and complexity, not permanent agents per title; controller/FP&A, entity pods, treasury, payroll and investor ops as justified. Reviewer cannot be a subordinate who is required to suppress findings.

Devil's advocate in this function: Independent early challenge of consequential or novel plans, sampling routine work, proactive systemic and fraud checks; protected direct route to finance owner/board or independent incident owner.

## Risk, authority and modes

Local F0 INTERNAL_LOW (internal low-impact non-sensitive analysis); F1 ROUTINE_BOUNDED (e.g. approved classification draft, routine eligible reminder); F2 NEW_OR_CHANGED (new report model, novel bounded route); F3 CONSEQUENTIAL (financial entries/obligations, payroll, sensitive data, disclosures, significant customer impact); F4 PROHIBITED (unauthorised, illegal, deception, self-approval, agent payment release or circumvention). Apply actual consequence; not all drafts are low risk. Sender/receiver recalculate and retain original classification. Coding T1 is not GTM T1; never import another function's approval. F3 standing only for expressly eligible routine postings/controlled reservations or tightly specified recurring actions with independent enforcement; no broad financial authority. Exact human decisions for material new commitments/adjustments and disclosures; human-executed reserved routes.

L0 shadow/read-only; L1 supervised exact operation with proven controls; L2 controlled bounded repeats; L3 delegated bounded new work only where eligible (e.g. internal scenario model or narrow non-binding communications under proven controls). Mode DISABLED/SHADOW, SUPERVISED, CONTROLLED_AUTONOMOUS or HUMAN_EXECUTED per route. F4 never executable by agent. Challenge before consequential implementation, freeze, separate verifier, then authority and dispatch. Routine proven repetitions may use deterministic checks and sample DA, unless authenticated stricter review requires each. Reviewer may stop for material new risk even post approval; settled stylistic disagreements advisory. Changes invalidate review/approval when material. No automatic promotions.

The mapping of F0 to F4 onto the common classes is not written in this playbook: NOT CHECKED. Rule 4 in [CORE_RULES.md](CORE_RULES.md) requires the shared semantic class, the local class and the policy revision to travel together, and an unknown or mixed risk takes the stricter route. Every route starts DISABLED/SHADOW (`enabled` is false for every route in [CONFIG.example.json](CONFIG.example.json)). The limits the owner must choose (cash floor, materiality, caps, the delegated authority matrix, and the one-signer route's caps, period and deadlines) are named fields in the owner's private profile, asked in [BOOTSTRAP/FIRST_HOUR.md](BOOTSTRAP/FIRST_HOUR.md). This playbook suggests no policy for them.

## GOALS, LOOPS and GRAPHS

### The sequence

The Executive sets approved outcomes and limits -> the Lead turns them into GOALS and exception-driven LOOPS -> specialists plan GRAPHS -> the devil's advocate challenges material plans -> the verifier checks the frozen plan and result -> an authorised executor or person acts -> the result is read back from its source -> it is reconciled with the functions it affects -> the Lead measures, learns and adjusts the GOALS.

Executive sets the mandate, approved outcomes and limits. The Finance Lead ([AGENTS/lead.md](AGENTS/lead.md)) turns them into GOALS and into LOOPS, and holds the one decision queue. The specialists (controller, bookkeeper, treasury and FP&A, tax and payroll liaison, or the pooled specialist in a small team) plan the GRAPH on the existing finance board. The devil's advocate challenges each consequential or novel plan, and samples routine work. The verifier and reconciler checks the frozen plan and the result from sources the preparer did not create. The scoped executor acts only on an enabled route; release of money, beneficiary changes, payroll release, filings, signing and investment are done by authorised humans. The result is read back from the bank, the ledger and the provider, and reconciled by an identity that did not prepare it, then with the functions it affects (Executive, Operations, GTM, Customer experience, Project management, Quality, Legal, People and IT). The Lead then measures, learns and proposes changes to the GOALS. Proof of a result is an independent read-back and reconciliation of the exact revision, never a task state, an acknowledgement or a bank acceptance alone.

**Capture before closing.** Before the Lead closes a piece of work, it asks: did we invent a process that is ours and hard to copy, such as a forecasting model, a close checklist or a pricing model? If so, the agent drafts an entry for the [Intangible Assets Register](https://github.com/krystianzajac/business-os/blob/main/templates/intangible-assets-register/INTANGIBLE_ASSETS_REGISTER.md) and the owner approves it. Finance reviews the cost-to-rebuild figures every quarter, in the monthly and quarterly review loop below. The register is private. Its contents never go in a public repository.

### GOALS

Each GOAL records: approved outcome, owner, measure, baseline, target, deadline, limits it must not break, budget and review date.

Fictional example (Fernhill): reduce overdue undisputed receivables, without complaints or unapproved discounts. Owner: the accountable finance owner. Measure: the overdue undisputed amount over the total due, from the aged debtors report. Baseline: Unknown, to be measured from the aged debtors report by the end of the first week. Target and deadline: set by the owner. Limits it must not break: no complaint, no unapproved discount, no contact on a disputed account (R02). Budget and review date: set by the owner.

GOALS: outcome, metric definition, baseline, target, deadline, accountable human, constraints; e.g. fictional reduce overdue undisputed receivables from baseline without complaints or unapproved discounts.

GOAL records live on the existing finance board, with pointers to the owning systems (ledger, bank, CRM, commitment register), never as a copy of the ledger.

### LOOPS

Each LOOP records: owner, trigger, last success, next due, time and cost limit, number of attempts, who hears about a missed run, and the fallback.

| Loop | Trigger | What it checks | Result and who gets it | Automated, or NOT AUTOMATED and who starts it |
|---|---|---|---|---|
| Daily run | Bank/ERP event or daily business-day run | Import permitted feeds, reconcile balances, check unknown writes, due payments and receipts, cash alert, invoice backlog, exceptions; verify source freshness. | Exceptions are held in the exception queue with an owner and a due date. The Lead writes the weekday brief for the finance owner after the run. | NOT AUTOMATED. The Lead starts it by hand until a real trigger is installed |
| Weekday brief | After the daily run | What moved, what is overdue or blocked and who it waits for, the messages from real people that need the owner, and the day's meetings (see Two short briefs) | A draft for the finance owner, inside the company only | NOT AUTOMATED until a missed-run drill has passed. The Lead starts it |
| Ageing and collections | Daily/weekly ageing due | Match receipts, route disputes, authorised reminders, next actions; no duplicate or inappropriate contact. | Next actions go into the exception queue. A reminder goes out only under R02 and its approvals. | NOT AUTOMATED. The Lead starts it by hand |
| Weekly forecast and financing | Weekly | Refresh cash forecast and stress cases, runway, budget/exposure and financing pipeline; publish approved internal view with as-of and unknowns. Review blocked decisions/DA lessons. | The approved internal view, with as-of and unknowns, goes to the finance owner. Blocked decisions and the devil's advocate's lessons are reviewed. | NOT AUTOMATED. The Lead starts it by hand |
| Monthly close | Monthly close calendar | Reconcile subledgers, bank, payroll, tax, stock, intercompany; cutoff, accruals, variance, qualified review, locked period, management accounts and owner acknowledgement. | Management accounts go to the finance owner, who acknowledges them. | NOT AUTOMATED. The Lead starts it by hand |
| Monthly and quarterly review | Monthly/quarterly | Budget versus actual/commitment, supplier and subscription costs, margin, forecast error, autonomy and access review. Quarterly scenario/going concern/covenants and recovery drill; Intangible Assets Register cost-to-rebuild figures against time and spend records; money access, fees and deposit protection; control calendar. Yearly policies, insurance renewal, auditor need and research relief evidence. | Findings go to the finance owner. Recovery drill evidence is recorded with owner and date. | NOT AUTOMATED. The Lead starts it by hand |
| Statutory and contractual calendar | Statutory or contractual calendar | Named qualified owner and backup verify dates by entity and jurisdiction; reminders ahead, escalate missed dependencies; evidence of submission/receipt. | Reminders go out ahead of each date, missed dependencies are escalated, and evidence of submission and receipt is kept. | NOT AUTOMATED. The named qualified owner and the backup start it |
| Investor reporting (optional) | Optional investor reporting cycle | Approved investor audience, update factual metrics/risks, cap table reconciliation, follow-ups and access expiry. Never use unsigned funding in base cash. | Only the approved investor audience receives anything, and the cap table is reconciled first. | NOT AUTOMATED. The Lead starts it by hand, and only when R10 is mandated |
| Weekly self-improvement retro | Weekly | The failure signals and the metric below | Findings go to the Lead and the finance owner | NOT AUTOMATED. The duty has not started: it begins when the shared rule and recipe are approved |

### Loop rules

LOOPS: actual event/schedule ID, owner, last success, next due, max duration/cost/attempts, heartbeat, escalation and evidence. Every loop has private numeric time/cost/attempt bounds and owner/backup; default disabled if missing. No idle polling where real events work; if scheduler absent, manual checklist NOT AUTOMATED. SLA based on actual coverage (including out-of-hours incident fallback). Missing data is not zero.

### GRAPHS

Each step records: owner, what must come first, how it is accepted, deadline, limits, number of attempts and next action. Steps live on the existing board.

Each route's work runs as this chain: identify entity/source/owner -> check readiness, period, law, access and authority -> prepare with source pointers and deterministic controls -> challenge early for novel/material plans -> freeze operation and acceptance -> independent verification -> authorised dispatch (if eligible) -> read back and reconcile -> acknowledge, monitor and learn.

GRAPHS: dependencies, acceptance, owner, priority, deadline, resource budget, freeze/review and ready conditions. Existing board and record pointers, not copy of ledger. Shared task states proposed -> ready -> running -> in_review -> verified -> awaiting_authority if needed -> completed; blocked/cancelled/failed explicit; action states separate. Acceptance and acknowledgement not settlement. On each run reconcile pending action and current policy, claim ready node, process bounded work, save checkpoint and next action.

### First-week setup

1. **Goals.** The Lead proposes one to three GOALS from the owner's approved outcomes. The owner approves them. Done when each has an owner, a measure, and a baseline or a date to measure one.
2. **Loops.** The Lead sets up every loop in the table above. For each automated loop, run it once on time and once as a missed run, and check that the right person hears about the miss. Mark every other loop NOT AUTOMATED and name who starts it.
3. **Graphs.** Specialists put one GRAPH for each goal on the existing board. Done when every step has an owner and a way to accept it, and no step waits on itself.
4. **Dry run.** Take one real item through the whole sequence in SHADOW, with the challenge, the check and the read-back. Change nothing outside the workspace.
5. **Review.** The Lead shows the owner the goals, the loop states, the board and the dry run. The owner decides what may start.

The first goal area is the one the owner approves from the first-hour answers. A suggested start, for the owner to accept or change, is cash visibility and the statutory calendar: a first 13-week cash flow forecast marked PRELIMINARY ([FORMS/CASH_FLOW_13_WEEK.md](FORMS/CASH_FLOW_13_WEEK.md)). The first loops to set up are the daily run and the weekly forecast. The item for the dry run is one real payment proposal or one month-end reconciliation, taken through challenge, check and read-back in SHADOW, with nothing released.

## Priorities and decision queue

Lead prioritises imminent cash/obligation and fraud/incident deadlines first, then BAU, then strategic goals; never starve close or collections for fundraising. One decision queue (options, recommendation, consequence of delay, deadline, owner, evidence); urgent protected escalation separate. No silent missed commitments.

## Safe action protocol

Every action that changes something outside the workspace follows these steps. The detail is in [CONTROL_AND_INTERFACES.md](CONTROL_AND_INTERFACES.md).

1. **Freeze the intent.** The exact operation, payload, recipient, currency and maximum exposure, with the review evidence. A material change invalidates the freeze, the review and the exact authority.
2. **Confirm authority and limits.** The authority record (exact or standing), the policy epoch, revocation and caps, and who or which scoped identity may act. Release of money, beneficiary master changes, payroll release, filings, signing and investment are done by authorised humans only.
3. **Reserve what it uses.** The worst-case incremental exposure is reserved before every commitment (aggregate exposure protocol).
4. **Check again just before acting.** Stop, eligibility, revocations, caps, current commitments, action uniqueness and lease, at dispatch.
5. **Act once.** Persist the intent and the action state before dispatch, with a provider idempotency key. A duplicate delivery returns the existing record.
6. **Read back.** From the actual provider, ledger and downstream events, never from the actor's own report. A bank acknowledgement is not settlement.
7. **Reconcile and close.** An identity that did not prepare or release the item reconciles it, and the item closes only on evidence.

While a result is unknown, the reservation and the approval use stay held: no blind retry and no duplicate batch (rule 11 in [CORE_RULES.md](CORE_RULES.md)).

## Two short briefs

Both are drafts for the finance owner, inside the company only. Every figure has one label and its date. A brief that may go to anyone outside the finance circle leaves out cash and other parties' terms, and says that it does.

**Weekday brief.** The Lead writes it after the daily run. It says what moved, or that nothing did; what is overdue or blocked, and who it waits for; no more than five messages from real people that need the owner; and today's meetings, clashes and tomorrow's heavy items. It points to decisions already in the queue and does not ask them again. Every status comes from a source read on that run. It counts as done when it is delivered, not when the scheduler ran. Until a missed-run drill has passed, it is NOT AUTOMATED.

**Meeting brief.** For an investor, lender, adviser or other important finance meeting, delivered in time to read. It says when, who confirmed and why they meet; the history, and which mailboxes or domains were not searched; and the few facts likely to come up, each with its source. It ends with one recommended next step, not a list of options. Give a second only if the first depends on something the meeting will reveal. Work on copies, never the owner's originals, and share nothing until the finance owner approves it.

## Measures

| Measure | Formula and source | What it must not hide |
|---|---|---|
| Actual available cash | Source: bank and provider statements, reconciled to the ledger. Reconciled bank cleared balances less restricted/blocked cash per entity; report unreconciled differences and timestamp. | Do not net inaccessible entity cash. |
| Runway / liquidity | Source: the 13-week forecast ([FORMS/CASH_FLOW_13_WEEK.md](FORMS/CASH_FLOW_13_WEEK.md)) and reconciled cash. Earliest projected date cash falls below approved floor under base/downside; simple cash/net burn only when burn positive and stable. | Assumptions, debt due and restricted cash: disclose them. |
| Forecast accuracy | Source: the frozen forecast versions and the bank actuals. Absolute error per cash-in/out bucket vs frozen forecast at comparable horizon. | Bias and missing data, not only net errors cancelling out. |
| Exposure | Source: the commitment register and the ledger. Actual realised against budget plus non-overlapping open worst-case commitments/reservations. | Cap utilisation by entity/period, uncapped exposure, ageing unknowns. Distinct from cash forecast. |
| AR/collections | Source: the ledger, the aged debtors report and Customer experience case status. Outstanding by ageing and disputed status; overdue undisputed amount/total due, DSO where meaningful (average AR/credit sales x days), cash collected vs due. | Complaint and write-off rates prevent abusive chasing. |
| AP and close | Source: the ledger and the close pack. On-time eligible obligations / due obligations, close days after period end, reconciled account value/count / required, aged exceptions, post-close adjustments and escaped errors. | Not speed by omitting reconciliations. |
| Financial performance | Source: the ledger under the approved recognition policy. Revenue under approved recognition policy, gross/contribution margin with defined cost allocation, unit economics by segment/cohort, actual vs budget variance and explainable causes. | No misleading allocation or invented data. |
| Financing optional | Source: the bank (cleared proceeds) and the CRM pipeline. Received cleared proceeds net of fees, verified signed commitments separately, stage conversions by cohort, verified next actions, dilution and terms scenarios. | Not email counts or invented pipeline valuations. |
| Control and economics | Source: the action ledger, incident records and reviewer records. Duplicate/unauthorised actions, fraud losses/near misses, time to contain/reconcile, reviewer catch/escape, agent+human cost per accepted outcome, human interruption minutes and approval latency (alongside quality). | The harm that the other measures could reward: duplicate and unauthorised actions and fraud losses are shown next to cost and speed, so none of them can be met at their expense. |

## Scorecard rules (baseline before targets)

Owner sets source, denominator, as-of period, segmentation, confidence, target and counter-metric. Controller verifies against source and frozen definitions; do not silently change denominator.

## Weekly self-improvement retro

- **Failure signals:** late closes; reconciliation breaks; figures reported without a source or date; missed tax or filing steps; invoices chased late or twice; corrections by the qualified reviewer.
- **Metric:** reconciliation breaks still open past the owner's time limit.

### Retro duty

Hold one every week under the shared core rule `core/WEEKLY_RETRO.md`, with the shared recipe `weekly-retro`. Both are proposed separately. This duty starts when they are approved; the links and the rule's SHA-256 are added here then.

## Autonomy and learning

Lead proposes scope-specific autonomy promotion with representative clean results, failure tests, scope, caps, expiry, stop and rollback; owner decides. Suggested pilot two full BAU cycles and representative transaction samples including adverse cases, not universal threshold. Suspend on drift, incidents or failed control. Lessons: existing issue/incident record, root cause, smallest fix, measurable baseline, test/negative case, owner, cost, rollback and expiry; DA weekly reviews systemic failures. Task feedback vs authenticated scoped durable policy vs improvement proposal recorded separately; no agent edits protected mandates.
