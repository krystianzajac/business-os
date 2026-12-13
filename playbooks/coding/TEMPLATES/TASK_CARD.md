# Task - [stable ID and short outcome]

**Authoritative source:** [authenticated owner instruction / ratified brief / current policy / board reference]
**Risk tier:** [T1 / T2 / T3; based on actual effect, not effort or specification length]
**Outcome and boundary:** [one observable result, unchanged behaviour, explicit non-goals]
**Acceptance examples:** [positive behaviour and a meaningful negative/failure/regression case, or why N/A]
**Requirement links:** [optional IDs from existing spec/brief; otherwise the outcome above is enough]
**Evidence expected:** [real test, independent probe, UI journey or config read-back]
**Technical plan / dependencies:** [short plan or linked ADR; predecessor and unique writer worktree]
**Scout brief:** [link and SHA / not required: T3, or one module with a clear plan]
**Cumulative budget:** [attempt/time/cost cap stored outside model session]
**Assumptions needing resolution:** [none / in-mandate decision / specific owner exception]

**State:** READY / RUNNING / FAILED / LIMIT_REACHED / PAUSED / BLOCKED / VERIFIED / RELEASE_NOT_ENFORCED
**Frozen SHA/tree:** [...]
**Reviewer and independent proof:** [direct evidence links, requirements still uncovered if any]
**Required CI/release:** [real trusted check/deployment link or NOT ENFORCED]
**Next event/action:** [single concise next step]

For small work this card is the entire specification. For material ambiguous features, reference `TEMPLATES/FEATURE_SPEC.md` only if needed. Never duplicate this task into a new `tasks.md` tracker or change acceptance criteria to manufacture a PASS. A requirements-coverage statement is not release authority.

**Agent brief lines.** Every brief that can write temporary files carries: "Use `<scratch>/<your-agent-name>/` for every temporary file; never write at the scratch root." Any task about timing or load carries: "Every load experiment goes through the heavy-job queue." See `AGENTS/lead.md` and `OPERATIONS/DISK.md`.

**Cost delta (only when relevant):** New/changed paid runners, CI triggers/matrix legs, metered APIs or storage? [none / estimated additional cost per run, week, cycle based on observed frequencies; source and spending-envelope reference]. No new document is needed for a no-cost ordinary fix.
