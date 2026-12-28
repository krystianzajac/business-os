# New Soft route - build a new product without losing owner intent

## When to use

New service, application, substantial independent module or product with no behaviour worth preserving. Do not apply this route simply because a brownfield codebase lacks documentation.

## Foundation stage: brief before code

1. Recover the owner's actual idea, use cases, constraints, stakeholders and existing decisions. Draft `FORMS/PRODUCT_BRIEF.md` only for missing requirements, separating observable WHAT/WHY from technical HOW. Mark facts, assumptions, negative cases and non-goals; do not fill ambiguity with domain-specific assumptions.
2. **DA challenges the brief before implementation:** user journeys, alternatives, market assumptions, data/permissions, integrations, failure paths, operational cost, trust boundaries, tests, observability and reversibility. Write an objections log with evidence and options.
3. Refine the brief and present *one* concise owner ratification decision when new product direction genuinely needs it. Once ratified, standing authority covers architecture, ordinary technical design decisions, implementation and release within the brief. If there is already a trusted mandate encompassing the project and its requirements, reuse it instead of demanding another approval ritual.
4. Lead chooses technical HOW only after the intent is clear, then proposes the minimum viable foundation and dependency graph. DA challenges it against the authorised brief, including contradictions and omitted failure paths, before high-risk coding. Do not treat every infrastructure choice as an owner checkpoint. Protected production IAM, major new spend and materially different product behaviour still require separate authority.
5. **Design what people will see, and get it agreed, before building it:** the main journey and its screens first (`MASTER_PLAYBOOK.md`, section 5, "Design before code"). The agent makes the design or asks for one. This is an owner checkpoint, unless the owner named someone else for it. Work that nobody sees goes on meanwhile.
6. Produce lean work items with measurable acceptance criteria, including negative cases and required independent proofs; select the strictest tier. For substantial, ambiguous or cross-component features, derive `FORMS/FEATURE_SPEC.md` as a short feature-specific WHAT/WHY with requirement -> existing board task -> expected proof links. For ordinary slices, put this information directly in the task card. DA checks spec/design/tasks consistency without creating a second backlog. Avoid over-planning the entire application when a short critical-path slice is executable.

## Build and release

- Implement a demonstrably usable vertical slice early, its visible part from the agreed design. TDD or another suitable test-first characterisation approach for risky behaviour. Compare each finished slice against the accepted outcomes, not just tests the implementer happened to write. Add bounded gap tasks for missed requirements; do not silently rewrite original intent. No speculative feature sprawl.
- One writer per worktree, removed when its task closes. Lead may freeze commits, but not implement functionality it will then approve.
- For T1, distinct DA and verifier, original criteria, protected CI. For ordinary T2 pages and features, one combined independent reviewer and required CI; the permanent DA still inspects architecture and aggregated cross-slice issues. T3 is lightweight.
- UI tasks: keep only the last run's screenshots and those a finding cites; use real browser screenshots and verify navigation, accessibility, responsiveness, error paths and acceptance flows. Low-risk cosmetic slices may receive post-deploy screenshot review if the deployment is observable and reversible; do not use this for login, payments or tenant isolation.
- Merge/deploy autonomously only through the repository's actual trusted protected pipeline and within the mandate. Confirm the shipped revision, smoke checks, monitoring and rollback/read-back. Do not invent credentials or pretend a PR is deployed.
- Maintain one visible owner status board; surface product questions only where assumptions would materially change what is being built.

## Done

Feature works against original criteria, negative tests and protections; evidence is pinned to exact tree/SHA; relevant reviewer findings are resolved; release is verified if claimed; task agents retire and the next ready item starts. `READY_FOR_OWNER_DECISION` applies only to truly new/out-of-mandate scope, not routine merges.

## Resource budget from the first vertical slice

Inventory hosted CI, browser-test shards, staging/previews, storage and AI APIs before the unattended loop begins. Get one owner-approved cycle envelope and actual billing visibility. Default to a small, safe CI graph, monitor the total billed minutes across parallel jobs and grow only when the accepted throughput justifies the recurring charge. Full release gates remain compulsory.
