# Release history - shareable edition

## v6.13.0 - every project guards its own secrets, reviews end, a lead that keeps moving (prepared 13 December 2026)

**None of these rules has been tried in a real project for this release.** Reviewers checked the text, and tests ran the scripts and examples. Treat each rule as unproven until your own project has shown that it works there.

**Stricter than v6.12.0.** A project pinned to an earlier version is unaffected. On adoption:

- **Secrets, from day one.** Each project has its own session secret guard and its own required CI secret scan, both proven with a realistic fake and proven to refuse on failure, before work starts; v6.12.0 asked for secret scans before the first production release. A session that cannot be guarded works in restricted mode: no real credentials, and a person checks any text before it leaves the machine (`SECURITY/CONTINUOUS_SECURITY.md`, `BOOTSTRAP/FIRST_HOUR.md`).
- **Reviews.** At least three deliberate breaks for each T1 or T2 change (R1), the enforcing layer named (R2), a short recheck only for a purely mechanical merge (R3), critical journeys listed with their tests (R4), one named architecture owner (R5) and a second model family for the riskiest changes, or the owner's accepted gap (R6): `PLAYBOOK.md` section 5. At most two review rounds, then simplify, prove or accept the risk: `OPERATIONS/AGENT_TEAM_CONVENTIONS.md`, convention 17.
- **A guard refusal is a stop, even when it looks wrong** (`PLAYBOOK.md` section 2). The only retry is the form that the guard itself names.
- **Heavy jobs need free memory.** `heavy_run.py` starts nothing under 10% free memory (`memory_share`, settable), or when it cannot read the figure.
- **The owner's queue.** Every ask says since when, what is recommended and what happens with no answer (`PLAYBOOK.md` section 13, `CONTROL/scripts/check_asks.py`).
- **Every agent's start-up instructions hold four fixed lines,** checked by `CONTROL/scripts/check_startup.py` (`BOOTSTRAP/FIRST_HOUR.md`).
- **Every tool that can start work has the same guard**; one without a guard starts nothing (`CONTROL/README.md`).
- **Releases.** A held promotion is pinned, a status follows a read-back, an exemption needs four answers, "ready" means run on the target, and a pass names what ran (`CONTROL/RELEASE_ENFORCEMENT.md`, S1 to S9).
- **Owner alerts use fixed wording**, with no text that an agent chose (`OPERATIONS/OBSERVABILITY_AND_RECOVERY.md`, section 6).

**Action on adoption:** replace `heavy_run.py` in every project of the account at the same time. First clear what the old runner says is left. A job's temporary folder is now in the system temporary area, not under `~/.playbook-heavy` (`OPERATIONS/DISK.md`); a v6.12.0 runner does not look there, so it would call what a v6.13.0 run left "only its record" and would not count it. Going back to v6.12.0 needs the same order: look at what v6.13.0 left, then change the script.

**Also added:**

- `CONTROL/scripts/housekeeping_probe.py`: read-only; forgotten copies and overdue drills (`CONTROL/WATCHDOG_SETUP.md`).
- Tests that meet the real thing (T1 to T7), manual and exploratory testing, performance and scale, browsers and languages: `BOOTSTRAP/QUALITY_BASELINE.md`.
- Shared hosts, container disk space and where temporary folders go: `OPERATIONS/DISK.md`. Guards on a shared machine: `CONTROL/README.md`.
- Watchers that do not hide alerts, databases, on call: `OPERATIONS/OBSERVABILITY_AND_RECOVERY.md`. Containers, choosing a technology, a share for debt, elevated-mode mechanisms that exist, small shell traps: the page each belongs to.
- `OPERATIONS/GITHUB.md`: an Actions budget, ten rules against wasted minutes, and hosted or local agents. Optional.
- Six lines a lead runs at every routine check: `AGENTS/lead.md`.
- A weekly self-improvement retro, with its failure signals and metric: `OPERATIONS/LESSONS_AND_IMPROVEMENT.md`. The duty starts only when the shared rule and recipe are approved; until then the existing weekly review stands.

The pre-tool guard is unchanged. Required tests and release authority are unchanged. Source: adopter feedback and a scope analysis, generalised.

## v6.12.0 - heavy jobs in arrival order, one scratch subfolder per agent, scouting (9 December 2026)

