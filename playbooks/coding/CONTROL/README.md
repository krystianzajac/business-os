# Control examples: exact limits and installation

This directory contains **tested local prototypes and a GitHub CI adapter**, NOT a complete trusted release system. Installation has to respect each project's existing hooks and CI, and requires separate authority for production credentials/rulesets. Do not overwrite existing controls blindly.

## Security snapshot probe (optional; not a scanner)

`python3 CONTROL/scripts/security_probe.py CONTROL/examples/security_policy.json CONTROL/examples/security_snapshot.json --mode pr --revision aaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaa` illustrates validation of required scanner snapshots against a stated policy, and `--mode scheduled` illustrates freshness of periodic checks. These examples are historical samples, not live scans. To use in production, independently enforce the actual scanner workflow/policy and provide authenticated provider reports; the probe alone is NOT a protected gate and accepts author-written JSON. A missing or failed scan must block the relevant release in real protected CI; schedules and alert routing must be separately installed. See `SECURITY/CONTINUOUS_SECURITY.md`.

## What is runnable now

In the extracted package:

```sh
python3 -m unittest discover -s CONTROL/tests -v
python3 -m py_compile CONTROL/scripts/*.py
python3 CONTROL/scripts/health_probe.py --snapshot CONTROL/examples/health_snapshot.json --now 2026-11-11T12:00:00Z
```

`CONTROL/scripts/risk_tier.py` reads the **latest trusted target-branch** `.playbook/risk_policy.json`. For a normal PR it evaluates every authored commit since the Git merge-base, including authored merge commits, so a stale feature branch does not have to rebase merely to pass this checker. Every authored commit needs exactly one `Tier 1`, `Tier 2`, or `Tier 3` line. It checks the changed-path minimum against the commit's first-parent diff and the aggregate candidate diff; using `--no-renames` exposes both sides of sensitive renames. This does **not** infer the semantic risk of code, prove tests ran, validate signatures, certify a DA/verifier or protect itself from modification unless the executable is loaded from trusted target-base in independently protected CI.

GitHub **merge_group** commits are GitHub-generated and may not carry an authored Tier line. The `--mode merge_group` option excludes merge commits from declaration checks, so it is acceptable **ONLY** in the trusted `merge_group` event, where separately required **pull_request risk-tier checks on every queued PR** have already validated authored merges. Never invoke `--mode merge_group` for an ordinary PR, even if a model suggests it to avoid failures. The target-group base must be an ancestor of its head. The sample workflow selects the mode from GitHub's event, not PR content. If your deployment process cannot guarantee both required event checks, disable queue mode and install a project-specific trusted controller rather than relaxing the check.

`CONTROL/scripts/health_probe.py` accepts a read-only JSON snapshot from an existing board/watcher adapter and flags stale agents, unread completed tests, old PRs, dead watchers, missing monitoring data and no ready work. Incomplete or timezone-naive snapshots fail instead of falsely returning CLEAR. As of v6.1, each agent/watcher/PR entry needs a non-empty ID, each agent and PR needs a recognised uppercase state, an open PR needs its opening time, and a completed-work flag cannot coexist with a running agent or open PR. Future watcher and PR timestamps raise alerts. The snapshot adapter must normalise its own native state names to this contract; the probe still is not a durable supervisor. It is a tested **probe, not a durable watchdog or restart supervisor**; stale progress alone must never cause an automatic duplicate-writer restart. See `examples/health_snapshot.json`.

`CONTROL/scripts/pretool_guard.py` is a local Claude `PreToolUse` *tripwire* for obvious credential-path access, hard resets and force pushes. Its sample hook uses an absolute project-root path and fails closed on malformed tool events. It also recognises these commands with split or long flags, with options before the subcommand, and after `sudo` or another command. A plain search or a commit message may name one, unless a pipe, a redirect, a substitution or an option of the search could run the text. The script's first lines list what it still misses. It is not a full Bash parser or an OS security boundary; an agent with unrestricted shell access and the same file identity can bypass it. Its default is to deny malformed hook messages. Run it under least privilege, avoid broad local secrets, and test installation with a fake canary. Its refusal is a stop, also when it looks wrong: `MASTER_PLAYBOOK.md` section 2.

