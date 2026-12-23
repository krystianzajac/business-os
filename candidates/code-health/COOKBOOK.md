# Cookbook

Template: COOKBOOK v2

The recipes this playbook uses. A recipe is a step-by-step procedure, usually for one department, that other playbooks can include where it fits. It is kept once in the repository's `recipes/` folder. A recipe grants no authority: the rules and routes of this playbook still decide who may do what.

## Recipes

| Recipe | Routes that use it | What this playbook adds or limits |
|---|---|---|
| [durable-memory-and-resume](../../recipes/durable-memory-and-resume/RECIPE.md) | R01 to R08 | The resume point also records the last scan date, open merge and open routed tasks. Memory is a hint, never authority |
| [independent-parallel-verification](../../recipes/independent-parallel-verification/RECIPE.md) | R03, R07 | The reviewer works from the exact frozen commit, and a repair means a new review |
| [merge-verified-candidate](../../recipes/merge-verified-candidate/RECIPE.md) | R03 | Only the fix lane, only by an identity other than the author, with the owner's recorded merge mandate, never to bypass branch protection |
| [register-recurring-responsibility](../../recipes/register-recurring-responsibility/RECIPE.md) | R01, R02 | Each loop is NOT AUTOMATED until a scheduler is tested |
| [kpi-dashboard-and-review](../../recipes/kpi-dashboard-and-review/RECIPE.md) | R06 | The harm measure and the Unknown rule are kept in every report |
| [versioning](../../recipes/versioning/RECIPE.md) | R05 | Release notes of a shared base repository use the same MAJOR.MINOR.PATCH scheme |

## Jobs without a recipe

- Triage of a finding into fix, route, owner action on a host setting or accept-with-evidence, with an accepted risk that expires.
- A routed task with a severity deadline and a same-day escalation of a missed date.
- A breaking-change notice with a migration note to every user of a shared repository.

The code steward proposes each as a recipe when a second playbook needs it; the repository maintainers decide whether it becomes one.