- `CONTROL/scripts/heavy_run.py`: heavy jobs start in arrival order. Each job takes a numbered ticket and holds a lock on it while it waits or runs; a dead waiter or holder gives up its place at once; `--accept` never ends the one-job guarantee; one deadline covers the whole wait; a waiter names the holder and calls one past its time limit OVERDUE, never signalling it; a signal while waiting ends only the wait; the one-minute load average is recorded at each end of a hold (`LOAD ROSE`, `LOAD UNKNOWN`). Every v6.11 guard is kept. `OPERATIONS/DISK.md` gains the queue and how a project opts in; synthetic load is a heavy job (`PLAYBOOK.md` section 9, item 5).
- A draft ticket left by a runner that died before naming it (`queue/.new-<hex>`) is removed by the next runner, under the queue lock, if nobody holds it.
- **Action on adoption:** use the same `heavy_run.py` in every project of the account. A v6.11 runner still respects the lock but takes no ticket, so it can start ahead of queued jobs. A run that a v6.11 `--accept` closed (`accepted, outcome unknown`) names no process, so after the upgrade it refuses every start until a person who saw its job end gives `--reconcile RUNID --who NAME`. One `--wait-minutes` deadline also covers the wait for an accepted job: a way that clears only after it gives the turn back.
- One scratch subfolder per concurrent writer: the brief line in `TEMPLATES/TASK_CARD.md` and `AGENTS/lead.md`; a complete **Scratch paths written** line in the verifier, combined reviewer, Devil's Advocate and UX reviewer reports; an optional root-level scratch listing for the lead.
- Scouting before implementation, as a measured trial: `OPERATIONS/SCOUTING.md`, `AGENTS/scout.md`, `TEMPLATES/SCOUT_BRIEF.md` and the read-only helper `CONTROL/scripts/list_test_collaborators.py` with its tests. One sentence each in `PLAYBOOK.md` sections 4 (a scout brief can raise a tier, never lower it) and 6 (Build step 2), and one line each in the implementer, lead, combined reviewer and independent verifier profiles and the task card. No core rule changes.
- `OPERATIONS/AGENT_TEAM_CONVENTIONS.md`: three conventions (a failure only under load is a bug, update the branch before CI, one poller per CI run) and convention 6 wording (a mutation is shown in place and undone by hand edit, never by a version-control reset). Task card: every load experiment goes through the heavy-job queue.
- Adds `NOTICE.md` (credit line, source and licences) and the credit line under the title of `START_HERE.md`, so a copy of this folder alone keeps its licence terms.
- The pre-tool guard is unchanged. No change to review independence, required tests or release authority. Source: adopter feedback and a contributor's suggestion (scouting).

## v6.11 - copies end, and heavy jobs queue (1 December 2026)

- Adds `OPERATIONS/DISK.md`: every test's temporary folder is removed, and every worktree, checkout, build output and cache has an owner and an end, with one short line where each kind of work is ordered. Earlier versions ordered copies and, apart from one sentence in `EXISTING_SOFT.md`, never their end.
- Adds `CONTROL/scripts/heavy_run.py`: one heavy job at a time per account, in its own folder, under a free-space floor, a ceiling and a time limit. The folder is removed when the run ends, and the run fails if anything was left in it; what can't be removed is named, and a run that did not record its end refuses later ones until `--accept`. It removes and judges nothing else. `--stop`, `--hold`, `--release`; every inspection is yes, no or unknown, and unknown never passes for no. What was tested where is in `VALIDATION.md`.
- Extends `watchdog_probe.py`: floor in GB and as a share of the disk, growth per hour, size of named folders. It now writes one state file. Inventories with `min_free_mb`, with or without descriptive keys, work as before, unless such a key is a near miss of a real one: it is then taken for a misspelling and refused (names like `warn_free_mb` and `min_free_pct` are known and tolerated); the alert text now also gives the space left. Defaults are provisional.
- **Action on adoption:** the setup record requires `disk_budget` and `temp_space_budget_gb` from the develop phase, so a record from 6.10 or earlier reads `INCOMPLETE` until they are stated. Projects pinned to an earlier version are unaffected.
- The pre-tool guard is unchanged. No change to review independence, required tests or release authority.

## v6.10 - optional host reboot and unattended recovery (27 November 2026)

