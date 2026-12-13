# Project management playbook v1.0.0-rc.1 (candidate)

Project management playbook v1.0.0-rc.1, from AI Business OS, created by Krystian Zajac. https://github.com/krystianzajac/business-os. Licence: CC BY-SA 4.0 (software and scripts: Apache-2.0).

**Candidate: not released, not certified.** Published for review only. This is not a Business OS release, carries no certification and grants no operational authority. It requires the Common Architecture v0.2 candidate, revision 2026-11-30, SHA-256 `c3586548ea6c58343a82fbe2b1c4945d27846e8b07bca31ac84d710771988d15`. That contract is not published in this repository, so installers cannot obtain it and compatibility is not asserted; the contract published here is [v0.1](../../core/COMMON_ARCHITECTURE.md). Check the content with `python3 -I scripts/check_candidate.py project-management` from the repository root; add `--contract <file>` to verify a copy of the pinned contract. See [KNOWN_LIMITS.md](../../KNOWN_LIMITS.md).

Design review only; Common Architecture v0.2 review candidate at revision 2026-11-30. No release pin change or live authority.
## Adoption instruction
Adopt in shadow mode. Read CORE_RULES.md, MASTER_PLAYBOOK.md and authenticated owner policy. Preserve existing boards and functional systems. Establish actual goals, commitments, capacity, dependencies and acceptance owners. Continue authorised reversible work, never infer spend, contract or release authority from assignments. Load ROUTES.md as needed. DEPLOYMENT.md governs enablement after approved compatible pins and independent controls. First hour inventory projects, overdue/unowned tasks, disputed baselines, critical blockers and actual sources; present one exception queue. Read WHY_THIS_PLAYBOOK_EXISTS.md once. CONFIG.json is disabled; RECORDS.json maps records. Review REVIEW.md and VALIDATION.md. Verify MANIFEST.sha256 using sha256sum -c MANIFEST.sha256 or shasum -a 256 -c MANIFEST.sha256; run node reference_checks.js from package root.

## What is in this package
- **Rules and control:** CORE_RULES.md (mandatory), MASTER_PLAYBOOK.md (scope, roles, risk and authority, work engine, scorecard, learning), ROUTES.md (ten routes, each with a Templates line), RECORDS.json (field map), CONFIG.json (disabled).
- **Roles:** AGENTS/, installable files for the PM Lead, planner and controller, Devil's Advocate, verifier and executor, plus human and other-function role cards (AGENTS/README.md).
- **Set-up:** BOOTSTRAP/FIRST_HOUR.md (twelve owner questions with safe defaults: board, WIP limit, rhythm, baseline policy, acceptance owners), then DEPLOYMENT.md.
- **Practitioner templates:** templates/, eleven artefacts (project charter, plan and milestone tracker with critical path, capacity and WIP board rules, cross-function dependency map, RAID log, weekly status report with an evidence-based RAG rule, change request, project decision log linked to Executive's, closure and handover record, lessons learned record, customer delivery pack), each with a worked example for the fictional company Fernhill (templates/README.md). Templates grant no authority.
- **Evidence and housekeeping:** VALIDATION.md, reference_checks.js, REVIEW.md, UPSTREAM.md, WHY_THIS_PLAYBOOK_EXISTS.md, CHANGELOG.md, MANIFEST.sha256 (excludes itself).

## Reading order
1. Always: START_HERE.md and CORE_RULES.md.
2. Then your role file in AGENTS/ (the PM Lead also reads MASTER_PLAYBOOK.md and, on a new installation, BOOTSTRAP/FIRST_HOUR.md).
3. On demand: the route for the task in ROUTES.md and the template its Templates line names. Do not load every template.

**Durable memory and resume:** keep a short memory index and resume point with the shared recipe `durable-memory-and-resume` (installed with this package; [`recipes/durable-memory-and-resume/`](../../recipes/durable-memory-and-resume/RECIPE.md) in this repository). Memory is a hint, never authority.

**Briefs and scoping (optional reference):** where it helps, the shared recipe `brief-and-scope` ([`recipes/brief-and-scope/`](../../recipes/brief-and-scope/RECIPE.md) in this repository) turns a commissioned request into a one-page brief, and a functional spec only where the work needs one. It adds no gate, step or requirement to this playbook and grants no authority.

**Versioning:** this playbook and the documents you build with it (SOPs, processes, policies, templates) follow one scheme, MAJOR.MINOR.PATCH, with drafts marked `-rc.N`; see the shared [versioning recipe](../../recipes/versioning/RECIPE.md) and [`core/VERSIONING.md`](../../core/VERSIONING.md).
