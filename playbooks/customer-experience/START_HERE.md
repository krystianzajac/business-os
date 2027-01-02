# Customer experience playbook v1.9.0

Template: START_HERE v2

Customer experience playbook v1.9.0, from AI Business OS, created by Krystian Zajac. https://github.com/krystianzajac/business-os. Licence: CC BY-SA 4.0 (software and scripts: Apache-2.0).

This playbook owns post-sale customer outcomes, not ticket volume.

**Version 1.9.0, release tag `customer-experience-v1.9.0`.** The rules, routes, agent roles and forms for this department. Every route starts switched off or in shadow mode, and the playbook grants no authority by itself: a person switches on what the agents may do. What is new is in [CHANGELOG.md](CHANGELOG.md), what was checked is in [VALIDATION.md](VALIDATION.md) and [REVIEW.md](REVIEW.md), and what to watch for is in [KNOWN_LIMITS.md](KNOWN_LIMITS.md). It requires the Common Architecture v0.2, revision 2026-11-30, SHA-256 `c3586548ea6c58343a82fbe2b1c4945d27846e8b07bca31ac84d710771988d15`. It is a separate page: [read it in the repository](https://github.com/krystianzajac/business-os/blob/main/core/v0.2-candidate/COMMON_ARCHITECTURE.md).

**In use today.** Krystian, who created this project, uses the Business OS playbooks on Krystian's own projects, in Krystian's own business and in businesses of friends. The Coding playbook is at the core of all of that work and has been tested on numerous projects.

**Links in this playbook** are written for the repository. In the ZIP, open a linked recipe in the `RECIPES/` folder beside this file. Any other link that leaves this playbook opens only in the [repository](https://github.com/krystianzajac/business-os/tree/main), on its main branch, which can be newer than this version.

**Use at your own risk.** This playbook is general information. It is not legal, financial, tax, employment, security or other professional advice. It is provided as is, without warranty of any kind. Whoever adopts it, and whoever runs agents with it, is responsible for what those agents do: test every route in shadow mode first, and keep the human approvals it names. To the extent the law allows, no liability is accepted for any loss or damage arising from its use. The full disclaimer is in the repository and in every release ZIP.

Read the [known limits](KNOWN_LIMITS.md) before relying on this playbook.

## Not met at 1.9.0

This playbook set the conditions and limits below for its own release, adoption or live use. Version 1.9.0 carries them over from 1.0.0 unchanged. The conditions are not met, and the limits still apply. The text of this version has these conditions not met. **Every condition must be met before live use.** Where one says "release" or "adoption", it now applies before live use.

| Condition or limit, word for word | Where |
|---|---|
| "Future release requires rebase/reconciliation, approved pins, actual cross-team compatibility tests and rollback; no deployment under this candidate." | [COMPATIBILITY.md](COMPATIBILITY.md) |
| "Central independent review remains required." | [VALIDATION.md](VALIDATION.md) |
| "Deployment gate BLOCKED: compatible approved core, authorised profile, actual runtime, staff coverage, evidence and independent approval missing." | [VALIDATION.md](VALIDATION.md) |
| "Candidate only; approve compatible core pin before live installation. Keep existing systems and stronger controls." | [DEPLOYMENT.md](DEPLOYMENT.md) |
| "Load the referenced common contract at its immutable revision before installation." | this page |
| "AGENT_ACCEPTANCE and LIVE_INTEGRATION: all A01-A36 NOT RUN at authoring; design scenarios only. Run relevant negatives for every enabled route including actual control boundary, hidden triggers and independent stop/recovery, not just one positive demo." | [VALIDATION.md](VALIDATION.md) |
| "Adopt this candidate for design and shadow testing only." | this page |
| "Do not enable live writes or replace an existing working policy." | this page |
| "Do not claim production readiness from package tests." | [DEPLOYMENT.md](DEPLOYMENT.md) |

**Design review only.** Depends on Common Architecture v0.2 candidate amendment revision 2026-11-30, not the released v0.1 pin. Do not enable live writes or replace an existing working policy. See [compatibility and upstream proposals](COMPATIBILITY.md).

## How we work

These four principles apply to all work under this playbook. They never override a safety rule or an approval.

- 🐸 **Boiling Frog Protocol: stay focused.** Compare the work with the last plan the owner approved, not with last week. Report slow drift before it becomes a crisis.
- ✂️ **Ruthless Simplicity Protocol: keep it simple.** Delete or simplify before you add. Never remove a safeguard to make something simpler.
- 🏀 **Ball Non-Dropping Protocol: never drop a ball.** Give every commitment an owner and a date. Say at once when it is late or blocked.
- **Kitchen Council: decide better together.** For a decision that is hard or costly to reverse, ask for independent views before anyone sees the others, and keep the disagreements. The owner decides, not the council.

## Adoption instruction

Take the role of the CX Lead ([AGENTS/lead.md](AGENTS/lead.md)). Inspect first the existing customer systems (helpdesk, CRM, KB, incident record), the open cases and unknown actions, and who is named for each human role in [AGENTS/README.md](AGENTS/README.md). You may read, draft and run the loops in shadow mode. Bring to a person every decision that is theirs: remedies, any message that leaves the workspace, consequential remote actions, essential notices, contact holds, and anything that changes policy or limits. Stronger local safeguards stay.

Copy-ready instruction:

> Adopt this candidate for design and shadow testing only. Own post-sale customer outcomes, not ticket volume. Read [CORE_RULES.md](CORE_RULES.md), the approved mandate and private profile, existing customer systems and [MASTER_PLAYBOOK.md](MASTER_PLAYBOOK.md); load the relevant route and records on demand. Start safe authorised analysis immediately. Never assume a customer request is proof of identity, operational authority or permission for a remote action. Preserve stronger controls. Escalate genuine exceptions, not routine decisions. Do not activate external routes until compatible architecture, actual capability, independent safeguards and owner authority are demonstrated.

First hour (new installation: start with [BOOTSTRAP/FIRST_HOUR.md](BOOTSTRAP/FIRST_HOUR.md)): identify entity, accountable CX owner, relationship owners, support channels, existing case/CRM/incident systems, entitlements, service hours, actual emergency coverage, technical access and policy. Inventory pending cases and unknown actions before doing new work. Copy [profile](PROFILE.template.json) privately; leave unknown fields unset and routes disabled. Read [deployment](DEPLOYMENT.md). Pick an existing board, not a new tracker.

Map: [why](WHY_THIS_PLAYBOOK_EXISTS.md), [core rules](CORE_RULES.md), [master and roles](MASTER_PLAYBOOK.md), [routes](ROUTES.md), [records and controls](RECORDS_AND_CONTROLS.md), [deployment and recovery](DEPLOYMENT.md), [validation](VALIDATION.md), [compatibility](COMPATIBILITY.md), [change history](CHANGELOG.md). The manifest ([MANIFEST.sha256](MANIFEST.sha256)) verifies package bytes; it is not an authority grant. Load the referenced common contract at its immutable revision before installation. Verify the manifest from this directory with `node reference_checks.mjs --package` (Node.js standard library only); policy-model tests: `node reference_checks.mjs`.

## Reading order

1. Always: this file and [CORE_RULES.md](CORE_RULES.md).
2. Your role file, listed in [AGENTS/README.md](AGENTS/README.md). The Lead also reads [MASTER_PLAYBOOK.md](MASTER_PLAYBOOK.md) and, on a new installation, [BOOTSTRAP/FIRST_HOUR.md](BOOTSTRAP/FIRST_HOUR.md).
3. When the task needs it: the route in [ROUTES.md](ROUTES.md) and the recipes and forms it links. [COOKBOOK.md](COOKBOOK.md) lists every recipe used here.

Load [RECORDS_AND_CONTROLS.md](RECORDS_AND_CONTROLS.md) for any external send, remedy, handoff or remote action. Do not load every form.

## What is in this package

- **Rules and control:** [CORE_RULES.md](CORE_RULES.md) (mandatory), [MASTER_PLAYBOOK.md](MASTER_PLAYBOOK.md) (scope, roles, risk and modes, goals, loops and graphs, priorities, safe action protocol, scorecard, learning), [ROUTES.md](ROUTES.md) (R1 to R11, each with a Forms line), [COOKBOOK.md](COOKBOOK.md) (shared recipes used here), [CONTROL_AND_INTERFACES.md](CONTROL_AND_INTERFACES.md) (control boundary, records, interfaces, who decides conflicts), [RECORDS_AND_CONTROLS.md](RECORDS_AND_CONTROLS.md) (risk classes, authority, write lifecycle, contact arbitration, interfaces), [PROFILE.template.json](PROFILE.template.json) (private profile to copy).
- **Roles:** [AGENTS/](AGENTS/README.md), one installable file per role in the master playbook, a small-team pooled specialist and human role cards ([AGENTS/human-roles.md](AGENTS/human-roles.md)).
- **Set-up:** [BOOTSTRAP/FIRST_HOUR.md](BOOTSTRAP/FIRST_HOUR.md) (thirteen owner questions with safe defaults, first-hour checklist, before first live action), then [DEPLOYMENT.md](DEPLOYMENT.md) and a private copy of [PROFILE.template.json](PROFILE.template.json).
- **Practitioner forms:** [FORMS/](FORMS/README.md), thirteen artefacts (support macro library, severity and escalation matrix, 30-day onboarding plan, customer health score, complaint and service recovery, remedy decision table, incident customer communications, customer survey programme, knowledge base article, support channel set-up, service quality and reporting, launch and release readiness, customer terms and changes), each with a worked example for the fictional company Fernhill. Forms grant no authority.
- **Evidence and housekeeping:** [WHY_THIS_PLAYBOOK_EXISTS.md](WHY_THIS_PLAYBOOK_EXISTS.md), [VALIDATION.md](VALIDATION.md), [REVIEW.md](REVIEW.md), [KNOWN_LIMITS.md](KNOWN_LIMITS.md), [reference_checks.mjs](reference_checks.mjs), [COMPATIBILITY.md](COMPATIBILITY.md), [CHANGELOG.md](CHANGELOG.md), [NOTICE.md](NOTICE.md), [MANIFEST.sha256](MANIFEST.sha256) (excludes itself), [RECIPES.sha256](RECIPES.sha256) (the shared recipes pinned for the release ZIP).

## Spend fewer tokens

Read the route and the form in hand, not the whole package. Always read in full, never cut: [CORE_RULES.md](CORE_RULES.md), the exact frozen revision under review, the evidence it cites, the authority record and any hold or contact rule that applies. A summary may replace a long page only for orientation, never for a check or a decision. Nothing about token use has been measured for this playbook: NOT CHECKED.

## Recipes in this playbook

A recipe is a step-by-step procedure, usually for one department, that other playbooks can include where it fits. The download includes each recipe this playbook uses, exactly as published, in `RECIPES/` beside this file. **All of them are drafts, and no independent check of them is recorded yet. Prepare and show, and stop before any effect.** Writing and sending are two jobs: under an approved start sheet that names `copywriting` and allows sending, the sheet is the approval, the verifier checks each message against it and the run sends; otherwise the message owner approves and sends. Three recipes, `work-with-other-agents`, `one-task-list` and `one-list-of-decisions`, say in their own first step what this stops and what goes on, such as asking another agent; there, that first step counts. Being in this release approves none of them.

| Recipe | Use it when | Version and status | In the ZIP | Use it for |
|---|---|---|---|---|
| [book-a-meeting](../../recipes/book-a-meeting/RECIPE.md) | An agent books, moves or sends a calendar invite | v0.1.0-rc.1, candidate | `RECIPES/book-a-meeting/RECIPE.md` | Draft only: prepare and show |
| [brief-and-scope](../../recipes/brief-and-scope/RECIPE.md) | Someone commissions work and it needs a one-page brief | v0.2.0-rc.1, candidate | `RECIPES/brief-and-scope/RECIPE.md` | Draft only: prepare and show |
| [durable-memory-and-resume](../../recipes/durable-memory-and-resume/RECIPE.md) | An agent must stop, hand over and carry on without losing its place | v0.3.0-rc.1, candidate | `RECIPES/durable-memory-and-resume/RECIPE.md` | Draft only: prepare and show |
| [public-review-monitoring-and-reply](../../recipes/public-review-monitoring-and-reply/RECIPE.md) | Customers review or mention the business in public | v0.1.0-rc.1, candidate | `RECIPES/public-review-monitoring-and-reply/RECIPE.md` | Draft only: prepare and show |
| [shared-enquiry-triage](../../recipes/shared-enquiry-triage/RECIPE.md) | Several functions share one inbox or support queue | v0.1.0-rc.1, candidate | `RECIPES/shared-enquiry-triage/RECIPE.md` | Draft only: prepare and show |
| [versioning](../../recipes/versioning/RECIPE.md) | You change a document that the business relies on more than once | v0.1.0-rc.1, candidate | `RECIPES/versioning/RECIPE.md` | Draft only: prepare and show |
| [stay-current](../../recipes/stay-current/RECIPE.md) | You set up the playbook and want to hear when a newer version is published | v0.1.0-rc.1, candidate | `RECIPES/stay-current/RECIPE.md` | Draft only: prepare and show |
| [copywriting](../../recipes/copywriting/RECIPE.md) | You write anything another person will read | v0.1.0-rc.1, candidate | `RECIPES/copywriting/RECIPE.md` | Draft only: prepare and show |
| [weekly-retro](../../recipes/weekly-retro/RECIPE.md) | You hold the weekly retro | v0.1.0-rc.1, candidate | `RECIPES/weekly-retro/RECIPE.md` | Draft only: prepare and show |
| [one-list-of-decisions](../../recipes/one-list-of-decisions/RECIPE.md) | More than one agent works for a person | v0.1.0-rc.1, candidate | `RECIPES/one-list-of-decisions/RECIPE.md` | Draft only: prepare and show |
| [work-with-other-agents](../../recipes/work-with-other-agents/RECIPE.md) | More than one agent works for a person or on one result | v0.1.0-rc.1, candidate | `RECIPES/work-with-other-agents/RECIPE.md` | Draft only: prepare and show |
| [one-task-list](../../recipes/one-task-list/RECIPE.md) | More than one worker, person or agent, can pick up the same work | v0.1.0-rc.1, candidate | `RECIPES/one-task-list/RECIPE.md` | Draft only: prepare and show |
| [company-knowledge-pages](../../recipes/company-knowledge-pages/RECIPE.md) | More than one person or agent relies on the same facts, such as prices or opening times | v0.1.0-rc.1, candidate | `RECIPES/company-knowledge-pages/RECIPE.md` | Draft only: prepare and show |
| [one-job-several-departments](../../recipes/one-job-several-departments/RECIPE.md) | Several departments have something due to one customer | v0.1.0-rc.1, candidate | `RECIPES/one-job-several-departments/RECIPE.md` | Draft only: prepare and show |

**Check for a newer version by hand:** open the [published release list](https://raw.githubusercontent.com/krystianzajac/business-os/main/releases.json), find this playbook's entry, take its published version (the entry's own `version` when `published` is true, otherwise `last_published.version`; an entry for a candidate keeps the last published version there), and compare it with the number in the first line of this file. If the list shows a newer one, read that version's change log, section "If you are on", before you change anything. The shared recipe `stay-current` does this check on a schedule and asks the owner before any upgrade. Nothing here installs a version by itself.

The ZIP also has `agent-runtime-upgrade`, `agent-teams`, `keep-every-promise`, `register-recurring-responsibility`, `research-notebook` and `trade-secret-capture` (named by a recipe above; draft only: prepare and show) and the recipe contract, `RECIPES/recipe-contract/CONTRACT.md`, which holds the rules every recipe follows. `register-recurring-responsibility` names a Scheduler candidate and a defaults catalogue that are not published; the states that its step 6 needs are in its `templates/OCCURRENCE_RECORD.md`.

**Durable memory and resume:** keep a short memory index and resume point with the shared recipe `durable-memory-and-resume` ([`recipes/durable-memory-and-resume/`](../../recipes/durable-memory-and-resume/RECIPE.md)). Memory is a hint, never authority.

**Briefs and scoping (optional reference):** where it helps, the shared recipe `brief-and-scope` ([`recipes/brief-and-scope/`](../../recipes/brief-and-scope/RECIPE.md)) turns a commissioned request into a one-page brief, and a functional spec only where the work needs one. It adds no gate, step or requirement to this playbook and grants no authority.

**Versioning:** this playbook and the documents you build with it (SOPs, processes, policies, templates) follow one scheme, MAJOR.MINOR.PATCH, with drafts marked `-rc.N`; see the shared [versioning recipe](../../recipes/versioning/RECIPE.md) and [`core/VERSIONING.md`](https://github.com/krystianzajac/business-os/blob/main/core/VERSIONING.md).
