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

## Jobs without a recipe

- Capturing an idea, merging duplicates and telling every asker the outcome (R2).
- A bet with a frozen pass rule, a stop rule and a stop date (R3, R4).
- Telling the functions that support a product at the gate the owner fixed (R7).

The Product Lead proposes each as a recipe when a second playbook needs it; the repository maintainers decide whether it becomes one.
