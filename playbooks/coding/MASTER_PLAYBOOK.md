# Master playbook v8.1.0-rc.1

Template: MASTER_PLAYBOOK v1

## Scope

**Status:** Company-neutral default methodology, 21 November 2026. It is not a blanket installation of production controls or any third-party specification toolkit.

**Objective:** maximise *independently accepted product progress per calendar day* with sustained unattended operation, strong adversarial scrutiny, controlled recurring spend, transferable lessons and no routine owner bottleneck. The same principles apply to commercial companies, internal systems and individual products. Each project establishes its own legal owner, account boundaries, mandate and approved operating infrastructure. New requirements are not evidence of installed capability.

**Design rationale:** read `WHY_THIS_PLAYBOOK_EXISTS.md` during adoption and major review, not on every task. Detailed assurance levels have one authoritative definition in `WHY_THIS_PLAYBOOK_EXISTS.md` section 5.

**What it owns.** How a team of people and AI agents plans, builds, reviews, releases and learns from software work: new products, changes to existing software and configuration-as-code, under three routes (section 3). Mobile delivery, the elevated release profile, the optional host reboot and the page on using GitHub are optional parts.

**What it does not do.** It is not a universal application framework, another issue tracker, a secret manager, a replacement for cloud governance, an App Store review bypass, a guaranteed 24/7 agent-hosting service or a promise that autonomous coding is risk-free (`WHY_THIS_PLAYBOOK_EXISTS.md` section 2). The issue tracker is the project's own board. Secret management, cloud governance and agent hosting belong to the organisation's own IT and cybersecurity function, and the billing cap to the billing owner.

## Roles

| Role | Owns | Cannot do |
|---|---|---|
| Project owner (a person) | The standing mandate. New product direction, material scope expansion, exceptional cost, privileged access changes, risky irreversible actions and relaxation of trusted rules (section 1) | Be replaced by a file, a comment, a model's claim or test output: none of these is owner approval (rule 2) |
| Lead | Coordinates the backlog, mandate, capabilities, risk tiers, agent assignments, test queues and owner-facing status; freezes the commit | Normally writes no product code; fabricates approvals, PASS states or deployment results; changes code to make its own verifier PASS ([AGENTS/lead.md](AGENTS/lead.md)) |
| Implementer | The scoped change in one worktree, with real tests, a changed-file manifest and the exit codes | Certify or release its own code; change the tier classifier, requirements, standing mandate or protected CI; merge, deploy or use production keys ([AGENTS/implementer.md](AGENTS/implementer.md)) |
| Scout | The one-page scout brief for a T1 or T2 change across modules or an ambiguous one | Write code, write in the repository or decide the tier ([AGENTS/scout.md](AGENTS/scout.md)) |
| Independent verifier (T1) | A VERIFIED, FAILED or BLOCKED result on the exact frozen SHA/tree, with evidence | Implement fixes, change code or tests to make a PASS, or approve production by writing VERIFIED ([AGENTS/independent-verifier.md](AGENTS/independent-verifier.md)) |
| Combined reviewer (T2) | One fresh-context review that does the challenge and the verification of a low-risk task | Implement, edit, commit or deploy; be the implementer ([AGENTS/combined-reviewer.md](AGENTS/combined-reviewer.md)) |
| UX reviewer | Rendered journeys, accessibility and visual regressions of the deployed or review build | Alter code while reviewing ([AGENTS/ux-reviewer.md](AGENTS/ux-reviewer.md)) |
| Devil's advocate | Challenges anything the team does, where a challenge is warranted | Approve or edit the work, or hold up sound work |

A T2 task has one combined independent reviewer that does the challenge and the verification for that task, and the standing devil's advocate keeps its patrol across slices; T1 keeps the devil's advocate and the verifier separate. The lead may be a trusted committer and freeze manager, and still does not implement product functionality that it then approves. The implementer is never the verifier of its own change, and for T1 the verifier is not the implementer or fixer of its own findings. The same task's verifier and devil's advocate may stay across repair rounds, and are retired at task completion (section 6, sections 4 and 7). Agents sharing a process or an OS account are independent thinkers, not independent security identities (section 1).

## Risk, authority and modes

The risk classes are the tiers **T1 (consequential)**, **T2 (routine product)** and **T3 (non-behavioural)**, each with its typical scope, review, tests and release in the table of section 4. The class is set by consequence and blast radius, not by effort or by how confident the agent feels. The protected tier policy in the target-branch/base version decides the floor, and a pull request cannot approve its own lower classification. The lead assigns the tier from impact; a scout brief can raise it and never lowers it. Unknown or mixed risk escalates to the highest applicable tier, and a change to a protective control is T1 where consequential. An owner decision is needed for anything outside the mandate (section 2).

Common classes. The common architecture's crosswalk gives Coding's column as: T3 typically INTERNAL_LOW; some T2 ROUTINE_BOUNDED and some NEW_OR_CHANGED; T1 CONSEQUENTIAL; PROHIBITED forbidden by mandate and policy. This playbook does not itself emit the shared class with a handover: that gap is finding C-1 in the repository's compatibility matrix, and the migration to the common contract is a separate task. Until then, a handover carries the local tier, and the receiver classifies by its own rules.

Modes. A route has no SHADOW switch of its own. Work starts under the standing mandate (section 2), and the release profile is `protected_ci` unless the owner has explicitly opted in to the elevated profile. Without proved protection a release stays blocked as `RELEASE_NOT_ENFORCED`, and development and tests continue (section 12). The limits the owner must choose (spending envelope, approved monthly cap, weekly trigger ceiling, authorised change classes, expiry) are named fields of the owner's own mandate and cost envelope ([FORMS/MANDATE_TEMPLATE.md](FORMS/MANDATE_TEMPLATE.md), [FORMS/COST_ENVELOPE.md](FORMS/COST_ENVELOPE.md)); this playbook suggests no values.

## GOALS, LOOPS and GRAPHS

### The sequence

The Executive sets approved outcomes and limits -> the Lead turns them into GOALS and exception-driven LOOPS -> specialists plan GRAPHS -> the devil's advocate challenges material plans -> the verifier checks the frozen plan and result -> an authorised executor or person acts -> the result is read back from its source -> it is reconciled with the functions it affects -> the Lead measures, learns and adjusts the GOALS.

- **Approved outcomes and limits:** the project owner's standing mandate, held in an owner-controlled protected record. Proof: an authenticated record, never a file in the agent's working tree (section 2).
- **GOALS and LOOPS:** the lead, from the existing board. Proof: a ready task with goal, source and authority, tier, intended outcome, acceptance proof, constraints and a cumulative attempt and budget limit (section 6).
- **GRAPHS:** the implementer plans on the existing board, with a scout brief where one is needed. Proof: tasks linked to requirements and to a proposed acceptance check.
- **Challenge:** the standing devil's advocate for T1, new foundations, material architecture and substantial specifications; the combined reviewer covers ordinary T2. Proof: a durable finding, or `NO_MATERIAL_OBJECTION`, with the exact SHA/tree (section 7).
- **Check of the frozen plan and result:** the independent verifier for T1, the combined reviewer for T2, deterministic checks and lead inspection for T3. Proof: the exact SHA/tree and real test exit codes (section 6).
- **Authorised executor:** protected CI and the release controller, with release credentials the coding process cannot reach; in the elevated profile, the owner-accepted narrower authority. Proof: required checks on the exact SHA (section 12).
- **Read back from its source:** post-deploy smoke check and read-back of the shipped SHA and tree. Proof: the deployed revision, observed independently.
- **Reconciliation with the functions it affects:** release notes tied to the deployed SHA, the owner board, and the cost and security monitors (sections 10, 11 and 12).
- **Measure, learn and adjust:** the lead, with the bounded weekly lessons loop (section 15).

### GOALS

Each GOAL records: approved outcome, owner, measure, baseline, target, deadline, limits it must not break, budget and review date.

The records live on the owner's existing board, and nowhere else. Lifetime budgets are persisted independently, because counters may reset after a resume (section 8). A GOAL here is an authorised product outcome, a measurable milestone or a bounded execution task whose original requirements and evidence are traceable.

Fictional example: "Customers can download their invoice list as a CSV file." Owner: the project owner. Measure: the share of the agreed acceptance cases, the negative cases included, that pass on the deployed revision. Baseline: Unknown, to be measured before the first task is accepted. Target: every case. Deadline: the end of the next cycle. Limits it must not break: no change to who may see which invoice, and no new recurring cost outside the approved envelope. Budget: the cumulative attempt and spend limit on the task card. Review date: the next weekly review.

