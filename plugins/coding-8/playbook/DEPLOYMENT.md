# Deployment and recovery

Template: DEPLOYMENT v1

## First week

1. Do the first-week setup of GOALS, LOOPS and GRAPHS in MASTER_PLAYBOOK.md.
2. Read the existing state, recover the delegated authority and choose the minimum installation, as in the first hour of [START_HERE.md](START_HERE.md) and in [BOOTSTRAP/FIRST_HOUR.md](BOOTSTRAP/FIRST_HOUR.md). Do not overwrite a functioning project or duplicate its tracker.
3. For a new project run [BOOTSTRAP/PROJECT_LAUNCH.md](BOOTSTRAP/PROJECT_LAUNCH.md) once, and generate the short root `CLAUDE.md` and `AGENTS.md` from the separate forms [FORMS/CLAUDE.md](FORMS/CLAUDE.md) and [FORMS/AGENTS.md](FORMS/AGENTS.md).
4. Install the project's own secret guard and its own required CI secret scan, and prove both with a realistic fake, before work starts ([SECURITY/CONTINUOUS_SECURITY.md](SECURITY/CONTINUOUS_SECURITY.md)).
5. Install the external scheduler for the watchdog, or record `WATCHDOG_NOT_AUTOMATED` ([CONTROL/WATCHDOG_SETUP.md](CONTROL/WATCHDOG_SETUP.md)); measure free disk space and prove that `heavy_run.py` runs and removes its folder ([OPERATIONS/DISK.md](OPERATIONS/DISK.md)).
6. Choose the first reversible, testable, in-mandate task and start. Stage the missing prerequisites separately and attach evidence to the existing board.

## Capability register

Use [FORMS/CAPABILITIES_TEMPLATE.md](FORMS/CAPABILITIES_TEMPLATE.md). For each system (source host, hosting, DNS, task tracker, billing, mobile distribution, secrets, production data and the optional agent host) it records the purpose, the action allowed without asking the owner, the credential identity (never a secret), the evidence or read-back, and the limit or exception. Also record, from what was observed, the proof of what the identity cannot do (a denial test), the scheduler or NOT AUTOMATED, how to stop it, its owner and the fallback.

The special limit of this function is spending: record the billing account and the read-only usage source, who controls hard caps and spend envelopes, the approved recurring-spend policy and the runner inventory. If billing is inaccessible, mark `SPEND_VISIBILITY_LOST`, which does not imply zero cost. The lead loads a concise form of the register at each session start and checks it before any owner ask. It describes delegation and is not a substitute for external permissions.

## Phased enablement

1. **Safe development, no release.** Implement, test and freeze concrete tasks inside approved spend and data boundaries. Release capabilities that are not proved are recorded as blocked without blocking unrelated coding. The owner decides the mandate; nothing here needs a release.
2. **Release with `protected_ci`** (the default). Evidence for the step: the list "Before any route leaves SHADOW" in [BOOTSTRAP/FIRST_HOUR.md](BOOTSTRAP/FIRST_HOUR.md) and the verification checklist in [CONTROL/RELEASE_ENFORCEMENT.md](CONTROL/RELEASE_ENFORCEMENT.md), with negative installation tests. The owner and the operator of the protected controls decide.
3. **Elevated profile, only by the owner's explicit opt-in** for eligible low-sensitivity work ([OPERATIONS/ELEVATED_MODE.md](OPERATIONS/ELEVATED_MODE.md)). Evidence: the owner-controlled approval reference, the denial tests and a migration task from day one. It stays `RELEASE_NOT_ENFORCED`.
4. **Optional parts, each only when needed:** mobile delivery ([BOOTSTRAP/MOBILE_DELIVERY.md](BOOTSTRAP/MOBILE_DELIVERY.md)) and 24/7 operation, which needs the external scheduler and a tested single-writer restart.

What sends a step back: a failed denial test, a failed or skipped required check, lost billing visibility (stop new chargeable expansion), an owner revocation, or a protected control that no longer holds. A change of role, system or provider means qualifying it again (the recipe qualify-agent-for-role, [COOKBOOK.md](COOKBOOK.md)).

## Emergency stop

**Who and with which control.** The owner stops elevated releases at once by revoking the approval; an agent-editable file cannot override a revocation ([OPERATIONS/ELEVATED_MODE.md](OPERATIONS/ELEVATED_MODE.md)). The owner, or the mandate's expiry or revocation, ends delegated authority. The lead stops a silent agent and ends what it started ([AGENTS/lead.md](AGENTS/lead.md)). Provider hard caps and branch protection stop paid use and release. A guard refusal is a stop for that action until the guard's owner has fixed the guard (MASTER_PLAYBOOK.md section 2).

**What carries on.** A blocker pauses that node, not the whole team. Safe research, existing local or free checks and other independently authorised work continue; new paid consumption and the affected release stop (section 10).

**Who reconciles.** The lead reconciles the actual processes, Git, board and CI before work resumes (see the next section).

**How often the stop is tested.** NOT CHECKED: this playbook sets no frequency. The watchdog install requires a trial of a dead process, a stale transcript and a stale lock ([CONTROL/WATCHDOG_SETUP.md](CONTROL/WATCHDOG_SETUP.md)).

## Recovery and resume

After a crash, restart, restore or outage, the lead reconciles `git status`, worktrees, the task board, active agents, background tests, PRs, CI, the deployed revision and the cumulative budget before work resumes. It also looks at what `heavy_run.py` says a crash left, and ends every copy whose task has ended ([OPERATIONS/DISK.md](OPERATIONS/DISK.md)). A stale heartbeat alone does not prove an agent is dead: check the process identity and the duplicate-writer locks, and never run two writers for one worktree. Unknown actions are read back first. A message is a notification; the file or the board card is the record, and the resume point and memory index are a hint, never authority ([OPERATIONS/DURABLE_MEMORY.md](OPERATIONS/DURABLE_MEMORY.md)). Without an external scheduler and restart manager, say `WATCHDOG_NOT_AUTOMATED` and do not claim 24/7 recovery.
