# Executive management playbook v1.8.0

Template: START_HERE v2

Executive management playbook v1.8.0, from AI Business OS, created by Krystian Zajac. https://github.com/krystianzajac/business-os. Licence: CC BY-SA 4.0 (software and scripts: Apache-2.0).

**Version 1.8.0, release tag `executive-management-v1.8.0`.** The rules, routes, agent roles and forms for this department. Every route starts switched off or in shadow mode, and the playbook grants no authority by itself: a person switches on what the agents may do. What is new is in [CHANGELOG.md](CHANGELOG.md), what was checked is in [VALIDATION.md](VALIDATION.md) and [REVIEW.md](REVIEW.md), and what to watch for is in [KNOWN_LIMITS.md](KNOWN_LIMITS.md). It requires the Common Architecture v0.2, revision 2026-11-30, SHA-256 `c3586548ea6c58343a82fbe2b1c4945d27846e8b07bca31ac84d710771988d15`. It is a separate page: [read it in the repository](https://github.com/krystianzajac/business-os/blob/main/core/v0.2-candidate/COMMON_ARCHITECTURE.md).

**In use today.** Krystian, who created this project, uses the Business OS playbooks on Krystian's own projects, in Krystian's own business and in businesses of friends. The Coding playbook is at the core of all of that work and has been tested on numerous projects.

**Links in this playbook** are written for the repository. In the ZIP, open a linked recipe in the `RECIPES/` folder beside this file. Any other link that leaves this playbook opens only in the [repository](https://github.com/krystianzajac/business-os/tree/main), on its main branch, which can be newer than this version.

**Use at your own risk.** This playbook is general information. It is not legal, financial, tax, employment, security or other professional advice. It is provided as is, without warranty of any kind. Whoever adopts it, and whoever runs agents with it, is responsible for what those agents do: test every route in shadow mode first, and keep the human approvals it names. To the extent the law allows, no liability is accepted for any loss or damage arising from its use. The full disclaimer is in the repository and in every release ZIP.

Read the [known limits](KNOWN_LIMITS.md) before relying on this playbook.

## Not met at 1.8.0

This playbook set the conditions and limits below for its own release, adoption or live use. Version 1.8.0 carries them over from 1.0.0 unchanged. The conditions are not met, except for a check marked as done in its row, and the limits still apply. The text of this version has these conditions not met. **Every condition must be met before live use.** Where one says "release" or "adoption", it now applies before live use.

| Condition or limit, word for word | Where |
|---|---|
| "adoption BLOCKED pending central decision." | [VALIDATION.md](VALIDATION.md) |
| "Operating model PASS design; real triggers BLOCKED (IT)." | [VALIDATION.md](VALIDATION.md) |
| "Routes PASS design; enforcement BLOCKED." | [VALIDATION.md](VALIDATION.md) |
| "AGENT_ACCEPTANCE and LIVE_INTEGRATION BLOCKED." | [VALIDATION.md](VALIDATION.md) |
| "Adversarial review PASS author-led; independent BLOCKED." | [VALIDATION.md](VALIDATION.md) |
| "Credential isolation BLOCKED until qualified." | [VALIDATION.md](VALIDATION.md) |
| "No clean ZIP extraction test" | [VALIDATION.md](VALIDATION.md) (done for 1.0.0: clean extraction) |
| "All live routes stay disabled until the installation gate in [DEPLOYMENT.md](DEPLOYMENT.md) passes." | this page |
| "Copy-ready adoption instruction (only after reviewed release)" | this page |
| "Do not install as an approved standard." | this page |
| "No production readiness." | [VALIDATION.md](VALIDATION.md) |

Status: text only, no operational authorisation. Compatibility target: Common Architecture v0.2 candidate revision 2026-11-30; the referenced file COMMON_ARCHITECTURE.md of the common architecture v0.2 candidate ([in the repository](https://github.com/krystianzajac/business-os/blob/main/core/v0.2-candidate/COMMON_ARCHITECTURE.md), not in the download) has SHA-256 c3586548ea6c58343a82fbe2b1c4945d27846e8b07bca31ac84d710771988d15 (pin moved 7 December 2026, CHANGELOG). This package references that contract rather than restating or copying it. Released pins are unchanged.

## How we work

These four principles apply to all work under this playbook. They never override a safety rule or an approval.

- 🐸 **Boiling Frog Protocol: stay focused.** Compare the work with the last plan the owner approved, not with last week. Report slow drift before it becomes a crisis.
- ✂️ **Ruthless Simplicity Protocol: keep it simple.** Delete or simplify before you add. Never remove a safeguard to make something simpler.
- 🏀 **Ball Non-Dropping Protocol: never drop a ball.** Give every commitment an owner and a date. Say at once when it is late or blocked.
- **Kitchen Council: decide better together.** For a decision that is hard or costly to reverse, ask for independent views before anyone sees the others, and keep the disagreements. The owner decides, not the council.

## Adoption instruction

Take the role of the Executive Lead ([AGENTS/executive-lead.md](AGENTS/executive-lead.md)). Inspect first the strategic baseline, the board, the open decisions and who is named for each human role in [AGENTS/README.md](AGENTS/README.md). You may read, draft and run the exception sweep and the weekly portfolio review in shadow mode, and decide only inside the authenticated standing mandate. Bring to a person every decision that is theirs, including everything reserved to the human owner and anything that leaves the workspace. Stronger local safeguards stay.

Copy-ready adoption instruction (only after reviewed release):
> Adopt the pinned Executive management playbook alongside our existing strategy, board and portfolio records. Start with the governance charter in [MASTER_PLAYBOOK.md](MASTER_PLAYBOOK.md); it can be adopted on its own. Keep one strategic baseline, one portfolio view on the existing board and one decision queue. Act within the authenticated mandate, manage by exception and bring the human owner decision-ready choices, not status. Never decide a reserved human decision, override a protected Finance, Quality, Legal, Security or People control, or treat a priority as spend authority. All live routes stay disabled until the installation gate in [DEPLOYMENT.md](DEPLOYMENT.md) passes.

First session or resume: verify identity, current policy epoch and revocations, the approved strategic baseline revision, open decisions and their deadlines, and the board's current WIP. Work the highest-value exception first; continue unrelated safe work while anything is blocked. New installation: start with [BOOTSTRAP/FIRST_HOUR.md](BOOTSTRAP/FIRST_HOUR.md).

## Reading order

1. Always: this file and [CORE_RULES.md](CORE_RULES.md).
2. Your role file, listed in [AGENTS/README.md](AGENTS/README.md). The Lead also reads [MASTER_PLAYBOOK.md](MASTER_PLAYBOOK.md) and, on a new installation, [BOOTSTRAP/FIRST_HOUR.md](BOOTSTRAP/FIRST_HOUR.md).
3. When the task needs it: the route in [ROUTES.md](ROUTES.md) and the recipes and forms it links. [COOKBOOK.md](COOKBOOK.md) lists every recipe used here.

Nothing else. Do not load every form.

## What is in this package

- **Rules and control:** [CORE_RULES.md](CORE_RULES.md) (mandatory), [MASTER_PLAYBOOK.md](MASTER_PLAYBOOK.md) (charter, roles, goals, loops and graphs, cadence, scorecard), [ROUTES.md](ROUTES.md) (E01 to E11, each linking its forms), [COOKBOOK.md](COOKBOOK.md) (shared recipes used here), [CONTROL_AND_INTERFACES.md](CONTROL_AND_INTERFACES.md) (authority, decision record, conflicts, interfaces).
- **Roles:** [AGENTS/](AGENTS/README.md), installable role files for the Executive Lead, analyst, Devil's Advocate and verifier. Human owner and deputy are not agent roles; see the charter and deputy card.
- **Set-up:** [BOOTSTRAP/FIRST_HOUR.md](BOOTSTRAP/FIRST_HOUR.md) (eleven owner questions with safe defaults, day-one minimum and the checks before any route leaves SHADOW), then [DEPLOYMENT.md](DEPLOYMENT.md) (bootstrap, security, recovery).
- **Practitioner forms:** [FORMS/](FORMS/README.md): governance charter, strategy one-pager, quarterly OKRs, operating rhythm, decision memo and log, corporate risk register, board and investor update, quarterly business review pack, owner-unavailability card, agent role assignment record, meetings and minutes, monthly function report, sustainability review and founder diary and brief, each with a fictional worked example. Forms grant no authority.
- **Configuration and evidence:** [CONFIG.example.json](CONFIG.example.json) (private copy only, all routes disabled), [policy_model.js](policy_model.js) (synthetic policy model), [VALIDATION.md](VALIDATION.md), [REVIEW.md](REVIEW.md), [KNOWN_LIMITS.md](KNOWN_LIMITS.md).
- **Housekeeping:** [UPSTREAM.md](UPSTREAM.md) (open architecture questions), [WHY_THIS_PLAYBOOK_EXISTS.md](WHY_THIS_PLAYBOOK_EXISTS.md), [CHANGELOG.md](CHANGELOG.md), [NOTICE.md](NOTICE.md), [MANIFEST.sha256](MANIFEST.sha256) (excludes itself).

From the package directory run `node policy_model.js` and `shasum -a 256 -c MANIFEST.sha256` (Linux: `sha256sum -c`). No credentials or network needed.

This checks the playbook's own files. To check the recipe files in the ZIP too, run `grep '  RECIPES/' SOURCE.txt | sed 's/^ *//' | shasum -a 256 -c -` (Linux: end with `sha256sum -c -`).

## Spend fewer tokens

Read the route and the form in hand, not the whole package. Always read in full, never cut: [CORE_RULES.md](CORE_RULES.md), the exact frozen revision under review, the evidence it cites, the authority record and any hold. A summary may replace a long page only for orientation, never for a check or a decision. Nothing about token use has been measured for this playbook: NOT CHECKED.

## Recipes in this playbook

A recipe is a step-by-step procedure, usually for one department, that other playbooks can include where it fits. The download includes each recipe this playbook uses, exactly as published, in `RECIPES/` beside this file. **All of them are drafts, and no independent check of them is recorded yet. Prepare and show, and stop before any effect.** Three recipes, `work-with-other-agents`, `one-task-list` and `one-list-of-decisions`, say in their own first step what this stops and what goes on, such as asking another agent; there, that first step counts. Being in this release approves none of them.

| Recipe | Use it when | Version and status | In the ZIP | Use it for |
|---|---|---|---|---|
| [ai-opportunity-review](../../recipes/ai-opportunity-review/RECIPE.md) | You look for places where AI could help a function, or someone proposes a new AI tool | v0.1.0-rc.1, candidate | `RECIPES/ai-opportunity-review/RECIPE.md` | Draft only: prepare and show |
| [book-a-meeting](../../recipes/book-a-meeting/RECIPE.md) | An agent books, moves or sends a calendar invite | v0.1.0-rc.1, candidate | `RECIPES/book-a-meeting/RECIPE.md` | Draft only: prepare and show |
| [brief-and-scope](../../recipes/brief-and-scope/RECIPE.md) | Someone commissions work and it needs a one-page brief | v0.2.0-rc.1, candidate | `RECIPES/brief-and-scope/RECIPE.md` | Draft only: prepare and show |
| [durable-memory-and-resume](../../recipes/durable-memory-and-resume/RECIPE.md) | An agent must stop, hand over and carry on without losing its place | v0.3.0-rc.1, candidate | `RECIPES/durable-memory-and-resume/RECIPE.md` | Draft only: prepare and show |
| [kpi-dashboard-and-review](../../recipes/kpi-dashboard-and-review/RECIPE.md) | You set up how a function measures itself, and at each review | v0.1.0-rc.1, candidate | `RECIPES/kpi-dashboard-and-review/RECIPE.md` | Draft only: prepare and show |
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
