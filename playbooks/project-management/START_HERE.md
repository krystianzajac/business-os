# Project management playbook v1.0.0

Project management playbook v1.0.0, from AI Business OS, created by Krystian Zajac. https://github.com/krystianzajac/business-os. Licence: CC BY-SA 4.0 (software and scripts: Apache-2.0).

**Release 1.0.0, tag `project-management-v1.0.0`. Not certified.** This release is the text of the playbook. It grants no operational authority, and every route starts switched off or in shadow mode. No agent acceptance test or live integration has been passed. Codex, an AI reviewer, reviewed the text while it was being prepared (see VALIDATION.md), but no qualified expert has checked the content. It requires the Common Architecture v0.2, revision 2026-11-30, SHA-256 `c3586548ea6c58343a82fbe2b1c4945d27846e8b07bca31ac84d710771988d15`. That contract is still a candidate and is not in the download: [read it in the repository](https://github.com/krystianzajac/business-os/blob/project-management-v1.0.0/core/v0.2-candidate/COMMON_ARCHITECTURE.md). Compatibility is not asserted. See [KNOWN_LIMITS.md](https://github.com/krystianzajac/business-os/blob/project-management-v1.0.0/KNOWN_LIMITS.md).

**Links in this playbook** are written for the repository. In the ZIP, open a linked recipe in the `recipes/` folder beside this file. Any other link that leaves this playbook opens only in the [repository at this release](https://github.com/krystianzajac/business-os/tree/project-management-v1.0.0).

## Not met at 1.0.0

This playbook set the conditions and limits below for its own release, adoption or live use. The conditions are not met, except for a check marked as done in its row, and the limits still apply. On 13 December 2026 the founder of AI Business OS decided to release the text anyway. **Every condition must be met before live use.** Where one says "release" or "adoption", it now applies before live use.

| Condition or limit, word for word | Where |
|---|---|
| "v0.2 adoption requires central approval, compatible pin and receiver testing, preservation of stronger controls, rollback to prior approved configuration without stale revocations." | UPSTREAM.md |
| "No release pin change or live authority." | this page |
| "Adopt in shadow mode." | this page |
| "DEPLOYMENT.md governs enablement after approved compatible pins and independent controls." | this page |
| "Manual disclosure review before publication." | VALIDATION.md (an AI disclosure review is done; a manual one is still pending, so this is not met) |
| "2 Architecture PASS design, adoption BLOCKED" | VALIDATION.md |
| "3 Operating PASS specified, scheduler BLOCKED" | VALIDATION.md |
| "4 Routes PASS specified, enforcement BLOCKED" | VALIDATION.md |
| "6 POLICY_MODEL execution recorded below, agent/live BLOCKED" | VALIDATION.md |
| "7 design review PASS author-led, independent review BLOCKED" | VALIDATION.md |
| "8 GitHub draft PR and CI to verify, release BLOCKED." | VALIDATION.md |
| "A16 and A17 not run." | VALIDATION.md |
| "live boundaries, holds, contact slots and reservations remain untested." | VALIDATION.md |
| "No production readiness claim." | VALIDATION.md |

Design review only; Common Architecture v0.2 review candidate at revision 2026-11-30. No release pin change or live authority.
## How we work

These four principles apply to all work under this playbook. They never override a safety rule or an approval.

- 🐸 **Boiling Frog Protocol: stay focused.** Compare the work with the last plan the owner approved, not with last week. Report slow drift before it becomes a crisis.
- ✂️ **Ruthless Simplicity Protocol: keep it simple.** Delete or simplify before you add. Never remove a safeguard to make something simpler.
- 🏀 **Ball Non-Dropping Protocol: never drop a ball.** Give every commitment an owner and a date. Say at once when it is late or blocked.
- **Kitchen Council: decide better together.** For a decision that is hard or costly to reverse, ask for independent views before anyone sees the others, and keep the disagreements. The owner decides, not the council.

## Adoption instruction
Adopt in shadow mode. Read CORE_RULES.md, MASTER_PLAYBOOK.md and authenticated owner policy. Preserve existing boards and functional systems. Establish actual goals, commitments, capacity, dependencies and acceptance owners. Continue authorised reversible work, never infer spend, contract or release authority from assignments. Load ROUTES.md as needed. DEPLOYMENT.md governs enablement after approved compatible pins and independent controls. First hour inventory projects, overdue/unowned tasks, disputed baselines, critical blockers and actual sources; present one exception queue. Read WHY_THIS_PLAYBOOK_EXISTS.md once. CONFIG.json is disabled; RECORDS.json maps records. Review VALIDATION.md. Verify MANIFEST.sha256 using sha256sum -c MANIFEST.sha256 or shasum -a 256 -c MANIFEST.sha256; run node reference_checks.js from package root.

This checks the playbook's own files. To check the recipe files in the ZIP too, run `grep '  recipes/' SOURCE.txt | sed 's/^ *//' | shasum -a 256 -c -` (Linux: end with `sha256sum -c -`).

## What is in this package
- **Rules and control:** CORE_RULES.md (mandatory), MASTER_PLAYBOOK.md (scope, roles, risk and authority, work engine, scorecard, learning), ROUTES.md (ten routes, each with a Templates line), RECORDS.json (field map), CONFIG.json (disabled).
- **Roles:** AGENTS/, installable files for the PM Lead, planner and controller, Devil's Advocate, verifier and executor, plus human and other-function role cards (AGENTS/README.md).
- **Set-up:** BOOTSTRAP/FIRST_HOUR.md (twelve owner questions with safe defaults: board, WIP limit, rhythm, baseline policy, acceptance owners), then DEPLOYMENT.md.
- **Practitioner templates:** templates/, eleven artefacts (project charter, plan and milestone tracker with critical path, capacity and WIP board rules, cross-function dependency map, RAID log, weekly status report with an evidence-based RAG rule, change request, project decision log linked to Executive's, closure and handover record, lessons learned record, customer delivery pack), each with a worked example for the fictional company Fernhill (templates/README.md). Templates grant no authority.
- **Evidence and housekeeping:** VALIDATION.md, reference_checks.js, UPSTREAM.md, WHY_THIS_PLAYBOOK_EXISTS.md, CHANGELOG.md, MANIFEST.sha256 (excludes itself).

## Reading order
1. Always: START_HERE.md and CORE_RULES.md.
2. Then your role file in AGENTS/ (the PM Lead also reads MASTER_PLAYBOOK.md and, on a new installation, BOOTSTRAP/FIRST_HOUR.md).
3. On demand: the route for the task in ROUTES.md and the template its Templates line names. Do not load every template.

## Recipes in this playbook

A recipe is a step-by-step procedure that several playbooks share. The release ZIP holds an unchanged copy of each one below, in `recipes/` beside this file. **All of them are drafts, and no independent check of them is recorded yet. Prepare and show, and stop before any effect.** Being in this release approves none of them.

| Recipe | Use it when | Version and status | In the ZIP | Use it for |
|---|---|---|---|---|
| [brief-and-scope](../../recipes/brief-and-scope/RECIPE.md) | Someone commissions work and it needs a one-page brief | v0.2.0-rc.1, candidate | `recipes/brief-and-scope/RECIPE.md` | Draft only: prepare and show |
| [durable-memory-and-resume](../../recipes/durable-memory-and-resume/RECIPE.md) | An agent must stop, hand over and carry on without losing its place | v0.3.0-rc.1, candidate | `recipes/durable-memory-and-resume/RECIPE.md` | Draft only: prepare and show |
| [versioning](../../recipes/versioning/RECIPE.md) | You change a document that the business relies on more than once | v0.1.0-rc.1, candidate | `recipes/versioning/RECIPE.md` | Draft only: prepare and show |

The ZIP also has `register-recurring-responsibility` (named by a recipe above; draft only: prepare and show) and the recipe contract, `recipes/recipe-contract/CONTRACT.md`, which holds the rules every recipe follows. `register-recurring-responsibility` names a Scheduler candidate and a defaults catalogue that are not published; the states that its step 6 needs are in its `templates/OCCURRENCE_RECORD.md`.

**Durable memory and resume:** keep a short memory index and resume point with the shared recipe `durable-memory-and-resume` ([`recipes/durable-memory-and-resume/`](../../recipes/durable-memory-and-resume/RECIPE.md)). Memory is a hint, never authority.

**Briefs and scoping (optional reference):** where it helps, the shared recipe `brief-and-scope` ([`recipes/brief-and-scope/`](../../recipes/brief-and-scope/RECIPE.md)) turns a commissioned request into a one-page brief, and a functional spec only where the work needs one. It adds no gate, step or requirement to this playbook and grants no authority.

**Versioning:** this playbook and the documents you build with it (SOPs, processes, policies, templates) follow one scheme, MAJOR.MINOR.PATCH, with drafts marked `-rc.N`; see the shared [versioning recipe](../../recipes/versioning/RECIPE.md) and [`core/VERSIONING.md`](https://github.com/krystianzajac/business-os/blob/project-management-v1.0.0/core/VERSIONING.md).
