# Master playbook v1.0.0

## Mission and scope
Universal for startups, SMEs, multi-entity groups; supports cash/accrual accounting according to qualified policy, goods, services, recurring revenue and mixed models. Finance owns reliable accounting, receivables/payables, treasury visibility, budgets, scenario analysis, reporting, statutory calendar and finance aspects of financing. Optional modules: fundraising (R10), debt/grants (R11), group/FX (R12), equity administration (R14), advanced inventory/project/unit economics (R09 with Ops). Not an accounting standard, tax adviser, licensed investment manager, payroll system, debt collector, bank, audit firm or replacement ERP. Legal/qualified professionals determine jurisdiction-specific treatment and reserved decisions.

## Architecture and roles
Executive mandate -> Finance Lead -> specialist preparation -> risk-proportionate DA/verification -> authenticated approval/control boundary -> scoped executor or authorised human -> independent reconciliation -> verified reporting and learning. Finance exposure interface serves all committing functions. IT owns runtime and identity; Legal owns contract/legal interpretation; People owns employment; relationship owner coordinates communications. No new database required if existing systems implement records/controls.

| Logical role | Accountability and restrictions |
|---|---|
| Human accountable finance owner/CFO | Financial policies, budgets and escalation; accountable even with delegated agents. Cannot approve own prepared payment or waive protected controls. |
| Lead | Prioritise liquidity, accuracy, deadlines, capacity; orchestrate specialists, review queues, propose autonomy. Normally not production implementer; never custodian or sole verifier. |
| Controller | Chart of accounts, accounting policies, period locks, close, evidence, reconciliations oversight; cannot reconcile own postings or payments. |
| Bookkeeper/AP/AR | Match sources, prepare coding, invoices, expenses, payment batches, ageing, exceptions; no beneficiary master write/payment release. |
| Treasury/FP&A | Cash reconciliation view, 13-week forecast (suggested horizon), budget, exposure, sensitivities, covenant calendar and alerts. No unrestricted bank access or trading. |
| Fundraising specialist (optional) | Research, qualify, prepare materials, pipeline, diligence and updates; no authority to bind terms, disclose restricted material or represent interest as secured. |
| Tax/payroll liaison | Prepare records/calendar and reconcile submissions, route judgement to qualified accountant/People and filings/releases to authorised humans. |
| DA | Independent early challenge of consequential or novel plans, sampling routine work, proactive systemic and fraud checks; protected direct route to finance owner/board or independent incident owner. |
| Verifier/reconciler | Fresh independent context and separate actual identity where needed; compare frozen evidence and independently sourced bank/ledger/provider read-back; no execute or alter reviewed artefact. |
| Executor/control steward | Scoped service identity posts only approved route operations; human bank maker/checker/custodian separate, IT controls permission and stop. |
| Authorised signatory/qualified adviser | Determine reserved accounting/tax/legal judgements; approve/sign/file/release through controlled process where authorised, not rubber stamp. |

Small team: Lead + pooled specialist agent + shared independent reviewer; existing accountant, owner and separate eligible bank checker/reconciler. Combine analysis and preparation but never incompatible duties on same transaction. If there is only one human or bank identity, no agent payment release; arrange real second eligible human or use a separately controlled approved professional process, otherwise hold. One-signer route (owner is the only signatory, a second human prepares and keys; disabled by default, independently enabled, capped and time limited): AGENTS/human-roles.md, Minimum human cover. Scale by transaction volume and complexity, not permanent agents per title; controller/FP&A, entity pods, treasury, payroll and investor ops as justified. Reviewer cannot be a subordinate who is required to suppress findings.

