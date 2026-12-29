# First hour

Template: BOOTSTRAP/FIRST_HOUR v1

## Who uses this

**First hour: get useful work started without misrepresenting release readiness.** Use this on **new projects**. For an existing healthy project, audit only gaps, preserve working infrastructure and begin its existing backlog. Do **not** force mobile setup on a web-only project or four slow scanners before the first safe code task. The secret guard and the CI secret scan are the exception: a key can leak with the first commit or post, so both are there on day one.

## First check: prove which identity this agent uses

Do not infer identity from what a command prints. Prove that the agent acts as its own GitHub App through the project's normal authentication route, using the attributed read-back in step 4 of the [recipe `onboard-agent-identity`](../../../recipes/onboard-agent-identity/RECIPE.md) (in the ZIP: `RECIPES/onboard-agent-identity/RECIPE.md` under the playbook root): a comment the agent creates must be authored by the App's bot account. Put the App's git credential helper in the repository's own config (`git config --local`), never in the global `~/.gitconfig`: a global helper applies to every repository the computer account uses, including ones the App does not cover, and can break them. `git config user.email` is only commit metadata, not identity.

If the identity cannot be established, or it is the owner's personal account, hold all authenticated work and set up the agent's own App identity with that recipe. For elevated mode, the owner also keeps a private decision repository that the agent reads only through a separate read-only "decision reader" App, and the working App is not installed there (see OPERATIONS/ELEVATED_MODE.md). The owner and the agent must be distinguishable: the rule is that agents never use the owner's personal tokens, and the owner's own approvals only mean something if the agent cannot give them.

## Owner questions, with safe defaults

| # | Question | Safe default if unanswered |
|---|---|---|
| 1 | Who is each person in "People and routes" in AGENTS/README.md, the independent person included? | Nothing goes live until every row has a name |
| 2 | Which legal entity owns this project, its code and data? | Record `OWNER_UNCONFIRMED`; work only in an explicitly authorised existing workspace; no production/service provisioning |
| 3 | What product outcome and initial scope are approved? | Use the existing trusted brief; otherwise investigation and draft specs only |
| 4 | Where is the single backlog and owner decision interface? | Use established board; if none, local task list with no external notifications |
| 5 | Is this an existing stack or new web/mobile/backend product? | Preserve existing stack; for new mobile default Flutter; new web default TypeScript/Next.js where suitable |
| 6 | Which shared libraries or scaffolder may this entity legally use? | No cross-company private repo access until ownership/licence is verified |
| 7 | What is the monthly spend and emergency paid-CI ceiling? | No **new** chargeable services or CI matrix expansion; use already approved capacity only |
| 8 | Which production and release profile is authorised? | `protected_ci`; no elevated activation and no production release until protection is proved |
| 9 | Are DNS, hosting, database and deploy operations delegated? | Read-only discovery; no writes outside already authenticated standing authority |
| 10 | What data may reach external model providers and test environments? | Synthetic/non-sensitive only; no customer or sensitive data without authorisation |
| 11 | Which external messages, deletions and exceptional actions may agents do? | No messages to real people; no irreversible production changes; decision card for exceptions |

## Answers without a form

**The owner need not complete a form to start coding.** The lead derives answers from existing protected records, labels missing facts and advances reversible, non-chargeable, already authorised tasks. Ask only for the minimum missing decision that blocks the requested action.

## First-hour checklist

