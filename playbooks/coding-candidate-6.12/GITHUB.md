# Using GitHub

**Candidate for Coding v6.12: not released, not certified, no grant of authority.** This page proposes a new "Using GitHub" section for the Coding playbook. The released Coding v6.11 in [playbooks/coding](../coding/START_HERE.md) is unchanged. Facts about GitHub are dated and sourced (see [Sources](#sources)); recheck them before you rely on a price or a limit, because both change often.

Most teams keep their code on GitHub, so most adopters will meet two costs there: **Actions minutes** and **agent sessions**. Our own lesson: we used to burn far too many Actions minutes on runs nobody needed, such as every push to a draft, duplicate runs for the same commit, and a full suite where a quick check would do. The rules below stop that. Projects that do not use GitHub can skip this page.

## 1. An Actions budget

Set the budget before the first unattended run. It belongs in the spending envelope of PLAYBOOK.md section 10.

1. **One Actions budget per account that pays**, with "stop usage when the budget limit is reached" turned on. Budgets can stop metered products such as Actions at the threshold and alert at 75%, 90% and 100% of it. A budget counts only usage from the day it was created, so the first cycle can still go over. [S1]
2. **One owner** who receives those alerts and decides on any increase. Raising the budget is a spend decision reserved for that owner; an agent never raises it.
3. **A weekly look at usage.** The Metered usage page groups Actions by SKU and time frame, and "Get usage report" emails a full report. Organisations on GitHub Enterprise Cloud also have Actions usage metrics by workflow, job and repository. [S2] [S3] Find the top three workflows by minutes and apply the rules below to them first.
4. **Know the price model you are on, as of 7 December 2026.** GitHub cut hosted-runner prices by up to 39% on 1 January 2026. The $0.002-per-minute platform charge for self-hosted runners, announced for 1 March 2026, was postponed on 15 December 2025, and GitHub has named no new date. Standard GitHub-hosted and self-hosted runners stay free on public repositories. [S4]

Record it in one line per repository: `repository, budget in USD per month, owner, alert recipients, date checked`.

## 2. Ten rules that stop waste

Each rule comes with a snippet you can paste. The snippets are fragments of one workflow; every job sets `timeout-minutes`, and every third-party action is pinned to a full commit SHA with its tag in a comment, as this repository's own `validate` workflow does. Pins were current on 7 December 2026; update them with your own dependency tooling.

### Rule 1. One run per pull request: cancel the run that a new push makes stale

A new push makes the run for the old commit worthless. Cancel it. Keep runs on `main` queued instead of cancelled, so every merged commit is checked. [S5]

```yaml
concurrency:
  group: ${{ github.workflow }}-${{ github.event.pull_request.number || github.ref }}
  cancel-in-progress: ${{ github.event_name == 'pull_request' }}
```

### Rule 2. Skip runs that the change cannot affect

A change that touches only documentation should not start the test suite. Caution: a workflow skipped by a path filter leaves its checks "Pending", which blocks a pull request that requires them. Put path filters only on workflows whose checks are not required; for a required check, run a quick job that decides and skip the heavy steps inside it. [S5]

```yaml
on:
  pull_request:
    paths-ignore:
      - "**/*.md"
      - "docs/**"
      - "LICENSE"
```

### Rule 3. Run once per commit, not once per event

`push` on every branch plus `pull_request` runs the same commit twice. Run `push` for `main` only; pull requests cover the branches.

```yaml
on:
  push:
    branches: [main]
  pull_request:
    branches: [main]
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

### Rule 5. With a merge queue, the heaviest lane runs once, in the queue

A merge queue tests the exact commit that will land, so the browser lane or long integration suite need not run on every pull request push as well. Workflows that report required checks must trigger on `merge_group`, or the queue never sees the check. [S7] The heavy job is skipped on the pull request and runs in the queue under the same check name.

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

A step that sleeps in a loop waiting for a deployment, another run or a status pays for every minute it waits. Trigger on the event instead: `workflow_run` starts a job when another workflow completes, and `needs` orders jobs inside one run. Outside Actions, watch a run with one poller at a fixed interval of about two minutes (see the follow-ups in this candidate's [README](README.md)). Scheduled workflows run at most every 5 minutes; use the longest interval that still serves the purpose. [S6] A `workflow_run` job runs with the base repository's privileges, so it must never check out and run code from a pull request.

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

### Rule 10. Agents in Actions start only on a deliberate request, one at a time, with a cap

An agent workflow that wakes on every comment or every push is the fastest way to burn both minutes and model usage. Start it only on an explicit mention from someone with write access, allow one session per pull request, cap its turns, and give it the narrowest token. The Claude Code GitHub Action, for example, recommends an `if` on the mention so runners do not start for other comments, `--max-turns`, a workflow timeout and concurrency controls. [S9]

```yaml
on:
  issue_comment:
    types: [created]
permissions:
  contents: read
concurrency:
  group: agent-${{ github.event.issue.number }}
  cancel-in-progress: false
jobs:
  agent:
    if: >-
      contains(github.event.comment.body, '@claude') &&
      contains(fromJSON('["OWNER", "MEMBER", "COLLABORATOR"]'), github.event.comment.author_association)
    runs-on: ubuntu-24.04
    timeout-minutes: 30
    permissions:
      contents: write
      pull-requests: write
      issues: write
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

A self-hosted runner avoids per-minute charges for GitHub-hosted runners, but not electricity, hardware, administration or security work (PLAYBOOK.md section 10). GitHub's guidance: self-hosted runners "should almost never be used for public repositories", because anyone who can fork and open a pull request can run code on them and compromise them persistently. If you use them on private repositories, prefer ephemeral just-in-time runners that run one job and are removed, keep them in separate runner groups, give them no standing credentials, and do not use `pull_request_target` to run untrusted code with secrets. [S10] A shared machine also needs the heavy-job queue of this candidate (`heavy_run.py`), or CI jobs and local agents will fill its disk together.

## 3. GitHub-hosted agents or local agents

### What GitHub offers, as of 7 December 2026

- **Agent HQ** (announced 28 October 2025): GitHub's name for running several vendors' coding agents in one place, with "mission control" across github.com, VS Code, mobile and the CLI, and admin controls for which agents are allowed. [S11]
- **Copilot cloud agent** (formerly "coding agent"): takes an issue or a request and works on one branch, opening one pull request per task. It runs in a cloud sandbox or on a GitHub Actions runner; a session on Actions stops after 59 minutes. Cloud sandboxes do not support self-hosted runners or Actions setup steps. [S12]
- **Claude and Codex on GitHub**: public preview since 4 February 2026 for Copilot Pro+ and Enterprise, widened to Business and Pro on 26 February 2026. Enabling one installs a GitHub App for that vendor; you assign work from issues or pull requests, or from the repository's **Agents** tab. They are "subject to the same security protections, mitigations, and limitations as Copilot". [S13] [S14]
- **Billing**: Copilot moved to usage-based billing on 1 June 2026: every plan bills by AI credits consumed (1 credit = USD 0.01), with a monthly allotment and an optional budget for more. At the February launch, each Claude or Codex session cost one premium request. Agent sessions consume **both Actions minutes and AI credits**. [S13] [S14] [S15]
- **Built-in protections** of the cloud agent: only users with write access can start it; it pushes to a single branch (a new `copilot/` branch unless it works on an existing pull request) and is bound by branch protections and required checks; workflows on its pull requests wait until someone with write access approves them; the person who asked for the pull request cannot approve it; and where a repository already requires an approval, an agent pull request opened under its own app identity needs one more. Its firewall is on by default, but covers only processes the agent starts through its shell tool (plus the built-in Playwright server in sandboxes), not Copilot setup steps or other MCP servers, and GitHub says it "should not be considered a comprehensive security solution". [S16] [S17]
- **Instructions**: the cloud agent reads `.github/copilot-instructions.md`, path-specific `.github/instructions/*.instructions.md` files (with an `applyTo` glob), and `AGENTS.md` files anywhere in the repository, where the nearest one wins; a single root `CLAUDE.md` or `GEMINI.md` can stand in for `AGENTS.md`. [S18] The Claude Code GitHub Action, a separate route that runs Claude in your own workflow, reads the root `CLAUDE.md` and can authenticate with a Claude subscription token or an API key. [S9]

### Judged by this playbook's controls

| Control (Coding playbook) | GitHub-hosted agent | Local agent |
|---|---|---|
| Review by someone other than the author (CORE_RULES 3, 5) | Partly enforced: the requester cannot approve, and agent pull requests need one more approval. You still need a ruleset requiring at least one approval, and the approver must not be the person who briefed the agent. | Enforced only by your branch rules and your reviewer roster; nothing on the machine stops self-review. |
| Protected branches | The agent pushes to one branch and is bound by rulesets. Do not give the agent's app a ruleset bypass. | Same server-side rules apply; local hooks are not a boundary (PLAYBOOK 12). |
| No secrets in agent sandboxes (CORE_RULES 11) | Anything you add to the agent's environment is readable by the agent, and setup steps run outside the firewall. Keep only test fixtures there. A workflow-based agent (Rule 10) needs its own auth token as a repository secret: that is one secret in the runner, so scope it to that one workflow and never pair it with deploy keys. | Keep the coding identity free of production and signing secrets, as the playbook already requires. |
| Subscription over API (PLAYBOOK 9) | Copilot, Claude and Codex agents bill through the Copilot plan's AI credits, so they fit a subscription-first rule. The Claude Code Action can use a subscription token, but Anthropic advises an API key for a secret shared across an organisation, because the token belongs to one person's subscription. Check each vendor's terms for automated use. | Subscription login is the default; the API is the fallback. |
| Cost per successful task | (Actions minutes x rate + AI credits) / pull requests merged without rework. Sessions that end in a closed pull request still count in the numerator. | Subscription share + machine cost / the same denominator. Heavy suites run free of Actions minutes but queue on the machine. |

**When to use which.** GitHub-hosted agents are suitable with controls for small, well-specified T3 and T2 tasks that need no secrets, no private network and no hardware, that finish within one session, and where trying two vendors on one issue is worth the credits. Keep T1 work (security, money, customer data, infrastructure, CI and governance), anything needing credentials or devices, work longer than one session, and anything needing the playbook's standing Devil's Advocate and durable state on local agents with the full gates. Decide on measured cost per successful task, not on list price: record both for a month before moving a class of work.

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

- [ ] Actions budget set with "stop usage", owner named, alerts going to a person who reads them.
- [ ] Weekly usage look booked; top three workflows by minutes known.
- [ ] Every workflow: `concurrency` with cancel on pull requests, `timeout-minutes` on every job, `permissions` read-only by default.
- [ ] `push` limited to `main`; path filters only on workflows whose checks are not required.
- [ ] Heavy lanes only on ready pull requests or in the merge queue (`merge_group` trigger added).
- [ ] Dependency caches keyed on lockfiles; matrix trimmed to the versions you ship.
- [ ] No sleep loops in any workflow; one external poller per run.
- [ ] Third-party actions pinned to full commit SHAs.
- [ ] No self-hosted runners on public repositories; private ones ephemeral, grouped, without standing credentials.
- [ ] Branch ruleset on `main`: at least one approval, required checks, no bypass for agent identities.
- [ ] If you use GitHub-hosted agents: only the repositories you chose; the agent's environment holds no real secrets; workflow approval for agent pull requests left on; AI-credit budget set.
- [ ] `AGENTS.md` (and, if you use them, `.github/copilot-instructions.md` and path instructions) say the same thing as your playbook rules, with no conflicting copies.
- [ ] Cost per successful task recorded for each route for at least a month before moving work between them.

## 6. Field lessons from adopters

**TODO: to be filled from adopters' answers to intake items 33 and 36.** Nothing here yet. Each lesson will state what happened, what it cost, the rule it changes above, and the guard that now prevents it. Until then, the rules above rest on GitHub's documentation and on our own runs only.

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
