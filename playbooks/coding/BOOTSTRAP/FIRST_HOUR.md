# First hour: get useful work started without misrepresenting release readiness

Use this on **new projects**. For an existing healthy project, audit only gaps, preserve working infrastructure and begin its existing backlog. Do **not** force mobile setup on a web-only project or four slow scanners before the first safe code task.

## Ten decisions, with safe defaults

| # | Owner question | Default if unanswered |
|---|---|---|
| 1 | Which legal entity owns this project, its code and data? | Record `OWNER_UNCONFIRMED`; work only in an explicitly authorised existing workspace; no production/service provisioning |
| 2 | What product outcome and initial scope are approved? | Use the existing trusted brief; otherwise investigation and draft specs only |
| 3 | Where is the single backlog and owner decision interface? | Use established board; if none, local task list with no external notifications |
| 4 | Is this an existing stack or new web/mobile/backend product? | Preserve existing stack; for new mobile default Flutter; new web default TypeScript/Next.js where suitable |
| 5 | Which shared libraries or scaffolder may this entity legally use? | No cross-company private repo access until ownership/licence is verified |
| 6 | What is the monthly spend and emergency paid-CI ceiling? | No **new** chargeable services or CI matrix expansion; use already approved capacity only |
| 7 | Which production and release profile is authorised? | `protected_ci`; no elevated activation and no production release until protection is proved |
| 8 | Are DNS, hosting, database and deploy operations delegated? | Read-only discovery; no writes outside already authenticated standing authority |
| 9 | What data may reach external model providers and test environments? | Synthetic/non-sensitive only; no customer or sensitive data without authorisation |
| 10 | Which external messages, deletions and exceptional actions may agents do? | No messages to real people; no irreversible production changes; decision card for exceptions |

**The owner need not complete a form to start coding.** The lead derives answers from existing protected records, labels missing facts and advances reversible, non-chargeable, already authorised tasks. Ask only for the minimum missing decision that blocks the requested action.

## Day-one minimum (agents can begin safe development)

- [ ] Inventory the project, existing product purpose, organisation and code permissions
- [ ] Recover current task board, product brief and approved technologies; don't overwrite working controls
- [ ] Check actual Git access and read-only access to already authorised external services
- [ ] Establish branch/worktree, exact install/build/test/single-test commands and short `CLAUDE.md`/`AGENTS.md`
- [ ] Confirm role responsibilities, one writer, DA for relevant risks and a safe way to record findings
- [ ] Measure free disk space; state the temp space budget per session in the setup record; schedule `watchdog_probe.py` with a `disk` policy (or record `WATCHDOG_NOT_AUTOMATED`); prove `heavy_run.py` runs and removes its folder (`OPERATIONS/DISK.md`)
- [ ] Confirm existing spend limits and avoid unapproved paid resources
- [ ] Choose the first reversible, testable, in-mandate task and start; stage missing prerequisites separately

## Before the **first production release** (not prerequisites for harmless code tasks)

- [ ] Owner/source authority and data-handling boundaries authenticated
- [ ] Required CI and base-controlled risk check independently negative-tested
- [ ] SAST/SCA/secrets scans and relevant mobile/container/IaC checks wired to actual required results
- [ ] Security follow-up cadence and post-deploy inventory owner assigned
- [ ] Release identity/assurance profile explicitly declared; if elevated, owner acceptance + eligibility proven
- [ ] Hosting, DNS, DB migrations, environment secrets, rollback and SHA read-back tested
- [ ] Billing collector, account-level caps and monitoring verified; self-hosted runner isolation tested
- [ ] Relevant backups/recovery, monitoring and alert path proved; do not assume a repo template implements them
- [ ] For mobile only: Flutter toolchain, Xcode/Android SDK, headless signing and store delivery tested on host
- [ ] For 24/7 operation only: external scheduler, liveness monitoring, resumable work and single-writer restart tested

These are *conditioned by product scope* and cannot be replaced by ticking a box. Attach evidence to the existing board and use `TEMPLATES/PROJECT_SETUP_RECORD.json` for the machine-readable self-attestation, not as privileged authority.