The v6.5 reference checker bounds each Git subprocess to 60 seconds (a timeout fails closed), and its GitHub Actions sample job has a 15-minute maximum duration. Adjust the job ceiling only with a documented repository-size and cost case; never treat timeouts as PASS. This caps a class of unattended CI stalls but is not an overall provider spending cap.

The v6.5 example risk policy defaults unknown paths to T1, recognises governance and common sensitive files case-insensitively, and uses an explicit T2 allowlist for ordinary product paths. Treat it as a **starter floor**, not a complete project risk map. In every receiving project, add its actual sensitive paths under protected review and create negative tests that prove those paths cannot pass as Tier 2/3. Preserve T3 for genuine non-security documentation.

**Probe interpretation:** `health_probe.py` and `cost_probe.py` preserve their historical `CLEAR`/`ALERT`/`ERROR` statuses for adapters but now explicitly include `self_attested_only: true` and a warning. A `CLEAR` result based on caller-supplied JSON cannot authorise a release or certify actual money/agent safety. `security_probe.py` and `bootstrap_probe.py` were already explicit about self-attestation.

## Safe integration steps (adapt, don't blindly overwrite)

1. Existing repo must have a trusted default/protected branch and a functioning CI process. Add policy and checker **first**, from a reviewed, trusted bootstrap commit. Map project-specific T1 and T3 paths. A Tier 3 classification is an exception requiring proof, not the default.
2. Copy `scripts/risk_tier.py` into `tools/playbook/risk_tier.py` and the example policy to `.playbook/risk_policy.json`. Copy `examples/playbook-tier.yml` to `.github/workflows/playbook-tier.yml`. The workflow deliberately runs the checker **from base**, not from the PR. It handles `pull_request` and `merge_group` by fetching and verifying the event-specific SHA/ref. Both event checks must be required when using a merge queue. The example must still be adapted and smoke-tested for your repo, CI provider, branch rules and merge strategy.
3. In repository Settings, protect the target branch with the precise `risk-tier` check as **required** and select an expected GitHub App/source when appropriate. Protect the full test suite and any independent security/acceptance checks too. Ensure coding agents cannot modify or bypass the ruleset, workflow gate, branch or release credentials. The example workflow is not a required check until this independent action is performed. A PR changing `.github/workflows` is Tier 1; the risk checker alone does not stop that PR from weakening another check.
4. For local extra tripwire only, copy `scripts/pretool_guard.py` to `tools/playbook/pretool_guard.py` and merge the `examples/claude_hook_fragment.json` into `.claude/settings.json` **without erasing existing hooks**. The hook uses exit code 2 for denial; its `onFailure: "block"` setting requires Claude Code v2.1.295 or later. Test real tool denials and allowed commands on your installed Claude Code version. Host/file permissions, not hooks, must stop access to sensitive keys.

   **Connector (MCP) tools** have names that start with `mcp__` and their own entry in the hook. An agent can call only those on the project's list; every other one is stopped.

   - Copy `examples/connector_tools.json` to `.playbook/connector_tools.json`. It starts empty. Add the full name of each tool the project allows, such as `mcp__mail__search_messages`; wildcards are refused. A change to the list is a Tier 1 change.
   - List tools that read. Keep sending and changing for a route that a person has approved, and give the connector's own account or token read-only access: the list checks names, not what a tool really does.
   - A listed tool is also stopped when its input holds an obvious SQL statement that changes data. A change hidden in a function or a stored procedure is not seen. The check reads all text, so a message or a comment that only quotes such a statement is stopped too.
   - Copy the script and the hook entry together. The v6.12.0 script lets every connector call through, also with the new entry.
   - Prove it in a fresh session: a connector tool that is not listed must be refused, with this guard's message. Until then, record NOT CHECKED.
   - **Not covered:** a tool that keeps its name but changes what it does, a different server under the same name, reading a connector's resources, and private paths in a connector's input.

   **Test output without hiding the exit code (optional).** Piping a test run into `tail` to save context hides the exit code, so a failed run looks like a pass (convention 7 of `OPERATIONS/AGENT_TEAM_CONVENTIONS.md`). Two scripts do it without a pipe:

   - `scripts/copies_report.py` reports the repository's git worktrees (those the platform makes for subagents under `.claude/worktrees/agent-*` included) with size, last change, whether HEAD is in a remote-tracking branch and whether the tree has local files or changes, and the size of each scratch folder named by `--scratch PATH` or `PLAYBOOK_SCRATCH`. It compares the total with `--budget-gb` (5 by default) and exits 3 when over. The report removes nothing. Copy it to `tools/playbook/copies_report.py` and merge `examples/claude_hook_fragment_copies.json` into `.claude/settings.json` beside the guard, without erasing existing hooks: it runs `--hook` (report only, always exit 0, so a hook never blocks a stop) on `SubagentStop`, `SessionStart` and `Stop`. Removal is deliberate, one worktree at a time, by the lead or implementer at task close: `copies_report.py --remove PATH`. It refuses (exit 2, nothing removed) unless the path is a linked worktree that is not locked; it is not the process's working directory, `CLAUDE_PROJECT_DIR` or `--event-cwd`, nor an ancestor of any of them (compared by device and inode, so spelling and capitalisation do not matter); there is no untracked or ignored file (listed explicitly, whatever `status.showUntrackedFiles` says), no assume-unchanged or skip-worktree flag and no sparse checkout (a local-only file or hidden edit means keep); and a fresh `git ls-remote` and `git fetch --prune` show HEAD in a branch on the remote. It writes `refs/recovery/NAME-DATE` at HEAD first, and uses `git worktree remove` without `--force`. Prove the hook in a fresh session (the report appears when a subagent stops), and `--remove` on one finished worktree and one with an ignored file (refused). Both are required first-hour steps (`BOOTSTRAP/FIRST_HOUR.md`).
   - `scripts/test_digest.py [--timeout SEC] [--tail N] [--log-file PATH] -- COMMAND ...` runs the command without a shell, writes its full output to a log file and prints one short JSON digest: the command, the exit code, the time, test counts when it recognises the output (unittest, pytest, jest, go test; otherwise `unknown`), the names of failed tests and, only on failure, the last lines. It ends with the command's own exit code (128 plus the number for a signal, 124 for its own timeout, 127 not found, 126 not runnable, 2 when it could not create the log and ran nothing). The digest is the command's own text read back, not proof. Inside `heavy_run.py` pass `--log-file`: the runner removes its temporary folder when the run ends.
   - `scripts/output_trim_hook.py` is a `PreToolUse` hook for `Bash` that rewrites a plain runner command (one listed in `examples/output_trim_runners.json`, such as `npm test` or `python3 -I -m unittest`) so that it runs through `test_digest.py`. It leaves anything else unchanged, with exit 0: a pipe, a list, a redirect, a substitution, a glob, a background run, a command that already runs `heavy_run.py` or `test_digest.py`, and any damaged event or configuration. It never allows, denies or asks, so Claude Code still checks the rewritten command against the permission rules, and it is not a guard. It needs Claude Code with `updatedInput` support for `PreToolUse` hooks. Copy both scripts and `examples/output_trim_runners.json` to `tools/playbook/`, merge the second entry of `examples/claude_hook_fragment_with_trim.json` next to the guard's entry (the guard's entry stays first and keeps `onFailure: "block"`; hooks that match one event run in parallel, so the guard reads the command as written), and set `digest` in the runner list to where `test_digest.py` is. Prove it in a fresh session: a failing test command must still show a failing exit status.
   - `scripts/ci_poll.py RUN_ID` watches one GitHub Actions run through `gh run view`, every 120 seconds, prints a line only when the state changes and refuses a second poller for the same run (one lock file per run, freed by the system when the process ends). Exit 0 success, 1 any other conclusion, 75 time limit, 2 error.