### LOOPS

Each LOOP records: owner, trigger, last success, next due, time and cost limit, number of attempts, who hears about a missed run, and the fallback.

| Loop | Trigger | What it checks | Result and who gets it | Automated, or NOT AUTOMATED and who starts it |
|---|---|---|---|---|
| Task loop: build, freeze, check, repair | Each ready task | The frozen tree against the accepted outcomes, with real tests and negative cases | The verdict on the existing board; at the cumulative limit the task stops as `LIMIT_REACHED` or `BLOCKED` and other ready work goes on | NOT AUTOMATED: the lead starts it for each task |
| Resume reconciliation | Boot, resume, or a crash | Git status, worktrees, board, live agents, background tests, PRs, CI, deployed revision, cumulative budget, and what `heavy_run.py` says is left | A reconciled state before any work resumes; the lead | NOT AUTOMATED: the lead starts it at each boot and resume |
| Liveness and disk watch | An interval chosen by the project's own scheduler | Process identity, stale heartbeat, duplicate-writer locks, disk policy ([CONTROL/WATCHDOG_SETUP.md](CONTROL/WATCHDOG_SETUP.md)) | A status for the lead; an alert for a stall | NOT AUTOMATED: the probe does not schedule or restart itself; until an external scheduler is installed and tested, recovery is `WATCHDOG_NOT_AUTOMATED` and the lead starts it |
| Cost check | Daily | Actual spend, run counts and the hard cap, from provider evidence, against the protected policy (`CONTROL/scripts/cost_probe.py`) | A weekly actual-versus-budget report to the owner; `ALERT` and `ERROR` are incidents | NOT AUTOMATED: the lead starts it until a collector and scheduler are installed |
| Deployed-software security watch | A scheduled advisory feed | New vulnerabilities in deployed versions, scanner freshness and alert delivery ([SECURITY/CONTINUOUS_SECURITY.md](SECURITY/CONTINUOUS_SECURITY.md)) | An alert to the security incident owner; a missing or stale scan blocks the affected release | NOT AUTOMATED until the project installs and verifies the feed; the lead checks it at setup |
| Drill and housekeeping check | The project's own schedule | Overdue recurring drills and forgotten copies (`CONTROL/scripts/housekeeping_probe.py`) | A warning to the lead | NOT AUTOMATED: the lead starts it |
| Owner digest | Periodic | Goals, next ready tasks, what shipped, blockers, weekly cost actuals and the "Waiting on you" queue (section 13) | The owner, on the existing board | NOT AUTOMATED: the lead writes it |
| Weekly lessons review | Weekly per active project | The week's lessons and the one or two experiments in progress ([OPERATIONS/LESSONS_AND_IMPROVEMENT.md](OPERATIONS/LESSONS_AND_IMPROVEMENT.md)) | The lead's batch, the devil's advocate's challenge, the keep or revert decision | Only where a durable scheduler or board cadence exists; otherwise NOT AUTOMATED and the lead starts it |

### GRAPHS

Each step records: owner, what must come first, how it is accepted, deadline, limits, number of attempts and next action. Steps live on the existing board.

Ready -> scout brief, where the change touches more than one module or is ambiguous -> challenge by the devil's advocate for substantial specifications, T1 plans and novel T2 architecture -> build -> freeze -> prove -> repair and converge, within the cumulative limit -> release -> close.

These are the seven steps of section 6, with their entry conditions. The existing backlog supplies the dependencies. Only a missing predecessor, writer, check or release relation is added, and independent work runs in isolated worktrees inside the temporary-space budget (section 8).

### First-week setup

1. **Goals.** The Lead proposes one to three GOALS from the owner's approved outcomes. The owner approves them. Done when each has an owner, a measure, and a baseline or a date to measure one.
2. **Loops.** The Lead sets up every loop in the table above. For each automated loop, run it once on time and once as a missed run, and check that the right person hears about the miss. Mark every other loop NOT AUTOMATED and name who starts it.
3. **Graphs.** Specialists put one GRAPH for each goal on the existing board. Done when every step has an owner and a way to accept it, and no step waits on itself.
4. **Dry run.** Take one real item through the whole sequence in SHADOW, with the challenge, the check and the read-back. Change nothing outside the workspace.
5. **Review.** The Lead shows the owner the goals, the loop states, the board and the dry run. The owner decides what may start.

The first goal area is the owner's approved product outcome for the project, taken from the standing mandate. The first loops to set up are the resume reconciliation, the liveness and disk watch and the cost check. The item for the dry run is one real, reversible, in-mandate task from the existing board, taken through the sequence with its challenge, check and read-back, and with nothing released outside the workspace until the release prerequisites in [START_HERE.md](START_HERE.md) are proved.

## Priorities and decision queue

Work is chosen from the existing board: a genuinely ready task, in dependency order, within the standing mandate, scope and tier (section 6, step 1). A budget incident is a priority event for the lead and the devil's advocate (section 10), and a new critical or exploited finding on a deployed revision enters the incident workflow promptly (section 11). A blocker pauses that node, not the whole team.

There is one decision queue, the "Waiting on you" view on the owner's board. Every ask carries **since**, **recommend** and **if no answer**, and its options and the effect of delay; an ask nobody answers stays parked, and nothing is approved by silence (section 13, and rule 2 in [CORE_RULES.md](CORE_RULES.md)). Urgent matters take a separate path: critical active-exploitation incidents and changes to privileged external access are escalated to the owner at once, and a decision card is shown only if the standing mandate cannot cover the case ([AGENTS/lead.md](AGENTS/lead.md), "Security operations responsibility").

## Safe action protocol

Every release, and every other action that changes something outside the workspace, follows these steps. The kind of action decides which checks apply: a **release** follows the profile in force, and **another action**, such as an urgent warning or an update on the owner's board, follows the authority and the route that name it. A release is never needed to send a warning.

1. **Freeze the intent.** A release: the lead freezes the commit or immutable tree ID against the writer's manifest, and no background agent writes to the verified checkout (section 6, step 3). Another action: the exact message or record, its recipient and its source.
2. **Confirm authority and limits.** A release: the standing mandate and its release profile, read from the protected record: `protected_ci`, the default, or the elevated profile where the owner has opted in under [OPERATIONS/ELEVATED_MODE.md](OPERATIONS/ELEVATED_MODE.md), with the approved spending envelope (sections 2, 10 and 12). Another action: the authorised change classes of the mandate and the route or rule that requires it. An urgent warning that this playbook requires goes out without waiting for an approval, to the recipient that [AGENTS/README.md](AGENTS/README.md) names. An editable file or an agent-printed digest is never authority.
3. **Reserve what it uses.** The incremental cost of any new workflow, runner, shard, matrix leg or schedule is stated at the observed run frequency before it is added, and the spend that the action uses is reserved against the envelope (section 10). A release also takes the lock on its SHA and branch, so that no second release of that branch starts.
4. **Check again just before acting.** A release under `protected_ci`: required protected CI on the exact SHA and tree, the base-controlled risk-tier check and the security scans; a skipped required test is a blocked release (sections 10 and 12). A release in the elevated profile: the same PR and CI, separate review, base-controlled risk check and rollback, which stay in force; it never becomes `RELEASE_ENFORCED`. Another action: that the recipient is the one the route names and that the content is the minimum needed.
5. **Act once.** A release under `protected_ci`: the merge and deploy go through the repository's trusted protected pipeline, by independent release identities, with no routine Merge or Deploy click. In the elevated profile: the lead-held operational credentials, inside the accepted scope only. Another action: write or send it once, through the system that holds it.
6. **Read back.** A release: the shipped SHA and tree, the smoke checks and the deployed state, observed independently; claiming that a deployment succeeded without a read-back is never allowed (sections 2 and 12). Another action: from the system that holds it, that the warning or the card is saved where its recipient reads it.
7. **Reconcile and close.** A release: release notes tied to the deployed revision, monitoring, rollback where supported, retired task agents and removed copies (sections 6 and 12). Another action: the item is closed on the board, with the read-back as its evidence.

