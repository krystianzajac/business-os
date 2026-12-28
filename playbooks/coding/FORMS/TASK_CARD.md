# Task - [stable ID and short outcome]

**Authoritative source:** [authenticated owner instruction / ratified brief / current policy / board reference]
**Risk tier:** [T1 / T2 / T3; based on actual effect, not effort or specification length]
**Outcome and boundary:** [one observable result, unchanged behaviour, explicit non-goals]
**Acceptance examples:** [positive behaviour and a meaningful negative/failure/regression case, or why N/A]
**Design (anything a person sees):** [link and version, agreed by, date, where the yes can be read / NOT AGREED: only mock-ups to choose from, the visible part is not built / none needed: nothing visible, or which agreed design it uses unchanged]. Also: where you looked for an existing or ongoing design (this product, other products, teams, design systems) and what the owner answered
**Requirement links:** [optional IDs from existing spec/brief; otherwise the outcome above is enough]
**Evidence expected:** [real test, independent probe, UI journey or config read-back]
**Technical plan / dependencies:** [short plan or linked ADR; predecessor and unique writer worktree]
**Scout brief:** [link and SHA / not required: T3, or one module with a clear plan]
**Cumulative budget:** [attempt/time/cost cap stored outside model session]
**Assumptions needing resolution:** [none / in-mandate decision / specific owner exception]

**State:** READY / RUNNING / FAILED / LIMIT_REACHED / PAUSED / BLOCKED / VERIFIED / RELEASE_NOT_ENFORCED
**Frozen SHA/tree:** [...]
**Reviewer and independent proof:** [direct evidence links, requirements still uncovered if any]
**Required CI/release:** [real trusted check/deployment link or NOT ENFORCED; for the first plan of a release in stages, the link to the page for the live stage and its owner (`MASTER_PLAYBOOK.md`, section 6, step 6)]
**Next event/action:** [single concise next step; for BLOCKED, what only the owner can do]

For small work this card is the entire specification. For material ambiguous features, reference `FORMS/FEATURE_SPEC.md` only if needed. Never duplicate this task into a new `tasks.md` tracker or change acceptance criteria to manufacture a PASS. A requirements-coverage statement is not release authority.

**Agent brief lines.** Every brief that can write temporary files carries: "Use `<scratch>/<your-agent-name>/` for every temporary file; never write at the scratch root." Any clean-up line names the exact path that the lead made with `scratch_dir.py make` and printed into the brief, never "your scratch folder", and the worker removes only that path (`scratch_dir.py remove`). Every brief carries: "Start no agent and wake none; ask the lead." The one exception is the scheduled patrol of the Devil's Advocate, which the scheduler starts without a brief from the lead. Any task about timing or load carries: "Every load experiment goes through the heavy-job queue." A brief for a test that writes names the upper bound of its data and the limit set in the tool itself (`OPERATIONS/DISK.md`, point 1). See `AGENTS/lead.md` and `OPERATIONS/DISK.md`. **Test lines in every brief:** run the affected tests and every source-guard test (a test that reads the source to enforce a rule) locally; the full suite runs in CI; merge only on green. The full suite is then a CI-only entry in the list of convention 8, and it still needs an explicit `success` on the reviewed commit. A release still needs a full run on the exact commit (`CONTROL/RELEASE_ENFORCEMENT.md`, S9). Check: the brief names the three parts and lists the source-guard tests; a source-guard test missing from the local run is a finding.

**Cost delta (only when relevant):** New/changed paid runners, CI triggers/matrix legs, metered APIs or storage? [none / estimated additional cost per run, week, cycle based on observed frequencies; source and spending-envelope reference]. No new document is needed for a no-cost ordinary fix.
