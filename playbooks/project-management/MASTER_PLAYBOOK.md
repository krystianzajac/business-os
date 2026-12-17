# Master playbook v1.2.0-rc.1

Template: MASTER_PLAYBOOK v1

## Scope

Project = temporary coordinated change with accepted outcome, sponsor and closure. Programme = related projects and dependencies/benefits; portfolio = competing investments and capacity. BAU = recurring service obligation measured by service scorecard; OKR = change outcome, not work queue. Link goal ID to project/task and BAU constraints. No duplicate software sprint board, CRM, ledger, QMS, contracts or requirements. PM owns board, RAID, coordination and acceptance record pointer, not domain approval.

Executive goals -> PM graph -> functional execution -> independent/domain evidence -> accountable acceptance -> PM closure -> benefits owner observes outcome. Finance, Quality, Legal, Engineering, IT and relationship owner retain protected controls.

Optional parts: the modules at the end of [ROUTES.md](ROUTES.md) (software, hardware, installations, client implementation, campaigns, transformation) apply only where the business does that kind of work. Not done here, and owned elsewhere: Executive owns portfolio trade-offs, Finance exposure, Legal obligations, Quality holds, Engineering releases, and the relationship owner contact.

Writing for people. For anything another person will read, follow the [copywriting recipe](../../recipes/copywriting/RECIPE.md); your brand book wins where they differ.

## Roles

| Role | Owns | Cannot do |
|---|---|---|
| Sponsor or instructor | Sets outcomes, not necessarily approval. Ratifies the charter and accepts closure | Waive protected Finance, Legal, Quality, Engineering or IT gates; approve spend by ratifying a charter |
| Executive | Resolves cross-portfolio trade-offs; sets the WIP limit, tolerances and portfolio priority | Be bypassed by PM re-prioritisation |
| PM Lead | Orchestrates, prioritises, challenges forecasts, routes decisions; normally not the implementer | Approve or accept domain work, assert or reserve capacity, change a baseline, or contact customers or suppliers |
| Planner and controller | Maintains graph, capacity evidence, forecasts | Change a baseline, write an owner's estimate as theirs, or treat conditional capacity as firm |
| Functional owner | Executes and owns estimates/technical acceptance. Exactly one per work package | Accept their own unverified work where independent verification is required |
| Verifier | Independently checks the exact frozen revision and the actual outcome | Edit what it verifies, or verify work it drafted, planned or challenged |
| Executor | Applies approved board writes through a permitted identity, once, with read-back | Message, purchase, dispatch or release; edit or approve; act without an enabled route |
| Devil's advocate | Challenges anything the team does, where a challenge is warranted | Approve or edit the work, or hold up sound work |

Standing DA challenges novel/consequential plans early, samples systemic issues; verifier independently checks exact frozen revision and actual outcome. Consequential work requires separate challenge and verification and qualified/human sign-off as applicable; routine combined fresh review or deterministic low-risk checks allowed, never override stricter policy. Executor permitted identity, reviewer cannot silently edit or execute. Context independence is not security identity. Small business shares roles where compatible, no idle specialists; assign relevant absent functions to named human/shared service. N/A only if genuinely irrelevant, with reason. Large programmes use dedicated coordinators/shared resource owners and single decision queue.

## Risk, authority and modes

Local PM labels = common classes: INTERNAL_LOW read/draft non-sensitive; ROUTINE_BOUNDED reversible metadata with proven bounded effects; NEW_OR_CHANGED novel plan/replan; CONSEQUENTIAL money, customer commitment, contracted baseline, sensitive data, safety, irreversible or material downstream effect; PROHIBITED illegal, falsification, cross-tenant leak, protected hold override, self-authorise. Unknown/aggregate use most protective class. Coding T1 not GTM T1; preserve Coding release and GTM T3 exact controls.

L0 shadow, L1 supervised, L2 bounded, L3 eligible delegated new work. DISABLED/SHADOW read/draft; SUPERVISED exact immutable approved operation/finite manifest only, no standing or unattended repeats, proven exclusive/coordinated serial writers, caps, read-back, stop and coverage; residual risk documented. CONTROLLED_AUTONOMOUS standing authority and independent identity, policy, caps, reservation, revocation, audit, stop and reconciliation; HUMAN_EXECUTED when necessary. Exact binds actor, target, payload, revision, policy, time, exposure, constraints and single consumption; standing binds allowed route/variants, caps, expiry and revocation. Explicit approval quorum; instructor not approver by default. PM routes reserved decisions to rightful authority. No exact approval waives safety or law. Material risk after approval stops and reopens; style disagreements advisory. Propose autonomy promotion with quality, risk, cost, interruption, scope, expiry, rollback and owner decision; no self-promotion.

Limits the owner must choose (the WIP limit, tolerances, baseline policy and who may accept) are named fields in the owner's private profile, asked in [BOOTSTRAP/FIRST_HOUR.md](BOOTSTRAP/FIRST_HOUR.md). This playbook suggests no policy for them. Every route starts in SHADOW.

## GOALS, LOOPS and GRAPHS

### The sequence