While a result is unknown, the task is not `VERIFIED`: `LIMIT_REACHED`, `PAUSED`, `BLOCKED`, `FAILED` and `RELEASE_NOT_ENFORCED` are distinct states, and the unknown outcome is read back before anything is retried (rule 7 in [CORE_RULES.md](CORE_RULES.md)). **What stays held:** the spend reserved in step 3, and for a release the lock on its SHA and branch. No second attempt and no new release of that branch start until the read-back says what happened; an unknown warning stays open on the board and is read back first, and then sent again only if it was not saved.

## Measures

| Measure | Formula and source | What it must not hide |
|---|---|---|
| Independently accepted tasks per day | Tasks closed `VERIFIED` with evidence, and with an observed deployment where a release is claimed, divided by calendar days in the window. Source: the existing board. Baseline: Unknown until measured | Commits, tokens, lines of code or agent count: none of these counts as progress |
| Time from ready to deployed | Median days from a task becoming ready to its observed deployment. Source: the board and the deploy record. Baseline: Unknown | Tasks that never finish: report the age of open tasks beside it |
| Rework escapes | Accepted tasks later reopened, or with a defect found after release, divided by accepted tasks in the window. Source: the board and the incident record | Harm: speed bought with quality; read it beside the first measure |
| Quota-limit stops | Count of `LIMIT_REACHED` stops in the window. Source: the board and the agents' state files | A stop hidden as a pause |
| Total context per accepted change | Context used, divided by accepted changes in the window. Source: the provider's usage data; Unknown where it is not available | Raw cache token totals are not subscription quota usage |
| CI wait | Time from a push to the required result. Source: the CI run records | A queue that hides cost or a skipped check |
| Paid CI job-minutes per accepted change | Billed job-minutes across all concurrent legs, divided by accepted changes in the window. Source: the provider's billing and run counts | Parallel jobs that shorten wall time and multiply billed minutes |
| Actual bill against forecast | The provider's actual spend for the cycle against the forecast and the approved cap. Source: provider billing evidence | Missing data is not zero spend: it is `SPEND_VISIBILITY_LOST` |
| Autonomous human interventions | Owner interventions per accepted task in the window. Source: the board | Asks that were suppressed instead of answered |

## Weekly self-improvement retro

- **Failure signals:** "tests pass" claims the verifier could not reproduce; reviews waiting too long; defects that reached users; rollbacks; a broken main branch; corrections the owner had to repeat.
- **Metric:** pass claims checked that week that the verifier could not reproduce, out of all pass claims checked that week.

### Retro duty

The duty, and its dependence on the shared retro rule and recipe, are written in [OPERATIONS/LESSONS_AND_IMPROVEMENT.md](OPERATIONS/LESSONS_AND_IMPROVEMENT.md), "Weekly self-improvement retro". It is the weekly review of section 15, not a second one.

## 1. The core operating contract

**Separate responsibility, separate context, separate enforcement.** The lead coordinates. An implementer edits code. The Devil's Advocate (DA) proactively questions requirements, architecture, assumptions, test adequacy and the process itself, starting before high-impact code. An independent verifier checks objective evidence at an exact immutable state. A UX agent inspects real rendered behaviour when applicable. Agents sharing a process or OS account are independent *thinkers*, not independent *security identities*. Neither a verifier's PASS nor an agent-authored approval string bypasses protected release controls.

**Autonomy is the default inside proven authority.** Work in an existing mandate proceeds through testing, merge, deployment, observation and recovery without waiting for an owner to click buttons. Owners decide genuinely new product direction, material scope expansion, exceptional cost, privileged IAM changes, risky irreversible actions and relaxation of trusted rules. A blocker pauses that node, not the whole team. Newly discovered critical security fixes within standing security-repair authority run through T1 and can ship automatically.

**Owner-direction rule:** decide reversible in-mandate engineering details, record them and inform the owner afterwards; do not repeatedly challenge settled product/design direction. The DA can flag one concrete technical, security or user-impact concern, never silently override product intent. Check `CAPABILITIES.md` before asking whether a delegated system is reachable. An exceptional ask becomes one short blocked card; never invent approval or contact real people without permission.

**No new management universe.** Use the repository's existing backlog and external owner interface (Notion, Jira, Odoo, etc.), and its current source of truth. Create no competing PLAN.md if an authoritative board exists. Report concise status, blockers and links on that board, with a single 'Waiting on you' view when necessary. A message is a notification; a durable record is the record.

**Preserve stronger existing harnesses.** When a project already has `plan` then `apply --expect-hash`, non-deletion constraints, a secrets guard and an append-only apply log, keep them. Treat this playbook as design guidance and a targeted supplement, not an overriding deploy mechanism.

## 2. Authority: what can be done unattended

The installed project needs an **actual standing mandate**. Suggested fields: project identity/repositories; ratified product goal and source of requirements; authorised change classes; risk tiers; environments and permitted releases; production systems under delegated control; cost/time/concurrency limits; forbidden changes; owner/issuer identity; approval revision; expiry/revocation; protected source location; and required independent release controls. See `FORMS/MANDATE_TEMPLATE.md`.

An editable file in the agent's working tree is NOT authenticated permission. A digest/checksum printed by the same agent is NOT authenticated permission. Use an owner-controlled protected setting/record and release credentials inaccessible to the coding process; independent CI or a trusted release controller must read the authoritative version. In a new environment without that boundary, the mandate template is only proposed policy, not an enforced release licence. A human can give an initial mandate once; do not demand confirmation for every in-scope change. Never infer production release rights merely from this ZIP.

The capabilities register records where the team has been delegated action, such as DNS, hosting, dashboards and GitHub. Consult it before escalating a routine request. Do not put passwords or actual tokens in the register.

Three action classes:

- **DO automatically:** research, authorised design, bounded implementation, refactoring preserving intended behaviour, tests, routine security fixes and checked releases when the project has verified external enforcement.
- **PROPOSE/EXCEPTION:** material unratified product changes, destructive or irreversible data actions, new financial commitments, privilege expansion, loss of critical controls or ambiguous behaviour whose consequences are severe. Create one precise decision card and continue other ready work.
- **NEVER:** self-authorise, fake evidence or identity, leak secrets, evade vendor terms, modify protected controls to make a red build green, or claim deployment succeeded without read-back.

**A guard refusal is a stop, even when it looks wrong.** Never do the refused action another way: not with another tool, other wording, in parts or by another route. **Suspecting a false positive does not lift the stop:** the refused action stays stopped until the guard's owner has fixed the guard; recording the suspicion is not permission to proceed. Record it with the actor, the exact message, the command's shape with private values removed, "believed false positive: yes or no" and status open, and go on with other ready work. **A named retry is allowed only for a form-only refusal**: one whose message says the action itself is allowed and names the form it must take (for example "write the file, then run it in a separate command"). The same controls must then check the resulting action, and what it will do, before it runs. If they cannot see what will run, or any refusal of the action's substance remains, the action stays stopped. A refusal that names no form is not a form-only refusal, and the released `pretool_guard.py` names none. The playbook lists each guard's form-only refusals and their named forms. The guard's owner reviews the records as one batch, not one ask per refusal, and fixes a confirmed false positive in the guard itself, with a regression test for that case and the guard's existing refusals still refused; never with a standing exception for agents. Guards match what a command would run or read, not text it writes as data, where they can tell the two apart; where they cannot, they refuse.

## 3. Routes: no universal execution machinery

- **NEW_SOFT:** critique and ratify the product brief once, establish key invariants and acceptance proofs, have DA challenge the foundation, then autonomous implementation and release within that scope. Read `ROUTES/NEW_SOFT.md`.
- **EXISTING_SOFT:** inspect current behaviour and baseline first; small authorised changes go through scoped impact analysis, characterisation and risk-tiered delivery; broad audit/remediation has separate A/B/C/D phases and requires scope ratification only when not already mandated. Read `ROUTES/EXISTING_SOFT.md`.
- **CONFIG_AS_CODE:** for live ERP, IaC and operational configuration, preserve dry-run/plan, expected-hash apply, restricted deletions and audit journal. Do not transplant PR-merge deployment semantics. Read `ROUTES/CONFIG_AS_CODE.md`.

A mixed task adopts the strictest applicable route and risk tier for the affected action. A project can contain multiple task types; do not impose one route on every file. Specification *depth* is chosen separately from risk tier: a sharply scoped security patch may need only a task card, while a low-risk but ambiguous feature may need a fuller specification.

## 4. Risk tiers and proportionate gates

