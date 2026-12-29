# Customer experience playbook v1.6.0

A minor release: something new, nothing removed. It builds on 1.5.0.

## What is new
- **One list for the work, one worker for each task.** What you promised a customer, such as a refund, has one worker and does not stay with someone who fell silent.
- **Nothing done twice after a hand-over.** Whoever takes over a refund looks in the payment record first, so it is not paid twice.
- **Facts your agents can rely on.** How a return is handled stands on one short page with an owner and a date, and an agent says when it is overdue or has no answer.

### Details

- The new shared recipe `one-task-list` (`RECIPES/one-task-list/RECIPE.md`, with an example in `templates/TASK_LIST.md`): each task says what has to be true at the end, who has it and when the worker reports next; a task is taken before work starts, and two workers cannot take it; a worker that stays silent has given it back; whoever takes over looks first in the outside record, and what was started but cannot be found there counts as unknown until the place says it was refused or confirms that it was stopped; done names its proof; what cannot be done goes back with the reason. A task on the list is not an approval.
- The new shared recipe `company-knowledge-pages` (`RECIPES/company-knowledge-pages/RECIPE.md`, with a page to copy and an example in `templates/`): one subject, one page, one owner, with a source, the date checked and the date due; a change is checked against its source before it is published; an agent says when a page is overdue, when two pages disagree and when no page has the answer; an overdue page holds anything that would send, pay or promise on it; a page never gives permission.
- The ZIP also has `agent-runtime-upgrade`, `agent-teams`, `research-notebook` and `trade-secret-capture`, because the new recipes link to them.
- `START_HERE.md` lists each new recipe, and `COOKBOOK.md` says what it is for here.

Scripts and example files that changed: 3, listed below.

## What changed in scripts and example files
| File | SHA-256 | What changed |
|---|---|---|
| `PROFILE.template.json` | `41c771a4292274d066934afa22f70ae89cf514e4fb68f56346fe4dbbdc6ba022` | an example file; only its version number changed |
| `RECIPES/agent-runtime-upgrade/upgrade_gate.py` | `70160513b7f931fa826347afcb9e0ab9399fa67d23bf24f34ac85fe192b61e5c` | new in this ZIP, with the recipe it belongs to |
| `RECIPES/agent-teams/ingress_policy.py` | `08be56134cf3efef34cbd8be84b446ed3b368413b1b861b445c473947ead2d9c` | new in this ZIP, with the recipe it belongs to |

## How to go back
Go back to 1.5.0: download `Customer-experience-playbook-v1.5.0.zip` from https://github.com/krystianzajac/business-os/releases/tag/customer-experience-v1.5.0, check it against SHA-256 `d1e55f1a1d970c0df45aa1a5ba944a45597afed980d2e0b0d7730d07d3c3b090`, and replace the folder. Keep your task list, any pages you started, your list of decisions and your retro register, with their history; never remove them. 1.5.0 does not have the new steps, but those files stay as plain files that people and agents can still read.
