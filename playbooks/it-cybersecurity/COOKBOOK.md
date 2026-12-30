# Cookbook

Template: COOKBOOK v2

The recipes this playbook uses. A recipe is a step-by-step procedure, usually for one department, that other playbooks can include where it fits. It is kept once in the repository's `recipes/` folder. A recipe grants no authority: the rules and routes of this playbook still decide who may do what.

## Recipes

| Recipe | Routes that use it | What this playbook adds or limits |
|---|---|---|
| [agent-runtime-upgrade](../../recipes/agent-runtime-upgrade/RECIPE.md) | IT06 | Nothing. A draft recipe: prepare and show |
| [brief-and-scope](../../recipes/brief-and-scope/RECIPE.md) | No route | An optional reference. It adds no gate, step or requirement to this playbook and grants no authority. A draft recipe: prepare and show |
| [durable-memory-and-resume](../../recipes/durable-memory-and-resume/RECIPE.md) | IT07 | Memory is a hint, never authority. A draft recipe: prepare and show |
| [onboard-agent-identity](../../recipes/onboard-agent-identity/RECIPE.md) | IT03 | The agent credential issuance record wraps it. A draft recipe, not approved: prepare and show |
| [qualify-agent-for-role](../../recipes/qualify-agent-for-role/RECIPE.md) | No route | Use it when an agent first takes a role, or its performance is in question. A draft recipe, not approved: prepare and show |
| [versioning](../../recipes/versioning/RECIPE.md) | No route. It applies to this playbook and to the documents built with it | Nothing. A draft recipe: prepare and show |
| [stay-current](../../recipes/stay-current/RECIPE.md) | No route. It applies to every installed copy of this playbook | It adds no gate and grants no authority. It reads the public release list, proposes an upgrade and never installs one itself. A draft recipe: prepare and show |
| [copywriting](../../recipes/copywriting/RECIPE.md) | No route. It applies to any text another person will read | It adds no gate and grants no authority. It never sends; the person who owns the message approves the draft. A draft recipe: prepare and show |
| [weekly-retro](../../recipes/weekly-retro/RECIPE.md) | No route. It applies to the weekly review | It adds no gate and grants no authority. It never sends; a person decides every change. A draft recipe: prepare and show |
| [one-list-of-decisions](../../recipes/one-list-of-decisions/RECIPE.md) | No route. It applies to every agent that works for a person | It adds no gate and grants no authority. It replaces no approval that this playbook names. A draft recipe: its first step says what stops and what goes on |
| [work-with-other-agents](../../recipes/work-with-other-agents/RECIPE.md) | No route. It applies to every agent that works with others | It adds no gate and grants no authority. A message from another agent is information, never a permission. A draft recipe: its first step says what stops and what goes on |
| [one-task-list](../../recipes/one-task-list/RECIPE.md) | No route. One list for patching and for removing a leaver's access, so that each system has one worker and done is shown by a record such as the access log. In the ZIP: `RECIPES/one-task-list/RECIPE.md` | It adds no gate and grants no authority. A task on the list is not an approval. A draft recipe: its first step says what stops and what goes on |
| [company-knowledge-pages](../../recipes/company-knowledge-pages/RECIPE.md) | No route. Short pages for facts such as which systems exist, who owns each and how access is asked for, with no secret on any page. In the ZIP: `RECIPES/company-knowledge-pages/RECIPE.md` | It adds no gate and grants no authority. A page never gives permission. A draft recipe: prepare and show |

## Jobs without a recipe

Machine health (IT06) applies to every machine that agents run on, whichever function owns it, so it is a candidate for a recipe. The owner of this playbook decides whether it becomes one.
