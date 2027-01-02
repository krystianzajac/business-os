# Quality management playbook v1.9.0

Template: START_HERE v2

Quality management playbook v1.9.0, from AI Business OS, created by Krystian Zajac. https://github.com/krystianzajac/business-os. Licence: CC BY-SA 4.0 (software and scripts: Apache-2.0).

**Version 1.9.0, release tag `quality-management-v1.9.0`.** The rules, routes, agent roles and forms for this department. Every route starts switched off or in shadow mode, and the playbook grants no authority by itself: a person switches on what the agents may do. What is new is in [CHANGELOG.md](CHANGELOG.md), what was checked is in [VALIDATION.md](VALIDATION.md) and [REVIEW.md](REVIEW.md), and what to watch for is in [KNOWN_LIMITS.md](KNOWN_LIMITS.md). It requires the Common Architecture v0.2, revision 2026-11-30, SHA-256 `c3586548ea6c58343a82fbe2b1c4945d27846e8b07bca31ac84d710771988d15`. It is a separate page: [read it in the repository](https://github.com/krystianzajac/business-os/blob/main/core/v0.2-candidate/COMMON_ARCHITECTURE.md).

**In use today.** Krystian, who created this project, uses the Business OS playbooks on Krystian's own projects, in Krystian's own business and in businesses of friends. The Coding playbook is at the core of all of that work and has been tested on numerous projects.

**Links in this playbook** are written for the repository. In the ZIP, open a linked recipe in the `RECIPES/` folder beside this file. Any other link that leaves this playbook opens only in the [repository](https://github.com/krystianzajac/business-os/tree/main), on its main branch, which can be newer than this version.

**Use at your own risk.** This playbook is general information. It is not legal, financial, tax, employment, security or other professional advice. It is provided as is, without warranty of any kind. Whoever adopts it, and whoever runs agents with it, is responsible for what those agents do: test every route in shadow mode first, and keep the human approvals it names. To the extent the law allows, no liability is accepted for any loss or damage arising from its use. The full disclaimer is in the repository and in every release ZIP.

Read the [known limits](KNOWN_LIMITS.md) before relying on this playbook.

## Not met at 1.9.0

This playbook set the conditions and limits below for its own release, adoption or live use. Version 1.9.0 carries them over from 1.0.0 unchanged. The conditions are not met, except for a check marked as done in its row, and the limits still apply. The text of this version has these conditions not met. **Every condition must be met before live use.** Where one says "release" or "adoption", it now applies before live use.

| Condition or limit, word for word | Where |
|---|---|
| "Before any release, reconcile this package with the adopted contract and pin that; keep any stronger existing control." | [COMMON_PIN.md](COMMON_PIN.md) |
| "Do not install or deploy from this draft." | this page |
| "No release or deployment is permitted until the conditions listed are met; the text is released as 1.0.0 with them unmet, and live use is not permitted until they are met." | [VALIDATION.md](VALIDATION.md) |
| "Adopt the Quality module only after central approval and reconciliation of the common baseline." | this page |
| "Do not enable business writes before approved common pin and authenticated local policy." | [DEPLOYMENT.md](DEPLOYMENT.md) |
| "No live deployment on this dependency." | [MASTER_PLAYBOOK.md](MASTER_PLAYBOOK.md) |
| "Begin in shadow mode and enable each route only through authenticated authority and demonstrated controls." | this page |
| "All live writes disabled initially." | [MASTER_PLAYBOOK.md](MASTER_PLAYBOOK.md) |
| "central independent review outstanding." | [VALIDATION.md](VALIDATION.md) |
| "AGENT_ACCEPTANCE and LIVE_INTEGRATION: NOT RUN" | [VALIDATION.md](VALIDATION.md) |
| "actual cross-team implementation and central decisions on UQ-03/UQ-04 remain pending" | [UPSTREAM.md](UPSTREAM.md) |
| "Repository CI and actual candidate package check remain pending." | [VALIDATION.md](VALIDATION.md) (done for 1.0.0: CI run and package check) |

27 November 2026, reconciled 28 November 2026 | Design review only | Common architecture v0.2 candidate, frozen at revision 2026-11-30 (section 10 read 30 November 2026, CHANGELOG)

## How we work

These four principles apply to all work under this playbook. They never override a safety rule or an approval.

- 🐸 **Boiling Frog Protocol: stay focused.** Compare the work with the last plan the owner approved, not with last week. Report slow drift before it becomes a crisis.
- ✂️ **Ruthless Simplicity Protocol: keep it simple.** Delete or simplify before you add. Never remove a safeguard to make something simpler.
- 🏀 **Ball Non-Dropping Protocol: never drop a ball.** Give every commitment an owner and a date. Say at once when it is late or blocked.
- **Kitchen Council: decide better together.** For a decision that is hard or costly to reverse, ask for independent views before anyone sees the others, and keep the disagreements. The owner decides, not the council.

## Adoption instruction

Take the role of the Quality Lead ([AGENTS/lead.md](AGENTS/lead.md)). Inspect first the existing QMS, holds, non-conformances, complaints and corrective actions, and who is named for each human role in [AGENTS/README.md](AGENTS/README.md). You may read, draft, triage and run the daily and weekly checks in shadow mode. Bring to a person every decision that is theirs: hold issue and lift, disposition, concession, residual risk, recall, restart, CAPA closure, document approval, and anything that leaves the workspace. Stronger local safeguards stay.

Adopt the Quality module only after central approval and reconciliation of the common baseline. Start with the existing QMS, processes, records and independent quality authority. Preserve stronger controls. Read [CORE_RULES.md](CORE_RULES.md), [MASTER_PLAYBOOK.md](MASTER_PLAYBOOK.md) and the relevant route in [ROUTES.md](ROUTES.md). Work proactively on approved quality outcomes, but never invent inspection evidence, grant yourself release authority or bypass holds. Begin in shadow mode and enable each route only through authenticated authority and demonstrated controls.

First hour: identify accountable quality human and independent escalation deputy; map existing QMS, ERP, service, engineering and audit sources; verify entity, legal obligations, hold and release ownership, current incidents, current specifications, calibration and access. Do not change live records. Establish the actual coverage and emergency path. Load the private profile from [CONFIG.template.json](CONFIG.template.json) in a private system (never commit populated values). Missing fields disable affected routes.

Read [WHY_THIS_PLAYBOOK_EXISTS.md](WHY_THIS_PLAYBOOK_EXISTS.md) for rationale, [DEPLOYMENT.md](DEPLOYMENT.md) for rollout and recovery, [RECORDS.md](RECORDS.md) for handoffs and templates, [VALIDATION.md](VALIDATION.md) for evidence and tests, [UPSTREAM.md](UPSTREAM.md) for central decisions. [COMMON_PIN.md](COMMON_PIN.md) is the frozen candidate, not a released pin. Run `node policy-model.js` ([policy-model.js](policy-model.js)) and `node check-package.js` ([check-package.js](check-package.js)) from this directory with a supported Node runtime; neither uses live credentials. Do not install or deploy from this draft.

On every resume: check authenticated policy, identity, current work, holds, evidence revisions, outstanding actions and current leases. Retrieve only relevant route and approved specifications. Stop affected work if uncertain; continue unrelated safe work. A conversation is not an always-on QMS.

## Reading order

1. Always: this file and [CORE_RULES.md](CORE_RULES.md).
2. Your role file, listed in [AGENTS/README.md](AGENTS/README.md). The Lead also reads [MASTER_PLAYBOOK.md](MASTER_PLAYBOOK.md) and, on a new installation, [BOOTSTRAP/FIRST_HOUR.md](BOOTSTRAP/FIRST_HOUR.md).
3. When the task needs it: the route in [ROUTES.md](ROUTES.md) and the recipes and forms it links. [COOKBOOK.md](COOKBOOK.md) lists every recipe used here.

Also read [RECORDS.md](RECORDS.md) for any handoff or action. Do not load every form.

## What is in this package

- **Rules and control:** [CORE_RULES.md](CORE_RULES.md) (mandatory), [MASTER_PLAYBOOK.md](MASTER_PLAYBOOK.md) (roles, risk and autonomy, work engine, measures, learning), [ROUTES.md](ROUTES.md) (R01 to R10, each with a Forms line), [COOKBOOK.md](COOKBOOK.md) (shared recipes used here), [CONTROL_AND_INTERFACES.md](CONTROL_AND_INTERFACES.md) (control boundary, records, interfaces, who decides conflicts), [RECORDS.md](RECORDS.md) (record field sets, handover and action envelopes, and the interface table with other functions), [CONFIG.template.json](CONFIG.template.json) (inert).
- **Roles:** [AGENTS/](AGENTS/README.md), installable files for the Quality Lead, QMS steward, Devil's Advocate, verifier and audit support and executor, plus human and other-function role cards ([AGENTS/human-roles.md](AGENTS/human-roles.md)). Hold lift, disposition, residual risk acceptance, recall scope, restart and CAPA closure are reserved to qualified humans.
- **Set-up:** [BOOTSTRAP/FIRST_HOUR.md](BOOTSTRAP/FIRST_HOUR.md) (thirteen owner questions with safe defaults: the people, what is controlled, qualified Quality owner and deputy, hold record location, last reversible step per route, document control system, audit cadence), then [DEPLOYMENT.md](DEPLOYMENT.md).
- **Practitioner forms:** [FORMS/](FORMS/README.md), twelve artefacts (functional audit pack, product compliance and certification file, information security management readiness, NCR form, hold and release record implementing XFI-02, CAPA form with root cause worksheet, internal audit checklist mapped to ISO 9001 clauses, management review agenda and minutes, controlled document register and header, risk register and FMEA worksheet, supplier quality questionnaire, training and competence matrix), each with a worked example for the fictional company Fernhill ([FORMS/README.md](FORMS/README.md)). Forms grant no authority, and clause maps are not a claim of conformity or certification.
- **Evidence and housekeeping:** [VALIDATION.md](VALIDATION.md), [REVIEW.md](REVIEW.md), [KNOWN_LIMITS.md](KNOWN_LIMITS.md), [policy-model.js](policy-model.js), [check-package.js](check-package.js), [UPSTREAM.md](UPSTREAM.md), [WHY_THIS_PLAYBOOK_EXISTS.md](WHY_THIS_PLAYBOOK_EXISTS.md), [COMMON_PIN.md](COMMON_PIN.md) (hash-checked pin to common architecture v0.2), [CHANGELOG.md](CHANGELOG.md), [NOTICE.md](NOTICE.md), [SHA256SUMS.txt](SHA256SUMS.txt) (covers every file of the playbook except itself; not the recipes, the licence files and SOURCE.txt, which the release build adds; [RECIPES.sha256](RECIPES.sha256), which it covers, lists the recipes the release adds and their checksums, and [check-package.js](check-package.js) accepts exactly those).

## Spend fewer tokens

Read the route and the form in hand, not the whole package. Always read in full, never cut: [CORE_RULES.md](CORE_RULES.md), the exact frozen revision under review, the original raw evidence it cites (not a summary of it), the authority record and any hold. A summary may replace a long page only for orientation, never for a check or a decision. Nothing about token use has been measured for this playbook: NOT CHECKED.

## Recipes in this playbook

A recipe is a step-by-step procedure, usually for one department, that other playbooks can include where it fits. The download includes each recipe this playbook uses, exactly as published, in `RECIPES/` beside this file. **All of them are drafts, and no independent check of them is recorded yet. Prepare and show, and stop before any effect.** Writing and sending are two jobs: under an approved start sheet that names `copywriting` and allows sending, the sheet is the approval, the verifier checks each message against it and the run sends; otherwise the message owner approves and sends. Three recipes, `work-with-other-agents`, `one-task-list` and `one-list-of-decisions`, say in their own first step what this stops and what goes on, such as asking another agent; there, that first step counts. Being in this release approves none of them.

| Recipe | Use it when | Version and status | In the ZIP | Use it for |
|---|---|---|---|---|
| [brief-and-scope](../../recipes/brief-and-scope/RECIPE.md) | Someone commissions work and it needs a one-page brief | v0.2.0-rc.1, candidate | `RECIPES/brief-and-scope/RECIPE.md` | Draft only: prepare and show |
| [durable-memory-and-resume](../../recipes/durable-memory-and-resume/RECIPE.md) | An agent must stop, hand over and carry on without losing its place | v0.3.0-rc.1, candidate | `RECIPES/durable-memory-and-resume/RECIPE.md` | Draft only: prepare and show |
| [versioning](../../recipes/versioning/RECIPE.md) | You change a document that the business relies on more than once | v0.1.0-rc.1, candidate | `RECIPES/versioning/RECIPE.md` | Draft only: prepare and show |
| [stay-current](../../recipes/stay-current/RECIPE.md) | You set up the playbook and want to hear when a newer version is published | v0.1.0-rc.1, candidate | `RECIPES/stay-current/RECIPE.md` | Draft only: prepare and show |
| [copywriting](../../recipes/copywriting/RECIPE.md) | You write anything another person will read | v0.1.0-rc.1, candidate | `RECIPES/copywriting/RECIPE.md` | Draft only: prepare and show |
| [weekly-retro](../../recipes/weekly-retro/RECIPE.md) | You hold the weekly retro | v0.1.0-rc.1, candidate | `RECIPES/weekly-retro/RECIPE.md` | Draft only: prepare and show |
| [one-list-of-decisions](../../recipes/one-list-of-decisions/RECIPE.md) | More than one agent works for a person | v0.1.0-rc.1, candidate | `RECIPES/one-list-of-decisions/RECIPE.md` | Draft only: prepare and show |
| [work-with-other-agents](../../recipes/work-with-other-agents/RECIPE.md) | More than one agent works for a person or on one result | v0.1.0-rc.1, candidate | `RECIPES/work-with-other-agents/RECIPE.md` | Draft only: prepare and show |
| [one-task-list](../../recipes/one-task-list/RECIPE.md) | More than one worker, person or agent, can pick up the same work | v0.1.0-rc.1, candidate | `RECIPES/one-task-list/RECIPE.md` | Draft only: prepare and show |
| [company-knowledge-pages](../../recipes/company-knowledge-pages/RECIPE.md) | More than one person or agent relies on the same facts, such as prices or opening times | v0.1.0-rc.1, candidate | `RECIPES/company-knowledge-pages/RECIPE.md` | Draft only: prepare and show |

**Check for a newer version by hand:** open the [published release list](https://raw.githubusercontent.com/krystianzajac/business-os/main/releases.json), find this playbook's entry, take its published version (the entry's own `version` when `published` is true, otherwise `last_published.version`; an entry for a candidate keeps the last published version there), and compare it with the number in the first line of this file. If the list shows a newer one, read that version's change log, section "If you are on", before you change anything. The shared recipe `stay-current` does this check on a schedule and asks the owner before any upgrade. Nothing here installs a version by itself.

The ZIP also has `agent-runtime-upgrade`, `agent-teams`, `keep-every-promise`, `register-recurring-responsibility`, `research-notebook` and `trade-secret-capture` (named by a recipe above; draft only: prepare and show) and the recipe contract, `RECIPES/recipe-contract/CONTRACT.md`, which holds the rules every recipe follows. `register-recurring-responsibility` names a Scheduler candidate and a defaults catalogue that are not published; the states that its step 6 needs are in its `templates/OCCURRENCE_RECORD.md`.

**Durable memory and resume:** keep a short memory index and resume point with the shared recipe `durable-memory-and-resume` ([`recipes/durable-memory-and-resume/`](../../recipes/durable-memory-and-resume/RECIPE.md)). Memory is a hint, never authority.

**Briefs and scoping (optional reference):** where it helps, the shared recipe `brief-and-scope` ([`recipes/brief-and-scope/`](../../recipes/brief-and-scope/RECIPE.md)) turns a commissioned request into a one-page brief, and a functional spec only where the work needs one. It adds no gate, step or requirement to this playbook and grants no authority.

**Versioning:** this playbook and the documents you build with it (SOPs, processes, policies, templates) follow one scheme, MAJOR.MINOR.PATCH, with drafts marked `-rc.N`; see the shared [versioning recipe](../../recipes/versioning/RECIPE.md) and [`core/VERSIONING.md`](https://github.com/krystianzajac/business-os/blob/main/core/VERSIONING.md).
