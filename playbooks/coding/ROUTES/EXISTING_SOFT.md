# Existing Soft route - preserve intended behaviour, change only what's authorised

Existing applications are *not* blank slates. Production behaviour, customer data and incumbent protections are valuable evidence. This route offers two scales; do not force a full compliance audit for a copy fix.

## Fast scoped change (normal route for an in-mandate task)

1. Record baseline commit and uncommitted work. Inspect only the affected paths, current behaviour, interfaces, tests and relevant downstream consumers.
2. Compare expected outcome with observed intended behaviour. Write the bug symptom, intended observable behaviour and negative regression case directly in the task card for ordinary changes. For material new behaviour or interacting components, use a linked feature spec with explicit requirements and existing contracts. Resolve only consequential ambiguity; block only that task if material owner intent is unknown. Do not silently invent a replacement product.
3. If the change adds or alters something a person sees, get its design agreed before building that part (`MASTER_PLAYBOOK.md`, section 5, "Design before code"). A repair that brings back the agreed look needs none.
4. Assign risk tier from impact, not file count. Characterise intended behaviour before a behaviour-risk change; distinguish existing bugs from contractual behaviour.
5. Implement the smallest fix with regression/negative proof. For material features, check requirement -> task -> acceptance evidence coverage before code and after the frozen change. Tier 1 gets separate DA and verifier; Tier 2 gets a fresh combined independent reviewer; Tier 3 is lightweight. Preserve baseline and exact frozen-state evidence. A narrow T1 security fix still does not require a full feature-spec document.
6. Use existing protected CI and release pipeline to auto-merge/deploy within standing authority. Check the real deployment. No routine owner clicks.

## Broad audit/remediation (only when scope justifies it)

**Phase A - read-only evidence.** Audit source, dependency/test behaviour, architecture and threats within safe boundaries. Write an observed reverse brief and evidence-grounded findings. Do not mutate production or begin broad remediation on the authority of an audit request.

**Phase B - decide mandate.** Triage `Fix now / Defer / Accept` with severity, proof and dependency order. Where existing owner ratification or mandate already covers an item, it proceeds. Where material intent, blast radius or new remediation programme is outside authority, request one authenticated scope decision. Neither a string in Markdown nor agent-authored 'approved' is permission. Other ready tasks continue.

**Phase C - scoped repair.** Characterisation-first where warranted. Derive only the necessary requirements from ratified intent, link them to existing remediation cards and independent proof, and check consistency before consequential coding. DA challenges the fix plan for T1 and new architectural assumptions; independent verifier checks original criteria at frozen SHA/tree, protected CI enforces the relevant tests. Preserve external contracts and behaviour that has not been approved for change.

**Phase D - independent acceptance and actual release.** Compare observed behaviour with the original accepted requirements, create bounded repairs for real gaps, and retain verifier evidence, DA critical findings, production smoke/read-back and owner digest. *This is not a mandatory human merge/deploy gate.* Within standing authority and functioning CI/CD, merge/deploy autonomously. For changes beyond authority, show the precise exception for owner consideration.

## Specific failure modes

- Never use `git reset`, `checkout`, `restore` or `stash` on a shared worktree to 'undo' a probe. Protect concurrent work; manually reverse a limited probe in a disposable checkout, or discard that disposable checkout only after proving it belongs to that task. Whoever made it discards it, at the end of the probe.
- A clean command exit may hide a failed command behind a pipe. Capture underlying exit codes.
- Do not bless an empty fixture, an unapplied mutation or a negative search with no positive control.
- After rebase, dependency or lockfile changes, re-run the applicable tests on the bytes being released; don't rely on pre-rebase browser evidence.
- When a change is message-only with the *same tree*, a reviewer may explicitly reuse technical verification evidence, subject to externally required commit-specific checks.

## Existing recurring spend is not invisible authority

Audit today's workflow triggers, matrix legs, billable runner-minutes, reruns, storage and external test/API calls before increasing automation. Preserve the established protected quality gates. Move heavy suites to a safe isolated runner or re-schedule them only when exact reviewed-state and branch protection rules remain valid. Budget alerts and daily billing visibility are required for paid automation.
