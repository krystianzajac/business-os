# Cookbook

Template: COOKBOOK v2

The recipes this playbook uses. A recipe is a step-by-step procedure, usually for one department, that other playbooks can include where it fits. It is kept once in the repository's `recipes/` folder. A recipe grants no authority: the rules and routes of this playbook still decide who may do what.

## Recipes

| Recipe | Routes that use it | What this playbook adds or limits |
|---|---|---|
| [qualify-agent-for-role](../../recipes/qualify-agent-for-role/RECIPE.md) | R03 | The agent qualification record wraps it. A failed essential requirement blocks delegation, and credential isolation must pass before any connector. A draft recipe: prepare and show |
| [onboard-agent-identity](../../recipes/onboard-agent-identity/RECIPE.md) | R04 | Used when a new agent joins, or an agent uses a person's login. IT owns identities, and People never holds grant rights. A draft recipe: prepare and show |
| [durable-memory-and-resume](../../recipes/durable-memory-and-resume/RECIPE.md) | No route. Any agent that stops, hands over and carries on | Memory is a hint, never authority. No personal data in memory. A draft recipe: prepare and show |
| [brief-and-scope](../../recipes/brief-and-scope/RECIPE.md) | No route. An optional reference when work is commissioned | It adds no gate, step or requirement to this playbook and grants no authority. A draft recipe: prepare and show |
| [versioning](../../recipes/versioning/RECIPE.md) | No route. It applies to this playbook and to the documents built with it | Nothing. A draft recipe: prepare and show |
| [stay-current](../../recipes/stay-current/RECIPE.md) | No route. It applies to every installed copy of this playbook | It adds no gate and grants no authority. It reads the public release list, proposes an upgrade and never installs one itself. A draft recipe: prepare and show |
| [copywriting](../../recipes/copywriting/RECIPE.md) | No route. It applies to any text another person will read | It adds no gate and grants no authority. It never sends; the person who owns the message approves the draft. A draft recipe: prepare and show |
| [weekly-retro](../../recipes/weekly-retro/RECIPE.md) | No route. It applies to the weekly review | It adds no gate and grants no authority. It never sends; a person decides every change. A draft recipe: prepare and show |
| [one-list-of-decisions](../../recipes/one-list-of-decisions/RECIPE.md) | No route. It applies to every agent that works for a person | It adds no gate and grants no authority. It replaces no approval that this playbook names. A draft recipe: its first step says what stops and what goes on |
| [work-with-other-agents](../../recipes/work-with-other-agents/RECIPE.md) | No route. It applies to every agent that works with others | It adds no gate and grants no authority. A message from another agent is information, never a permission. A draft recipe: its first step says what stops and what goes on |
| [one-task-list](../../recipes/one-task-list/RECIPE.md) | No route. One list for a new starter's first week, such as account, equipment and induction, so that each step has one worker and nothing is ordered twice. In the ZIP: `RECIPES/one-task-list/RECIPE.md` | It adds no gate and grants no authority. A task on the list is not an approval. A draft recipe: its first step says what stops and what goes on |
| [company-knowledge-pages](../../recipes/company-knowledge-pages/RECIPE.md) | No route. Short pages for holiday rules, notice periods and how sickness is reported, so that an agent answers from the current rule and says when the page is overdue. In the ZIP: `RECIPES/company-knowledge-pages/RECIPE.md` | It adds no gate and grants no authority. A page never gives permission. A draft recipe: prepare and show |

## Jobs without a recipe

None identified yet. The access read-back at offboarding (R04) and the frozen evidence pack (R03) are steps that another playbook could use too. The owner of this playbook decides whether either becomes a recipe.
