# Coding playbook v8.5.0

A minor release: something new, nothing removed. It builds on 8.4.0.

## What is new
- **One list for the work, one worker for each task.** A task left by a silent agent goes back, and whoever takes it over first looks whether a fix was already merged.
- **Know how far to trust a test.** A result that depends on timing, order or chance comes with how many times it was run and how often it failed.
- **Release without guesswork.** Releases that follow each other closely get one page with every command in order and the way back.
- **Build what is really needed.** For a product in use, a new feature or hardening card first shows how often its case occurs; at zero it goes back to the backlog.
- **Restart without losing things.** What has to survive a restart is on one list, and work that must last is kept out of temporary folders.

### Details

- The new shared recipe `one-task-list` (`RECIPES/one-task-list/RECIPE.md`, with an example in `templates/TASK_LIST.md`): each task says what has to be true at the end, who has it and when the worker reports next; a task is taken before work starts, and two workers cannot take it; a worker that stays silent has given it back; whoever takes over looks first in the outside record, and what was started but cannot be found there counts as unknown until the place says it was refused or confirms that it was stopped; done names its proof; what cannot be done goes back with the reason. A task on the list is not an approval. In the plugin, the new skill `coding-tasks` opens it.
- `BOOTSTRAP/QUALITY_BASELINE.md`: a page that shows a secret says on itself not to send a picture of it, and the instruction that leads there says so first; a result that depends on timing, order or chance is reported with how many times it was repeated and how often it failed, at least 50 times unless the project sets another number; before you ask a person to take a first step, go through every step once as they will, on the kind of device they hold.
- `MASTER_PLAYBOOK.md`, reviews: a new guard in front of existing code hands its verdict on or leaves the judging to that code, and whether a safeguard is there is shown by a test that fails when it is removed.
- `MASTER_PLAYBOOK.md`, releases and daily work: one page with every command for releases that follow each other closely; the count of real cases before a new feature or hardening card (a security finding keeps its own route); one list of what has to survive a restart.
- `OPERATIONS/AGENT_TEAM_CONVENTIONS.md`: never discard the error of a push or a send, and read back what you sent; a stop switch for a scheduled script is tried by using it; when a fix grows large, ask the reviewer whether it is worth its size.
- `OPERATIONS/DISK.md`: work that must live longer than a day is not kept in a temporary folder; before others wait for a number, check that it measures what is scarce.
- The ZIP also has `keep-every-promise`, because the new recipe links to it.

Scripts and example files that changed: 2, listed below.

## What changed in scripts and example files
| File | SHA-256 | What changed |
|---|---|---|
| `CONTROL/tests/test_v69_consistency.py` | `cefe9330882d406c45545ea91abcad49f4035bf37fbf512ad18e0e96187eaa58` | a test; only the version number changed |
| `RECIPES/keep-every-promise/scripts/promises.py` | `66585ed8b2bf7a3c903e8b1feb3ac92e0688a2661bad658b319eb240a320c305` | new in this ZIP, with the recipe it belongs to |

## How to go back
Go back to 8.4.0: download `Coding-Playbook-v8.4.0.zip` from https://github.com/krystianzajac/business-os/releases/tag/coding-v8.4.0, check it against SHA-256 `2534c7c2fb506e9bf830d814838b62d19633e3fe28f62467fb26266e332887e9`, and replace the folder. Keep your task list, any pages you started, your list of decisions and your retro register, with their history; never remove them. 8.4.0 does not have the new steps, but those files stay as plain files that people and agents can still read.
