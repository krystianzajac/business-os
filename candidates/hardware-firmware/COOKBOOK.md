# Cookbook

Template: COOKBOOK v2

The recipes this playbook uses. A recipe is a step-by-step procedure, usually for one department, that other playbooks can include where it fits. It is kept once in the repository's `recipes/` folder. A recipe grants no authority: the rules and routes of this playbook still decide who may do what.

## Recipes

| Recipe | Routes that use it | What this playbook adds or limits |
|---|---|---|
| [brief-and-scope](../../recipes/brief-and-scope/RECIPE.md) | R1 | The brief names the revision, the digest and the owner's decision; it adds no gate |
| [durable-memory-and-resume](../../recipes/durable-memory-and-resume/RECIPE.md) | R1 to R6 | The resume point also records open approvals with their windows. Memory is a hint, never authority |
| [independent-parallel-verification](../../recipes/independent-parallel-verification/RECIPE.md) | R2, R3 | The verifier repeats the digest and reads the raw readings; a model's verdict is not a reading |
| [register-recurring-responsibility](../../recipes/register-recurring-responsibility/RECIPE.md) | R2, R3, R6 | Each loop is NOT AUTOMATED until a scheduler is tested |
| [versioning](../../recipes/versioning/RECIPE.md) | R1 | A hardware or file revision uses the same MAJOR.MINOR.PATCH scheme |

## Jobs without a recipe

- The flash approval, the first unit, the small batch and the decision to go wider (R3, R4), and a device at a customer (R5).

The Hardware Lead proposes each as a recipe when a second playbook needs it; the repository maintainers decide whether it becomes one.
