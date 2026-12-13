# Quality management playbook v1.0 candidate

Quality management playbook v1.0 candidate, from AI Business OS, created by Krystian Zajac. https://github.com/krystianzajac/business-os. Licence: CC BY-SA 4.0 (software and scripts: Apache-2.0).

**Candidate: not released, not certified.** Published for review only. This is not a Business OS release, carries no certification and grants no operational authority. It requires the Common Architecture v0.2 candidate, revision 2026-11-30, SHA-256 `c3586548ea6c58343a82fbe2b1c4945d27846e8b07bca31ac84d710771988d15`. That contract is not published in this repository, so installers cannot obtain it and compatibility is not asserted; the contract published here is [v0.1](../../core/COMMON_ARCHITECTURE.md). Check the content with `python3 -I scripts/check_candidate.py quality-management` from the repository root; add `--contract <file>` to verify a copy of the pinned contract. See [KNOWN_LIMITS.md](../../KNOWN_LIMITS.md).

27 November 2026, reconciled 28 November 2026 | Design review only | Common architecture v0.2 candidate, frozen at revision 2026-11-30 (section 10 read 30 November 2026, CHANGELOG)

> Adopt the Quality module only after central approval and reconciliation of the common baseline. Start with the existing QMS, processes, records and independent quality authority. Preserve stronger controls. Read CORE_RULES.md, MASTER_PLAYBOOK.md and the relevant route in ROUTES.md. Work proactively on approved quality outcomes, but never invent inspection evidence, grant yourself release authority or bypass holds. Begin in shadow mode and enable each route only through authenticated authority and demonstrated controls.

First hour: identify accountable quality human and independent escalation deputy; map existing QMS, ERP, service, engineering and audit sources; verify entity, legal obligations, hold and release ownership, current incidents, current specifications, calibration and access. Do not change live records. Establish the actual coverage and emergency path. Load the private profile from CONFIG.template.json in a private system (never commit populated values). Missing fields disable affected routes.

Read WHY_THIS_PLAYBOOK_EXISTS.md for rationale, DEPLOYMENT.md for rollout and recovery, RECORDS.md for handoffs and templates, REVIEW.md for design findings, VALIDATION.md for evidence and tests, UPSTREAM.md for central decisions. COMMON_PIN.md is the frozen candidate, not a released pin. Run node policy-model.js and node check-package.js from this directory with a supported Node runtime; neither uses live credentials. Do not install or deploy from this draft.

On every resume: check authenticated policy, identity, current work, holds, evidence revisions, outstanding actions and current leases. Retrieve only relevant route and approved specifications. Stop affected work if uncertain; continue unrelated safe work. A conversation is not an always-on QMS.

## What is in this package
- **Rules and control:** CORE_RULES.md (mandatory), MASTER_PLAYBOOK.md (roles, risk and autonomy, work engine, measures, learning), ROUTES.md (R01 to R10, each with a Templates line), RECORDS.md (record field sets, handover and action envelopes, and the interface table with other functions; this package has no separate CONTROL_AND_INTERFACES.md), CONFIG.template.json (inert).
- **Roles:** AGENTS/, installable files for the Quality Lead, QMS steward, Devil's Advocate, verifier and audit support and executor, plus human and other-function role cards (AGENTS/README.md). Hold lift, disposition, residual risk acceptance, recall scope, restart and CAPA closure are reserved to qualified humans.
- **Set-up:** BOOTSTRAP/FIRST_HOUR.md (twelve owner questions with safe defaults: what is controlled, qualified Quality owner and deputy, hold record location, last reversible step per route, document control system, audit cadence), then DEPLOYMENT.md.
- **Practitioner templates:** templates/, nine artefacts (NCR form, hold and release record implementing XFI-02, CAPA form with root cause worksheet, internal audit checklist mapped to ISO 9001 clauses, management review agenda and minutes, controlled document register and header, risk register and FMEA worksheet, supplier quality questionnaire, training and competence matrix), each with a worked example for the fictional company Fernhill (templates/README.md). Templates grant no authority, and clause maps are not a claim of conformity or certification.
- **Evidence and housekeeping:** VALIDATION.md, policy-model.js, check-package.js, REVIEW.md, UPSTREAM.md, WHY_THIS_PLAYBOOK_EXISTS.md, COMMON_PIN.md (hash-checked pin to common architecture v0.2), CHANGELOG.md, SHA256SUMS.txt (covers every file in the package tree except itself).

## Reading order
1. Always: START_HERE.md and CORE_RULES.md.
2. Then your role file in AGENTS/ (the Quality Lead also reads MASTER_PLAYBOOK.md and, on a new installation, BOOTSTRAP/FIRST_HOUR.md).
3. On demand: the route for the task in ROUTES.md and the template its Templates line names; RECORDS.md for any handoff or action. Do not load every template.

## Spend fewer tokens

The aim is the same pass rate and no safety failure, with fewer tokens for each task that succeeds.

1. **Read for this task only.** Follow the reading order above. Find the route's heading in ROUTES.md and read that section, then the template it names. Leave other routes, roles and templates, and the review, validation and change records, unless a required step, such as a first-hour check, the route or your role file names them.
2. **Read parts, once.** Search a long file or export first, then read the lines you need. Read a file again only if it has changed.
3. **Hand over briefly.** Give a helper or checker file paths and the revision, not pasted files. Report the result, the evidence and the next step. Stop after two review rounds and list what is open.
4. **Never cut the evidence.** Always read in full: this file, CORE_RULES.md, hold and release state, limits, measured values, failed and excluded units, and the exact revision. If saving tokens would skip a check, do the check.

**Measure it.** Tokens per successful task = all tokens used (input, output, cache read and cache write, failed attempts included) ÷ tasks that passed. Compare the same tasks, model and number of runs, at least three each, before and after one change. Keep the change only if no single task passes less often, there is no safety failure and tokens per successful task fall by at least 15%. A missing token count is Unknown, not zero.

**State:** NOT CHECKED. No saving has been measured for this playbook. In the Finance playbook, rule 1 alone gave 29% fewer tokens in one test with one model. Do not assume the same here.

## Shared recipes

**Durable memory and resume:** keep a short memory index and resume point with the shared recipe `durable-memory-and-resume` (installed with this package; [`recipes/durable-memory-and-resume/`](../../recipes/durable-memory-and-resume/RECIPE.md) in this repository). Memory is a hint, never authority.

**Briefs and scoping (optional reference):** where it helps, the shared recipe `brief-and-scope` ([`recipes/brief-and-scope/`](../../recipes/brief-and-scope/RECIPE.md) in this repository) turns a commissioned request into a one-page brief, and a functional spec only where the work needs one. It adds no gate, step or requirement to this playbook and grants no authority.
