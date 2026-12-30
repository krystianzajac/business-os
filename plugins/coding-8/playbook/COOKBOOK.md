# Cookbook

Template: COOKBOOK v2

The recipes this playbook uses. A recipe is a step-by-step procedure, usually for one department, that other playbooks can include where it fits. It is kept once in the repository's `recipes/` folder. A recipe grants no authority: the rules and routes of this playbook still decide who may do what.

## Recipes

| Recipe | Routes that use it | What this playbook adds or limits |
|---|---|---|
| [agent-teams](../../recipes/agent-teams/RECIPE.md) | All routes. Use it when: You set up or run a lead agent with a team of agents. | Nothing added or limited here. This recipe is a candidate and draft-only: prepare and show, and stop before any effect ([START_HERE.md](START_HERE.md)) |
| [brief-and-scope](../../recipes/brief-and-scope/RECIPE.md) | All routes. Use it when: Someone commissions work and it needs a one-page brief. | Nothing added or limited here. This recipe is a candidate and draft-only: prepare and show, and stop before any effect ([START_HERE.md](START_HERE.md)). The recipe's Coding question still names the old `TEMPLATES/` records: read [FORMS/TASK_CARD.md](FORMS/TASK_CARD.md) for a small change, [FORMS/PRODUCT_BRIEF.md](FORMS/PRODUCT_BRIEF.md) for a new product and [FORMS/FEATURE_SPEC.md](FORMS/FEATURE_SPEC.md) for a spec. |
| [durable-memory-and-resume](../../recipes/durable-memory-and-resume/RECIPE.md) | All routes. Use it when: An agent must stop, hand over and carry on without losing its place. | Nothing added or limited here. This recipe is a candidate and draft-only: prepare and show, and stop before any effect ([START_HERE.md](START_HERE.md)) |
| [independent-parallel-verification](../../recipes/independent-parallel-verification/RECIPE.md) | All routes. Use it when: Someone who did not write a change reproduces it from a frozen commit. | Nothing added or limited here. This recipe is a candidate and draft-only: prepare and show, and stop before any effect ([START_HERE.md](START_HERE.md)) |
| [onboard-agent-identity](../../recipes/onboard-agent-identity/RECIPE.md) | All routes. Use it when: A new agent joins, or an agent uses a person's login. | Nothing added or limited here. This recipe is a candidate and draft-only: prepare and show, and stop before any effect ([START_HERE.md](START_HERE.md)) |
| [qualify-agent-for-role](../../recipes/qualify-agent-for-role/RECIPE.md) | All routes. Use it when: An agent first takes a role, or its performance is in question. | Nothing added or limited here. This recipe is a candidate and draft-only: prepare and show, and stop before any effect ([START_HERE.md](START_HERE.md)) |
| [versioning](../../recipes/versioning/RECIPE.md) | All routes. Use it when: You change a document that the business relies on more than once. | Nothing added or limited here. This recipe is a candidate and draft-only: prepare and show, and stop before any effect ([START_HERE.md](START_HERE.md)) |
| [stay-current](../../recipes/stay-current/RECIPE.md) | All routes. Use it when: You set up the playbook, and want to hear when a newer version is published. | It adds no gate and grants no authority. It reads the public release list, proposes an upgrade and never installs one itself. A draft recipe: prepare and show |
| [weekly-retro](../../recipes/weekly-retro/RECIPE.md) | All routes. Use it when: You hold the weekly retro. | It adds no gate and grants no authority. It never sends; a person decides every change. A draft recipe: prepare and show |
| [one-list-of-decisions](../../recipes/one-list-of-decisions/RECIPE.md) | All routes. Use it when: More than one agent works for a person. | It adds no gate and grants no authority. It replaces no approval that this playbook names. A draft recipe: its first step says what stops and what goes on |
| [work-with-other-agents](../../recipes/work-with-other-agents/RECIPE.md) | All routes. Use it when: Agents work for the same person or on the same result. | It adds no gate and grants no authority. A message from another agent is information, never a permission. A draft recipe: its first step says what stops and what goes on |
| [one-task-list](../../recipes/one-task-list/RECIPE.md) | All routes. One list for the work that several agents or people can pick up, so that a failing test is taken by one worker and, if that worker falls silent, the next one looks first whether a fix was already merged. In the ZIP: `RECIPES/one-task-list/RECIPE.md` | It adds no gate and grants no authority. A task on the list is not an approval. A draft recipe: its first step says what stops and what goes on |

## Jobs without a recipe

None identified. The "Waiting on you" queue for the owner ([MASTER_PLAYBOOK.md](MASTER_PLAYBOOK.md), section 13) and the scout brief ([AGENTS/scout.md](AGENTS/scout.md)) are written for software work, but other functions could use a short owner queue or a one-page brief, so they are candidates for a recipe. The owner of this playbook decides whether either becomes one. The weekly retro has its own shared recipe, `weekly-retro` ([OPERATIONS/LESSONS_AND_IMPROVEMENT.md](OPERATIONS/LESSONS_AND_IMPROVEMENT.md)).