- [ ] Inventory the project, existing product purpose, organisation and code permissions
- [ ] Recover current task board, product brief and approved technologies; don't overwrite working controls
- [ ] Check actual Git access and read-only access to already authorised external services
- [ ] Establish branch/worktree, exact install/build/test/single-test commands and short `CLAUDE.md`/`AGENTS.md`
- [ ] Confirm role responsibilities, one writer, DA for relevant risks and a safe way to record findings
- [ ] Measure free disk space; state the temp space budget per session in the setup record; REQUIRED: schedule `watchdog_probe.py` with a `disk` policy and install the copies report hook `CONTROL/scripts/copies_report.py --hook` (`CONTROL/examples/claude_hook_fragment_copies.json`; it only reports, and a copy is removed at task close with `--remove PATH`), proved in a fresh session; prove `heavy_run.py` runs and removes its folder (`OPERATIONS/DISK.md`)
- [ ] This project's own secret guard is installed in project-level settings. In a real session it refused a realistic fake at every entry point it covers, and allowed one ordinary call.
- [ ] This project's own CI secret scan is a required check. It finds a fake made inside the job on every run, and the host refused to merge a change that failed it.
- [ ] Both checks refused when the scanner was missing, when the check timed out and when an input could not be read. The record names the versions tested.
- [ ] Neither check depends on a hook, setting or file that belongs to another project.
- [ ] If the agent tool has no hook that can block: the session is recorded as **not qualified** and works in restricted mode (`SECURITY/CONTINUOUS_SECURITY.md`)
- [ ] Confirm existing spend limits and avoid unapproved paid resources
- [ ] Set up the update check: the shared recipe [stay-current](../../../recipes/stay-current/RECIPE.md), weekly or daily as the owner chooses
- [ ] If more than one agent or session works for the owner: set up the shared page, the list of decisions, a chair and an outside reviewer in ten minutes ([set-up page](../../../recipes/work-with-other-agents/templates/SET_UP_IN_TEN_MINUTES.md); in the ZIP: `RECIPES/work-with-other-agents/templates/SET_UP_IN_TEN_MINUTES.md`)
- [ ] Choose the first reversible, testable, in-mandate task and start; stage missing prerequisites separately

## Before any route leaves SHADOW

- [ ] The first-week setup of GOALS, LOOPS and GRAPHS in MASTER_PLAYBOOK.md is complete, with evidence
- [ ] Owner/source authority and data-handling boundaries authenticated
- [ ] Required CI and base-controlled risk check independently negative-tested
- [ ] SAST/SCA scans, the day-one secret scan and relevant mobile/container/IaC checks wired to actual required results
- [ ] Security follow-up cadence and post-deploy inventory owner assigned
- [ ] Release identity/assurance profile explicitly declared; if elevated, owner acceptance + eligibility proven
- [ ] Hosting, DNS, DB migrations, environment secrets, rollback and SHA read-back tested
- [ ] Billing collector, account-level caps and monitoring verified; self-hosted runner isolation tested
- [ ] Relevant backups/recovery, monitoring and alert path proved; do not assume a repo template implements them
- [ ] For mobile only: Flutter toolchain, Xcode/Android SDK, headless signing and store delivery tested on host
- [ ] For 24/7 operation only: external scheduler, liveness monitoring, resumable work and single-writer restart tested

## About these conditions

These are *conditioned by product scope* and cannot be replaced by ticking a box. Attach evidence to the existing board and use `FORMS/PROJECT_SETUP_RECORD.json` for the machine-readable self-attestation, not as privileged authority. They are the conditions before the first production release, and are not prerequisites for harmless code tasks.

## Every agent starts from the playbook

It covers every agent the team runs, reviewers and other vendors' agents too. Each agent's start-up instructions cover these four points, in the team's own words:

1. **Start from the playbook:** `START_HERE.md` and the agent's role page, in the version that the project adopted.
2. **Never idle while work for you is open:** wake at a short interval, within the spending limit. A long poll is only for an empty queue.
3. **Lead helpers** where the work splits and the tool allows it. The agent stays answerable for the result.
4. **Take part in the team's retro** every week, or at the rhythm the owner has set.

- [ ] Every agent's start-up instructions are on one list, and a person has checked the four points when the agent was added.

Where a tool cannot do one of the four, the instructions say what does it instead, such as an outside timer that wakes the agent. A reviewer may have helpers gather evidence; it reads the change and gives the verdict itself. Instructions do not prove behaviour: whether the agent follows them shows in its work and at the retro.