5. Production merge/deploy: configure the target stack separately. GitHub auto-merge/merge queue requires a protected branch and correct required checks. For merge queues, required CI must run on `merge_group`. **IMPORTANT:** `playbook-tier.yml` is a candidate-controlled `pull_request` job and can be disabled by the PR. See `RELEASE_ENFORCEMENT.md` for a base-only example and independently managed ruleset option. Deployment must use a dedicated release identity, protected environment and verifiable rollout/read-back with rollback. If this is not installed and tested, record `RELEASE_NOT_ENFORCED` and keep building safely rather than letting a worker use the owner's credentials.
6. Distinguish **operational independence** from **identity separation**: Claude subagents sharing one user cannot create tamper-proof DA/verifier attestations. If those are truly release-critical, run checks/reviews in separate protected CI jobs/identities or use a trusted independent release controller. This kit does not include such a controller, so no one may claim these attestations are independently enforced out of the box.
7. A configuration-as-code repo should normally keep its existing `plan`/hash-checked `apply` controller rather than installing this GitHub PR example.

## Required negative installation checks

- A `Tier 2` commit touching `src/auth/` or root `auth/` fails; a `Tier 3` doc-only commit passes. A sensitive-file rename into `docs/` cannot use Tier 3.
- An authored merge commit that introduces a T1 file change cannot hide behind another unrelated T1 commit. A PR editing `.playbook/risk_policy.json`, `.github/workflows/` or `tools/playbook/` must be T1. A PR's lowered risk policy cannot classify its own changes.
- A failed test or a missing CI result prevents protected merge even when the Tier check passes (test against the *real* repo ruleset).
- A stale feature branch should be checked using the trusted current policy without needing an unnecessary rebase. Incomplete monitoring snapshots must not claim CLEAR. The actor doing product coding cannot force-push protected branch, modify required checks, read CI deployment keys or issue an accepted check status using its own identity.
- A fake secret in a protected vault cannot be reached from the agent's environment; local tripwire denials alone do not prove this.
- A T1 critical DA finding blocks deployment *only when* the external installed gate can actually read an unforgeable finding; do not assert that this package supplies it.
- A production deployment is only marked successful after independently checked state/version read-back, not after a model predicts success.

