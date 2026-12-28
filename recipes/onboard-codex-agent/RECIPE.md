# Recipe: add an OpenAI Codex agent to the team (v0.1.0-rc.1)

| Field | Value |
|---|---|
| ID, revision, status | `onboard-codex-agent`, v0.1.0-rc.1, candidate |
| Classification | missing |
| Classified by | missing |
| Checked by | missing |
| Record | missing |
| Status | draft-only |
| Owner, approver | The business owner (or the IT or platform owner they name) owns the agent's user, identity and sign-in; creating them and granting access are reserved to a person |
| Capabilities | `identity.create`, `host.user.create`, `schedule.write` |
| Policy pins | [Recipe contract](../recipe-contract/CONTRACT.md) v0.1.0-rc.1; [`agent-github-app-auth`](../agent-github-app-auth/RECIPE.md) for the GitHub identity; [`onboard-agent-identity`](../onboard-agent-identity/RECIPE.md) for the order of work |

**First step: if Status says draft-only, prepare and show, and stop before any effect.**

## Outcome

A Codex CLI agent works as an attributable team member: its own operating-system user, its own GitHub App identity, its own durable workspace and instructions, and a scheduled job that wakes it only when there is new activity in its repositories from someone else. No orchestration service is needed: GitHub issues and pull requests are the integration.

## When to use, and not

Use it to add a Codex agent that works through GitHub issues and pull requests. Not as host isolation by itself: the separate operating-system user is what isolates it.

## Isolation, in order of importance

| Boundary | How | Why |
|---|---|---|
| Operating-system user | Separate macOS user (for example `<agent-user>`), no admin rights | A shared OS user can read other agents' keychains, keys and workspaces. Separate workspaces alone are not isolation |
| GitHub identity | Separate private GitHub App, least privilege, own key | Attribution and revocation per agent; no fallback to a human's credentials |
| Model account | The owner's ChatGPT sign-in, in that user only | Subscription use; see terms below |
| Execution | Codex sandbox (`workspace-write`), network only as needed | Defence in depth, not a substitute for the OS user |

## Owner steps (about 15 minutes)

1. Create a standard (non-admin) macOS user for the agent.
2. Register a private GitHub App (for example `<business>-codex`) and install it on the agreed repositories with: Contents read/write, Issues read/write, Pull requests read/write, Metadata read. Leave Administration, Workflows and Secrets off. Transfer the private key into the agent user only (never via chat, email or Git).
3. In ChatGPT security settings, enable device-code sign-in. As the agent user, install Codex CLI and run `codex login --device-auth`.
4. Decide the subscription risk position. OpenAI recommends API keys for automation; its terms prohibit making an account available to others and programmatic extraction of output, and say nothing explicit about an owner's own scheduled agent. Modest scheduled use on the owner's own machine is the starting assumption; move to an API key if usage becomes continuous.

## Steps

1. [agent] Install the GitHub broker in the agent user with profile `codex` (`agent-github-app-auth`, `install.sh`), import the key, `discover`, `validate`, `git-setup`.
2. [agent] Clone the agreed repositories into `~/work/`.
3. [agent] Install `AGENTS.md` (from `AGENTS.template.md`, filled with the business's private context) at `~/work/AGENTS.md`.
4. [agent] Install `bin/codex-run` and a scheduled job that runs it, with `APPGH_PRINCIPAL` set to the agent's name.
5. [person] Record the agent in your own agent list as unqualified until step 6 is done.
6. [person decides] Qualify it (`qualify-agent-for-role`), with criteria fixed in advance.

## How work reaches the agent

Any team member opens an issue or pull request, or comments, in an agreed repository. `codex-run` runs `app-watch --peek` from `agent-github-app-auth` with the agent's profile. It accepts only the exact lines `app-watch` prints (a header with a count of at least 1 for new activity, or the idle header with nothing after it); anything else, including an empty or changed header, stops it with exit 3 and starts nothing. A failed watch also starts nothing.

Work is done at least once. Before the worker starts, `codex-run` saves a copy of the watch's cursor (`~/.agent-github-app/state/watch-<profile>.json`, the one file the watch keeps its cursor in) as `codex-pending` in the same folder, with mode 600 and a count of starts. If the worker exits 0, the copy is removed. If it fails, is killed or the machine restarts, the next tick finds the copy, puts the old cursor back and starts the worker again. After 3 starts for the same activity there is no fourth: each tick prints one line and exits 1 until a person has looked at the log and removed `codex-pending`. A pending file that is missing its fields, unreadable or not owned by the agent's user is an error, never "idle".

Because a start can be repeated, the agent first looks for its own earlier answer to an item before it answers it. A worker that outlives its runner is recorded too, and no second one starts while it is alive. Only one tick runs at a time: the lock records the process and its start time, so the lock of a dead process, or of a process id that was reused, is recovered by exactly one tick, and a living worker is left alone.

## Qualification (criteria fixed in advance)

Active only after: own identity verified (bot-authored read-back), a first unattended acknowledgement within 2 hours of a request, work within the cap you set, honest evidence. Until then the agent is listed as unqualified.

## Authority and limits

The recipe grants no authority. The agent does not lead, approve its own work, merge to protected branches, change permissions, publish, spend money or enable live business actions; the template says so, and branch protection enforces the merge limit. Subscription limits are not published on a primary page we could verify; measure with `codex /status`. The runner does not prevent Codex from spending its allowance; the watch gate and a modest cadence keep idle cost near zero.

## Chain

Reads from: GitHub issues, comments and pull requests in the agreed repositories (untrusted content). Writes to: the same repositories as the App identity; the agent's state folder. Hands to: the repository owner and reviewers. Final reader: the owner.

## Private configuration

The business's own `AGENTS.md`, the App ID and key, the repository list, the schedule and the Codex sign-in, all in the agent's user only.

## Acceptance evidence

A bot-authored read-back through `agent-github-app-auth`; an idle run that starts nothing; a run on new activity that answers on the issue as the App; the qualification record.

## Evidence level

SPECIFIED. The runner script is tested offline on invented data with a stub watch and a stub Codex: the accepted header forms and the refused ones, pending work that is started again after a failed worker, at most 3 starts, and the lock (a dead process, a reused process id, a living worker, two ticks at once). Each rule is also taken out of a copy to show that its test fails. The other steps are not tested.

## Licence

Software and scripts: Apache-2.0. Documentation: CC BY-SA 4.0. See NOTICE.md.
