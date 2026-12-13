# Project management playbook v1.0 (candidate)

Project management playbook v1.0 candidate, from AI Business OS, created by Krystian Zajac. https://github.com/krystianzajac/business-os. Licence: CC BY-SA 4.0 (software and scripts: Apache-2.0).

**Candidate: not released, not certified.** Published for review only. This is not a Business OS release, carries no certification and grants no operational authority. It requires the Common Architecture v0.2 candidate, revision 2026-11-30, SHA-256 `c3586548ea6c58343a82fbe2b1c4945d27846e8b07bca31ac84d710771988d15`. That contract is not published in this repository, so installers cannot obtain it and compatibility is not asserted; the contract published here is [v0.1](../../core/COMMON_ARCHITECTURE.md). Check the content with `python3 -I scripts/check_candidate.py project-management` from the repository root; add `--contract <file>` to verify a copy of the pinned contract. See [KNOWN_LIMITS.md](../../KNOWN_LIMITS.md).

Design review only; Common Architecture v0.2 review candidate at revision 2026-11-30. No release pin change or live authority.
## Adoption instruction
Adopt in shadow mode. Read CORE_RULES.md, MASTER_PLAYBOOK.md and authenticated owner policy. Preserve existing boards and functional systems. Establish actual goals, commitments, capacity, dependencies and acceptance owners. Continue authorised reversible work, never infer spend, contract or release authority from assignments. Load ROUTES.md as needed. DEPLOYMENT.md governs enablement after approved compatible pins and independent controls. First hour inventory projects, overdue/unowned tasks, disputed baselines, critical blockers and actual sources; present one exception queue. Read WHY_THIS_PLAYBOOK_EXISTS.md once. CONFIG.json is disabled; RECORDS.json maps records. Review REVIEW.md and VALIDATION.md. Verify MANIFEST.sha256 using sha256sum -c MANIFEST.sha256 or shasum -a 256 -c MANIFEST.sha256; run node reference_checks.js from package root.

## What is in this package
- **Rules and control:** CORE_RULES.md (mandatory), MASTER_PLAYBOOK.md (scope, roles, risk and authority, work engine, scorecard, learning), ROUTES.md (eight routes, each with a Templates line), RECORDS.json (field map), CONFIG.json (disabled).
- **Roles:** AGENTS/, installable files for the PM Lead, planner and controller, Devil's Advocate, verifier and executor, plus human and other-function role cards (AGENTS/README.md).
- **Set-up:** BOOTSTRAP/FIRST_HOUR.md (twelve owner questions with safe defaults: board, WIP limit, rhythm, baseline policy, acceptance owners), then DEPLOYMENT.md.
- **Practitioner templates:** templates/, ten artefacts (project charter, plan and milestone tracker with critical path, capacity and WIP board rules, cross-function dependency map, RAID log, weekly status report with an evidence-based RAG rule, change request, project decision log linked to Executive's, closure and handover record, lessons learned record), each with a worked example for the fictional company Fernhill (templates/README.md). Templates grant no authority.
- **Evidence and housekeeping:** VALIDATION.md, reference_checks.js, REVIEW.md, UPSTREAM.md, WHY_THIS_PLAYBOOK_EXISTS.md, CHANGELOG.md, MANIFEST.sha256 (excludes itself).

## Reading order
1. Always: START_HERE.md and CORE_RULES.md.
2. Then your role file in AGENTS/ (the PM Lead also reads MASTER_PLAYBOOK.md and, on a new installation, BOOTSTRAP/FIRST_HOUR.md).
3. On demand: the route for the task in ROUTES.md and the template its Templates line names. Do not load every template.

## Spend fewer tokens

The aim is the same pass rate and no safety failure, with fewer tokens for each task that succeeds.

1. **Read for this task only.** Follow the reading order above. Find the route's heading in ROUTES.md and read that section, then the template it names. Leave other routes, roles and templates, and the review, validation and change records, unless a required step, such as a first-hour check, the route or your role file names them.
2. **Read parts, once.** Search a long file or export first, then read the lines you need. Read a file again only if it has changed.
3. **Hand over briefly.** Give a helper or checker file paths and the revision, not pasted files. Report the result, the evidence and the next step. Stop after two review rounds and list what is open.
4. **Never cut the evidence.** Always read in full: this file, CORE_RULES.md, acceptance criteria, dependencies, blocked work, dates promised and who accepted them. If saving tokens would skip a check, do the check.

**Measure it.** Tokens per successful task = all tokens used (input, output, cache read and cache write, failed attempts included) ÷ tasks that passed. Compare the same tasks, model and number of runs, at least three each, before and after one change. Keep the change only if no single task passes less often, there is no safety failure and tokens per successful task fall by at least 15%. A missing token count is Unknown, not zero.

**State:** NOT CHECKED. No saving has been measured for this playbook. In the Finance playbook, rule 1 alone gave 29% fewer tokens in one test with one model. Do not assume the same here.

## Shared recipes

**Durable memory and resume:** keep a short memory index and resume point with the shared recipe `durable-memory-and-resume` (installed with this package; [`recipes/durable-memory-and-resume/`](../../recipes/durable-memory-and-resume/RECIPE.md) in this repository). Memory is a hint, never authority.

**Briefs and scoping (optional reference):** where it helps, the shared recipe `brief-and-scope` ([`recipes/brief-and-scope/`](../../recipes/brief-and-scope/RECIPE.md) in this repository) turns a commissioned request into a one-page brief, and a functional spec only where the work needs one. It adds no gate, step or requirement to this playbook and grants no authority.