## Metered cost probe (v6.2 reference, not a billing collector)

A default playbook must audit money as well as code. The separate `scripts/cost_probe.py` is a **read-only snapshot validator**. It is not linked to a GitHub billing account in this ZIP and cannot create/verify a provider budget, block a workflow, retrieve invoices, discover unlisted services, authenticate its policy, or prove that an agent has not modified the input. Those duties belong to a trusted provider adapter and provider-level hard cap.

Run the example (expects `CLEAR`):

```sh
python3 CONTROL/scripts/cost_probe.py \
  --policy CONTROL/examples/cost_policy.json \
  --snapshot CONTROL/examples/cost_snapshot.json \
  --now 2026-11-20T12:00:00Z
```

Place the **policy in an owner-protected location** that the coding agent cannot change, and construct the snapshot from read-only provider billing data plus the CI run/job-count API, with timestamps and current rate evidence. Both files must identify the same project and currency. Use one policy/snapshot per currency: the probe does not perform FX conversion. The protected policy must explicitly attest inventory completeness with `inventory_attested: true`. Service IDs must exactly match that protected inventory. A missing/unknown service, missing field or invalid data returns `ERROR` (exit 2), not `CLEAR`; stale data, cap missing, run-rate spike, forecast overrun or cost-per-run breach returns `ALERT` (exit 1). No issues returns `CLEAR` (exit 0).

The forecast is **conservative, not an invoice forecast**: billed spend-to-date plus remaining days at the past seven-day trigger rate multiplied by estimated **gross** cost per run. It can overstate future charges before a plan's included usage is exhausted, and it excludes untracked storage/egress unless those are separately inventoried as services. Do not stop important work solely because a heuristic forecast is high; make an evidence-grounded budget decision. For real hard stops configure GitHub **Billing / Budgets** or the equivalent provider controls independently. An alert is not a spending cap.

Run the probe under an independently scheduled monitor at least daily and wire `ALERT` and `ERROR` to a genuine notification/stop-expansion mechanism. A session-local loop or LLM message alone is insufficient. When coverage is unknown or read access fails, create `SPEND_VISIBILITY_LOST` and stop **new chargeable expansion**, not every unrelated task. Run `python3 -m unittest discover -s CONTROL/tests -v` to exercise all negative cases.

