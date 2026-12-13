# Using GitHub

**Candidate for Coding v6.13.0-rc.1: not released, not certified, no grant of authority.** This page proposes a new "Using GitHub" section for the Coding playbook. The Coding playbook in [playbooks/coding](../../playbooks/coding/START_HERE.md) is unchanged. Facts about GitHub are dated and sourced (see [Sources](#sources)); recheck them before you rely on a price or a limit, because both change often.

Most teams keep their code on GitHub, so most adopters will meet two costs there: **Actions minutes** and **agent sessions**. Our own lesson: we used to burn far too many Actions minutes on runs nobody needed, such as every push to a draft, duplicate runs for the same commit, and a full suite where a quick check would do. The rules below stop that. Projects that do not use GitHub can skip this page.

## 1. An Actions budget

Set the budget before the first unattended run. It belongs in the spending envelope of PLAYBOOK.md section 10.

1. **A costed estimate before CI is switched on**, written down: billed minutes per run x runs per day x 30 x the per-minute rate of each runner type = cost per month. Count every job of a run, not the wall-clock time, and remember that billing rounds each job up to a whole minute: the floor is runs x jobs x 1 minute, times the higher rate of macOS or Windows runners. A one-job uptime probe that runs 200 times a week for a few seconds each bills at least 200 minutes. Write the trigger and expected runs per week next to each workflow, and redo the estimate whenever a workflow is added or its triggers change. One adopter had not costed CI and found the bill weeks into a month, after hundreds of runs that each billed hundreds of runner-minutes (see [Field lessons](#6-field-lessons-from-adopters)).
2. **One Actions budget per account that pays**, with "stop usage when the budget limit is reached" turned on. Budgets can stop metered products such as Actions at the threshold and alert at 75%, 90% and 100% of it. A budget counts only usage from the day it was created, so the first cycle can still go over. [S1]
3. **One owner** who receives those alerts and decides on any increase. Raising the budget is a spend decision reserved for that owner; an agent never raises it.
4. **A weekly look at usage.** The Metered usage page groups Actions by SKU and time frame, and "Get usage report" emails a full report. Organisations on GitHub Enterprise Cloud also have Actions usage metrics by workflow, job and repository. [S2] [S3] Find the top three workflows by minutes and apply the rules below to them first.
5. **A spend signal that does not depend on the bill.** An agent's token often cannot read the organisation's bill, and a budget nobody can see warns nobody. Every week, count runs, jobs and summed minutes per workflow from the runs API and compare with the previous week; a jump is the alarm. If neither the bill nor the tally can be read, record "spend visibility lost", never zero spend. For example, runs per workflow in one week:

   ```sh
   gh api --paginate "repos/OWNER/REPO/actions/runs?created=>=2026-11-30" --jq '.workflow_runs[].name' | sort | uniq -c | sort -rn
   ```

6. **Know the price model you are on, as of 7 December 2026.** GitHub cut hosted-runner prices by up to 39% on 1 January 2026. The $0.002-per-minute platform charge for self-hosted runners, announced for 1 March 2026, was postponed on 15 December 2025, and GitHub has named no new date. Standard GitHub-hosted and self-hosted runners stay free on public repositories. [S4]

Record it in one line per repository: `repository, estimated minutes and cost per month, budget in USD per month, owner, alert recipients, date checked`.

## 2. Ten rules that stop waste

Each rule comes with a snippet you can paste. The snippets are fragments of one workflow; every job sets `timeout-minutes`, and every third-party action is pinned to a full commit SHA with its tag in a comment, as this repository's own `validate` workflow does. Pins were current on 7 December 2026; update them with your own dependency tooling.

### Rule 1. One run per pull request: cancel the run that a new push makes stale; never cancel a running deploy

A new push makes the run for the old commit worthless. Cancel it, per pull request. Every other run (the merge queue, `main`, deploys) gets a group of its own here, keyed on `github.run_id`, so it is never cancelled or replaced by this rule. [S5] [S20]

**The trap: never key `push` runs on the branch ref.** In a group such as `${{ github.workflow }}-${{ github.ref }}`, a newer push cancels the *queued* run even with `cancel-in-progress: false`, so a merged commit, or a production deploy, can end up with no finished run. Key `push` runs on `github.run_id` and cancel only on `pull_request` events, as the snippet does. One adopter hit exactly this.

**Watchdogs must know superseded from failed.** A pull request run cancelled because a newer push superseded it is not a failure. A watchdog that reads only the latest run's conclusion will report it as not green; teach it to look at the newest run for the head commit and to ignore runs cancelled by a newer push.

Deploys need their own decision, because a concurrency group holds one running and, by default, one pending run: a newer pending run replaces an older pending one, even with `cancel-in-progress: false`. That protects a running deploy but can drop a waiting release. If only the latest release matters, the default is right. If every release must run in order, use `queue: max` (up to 100 pending; it cannot be combined with `cancel-in-progress: true`). Never cancel a production deploy that is running: stopping it half-way is worse than paying for it. [S20] Expect a modest saving: one adopter that had concurrency on only a few workflows measured about 10% fewer runs after adding cancelling and skipping documents-only runs together. The bigger levers were how many pull requests and runs each agent creates, and post-merge runs (rule 3).

```yaml
concurrency:
  group: ${{ github.workflow }}-${{ github.event.pull_request.number || github.run_id }}
  cancel-in-progress: ${{ github.event_name == 'pull_request' }}
jobs:
  deploy-production:
    if: github.event_name == 'push' && github.ref == 'refs/heads/main'
    runs-on: ubuntu-24.04
    timeout-minutes: 20
    concurrency:
      group: production-deploy
      queue: max
    steps:
      - uses: actions/checkout@3d3c42e5aac5ba805825da76410c181273ba90b1 # v7.0.1
        with:
          persist-credentials: false
      - run: make deploy
```

### Rule 2. Scope heavy jobs to the paths they test; fail closed; never skip a required check

A change that touches only documentation should not start the browser lane. But a workflow skipped by a path filter (`paths`, `paths-ignore`) leaves its required checks "Pending", which blocks the pull request, so use workflow path filters only on workflows whose checks are not required. [S5] For required checks, keep the workflow running and scope the heavy jobs inside it: a small job lists the changed paths, each heavy job runs only when its paths changed, and one final gate job, which always runs, is the required check.

The comparison must fail closed. The diff runs on its own and must succeed before anything is matched. It lists both sides of every rename (`--no-renames` reports a move as a deletion plus an addition, so a file moved out of a watched folder still counts) and writes raw, unquoted names (`-z` with `core.quotepath=false`), so a non-ASCII or unusual path is matched as it is; a matcher error stops the job rather than reading as "no match"; an event without a known base (a `push`, a manual run) runs everything. A failed `changes` job would make its dependent jobs skip, and a job skipped by its `if` condition reports success [S5], so the gate checks every result itself: it passes only when `changes` succeeded and each heavy job either succeeded or was skipped because its paths did not change. A repository that holds only documents or records needs the same care: at one adopter, agents opened a pull request for every record and a cheap lint ran hundreds of times a week on both triggers. Scope only where a job truly cannot be affected: shared files such as lockfiles and CI configuration start everything. Risk judged from the changed paths may set review depth; it never removes tests the change could break.

```yaml
jobs:
  changes:
    runs-on: ubuntu-24.04
    timeout-minutes: 5
    outputs:
      web: ${{ steps.diff.outputs.web }}
    steps:
      - uses: actions/checkout@3d3c42e5aac5ba805825da76410c181273ba90b1 # v7.0.1
        with:
          fetch-depth: 0
          persist-credentials: false
      - id: diff
        env:
          EVENT: ${{ github.event_name }}
          PR_BASE: ${{ github.event.pull_request.base.sha }}
          QUEUE_BASE: ${{ github.event.merge_group.base_sha }}
        run: |
          set -euo pipefail
          case "$EVENT" in
            pull_request) BASE="$PR_BASE" ;;
            merge_group) BASE="$QUEUE_BASE" ;;
            *) echo "web=true" >> "$GITHUB_OUTPUT"; exit 0 ;;
          esac
          test -n "$BASE"
          git -c core.quotepath=false diff --no-renames --name-only -z "$BASE" HEAD > "$RUNNER_TEMP/changed.z"
          tr '\0' '\n' < "$RUNNER_TEMP/changed.z" > "$RUNNER_TEMP/changed.txt"
          rc=0
          grep -qE '^(apps/web/|packages/ui/|package-lock\.json|\.github/)' "$RUNNER_TEMP/changed.txt" || rc=$?
          case "$rc" in
            0) echo "web=true" >> "$GITHUB_OUTPUT" ;;
            1) echo "web=false" >> "$GITHUB_OUTPUT" ;;
            *) exit 1 ;;
          esac
  web-e2e:
    needs: changes
    if: needs.changes.outputs.web == 'true'
    runs-on: ubuntu-24.04
    timeout-minutes: 30
    steps:
      - uses: actions/checkout@3d3c42e5aac5ba805825da76410c181273ba90b1 # v7.0.1
        with:
          persist-credentials: false
      - run: make web-e2e
  gate:
    needs: [changes, web-e2e]
    if: always()
    runs-on: ubuntu-24.04
    timeout-minutes: 2
    steps:
      - env:
          CHANGES: ${{ needs.changes.result }}
          WEB: ${{ needs.changes.outputs.web }}
          E2E: ${{ needs.web-e2e.result }}
        run: |
          test "$CHANGES" = success
          if [ "$WEB" = true ]; then test "$E2E" = success; else test "$WEB" = false && test "$E2E" = skipped; fi
```

### Rule 3. No second full run on `main` after a merge

A commit that passed its pull request checks, or better the merge queue, does not need the full suite again on `main`. At one adopter nearly a third of all runs were push-to-`main` runs repeating checks a pull request had just passed. Run the full suite on `pull_request` and `merge_group`, and give `push` to `main` only a light smoke check. Run `push` only on the protected integration and production branches, never on every branch as well as `pull_request`: that tests the same commit twice. Deploy workflows run on merge, not on every pull request update, unless the preview they build is actually used for review.

```yaml
on:
  pull_request:
  merge_group:
  push:
    branches: [main]
jobs:
  smoke:
    if: github.event_name == 'push'
    runs-on: ubuntu-24.04
    timeout-minutes: 5
    steps:
      - uses: actions/checkout@3d3c42e5aac5ba805825da76410c181273ba90b1 # v7.0.1
        with:
          persist-credentials: false
      - run: make smoke
  full:
    if: github.event_name != 'push'
    runs-on: ubuntu-24.04
    timeout-minutes: 30
    steps:
      - uses: actions/checkout@3d3c42e5aac5ba805825da76410c181273ba90b1 # v7.0.1
        with:
          persist-credentials: false
      - run: make test-all
```

### Rule 4. Drafts get the quick check; the full suite starts when the pull request is ready

Agents push often while a pull request is a draft. By default `pull_request` fires on `opened`, `synchronize` and `reopened`; add `ready_for_review` so marking a draft ready starts the full suite, and skip the heavy job while it is a draft. [S6] A draft cannot be merged, so nothing escapes.

```yaml
on:
  pull_request:
    types: [opened, synchronize, reopened, ready_for_review]
jobs:
  quick:
    runs-on: ubuntu-24.04
    timeout-minutes: 10
    steps:
      - uses: actions/checkout@3d3c42e5aac5ba805825da76410c181273ba90b1 # v7.0.1
        with:
          persist-credentials: false
      - run: make lint unit
  full:
    if: github.event.pull_request.draft == false
    needs: quick
    runs-on: ubuntu-24.04
    timeout-minutes: 30
    steps:
      - uses: actions/checkout@3d3c42e5aac5ba805825da76410c181273ba90b1 # v7.0.1
        with:
          persist-credentials: false
      - run: make test-all
```

### Rule 5. Use a merge queue instead of "require branches to be up to date"; the heaviest lane runs once, in the queue

The up-to-date rule wastes whole runs: when another pull request merges while a run is in flight, the green run is stale and must be repeated. One adopter lost hours of its only runner this way more than once. A merge queue gives the same protection without asking authors to update their branches: it tests each pull request against the latest base and the pull requests ahead of it, so turn off the up-to-date rule when you turn on "Require merge queue". [S7] It also tests the exact commit that will land, so the browser lane or long integration suite need not run on every pull request push. Without a merge queue, update the branch before CI starts and merge nothing else into the base while that required run is in flight. Workflows that report required checks must trigger on `merge_group`, or the queue never sees the check. [S7] The heavy job is skipped on the pull request and runs in the queue under the same check name.

```yaml
on:
  pull_request:
  merge_group:
jobs:
  browser-suite:
    if: github.event_name == 'merge_group'
    runs-on: ubuntu-24.04
    timeout-minutes: 30
    steps:
      - uses: actions/checkout@3d3c42e5aac5ba805825da76410c181273ba90b1 # v7.0.1
        with:
          persist-credentials: false
      - run: make browser-tests
```

### Rule 6. Install dependencies once per lockfile: cache them

The setup actions for npm, Yarn, pnpm, pip, pipenv and Poetry create and restore the dependency cache for you. A repository holds 10 GB of cache by default; entries unused for 7 days are removed, and a run can restore only caches of its own branch, the default branch or, for a pull request, the base branch. [S8] Key the cache on the lockfile, never on the date or run number.

```yaml
steps:
  - uses: actions/setup-python@6d4fd22b20465ccc0f7354476588e8df7c9ca0e0 # v7.1.0
    with:
      python-version: "3.13"
      cache: pip
      cache-dependency-path: requirements.lock
  - uses: actions/cache@55cc8345863c7cc4c66a329aec7e433d2d1c52a9 # v6.1.0
    with:
      path: ~/.cache/ms-playwright
      key: playwright-${{ runner.os }}-${{ hashFiles('package-lock.json') }}
```

### Rule 7. Trim the matrix

Every matrix cell is a full job; a matrix can make up to 256 of them per run. Test the versions you ship, add the expensive cell (macOS or Windows, which cost more per minute than Linux) with `include` rather than crossing every axis, and keep `fail-fast` on (its default) so the first failure stops the rest. [S5]

```yaml
strategy:
  fail-fast: true
  matrix:
    os: [ubuntu-24.04]
    python: ["3.12", "3.13"]
    include:
      - os: macos-15
        python: "3.13"
```

### Rule 8. Every job has a timeout

Without `timeout-minutes`, a hung job runs for the default 360 minutes. Set it a little above the longest honest run, on every job and on long steps. [S5]

```yaml
jobs:
  test:
    runs-on: ubuntu-24.04
    timeout-minutes: 15
    steps:
      - uses: actions/checkout@3d3c42e5aac5ba805825da76410c181273ba90b1 # v7.0.1
        with:
          persist-credentials: false
      - name: Integration tests
        timeout-minutes: 10
        run: make integration
```

### Rule 9. No polling loops inside workflows

A step that sleeps in a loop waiting for a deployment, another run or a status pays for every minute it waits. Trigger on the event instead: `workflow_run` starts a job when another workflow completes, and `needs` orders jobs inside one run. Outside Actions, watch a run with one poller at a fixed interval of about two minutes (see the follow-ups in this candidate's [README](README.md)). Scheduled workflows run at most every 5 minutes; use the longest interval that still serves the purpose, and cost each schedule by its job count, at least one billed minute per job, not by its duration. [S6] Agents waiting for CI wait outside Actions: locally a wait is free, inside a job every waiting minute is billed. A `workflow_run` job runs with the base repository's privileges, so it must never check out and run code from a pull request.

```yaml
on:
  workflow_run:
    workflows: [validate]
    types: [completed]
jobs:
  after-validate:
    if: github.event.workflow_run.conclusion == 'success'
    runs-on: ubuntu-24.04
    timeout-minutes: 5
    permissions:
      contents: read
    steps:
      - run: echo "validate passed for ${{ github.event.workflow_run.head_sha }}"
```

### Rule 10. Agents in Actions start only on a deliberate request, from someone who can write, one at a time, with a cap

An agent workflow that wakes on every comment or every push is the fastest way to burn both minutes and model usage. Start it only on an explicit mention on a pull request, allow one session per pull request, cap its turns, and give each job only the permissions its operation needs. A comment's `author_association` records a relationship, not current permission on this repository, so a first job asks the API for the commenter's permission and the agent job runs only if it is write or admin; if that lookup fails, the agent does not start. [S21] An agent never re-runs CI by itself more than twice without a new hypothesis; each rerun is a full run. The Claude Code GitHub Action also checks write access itself and recommends an `if` on the mention so runners do not start for other comments, `--max-turns`, a workflow timeout and concurrency controls. [S9]

```yaml
on:
  issue_comment:
    types: [created]
permissions: {}
concurrency:
  group: agent-${{ github.event.issue.number }}
  cancel-in-progress: false
jobs:
  authorise:
    if: github.event.issue.pull_request && contains(github.event.comment.body, '@claude')
    runs-on: ubuntu-24.04
    timeout-minutes: 2
    permissions:
      contents: read
    outputs:
      allowed: ${{ steps.check.outputs.allowed }}
    steps:
      - id: check
        env:
          GH_TOKEN: ${{ github.token }}
          REPO: ${{ github.repository }}
          ACTOR: ${{ github.event.comment.user.login }}
        run: |
          set -euo pipefail
          level="$(gh api "repos/$REPO/collaborators/$ACTOR/permission" --jq .permission)"
          case "$level" in
            admin|write) echo "allowed=true" >> "$GITHUB_OUTPUT" ;;
            *) echo "allowed=false" >> "$GITHUB_OUTPUT" ;;
          esac
  agent:
    needs: authorise
    if: needs.authorise.outputs.allowed == 'true'
    runs-on: ubuntu-24.04
    timeout-minutes: 30
    permissions:
      contents: write
      pull-requests: write
      id-token: write
    steps:
      - uses: actions/checkout@3d3c42e5aac5ba805825da76410c181273ba90b1 # v7.0.1
        with:
          fetch-depth: 1
          persist-credentials: false
      - uses: anthropics/claude-code-action@d305b0f28abc435c6c13fb5a49abec683fbfc74f # v1
        with:
          claude_code_oauth_token: ${{ secrets.CLAUDE_CODE_OAUTH_TOKEN }}
          claude_args: "--max-turns 10"
```

### Self-hosted runners: cheaper minutes, more risk

A self-hosted runner avoids per-minute charges for GitHub-hosted runners, but not electricity, hardware, administration or security work (PLAYBOOK.md section 10). GitHub's guidance: self-hosted runners "should almost never be used for public repositories", because anyone who can fork and open a pull request can run code on them and compromise them persistently. If you use them on private repositories, prefer ephemeral just-in-time runners that run one job and are removed, keep them in separate runner groups, give them no standing credentials, and do not use `pull_request_target` to run untrusted code with secrets. [S10] A shared machine also needs the heavy-job queue of this candidate (`heavy_run.py`), or CI jobs and local agents will fill its disk together. One adopter moved all jobs to one self-hosted runner in a virtual machine on a spare computer: hosted minutes fell to near zero and the cost moved to queue time, which the owner accepted. Choose that only when the volume justifies it, and watch the runner's downtime.

**Reboot checklist for a self-hosted runner**, run after every restart of the host:

1. Start the virtual machine (it may not start by itself) and the runner service in it.
2. Check that the runner shows as Idle in the repository or organisation runner settings.
3. Check free disk space on the host and in the VM, and clear the runner's work folder if a job was cut off.
4. Clear runs that queued while the runner was offline: they can block new runs for the same branch, and a plain cancel may not clear them; the REST endpoint `POST /repos/{owner}/{repo}/actions/runs/{run_id}/force-cancel` does. [S19]
5. Push one trivial change, or re-run one cheap workflow, and see it finish before agents resume.

## 3. GitHub-hosted agents or local agents

### What GitHub offers, as of 7 December 2026

- **Agent HQ** (announced 28 October 2025): GitHub's name for running several vendors' coding agents in one place, with "mission control" across github.com, VS Code, mobile and the CLI, and admin controls for which agents are allowed. [S11]
- **Copilot cloud agent** (formerly "coding agent"): takes an issue or a request and works on one branch, opening one pull request per task. It runs in a cloud sandbox or on a GitHub Actions runner; a session on Actions stops after 59 minutes. Cloud sandboxes do not support self-hosted runners or Actions setup steps. [S12]
- **Claude and Codex on GitHub**: public preview since 4 February 2026 for Copilot Pro+ and Enterprise, widened to Business and Pro on 26 February 2026. Enabling one installs a GitHub App for that vendor; you assign work from issues or pull requests, or from the repository's **Agents** tab. They are "subject to the same security protections, mitigations, and limitations as Copilot". [S13] [S14]
- **Billing**: Copilot moved to usage-based billing on 1 June 2026: every plan bills by AI credits consumed (1 credit = USD 0.01), with a monthly allotment and an optional budget for more. At the February launch, each Claude or Codex session cost one premium request. Agent sessions consume **both Actions minutes and AI credits**. [S13] [S14] [S15]
- **Built-in protections** of the cloud agent: only users with write access can start it; it pushes to a single branch (a new `copilot/` branch unless it works on an existing pull request) and is bound by branch protections and required checks; by default, workflows on its pull requests wait until someone with write access approves them, though administrators can let them run automatically; the person who asked for the pull request cannot approve it; and where a repository already requires an approval, an agent pull request opened under its own app identity needs one more, a default in rulesets that administrators can turn off (it always applies under branch protection rules). Adopters must check both settings rather than assume them. Its firewall is on by default, but covers only processes the agent starts through its shell tool (plus the built-in Playwright server in sandboxes), not Copilot setup steps or other MCP servers, and GitHub says it "should not be considered a comprehensive security solution". [S16] [S17]
- **Instructions**: the cloud agent reads `.github/copilot-instructions.md`, path-specific `.github/instructions/*.instructions.md` files (with an `applyTo` glob), and `AGENTS.md` files anywhere in the repository, where the nearest one wins; a single root `CLAUDE.md` or `GEMINI.md` can stand in for `AGENTS.md`. [S18] The Claude Code GitHub Action, a separate route that runs Claude in your own workflow, reads the root `CLAUDE.md` and can authenticate with a Claude subscription token or an API key. [S9]

### Judged by this playbook's controls

| Control (Coding playbook) | GitHub-hosted agent | Local agent |
|---|---|---|
| Review by someone other than the author (CORE_RULES 3, 5) | Partly enforced: the requester cannot approve, and agent pull requests need one more approval unless an administrator turned that ruleset default off; check it. You still need a ruleset requiring at least one approval, and the approver must not be the person who briefed the agent. | Enforced only by your branch rules and your reviewer roster; nothing on the machine stops self-review. |
| Protected branches | The agent pushes to one branch and is bound by rulesets. Do not give the agent's app a ruleset bypass. | Same server-side rules apply; local hooks are not a boundary (PLAYBOOK 12). |
| No secrets in agent sandboxes (CORE_RULES 11) | Anything you add to the agent's environment is readable by the agent, and setup steps run outside the firewall. Keep only test fixtures there. A workflow-based agent (Rule 10) needs its own auth token as a repository secret: that is one secret in the runner, so scope it to that one workflow and never pair it with deploy keys. | Keep the coding identity free of production and signing secrets, as the playbook already requires. |
| Subscription over API (PLAYBOOK 9) | Copilot, Claude and Codex agents bill through the Copilot plan's AI credits, so they fit a subscription-first rule. The Claude Code Action can use a subscription token, but Anthropic advises an API key for a secret shared across an organisation, because the token belongs to one person's subscription. Check each vendor's terms for automated use. | Subscription login is the default; the API is the fallback. |
| Cost per successful task | (Actions minutes x rate + AI credits) / pull requests merged without rework. Sessions that end in a closed pull request still count in the numerator. | Subscription share + machine cost / the same denominator. Heavy suites run free of Actions minutes but queue on the machine. |

**When to use which.** GitHub-hosted agents are suitable with controls for small, well-specified T3 and T2 tasks that need no secrets, no private network and no hardware, that finish within one session, and where trying two vendors on one issue is worth the credits. Keep T1 work (security, money, customer data, infrastructure, CI and governance), anything needing credentials or devices, work longer than one session, and anything needing the playbook's standing Devil's Advocate and durable state on local agents with the full gates. A hosted agent also needs a hard `timeout-minutes` (a hung agent bills until it), a rule that it never waits on another run, a deny test proving it cannot read repository secrets, and a stall signal as good as the one you use locally before it runs unattended. Decide on measured cost per successful task, not on list price: record both for a month before moving a class of work.

## 4. Optional: the Foreman model on GitHub

Foreman is a proposed design, not part of any release: an agent that acts as head of engineering, takes a mission and an envelope, briefs and assigns specialist agents, has their work reviewed by a different vendor, and decides within limits. It never approves its own work, and new spend, customer-affecting releases, security exceptions, new access and out-of-mission work stay with the owner. If you try it on GitHub, the parts map like this:

| Foreman part | On GitHub |
|---|---|
| Mission and envelope | Root `AGENTS.md` and `.github/copilot-instructions.md`; the Actions budget above; the AI-credit budget for the agents. |
| One task, one record | One issue per task, assigned to an agent from the issue or the Agents tab; the pull request links back to it. |
| Specialists (back end, front end, mobile, firmware) | Path-specific `.github/instructions/*.instructions.md` with `applyTo`, and nested `AGENTS.md` per component. |
| Cross-vendor review | Assign the change to one vendor's agent and the review to another's; the reviewer comments, it does not approve. |
| Never approves its own work | Foreman's identity briefs the agent, so GitHub already blocks it from approving that pull request; keep the extra approval for agent pull requests turned on. |
| Owner-reserved decisions | `CODEOWNERS` for `.github/workflows/`, rulesets and instruction files, owned by the human; no bypass for any agent identity; budgets changed only by the billing owner. |
| Autonomy ladder | Start with agents opening drafts only; widen to merge through the merge queue for T3 when the measured record supports it; T1 never. |
| Heartbeat and audit | Agent sessions in the Agents tab, pull request timelines and the audit log entries of each vendor's app. |

## 5. Adopter checklist

- [ ] Costed CI estimate written down before CI is switched on, at least one billed minute per job.
- [ ] Weekly runs tally per workflow from the API, compared with the week before; "spend visibility lost" recorded if nothing can be read.
- [ ] Actions budget set with "stop usage", owner named, alerts going to a person who reads them.
- [ ] Weekly usage look booked; top three workflows by minutes known.
- [ ] Every workflow: `concurrency` with cancel on pull requests only and `push` runs keyed on `github.run_id`; watchdogs treat runs cancelled as superseded as not failed; `timeout-minutes` on every job, `permissions` read-only by default.
- [ ] `push` limited to protected integration and production branches; deploys on merge only; production deploys never cancelled; path filters only on workflows whose checks are not required.
- [ ] Heavy lanes only on ready pull requests or in the merge queue (`merge_group` trigger added); merge queue instead of "require branches to be up to date".
- [ ] No full rerun on `main` after a merge; heavy jobs scoped to their paths inside required workflows.
- [ ] Dependency caches keyed on lockfiles; matrix trimmed to the versions you ship.
- [ ] No sleep loops in any workflow; one external poller per run.
- [ ] Third-party actions pinned to full commit SHAs.
- [ ] No self-hosted runners on public repositories; private ones ephemeral, grouped, without standing credentials; reboot checklist written and tried once.
- [ ] Branch ruleset on `main`: at least one approval, required checks, no bypass for agent identities.
- [ ] If you use GitHub-hosted agents: only the repositories you chose; the agent's environment holds no real secrets; workflow approval for agent pull requests left on; AI-credit budget set.
- [ ] `AGENTS.md` (and, if you use them, `.github/copilot-instructions.md` and path instructions) say the same thing as your playbook rules, with no conflicting copies.
- [ ] Cost per successful task recorded for each route for at least a month before moving work between them.

## 6. Field lessons from adopters

Answers from adopters, generalised and with rough figures only. Each one names the rule above it changed.

### Adopter A: a private monorepo with a long browser lane

**What it cost.** CI had not been costed. Hundreds of runs in a few weeks, each billing hundreds of runner-minutes across dozens of jobs; the owner found it on the billing page weeks into the month.

**Where the minutes went, biggest first.**

- Every push ran the full suite (unit tests, the browser lane, a production build), so a small fix cost as much as a large change. Rules 2 and 4.
- Every merge ran CI on `main` again: nearly a third of runs repeated checks a pull request had just passed. Rule 3.
- Green runs went stale under the "up to date" rule when another pull request merged mid-run, forcing a second full run. Rule 5.
- Reruns and extra pushes during repair loops, each a full run. Rules 1 and 10.
- Several parallel watch loops used up the hourly API limit: polling cost quota rather than minutes, and slowed everything. Rule 9.

**What fixed it.** One self-hosted runner in a virtual machine (hosted minutes to near zero, cost moved to queue time); CI on pull requests only, with a light check on `main`; `concurrency` with cancel per pull request; a full local gate through a single in-order queue before any push, so CI confirms rather than finds failures; the branch brought up to date before CI with `main` held still while a required run is in flight; force-cancelling runs queued for an offline runner; one poller per run, about every two minutes. Section 1, rules 1, 3, 5 and 9, and the reboot checklist.

**On GitHub-hosted agents** (not used yet). The concerns, in order: every minute of a long agent loop is metered; local guards (a secrets block, per-role path rules) and their self-tests would have to be proved again in a hosted sandbox; a long full gate run in parallel by several agents bills for each run. The possible gain: a hosted agent that can commit only to its own branch is closer to a separate identity than a local agent sharing the owner's login. A first trial would be narrow and read-only, such as an independent reviewer on a frozen commit, under a hard spend cap. Section 3.

### Adopter B: one product split over several repositories, run by a team of agents

**What it cost.** Well over a thousand runs and several thousand runner-minutes in one week. The figures are summed run time from the runs API, not billed minutes, which round up per job and are higher. The agents' token could not read the organisation's bill, so this tally was the only spend signal; a monthly cap existed, but nobody could see the bill, so nothing warned them. Section 1, items 1 and 5.

**Where the minutes went.**

- Post-merge runs on the integration and production branches, where `push` was already limited. Rule 3.
- Per-pull-request run volume: agents open many small pull requests, and each one runs the full set. Rules 2 and 4.
- Almost no cancelling: only a few workflows declared `concurrency`. Rule 1.
- A documents-only repository ran a cheap lint hundreds of times a week, because agents open a pull request per record. Rule 2.
- Preview and staging deploys ran on every pull request update, not only on merge. Rule 3.
- A small scheduled probe looked cheap in summed time but bills at least one minute per job. Section 1 and rule 9.
- Agents waited on CI by polling from the local machine: free in minutes, costly in API calls; inside Actions every waiting minute would bill. Rule 9.

**What they measured after the change.** Cancelling superseded pull request runs plus skipping documents-only runs saved about 10% of runs; only a small share of pull request runs had actually been overtaken by a newer push. A first estimate of a third of minutes as duplicates was wrong, because the push runs it counted were post-merge runs, not feature-branch duplicates. The lesson: measure before claiming a saving, and look first at runs per pull request and post-merge runs. Two side lessons: keying `push` runs on the branch ref let a newer push cancel a queued post-merge run, and a watchdog that read only the latest conclusion reported superseded runs as failures. Rule 1.

**What they are applying:** the concurrency group of rule 1 on every pull request workflow, `push` runs keyed on the run, never on production deploys; deploys on merge unless a preview is used for review; an always-run gate job for documents-only changes instead of a path filter on a required check.

**On GitHub-hosted agents** (not used yet; would consider them for small, self-contained changes). The concerns, in order: production and signing credentials must never reach a coding worker, and an agent in Actions sits next to repository secrets unless the job is secret-free and a deny test proves it; agents spend much of their time waiting, which is free locally and billed in Actions, and a hung agent bills until the timeout; gates needing local state (database containers, signing material) would still run elsewhere; and unattended use needs a stall signal as good as the local one. Section 3.

### Further adopters

**TODO: answers from further adopters will be added here in the same form:** what it cost, where the minutes went, what fixed it, and the rule it changes.

## Sources

Accessed 7 December 2026. Dates are the publication date where the page shows one.

- [S1] GitHub Docs, "Budgets and alerts": https://docs.github.com/en/billing/concepts/budgets-and-alerts
- [S2] GitHub Docs, "Viewing your usage of metered products and licenses": https://docs.github.com/en/billing/how-tos/products/view-productlicense-use
- [S3] GitHub changelog, "Actions Usage Metrics is generally available", 25 July 2024: https://github.blog/changelog/2024-07-25-actions-usage-metrics-is-generally-available
- [S4] GitHub, "Pricing changes for GitHub Actions" (updated 15 December 2025): https://github.com/resources/insights/2026-pricing-changes-for-github-actions; changelog "Update to GitHub Actions pricing", 16 December 2025: https://github.blog/changelog/2025-12-16-coming-soon-simpler-pricing-and-a-better-experience-for-github-actions/
- [S5] GitHub Docs, "Workflow syntax for GitHub Actions" (concurrency, paths, timeout-minutes default 360, matrix limit 256, fail-fast): https://docs.github.com/en/actions/reference/workflows-and-actions/workflow-syntax
- [S6] GitHub Docs, "Events that trigger workflows" (pull_request activity types, workflow_run, schedule): https://docs.github.com/en/actions/reference/workflows-and-actions/events-that-trigger-workflows
- [S7] GitHub Docs, "Managing a merge queue": https://docs.github.com/en/repositories/configuring-branches-and-merges-in-your-repository/configuring-pull-request-merges/managing-a-merge-queue
- [S8] GitHub Docs, "Dependency caching reference": https://docs.github.com/en/actions/reference/workflows-and-actions/dependency-caching
- [S9] Claude Code Docs, "Claude Code GitHub Actions": https://code.claude.com/docs/en/github-actions
- [S10] GitHub Docs, "Secure use reference" (self-hosted runners, pull_request_target, GITHUB_TOKEN): https://docs.github.com/en/actions/reference/security/secure-use
- [S11] GitHub blog, "Welcome home, agents", 28 October 2025: https://github.blog/news-insights/company-news/welcome-home-agents/
- [S12] GitHub Docs, "About Copilot cloud agent": https://docs.github.com/en/copilot/concepts/agents/coding-agent/about-coding-agent
- [S13] GitHub changelog, "Claude and Codex are now available in public preview on GitHub", 4 February 2026: https://github.blog/changelog/2026-02-04-claude-and-codex-are-now-available-in-public-preview-on-github/; "Claude and Codex now available for Copilot Business and Pro users", 26 February 2026: https://github.blog/changelog/2026-02-26-claude-and-codex-now-available-for-copilot-business-pro-users/
- [S14] GitHub Docs, "About third-party coding agents": https://docs.github.com/en/copilot/concepts/agents/about-third-party-coding-agents
- [S15] GitHub Docs, "Usage-based billing for individuals": https://docs.github.com/en/copilot/concepts/billing/usage-based-billing-for-individuals; changelog "Updates to GitHub Copilot billing and plans", 1 June 2026: https://github.blog/changelog/2026-06-01-updates-to-github-copilot-billing-and-plans/
- [S16] GitHub Docs, "Risks and mitigations for GitHub Copilot cloud agent": https://docs.github.com/en/copilot/concepts/agents/cloud-agent/risks-and-mitigations
- [S17] GitHub Docs, "Customizing or disabling the firewall for Copilot cloud agent": https://docs.github.com/en/copilot/how-tos/use-copilot-agents/cloud-agent/customize-the-agent-firewall
- [S18] GitHub Docs, "Adding repository custom instructions for GitHub Copilot": https://docs.github.com/en/copilot/how-tos/configure-custom-instructions/add-repository-instructions
- [S19] GitHub Docs, REST API "Workflow runs" (force-cancel a workflow run): https://docs.github.com/en/rest/actions/workflow-runs#force-cancel-a-workflow-run
- [S20] GitHub Docs, "Control the concurrency of workflows and jobs" (pending runs, `queue`): https://docs.github.com/en/actions/how-tos/write-workflows/choose-when-workflows-run/control-workflow-concurrency
- [S21] GitHub Docs, REST API "Get repository permissions for a user": https://docs.github.com/en/rest/collaborators/collaborators#get-repository-permissions-for-a-user
