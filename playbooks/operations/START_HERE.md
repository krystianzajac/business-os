# Universal Operations Playbook v1.7.1

Template: START_HERE v2

Operations playbook v1.7.1, from AI Business OS, created by Krystian Zajac. https://github.com/krystianzajac/business-os. Licence: CC BY-SA 4.0 (software and scripts: Apache-2.0).

**Version 1.7.1, release tag `operations-v1.7.1`.** The rules, routes, agent roles and forms for this department. Every route starts switched off or in shadow mode, and the playbook grants no authority by itself: a person switches on what the agents may do. What is new is in [CHANGELOG.md](CHANGELOG.md), what was checked is in [VALIDATION.md](VALIDATION.md) and [REVIEW.md](REVIEW.md), and what to watch for is in [KNOWN_LIMITS.md](KNOWN_LIMITS.md). It requires the Common Architecture v0.2, revision 2026-11-30, SHA-256 `c3586548ea6c58343a82fbe2b1c4945d27846e8b07bca31ac84d710771988d15`. It is a separate page: [read it in the repository](https://github.com/krystianzajac/business-os/blob/main/core/v0.2-candidate/COMMON_ARCHITECTURE.md).

**In use today.** Krystian, who created this project, uses the Business OS playbooks on Krystian's own projects, in Krystian's own business and in businesses of friends. The Coding playbook is at the core of all of that work and has been tested on numerous projects.

**Links in this playbook** are written for the repository. In the ZIP, open a linked recipe in the `RECIPES/` folder beside this file. Any other link that leaves this playbook opens only in the [repository](https://github.com/krystianzajac/business-os/tree/main), on its main branch, which can be newer than this version.

**Use at your own risk.** This playbook is general information. It is not legal, financial, tax, employment, security or other professional advice. It is provided as is, without warranty of any kind. Whoever adopts it, and whoever runs agents with it, is responsible for what those agents do: test every route in shadow mode first, and keep the human approvals it names. To the extent the law allows, no liability is accepted for any loss or damage arising from its use. The full disclaimer is in the repository and in every release ZIP.

Read the [known limits](KNOWN_LIMITS.md) before relying on this playbook.

## Not met at 1.7.1

This playbook set the conditions and limits below for its own release, adoption or live use. Version 1.7.1 carries them over from 1.0.0 unchanged. The conditions are not met, except for a check marked as done in its row, and the limits still apply. The text of this version has these conditions not met. **Every condition must be met before live use.** Where one says "release" or "adoption", it now applies before live use.

| Condition or limit, word for word | Where |
|---|---|
| "Before any release, reconcile this package with the adopted contract and pin that; keep any stronger existing control." | [COMMON_PIN.md](COMMON_PIN.md) |
| "independent central review pending" | [VALIDATION.md](VALIDATION.md) |
| "clean extraction and independent disclosure review still pending" | [VALIDATION.md](VALIDATION.md) (clean extraction and an AI disclosure review are done; an independent disclosure review is still pending, so this is not met) |
| "Before adoption reconcile approved common version/pins, retain stronger incumbent controls; no live permission from package." | [DEPLOYMENT.md](DEPLOYMENT.md) |
| "Do not make live writes until compatible released pins, authenticated route-specific authority, tested controls and owner launch approval exist." | this page |
| "All following AGENT_ACCEPTANCE and LIVE_INTEGRATION cases are NOT RUN; evidence SPECIFIED only." | [VALIDATION.md](VALIDATION.md) |
| "No live writes until relevant cases pass and owner authorises." | [VALIDATION.md](VALIDATION.md) |
| "Confirm trade, product safety, labour/site, customs, privacy, waste and tax obligations with qualified local owners before relevant module" | [DEPLOYMENT.md](DEPLOYMENT.md) |
| "Do not install as authority." | this page |

Design review only, 27 November 2026. Reconciled to the Common Architecture v0.2 candidate amendment, revision 2026-11-30, including cross-functional interface rules XFI-01 to XFI-07; current released pins remain unchanged. Do not install as authority.

## How we work

These four principles apply to all work under this playbook. They never override a safety rule or an approval.

- 🐸 **Boiling Frog Protocol: stay focused.** Compare the work with the last plan the owner approved, not with last week. Report slow drift before it becomes a crisis.
- ✂️ **Ruthless Simplicity Protocol: keep it simple.** Delete or simplify before you add. Never remove a safeguard to make something simpler.
- 🏀 **Ball Non-Dropping Protocol: never drop a ball.** Give every commitment an owner and a date. Say at once when it is late or blocked.
- **Kitchen Council: decide better together.** For a decision that is hard or costly to reverse, ask for independent views before anyone sees the others, and keep the disagreements. The owner decides, not the council.

## Adoption instruction

Take the role of the Ops Lead ([AGENTS/lead.md](AGENTS/lead.md)). Inspect first the existing stock, purchasing, order and capacity systems, the approved goals and mandates, the active Quality holds and who is named for each human role in [AGENTS/README.md](AGENTS/README.md). You may read, draft and run the exception sweep and the other checks in shadow mode. Bring to a person every decision that is theirs: purchases and standing authority, customer promises, holds, anything physical, and anything that leaves the workspace. Stronger local safeguards stay.

> Adopt this Operations playbook as a design candidate. Read [CORE_RULES.md](CORE_RULES.md), the pinned common contract and [MASTER_PLAYBOOK.md](MASTER_PLAYBOOK.md); inspect the existing operational systems, approved goals, mandates and coverage before proposing any change. Start useful read-only work, reconcile outstanding commitments and exceptions, use existing records, and follow the relevant route in [ROUTES.md](ROUTES.md). Do not make live writes until compatible released pins, authenticated route-specific authority, tested controls and owner launch approval exist. Within proven authority act autonomously; escalate only genuine exceptions. Never override Quality, Finance exposure controls or qualified physical work. Preserve stronger existing safeguards.

Start with [CORE_RULES.md](CORE_RULES.md), [MASTER_PLAYBOOK.md](MASTER_PLAYBOOK.md) and [ROUTES.md](ROUTES.md). Load the relevant route and current policy on demand. [WHY_THIS_PLAYBOOK_EXISTS.md](WHY_THIS_PLAYBOOK_EXISTS.md) is for adoption, not every task. [DEPLOYMENT.md](DEPLOYMENT.md) covers capability, setup and recovery; [RECORDS.md](RECORDS.md) defines interface and record contracts; [SCORECARD.md](SCORECARD.md) defines outcomes; [CONFIG.template.json](CONFIG.template.json) and [RECORDS.template.json](RECORDS.template.json) are inert examples. [VALIDATION.md](VALIDATION.md), [REVIEW.md](REVIEW.md), [UPSTREAM.md](UPSTREAM.md) and [CHANGELOG.md](CHANGELOG.md) are review evidence. The common contract pin is in [COMMON_PIN.md](COMMON_PIN.md); the contract itself is not bundled. Verify [MANIFEST.sha256](MANIFEST.sha256) from package root with `sha256sum -c MANIFEST.sha256` (macOS: `shasum -a 256 -c MANIFEST.sha256`); run `node reference_checks.js` ([reference_checks.js](reference_checks.js)). No installation, connectors or live credentials are included.

This checks the playbook's own files. To check the recipe files in the ZIP too, run `grep '  RECIPES/' SOURCE.txt | sed 's/^ *//' | shasum -a 256 -c -` (Linux: end with `sha256sum -c -`).

## Reading order

1. Always: this file and [CORE_RULES.md](CORE_RULES.md).
2. Your role file, listed in [AGENTS/README.md](AGENTS/README.md). The Lead also reads [MASTER_PLAYBOOK.md](MASTER_PLAYBOOK.md) and, on a new installation, [BOOTSTRAP/FIRST_HOUR.md](BOOTSTRAP/FIRST_HOUR.md).
3. When the task needs it: the route in [ROUTES.md](ROUTES.md) and the recipes and forms it links. [COOKBOOK.md](COOKBOOK.md) lists every recipe used here.

Also read [RECORDS.md](RECORDS.md) for any handoff or commitment, and the form that the route's Forms line names. Do not load every form. [WHY_THIS_PLAYBOOK_EXISTS.md](WHY_THIS_PLAYBOOK_EXISTS.md) is for adoption, not every task.

## What is in this package

- **Rules and control:** [CORE_RULES.md](CORE_RULES.md) (mandatory), [MASTER_PLAYBOOK.md](MASTER_PLAYBOOK.md) (scope, roles, authority and risk, goals, loops and graphs, work engine, safe action protocol, measures, improvement), [ROUTES.md](ROUTES.md) (O01 to O14, each with a Forms line, plus inventory and matching invariants), [COOKBOOK.md](COOKBOOK.md) (shared recipes used here), [CONTROL_AND_INTERFACES.md](CONTROL_AND_INTERFACES.md) (control boundary, records, interfaces, who decides conflicts), [RECORDS.md](RECORDS.md) and [RECORDS.template.json](RECORDS.template.json) (interfaces and records), [SCORECARD.md](SCORECARD.md) (measures), [CONFIG.template.json](CONFIG.template.json) (inert), [COMMON_PIN.md](COMMON_PIN.md) (common architecture pin).
- **Roles:** [AGENTS/](AGENTS/README.md), installable files for the Ops Lead, planning, procurement, inventory and fulfilment, service and field, a small-team pooled specialist, Devil's Advocate, verifier and executor, plus human and other-function role cards ([AGENTS/human-roles.md](AGENTS/human-roles.md)).
- **Set-up:** [BOOTSTRAP/FIRST_HOUR.md](BOOTSTRAP/FIRST_HOUR.md) (thirteen owner questions with safe defaults, after the first question on who fills each role in [AGENTS/README.md](AGENTS/README.md): what is sold, fulfilment model, suppliers, systems, standing purchasing authority, Quality owner, safety), then [DEPLOYMENT.md](DEPLOYMENT.md).
- **Practitioner forms:** [FORMS/](FORMS/README.md), sixteen artefacts (SOP meta-template usable by every function, supplier onboarding and due diligence, supplier scorecard, capacity plan and ATP check, order-to-delivery procedure and exception log, business continuity plan, cost-to-serve calculator, stock count procedure, sales and operations review, installation readiness and proof, cross-border and site transfer, health and safety file, equipment and maintenance register, workplace and office routine, and for the manufacturing module the contract manufacturer file and design-to-cost review), each with a worked example for the fictional company Fernhill ([FORMS/README.md](FORMS/README.md)). Forms grant no authority.
- **Evidence and housekeeping:** [VALIDATION.md](VALIDATION.md), [REVIEW.md](REVIEW.md), [KNOWN_LIMITS.md](KNOWN_LIMITS.md), [reference_checks.js](reference_checks.js), [UPSTREAM.md](UPSTREAM.md), [WHY_THIS_PLAYBOOK_EXISTS.md](WHY_THIS_PLAYBOOK_EXISTS.md), [COMMON_PIN.md](COMMON_PIN.md) (common architecture pin), [CHANGELOG.md](CHANGELOG.md), [NOTICE.md](NOTICE.md), [MANIFEST.sha256](MANIFEST.sha256) (excludes itself).

## Spend fewer tokens

Read the route and the form in hand, not the whole package. Always read in full, never cut: [CORE_RULES.md](CORE_RULES.md), the exact frozen revision under review, the evidence it cites, the authority record, the current Quality hold register and any reservation or stock record that a promise or dispatch depends on. A summary may replace a long page only for orientation, never for a check or a decision. Nothing about token use has been measured for this playbook: NOT CHECKED.

## Recipes in this playbook

A recipe is a step-by-step procedure, usually for one department, that other playbooks can include where it fits. The download includes each recipe this playbook uses, exactly as published, in `RECIPES/` beside this file. **All of them are drafts, and no independent check of them is recorded yet. Prepare and show, and stop before any effect.** Three recipes, `work-with-other-agents`, `one-task-list` and `one-list-of-decisions`, say in their own first step what this stops and what goes on, such as asking another agent; there, that first step counts. Being in this release approves none of them.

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

The ZIP also has `agent-runtime-upgrade`, `agent-teams`, `keep-every-promise`, `register-recurring-responsibility`, `research-notebook` and `trade-secret-capture` (named by a recipe above; draft only: prepare and show) and the recipe contract, `RECIPES/recipe-contract/CONTRACT.md`, which holds the rules every recipe follows. `register-recurring-responsibility` names a Scheduler candidate and a defaults catalogue that are not published; the states that its step 6 needs are in its `FORMS/OCCURRENCE_RECORD.md`.

**Durable memory and resume:** keep a short memory index and resume point with the shared recipe `durable-memory-and-resume` ([`recipes/durable-memory-and-resume/`](../../recipes/durable-memory-and-resume/RECIPE.md)). Memory is a hint, never authority.

**Briefs and scoping (optional reference):** where it helps, the shared recipe `brief-and-scope` ([`recipes/brief-and-scope/`](../../recipes/brief-and-scope/RECIPE.md)) turns a commissioned request into a one-page brief, and a functional spec only where the work needs one. It adds no gate, step or requirement to this playbook and grants no authority.

**Versioning:** this playbook and the documents you build with it (SOPs, processes, policies, templates) follow one scheme, MAJOR.MINOR.PATCH, with drafts marked `-rc.N`; see the shared [versioning recipe](../../recipes/versioning/RECIPE.md) and [`core/VERSIONING.md`](https://github.com/krystianzajac/business-os/blob/main/core/VERSIONING.md).