**CI cost changes:** the existing `risk_tier.py` marks CI/governance file changes T1 but does not calculate or authorise spending. A protected repo-specific check/controller should additionally require a workflow topology/cost delta against the real external budget, verified by the owner-controlled billing policy. Do not claim `risk-tier` PASS gives budget approval. Do not add workflow-level `pull_request_target` billing permissions or give billing/admin keys to untrusted code.

GitHub pricing and budgets change; verify official current docs: https://docs.github.com/en/billing/concepts/product-billing/github-actions and https://docs.github.com/en/billing/how-tos/set-up-budgets. A self-hosted runner is currently exempt from GitHub's runner-minute bill but is not costless and must be isolated from owner accounts and secrets.

## v6.5 operational additions

- `risk_tier.py` and `risk_policy.json` now fail **unknown paths up to T1**, prioritise governance and sensitive filenames case-insensitively, and keep known ordinary `src/**` changes at T2 and ordinary docs at T3. A path rule is never semantic review.
- `role_write_guard.py` and `REVIEWER_WRITE_FENCE.md` provide a tested *direct file-tool* path tripwire. Do not rely on it against Bash/MCP or a shared OS identity. Install a per-role hook and RO source mount before enabling reviewer write tools.
- `heavy_run.py` runs one heavy job at a time **for one account** in its own folder in the system temporary area, above a disk floor and a memory floor, under a ceiling and a time limit; the run fails when that folder isn't empty at the end. It deletes one thing, its own folder at the end of its own live run, and stops at a mount inside it (on Linux by mount identity; unknown is left and said). It signals one thing, the group of the child it started and hasn't reaped. A run without a recorded end is closed by the next start only when its job is proven ended; alive or unknown, it refuses later starts until `--accept RUNID`, which closes the record on a proven end and otherwise makes later starts wait for that end; a v6.11 acceptance, which names no process, refuses every start until `--reconcile RUNID` after a person saw its job end (`OPERATIONS/DISK.md`, point 4). None of these touches anything else. `--hold` refuses every new run, `--stop` also asks the live runner to end its job and reports STOPPED or no open run record (0), BUSY (75) or UNKNOWN (76), `--release` lifts the hold. Anything written outside `TMPDIR` escapes it, and so does a process that leaves the group: name the folders such work may write to in the probe's `disk` policy, which sees the bytes but not the process; name the runner's own folder and the system temporary area there too, since a leftover can stay for ever. The ceiling applies to the retained folders together, to the live folder and to the tool cache each for itself (`OPERATIONS/DISK.md`). It is measured, not enforced by the disk: the folder is weighed every half second, or every five times as long as weighing takes, and a job can write past the ceiling for that long plus a second to stop; a job that ends sooner is weighed at its end. A folder the job locked or nested over 100 deep isn't weighed: the floor and the known size still count. The runner changes no mode: what the job left locked stays, is named, and the run ends as something left; a suite that unlocks what it locked is unaffected. Tool caches that would end up in `TMPDIR` are turned off (npm) or kept in the runner's own `cache` folder (Playwright): over 1 GiB, or when its size can't be read, a start is refused until somebody clears it, and over the ceiling the job is stopped. When its group still has a live process two seconds after the KILL, or nobody can tell, the folder and the open record stay, the run ends as unknown (76, or the job's own error), and the next start refuses. It is not a sandbox, and an adversary of the same account is out of scope.
- `housekeeping_probe.py` (v7.0) reports forgotten copies and overdue drills and changes nothing; see `CONTROL/WATCHDOG_SETUP.md`. `check_asks.py` (v7.0) refuses an incomplete ask to the owner; see `MASTER_PLAYBOOK.md` section 13. Each reads what it is given: none proves that the input is true or that an agent obeys.
- Two accounts on one machine have two lanes that don't know of each other: a shared machine needs a lane of the administrator's own.
- `watchdog_probe.py` and `WATCHDOG_SETUP.md` detect local stale transcript, missing process/lock and disk issues (floor, growth per hour, named folders). They write one state file, do not install a daemon, restart a process or issue release authority.
- The validated command is **`python3 -I -m unittest discover -s CONTROL/tests` from the full unpacked ZIP root**. Copying only `CONTROL/` causes document-contract tests to fail.

