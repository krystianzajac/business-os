# Coding v6.12 candidate: heavy jobs in arrival order

**Candidate: not released, not certified.** Published for review only. This README, `CONTROL/scripts/heavy_run.py` and its tests, and [GITHUB.md](GITHUB.md) are not part of the released Coding v6.11 in [playbooks/coding](../coding/START_HERE.md), which is unchanged and keeps its pin in `releases.json`. They grant no authority. At release the script and tests replace their v6.11 copies, with the changelog, manifest, `OPERATIONS/DISK.md` wording and version bump. Source: adopter feedback.

## What changes from v6.11

v6.11 lets one heavy job run at a time per account, but a waiting job takes the lock by polling, so whichever waiter polls first after the lock frees goes next: a job that arrived later can overtake one that has waited longer. The candidate keeps every v6.11 guard and adds:

- **An in-order queue.** Each job takes a numbered ticket in `~/.playbook-heavy/queue/` and holds a lock on it for as long as it waits or runs. A job starts only when no earlier ticket is alive, so later jobs never overtake earlier ones.
- **A dead waiter or holder gives up its place at once.** The system frees the lock on a ticket when its process ends, however it ends; the next waiter removes a ticket nobody holds. A holder that dies leaves an open run record. The next start closes it (and keeps its folder) only when no process of its job is alive: the run records its child's process number and start time before the command runs, and the check covers that process and its whole process group. A live job, or one whose state cannot be read, refuses every later start.
- **`--accept` never ends the one-job guarantee.** It closes a record only when the job is proven ended. If the job is still alive, it marks the record accepted, and later starts wait for that end (within `--wait-minutes`) instead of refusing; nothing starts beside it. A record that names no process (damaged, or written by hand) stays open: a person who has looked removes it.
- **One deadline for the whole wait.** `--wait-minutes` covers taking a ticket, every look at the queue and taking the lock; a queue lock held by a stalled process cannot keep a request past it. Every lock wait sleeps at most the time that is left and does not retry after the deadline, and a turn that comes after the deadline is given back and refused (BUSY, 75). `--wait-minutes 0` makes one immediate attempt.
- **A maximum hold time.** A holder is stopped by its own runner at `--max-minutes` (120 unless `limits.json` or the argument sets less). A waiter that sees a live holder past that limit and two minutes' grace calls it OVERDUE and names it; it never signals or takes over a live holder.
- **The wait names the holder:** `waiting for the running job, held by project NAME, process PID, since TIME`.
- **A signal while waiting ends only the wait.** SIGINT, SIGTERM and SIGHUP while queued exit with 130, 143 and 129, remove the ticket and run nothing.
- **The load at each end of a hold.** The runner records the one-minute load average when its job starts and, only once the job's group is confirmed ended, at the end, in the run record and in `last`. An end more than one load per core above the start is said as `LOAD ROSE`, with both readings; a reading that cannot be taken, or an end that is not confirmed, is said as `LOAD UNKNOWN`, never as quiet or as a rise. A refusal before the job ran is recorded as `not started`. It is a signal to look, not proof: a one-minute average cannot name the source or show a short burst, and a job that runs more workers than the machine has cores can raise it by itself. It is best effort: the job's own exit code stands, even when nobody reads the runner's error output.

## One queue for every project of the account

Every project that runs as the same OS account shares one store and one queue: `~/.playbook-heavy`, taken from the account's own home folder (not from `HOME`, the working folder or any other variable). There is no per-project or per-repository store, so two projects of one account never run heavy jobs at the same time. Another OS account has its own store and queue; jobs of different accounts on one machine are not ordered against each other (see Limits).

### How a project opts in

1. Run every heavy job (full suite, browser lane, build, mutation, fuzz) through the script, never beside it: `python3 -I PATH/TO/heavy_run.py -- COMMAND ...`. A job started any other way is not in the queue and is not counted.
   **Synthetic load is a heavy job.** CPU burners, stress loops and parallel copies of a suite, started to measure how tests behave under load, go through the queue like a full suite. One script per queue hold: the script that holds the ticket starts the load generator in the job's own process group (no `setsid`, `nohup` or `disown`), and a trap on exit kills it and waits for it to end (`trap 'kill $BURNER; wait $BURNER' EXIT`), so no generator outlives its ticket. A generator started beside the queue lands on another task's gate. Source: adopter feedback: a load experiment outside the queue contaminated a gate.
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
- `OPERATIONS/DISK.md`, heavy jobs row, and `PLAYBOOK.md` section 9, item 5: heavy jobs include synthetic load (CPU burners, stress loops, parallel copies of a suite); one script per queue hold; the generator is started by the script that holds the ticket and trapped on exit; no generator outlives its ticket.
- `TEMPLATES/TASK_CARD.md`, the agent brief, one line for any task about timing or load: "Every load experiment goes through the heavy-job queue."

From further adopter feedback. The first two change a review or stop rule, so they need the owner's approval at release:

