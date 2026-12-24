# Optional unattended host reboot and agent resumption

**Default: DISABLED.** This capability is a project/host-specific, owner-authorised operational exception, **not** a prerequisite of autonomous development and not a general permission to administer the host. It is particularly useful on dedicated macOS build hosts when resource exhaustion disrupts long-running agents. Prefer diagnosing/fixing memory leaks, bounding concurrency and restarting individual processes before rebooting the whole machine. A high-memory-pressure alarm alone is not sufficient authority to reboot.

## Two independent capabilities

1. **Recover after reboot** (can the host reliably bring back the network, supervisor and exactly one intended lead session?). Install and prove this first, including a restart performed by a human.
2. **Initiate an unattended reboot** (can the lead request a host reboot within the owner-approved envelope?). Enable only after recovery is independently proved. A host that can reboot itself but cannot resume is a worse failure mode.

The host restart mechanism must be supervised **outside the lead agent session**. The lead may request a reboot, but should not be able to edit its own trusted authorisation, recovery supervisor, restart limits, or validation evidence. A company-specific installation may use a locked-down launchd service/LaunchAgent, a managed MDM policy, dedicated VM hypervisor controls or another audited supervisor; there is no universal Mac command that safely works on all configurations.

## Required owner decision and security boundaries

- Record the exact host, legal owner, OS identity, projects affected, allowed triggers, quiet-window/maintenance rules, maximum restart rate, blackout periods, alert/notification channel, rollback and emergency disable mechanism in `TEMPLATES/HOST_REBOOT_APPROVAL.md`. Reference authenticated owner authority held outside agent-writable material. No approved record = no delegated reboot.
- **Protect data at rest by default.** Auto-login on macOS may be unavailable with FileVault enabled and FileVault may require an authenticated unlock after a cold boot. Turning FileVault off is **not** the normal or recommended solution. Prefer a managed, separately assessed unattended-boot design or VM/host setup that preserves disk encryption. If a dedicated, physically secured machine intentionally uses auto-login and disables FileVault, the owner must individually accept the physical-access, theft, personal-data, credentials, insurer/compliance and recovery consequences; do not allow it for sensitive or production-customer data by default. Test actual boot behaviour; don't infer it from configuration.
- The agent's login account remains non-admin and segregated from personal/production credentials. Never store an administrator password, recovery key, token or reusable privileged command in the project, script, transcript or resume note.
- If the owner deliberately delegates local restart, a **single exact** command may be allowed through a protected root-owned sudoers file, installed only by an administrator and validated with `visudo -c` (for example `/sbin/shutdown -r now`, with exact arguments). Never grant wildcard shell commands, `sudo ALL`, editing sudoers, or Docker socket/root equivalence. `sudo -n -l` can test permission without invoking the reboot. A privileged wrapper with independently enforced policy is preferable when requiring limits; a bare passwordless shutdown command cannot enforce quiet periods or rate limits. The lead must never be authorised to change that policy.
- Protect the restart policy, launchd configuration, executable scripts and session-lock path with OS permissions the agent cannot bypass. A Markdown capabilities row does not grant OS-level privilege. Confirm access denial to policy modification and other privileged commands.

## Recovery supervisor: install and test before reboot access

- Start at login/boot using an independently administered supervisor. On macOS a LaunchAgent with `RunAtLoad` can start *after user login*; it does **not** solve FileVault unlock, automatic login or power-on alone. Use a trusted, executable-owned, narrowly scoped launcher, not an editable agent-controlled script with privileged execution.
- Bring up and verify actual network prerequisites (for example a VPN), authentication availability and remote visibility; wait for readiness rather than relying solely on a fixed sleep. Apply a bounded timeout and report failure out of band.
- Reconcile existing processes, `tmux` sessions, task ownership, stale locks, worktrees and CI state; look at what `heavy_run.py` says a crash left, and accept it. Use an OS-level exclusive lock or independently managed lease before launch: **one active writer for one task/worktree**. Do not trust `pgrep` alone. Do not automatically delete a lock just because a transcript is old.
- Resume from a durable, project-specific checkpoint and a verified session/worktree identity. `claude --continue` can resume the wrong or an outdated conversation when multiple sessions exist; use it only when its selection semantics have been verified for this installed version and host. Validate state against Git, task board and CI before writing, testing, merging or deploying.
- Use the existing `TEMPLATES/RESUME_POINT.md` plus a dated `TEMPLATES/HOST_REBOOT_RESUME_NOTE.md` instance. Include interrupted agents, scheduled jobs, watchdog, keep-awake process, network dependencies and safe next actions. The note is not authority and must contain no secrets or personal data.
- Startup must be idempotent and observable: independently stored log entry for boot ID, project/session, action and outcome; out-of-band alert on failure or excessive retries. Use test/dry-run mode with a harmless command instead of Claude so recovery can be tested without starting a writer.

## Permitted reboot procedure

1. Diagnose resources and record evidence: memory pressure/swap, process growth, failed builds, OOM/crash records and alternatives attempted. Prefer worker/process restart if sufficient.
2. Check owner mandate, current time/blackout, cooldown, restart-count limit, host health and out-of-band notification. Any missing data, unreachable alert channel or unclear authority means stop and notify owner.
3. Obtain a host-wide **quiescence barrier**: no active build/test, filesystem migration, release/deploy, backup restore, key rotation, teammate task or uncheckpointed write. Ask affected agents to checkpoint and await acknowledgements; unknown process state blocks reboot. Explicitly distinguish host-wide reboot from restarting one Claude session.
4. Persist the resume note and task/CI identifiers in durable storage, verify the file was written, capture baseline logs and alert owner that a planned reboot is beginning.
5. Execute only the delegated, prevalidated restart action; log trigger and command result. Do not retry automatically if the action returns an ambiguous outcome.
6. After recovery, reconcile sessions/jobs and restore required watchdog, scheduling and connectivity; validate Git/task/CI state and owner notification with a separate receipt. If resumption fails, alarm and **do not reboot in a loop**.

## Acceptance drills (in this order)

1. Dry-run launcher with harmless action: exactly one invocation, accurate logs, no duplicate writer, correct project selection.
2. **Owner manually reboots**: prove unattended disk unlock/login (if supported), network, supervised launch, job recovery and external 'back' notification. If any step needs a human, mark `HOST_RESUME_NOT_AUTOMATED` and do not grant reboot.
3. Owner/admin installs narrow restart right, verifies syntax and denial of other privileged operations. Test non-rebooting `--check`/permission-list commands and unauthorised configuration edits.
4. During an explicitly approved quiet window, agent triggers one supervised reboot and proves post-boot task-state reconciliation, service recovery and owner receipt. Record timestamps and failures, not just agent claims.
5. Negative drills: active build, parallel agent, failed checkpoint write, unavailable network/VPN, wrong Claude session, stale lock, watchdog dead, reboot rate exhausted, unexpected login prompt and missing notification. All must fail closed or alarm without inducing repeated reboots.

## Residual limits

Power failure or panic may leave no fresh resume note; reconcile from the latest safe state. GUI login prompts, OS updates, firmware prompts and FileVault unlock can prevent headless recovery. Hardware failure, unavailable storage or VPN outages may be unrecoverable remotely. Reboots affect *all* local jobs and users, not only the initiating agent. The last successful boot and test do not guarantee future unattended recovery. Maintain an independent owner-controlled access/recovery route.
