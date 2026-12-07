# Coding v6.12 candidate: heavy jobs in arrival order

**Candidate: not released, not certified.** Published for review only. This README, `CONTROL/scripts/heavy_run.py` and its tests, and [GITHUB.md](GITHUB.md) are not part of the released Coding v6.11 in [playbooks/coding](../coding/START_HERE.md), which is unchanged and keeps its pin in `releases.json`. They grant no authority. At release the script and tests replace their v6.11 copies, with the changelog, manifest, `OPERATIONS/DISK.md` wording and version bump. Source: adopter feedback.

## What changes from v6.11

v6.11 lets one heavy job run at a time per account, but a waiting job takes the lock by polling, so whichever waiter polls first after the lock frees goes next: a job that arrived later can overtake one that has waited longer. The candidate keeps every v6.11 guard and adds:

- **An in-order queue.** Each job takes a numbered ticket in `~/.playbook-heavy/queue/` and holds a lock on it for as long as it waits or runs. A job starts only when no earlier ticket is alive, so later jobs never overtake earlier ones.
- **A dead waiter or holder gives up its place at once.** The system frees the lock on a ticket when its process ends, however it ends; the next waiter removes a ticket nobody holds. A holder that dies still leaves an open run record, which refuses every later start until somebody who looked gives `--accept`, as in v6.11: its job may still be alive.
- **A maximum hold time.** A holder is stopped by its own runner at `--max-minutes` (120 unless `limits.json` or the argument sets less). A waiter that sees a live holder past that limit and two minutes' grace calls it OVERDUE and names it; it never signals or takes over a live holder.
- **The wait names the holder:** `waiting for the running job, held by project NAME, process PID, since TIME`.
- **A signal while waiting ends only the wait.** SIGINT, SIGTERM and SIGHUP while queued exit with 130, 143 and 129, remove the ticket and run nothing.

## One queue for every project of the account

Every project that runs as the same OS account shares one store and one queue: `~/.playbook-heavy`, taken from the account's own home folder (not from `HOME`, the working folder or any other variable). There is no per-project or per-repository store, so two projects of one account never run heavy jobs at the same time. Another OS account has its own store and queue; jobs of different accounts on one machine are not ordered against each other (see Limits).

### How a project opts in

1. Run every heavy job (full suite, browser lane, build, mutation, fuzz) through the script, never beside it: `python3 -I PATH/TO/heavy_run.py -- COMMAND ...`. A job started any other way is not in the queue and is not counted.
2. Set `PLAYBOOK_HEAVY_PROJECT` to a short project name in the environment the job starts from, so that waiters see whose job holds the lane. Without it, the name of the folder the job was started in is shown.
3. Keep `--max-minutes` at the longest honest run, so that a hung job frees the lane.
4. Use the same script version in every project of the account. A v6.11 runner still respects the lock, but it does not take a ticket, so it can start ahead of queued jobs.

## Next-release follow-ups (Coding v6.12)

These change released Coding playbook text, so they wait for the release and are listed here, not applied:

- `OPERATIONS/DISK.md` and `PLAYBOOK.md`: "one heavy job per account" becomes "one heavy job per account, in arrival order", with the opt-in above.
- `OPERATIONS/AGENT_TEAM_CONVENTIONS.md`, three new conventions:
  - **A failure that happens only under load is a bug, not a flake.** Reproduce it locally under deliberate load and record a failure rate on the unfixed code first; fix it by forcing the order the test means to test, never with a retry or a longer timeout.
  - **Update the branch before CI.** Before starting CI on a branch meant to merge, bring it up to date with its base, and merge nothing else into the base while that run is in flight.
  - **One poller per CI run.** Watch each run with one poller at a fixed interval of about two minutes; parallel watchers use up the hosting API's request limit. Cancel stale queued runs for an offline self-hosted runner.
- Convention 6, added wording: a mutation is shown in place before the run and undone by hand edit, shown undone, never by a version-control reset.

## Using GitHub (proposed new section)

[GITHUB.md](GITHUB.md) proposes a "Using GitHub" section for Coding v6.12: an Actions budget and ten rules that stop wasted minutes, each with a YAML snippet; when to use GitHub-hosted agents (Copilot cloud agent, Claude and Codex on GitHub) and when local ones, judged by this playbook's controls; an optional mapping of the Foreman model; and an adopter checklist. Its "Field lessons from adopters" part holds the first adopter's answer, generalised, and a TODO for the next. At release it becomes a page of the Coding playbook and `PLAYBOOK.md` section 10 links to it.

## Limits

- Not ordered across OS accounts. Jobs of different accounts on one machine share only the disk; a machine-wide admission check is a design item.
- The order is the order tickets were taken. Two jobs started in the same instant are ordered by the queue lock, not by who was started first.
- A process that leaves the job's group escapes the runner, as in v6.11.
- Tested on macOS (APFS) for this candidate; Linux as far as the `validate` workflow shows for a given revision.

## Checks

`python3 -I -B -m unittest discover -s CONTROL/tests` from this folder runs the full v6.11 suite against the candidate script plus `test_heavy_run_queue.py`. The repository's `tests/test_coding_candidate_heavy_run.py` runs the same suite in CI.
