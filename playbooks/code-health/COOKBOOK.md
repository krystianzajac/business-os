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
| [brief-and-scope](../../recipes/brief-and-scope/RECIPE.md) | No route. An optional reference | It adds no gate, step or requirement to this playbook and grants no authority. A draft recipe: prepare and show |
| [stay-current](../../recipes/stay-current/RECIPE.md) | No route. It applies to every installed copy of this playbook | It adds no gate and grants no authority. It reads the public release list, proposes an upgrade and never installs one itself. A draft recipe: prepare and show |
| [copywriting](../../recipes/copywriting/RECIPE.md) | No route. It applies to any text another person will read | It adds no gate and grants no authority. Writing and sending are two jobs: under an approved start sheet that names `copywriting` and allows sending, the sheet is the approval, the verifier checks each message against it and the run sends; otherwise the message owner approves and sends. A draft recipe: prepare and show |
| [weekly-retro](../../recipes/weekly-retro/RECIPE.md) | No route. It applies to the weekly review | It adds no gate and grants no authority. It never sends; a person decides every change. A draft recipe: prepare and show |
| [one-list-of-decisions](../../recipes/one-list-of-decisions/RECIPE.md) | No route. It applies to every agent that works for a person | It adds no gate and grants no authority. It replaces no approval that this playbook names. A draft recipe: its first step says what stops and what goes on |
| [work-with-other-agents](../../recipes/work-with-other-agents/RECIPE.md) | No route. It applies to every agent that works with others | It adds no gate and grants no authority. A message from another agent is information, never a permission. A draft recipe: its first step says what stops and what goes on |
| [one-task-list](../../recipes/one-task-list/RECIPE.md) | No route. One list for routed tasks and fix-lane work, so that each has one worker and counts as done only with proof such as a clean rescan or a merged commit. In the ZIP: `RECIPES/one-task-list/RECIPE.md` | It adds no gate and grants no authority. A task on the list is not an approval. A draft recipe: its first step says what stops and what goes on |
| [company-knowledge-pages](../../recipes/company-knowledge-pages/RECIPE.md) | No route. Short pages for how a finding is triaged and what a fix-lane change may touch, so that an agent holds a step that rests on an overdue page. In the ZIP: `RECIPES/company-knowledge-pages/RECIPE.md` | It adds no gate and grants no authority. A page never gives permission. A draft recipe: prepare and show |

## Jobs without a recipe

- Triage of a finding into fix, route, owner action on a host setting or accept-with-evidence, with an accepted risk that expires.
- A routed task with a severity deadline and a same-day escalation of a missed date.
- A breaking-change notice with a migration note to every user of a shared repository.

The code steward proposes each as a recipe when a second playbook needs it; the repository maintainers decide whether it becomes one.
