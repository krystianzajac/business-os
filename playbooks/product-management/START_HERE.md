# Product management playbook v0.1.0

Template: START_HERE v2

Product management playbook v0.1.0, from AI Business OS, created by Krystian Zajac. https://github.com/krystianzajac/business-os. Licence: CC BY-SA 4.0 (software and scripts: Apache-2.0).

**Version 0.1.0, release tag `product-management-v0.1.0`.** It helps an owner decide what to offer or build next, and what to stop. Every route starts switched off or in shadow mode, and the playbook grants no authority by itself: a person switches on what the agents may do. What is new is in [CHANGELOG.md](CHANGELOG.md), what was checked is in [VALIDATION.md](VALIDATION.md) and [REVIEW.md](REVIEW.md), and what to watch for is in [KNOWN_LIMITS.md](KNOWN_LIMITS.md). It requires the Common Architecture v0.2, revision 2026-11-30, SHA-256 `c3586548ea6c58343a82fbe2b1c4945d27846e8b07bca31ac84d710771988d15`. It is a separate page: [read it in the repository](https://github.com/krystianzajac/business-os/blob/main/core/v0.2-candidate/COMMON_ARCHITECTURE.md).

**What it does for an owner.** It keeps you working on the right thing. You say what you want this quarter, which customer problem stands in the way, and what small, cheap test would show whether your idea helps. The agent drafts, tracks and reminds. It tells you on a date you set when something is not working, so that you can stop it. You decide: nothing starts on an idea until you mark it *next*.

**Try one job first: the one-page plan (R1 in [ROUTES.md](ROUTES.md)).** Thirty minutes: one goal with a number and a date, the one customer problem to solve first, one small bet, and the date you will stop it if it has not worked. Then, once a week, look at the list of new ideas and mark each one next, later, drop or leave open (R2). That is enough to start, and one person can run it.

**Never start with** a score formula, a roadmap, stage gates, a requirements document or a launch checklist. They help when you have more ideas than time, or a team to coordinate. Before that they are paperwork. A one-person business can leave out R6 and R7, use R5 only when someone else builds, and use only two forms: the [goals and problems](FORMS/GOALS_AND_PROBLEMS.md) page and the [idea list](FORMS/IDEA_LIST.md), which needs no scores until there are more ideas than time.

**Links in this playbook** are written for the repository. In the ZIP, open a linked recipe in the `RECIPES/` folder beside this file. Any other link that leaves this playbook opens only in the [repository](https://github.com/krystianzajac/business-os/tree/main), on its main branch, which can be newer than this version.

**Use at your own risk.** This playbook is general information. It is not legal, financial, tax, employment, security or other professional advice. It is provided as is, without warranty of any kind. Whoever adopts it, and whoever runs agents with it, is responsible for what those agents do: test every route in shadow mode first, and keep the human approvals it names. To the extent the law allows, no liability is accepted for any loss or damage arising from its use. The full disclaimer is in the repository and in every release ZIP.

Read the [known limits](KNOWN_LIMITS.md) before relying on this playbook.

## Not met at 0.1.0

This playbook set the condition below for its own release. The condition is not met, and the text of this version has it not met. **It must be met before live use.** Where it says "release", it now applies before live use.

| Condition or limit, word for word | Where |
|---|---|
| "Before any release, reconcile this package with the adopted contract and pin that; keep any stronger existing control." | [COMMON_PIN.md](COMMON_PIN.md) |

## How we work

These four principles apply to all work under this playbook. They never override a safety rule or an approval.

- 🐸 **Boiling Frog Protocol: stay focused.** Compare the work with the last plan the owner approved, not with last week. Report slow drift before it becomes a crisis.
- ✂️ **Ruthless Simplicity Protocol: keep it simple.** Delete or simplify before you add. Never remove a safeguard to make something simpler.
- 🏀 **Ball Non-Dropping Protocol: never drop a ball.** Give every commitment an owner and a date. Say at once when it is late or blocked.
- **Kitchen Council: decide better together.** For a decision that is hard or costly to reverse, ask for independent views before anyone sees the others, and keep the disagreements. The owner decides, not the council.

## Adoption instruction

Take the role of the Product Lead ([AGENTS/lead.md](AGENTS/lead.md)). Inspect first, read-only: the owner's goals and limits, the existing idea list and decision queue, the customer records and usage data you may read, who is named for each role in [AGENTS/README.md](AGENTS/README.md), and what other agents already do. You may read, draft, score and run the weekly review in shadow mode. Do not start work on an idea the owner has not marked next, contact a customer, publish, spend, or change a live product, price or promise: those belong to a person. Where a decision is marked *owner decides*, use the starting point only in shadow mode and ask once. Stronger local safeguards stay.

## Reading order

1. Always: this file and [CORE_RULES.md](CORE_RULES.md).
2. Your role file, listed in [AGENTS/README.md](AGENTS/README.md). The Lead also reads [MASTER_PLAYBOOK.md](MASTER_PLAYBOOK.md) and, on a new installation, [BOOTSTRAP/FIRST_HOUR.md](BOOTSTRAP/FIRST_HOUR.md).
3. When the task needs it: the route in [ROUTES.md](ROUTES.md) and the recipes and forms it links. [COOKBOOK.md](COOKBOOK.md) lists every recipe used here.

**First run:** no mandate, private profile or forms exist yet, so the FIRST_HOUR defaults apply. Read this file, CORE_RULES, [FIRST_HOUR](BOOTSTRAP/FIRST_HOUR.md) and R1 and R2 in [ROUTES.md](ROUTES.md), and nothing else. **Every later run:** items 1 to 3, plus the owner's mandate and private profile.

## What is in this package

- **Rules and control:** [CORE_RULES.md](CORE_RULES.md) (mandatory), [MASTER_PLAYBOOK.md](MASTER_PLAYBOOK.md) (roles, risk and modes, loops, measures), [ROUTES.md](ROUTES.md) (eight routes), [COOKBOOK.md](COOKBOOK.md) (recipes used), [CONTROL_AND_INTERFACES.md](CONTROL_AND_INTERFACES.md) (control boundary, records, handoffs, who decides conflicts).
- **Roles:** [AGENTS/](AGENTS/README.md): the [Product Lead](AGENTS/lead.md), [practitioner](AGENTS/practitioner.md), [verifier](AGENTS/verifier.md), the standing [devil's advocate](AGENTS/devils-advocate.md) and the [human cards](AGENTS/human-roles.md).
- **Set-up:** [BOOTSTRAP/FIRST_HOUR.md](BOOTSTRAP/FIRST_HOUR.md) (the owner's questions, with safe defaults), then [DEPLOYMENT.md](DEPLOYMENT.md).
- **Forms:** [FORMS/](FORMS/README.md): eight, each with an invented worked example. Forms grant no authority.
- **Check:** [policy_model.py](policy_model.py), a small offline model of the experiment pass rule, the idea score and the gate decision, with its tests. Standard library only; it reads no live record. `python3 -I -B policy_model.py --package` in this folder checks its files against the checksum lists.
- **Evidence and housekeeping:** [VALIDATION.md](VALIDATION.md), [REVIEW.md](REVIEW.md), [KNOWN_LIMITS.md](KNOWN_LIMITS.md), [WHY_THIS_PLAYBOOK_EXISTS.md](WHY_THIS_PLAYBOOK_EXISTS.md), [COMMON_PIN.md](COMMON_PIN.md), [CHANGELOG.md](CHANGELOG.md), [NOTICE.md](NOTICE.md), the list of bundled recipes [RECIPES.sha256](RECIPES.sha256) and [SHA256SUMS.txt](SHA256SUMS.txt) (every file of the playbook except itself).

## Spend fewer tokens

Read the route and the form in hand, not the whole package. Always read in full, never cut: [CORE_RULES.md](CORE_RULES.md), the owner's recorded mandate and private profile, the frozen plan and its exact revision, the counts behind any result, and any record of permission to contact people. A summary may orient a reader, never replace a check or a decision. Nothing about token use has been measured for this playbook: NOT CHECKED.

## Where this playbook stops

Each line says who decides in an overlap, following the text of the other playbooks.

- **GTM** owns market research, positioning, claims and the proposal of a price; this playbook owns the customer problem and confirms what is true and shipping. In an overlap the owner decides a price, and GTM's named approver decides a claim once Product has confirmed the fact.
- **Project management** coordinates the plan, dates and risks of admitted work, and the function that supplies the people confirms capacity; this playbook owns what and why, requirements and acceptance. In an overlap the executive owner decides (the owner, in a small business).
- **Customer experience** runs the case and keeps the feedback record, Finance carries out refunds and Operations the replacement; this playbook decides what to do with the themes, and a fault goes to Customer experience at once. In an overlap Customer experience decides the case and the owner decides a change.
- **Coding** makes one change, from the what and why to a release; this playbook supplies the what and why. In an overlap the owner decides whether the change meets the requirement, and the project's release gate decides whether it ships.

## Recipes in this playbook

A recipe is a step-by-step procedure, usually for one department, that other playbooks can include where it fits. The download includes each recipe this playbook uses, exactly as published, in `RECIPES/` beside this file. **All of them are drafts, and no independent check of them is recorded yet. Prepare and show, and stop before any effect.** Three recipes, `work-with-other-agents`, `one-task-list` and `one-list-of-decisions`, say in their own first step what this stops and what goes on, such as asking another agent; there, that first step counts. Being in this release approves none of them. A first run needs none of them. This playbook adds no recipe of its own. [COOKBOOK.md](COOKBOOK.md) says which route uses which.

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
| [register-recurring-responsibility](../../recipes/register-recurring-responsibility/RECIPE.md) | A duty comes back on a schedule and must not be forgotten | v0.2.0-rc.1, candidate | `RECIPES/register-recurring-responsibility/RECIPE.md` | Draft only: prepare and show |
| [kpi-dashboard-and-review](../../recipes/kpi-dashboard-and-review/RECIPE.md) | You set up how a function measures itself, and at each review | v0.1.0-rc.1, candidate | `RECIPES/kpi-dashboard-and-review/RECIPE.md` | Draft only: prepare and show |

**Check for a newer version by hand:** open the [published release list](https://raw.githubusercontent.com/krystianzajac/business-os/main/releases.json), find this playbook's entry, take its published version (the entry's own `version` when `published` is true, otherwise `last_published.version`; an entry for a candidate keeps the last published version there), and compare it with the number in the first line of this file. If the list shows a newer one, read that version's change log, section "If you are on", before you change anything. The shared recipe `stay-current` does this check on a schedule and asks the owner before any upgrade. Nothing here installs a version by itself.

The ZIP also has `agent-runtime-upgrade`, `agent-teams`, `keep-every-promise`, `research-notebook` and `trade-secret-capture` (named by a recipe above; draft only: prepare and show) and the recipe contract, `RECIPES/recipe-contract/CONTRACT.md`, which holds the rules every recipe follows. `register-recurring-responsibility` names a Scheduler candidate and a defaults catalogue that are not published; the states that its step 6 needs are in its `templates/OCCURRENCE_RECORD.md`.

**Durable memory and resume:** keep a short memory index and resume point with the shared recipe `durable-memory-and-resume` ([`recipes/durable-memory-and-resume/`](../../recipes/durable-memory-and-resume/RECIPE.md)). Memory is a hint, never authority.

**Briefs and scoping (optional reference):** where it helps, the shared recipe `brief-and-scope` ([`recipes/brief-and-scope/`](../../recipes/brief-and-scope/RECIPE.md)) turns a commissioned request into a one-page brief, and a functional spec only where the work needs one. It adds no gate, step or requirement to this playbook and grants no authority.

**Versioning:** this playbook and the documents you build with it (SOPs, processes, policies, templates) follow one scheme, MAJOR.MINOR.PATCH, with drafts marked `-rc.N`; see the shared [versioning recipe](../../recipes/versioning/RECIPE.md) and [`core/VERSIONING.md`](https://github.com/krystianzajac/business-os/blob/main/core/VERSIONING.md).
