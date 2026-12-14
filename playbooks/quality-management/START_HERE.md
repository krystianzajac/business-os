# Quality management playbook v1.0.0

Quality management playbook v1.0.0, from AI Business OS, created by Krystian Zajac. https://github.com/krystianzajac/business-os. Licence: CC BY-SA 4.0 (software and scripts: Apache-2.0).

**Release 1.0.0, tag `quality-management-v1.0.0`. Not certified.** This release is the text of the playbook. It grants no operational authority, and every route starts switched off or in shadow mode. No agent acceptance test or live integration has been passed. Codex, an AI reviewer, reviewed the text while it was being prepared (see VALIDATION.md), but no qualified expert has checked the content. It requires the Common Architecture v0.2, revision 2026-11-30, SHA-256 `c3586548ea6c58343a82fbe2b1c4945d27846e8b07bca31ac84d710771988d15`. That contract is still a candidate and is not in the download: [read it in the repository](https://github.com/krystianzajac/business-os/blob/quality-management-v1.0.0/core/v0.2-candidate/COMMON_ARCHITECTURE.md). Compatibility is not asserted. See [KNOWN_LIMITS.md](https://github.com/krystianzajac/business-os/blob/quality-management-v1.0.0/KNOWN_LIMITS.md).

**Links in this playbook** are written for the repository. In the ZIP, open a linked recipe in the `recipes/` folder beside this file. Any other link that leaves this playbook opens only in the [repository at this release](https://github.com/krystianzajac/business-os/tree/quality-management-v1.0.0).

## Not met at 1.0.0

This playbook set the conditions and limits below for its own release, adoption or live use. The conditions are not met, except for a check marked as done in its row, and the limits still apply. On 13 December 2026 the founder of AI Business OS decided to release the text anyway. **Every condition must be met before live use.** Where one says "release" or "adoption", it now applies before live use.

| Condition or limit, word for word | Where |
|---|---|
| "Before any release, reconcile this package with the adopted contract and pin that; keep any stronger existing control." | COMMON_PIN.md |
| "Do not install or deploy from this draft." | this page |
| "At the November 2026 review: no release or deployment permitted. The owner decided on 13 December 2026 to release the text as 1.0.0 with the unmet conditions listed; live use is still not permitted until they are met." | VALIDATION.md |
| "Adopt the Quality module only after central approval and reconciliation of the common baseline." | this page |
| "Do not enable business writes before approved common pin and authenticated local policy." | DEPLOYMENT.md |
| "No live deployment on this dependency." | MASTER_PLAYBOOK.md |
| "Begin in shadow mode and enable each route only through authenticated authority and demonstrated controls." | this page |
| "All live writes disabled initially." | MASTER_PLAYBOOK.md |
| "central independent review outstanding." | VALIDATION.md |
| "AGENT_ACCEPTANCE and LIVE_INTEGRATION: NOT RUN" | VALIDATION.md |
| "actual cross-team implementation and central decisions on UQ-03/UQ-04 remain pending" | UPSTREAM.md |
| "Repository CI and actual candidate package check remain pending." | VALIDATION.md (done for 1.0.0: CI run and package check) |

27 November 2026, reconciled 28 November 2026 | Design review only | Common architecture v0.2 candidate, frozen at revision 2026-11-30 (section 10 read 30 November 2026, CHANGELOG)

> Adopt the Quality module only after central approval and reconciliation of the common baseline. Start with the existing QMS, processes, records and independent quality authority. Preserve stronger controls. Read CORE_RULES.md, MASTER_PLAYBOOK.md and the relevant route in ROUTES.md. Work proactively on approved quality outcomes, but never invent inspection evidence, grant yourself release authority or bypass holds. Begin in shadow mode and enable each route only through authenticated authority and demonstrated controls.

First hour: identify accountable quality human and independent escalation deputy; map existing QMS, ERP, service, engineering and audit sources; verify entity, legal obligations, hold and release ownership, current incidents, current specifications, calibration and access. Do not change live records. Establish the actual coverage and emergency path. Load the private profile from CONFIG.template.json in a private system (never commit populated values). Missing fields disable affected routes.

Read WHY_THIS_PLAYBOOK_EXISTS.md for rationale, DEPLOYMENT.md for rollout and recovery, RECORDS.md for handoffs and templates, VALIDATION.md for evidence and tests, UPSTREAM.md for central decisions. COMMON_PIN.md is the frozen candidate, not a released pin. Run node policy-model.js and node check-package.js from this directory with a supported Node runtime; neither uses live credentials. Do not install or deploy from this draft.

On every resume: check authenticated policy, identity, current work, holds, evidence revisions, outstanding actions and current leases. Retrieve only relevant route and approved specifications. Stop affected work if uncertain; continue unrelated safe work. A conversation is not an always-on QMS.

## How we work

These four principles apply to all work under this playbook. They never override a safety rule or an approval.

- 🐸 **Boiling Frog Protocol: stay focused.** Compare the work with the last plan the owner approved, not with last week. Report slow drift before it becomes a crisis.
- ✂️ **Ruthless Simplicity Protocol: keep it simple.** Delete or simplify before you add. Never remove a safeguard to make something simpler.
- 🏀 **Ball Non-Dropping Protocol: never drop a ball.** Give every commitment an owner and a date. Say at once when it is late or blocked.
- **Kitchen Council: decide better together.** For a decision that is hard or costly to reverse, ask for independent views before anyone sees the others, and keep the disagreements. The owner decides, not the council.

## What is in this package
- **Rules and control:** CORE_RULES.md (mandatory), MASTER_PLAYBOOK.md (roles, risk and autonomy, work engine, measures, learning), ROUTES.md (R01 to R10, each with a Templates line), RECORDS.md (record field sets, handover and action envelopes, and the interface table with other functions; this package has no separate CONTROL_AND_INTERFACES.md), CONFIG.template.json (inert).
- **Roles:** AGENTS/, installable files for the Quality Lead, QMS steward, Devil's Advocate, verifier and audit support and executor, plus human and other-function role cards (AGENTS/README.md). Hold lift, disposition, residual risk acceptance, recall scope, restart and CAPA closure are reserved to qualified humans.
- **Set-up:** BOOTSTRAP/FIRST_HOUR.md (twelve owner questions with safe defaults: what is controlled, qualified Quality owner and deputy, hold record location, last reversible step per route, document control system, audit cadence), then DEPLOYMENT.md.
- **Practitioner templates:** templates/, twelve artefacts (functional audit pack, product compliance and certification file, information security management readiness, NCR form, hold and release record implementing XFI-02, CAPA form with root cause worksheet, internal audit checklist mapped to ISO 9001 clauses, management review agenda and minutes, controlled document register and header, risk register and FMEA worksheet, supplier quality questionnaire, training and competence matrix), each with a worked example for the fictional company Fernhill (templates/README.md). Templates grant no authority, and clause maps are not a claim of conformity or certification.
- **Evidence and housekeeping:** VALIDATION.md, policy-model.js, check-package.js, UPSTREAM.md, WHY_THIS_PLAYBOOK_EXISTS.md, COMMON_PIN.md (hash-checked pin to common architecture v0.2), CHANGELOG.md, SHA256SUMS.txt (covers every file of the playbook except itself; not the recipes, the licence files and SOURCE.txt, which the release build adds; RECIPES.sha256, which it covers, lists the recipes the release adds and their checksums, and check-package.js accepts exactly those).

## Reading order
1. Always: START_HERE.md and CORE_RULES.md.
2. Then your role file in AGENTS/ (the Quality Lead also reads MASTER_PLAYBOOK.md and, on a new installation, BOOTSTRAP/FIRST_HOUR.md).
3. On demand: the route for the task in ROUTES.md and the template its Templates line names; RECORDS.md for any handoff or action. Do not load every template.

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

**Versioning:** this playbook and the documents you build with it (SOPs, processes, policies, templates) follow one scheme, MAJOR.MINOR.PATCH, with drafts marked `-rc.N`; see the shared [versioning recipe](../../recipes/versioning/RECIPE.md) and [`core/VERSIONING.md`](https://github.com/krystianzajac/business-os/blob/quality-management-v1.0.0/core/VERSIONING.md).
