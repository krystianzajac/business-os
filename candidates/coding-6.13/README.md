# Coding v6.13.0-rc.1 candidate: what Coding v6.12.0 left out

Coding playbook v6.13.0-rc.1, from AI Business OS, created by Krystian Zajac. https://github.com/krystianzajac/business-os. Licence: CC BY-SA 4.0 (software and scripts: Apache-2.0).

**Candidate: not released, not certified.** Published for review only. Nothing here is part of the Coding playbook in [playbooks/coding](../../playbooks/coding/START_HERE.md). It grants no authority.

Coding v6.12.0 took in the heavy-job queue, one scratch subfolder per concurrent writer, scouting before implementation and three agent-team conventions. These items stay as candidates for a later release, each for the reason given.

## Need the owner's approval at release

These change a review or stop rule (the first two), add a check that does not exist yet (the next two) or move where a job writes (the last). Source: adopter feedback.

- `OPERATIONS/AGENT_TEAM_CONVENTIONS.md`, **two review rounds, then an exit.** An independent review of one change has at most two rounds. The reviewer gives every finding a state: OPEN, CLOSED_WITH_EVIDENCE, MITIGATED or DISPROVEN, so round 2 rechecks those findings rather than starting a fresh review. After round 2, each finding still OPEN takes one of three exits. Try the first before the others: more hardening at the cap usually brings the next edge case. A **simplification** (take the feature out of the release, make its scope smaller, or remove what is hard to get right; the changed tree is still rechecked, core rule 6), a **host or environment check** recorded as evidence, or an **accepted risk**, written down by the person who owns that risk, with a concrete trigger that reopens it. The lead may accept only a minor finding on a T2 or T3 change; a T1 finding or a critical finding needs the owner, a security finding needs the waiver `SECURITY/CONTINUOUS_SECURITY.md` asks for, and a critical DA finding still blocks its release (core rule 10).
- `PLAYBOOK.md` (authority) and `CONTROL/README.md` (`pretool_guard.py`), **a guard refusal is a stop, even when it looks wrong.** Never do the refused action another way: not with another tool, other wording, in parts or by another route. **Suspecting a false positive does not lift the stop:** the refused action stays stopped until the guard's owner has fixed the guard; recording the suspicion is not permission to proceed. Record it with the actor, the exact message, the command's shape with private values removed, "believed false positive: yes or no" and status open, and go on with other ready work. **A named retry is allowed only for a form-only refusal**: one whose message says the action itself is allowed and names the form it must take (for example "write the file, then run it in a separate command"). The same controls must then check the resulting action, and what it will do, before it runs. If they cannot see what will run, or any refusal of the action's substance remains, the action stays stopped. A refusal that names no form is not a form-only refusal, and the released `pretool_guard.py` names none. The playbook lists each guard's form-only refusals and their named forms. The guard's owner reviews the records as one batch, not one ask per refusal, and fixes a confirmed false positive in the guard itself, with a regression test for that case and the guard's existing refusals still refused; never with a standing exception for agents. Guards match what a command would run or read, not text it writes as data, where they can tell the two apart; where they cannot, they refuse.
- `PLAYBOOK.md`, the `Waiting on you` queue: every ask carries **since** (the date first asked, shown as its age, oldest first), **recommend** (the recommended answer in one line) and **if no answer** (what happens if it is never answered, often "nothing breaks; it stays parked"). A recommendation whose answer leads to a gated action says so in its own text, for example "yes (then one approval)", never implying that no further approval is needed. A check refuses an ask with a field missing, a malformed or future date, or text too long to show. Asks older than a week appear as one information line in the daily summary; they never page anyone.
- `OPERATIONS/DISK.md` and `heavy_run.py`, **a free-memory floor beside the disk floor.** A heavy job does not start while free memory is under a settable floor, read with the host's own memory reading rather than a second measure; a reading that cannot be taken refuses the start, as for the disk. Running several full suites at once on a host that also serves production can exhaust its memory.
- `OPERATIONS/DISK.md` and `heavy_run.py`, **each job's temporary folder outside the home folder.** It is in the system temporary area (on macOS the account's own one, on Linux `/var/tmp`), private to the account (mode 0700), one per job and removed at its end. In v6.12.0 it is under `~/.playbook-heavy`, so a job has the account's own agent settings above it, and tools that refuse that rightly stop. The run's record names the folder, so a crash, a leftover and `--accept` work as before, and a folder that v6.12.0 left is still found. Keep the record until you have looked at the folder: nothing else says where it is. The disk floor now also covers the disk of `~/.playbook-heavy`, which still holds the tool cache. An area that is in the home folder, or open to other accounts, refuses the start.
  **Known limit until this is released:** this repository's own full test suite cannot pass through the v6.12.0 queue, because its evaluation and adapter tests refuse such a folder. Run the full suite in CI and record it as CI evidence. Do not weaken those tests.

