# Scouting before implementation (Coding v6.12 candidate)

**Candidate: not released, not certified.** Published for review only. This page, [TEMPLATES/SCOUT_BRIEF.md](TEMPLATES/SCOUT_BRIEF.md), [AGENTS/scout.md](AGENTS/scout.md), `CONTROL/scripts/list_test_collaborators.py` and its tests are not part of the released Coding v6.11 in [playbooks/coding](../coding/START_HERE.md), which is unchanged and keeps its pin in `releases.json`. They grant no authority. At release the text below goes into the files it names, with the changelog, manifest and version bump. It is a trial: it is kept only if the measurement below shows it helps.

Source: a contributor suggested the method. Before a medium or large change, a separate run builds the context, and a fresh implementer gets only that brief. With a good brief, a smaller model implements well.

We call the step **scouting**. The role is **the Scout**. Its output is **the scout brief**: a context brief of one page.

## What we already have, and what this adds

The released playbook already says most of the why. This page links to it and does not restate it:

- **Roles and short context.** [Core rules 3 and 8](../coding/CORE_RULES.md): separate roles, short always-loaded rules, on-demand documents, task-lived agents, model by measured quality.
- **Small context for the writer.** [`PLAYBOOK.md` section 6](../coding/PLAYBOOK.md#6-task-lifecycle-small-and-durable), Build step 2: "Request only the smallest necessary task context."
- **Model choice.** [`PLAYBOOK.md` section 9](../coding/PLAYBOOK.md#9-throughput-under-subscriptions), item 3: "Sonnet is an eligible default for bounded coding/UX/routine coordination."
- **Scoped impact analysis.** [`PLAYBOOK.md` section 3](../coding/PLAYBOOK.md#3-routes-no-universal-execution-machinery) and [`ROUTES/EXISTING_SOFT.md`, fast scoped change](../coding/ROUTES/EXISTING_SOFT.md#fast-scoped-change-normal-route-for-an-in-mandate-task), step 1: inspect only the affected paths, interfaces, tests and downstream consumers.
- **Implementer reads only what is relevant.** [`AGENTS/implementer.md`](../coding/AGENTS/implementer.md): "Read only the relevant original task, charter, dependencies and affected modules."

What is missing is *who* finds the relevant modules, *how*, and *in what form* the implementer gets them. Today the implementer does that search itself, in the same context it then codes in. Scouting moves the search to a separate read-only run, gives it a method and a one-page output, and checks that output twice: by the implementer before code and by the reviewer after.

## 1. The step, in the Build stage

For [`PLAYBOOK.md` section 6](../coding/PLAYBOOK.md#6-task-lifecycle-small-and-durable), Build step 2, one added sentence:

> **Scouting:** for a T1 or T2 change that touches more than one module or is ambiguous, the Scout, read-only and in a fresh context, first writes the scout brief (`TEMPLATES/SCOUT_BRIEF.md`, `AGENTS/scout.md`); the implementer checks it against the code before coding. T3 skips it.

The detail lives in the on-demand files, not in the always-loaded rules. No core rule changes.

- **Who.** The Scout ([AGENTS/scout.md](AGENTS/scout.md)): read-only, fresh context, one scout brief per task. The lead starts it with the task card and the commit to read, and stores the scout brief with the task card. The Scout is not the implementer, and it never decides the tier.
- **When it is required.** T1 and T2 changes that touch more than one module, or whose change sites or contracts are unclear. A T1 or T2 change in one module with a clear plan may use it; it is not required. T3 skips it.
- **Change sites are always named.** In a modular monolith, every task card names the module and files where the change lands, in its "Technical plan" line, at every tier. That is one line, not a scout brief.
- **The method.** Locate the change sites. Follow direct dependencies one step each way to find the bounded context and its neighbours. Find related files with two heuristics: syntactic analysis (imports and call sites) and test collaborators (what the unit and integration tests pull in beside the code under test). Write a short functional description: how the logical functions work, their invariants and contracts, and the files and tests in scope.
- **The handover.** A fresh implementer gets the scout brief and the task card it was built for. The scout brief replaces the open-ended search, not the task: the implementer still works against the accepted outcome, as `AGENTS/implementer.md` says.
- **The implementer checks the scout brief.** Before code, it checks the scout brief against the code at the recorded SHA and fills the "Implementer check" line. Anything wrong (a missing caller, a wrong contract, a file that is not there) is flagged to the lead and recorded, and the implementer works from the code, not the scout brief. Repeated errors from one Scout setup are a lesson ([`OPERATIONS/LESSONS_AND_IMPROVEMENT.md`](../coding/OPERATIONS/LESSONS_AND_IMPROVEMENT.md)).
- **A stale scout brief is rebuilt.** The scout brief records the exact SHA it was built at. Whenever the implementation base SHA differs from it, the Scout rebuilds the scout brief, checked against the actual base the implementer starts from. A scout brief is never patched by the implementer. Optional shortcut: the Scout reruns caller and test discovery on the new base and rebuilds if membership (change sites, neighbours, callers, test collaborators) or contracts changed; otherwise it records the new SHA and both discovery results. Example: the base moves, no file the brief names has changed, but a new module now calls a change site. Membership changed, so the Scout rebuilds; the new caller may also widen the blast radius and the tests to run.
- **Model choice.** The scout brief is what lets a cheaper implementer do well, so the Scout gets the stronger model and the implementer may use Sonnet, under [section 9](../coding/PLAYBOOK.md#9-throughput-under-subscriptions) item 3: by measured quality, never as a fixed rule.

## 2. The template

[TEMPLATES/SCOUT_BRIEF.md](TEMPLATES/SCOUT_BRIEF.md), one page: change sites; the bounded context and neighbours, each with the reason it is included (dependency or test collaborator); a functional description; invariants and contracts; blast radius; files in scope; files explicitly out of scope; tests to run; open questions; and the exact SHA it was built at, with when it goes stale. At release, `TEMPLATES/TASK_CARD.md` gains one optional line: "**Scout brief:** [link and SHA / not required: T3, or one module with a clear plan]".

## 3. The scout brief feeds the tier and the review

- **Risk tier (blast radius).** For [`PLAYBOOK.md` section 4](../coding/PLAYBOOK.md#4-risk-tiers-and-proportionate-gates), one sentence: "A scout brief's blast radius can raise a task's tier; it never lowers the tier set by the protected tier policy." The Scout lists every sensitive area the change sites and neighbours touch and proposes a tier. The lead decides. A neighbour in auth, money, customer data or CI makes the task T1 under the existing rule that unknown or mixed risk escalates.
- **Reviewer's coverage check.** For `AGENTS/combined-reviewer.md` and `AGENTS/independent-verifier.md`, one line: "Where the task has a scout brief, compare the frozen diff with it: a changed file outside its scope, an out-of-scope file touched, or a listed test not run is a finding the implementer must explain." This adds to the coverage check in [section 5](../coding/PLAYBOOK.md#5-intent-to-evidence-specification-discipline-inspired-by-spec-kit-no-installation), item 4. It does not replace it. The reviewer still reads the original task and the diff directly, as Freeze step 3 says, never only the scout brief.

## 4. Measure it, then keep or revert

Run scouting as a bounded experiment under [`OPERATIONS/LESSONS_AND_IMPROVEMENT.md`](../coding/OPERATIONS/LESSONS_AND_IMPROVEMENT.md#the-improvement-loop), not as a standing rule:

- **Trial.** The next eligible T1 and T2 changes in one project, with a limit on count and time set before the start.
- **Baseline.** Comparable changes made without scouting, in the same project and period where possible.
- **Three metrics** ([what to measure](../coding/OPERATIONS/LESSONS_AND_IMPROVEMENT.md#what-to-measure)): rework rounds to an accepted change; time from ready task to accepted change; cost, counting the Scout's run as well as the implementer's. Also record how many scout brief errors the implementers flagged.
- **Thresholds, agreed before the start.** Keep scouting if rework rounds or total cost (Scout included) falls, neither rises, quality does not fall, and the median time from ready task to accepted change rises by no more than 25%. Otherwise revert. The lead records these thresholds, or stricter ones, on the trial card before the first scouted task.
- **Decision.** The lead proposes keep, revert or more evidence against those thresholds; the DA challenges it. If it lowers review coverage or test scope, revert it whatever it saves. No numbers are claimed before the trial.

## 5. Optional helper: list test collaborators

`CONTROL/scripts/list_test_collaborators.py FILE ...` lists, for each given file, the test files that import it, and what else each of those tests imports. It reads Python imports and JavaScript and TypeScript imports with literal relative paths. It is read-only and writes nothing. It gives the Scout leads, not proof: it does not see run-time imports, fixtures or path aliases, and only direct imports count. Python tests are parsed; JavaScript and TypeScript results are literal import matches, syntax unchecked, and say so. It says "none found" only after a complete scan with no unreadable file and no unlistable folder. Exit 0 complete, 2 bad target, 3 incomplete: a test file could not be read or parsed, or a folder could not be listed; it then names each one and never says "none found". Its tests in `CONTROL/tests/test_list_test_collaborators.py` run it as a process and check every exit code and the absence of misleading text.

## Release follow-ups

These change released text, so they wait for the release and are listed here, not applied:

- `PLAYBOOK.md` section 6, Build step 2: the scouting sentence in item 1.
- `PLAYBOOK.md` section 4: the blast-radius sentence in item 3.
- `AGENTS/scout.md` and `TEMPLATES/SCOUT_BRIEF.md`: new, from this candidate.
- `AGENTS/implementer.md`: "Where the task has a scout brief, check it against the code at its SHA before coding, record the result, and flag each error to the lead."
- `AGENTS/combined-reviewer.md` and `AGENTS/independent-verifier.md`: the coverage line in item 3.
- `AGENTS/lead.md`: "Start the Scout for each task that needs a scout brief; store the scout brief with the task card; have it rebuilt when it goes stale."
- `TEMPLATES/TASK_CARD.md`: the optional scout brief line.
- `CONTROL/scripts/list_test_collaborators.py` and its tests.

Success: the trial's three metrics, against the baseline. Rollback: remove these lines and files; nothing else depends on them.

## Limits

- The scout brief is only as good as the Scout's reading. The implementer's check and the reviewer's coverage check catch some errors, not all.
- A Scout run costs tokens and time. For a small change it can cost more than it saves; that is why T3 and clear one-module changes skip it.
- "More than one module" assumes the project has modules. Where it has none, use "more than one component a reviewer would name separately".
- The helper only sees direct, literal imports in Python, JavaScript and TypeScript.