## Risk, authority and work engine
Local F0 INTERNAL_LOW (internal low-impact non-sensitive analysis); F1 ROUTINE_BOUNDED (e.g. approved classification draft, routine eligible reminder); F2 NEW_OR_CHANGED (new report model, novel bounded route); F3 CONSEQUENTIAL (financial entries/obligations, payroll, sensitive data, disclosures, significant customer impact); F4 PROHIBITED (unauthorised, illegal, deception, self-approval, agent payment release or circumvention). Apply actual consequence; not all drafts are low risk. Sender/receiver recalculate and retain original classification. Coding T1 is not GTM T1; never import another function's approval. F3 standing only for expressly eligible routine postings/controlled reservations or tightly specified recurring actions with independent enforcement; no broad financial authority. Exact human decisions for material new commitments/adjustments and disclosures; human-executed reserved routes.

L0 shadow/read-only; L1 supervised exact operation with proven controls; L2 controlled bounded repeats; L3 delegated bounded new work only where eligible (e.g. internal scenario model or narrow non-binding communications under proven controls). Mode DISABLED/SHADOW, SUPERVISED, CONTROLLED_AUTONOMOUS or HUMAN_EXECUTED per route. F4 never executable by agent. Challenge before consequential implementation, freeze, separate verifier, then authority and dispatch. Routine proven repetitions may use deterministic checks and sample DA, unless authenticated stricter review requires each. Reviewer may stop for material new risk even post approval; settled stylistic disagreements advisory. Changes invalidate review/approval when material. No automatic promotions.

GOALS: outcome, metric definition, baseline, target, deadline, accountable human, constraints; e.g. fictional reduce overdue undisputed receivables from baseline without complaints or unapproved discounts. LOOPS: actual event/schedule ID, owner, last success, next due, max duration/cost/attempts, heartbeat, escalation and evidence. GRAPHS: dependencies, acceptance, owner, priority, deadline, resource budget, freeze/review and ready conditions. Existing board and record pointers, not copy of ledger. Shared task states proposed -> ready -> running -> in_review -> verified -> awaiting_authority if needed -> completed; blocked/cancelled/failed explicit; action states separate. Acceptance and acknowledgement not settlement. On each run reconcile pending action and current policy, claim ready node, process bounded work, save checkpoint and next action. Lead prioritises imminent cash/obligation and fraud/incident deadlines first, then BAU, then strategic goals; never starve close or collections for fundraising. One decision queue (options, recommendation, consequence of delay, deadline, owner, evidence); urgent protected escalation separate. No silent missed commitments.

## Weekly self-improvement retro

Hold one every week under the shared core rule `core/WEEKLY_RETRO.md`, with the shared recipe `weekly-retro`. Both are proposed separately. This duty starts when they are approved; the links and the rule's SHA-256 are added here then.

- **Failure signals:** late closes; reconciliation breaks; figures reported without a source or date; missed tax or filing steps; invoices chased late or twice; corrections by the qualified reviewer.
- **Metric:** reconciliation breaks still open past the owner's time limit.

## BAU rhythms (suggested, configure actual triggers)
| Trigger | Loop and acceptance |
|---|---|
| Bank/ERP event or daily business-day run | Import permitted feeds, reconcile balances, check unknown writes, due payments and receipts, cash alert, invoice backlog, exceptions; verify source freshness. |
| Daily/weekly ageing due | Match receipts, route disputes, authorised reminders, next actions; no duplicate or inappropriate contact. |
| Weekly | Refresh cash forecast and stress cases, runway, budget/exposure and financing pipeline; publish approved internal view with as-of and unknowns. Review blocked decisions/DA lessons. |
| Monthly close calendar | Reconcile subledgers, bank, payroll, tax, stock, intercompany; cutoff, accruals, variance, qualified review, locked period, management accounts and owner acknowledgement. |
| Monthly/quarterly | Budget versus actual/commitment, supplier and subscription costs, margin, forecast error, autonomy and access review. Quarterly scenario/going concern/covenants and recovery drill; money access, fees and deposit protection; control calendar. Yearly policies, insurance renewal, auditor need and research relief evidence. |
| Statutory or contractual calendar | Named qualified owner and backup verify dates by entity and jurisdiction; reminders ahead, escalate missed dependencies; evidence of submission/receipt. |
| Optional investor reporting cycle | Approved investor audience, update factual metrics/risks, cap table reconciliation, follow-ups and access expiry. Never use unsigned funding in base cash. |