These checks are in this folder: `CONTROL/scripts/check_asks.py`, and the memory floor and the temporary folder in `CONTROL/scripts/heavy_run.py`, which is the v6.12.0 script with those two changes. Every v6.12.0 test runs against it; `tests/test_coding_candidate_heavy_run.py` lists the three lines of them it adapts and why.

## Additions from field feedback and the scope analysis

- [TESTING_AND_REVIEW.md](TESTING_AND_REVIEW.md): tests that meet the real thing, manual and exploratory testing, performance and scale, browsers and languages, reviews that find the gaps, releases that ship what was tested.
- [OPERATIONS_ADDITIONS.md](OPERATIONS_ADDITIONS.md): a read-only housekeeping probe (`CONTROL/scripts/housekeeping_probe.py`), shared hosts, the waiting queue, a lead that keeps moving, watchers, databases, containers, on call, choosing a technology, and elevated-mode mechanisms that exist.
- [GAPS.md](GAPS.md): one line per gap, where it now lives and how it is checked.

At release each section joins the page it names and these two files go. R1 to R3 and R6 change review rules and need the owner's approval.

## Guard hooks that fail closed

A separate proposal makes the guard hooks fail closed, with a settings self-test. It needs a live qualification and a recovery drill before release, so it is planned for v6.13.0 and is not in this folder.

## Using GitHub (proposed new section)

[GITHUB.md](GITHUB.md) proposes a "Using GitHub" section for Coding v6.13.0: an Actions budget and ten rules that stop wasted minutes, each with a YAML snippet; when to use GitHub-hosted agents (Copilot cloud agent, Claude and Codex on GitHub) and when local ones, judged by this playbook's controls; an optional mapping of the Foreman model; and an adopter checklist. Its "Field lessons from adopters" part holds two adopters' answers, generalised, and a TODO for more. At release it becomes a page of the Coding playbook and `PLAYBOOK.md` section 10 links to it.

## Weekly self-improvement retro

Hold one every week under the shared core rule `core/WEEKLY_RETRO.md` ([read it](../../core/WEEKLY_RETRO.md); SHA-256 `6e4a602a5398779dbfa09d389837df626365acc59cf2ea53ccea2c6537b918c4`), with the recipe [`weekly-retro`](../../recipes/weekly-retro/RECIPE.md).

- **Failure signals:** "tests pass" claims the verifier could not reproduce; reviews waiting too long; defects that reached users; rollbacks; a broken main branch; corrections the owner had to repeat.
- **Metric:** pass claims checked that week that the verifier could not reproduce, out of all pass claims checked that week.

At release this section moves into `OPERATIONS/LESSONS_AND_IMPROVEMENT.md`. Released Coding v6.12.0 is unchanged and does not have it.

## Checks

`tests/test_coding_candidate_github.py`, `tests/test_coding_candidate_guard_rule.py`, `tests/test_coding_candidate_heavy_run.py` and `tests/test_coding_candidate_additions.py` check this folder in CI.
