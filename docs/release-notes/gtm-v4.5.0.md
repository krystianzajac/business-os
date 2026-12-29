# Universal GTM playbook v4.5.0

A minor release: something new, nothing removed. It builds on 4.4.0.

## What is new
- **One list for the work, one worker for each task.** After an event, each follow-up has one worker, so two people or agents do not write to the same contact.
- **Nothing done twice after a hand-over.** Whoever takes over a follow-up looks in the sent messages first, so nothing goes out twice.
- **Facts your agents can rely on.** Your prices and discounts stand on short pages with an owner and a date, and an agent says when a page is overdue instead of quoting it as current.
- **See whether AI helps.** For each workflow you see four figures side by side with the work before AI: finished correctly, human effort, errors found later and cost, each with its number of cases.

### Details

- The new shared recipe `one-task-list` (`RECIPES/one-task-list/RECIPE.md`, with an example in `templates/TASK_LIST.md`): each task says what has to be true at the end, who has it and when the worker reports next; a task is taken before work starts, and two workers cannot take it; a worker that stays silent has given it back; whoever takes over looks first in the outside record, and what was started but cannot be found there counts as unknown until the place says it was refused or confirms that it was stopped; done names its proof; what cannot be done goes back with the reason. A task on the list is not an approval.
- The new shared recipe `company-knowledge-pages` (`RECIPES/company-knowledge-pages/RECIPE.md`, with a page to copy and an example in `templates/`): one subject, one page, one owner, with a source, the date checked and the date due; a change is checked against its source before it is published; an agent says when a page is overdue, when two pages disagree and when no page has the answer; an overdue page holds anything that would send, pay or promise on it; a page never gives permission.
- The shared recipe `kpi-dashboard-and-review` (`RECIPES/kpi-dashboard-and-review/RECIPE.md`) has a new part, "Four figures for each workflow": finished correctly, human effort, errors found later and cost, always together and each with its number of cases. A cost with no source is "not known", never 0. The same four are counted for the work before AI, over a stated period, and both periods are shown side by side.
- The ZIP also has `agent-runtime-upgrade`, `agent-teams`, `research-notebook` and `trade-secret-capture`, because the new recipes link to them.
- `START_HERE.md` lists each new recipe, and `COOKBOOK.md` says what it is for here.

Scripts and example files that changed: 2, listed below.

## What changed in scripts and example files
| File | SHA-256 | What changed |
|---|---|---|
| `RECIPES/agent-runtime-upgrade/upgrade_gate.py` | `70160513b7f931fa826347afcb9e0ab9399fa67d23bf24f34ac85fe192b61e5c` | new in this ZIP, with the recipe it belongs to |
| `RECIPES/agent-teams/ingress_policy.py` | `08be56134cf3efef34cbd8be84b446ed3b368413b1b861b445c473947ead2d9c` | new in this ZIP, with the recipe it belongs to |

## How to go back
Go back to 4.4.0: download `Universal-GTM-Playbook-v4.4.0.zip` from https://github.com/krystianzajac/business-os/releases/tag/gtm-v4.4.0, check it against SHA-256 `de5d8c3b6cc40554007fb770c2c407c0f7c1d6df6cf4678190d45c9df9183142`, and replace the folder. Keep your task list, any pages you started, your list of decisions and your retro register, with their history; never remove them. 4.4.0 does not have the new steps, but those files stay as plain files that people and agents can still read.
