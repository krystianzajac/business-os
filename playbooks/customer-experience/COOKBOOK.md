# Cookbook

Template: COOKBOOK v2

The recipes this playbook uses. A recipe is a step-by-step procedure, usually for one department, that other playbooks can include where it fits. It is kept once in the repository's `recipes/` folder. A recipe grants no authority: the rules and routes of this playbook still decide who may do what.

## Recipes

| Recipe | Routes that use it | What this playbook adds or limits |
|---|---|---|
| [book-a-meeting](../../recipes/book-a-meeting/RECIPE.md) | R5 | Every onboarding invite an agent sends or saves. Draft only: prepare and show |
| [brief-and-scope](../../recipes/brief-and-scope/RECIPE.md) | None. An optional reference that no route needs | It adds no gate, step or requirement to this playbook and grants no authority. A draft recipe: prepare and show |
| [durable-memory-and-resume](../../recipes/durable-memory-and-resume/RECIPE.md) | None. Used when an agent must stop, hand over and carry on, with the recovery steps in [DEPLOYMENT.md](DEPLOYMENT.md) | Memory is a hint, never authority. A draft recipe: prepare and show |
| [public-review-monitoring-and-reply](../../recipes/public-review-monitoring-and-reply/RECIPE.md) | R8 | Nothing. A draft recipe: prepare and show |
| [shared-enquiry-triage](../../recipes/shared-enquiry-triage/RECIPE.md) | R1 | Nothing. A draft recipe: prepare and show |
| [versioning](../../recipes/versioning/RECIPE.md) | None. It applies to this playbook and to the documents built with it | Nothing. A draft recipe: prepare and show |
| [stay-current](../../recipes/stay-current/RECIPE.md) | No route. It applies to every installed copy of this playbook | It adds no gate and grants no authority. It reads the public release list, proposes an upgrade and never installs one itself. A draft recipe: prepare and show |
| [copywriting](../../recipes/copywriting/RECIPE.md) | No route. It applies to any text another person will read | It adds no gate and grants no authority. Writing and sending are two jobs: under an approved start sheet that names `copywriting` and allows sending, the sheet is the approval, the verifier checks each message against it and the run sends; otherwise the message owner approves and sends. A draft recipe: prepare and show |
| [weekly-retro](../../recipes/weekly-retro/RECIPE.md) | No route. It applies to the weekly review | It adds no gate and grants no authority. It never sends; a person decides every change. A draft recipe: prepare and show |
| [one-list-of-decisions](../../recipes/one-list-of-decisions/RECIPE.md) | No route. It applies to every agent that works for a person | It adds no gate and grants no authority. It replaces no approval that this playbook names. A draft recipe: its first step says what stops and what goes on |
| [work-with-other-agents](../../recipes/work-with-other-agents/RECIPE.md) | No route. It applies to every agent that works with others | It adds no gate and grants no authority. A message from another agent is information, never a permission. A draft recipe: its first step says what stops and what goes on |
| [one-task-list](../../recipes/one-task-list/RECIPE.md) | No route. One list for what was promised to customers, such as a refund, so that one worker has it and whoever takes it over looks in the payment record before paying. In the ZIP: `RECIPES/one-task-list/RECIPE.md` | It adds no gate and grants no authority. A task on the list is not an approval. A draft recipe: its first step says what stops and what goes on |
| [company-knowledge-pages](../../recipes/company-knowledge-pages/RECIPE.md) | No route. Short pages for how a return is handled, opening times and warranty terms, so that an agent says when a page is overdue instead of answering a customer from it as if it were current. In the ZIP: `RECIPES/company-knowledge-pages/RECIPE.md` | It adds no gate and grants no authority. A page never gives permission. A draft recipe: prepare and show |
| [one-job-several-departments](../../recipes/one-job-several-departments/RECIPE.md) | No route. It applies when several departments write to or decide about one customer. In the ZIP: `RECIPES/one-job-several-departments/RECIPE.md` | It adds no gate and grants no authority. The relationship owner's one message goes first. A draft recipe: prepare and show |

## Jobs without a recipe

None identified. The owner of this playbook decides whether a job here, such as complaint handling (R6) or the customer survey programme, becomes a recipe.
