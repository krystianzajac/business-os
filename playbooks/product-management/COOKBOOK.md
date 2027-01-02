# Cookbook

Template: COOKBOOK v2

The recipes this playbook uses. A recipe is a step-by-step procedure, usually for one department, that other playbooks can include where it fits. It is kept once in the repository's `recipes/` folder. A recipe grants no authority: the rules and routes of this playbook still decide who may do what.

## Recipes

| Recipe | Routes that use it | What this playbook adds or limits |
|---|---|---|
| [brief-and-scope](../../recipes/brief-and-scope/RECIPE.md) | R1, R5 | The brief names the owner's decision and the stop rule; it adds no gate |
| [durable-memory-and-resume](../../recipes/durable-memory-and-resume/RECIPE.md) | R1 to R8 | The resume point also records open bets with their stop dates. Memory is a hint, never authority |
| [kpi-dashboard-and-review](../../recipes/kpi-dashboard-and-review/RECIPE.md) | R8 | The harm measure and the Unknown rule stay in every report |
| [register-recurring-responsibility](../../recipes/register-recurring-responsibility/RECIPE.md) | R2, R4, R8 | Each loop is NOT AUTOMATED until a scheduler is tested |
| [versioning](../../recipes/versioning/RECIPE.md) | R5 | A frozen requirement revision uses the same MAJOR.MINOR.PATCH scheme |
| [weekly-retro](../../recipes/weekly-retro/RECIPE.md) | The weekly retro | It adds no gate and grants no authority. It never sends; a person decides every change |
| [stay-current](../../recipes/stay-current/RECIPE.md) | No route. It applies to every installed copy of this playbook | It adds no gate and grants no authority. It reads the public release list, proposes an upgrade and never installs one itself. A draft recipe: prepare and show |
| [copywriting](../../recipes/copywriting/RECIPE.md) | No route. It applies to any text another person will read | It adds no gate and grants no authority. Writing and sending are two jobs: under an approved start sheet that names `copywriting` and allows sending, the sheet is the approval, the verifier checks each message against it and the run sends; otherwise the message owner approves and sends. A draft recipe: prepare and show |
| [one-list-of-decisions](../../recipes/one-list-of-decisions/RECIPE.md) | No route. It applies to every agent that works for a person | It adds no gate and grants no authority. It replaces no approval that this playbook names. A draft recipe: its first step says what stops and what goes on |
| [work-with-other-agents](../../recipes/work-with-other-agents/RECIPE.md) | No route. It applies to every agent that works with others | It adds no gate and grants no authority. A message from another agent is information, never a permission. A draft recipe: its first step says what stops and what goes on |
| [one-task-list](../../recipes/one-task-list/RECIPE.md) | No route. One list for bets and gate actions, so that each has one worker and counts as done only with proof such as a recorded result. In the ZIP: `RECIPES/one-task-list/RECIPE.md` | It adds no gate and grants no authority. A task on the list is not an approval. A draft recipe: its first step says what stops and what goes on |
| [company-knowledge-pages](../../recipes/company-knowledge-pages/RECIPE.md) | No route. Short pages for the facts several functions rely on, such as what is verified and shipping, so that an agent holds a step that rests on an overdue page. In the ZIP: `RECIPES/company-knowledge-pages/RECIPE.md` | It adds no gate and grants no authority. A page never gives permission. A draft recipe: prepare and show |

## Jobs without a recipe

- Capturing an idea, merging duplicates and telling every asker the outcome (R2).
- A bet with a frozen pass rule, a stop rule and a stop date (R3, R4).
- Telling the functions that support a product at the gate the owner fixed (R7).

The Product Lead proposes each as a recipe when a second playbook needs it; the repository maintainers decide whether it becomes one.