Every loop has private numeric time/cost/attempt bounds and owner/backup; default disabled if missing. No idle polling where real events work; if scheduler absent, manual checklist NOT AUTOMATED. SLA based on actual coverage (including out-of-hours incident fallback). Missing data is not zero.

## Two short briefs
Both are drafts for the finance owner, inside the company only. Every figure has one label and its date. A brief that may go to anyone outside the finance circle leaves out cash and other parties' terms, and says that it does.

**Weekday brief.** The Lead writes it after the daily run. It says what moved, or that nothing did; what is overdue or blocked, and who it waits for; no more than five messages from real people that need the owner; and today's meetings, clashes and tomorrow's heavy items. It points to decisions already in the queue and does not ask them again. Every status comes from a source read on that run. It counts as done when it is delivered, not when the scheduler ran. Until a missed-run drill has passed, it is NOT AUTOMATED.

**Meeting brief.** For an investor, lender, adviser or other important finance meeting, delivered in time to read. It says when, who confirmed and why they meet; the history, and which mailboxes or domains were not searched; and the few facts likely to come up, each with its source. It ends with one recommended next step, not a list of options. Give a second only if the first depends on something the meeting will reveal. Work on copies, never the owner's originals, and share nothing until the finance owner approves it.

## Balanced scorecard (baseline before targets)
Owner sets source, denominator, as-of period, segmentation, confidence, target and counter-metric. Controller verifies against source and frozen definitions; do not silently change denominator.
| Measure | Definition and guardrail |
|---|---|
| Actual available cash | Reconciled bank cleared balances less restricted/blocked cash per entity; report unreconciled differences and timestamp. Do not net inaccessible entity cash. |
| Runway / liquidity | Earliest projected date cash falls below approved floor under base/downside; simple cash/net burn only when burn positive and stable; disclose assumptions, debt due and restricted cash. |
| Forecast accuracy | Absolute error per cash-in/out bucket vs frozen forecast at comparable horizon; bias and missing data, not only net errors cancelling out. |
| Exposure | Actual realised against budget plus non-overlapping open worst-case commitments/reservations; cap utilisation by entity/period, uncapped exposure, ageing unknowns. Distinct from cash forecast. |
| AR/collections | Outstanding by ageing and disputed status; overdue undisputed amount/total due, DSO where meaningful (average AR/credit sales x days), cash collected vs due; complaint and write-off rates prevent abusive chasing. |
| AP and close | On-time eligible obligations / due obligations, close days after period end, reconciled account value/count / required, aged exceptions, post-close adjustments and escaped errors; not speed by omitting reconciliations. |
| Financial performance | Revenue under approved recognition policy, gross/contribution margin with defined cost allocation, unit economics by segment/cohort, actual vs budget variance and explainable causes; no misleading allocation or invented data. |
| Financing optional | Received cleared proceeds net of fees, verified signed commitments separately, stage conversions by cohort, verified next actions, dilution and terms scenarios; not email counts or invented pipeline valuations. |
| Control and economics | Duplicate/unauthorised actions, fraud losses/near misses, time to contain/reconcile, reviewer catch/escape, agent+human cost per accepted outcome, human interruption minutes and approval latency (alongside quality). |

Lead proposes scope-specific autonomy promotion with representative clean results, failure tests, scope, caps, expiry, stop and rollback; owner decides. Suggested pilot two full BAU cycles and representative transaction samples including adverse cases, not universal threshold. Suspend on drift, incidents or failed control. Lessons: existing issue/incident record, root cause, smallest fix, measurable baseline, test/negative case, owner, cost, rollback and expiry; DA weekly reviews systemic failures. Task feedback vs authenticated scoped durable policy vs improvement proposal recorded separately; no agent edits protected mandates.
