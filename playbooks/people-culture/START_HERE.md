# People and culture playbook v1.8.0

Template: START_HERE v2

People and culture playbook v1.8.0, from AI Business OS, created by Krystian Zajac. https://github.com/krystianzajac/business-os. Licence: CC BY-SA 4.0 (software and scripts: Apache-2.0).

**Version 1.8.0, release tag `people-culture-v1.8.0`.** The rules, routes, agent roles and forms for this department. Every route starts switched off or in shadow mode, and the playbook grants no authority by itself: a person switches on what the agents may do. What is new is in [CHANGELOG.md](CHANGELOG.md), what was checked is in [VALIDATION.md](VALIDATION.md) and [REVIEW.md](REVIEW.md), and what to watch for is in [KNOWN_LIMITS.md](KNOWN_LIMITS.md). It requires the Common Architecture v0.2, revision 2026-11-30, SHA-256 `c3586548ea6c58343a82fbe2b1c4945d27846e8b07bca31ac84d710771988d15`. It is a separate page: [read it in the repository](https://github.com/krystianzajac/business-os/blob/main/core/v0.2-candidate/COMMON_ARCHITECTURE.md).

**In use today.** Krystian, who created this project, uses the Business OS playbooks on Krystian's own projects, in Krystian's own business and in businesses of friends. The Coding playbook is at the core of all of that work and has been tested on numerous projects.

Version 1.1.0 changes how the documents are arranged and makes a few controls stricter, listed in [CHANGELOG.md](CHANGELOG.md). No independent review of this version has been done (see [REVIEW.md](REVIEW.md)).

**Links in this playbook** are written for the repository. In the ZIP, open a linked recipe in the `RECIPES/` folder beside this file. Any other link that leaves this playbook opens only in the [repository](https://github.com/krystianzajac/business-os/tree/main), on its main branch, which can be newer than this version.

In this playbook "people" means everyone who does the work: human staff and AI agents. The two are treated differently where law, rights and dignity require it. Agents are not employees. Humans are not optimisation targets.

**Use at your own risk.** This playbook is general information. It is not legal, financial, tax, employment, security or other professional advice. It is provided as is, without warranty of any kind. Whoever adopts it, and whoever runs agents with it, is responsible for what those agents do: test every route in shadow mode first, and keep the human approvals it names. To the extent the law allows, no liability is accepted for any loss or damage arising from its use. The full disclaimer is in the repository and in every release ZIP.

Read the [known limits](KNOWN_LIMITS.md) before relying on this playbook.

## Not met at 1.8.0

This playbook set the conditions and limits below for its own release, adoption or live use. Version 1.8.0 carries them over from 1.0.0 unchanged. The conditions are not met, except for a check marked as done in its row, and the limits still apply. The text of this version has these conditions not met. **Every condition must be met before live use.** Where one says "release" or "adoption", it now applies before live use.

| Condition or limit, word for word | Where |
|---|---|
| "Do not install as an approved standard; reconcile against the adopted common version before release and keep existing stronger HR, legal and access controls." | this page |
| "Copy-ready adoption instruction (only after reviewed release)" | this page |
| "No live action until the relevant installation gate is passed." | this page |
| "adoption BLOCKED pending central decision (maintainer)" | [VALIDATION.md](VALIDATION.md) |
| "real triggers BLOCKED (IT)" | [VALIDATION.md](VALIDATION.md) |
| "enforcement BLOCKED (people owner, IT)" | [VALIDATION.md](VALIDATION.md) |
| "no clean extraction test (architect)" | [VALIDATION.md](VALIDATION.md) (done for 1.0.0: clean extraction) |
| "independent review BLOCKED (maintainer)" | [VALIDATION.md](VALIDATION.md) |
| "Release not authorised." | [VALIDATION.md](VALIDATION.md) |
| "AGENT_ACCEPTANCE and LIVE_INTEGRATION: not executed; blocked pending installation and approved sandbox. All live routes disabled." | [VALIDATION.md](VALIDATION.md) |
| "Run credential isolation CI-01 to CI-10 before any connector." | [DEPLOYMENT.md](DEPLOYMENT.md) |
| Credential isolation for People agents: "common CI-01 to CI-10; not run" | [VALIDATION.md](VALIDATION.md) |
| "Adviser confirms jurisdiction rules before any human-facing route." | [DEPLOYMENT.md](DEPLOYMENT.md) |
| "No production readiness and no legal-compliance claim. Jurisdiction rules must be verified by qualified advisers at deployment." | [VALIDATION.md](VALIDATION.md) |

Status: text only, no operational authorisation and no legal-compliance claim. Compatibility target: Common Architecture v0.2 candidate, revision 2026-11-30 (XFI-01 to XFI-07, scenarios 30 to 33). Released pins are unchanged. Reconcile against the adopted common version before release and keep existing stronger HR, legal and access controls.

## How we work

These four principles apply to all work under this playbook. They never override a safety rule or an approval.

- 🐸 **Boiling Frog Protocol: stay focused.** Compare the work with the last plan the owner approved, not with last week. Report slow drift before it becomes a crisis.
- ✂️ **Ruthless Simplicity Protocol: keep it simple.** Delete or simplify before you add. Never remove a safeguard to make something simpler.
- 🏀 **Ball Non-Dropping Protocol: never drop a ball.** Give every commitment an owner and a date. Say at once when it is late or blocked.
- **Kitchen Council: decide better together.** For a decision that is hard or costly to reverse, ask for independent views before anyone sees the others, and keep the disagreements. The owner decides, not the council.

## Adoption instruction

Take the role of the People Lead ([AGENTS/lead.md](AGENTS/lead.md)). Inspect first the existing HR record, payroll, identity directory and task board, any role register already kept, and who is named for each human role in [AGENTS/README.md](AGENTS/README.md). In shadow you may read and draft. Once a route is enabled you may run P1 logistics within approved templates and caps. Bring to a person every reserved decision, which are hiring, rejection, dismissal, discipline, pay, a human performance outcome and the assignment of an accountable role, and anything that leaves the workspace. Stronger local safeguards stay.

Copy-ready adoption instruction (only after reviewed release):

> Adopt the pinned People and culture playbook alongside our existing HR, payroll, identity and task systems and authenticated policies. Take responsibility for role clarity, onboarding, development, fair process and continuity for our human staff and AI agents. Read [CORE_RULES.md](CORE_RULES.md), [MASTER_PLAYBOOK.md](MASTER_PLAYBOOK.md), the private profile and the relevant route in [ROUTES.md](ROUTES.md). Prepare evidence and coordinate; never decide hiring, dismissal, discipline, pay or assignment of an accountable role. For people decisions, support qualified HR and legal judgement, never replace it. No monitoring of individuals beyond what our authenticated policy and the law allow. No live action until the relevant installation gate is passed.

First session or resume: check identity, current policy, revocations and the authoritative HR and task state; load only the role and route you need. Lead picks the highest-value ready work. Keep one decision queue and carry on with unrelated safe work when something is blocked.

From the package root run `node policy_model.js` and `shasum -a 256 -c MANIFEST.sha256` (Linux: `sha256sum -c`). No credentials or network needed. The files are [policy_model.js](policy_model.js) and [MANIFEST.sha256](MANIFEST.sha256) (it excludes itself). [CONFIG.example.json](CONFIG.example.json) is for a private copy only, with all routes disabled.

This checks the playbook's own files. To check the recipe files in the ZIP too, run `grep '  RECIPES/' SOURCE.txt | sed 's/^ *//' | shasum -a 256 -c -` (Linux: end with `sha256sum -c -`).

## Reading order

1. Always: this file and [CORE_RULES.md](CORE_RULES.md).
2. Your role file, listed in [AGENTS/README.md](AGENTS/README.md). The Lead also reads [MASTER_PLAYBOOK.md](MASTER_PLAYBOOK.md) and, on a new installation, [BOOTSTRAP/FIRST_HOUR.md](BOOTSTRAP/FIRST_HOUR.md).
3. When the task needs it: the route in [ROUTES.md](ROUTES.md) and the recipes and forms it links. [COOKBOOK.md](COOKBOOK.md) lists every recipe used here.

Load [CONTROL_AND_INTERFACES.md](CONTROL_AND_INTERFACES.md) for any record about an individual, access change, handoff or decision. Do not load every form.

## What is in this package

- **Rules and control:** [CORE_RULES.md](CORE_RULES.md) (mandatory), [MASTER_PLAYBOOK.md](MASTER_PLAYBOOK.md) (roles, risk, work engine, goals, loops and graphs, rhythms, scorecard), [ROUTES.md](ROUTES.md) (R01 to R11, with R03 agent performance and role mobility, each with a Forms line), [COOKBOOK.md](COOKBOOK.md) (shared recipes used here), [CONTROL_AND_INTERFACES.md](CONTROL_AND_INTERFACES.md) (control boundary, records, interfaces, who decides conflicts).
- **Roles:** [AGENTS/](AGENTS/README.md), one installable file each for the People Lead ([AGENTS/lead.md](AGENTS/lead.md)), pooled People specialist ([AGENTS/people-specialist.md](AGENTS/people-specialist.md)), Devil's Advocate ([AGENTS/devils-advocate.md](AGENTS/devils-advocate.md)) and independent verifier ([AGENTS/verifier.md](AGENTS/verifier.md)), plus human role cards for the people owner, qualified adviser, role owner and case handler ([AGENTS/human-roles.md](AGENTS/human-roles.md)).
- **Set-up:** [BOOTSTRAP/FIRST_HOUR.md](BOOTSTRAP/FIRST_HOUR.md) (thirteen owner questions with safe defaults: the people in the roles, HR system, adviser, policies, approvers, agent directory, role register), then [DEPLOYMENT.md](DEPLOYMENT.md).
- **Practitioner forms:** [FORMS/](FORMS/README.md), thirteen artefacts (role card for humans and agents, hiring scorecard and structured interview kit, agent qualification record wrapping `recipes/qualify-agent-for-role/`, onboarding plan, offboarding checklist with access read-back, one-to-one and performance review, skills and succession matrix, UK contractor engagement checklist, management overhead log, team experience programme, company policy pack, pay, benefits and promises review, training and product knowledge plan), each with a worked example for the fictional company Fernhill. Forms grant no authority, and their employment law content supports, never replaces, qualified HR or legal advice.
- **Configuration:** [CONFIG.example.json](CONFIG.example.json), a private copy only, with all routes disabled.
- **Evidence and housekeeping:** [VALIDATION.md](VALIDATION.md), [REVIEW.md](REVIEW.md), [KNOWN_LIMITS.md](KNOWN_LIMITS.md), [policy_model.js](policy_model.js), [UPSTREAM.md](UPSTREAM.md) (proposed common changes only), [WHY_THIS_PLAYBOOK_EXISTS.md](WHY_THIS_PLAYBOOK_EXISTS.md), [CHANGELOG.md](CHANGELOG.md), [NOTICE.md](NOTICE.md), [MANIFEST.sha256](MANIFEST.sha256) (excludes itself).

## Spend fewer tokens

Read the route and the form in hand, not the whole package. Always read in full, never cut: [CORE_RULES.md](CORE_RULES.md), the exact frozen revision under review, the evidence it cites, any record about one person's access or a reserved decision, the authority record and any hold. A summary may replace a long page only for orientation, never for a check or a decision. Nothing about token use has been measured for this playbook: NOT CHECKED.

## Recipes in this playbook

A recipe is a step-by-step procedure, usually for one department, that other playbooks can include where it fits. The download includes each recipe this playbook uses, exactly as published, in `RECIPES/` beside this file. **All of them are drafts, and no independent check of them is recorded yet. Prepare and show, and stop before any effect.** Three recipes, `work-with-other-agents`, `one-task-list` and `one-list-of-decisions`, say in their own first step what this stops and what goes on, such as asking another agent; there, that first step counts. Being in this release approves none of them.

| Recipe | Use it when | Version and status | In the ZIP | Use it for |
|---|---|---|---|---|
| [brief-and-scope](../../recipes/brief-and-scope/RECIPE.md) | Someone commissions work and it needs a one-page brief | v0.2.0-rc.1, candidate | `RECIPES/brief-and-scope/RECIPE.md` | Draft only: prepare and show |
| [durable-memory-and-resume](../../recipes/durable-memory-and-resume/RECIPE.md) | An agent must stop, hand over and carry on without losing its place | v0.3.0-rc.1, candidate | `RECIPES/durable-memory-and-resume/RECIPE.md` | Draft only: prepare and show |
| [onboard-agent-identity](../../recipes/onboard-agent-identity/RECIPE.md) | A new agent joins, or an agent uses a person's login | v0.1.0-rc.1, candidate (draft, not approved) | `RECIPES/onboard-agent-identity/RECIPE.md` | Draft only: prepare and show |
| [qualify-agent-for-role](../../recipes/qualify-agent-for-role/RECIPE.md) | An agent first takes a role, or its performance is in question | v0.3.0-rc.2, candidate (draft, not approved) | `RECIPES/qualify-agent-for-role/RECIPE.md` | Draft only: prepare and show |
| [versioning](../../recipes/versioning/RECIPE.md) | You change a document that the business relies on more than once | v0.1.0-rc.1, candidate | `RECIPES/versioning/RECIPE.md` | Draft only: prepare and show |
| [stay-current](../../recipes/stay-current/RECIPE.md) | You set up the playbook and want to hear when a newer version is published | v0.1.0-rc.1, candidate | `RECIPES/stay-current/RECIPE.md` | Draft only: prepare and show |
| [copywriting](../../recipes/copywriting/RECIPE.md) | You write anything another person will read | v0.1.0-rc.1, candidate | `RECIPES/copywriting/RECIPE.md` | Draft only: prepare and show |
| [weekly-retro](../../recipes/weekly-retro/RECIPE.md) | You hold the weekly retro | v0.1.0-rc.1, candidate | `RECIPES/weekly-retro/RECIPE.md` | Draft only: prepare and show |
| [one-list-of-decisions](../../recipes/one-list-of-decisions/RECIPE.md) | More than one agent works for a person | v0.1.0-rc.1, candidate | `RECIPES/one-list-of-decisions/RECIPE.md` | Draft only: prepare and show |
| [work-with-other-agents](../../recipes/work-with-other-agents/RECIPE.md) | More than one agent works for a person or on one result | v0.1.0-rc.1, candidate | `RECIPES/work-with-other-agents/RECIPE.md` | Draft only: prepare and show |
| [one-task-list](../../recipes/one-task-list/RECIPE.md) | More than one worker, person or agent, can pick up the same work | v0.1.0-rc.1, candidate | `RECIPES/one-task-list/RECIPE.md` | Draft only: prepare and show |
| [company-knowledge-pages](../../recipes/company-knowledge-pages/RECIPE.md) | More than one person or agent relies on the same facts, such as prices or opening times | v0.1.0-rc.1, candidate | `RECIPES/company-knowledge-pages/RECIPE.md` | Draft only: prepare and show |

**Check for a newer version by hand:** open the [published release list](https://raw.githubusercontent.com/krystianzajac/business-os/main/releases.json), find this playbook's entry, take its published version (the entry's own `version` when `published` is true, otherwise `last_published.version`; an entry for a candidate keeps the last published version there), and compare it with the number in the first line of this file. If the list shows a newer one, read that version's change log, section "If you are on", before you change anything. The shared recipe `stay-current` does this check on a schedule and asks the owner before any upgrade. Nothing here installs a version by itself.

The ZIP also has `agent-runtime-upgrade`, `agent-teams`, `independent-parallel-verification`, `keep-every-promise`, `register-recurring-responsibility`, `research-notebook` and `trade-secret-capture` (named by a recipe above; draft only: prepare and show) and the recipe contract, `RECIPES/recipe-contract/CONTRACT.md`, which holds the rules every recipe follows. `register-recurring-responsibility` names a Scheduler candidate and a defaults catalogue that are not published; the states that its step 6 needs are in its `templates/OCCURRENCE_RECORD.md`.

**Durable memory and resume:** keep a short memory index and resume point with the shared recipe `durable-memory-and-resume` ([`recipes/durable-memory-and-resume/`](../../recipes/durable-memory-and-resume/RECIPE.md)). Memory is a hint, never authority.

**Briefs and scoping (optional reference):** where it helps, the shared recipe `brief-and-scope` ([`recipes/brief-and-scope/`](../../recipes/brief-and-scope/RECIPE.md)) turns a commissioned request into a one-page brief, and a functional spec only where the work needs one. It adds no gate, step or requirement to this playbook and grants no authority.

**Versioning:** this playbook and the documents you build with it (SOPs, processes, policies, templates) follow one scheme, MAJOR.MINOR.PATCH, with drafts marked `-rc.N`; see the shared [versioning recipe](../../recipes/versioning/RECIPE.md) and [`core/VERSIONING.md`](https://github.com/krystianzajac/business-os/blob/people-culture-v1.0.0/core/VERSIONING.md).
