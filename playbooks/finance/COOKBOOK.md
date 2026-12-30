# Cookbook

Template: COOKBOOK v2

The recipes this playbook uses. A recipe is a step-by-step procedure, usually for one department, that other playbooks can include where it fits. It is kept once in the repository's `recipes/` folder. A recipe grants no authority: the rules and routes of this playbook still decide who may do what.

## Recipes

| Recipe | Routes that use it | What this playbook adds or limits |
|---|---|---|
| [label-financial-figures](../../recipes/label-financial-figures/RECIPE.md) | Every route that reports a figure (rule 3 in [CORE_RULES.md](CORE_RULES.md)) | Nothing. A draft recipe: prepare and show |
| [register-recurring-responsibility](../../recipes/register-recurring-responsibility/RECIPE.md) | No route. Step 3 of the incident path, and the yearly and quarterly controls in [FORMS/FINANCE_SETUP_AND_CONTROL_CALENDAR.md](FORMS/FINANCE_SETUP_AND_CONTROL_CALENDAR.md) | While the recipe is draft-only, the entry is prepared and shown, not written. A draft recipe |
| [verify-contact-and-pipeline-history](../../recipes/verify-contact-and-pipeline-history/RECIPE.md) | R10 | A contacted stage needs the outgoing message read back from the sent folder, and a replied stage needs the party's incoming reply. A draft recipe: prepare and show |
| [choose-follow-up-route](../../recipes/choose-follow-up-route/RECIPE.md) | R10 | Draft-only: show the list and the proposed texts, and save or send nothing. A draft recipe |
| [screen-and-enrich-contact-list](../../recipes/screen-and-enrich-contact-list/RECIPE.md) | R10 | Draft-only: show the funnel and stage nothing. Do-not-contact entries are removed before anything is enriched or staged. A draft recipe |
| [ai-opportunity-review](../../recipes/ai-opportunity-review/RECIPE.md) | No route. Yearly check Y4 in [FORMS/FINANCE_SETUP_AND_CONTROL_CALENDAR.md](FORMS/FINANCE_SETUP_AND_CONTROL_CALENDAR.md) | Nothing. A draft recipe: prepare and show |
| [durable-memory-and-resume](../../recipes/durable-memory-and-resume/RECIPE.md) | No route. It applies to every session start and resume | Memory is a hint, never authority. A draft recipe: prepare and show |
| [brief-and-scope](../../recipes/brief-and-scope/RECIPE.md) | No route. An optional reference | It adds no gate, step or requirement to this playbook and grants no authority. A draft recipe: prepare and show |
| [versioning](../../recipes/versioning/RECIPE.md) | No route. It applies to this playbook and to the documents built with it | Nothing. A draft recipe: prepare and show |
| [stay-current](../../recipes/stay-current/RECIPE.md) | No route. It applies to every installed copy of this playbook | It adds no gate and grants no authority. It reads the public release list, proposes an upgrade and never installs one itself. A draft recipe: prepare and show |
| [copywriting](../../recipes/copywriting/RECIPE.md) | No route. It applies to any text another person will read | It adds no gate and grants no authority. It never sends; the person who owns the message approves the draft. A draft recipe: prepare and show |
| [weekly-retro](../../recipes/weekly-retro/RECIPE.md) | No route. It applies to the weekly review | It adds no gate and grants no authority. It never sends; a person decides every change. A draft recipe: prepare and show |
| [one-list-of-decisions](../../recipes/one-list-of-decisions/RECIPE.md) | No route. It applies to every agent that works for a person | It adds no gate and grants no authority. It replaces no approval that this playbook names. A draft recipe: its first step says what stops and what goes on |
| [work-with-other-agents](../../recipes/work-with-other-agents/RECIPE.md) | No route. It applies to every agent that works with others | It adds no gate and grants no authority. A message from another agent is information, never a permission. A draft recipe: its first step says what stops and what goes on |
| [one-task-list](../../recipes/one-task-list/RECIPE.md) | No route. One list for month-end tasks and supplier payments, so that one worker has each payment and whoever takes it over looks in the bank record first, and no invoice is paid twice. In the ZIP: `RECIPES/one-task-list/RECIPE.md` | It adds no gate and grants no authority. A task on the list is not an approval. A draft recipe: its first step says what stops and what goes on |
| [company-knowledge-pages](../../recipes/company-knowledge-pages/RECIPE.md) | No route. Short pages for payment terms, expense limits and the month-end timetable, so that an agent holds a payment when the page it rests on is overdue. In the ZIP: `RECIPES/company-knowledge-pages/RECIPE.md` | It adds no gate and grants no authority. A page never gives permission. A draft recipe: prepare and show |
| [one-job-several-departments](../../recipes/one-job-several-departments/RECIPE.md) | No route. It applies when several departments write to or decide about one customer. In the ZIP: `RECIPES/one-job-several-departments/RECIPE.md` | It adds no gate and grants no authority. The relationship owner's one message goes first. A draft recipe: prepare and show |

## Jobs without a recipe

None identified. The weekday brief and the meeting brief ("Two short briefs" in [MASTER_PLAYBOOK.md](MASTER_PLAYBOOK.md)) are written for finance, but any function could use a short brief for its owner, so they are candidates for a recipe. The owner of this playbook decides whether either becomes one.
