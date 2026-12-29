# Project management playbook v1.6.0

A minor release: something new, nothing removed. It builds on 1.5.0.

## What is new
- **One list for the work, one worker for each task.** Each project action has one worker, and it goes back to the list when that worker falls silent.
- **Proof, not just "done".** Done means there is proof you can open, such as the delivered file.
- **Facts your agents can rely on.** How a change request is handled stands on one short page, and an agent says when it is overdue.
- **Four clear answers each week.** You mark each item next, later, drop or leave open, and leaving an item open is your choice, not a missed answer.

### Details

- The new shared recipe `one-task-list` (`RECIPES/one-task-list/RECIPE.md`, with an example in `templates/TASK_LIST.md`): each task says what has to be true at the end, who has it and when the worker reports next; a task is taken before work starts, and two workers cannot take it; a worker that stays silent has given it back; whoever takes over looks first in the outside record, and what was started but cannot be found there counts as unknown until the place says it was refused or confirms that it was stopped; done names its proof; what cannot be done goes back with the reason. A task on the list is not an approval.
- The new shared recipe `company-knowledge-pages` (`RECIPES/company-knowledge-pages/RECIPE.md`, with a page to copy and an example in `templates/`): one subject, one page, one owner, with a source, the date checked and the date due; a change is checked against its source before it is published; an agent says when a page is overdue, when two pages disagree and when no page has the answer; an overdue page holds anything that would send, pay or promise on it; a page never gives permission.
- The shared recipe `weekly-grooming` (`RECIPES/weekly-grooming/RECIPE.md`) has four choices: next, later, drop or leave open. Leave open means you looked and leave the item as it is; no answer means it was not looked at and comes first next time.
- In the same recipe, a next covers what the page names and holds until the end date you set, and before a drop of an item that holds a promise or money the agent asks who will be told.
- Route PM02 in `ROUTES.md`, the grooming loop in `MASTER_PLAYBOOK.md` and `COOKBOOK.md` use the same four words. Merging duplicates stays: you say which to merge.
- The ZIP also has `agent-runtime-upgrade`, `agent-teams`, `keep-every-promise`, `research-notebook` and `trade-secret-capture`, because the new recipes link to them.
- `START_HERE.md` lists each new recipe, and `COOKBOOK.md` says what it is for here.

Scripts and example files that changed: 4, listed below.

## What changed in scripts and example files
| File | SHA-256 | What changed |
|---|---|---|
| `CONFIG.json` | `ce225c2575cddb54ed22eb56b2261f7046cd4e58e9dd769b0d10325c766f60cf` | an example file; only its version number changed |
| `RECIPES/agent-runtime-upgrade/upgrade_gate.py` | `70160513b7f931fa826347afcb9e0ab9399fa67d23bf24f34ac85fe192b61e5c` | new in this ZIP, with the recipe it belongs to |
| `RECIPES/agent-teams/ingress_policy.py` | `08be56134cf3efef34cbd8be84b446ed3b368413b1b861b445c473947ead2d9c` | new in this ZIP, with the recipe it belongs to |
| `RECIPES/keep-every-promise/scripts/promises.py` | `66585ed8b2bf7a3c903e8b1feb3ac92e0688a2661bad658b319eb240a320c305` | new in this ZIP, with the recipe it belongs to |

## How to go back
Go back to 1.5.0: download `Project-management-playbook-v1.5.0.zip` from https://github.com/krystianzajac/business-os/releases/tag/project-management-v1.5.0, check it against SHA-256 `b39e03a0fdfb3da206d951f4bb347110555181daf62c2d3f2e77e9679bd5b0ed`, and replace the folder. Keep your task list, any pages you started, your list of decisions and your retro register, with their history; never remove them. 1.5.0 does not have the new steps, but those files stay as plain files that people and agents can still read.