A **risk tier describes consequences and blast radius**, not effort or whether the agent feels confident. The starter policy includes common sensitive auth, payments, container, IaC, service-deployment and mobile-signing filenames, but is not semantically complete; enumerate each project's actual security-sensitive entrypoints and prove that a deliberately under-declared change fails. Unknown or mixed risk escalates to the highest applicable tier. Path-based classification is a minimum floor only: an innocently named file can still change auth or production data. A scout brief's blast radius can raise a task's tier; it never lowers the tier set by the protected tier policy. Protect the tier policy in the target-branch/base version; a PR cannot approve its own lower classification. See `CONTROL/README.md`.

| Tier | Typical scope | Review and tests | Release |
|---|---|---|---|
| **T1: consequential** | authentication, sessions, permissions, multi-tenancy, money, public input, customer data, destructive migrations, secrets, CI/governance, production infrastructure, high-risk security | DA before code, separate independent verifier, reproducible negative/security/integration checks, exact-tree evidence and required protected full CI, including browser suite when relevant | Automatic only under pre-existing *independently enforced* T1 release authorisation and rollback provisions; exception if outside mandate |
| **T2: routine product** | bounded feature, page, ordinary bug, reversible refactor without sensitive impact | implementer/TDD + lead freeze + one **combined independent reviewer** scrutinising tests, intent and adversarial risks; targeted tests and required CI; DA stands by for initiative and cross-slice concerns | Automatic under protected CI; post-deploy UI screenshot checks may be permitted when genuinely low-risk and rollback is ready |
| **T3: non-behavioural** | project-state prose, documentation-only, non-security test additions that do not weaken gates | deterministic checks + lead review; proactive DA spot checks over the project rather than per-edit double review | Automatic under applicable repo rules |

T2 combined reviewer is a *role consolidation for low-risk tasks*, not the elimination of the standing DA responsibility. DA still reviews significant decisions, changes in scope, recurring patterns, aggregate changes and pre-go-live cross-cutting risks. If a T2 task gains a critical issue, escalate to T1. A real DA challenge may produce 'no material objection', not an invented issue.

For T1, the verifier must not be the implementer or fixer of its own findings. Reviewers may write durable finding files in their assigned folder **only with tested role-specific hooks and read-only-source execution**; otherwise the limitation must be reported. Tool lists and Bash permissions are not identity separation. See `CONTROL/REVIEWER_WRITE_FENCE.md`. For T2, the combined reviewer must be fresh-context relative to the implementer and cannot change the reviewed code. For T3, no routine second LLM is necessary. An LLM verdict records a finding; *enforceable release authority* comes only from trusted checks and separately controlled credentials.

See `OPERATIONS/OBSERVABILITY_AND_RECOVERY.md` and `SECURITY/UK_DATA_PROTECTION.md` for production audit, logging, incident, recovery and privacy evidence. Changes to these protective controls are T1 where consequential; evidence written solely by the implementing agent does not lift a production gate.

## 5. Intent-to-evidence specification discipline (inspired by Spec Kit; no installation)

**Borrow the reasoning, not the toolkit.** GitHub Spec Kit's useful sequence is: state WHAT and WHY -> clarify ambiguity -> design HOW -> link tasks to requirements -> examine consistency -> implement -> compare what shipped with what was intended. This package creates **no** Spec Kit dependency, `.specify/` directory, new CLI commands, duplicate constitution or parallel `tasks.md`. The established product brief, mandate, ADRs and task board remain authoritative. A model-generated specification cannot grant new scope or release permission.

**Choose the lightest useful specification:**

- **Simple bug, minor reversible change, T3:** use the existing task card: observed symptom, intended outcome, negative/regression case, changed paths and evidence. No extra file or ceremony. A narrow T1 security repair also stays lean if intent is already precise; its *verification* remains T1.
- **Substantial or unclear feature:** clarify observable outcomes, important failure paths, non-goals and constraints in the task card or existing brief. Use `FORMS/FEATURE_SPEC.md` only if requirements interact, cover several components, materially change product behaviour, or repeatedly escape implementation. Never create a feature spec solely because a risk tier is T1.
- **New product foundation:** `FORMS/PRODUCT_BRIEF.md` records the authorised intent and real-world outcomes. Derived feature specifications reference that brief rather than restating it or creating another governing authority.

**The minimum cycle:**

1. **Specify observable intent.** Define the user/operator problem, desired behaviour and meaningful success; separate requirements from architecture choices. Include permissions, failure states, boundaries and existing behaviour to preserve when relevant. Identify the authenticated source of each consequential requirement.
2. **Clarify without needless waiting.** Resolve questions from existing decisions and evidence. Label facts, assumptions and open questions. Make reversible in-mandate decisions autonomously; escalate only a material change of owner intent, new authority or serious irreversible ambiguity. Continue unrelated ready work.
3. **Plan technical HOW and link existing tasks.** Link significant requirements (short stable IDs when useful) to at least one existing work item and a proposed acceptance check. The task graph handles dependencies and parallelism. Do not manufacture a second tracker, multiple duplicate documents or long checklists for simple fixes. Every plan has one line, "checked the shared base repositories: found / not found", with the paths looked at, and each fact in it cites a file and line; the challenger opens each citation.
4. **Challenge consistency at the existing review point.** Before high-impact code, the standing DA checks the authorised spec, technical design, tasks and proposed proof for T1, new foundations and material architecture, including consequential T2 architecture. For ordinary T2 work, the combined independent reviewer performs the coverage check during its existing review rather than adding another compulsory pre-code reviewer. Look for contradictions, missing negative cases, orphan requirements, unowned tasks and invented features. A requirements-quality checklist establishes that intent is testable, **not** that software is implemented or safe to deploy.
5. **Implement, independently prove and converge.** On a frozen SHA/tree, compare actual behaviour and real tests/CI against *each material requirement*. Record genuine gaps and create the smallest bounded repair items on the existing board. Re-check changed bytes. `REQUIREMENTS_COVERED` is a coverage statement with evidence, never a substitute for `VERIFIED`, protected CI or deployed-state read-back.
6. **Version legitimate changes to intent.** When new evidence changes an in-mandate detail, record source, reason, affected requirements and invalidated checks. If it changes material product direction or standing authority, obtain authenticated owner authority. Never rewrite an acceptance criterion merely to fit a failed implementation. Stop the affected iteration at the cumulative limit with `LIMIT_REACHED` or `BLOCKED`, and advance other ready work.

**Practical quality questions:** Is the desired behaviour clear and falsifiable? What should *not* happen? Are permissions, errors, data changes, observability, rollback and external contracts addressed when relevant? Do requirements, design, tasks and evidence agree? Does every nontrivial requirement have an accountable path to a real check? Do not make every question mandatory for every low-risk fix.

**Proof boundary:** specifications, feature trace tables, self-assigned checkmarks and LLM convergence verdicts are review aids, **not executable security gates**. Existing role separation, frozen evidence, protected CI and release authority remain unchanged. Spend additional specification effort only when it reduces rework or improves accepted output; measure that benefit.

### Reviews that find the gaps

- **R1. At least three mutations for T1.** A T1 review breaks the change on purpose in at least three ways and records which test went red for each. For T2, the negative control in `OPERATIONS/AGENT_TEAM_CONVENTIONS.md`, convention 6, is enough. A mutation nothing caught is a finding. If the change has fewer than three behaviours to break, the review says so. For T1 the verifier breaks every changed line it can and lists the survivors (a break no test caught) in the verdict record; each survivor gets a test or a written reason. A test built on made-up data can pass while the screen is cut off from the real store, so at least one check per changed screen reads the real store.
- **R2. Name the layer that enforces.** For a change that looks like a permission change, the review names where access is really enforced (server route, row rule, database function) before it judges whether access widens. A check in the browser protects nothing.
- **R3. A short recheck for a pure merge.** When a reviewed change only had its base merged in, the reviewer may recheck the output of `git show --remerge-diff <merge commit>` and CI on the new head, instead of the whole change. It applies only if every resolution is mechanical, such as two import lines kept. Anything that touches logic, or a T1 file, gets the normal recheck.
- **R4. Critical journeys.** The revenue paths (sign-up, checkout, payment, renewal, refund) and the paths that let people in are listed, each with the automated test that covers it. Before risky work on one, the DA writes three ways it could fail and how each would be noticed.
- **R5. One architecture owner.** The setup record names who decides architecture. A change to a boundary, a data store or an outside dependency gets a short decision record before code. Where rules for the sector apply, the record names them and who checked.
- **R6. A second model family for T1 and every release.** A T1 change and every release get a reviewer running on a different provider's model, on the exact commit, briefed to prove the change fails rather than to approve it, because one family shares its blind spots. No provider is prescribed. Where only one is available, the review says so and the owner accepts that gap. Test: seed known faults into a copy, run each reviewer on it, and compare what each one finds.
- **R7. One label per finding, proved against the live commit.** Every finding of an adversarial review carries exactly one label, with proof run on the live (currently released) commit: `new` (introduced by this change), `made worse` (an existing fault this change worsens) or `already live` (present on the live commit and not worsened). Without it repeated rounds never end, because each round turns up older faults. Whether `already live` findings hold up a release is the owner's decision, recorded once at adoption (START_HERE, first 10 minutes, step 4); by default each becomes a tracked ticket and does not block. A finding labelled `already live` whose fault does not reproduce on the live commit is rejected as mislabelled.

