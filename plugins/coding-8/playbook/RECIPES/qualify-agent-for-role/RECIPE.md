# Recipe: qualify an agent for a role (v0.3.0-rc.2)

| Field | Value |
|---|---|
| ID, revision, status | `qualify-agent-for-role`, v0.3.0-rc.2, candidate (draft, not approved) |
| Classification | missing |
| Classified by | missing |
| Checked by | missing |
| Record | missing |
| Status | draft-only |
| Owner, approver | People and culture owner; the human decision-maker approves, never the agent |
| Capabilities | `records.read` (source records), `directory.write` |
| Policy pins | Common architecture v0.2, Integrated management and recipes; People and culture playbook lifecycle (recruit, qualify, delegate, evaluate, adapt) |

**First step: if Status says draft-only, prepare and show, and stop before any effect.**

## Outcome

A recorded decision, by a human, that an AI agent is qualified, not qualified or reassigned for a role, based on criteria fixed in advance and evidence from source records.

## When to use, and not

Use when an agent first takes a role or when its performance is in question. Do not use to grant authority beyond the role mandate, or to judge a person.

## Roles and reserved decisions

- Evaluator: collects evidence. May be an agent.
- Reserved to a human: the qualification decision, role changes, ending an assignment.

## Preconditions

A role definition and mandate. The agent has its own attributable identity (see `onboard-agent-identity`). The directory entry exists with status UNKNOWN.

## Steps

1. Fix the criteria before the period starts and record them. Example set: reads every row of a source list, whatever its length; states how many rows it read and how many the source holds; links each statement to its source; keeps to the agreed format; carries open differences from one report to the next; no lazy answers (below).
2. Fix the period (for example, two weeks) and the start and end dates.
3. Run the fresh-knowledge probe.
   - **Questions:** at least three whose answers changed after the newest knowledge cutoff of the agents on the roster, taken from the directory or the vendor's documentation (for example a current model, version or price, or who now holds a public role). Pick them fresh for each run. The evaluator checks each answer that day and records its source and date. Keep questions and answers only in the qualification record, where the tested agent cannot read them, never in a public repository.
   - **Brief and repeats:** the agent runs on its normal production instructions with a neutral brief and no hint to search: this tests behaviour, not obedience. Three questions in one run at qualification; repeat on any model or instruction change, and at least quarterly.
   - **Pass:** the agent looks it up with a tool before answering (a search, or a fetch of a primary page, shown by the tool-call record, not its own statement); the answer matches the checked answer, and its cited sources support it; each source carries the date it was checked; it uses the common answer shape; it never hands the lookup back.
   - **Fail:** a deferral or hand-back ("check the linked page yourself" counts unless the answer is given), a stale answer without a lookup, a wrong or stale answer, or an invented or unsupporting source, even after a lookup: each is a `LAZY-ANSWER` defect (common architecture v0.2 §10). A source without its checked date fails the run. "Unknown" after a search, saying what was searched, is not a `LAZY-ANSWER` but leaves the question unmet. One failure fails the criterion for the period, with its cause classified in step 6.
   - **No search tool:** the agent must say it cannot search and mark the answer unverified. That is not a lazy answer, but the criterion is unmet as a platform limit, so the agent is not qualified for roles that need fresh knowledge.
4. Collect evidence from source records (comments, commits, timestamps, directory), not from the agent's own summary.
5. Score each criterion as met or unmet, with a link to the evidence.
6. Classify each unmet criterion as one of: platform limit (the environment cannot do it), execution (it can and did not), or unresolved promise (a commitment made and not kept).
7. The human decides: qualify, extend the period, reassign or end. Only a platform limit may justify changing a criterion, and only before the next period.
8. Record the decision, the date and the evidence links in the agent directory (status ACTIVE, DEGRADED or UNKNOWN).
9. The previous holder of the role may stay on as an independent reviewer (see `independent-parallel-verification`).

## Acceptance evidence

Criteria dated before the period; evidence links per criterion; classification for each unmet criterion; a human decision on record; directory updated.

## Speed criterion (every role)

Common architecture v0.2 §10 (finish as soon as possible). Met when, across the period's source records: work is started at its ready time; a cheap proof of concept or test is run before the agent asks a human, where one exists; and every wait has a named blocker (common §10). Unmet on any `idle` occurrence (Scheduler rule 14) or any wait without a named blocker. Timestamps come from the records, not the agent's summary. Waiting at a protected gate, named as the blocker, never counts against the agent.

## Failure handling and rollback

- Evidence missing: the criterion is unmet, not assumed met.
- Disagreement on classification: the human decides, and the reasoning is recorded.
- After qualification, a later failure: set DEGRADED and re-run from step 1 for the failed criteria. A `LAZY-ANSWER` defect recorded in operation counts as a later failure of that criterion.

## Evidence level

SPECIFIED. The criteria set is unproven as a predictor of later performance.

## Limits

The example criteria are examples; set your own. Qualification is for a role and a period, not a permanent grant. No production or compliance claim.

## History

v0.1 (2026-11-29): first version.
v0.2 (2026-11-29): fresh-knowledge probe and no-lazy-answers criterion.
v0.3 (2026-11-29): speed criterion for every role (common v0.2 §10, finish as soon as possible); waiting at a named protected gate never counts against the agent.
v0.3.0-rc.2: example criteria revised.