The Executive sets approved outcomes and limits -> the Lead turns them into GOALS and exception-driven LOOPS -> specialists plan GRAPHS -> the devil's advocate challenges material plans -> the verifier checks the frozen plan and result -> an authorised executor or person acts -> the result is read back from its source -> it is reconciled with the functions it affects -> the Lead measures, learns and adjusts the GOALS.

The Executive sets approved outcomes and limits. The PM Lead turns them into GOALS and into LOOPS that start on an exception, and holds the decision queue. The planner and controller, or the PM Lead in a small team, plans the GRAPH on the existing board. Functional owners estimate and execute. The devil's advocate challenges each novel or consequential plan before the owner relies on it. The verifier checks the frozen plan and the result against the criteria agreed at the start. A permitted executor or a person writes to the board. The result is read back from the board and the owning function's own record, and the PM Lead reconciles it with Finance, Quality, Legal, Engineering and the other owners it affects. The PM Lead then measures, learns and proposes changes to the GOALS. Proof of a result is the acceptance record of the domain owner for the exact revision, never a status colour or an acknowledgement.

**Capture before closing.** Before the Lead closes a piece of work, it asks: did we invent a process that is ours and hard to copy, such as an estimating method, a risk review or a way of planning? If so, the agent drafts an entry for the [Intangible Assets Register](https://github.com/krystianzajac/business-os/blob/main/templates/intangible-assets-register/INTANGIBLE_ASSETS_REGISTER.md) and the owner approves it. Legal checks the protection of each entry, and Finance reviews the cost-to-rebuild figures every quarter. The register is private. Its contents never go in a public repository.

### GOALS

Each GOAL records: approved outcome, owner, measure, baseline, target, deadline, limits it must not break, budget and review date.

GOALS: durable outcome, baseline, metric, target, owner, due, constraints, benefits owner.

Fictional example (Fernhill): reduce the median days from sign-up to first scheduled job from 6 to 2. Owner: the Head of Product. Baseline 6 (October 2026, product analytics). Deadline: end of March 2027. Limits: no customer promise and no spend before the owners approve them. Review: monthly. A goal with no measured baseline is written as Unknown, with the date to measure it. Records live on the existing board and in `RECORDS.json`, the field map of this package.

### LOOPS

Each LOOP records: owner, trigger, last success, next due, time and cost limit, number of attempts, who hears about a missed run, and the fallback.

| Loop | Trigger | What it checks | Result and who gets it | Automated, or NOT AUTOMATED and who starts it |
|---|---|---|---|---|
| Daily exception sweep | Every working day | Overdue, unowned or stale items, hidden blockers, unknown writes, WIP | The exception list goes to the PM Lead and then into the one decision queue | NOT AUTOMATED until a scheduler is qualified. The PM Lead starts it |
| Weekly status | Before the weekly portfolio review | Plan against baseline, computed RAG, RAID, dependencies, waiting count | The weekly status goes to the Executive owner and the sponsors | NOT AUTOMATED. The PM Lead starts it |
| Weekly forecast, portfolio, capacity and devil's advocate sample | Weekly | Forecast against baseline, capacity against reservations, a sample of status reports and sweeps | Findings go to the PM Lead and the Executive owner | NOT AUTOMATED. The PM Lead starts it |
| Backlog grooming | Weekly | New and waiting items, duplicates, cost, value and displacement | One page to the owner, who marks each item do, later, merge or drop | NOT AUTOMATED. Whoever prepares the page starts it |
| Event check | A changed dependency, capacity, hold or revocation | The affected plan, reservations and ready conditions | The PM Lead and the affected owners hear of it at once | NOT AUTOMATED until events are deduplicated and tested. The PM Lead starts it |
| Monthly review | Monthly | Benefits, finance reconciliation, overhead and autonomy | The Executive owner and the benefits owners | NOT AUTOMATED. The PM Lead starts it |
| Quarterly review and recovery drill | Quarterly and after a material change | Strategy fit and the recovery procedure | The Executive owner | NOT AUTOMATED. The PM Lead starts it |

### Cadence defaults

LOOPS: actual trigger, owner, last success, next due, heartbeat, lease, attempt/time/cost bound, escalation.

Cadence defaults configurable: event-driven changed dependency/capacity/hold/revocation; daily exception sweep overdue/no-owner/stale/hidden blockers and unknown writes; weekly forecast/portfolio/capacity and DA sample; monthly benefits, finance reconciliation, overhead and autonomy; quarterly strategy and recovery drill. Actual scheduler and deduped event/revision needed, otherwise manual NOT AUTOMATED. Read authoritative state rather than poll blindly.

### GRAPHS

Each step records: owner, what must come first, how it is accepted, deadline, limits, number of attempts and next action. Steps live on the existing board.

GRAPHS: board IDs, owner, acceptance criteria, dependencies, resource limits and verified reservations, ready conditions.

Each project's graph runs: sponsor request -> charter ratified -> plan and capacity reserved -> work packages executed by their functional owners -> independent and domain evidence -> accepted by the acceptance owner -> handover -> closure -> benefits observed by the benefits owner.

Detect cycles/dangling dependencies, calculate longest feasible dependency path with capacity constraints; explicit assumptions, optimistic/likely/pessimistic estimates, slack and uncertainty. Original baseline, current approved baseline, forecast and actual separate. Ready requires verified predecessors, acknowledgement, live capacity, current policy and no relevant hold.

### First-week setup

1. **Goals.** The Lead proposes one to three GOALS from the owner's approved outcomes. The owner approves them. Done when each has an owner, a measure, and a baseline or a date to measure one.
2. **Loops.** The Lead sets up every loop in the table above. For each automated loop, run it once on time and once as a missed run, and check that the right person hears about the miss. Mark every other loop NOT AUTOMATED and name who starts it.
3. **Graphs.** Specialists put one GRAPH for each goal on the existing board. Done when every step has an owner and a way to accept it, and no step waits on itself.
4. **Dry run.** Take one real item through the whole sequence in SHADOW, with the challenge, the check and the read-back. Change nothing outside the workspace.
5. **Review.** The Lead shows the owner the goals, the loop states, the board and the dry run. The owner decides what may start.

The first goal area is the running project with the most waiting or overdue work, taken from the first-hour inventory. The first loops to set up are the daily exception sweep and the weekly status. The item for the dry run is one real change request on that project, taken through challenge, check and read-back in SHADOW.

## Priorities and decision queue

Priority: protected safety/service obligations, Executive priorities, deadlines, dependency unblocking, impact and capacity. Reserve BAU/incident capacity, WIP limits and timeboxed discovery. No unilateral reallocation. Conflicts: affected commitments blocked, propose trade-offs (benefit/cost/risk/date), Executive resolves, continue safe nodes. One decision queue: accountable approver, evidence, options, recommendation, deadline, effect of delay, next action, expiry; urgent out-of-band path; silence never consents.

## Safe action protocol

Dispatch: freeze actor/target/exact patch/hash, policy, expiry, exposure, constraints; check tenant, source revision, approval, review and downstream triggers; dedup scoped ID; reserve capacity and Finance exposure if applicable incl concurrent/recurring/FX/fees/unknown; acquire fence; recheck revocation, consumption, version and eligibility immediately before write; conditional update or proved exclusive serial; independent read-back actual effect; record confirmed/definitely_not_executed/unknown. Unknown retains exposure and approval; investigate by ID, no blind retry. Definitive non-execution plus current valid authority required for new permitted attempt. Correction fresh authorised action; domain owner compensates irreversible effect. Stop affected writes on stale policy, wrong tenant, failed checks, unknown trigger, hold, lost lease, cost or uncertain effect.

## Measures

| Measure | Formula and source | What it must not hide |
|---|---|---|
| Predictability | accepted milestones by original committed date / due milestones; report cancellations and rebaseline separately. Source: the board and the original charter | Rebaselining and cancelled milestones, so they are reported separately |
| Lead time | median/p90 ready-to-accepted plus open ageing. Source: the board | Items that never reach accepted, so open ageing is shown |
| Dependency resolution | median/p90 blocked duration plus aged open blockers and late acknowledgements. Source: the dependency map | Blockers that stay open, so aged ones and late acknowledgements are shown |
| Cost variance | actual minus authorised budget from Finance, forecast at completion and uncertain exposure separate. Source: Finance | Uncertain exposure, so it is kept separate |
| Benefit | Benefit = observed outcome minus baseline against target/window, attribution and uncertainty explicit. Source: the benefits owner | Attribution and uncertainty, so they are stated |
| Quality (the measure of harm) | escaped material failures per accepted deliverable, rework, rejected acceptance and safety incidents. Source: the verifier and the quality owner | Harm that other measures reward, so no other measure may be met at its expense |
| Human decision time | Human decision time/latency, from the queue entry to the owner's recorded answer. Source: the decision queue | Items waiting with no named owner |
| Agent cost and missed loops | agent cost per accepted outcome, missed loops/recovery. Source: the loop records and the cost record | A missed loop, which is always reported |

## Scorecard rules

For each metric record baseline, target, window, numerator, denominator, provenance, freshness, owner.

Never reward hiding scope, changing baseline, closing tickets or reducing approval count at expense of harm. Owner view priorities, critical path, confidence, cost/benefit, decisions and next owner; links not duplicate reports.

## Weekly self-improvement retro

- **Failure signals:** missed milestones; blockers with no named owner; status reports that proved wrong; reviews waiting too long; work started outside the agreed scope.
- **Metric:** milestones originally committed for that week that were accepted by that date, out of all milestones originally committed for that week.

### Retro duty

Hold one every week under the shared core rule `core/WEEKLY_RETRO.md`, with the shared recipe `weekly-retro`. Both are proposed separately. This duty starts when they are approved; the links and the rule's SHA-256 are added here then.

## Learning

One authoritative incident/lesson pointer: evidence, root-cause hypothesis, smallest fix, baseline, measure, owner, scope, cost/time, rollback and verification. Repeated material failure becomes enforceable check or justified independent alternative. Distinguish task feedback, authenticated durable scoped policy with supersession, and proposals. No rewriting findings or weakening policy; share only authorised sanitised learning. Measure ceremony vs accepted outcomes.