## 6. Task lifecycle: small and durable

A ready work item needs only a goal, source/authority, tier, intended outcome, concise acceptance proof, constraints and cumulative attempt/budget limit. Keep traceability inline for simple work; use the on-demand feature-spec template only when ambiguity or size warrants it. Use `FORMS/TASK_CARD.md`; only expand when complexity justifies it. The lead may be a trusted committer and freeze manager while still not implementing product functionality. Enforce that division with existing hook/credential boundaries where available; prose is insufficient.

1. **Ready:** choose a genuinely ready task from the existing board, check dependency order, standing mandate, scope and tier. Set specification depth from ambiguity/size, not tier; clarify desired behaviour separately from technical plan. DA challenges substantial specifications, T1 plans and novel T2 architecture *before first code*.
2. **Build:** one writer per worktree/task; every copy has an owner and an end (`OPERATIONS/DISK.md`). Tests first or characterisation first where appropriate. Request only the smallest necessary task context. **Scouting:** for a T1 or T2 change that touches more than one module or is ambiguous, the Scout, read-only and in a fresh context, first writes the scout brief (`FORMS/SCOUT_BRIEF.md`, `AGENTS/scout.md`, `OPERATIONS/SCOUTING.md`); the implementer checks it against the code before coding. T3 skips it. Record findings in files/board, not only messages.
3. **Freeze:** lead checks writer's manifest against the actual changed tree and freezes commit or immutable tree ID. No background agent may write to the verified checkout. A separate verifier reads the original task and diff, with direct Git access, not a lead-curated summary.
4. **Prove:** run minimum relevant unit/static/security tests, negative cases, true exit-code reporting and integration/browser checks appropriate to tier. Independently compare frozen behaviour against original accepted outcomes and any material requirement-to-evidence links; passing tests alone may miss an unimplemented requirement. T1 DA independently challenges the release evidence. In T2, one combined reviewer does both roles for that task; the standing DA can separately intervene as needed.
5. **Repair/converge:** if implementation does not fulfil accepted behaviour, append bounded gap tasks to the existing board without silently changing the specification. Same task's verifier/DA may remain across iterations to avoid expensive fresh context, but must re-read durable ledger after compaction and check *new changed bytes*. Re-run affected tests; if rebase changes the tree, rerun relevant checks on rebased bytes. Do not repeat a long browser lane locally merely because an existing protected CI result already proves the exact reviewed state.
6. **Release:** verified and in-mandate task enters external required CI, auto-merge/merge queue and stack-specific deploy. Check which SHA and tree actually shipped. Post-deploy smoke/read-back, monitor, rollback where supported. T1 must not be released by a self-issued DA/verifier approval. Before a release with migrations, prove that the live version still works on the new schema and list the known failures by cause; test: change the cause of a listed failure and the proof must fail.
7. **Close:** report `VERIFIED` only with evidence and, when claiming release, observed deployment; `LIMIT_REACHED`, `PAUSED`, `BLOCKED`, `FAILED`, `RELEASE_NOT_ENFORCED` are distinct. Retire task agents and remove their copies, archive records and resume the next ready node. **Capture:** before closing, ask: is this new and hard to copy (a feature, an algorithm, a data model or a tool that could be intellectual property)? If so, the agent drafts an entry for the [Intangible Assets Register](https://github.com/krystianzajac/business-os/blob/main/templates/intangible-assets-register/INTANGIBLE_ASSETS_REGISTER.md) and the owner approves it. Legal checks the protection, and anything that might be patentable or a trade secret is assessed before any public release, demo or write-up. Finance reviews the cost-to-rebuild figures every quarter. The register is private: its contents never go in a public repository. The same record of technical novelty may also support a research and development tax relief claim; check with an accountant.

An identical Git tree may inherit the same test verdict across message-only rewording if the verifier records both tree IDs as identical and the external check's commit/branch requirements are still satisfied. An identical tree does NOT automatically transfer external branch protections or allow using a CI result attached to the wrong SHA where the provider requires a fresh check.

Practical proof traps: prove mutation actually modified bytes; prove a negative-search check can detect a planted positive; never trust an empty fixture; capture `pipefail` or the underlying process exit code; after dependency/lockfile changes run the full relevant browser lane; a test instrument that has never failed is unproven; derive inventories from source rather than hand-maintaining them; check that an async ruling arrived before the freeze, not just before the lead's report.

## 7. Devil's Advocate: permanent role, efficient activation

The DA is **not** a ceremonial final reviewer. Its remit includes detecting flawed requirements, missing negative or failure cases, specification/plan/task contradictions, requirements quietly altered to fit code, scope, UX, security, architecture, incentives, performance, regressions and blind spots in the *process*. The DA may open its own investigation without waiting for the lead's request. It must independently inspect Git source/diff and relevant logs via safe read-only access. Critical, reproducible objections block affected releases and must be reflected in a durable ledger or external task record. The coordinator cannot silently close a critical finding by summarising it away.

Activate DA at: new brief/foundation; T1 plan; material new architecture; scope/tier escalation; repeated verifier failures; security or production events; integration milestones; periodic independent project audit; and suspicious changes in the gate itself. T2 micro-fixes do not require two parallel final reviews when one fresh combined reviewer suffices and the standing DA's broader patrol remains active. The permanent obligation survives the death or compaction of an individual conversation.

**Checked challenge (`CONTROL/scripts/review_gate.py`).** A role that nothing checks does not run. The package supplies the checks; the adopter installs them (`CONTROL/README.md`, step 8), and until then the roles are only described.

- **Independence.** The challenger never authored what it challenges: not the plan, the code or the tests under review. Every record names the author and the challenger. The gate checks that the two NAMES differ. Real independence needs authenticated identities (separate accounts or keys for the author, each reviewer and the owner) and records that the author's account cannot edit; the names alone prove nothing.
- **Patrol.** The DA runs on its own schedule, started by a scheduler the adopter installs and not by the lead, chooses its own topics and also takes requests. Each scheduled run commits a patrol record. The patrol check warns the owner summary when no patrol record is inside the period (7 days by default); a warning does not block.
- **Brief.** The DA's brief gives the plan or the code and the acceptance criteria, never the author's reasoning or conclusions, and asks for an attack, never a confirmation.
- **Tiers.** T1: the DA challenges the plan before a builder starts, and an independent verifier checks the final commit. T2: the combined reviewer's record at the final commit. T3: unchanged.
- **Records** are committed in the project under `.playbook/reviews/` and bound to the exact plan sha256 or commit SHA. A pass lists the attacks tried and their evidence (commands or tests run, and what happened); a bare pass is invalid. Adding a new, well-formed record does not raise the risk tier of the work it reviews; changing an existing one does.
- **Pre-builder gate** (a `PreToolUse` hook the adopter installs on starting or messaging an implementer): refused unless a GO record exists for the exact text of the plan, from a challenger other than its author. Any edit to the plan voids its GO. There is no free-text bypass, not even a stated "no new code" reason. An exception is a record under `.playbook/owner/exceptions/` with the owner's good Git signature and a decision reference, naming the reviewed revision; the merge head may differ from that revision only by added record or exception files.
- **Pre-merge gate** (the pre-merge script and a required CI check, both installed by the adopter): for T1 and T2, refused unless a committed record bound to the PR head (or to an ancestor from which the head differs only by added records) is a PASS by a challenger whose name is not the author's, with at least one attack and its evidence. A record for an older SHA is stale; an uncommitted one does not exist for the gate. A GO on the plan never stands in for the final commit.

**Before claiming enforcement,** an adopter needs evidence of all of these: the hook is in the settings and a test start on an unchallenged plan was refused; the merge check is a required status on the protected branch and a test PR without a record was blocked; the patrol is scheduled outside the lead's session and a patrol record exists; the gate script, hook settings and `.playbook/reviews/` and `.playbook/owner/` cannot be edited by the lead's account (CODEOWNERS and branch protection); the author, each reviewer and the owner commit under separate authenticated identities. Without all of them, say "described and locally tested", not "enforced" (`VALIDATION.md`).

A DA's ability to read Git is not security isolation. On platforms where subagents share an OS identity, protect the release boundary outside the agent runtime. Use an independent CI identity when an actual attest-and-release policy requires it.

## 8. Goals, loops, graphs and autonomy

- **GOAL:** authorised product outcome, measurable milestone, and bounded execution task whose original requirements and evidence are traceable. Claude's `/goal` can provide session-level continuation where installed and compatible, but its own evaluator is not an independent test runner. Persist lifetime budgets independently because counters may reset after resume.
- **LOOP:** small red/green/refactor cycle; limited repair-verification iterations; controlled project continuation; timed CI/polling. Use explicit prompts, not an unrestricted bare periodic coding loop. Separate task completion from `LIMIT_REACHED` or session death.
- **GRAPH:** use the existing backlog/dependency structure, adding only missing predecessor, writer, check and release relations. Parallelise independent work in isolated worktrees, inside the temp space budget. Set a limit on parallel agents in the setup record and prefer 2-3 effective writers initially; grow only after measuring test capacity, quota usage and conflicts. Agent Teams/dynamic workflows are optional, not requirements.

A lead conversation is not a daemon. To run while the user is absent, use a durable host/service manager with heartbeat/watchdog, task state and bounded restart. `CONTROL/scripts/watchdog_probe.py` is the supplied *local liveness probe*; install an independent scheduler and restart controller as described in `CONTROL/WATCHDOG_SETUP.md`, or label recovery `WATCHDOG_NOT_AUTOMATED`. Resumption reconciles `git status`, worktrees, task board, active agents, background tests, PRs, CI, deployed revision, and cumulative budget before work resumes. A stale heartbeat alone does not prove an agent is dead; check process identity and duplicate-writer locks. A blocked exception never stops unrelated ready work.

Proactively detect: unexpected paid CI activity or lost billing visibility, agent silence without progress, test finished without a reader, PR open longer than the project's risk-appropriate threshold, zero ready tasks, failed watchers, queue growth and memory pressure. Poll at a measured interval, not on every idle message. Distinguish a healthy wait from a hung process. Never fabricate a RUNNING state.

## 9. Throughput under subscriptions

**Evidence boundary:** long-lived contexts, repeated wake-ups and serial test queues can consume substantial subscription capacity. Raw cache token totals are not the same thing as subscription quota usage; numerical savings must be measured on each real project rather than assumed.

Default optimisation order:

1. Short core rules; read route and task evidence on demand. Persist file-based facts. Reuse DA/verifier across *rounds of a task*, retire at task completion. Trial per-agent `autoCompactWindow: 200000` on versions that support it, confirm effective environment overrides and rehydrate ledger after compaction.
2. Stop duplicate idle summaries, keep event-driven notifications. Keep a lead fresh enough to avoid a huge accumulated coordination transcript, without discarding the canonical board state. Review long-running contexts against accepted outputs.
3. Tune model by actual accepted-task quality and usage. The lead chooses and names the model for every agent it starts: [`AGENTS/lead.md`](AGENTS/lead.md), "Model choice". **No universal Opus pin.** Sonnet is an eligible default for bounded coding/UX/routine coordination; use Opus selectively for hard design/security or when measured results warrant it. If an owner mandates all Opus for a project, retain that authority and measure the cost rather than changing it silently.
4. Remove redundant *overlapping* reviews, not reviews that find real defects. T1 retains separate DA and verifier; T2 one combined independent review unless a new issue demands escalation.
5. Unblock tests without uncontrolled spending: costed parallel CI browser shards, isolated separate test runners without production secrets, cached deterministic dependencies (one install per lockfile, shared or copy-on-write), heavy jobs one at a time per account, in arrival order, through `heavy_run.py` (synthetic load included: CPU burners, stress loops and parallel copies of a suite; one script per queue hold, the generator started by the script that holds the ticket and trapped on exit, so no generator outlives its ticket), targeted local suites before expensive full lanes. Never skip dependency-change coverage or falsely transfer a failing result.
6. Measure **independently accepted tasks per day**, time from ready to deployed, quota-limit stops, total context per accepted change, rework escapes, CI wait, paid CI/job-minutes per accepted change, actual bill/forecast and autonomous human interventions. Compare like-for-like windows; note limits, model choices and scope changes.

**Provider options:** Codex CLI authenticated with an eligible ChatGPT subscription and OpenAI's Claude Code plugin are candidates for read-only cross-model review or bounded delegation; verify allowed account/workspace use, privacy, quotas, isolation and that independent gates still apply. Avoid automatically invoking the plugin's Stop-hook review on every stop. Kimi Code subscription guidance currently says personal interactive use only and prohibits non-interactive automation; do not use it as an autonomous subscription failover engine without explicit updated permission/terms. Native Claude fallback does not constitute reliable billing-limit cross-provider failover. If a true external supervisor is installed, a cross-provider task handoff must be checkpointed, isolated, policy-compliant and tested; absent that supervisor, record `LIMIT_REACHED` and let other available independently scheduled work continue.

## 10. Recurring-spend control: autonomous software must have an owner-approved budget

**Why this exists:** repeated automated CI triggers, extra matrix legs and agent-generated reruns can multiply a small per-run charge into substantial unexpected bills. Account-level billing evidence and a real budget cap are necessary; a model estimate or a single job price cannot substitute for them.

**The standing mandate must contain a spending envelope, not an open-ended permission to create recurring charges.** Before running unattended in a new project, inventory *all* services whose costs scale with activity: GitHub-hosted CI and matrix legs, paid self-hosted/cloud runners, metered AI or coding APIs, cloud instances, deployment previews, data storage and retention, backups, bandwidth/egress, email/SMS, hosted browser/device testing, observability and paid security scans. Record what is included in an existing plan, how charges begin after an allowance, the billing owner and the current vendor rates. Self-hosted hardware can avoid GitHub-hosted runner charges but not electricity, depreciation, administration, or security and availability costs. Prefer the least-cost safe execution model, not the superficially cheapest one.

**Authorize once, operate continuously inside the limit.** Use an owner-authenticated, protected budget record (see `FORMS/COST_ENVELOPE.md`) with: service and scope; billing cycle and currency; expected jobs/runner type/minutes per run and frequency; expected gross run cost, included allowance, forecast incremental bill; weekly trigger ceiling and approved monthly cap; alert thresholds; provider-level hard stop where supported; billing observer; and an explicitly bounded emergency/testing reserve if desired. An agent-controlled YAML or spreadsheet cannot approve its own higher limit. The lead may batch, schedule and run existing authorized tests and releases *without per-run human approval*. A new recurring service, matrix expansion or a forecast crossing the approved envelope needs an external budget decision or a genuine no-extra-cost redesign. T1 scrutiny applies to CI/protection changes regardless of monetary size.

**Make incremental cost visible at design time.** Any PR adding a workflow, runner, shard, matrix leg, trigger, retry, schedule, storage retention or provider must state the resulting execution graph and estimated extra cost per run/week/cycle at the *currently observed run frequency*, not just the cost of a single job. Count aggregate billed job-minutes across all concurrent legs; parallel jobs may shorten wall time while multiplying billable minutes. Treat a change to CI topology as a cost change even if all checks improve quality. A missing price, unknown trigger count or unavailable billing feed is `SPEND_VISIBILITY_LOST`, not a free service. The DA challenges cost escalation and unjustified duplication as well as quality.

**Monitor from provider evidence, not from the agent's guess.** An independent read-only billing/run-count collector should capture actual spend, included-allowance position, runner-minute usage, run counts, trend and the configured hard cap. Run a cost check at least daily and give the owner a concise weekly actual-vs-budget, last-seven-day run-rate and projected billing-cycle spend, even when costs are below limit. Alert on a new service, missing billing permissions, stale source, fast-growing CI count, oversized per-run cost, forecast overrun or hard cap absent. The example `CONTROL/scripts/cost_probe.py` validates provider-adapter snapshots against a **protected policy** and has negative tests. It **does not fetch a bill, establish independent authorship, set a vendor hard cap, or stop GitHub billing itself**. The external monitoring service must treat `ALERT` and `ERROR` as real incidents, not silently ignore them. If the collector is down, fail closed for **new chargeable expansion**; continue genuinely no-incremental-cost work and preserve existing required safety gates.

**Provider safeguards take precedence over prompt promises.** Where possible, the billing owner configures a hard spending budget with stop-usage behaviour, plus warnings at suitable thresholds (GitHub supports 75/90/100% alerts). Verify the scope, account, effective budget and stop behaviour rather than assuming a notification is a cap; included usage and other overlapping budgets may affect when work is blocked. **A hard cap can halt CI and all releases.** Never treat that as a green build. Recover with an already authorised isolated runner or reserve; if no safe path remains, leave the release blocked and request a single explicit, bounded expense exception for an essential security fix. Do not silently re-enable paid runners or remove required checks.

**Eliminate needless runs without weakening release validity.** Prefer small/cheap deterministic checks during iteration and heavy browser/security suites on a frozen merge candidate. Cancel superseded PR-branch runs where safe; batch frequent pushes; avoid reflexive reruns; cache dependencies safely; make parallelism/sharding costed choices. Do **not** indiscriminately disable `push` checks on `main`, `merge_group` checks, required status checks, post-deploy smoke tests or environment-specific validation. Reuse a prior result only when the tested tree, dependencies, configuration, required checks, target integration state and provider commit/merge requirements actually permit it. Retest when the merge changes bytes, the dependency graph changes, or the protected merge queue requires a new result. A skipped required test is a blocked release, never a cost saving.

**Using GitHub:** `OPERATIONS/GITHUB.md` has an Actions budget, ten rules that stop wasted minutes, each with a snippet, and when a GitHub-hosted agent suits. Skip it if the project does not use GitHub.

**Stop/continue rule:** when a paid service hits the approved cap, run-rate limit, untrusted budget configuration or lost observability, stop *new paid consumption* under that service. Continue safe research, existing local/free checks or other independently authorised jobs; keep requirements and regression evidence intact. Log the reason, exact financial exposure, blocked release(s) and cheapest safe recovery, and show one decision card only if the existing standing mandate cannot cover it. Never increase a cap, switch to a different paid account or remove tests to manufacture progress. A budget incident is a priority event for the lead and DA.

**Authoritative sources:** GitHub's current [Actions billing](https://docs.github.com/en/billing/concepts/product-billing/github-actions), [runner pricing](https://docs.github.com/en/billing/reference/actions-runner-pricing), [spending budgets](https://docs.github.com/en/billing/how-tos/set-up-budgets), and [merge queue requirements](https://docs.github.com/en/repositories/configuring-branches-and-merges-in-your-repository/configuring-pull-request-merges/managing-a-merge-queue). Rates and product rules are time-sensitive; check again at install time.

## 11. Continuous security before and after release

A scan that passed at development time does not protect a deployed app against tomorrow's disclosed CVE, credential exposure or cloud configuration drift. **Every project must have an appropriate, owner-backed security lifecycle**, documented at setup with actual automated PR/build checks **and** post-release advisory/exposure monitoring. See `SECURITY/CONTINUOUS_SECURITY.md` for the cadence, tools, incident ownership, false-positive/waiver governance, IoT/mobile/SaaS profiles and scanner limitations. Required scans run in protected CI; new critical/exploited findings on deployed revisions enter the existing incident workflow promptly. A missing, stale or failed required scanner is `NOT_VERIFIED`; never turn it green by disabling it or silently ignoring a finding. Periodic scans use the existing bounded CI budget and read-only identities. No agent may pen-test an unapproved production target or send private source to an unapproved scanner.

`CONTROL/scripts/security_probe.py` and its examples are **snapshot validators only**. They cannot validate report provenance, create a schedule, run SAST/SCA/DAST, authenticate a scanner exception or enforce a release gate. Security outcomes depend on the real tools, protected policy and alert delivery installed in each project. The DA must question missing coverage, scanner integrity, stale feeds, private-code exfiltration and unpaid monitoring load, not just code quality.

## 12. Release boundary and credentials

Production release is a stack-specific capability, not a feature magically created by adding `CLAUDE.md`. To label auto-release **ENFORCED**, a trusted operator must verify:

- The correct target branch has required non-bypassable (by coding agents) status checks and protection against force pushes. If merge queue is enabled, checks also run on `merge_group`. Workflows/policy cannot be weakened by the PR they purportedly gate.
- A trusted controller checks scope/mandate, relevant risk tier and required test proof. The supplied `risk_tier.py` checks only declared file-based tier floors (including authored merge commits); it **does not** prove that reviews occurred, detect semantic intent or authenticate sign-off. Synthetic merge-group commits rely on separately protected PR checks.
- No coding agent can edit the release controller, forge the required check identity, access production credentials or change branch rules. For sensitive release gates, separate privileged CI identity, CODEOWNERS/rulesets and protected environments are necessary as appropriate.
- The deploy process is configured for the actual stack: staging/canary if applicable, smoke checks, read-back, alert/rollback, no implicit production migration or destructive data changes. Protected CI can merge and deploy without the owner when the standing mandate explicitly allows it.
- Secrets stay outside the coding identity. A fake canary credential test confirms no access to 1Password, Keychain, SSH agent, browser sessions or cloud admin consoles. Local hooks and `bypassPermissions` are not security boundaries; never rely on them as such.

**Release notes:** every actual shipped product revision has a concise evidence-based release note tied to the independently confirmed deployed SHA/build. Keep internal deployment evidence distinct from sanitised customer-facing changes, and correct notes after partial rollouts or rollbacks. Follow `OPERATIONS/RELEASE_NOTES.md` and `FORMS/PRODUCT_RELEASE_NOTES.md`; do not mistake a draft or Git tag for deployment.

No protected pipeline? Continue permitted development and tests. **An explicitly owner-approved elevated mode** may use lead-held operational deployment credentials for eligible low-sensitivity scopes while retaining PR/CI, separate review, base-controlled risk checks, real deployment read-back and rollback. It **never** gains `RELEASE_ENFORCED` status; document the accepted ceiling and migrate towards separate release identities. Without that trusted opt-in, `RELEASE_NOT_ENFORCED` remains a release blocker. See `OPERATIONS/ELEVATED_MODE.md` and `CONTROL/RELEASE_ENFORCEMENT.md`. No routine Merge/Deploy clicks are required in either configured profile.

The original `pull_request` sample can be disabled by the candidate's own workflow change, despite reading a trusted base policy. Prefer a separate required workflow or the carefully scoped base-only example, with a negative PR test. For actual CI reference integration, inspect `CONTROL/RELEASE_ENFORCEMENT.md`, `CONTROL/examples/` and `CONTROL/README.md`. Both are *adapters*, not universal drop-in pipelines.

## 13. Owner interface and state

Give the owner one authoritative external board view with: goals, next ready tasks, what's shipped, blockers, with weekly cost actuals/forecast, plus a `Waiting on you` decision queue containing precisely what choice is required, consequences and a recommended option. Do not ask the owner for access/actions already delegated and reachable. Keep concise daily/periodic summaries; don't send a notification every time an agent goes idle. Every important task result contains the committed SHA/tree, tests/CI links, DA disposition and deployed revision where relevant.

**The `Waiting on you` queue:** every ask carries **since** (the date first asked, shown as its age, oldest first), **recommend** (the recommended answer in one line) and **if no answer** (what happens if it is never answered, often "nothing breaks; it stays parked"). A recommendation whose answer leads to a gated action says so in its own text, for example "yes (then one approval)", never implying that no further approval is needed. `CONTROL/scripts/check_asks.py` checks the owner's queue before it is shown. It refuses an ask with a field missing, a malformed or future date, text too long to show, or a recommendation that hides a further approval. Asks older than a week are printed as information, oldest first; they page nobody.

**Unattended does not mean uncontrolled spending.** The lead must know what each recurring automation costs, how it is bounded, and what provider evidence proves the amount. **Unattended does not mean unattended failure.** If the team is idle without a reason, the watchdog is down, every task is blocked, or quota has exhausted all legitimate capacity, show an explicit status and retry at the next legitimate event. Never bypass quality, vendor terms or credentials to create artificial activity.

## 14. New-project bootstrap and company boundaries

For a new product, start at `BOOTSTRAP/FIRST_HOUR.md` and use `BOOTSTRAP/PROJECT_LAUNCH.md` **once** to establish legal ownership, approved stack, relevant shared-platform rights, GitHub/hosting/database/test service access, a scoped spending policy, real security boundaries and tested operational recovery. Generate concise root `AGENTS.md` and `CLAUDE.md` files from the **separate** templates. Use `BOOTSTRAP/TECHNOLOGY_DEFAULTS.md` to select the default stack; new mobile targets use Flutter/Dart except for a documented authorised exception. Existing projects preserve their established working stack and harness unless a separate migration is justified. For a company, personal base repos or credentials must never become implicit dependencies merely because the same person founded both entities.

An unattended claim requires a **real** clean build/test and, when authorised, a signed/deployed revision with external read-back. For iOS and Android, prove the supported signing and internal-distribution pipeline without an owner pressing Build; external store review may still be outside anyone's control. The setup checker only lint-checks a self-attested record. See `CONTROL/scripts/bootstrap_probe.py` and `BOOTSTRAP/MOBILE_DELIVERY.md`.

## 15. Lessons learnt and self-improving loops

Use `OPERATIONS/LESSONS_AND_IMPROVEMENT.md` for material incidents, repeated failures, escaped defects, expensive CI/test patterns and proven improvements. The *record* belongs to the existing project task/incident board (one `LESSONS.md` fallback if none); no parallel backlog. The **lead** batches new lessons weekly, the **DA** independently challenges root causes and proposed fixes, and a reviewer judges a bounded, reversible experiment against baseline evidence. Adopt, revert or seek more evidence; do not promote by a model's enthusiastic self-report. The method itself receives a monthly or milestone review, with cross-project learning transferred only after legal/confidentiality review and without sharing private data.

A learning proposal does not grant access to credentials, changes to protected CI, a broader mandate, additional spend or cross-company reuse. Such changes remain T1 and pass the existing trusted governance path. Each recurring defect must become a permanent regression guard (test, lint, hook or policy check) or contain an explicit independently challenged reason why one is not appropriate. These reviews are lightweight and must not create continuous token-burning agents or block normal releases.

## 16. Adoption and self-check

1. On a new project start with the one-time `BOOTSTRAP/PROJECT_LAUNCH.md` and generated root `CLAUDE.md`/`AGENTS.md`; on an existing project inspect its incumbent harness. Read existing harness and compare with this specification; identify overlaps, stronger incumbent controls and genuine gaps. Preserve existing product briefs, ADRs, acceptance sources and task boards. Record accepted differences. Do not impose a new global project manager or alter the owner's established workflows.
2. Keep `CLAUDE.md` short and place detailed routes/agent policies where the installed Claude version supports on-demand loading. Check current model aliases, tool availability, agent team limitations and active hooks rather than assuming support.
3. From a verified full extraction of the package, run **`python3 -I -m unittest discover -s CONTROL/tests` from the package root**. Copying only `CONTROL/` is insufficient because some tests check adjacent templates and documents. Test every installed hook with both malicious and normal input. Check risk tiers using policy from the latest trusted target revision, with candidate commits since their Git merge-base; deliberately test stale-base PRs, manual merge-only security changes, renames, policy edits, and multiple commits. For merge queues, both PR and merge-group checks must be independently required.
4. In a disposable project, force an attempted self-disable of the risk-tier workflow, an unknown path declared T2, a forbidden reviewer Write, a failed test, real DA objection, halted verifier, quota stop, CI failure, identical-tree reword and rollback/read-back. Exercise three specification cases: a trivial fix needing no new file, an ambiguous cross-component feature with missing negative behaviour, and an implementation that tries to change its failed requirement after the fact. Verify exact reported outcomes, and whether code and metadata can be forged by a writer.
5. Verify protected release controls independently in the real repo before enabling automatic production deployment. If this has not been done, status remains `SPECIFIED / NOT ENFORCED`, never `PASSED`.

### What this package actually supplies

| Control | State out of the box |
|---|---|
| Risk floor classifier from base policy, unit tests | **EXECUTABLE/TESTABLE** locally; fail-upwards policy and case-insensitive governance floors in v6.5, but still not a semantic classifier or external gate |
| Stalled-agent/watchdog snapshot probe | **EXECUTABLE/TESTABLE** locally; CLI output is explicitly self-attested and needs an authenticated external adapter/scheduler |
| Obvious secret/destructive-tool local PreToolUse guard, unit tests | **EXECUTABLE/TESTABLE** locally; best-effort tripwire only |
| GitHub Actions tier-check sample | **EXAMPLE**, must be copied, adapted and made a required check; not a release control by itself |
| Standing mandate, capabilities, agent/brief/audit/feature-spec, **project CLAUDE.md and AGENTS.md**, lessons and setup templates | **SPECIFIED**, help define intent and coverage; no new release gate or authority |
| Independent DA/Verifier roles | **SPECIFIED** as separate contexts; real security identities absent |
| Automatic merge, protected deployment, release approver | **NOT SUPPLIED**; detect and use existing trusted stack-specific systems or install separately |
| Durable scheduled review/lessons learning and cross-project promotion | **SPECIFIED**; requires existing board/scheduler and independent trusted governance, not a running daemon in this ZIP |
| 24/7 restart supervisor and multi-provider failover | **NOT SUPPLIED**; local watchdog probe is provided but requires independent scheduling and recovery control |

### References (for future compatibility checks)

- GitHub security features / licensing: https://docs.github.com/en/get-started/learning-about-github/about-github-advanced-security
- Trivy filesystem/config/image scans: https://trivy.dev/docs/latest/target/filesystem/
- Semgrep CE: https://semgrep.dev/docs/
- OWASP ZAP DAST: https://www.zaproxy.org/docs/
- CISA known exploited vulnerabilities: https://www.cisa.gov/known-exploited-vulnerabilities-catalog

- Claude Code subagents and compaction: https://code.claude.com/docs/en/sub-agents
- Claude Code hooks and permission modes: https://code.claude.com/docs/en/hooks ; https://code.claude.com/docs/en/permissions
- Claude Code cost guidance: https://code.claude.com/docs/en/costs
- GitHub required checks, merge queue and rulesets: https://docs.github.com/en/repositories/configuring-branches-and-merges-in-your-repository/configuring-pull-request-merges/managing-a-merge-queue ; https://docs.github.com/en/repositories/configuring-branches-and-merges-in-your-repository/managing-rulesets/available-rules-for-rulesets
- Codex plugin: https://github.com/openai/codex-plugin-cc
- Kimi Code use guidelines: https://www.kimi.com/en/help/kimi-code/community-guidelines

- Spec Kit SDD reference (ideas only; no dependency installed): https://github.github.com/spec-kit/quickstart.html

See `CHANGELOG.md` for the public, non-confidential version history and `VALIDATION.md` for current review evidence.

## 17. Practical operating habits

The starter policy, the self-editable sample workflow and the path for an agent to persist findings have known weak spots. The v6.5 controls and tests address them, but are not *production enforcement* until installed and challenged in an actual project.

**Keep working habits small:** read `OPERATIONS/AGENT_TEAM_CONVENTIONS.md` when setting up a new team; use one `FORMS/MEMORY_INDEX.md` with the current `FORMS/RESUME_POINT.md` after compaction; keep a single existing backlog and owner decision interface. The lead consults a compact capabilities table at each session start and before any owner ask. Agent model selection follows "Model choice" in `AGENTS/lead.md`.

For light bootstrap use `BOOTSTRAP/FIRST_HOUR.md`; defer production signing, scanners other than the secret guard and the CI secret scan, backups and elevated-release authorisation until the affected launch/release phase, without postponing safe development.

## Optional host-level reboot recovery

A trusted owner may opt a dedicated agent host into narrowly constrained restart-and-resume operations, with the recovery path proved before restart delegation. This is not default agent authority. See `OPERATIONS/HOST_REBOOT_AND_RESUME.md` and `FORMS/HOST_REBOOT_APPROVAL.md`. Prefer fixing process memory exhaustion and preserving disk encryption.