- Adds default-disabled owner-delegated host reboot, with proven recovery before granting restart, trusted supervisor, quiet-window coordination, rate limits, narrow privilege and independent post-boot evidence.
- Adds approved-host and resume-note templates; explicitly avoids treating FileVault-off/auto-login as a safe default.
- Adds negative-path documentation tests. No change to existing production release/security authority.

## v6.9 - consistency corrections (23 November 2026)

- Corrects stale adoption and primary playbook version labels.
- Moves release-history and validation headings to the top of their respective files.
- Uses the existing task-state vocabulary in product release notes and a separate descriptive deployment-outcome field rather than inventing machine statuses.
- Adds regression contracts for current-version alignment, header hierarchy and release-status vocabulary. This is a corrective documentation release with no change to release authority or security architecture.

## v6.8 - product release notes (23 November 2026)

- Clarifies that the playbook changelog is distinct from release notes for applications built under the playbook. Adds an evidence-based product release-note workflow and reusable template, including actual deployed revision, customer/internal audiences, privacy-safe disclosures, rollback corrections and publication ownership.
- Connects the workflow to launch guidance and release enforcement checks; adds focused contract regressions. Does not alter v6.7 security, governance or release-authority decisions.

## v6.7 - operational assurance and UK personal data (22 November 2026)

- Adds explicit, proportional standards for independent audit trails, system log collection failure, end-to-end error reporting, independent backups and measured restoration (`OPERATIONS/OBSERVABILITY_AND_RECOVERY.md`).
- Adds a UK GDPR engineering/governance playbook covering controller/processor accountability, lawful bases, DPIA, DSAR, AI vendor data flows, transfers, erasure/backup restoration and timed breach decisions (`SECURITY/UK_DATA_PROTECTION.md`). UK legal details require owner/legal confirmation.
- Adds a non-authoritative structured evidence template and fail-closed reference linter with adversarial negative tests (`CONTROL/scripts/operational_assurance_probe.py`). These check references, **not** operational truth or legal compliance.
- No other v6.6 architecture decisions reopened.


## v6.6 - narrow follow-up (21 November 2026)

- Extends case-insensitive T1 floors to tenant isolation, RBAC, permissions, rate limiting, security-folder proofs and public contact/form handlers, with classifier regressions. Semantic changes still need explicit assessment.
- Removes the persisted checkout token header immediately after trusted-base fetch, including failure cleanup, before PR object inspection. Keeps `pull_request_target` data-only; this sample is not installed governance.
- Gives concrete externally controlled owner-decision evidence examples for small teams, with real access isolation required.
- Clarifies a tightly bounded owner-approved ordinary customer-data opt-in for elevated mode, with enforced named exclusions, read-only data access, independent backup and restore evidence, and setup linter checks. Other excluded classes stay ineligible; the linter cannot authenticate an owner.
- No other v6.5 decisions changed.

## v6.5 - unattended release profiles and hardened starter controls (21 November 2026)

- Fixes high-risk starter-policy defaults: unknown paths now T1, explicit routine-code T2 allowlist, case-insensitive protected filenames for governance, workflows, data/migrations, middleware, webhooks and lockfiles. Also avoids the false positive from overbroad `*lock*` matching and ignores unrelated `Tiered pricing` prose in a commit message.
- Adds `CONTROL/RELEASE_ENFORCEMENT.md` and an example trusted-base-only PR risk workflow. Clearly exposes the self-edit limit of the older `pull_request` sample. Organisation required workflows and separate credentials remain the stronger solution; privileged `pull_request_target` never executes candidate code.
- Adds opt-in `lead_held_keys_accepted` elevated delivery alongside autonomous protected CI, with external authenticated owner decision, data eligibility, existing independent checks and rollback, honest `RELEASE_NOT_ENFORCED` labelling and an exit plan. The setup-record linter now rejects missing elevated decision references and ineligible classes, without treating a self-declared reference as authentication. Neither profile needs repetitive manual Merge or Deploy clicks after setup.
- Adds a tested direct file-tool reviewer Write/Edit fence plus role-specific frontmatter hooks, a tested local PID/transcript watchdog probe (not a scheduler or restart controller), and explicit installation/negative-test guidance.
- Separates a practical first-hour new-project checklist from before-first-release assurance; adds owner direction, ten safe-default decisions, session capabilities, scope-aware data handling and delegated DNS.
- Adds durable memory index/resume point, short agent-team conventions, model guidance, frozen material specs with `[SPEC <ID> AS-n]` scenario trace, and recurring lessons that become permanent regression guards or documented exceptions.
- Adds one machine-status glossary with a contract test; de-duplicates assurance caveats by reference to the rationale map. The existing T1/T2/T3 lanes, independent T1 verification, T2 fast lane, cross-company boundaries, continuous vulnerability monitoring and spend controls remain intact.