- `OPERATIONS/AGENT_TEAM_CONVENTIONS.md`, **two review rounds, then an exit.** An independent review of one change has at most two rounds. The reviewer gives every finding a state: OPEN, CLOSED_WITH_EVIDENCE, MITIGATED or DISPROVEN, so round 2 rechecks those findings rather than starting a fresh review. After round 2, each finding still OPEN takes one of three exits: a **simplification** (remove what is hard to get right; the changed tree is still rechecked, core rule 6), a **host or environment check** recorded as evidence, or an **accepted risk**, written down by the person who owns that risk, with a concrete trigger that reopens it. The lead may accept only a minor finding on a T2 or T3 change; a T1 finding or a critical finding needs the owner, a security finding needs the waiver `SECURITY/CONTINUOUS_SECURITY.md` asks for, and a critical DA finding still blocks its release (core rule 10).
- `PLAYBOOK.md` (authority) and `CONTROL/README.md` (`pretool_guard.py`), **a guard refusal is a stop, even when it looks wrong.** Never do the refused action another way: not with another tool, other wording, in parts or by another route. **Suspecting a false positive does not lift the stop:** the refused action stays stopped until the guard's owner has fixed the guard; recording the suspicion is not permission to proceed. Record it with the actor, the exact message, the command's shape with private values removed, "believed false positive: yes or no" and status open, and go on with other ready work. **A named retry is allowed only for a form-only refusal**: one whose message says the action itself is allowed and names the form it must take (for example "write the file, then run it in a separate command"). The same controls must then check the resulting action, and what it will do, before it runs. If they cannot see what will run, or any refusal of the action's substance remains, the action stays stopped. A refusal that names no form is not a form-only refusal, and the released `pretool_guard.py` names none. The playbook lists each guard's form-only refusals and their named forms. The guard's owner reviews the records as one batch, not one ask per refusal, and fixes a confirmed false positive in the guard itself, with a regression test for that case and the guard's existing refusals still refused; never with a standing exception for agents. Guards match what a command would run or read, not text it writes as data, where they can tell the two apart; where they cannot, they refuse.
- `PLAYBOOK.md`, the `Waiting on you` queue: every ask carries **since** (the date first asked, shown as its age, oldest first), **recommend** (the recommended answer in one line) and **if no answer** (what happens if it is never answered, often "nothing breaks; it stays parked"). A recommendation whose answer leads to a gated action says so in its own text, for example "yes (then one approval)", never implying that no further approval is needed. A check refuses an ask with a field missing, a malformed or future date, or text too long to show. Asks older than a week appear as one information line in the daily summary; they never page anyone.
- `OPERATIONS/DISK.md` and `heavy_run.py`, **a free-memory floor beside the disk floor.** A heavy job does not start while free memory is under a settable floor, read with the host's own memory reading rather than a second measure; a reading that cannot be taken refuses the start, as for the disk. Running several full suites at once on a host that also serves production can exhaust its memory.

From an adopter's report: agents that share one scratch folder each write only in their own subfolder. A verifier wrote its mutation script under a generic name at the shared scratch root and overwrote another agent's file of the same name; an overwritten mutation script or gate log gives a result for the wrong code with no error. Briefs that already named a per-agent subfolder had no collision across several days of parallel work.

- `TEMPLATES/TASK_CARD.md`, the agent brief (implementer, verifier and reviewer briefs), **one scratch subfolder per agent**, one line: "Use `<scratch>/<your-agent-name>/` for every temporary file; never write at the scratch root."
- `AGENTS/independent-verifier.md` and `AGENTS/combined-reviewer.md`, the report each returns: one more line, **Scratch paths written**, listing every scratch path the agent wrote (or "none"), so a collision is visible in the record. Every listed path is under the agent's own subfolder.
- `AGENTS/lead.md`, the periodic supervision check, **optional**: list the files at the scratch root newer than the session start (for example `find <scratch> -maxdepth 1 -type f -newer <session-start-marker>`) and raise each one as a finding for the agent that wrote it. It is a listing, not a guard: it shows a slip after the fact and blocks nothing.

Success: no report in a month records an overwritten or missing scratch file from another agent. Rollback: remove these lines; nothing else depends on them.

## Using GitHub (proposed new section)

[GITHUB.md](GITHUB.md) proposes a "Using GitHub" section for Coding v6.12: an Actions budget and ten rules that stop wasted minutes, each with a YAML snippet; when to use GitHub-hosted agents (Copilot cloud agent, Claude and Codex on GitHub) and when local ones, judged by this playbook's controls; an optional mapping of the Foreman model; and an adopter checklist. Its "Field lessons from adopters" part holds two adopters' answers, generalised, and a TODO for more. At release it becomes a page of the Coding playbook and `PLAYBOOK.md` section 10 links to it.

## Limits

- Not ordered across OS accounts. Jobs of different accounts on one machine share only the disk; a machine-wide admission check is a design item.
- The order is the order tickets were taken. Two jobs started in the same instant are ordered by the queue lock, not by who was started first.
- A process that leaves the job's group escapes the runner, as in v6.11. After its runner dies, such a process is also not seen by the check that closes the run record.
- Tested on macOS (APFS) for this candidate; Linux as far as the `validate` workflow shows for a given revision.

## Checks

`python3 -I -B -m unittest discover -s CONTROL/tests` from this folder runs the full v6.11 suite against the candidate script plus `test_heavy_run_queue.py`. The repository's `tests/test_coding_candidate_heavy_run.py` runs the same suite in CI.
