# Recipe: durable memory and resume for any function (v0.3.0-rc.1)

| Field | Value |
|---|---|
| ID, revision, status | `durable-memory-and-resume`, v0.3.0-rc.1, candidate |
| Classification | missing |
| Classified by | missing |
| Checked by | missing |
| Record | missing |
| Status | draft-only |
| Owner, approver | The function lead agent; no human approval needed to keep memory, but memory never carries authority |
| Capabilities | `workspace.write` for the function's own memory folder; read access to the authoritative board and records |
| Policy pins | Common architecture v0.2 (status follows evidence; authoritative record per type); Coding playbook v6.10 (`OPERATIONS/DURABLE_MEMORY.md`) |

**First step: if Status says draft-only, prepare and show, and stop before any effect.**

## Outcome

Any agent in any function can stop, be summarised, restart or hand over without losing the goal, the next safe action or what has been verified, and without memory turning into a second, contradictory source of truth.

## When to use, and not

Use from the first working day of every function package (Executive, Finance, CX and the rest). Do not use memory to hold authority, budgets, credentials, customer personal data or another organisation's information: those live in their authoritative systems.

## Roles and reserved decisions

- Function lead agent: keeps the index and resume point current.
- Every agent: reads the index at start and reconciles before acting.
- Reserved to humans: anything memory might be tempted to record as a permission (spend, release, mandate). Memory may point to the authoritative record; it never replaces it.

## Steps

1. Create `memory/` in the function's private workspace with [`MEMORY_INDEX.md`](templates/MEMORY_INDEX.md) and [`RESUME_POINT.md`](templates/RESUME_POINT.md). Keep the index short enough to read at every start.
2. Store one durable fact per file, each with source, date verified and what it supersedes. Retire obsolete facts instead of appending contradictions. Where several writers share a file, write it only if it is unchanged since you read it; otherwise read it again, merge, and say so.
3. **At session start:** read the index, then reconcile it with the authoritative board, records and systems. Where memory and an authenticated source disagree, the source wins; fix the memory. Read only the fact files the task needs.
4. **Before stopping, summarising or handing over:** update the resume point: goal, next safe action, open work and its owner, what was verified and how, pending external results, open findings, blockers, and the next owner and due date for anything finished. The same rule applies: write the resume point only if it is unchanged since you read it; otherwise read it again, merge, and say so.
5. **After an incident or surprise:** record a lesson with [`LESSON_ENTRY.md`](templates/LESSON_ENTRY.md); a repeated failure becomes a check, test or rule change, not just a note. Where an agent acted on a wrong picture of the state, it may add an [`AGENT_EXPERIENCE_REPORT.md`](templates/AGENT_EXPERIENCE_REPORT.md): what it could see, what it believed, what was true, why it could not tell them apart, and an acceptance test. The report is linked, never merged into the technical cause, and only its lines marked verified count as fact.

## Acceptance evidence

A fresh agent given only the index and resume point can state the goal and next safe action, and finds no fact that contradicts the authoritative records. Spot-check monthly.

## Failure handling

Contradiction between memory and records: records win; correct memory and note the cause. Two instructions from one authorised person conflict, and the later one does not say it replaces the earlier: record an open question, follow the stricter one meanwhile, say so, and ask once; never settle it silently. Memory missing or stale: rebuild from the authoritative records before acting; never act on a resume point you cannot reconcile.

## Limits

A memory file is a hint, never a pass, a permission or evidence of completion. Evidence level: SPECIFIED.
