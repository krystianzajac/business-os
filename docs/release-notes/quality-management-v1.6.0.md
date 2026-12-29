# Quality management playbook v1.6.0

A minor release: something new, nothing removed. It builds on 1.5.0.

## What is new
- **One list for the work, one worker for each task.** Each corrective action has one worker and counts as done only with proof, such as a check record.
- **Nothing dropped quietly.** An action that cannot be done comes back to you with the reason and what was already done.
- **Facts your agents can rely on.** How an inspection is done and what passes stand on short pages, and an agent holds a release decision that rests on an overdue page.

### Details

- The new shared recipe `one-task-list` (`RECIPES/one-task-list/RECIPE.md`, with an example in `templates/TASK_LIST.md`): each task says what has to be true at the end, who has it and when the worker reports next; a task is taken before work starts, and two workers cannot take it; a worker that stays silent has given it back; whoever takes over looks first in the outside record, and what was started but cannot be found there counts as unknown until the place says it was refused or confirms that it was stopped; done names its proof; what cannot be done goes back with the reason. A task on the list is not an approval.
- The new shared recipe `company-knowledge-pages` (`RECIPES/company-knowledge-pages/RECIPE.md`, with a page to copy and an example in `templates/`): one subject, one page, one owner, with a source, the date checked and the date due; a change is checked against its source before it is published; an agent says when a page is overdue, when two pages disagree and when no page has the answer; an overdue page holds anything that would send, pay or promise on it; a page never gives permission.
- The ZIP also has `agent-runtime-upgrade`, `agent-teams`, `keep-every-promise`, `research-notebook` and `trade-secret-capture`, because the new recipes link to them.
- `START_HERE.md` lists each new recipe, and `COOKBOOK.md` says what it is for here.

Scripts and example files that changed: 4, listed below.

## What changed in scripts and example files
| File | SHA-256 | What changed |
|---|---|---|
| `CONFIG.template.json` | `213133f66f968ebf46212377d1d7b5c822772f9843d7539f2ed41b4123e8b6b7` | an example file; only its version number changed |
| `RECIPES/agent-runtime-upgrade/upgrade_gate.py` | `70160513b7f931fa826347afcb9e0ab9399fa67d23bf24f34ac85fe192b61e5c` | new in this ZIP, with the recipe it belongs to |
| `RECIPES/agent-teams/ingress_policy.py` | `08be56134cf3efef34cbd8be84b446ed3b368413b1b861b445c473947ead2d9c` | new in this ZIP, with the recipe it belongs to |
| `RECIPES/keep-every-promise/scripts/promises.py` | `66585ed8b2bf7a3c903e8b1feb3ac92e0688a2661bad658b319eb240a320c305` | new in this ZIP, with the recipe it belongs to |

## How to go back
Go back to 1.5.0: download `Quality-management-playbook-v1.5.0.zip` from https://github.com/krystianzajac/business-os/releases/tag/quality-management-v1.5.0, check it against SHA-256 `c698e00b2ebd4d9fe86779be148685b147c8992059a253447c2db787d60d07f3`, and replace the folder. Keep your task list, any pages you started, your list of decisions and your retro register, with their history; never remove them. 1.5.0 does not have the new steps, but those files stay as plain files that people and agents can still read.