## v6.4 - whole-system rationale and adversarial corrections (21 November 2026)

- Adds `WHY_THIS_PLAYBOOK_EXISTS.md`, explaining objectives, decisions and trade-offs. Read once at adoption, not on every agent turn.
- Fixes the **sample** risk-tier policy's inadequate common-filename coverage for authentication, payments, container/IaC, hosting and mobile entitlements. Adds negative Git-history tests and preserves the ordinary docs-only T3 fast lane.
- Adds explicit `self_attested_only` metadata and warning to cost and agent-health probe CLI responses while retaining existing statuses and exit codes. Adds CLI regression tests.
- Adds fail-closed wall-clock bounds for the sample risk checker's Git subprocesses and a CI job timeout to reduce unattended stalled-run cost, with a regression test.
- Requires project-specific sensitive-path mapping and deliberate tier-downgrade tests at bootstrap. The path checker remains a minimum floor, not a semantic reviewer or independently protected CI by itself.
- Preserves the T1/T2/T3 lanes, permanent DA, frozen verification, autonomous protected delivery, privacy boundaries, continuous security, spending authority, Flutter default, company-neutral bootstrap, durable state and controlled lessons loop.

## v6.3 - project bootstrap and continuous improvement (21 November 2026)

- Adds `SECURITY/CONTINUOUS_SECURITY.md`, a security-profile template and a tested optional security snapshot checker covering PR/build scans, post-release vulnerability monitoring, stale/missing reports and incident response. No scanner or vendor schedule is silently installed.
- Adds a one-time, company-neutral project bootstrap with legal/technical boundaries, provider access, CI/cost authority, build-host configuration, recoverability and real unattended delivery proof.
- Makes Flutter/Dart the default for new iOS/Android applications, with an authorised, evidence-backed exception path; keeps existing product stacks where replacement is not justified.
- Adds **ready-to-copy** `TEMPLATES/CLAUDE.md` and `TEMPLATES/AGENTS.md`, drawing on tested short-project-instruction practices. No mandatory duplicate rulebook or task tracker.
- Adds portable quality guarantees and an evidence-based reuse decision checklist. Approved internal component libraries, backends, scaffolders and operations harnesses are optional and must pass real consumer/recovery checks.
- Adds `OPERATIONS/LESSONS_AND_IMPROVEMENT.md` and `TEMPLATES/LESSON_ENTRY.md`, defining event-driven capture, weekly project reflection, bounded experiments and trusted governance for promotion.
- Includes a reference project setup record and offline self-attestation linter, with explicit warning that this does not enforce release authority, spending or mobile signing.
- Preserves the inherited risk classifier, security tripwire, health and cost probes and their tests. See `VALIDATION.md` for current test counts and limitations.

## v6.2 - metered-spend controls

Introduced a spend envelope, recurring CI/API cost estimates, protected budgets, billing/run-rate snapshot checks and documented safe handling of exhausted budgets. Cost-saving measures cannot bypass required security tests or cause unverified releases.

## v6.1 - adversarially corrected monitoring

Expanded input validation and regression tests to prevent incomplete monitoring snapshots falsely reporting healthy states; retained risk tiers and protected release authority.

## v6.0 - specification discipline without a new dependency

Introduced risk-appropriate intent/requirements clarification, traceability, consistency challenges and bounded convergence. No external Spec Kit installation, new tracker or per-task owner review gate.

## v5.1 and earlier - lean autonomous operating system

Established New Soft, Existing Soft and configuration-as-code routes, permanent DA, task-scoped role lifecycles, T1/T2/T3 review, frozen-tree verification, protected autonomous release where proven, test/monitoring reference scripts, conservative usage under fixed subscriptions and preservation of stronger existing project harnesses. Earlier tests corrected Git-history and monitoring edge cases. The templates are never a substitute for installed provider protections.

**Distribution note:** this log intentionally contains no client incidents, private tool names, financial account data or project-specific research measurements. Keep such material in the owning organisation's private incident board, not in a publicly shared playbook.