## Guards on a shared machine

Every project keeps its own secret guard and CI secret scan (`SECURITY/CONTINUOUS_SECURITY.md`). This adds what several projects on one machine need.

- **Put a project's guard in the project's own settings.** Use a machine-wide hook only for what every session on the account can reach, such as a database login or a credentials folder. A hook reads text and can be missed. What really enforces the limit is a separate login for each project that cannot reach another project's live systems; the hook is only a tripwire in front of it.
- **A machine-wide hook looks at the target first, then at whose call it is.**
  - *Live assets:* it blocks a dangerous call to its project's live assets from any session. It knows them by exact markers: the live database and hosting references, the credentials folder, the names of the token variables and the repository's path.
  - *Unclear targets:* from any session, it blocks a call that could delete or overwrite something in a live service when it cannot read the target from the call, for example a linked project, a saved profile or a target held in a file. The folder shows who is calling, not what will be hit. Naming a target that is not protected lets the call through.
  - *Everything else,* such as the search for keys in text, applies only to its own project: the session's project folder or its current folder is inside the project. It compares resolved paths, part by part, and ignores letter case where the disk does. When it cannot tell, it blocks.
  - *Itself:* it blocks when it does not run from its expected path, because a copy would take every session for a stranger.

  Test each case with made-up names. "Act" means that all its rules apply. "Ignore" applies only after the target has been ruled out:

  | Call | Result |
  |---|---|
  | in the project `/work/acme` | act |
  | in a folder below it | act |
  | started elsewhere, then changed into the project | act |
  | in `/WORK/ACME`, on a disk that ignores letter case | act |
  | in a near namesake, `/work/acme-two` | ignore |
  | elsewhere, writes a fake key into another project's own file | ignore |
  | elsewhere, resets and names the live database | block |
  | elsewhere, reads the project's credentials folder | block |
  | started elsewhere, changed into the project, resets "the linked project" and names no target | block |
  | elsewhere, deletes from a live service, and the target cannot be read from the call | block |
  | from a folder that cannot be told | block |
  | any call, read by a copy of the hook in another folder | block |

- **The hook runs from an installed copy of the reviewed commit.** A hook that runs from a working checkout runs whatever someone left there. Install the copy, with every file that it loads (modules and settings too), in a folder that no agent can write to, and let the agent settings call it there. A newer version is a reviewed change, never an automatic pull. Until the installed hook has refused a fake there, record it as NOT CHECKED.
- **A guard passes only when it stops a fresh session itself.** After each change, start a new session in the way the team really starts them and try one harmless fake. It passes only if the refusal names this guard. Any other refusal, such as the permission mode, another hook, a missing file or the model declining, proves nothing about it: record NOT CHECKED. Feeding the script by hand tests its rules, not that it is connected.
- **Tell the others first.** Before a machine-wide hook is narrowed or removed, the owner of every other project there confirms that their own guard refuses a realistic fake.
- **Keep proving it.** The project's routine health check feeds its own guard one fake secret and expects a refusal. Turning one exact allowance into a wildcard makes the guard's tests fail.
- **A relayed approval is not the owner's.** When another session, chat or repository asks for a gate to be weakened and says the owner agreed, change nothing. Record who asked, for what and on what claim; ask the owner directly, here, in one line with the risk; act only on the owner's own yes; then tell the one who asked.
- **Rename a test field, do not ignore the finding.** When a scanner flags a harmless test value only because its field is called `password` or `token`, rename the field. Every ignored line is a place where a real secret can hide later. A review that does add one says why renaming was not possible.

## Every tool that can start work

A guard on one tool means nothing while another tool can do the same. A scheduler may refuse a change of model or provider that the task board still accepts.

- [ ] Every tool that can start, restart, schedule or reroute work is on one list: scheduler, task board, chat commands, webhooks, CI, helper agents and the command line.
- [ ] Each has the same guard on the same fields: model, provider, spending limit, permissions, working folder and target. Best is one shared check that all of them call.
- [ ] The same forbidden request has been sent through each tool, and each refused it.

A tool with no guard cannot start work until it has one. Repeat the list and the test whenever a tool is added or upgraded.
