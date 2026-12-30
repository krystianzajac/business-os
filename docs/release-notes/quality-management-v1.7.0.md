# Quality management playbook v1.7.0

A minor release: something new, nothing removed. It builds on 1.6.0.

## What is new
- **Start with FOR YOU.** What is meant for you is marked, short and asks for one thing: a fault that needs a decision stands out from the check results.
- **Agents ask each other.** A draft recipe does not stop an agent from asking another agent or reporting to you.
- **What not everybody may know stays off the shared list.**

### Details

- `CORE_RULES.md`, core rule 17, "Start with FOR YOU": a message meant for a person starts with `FOR YOU:`, says first what it means for them, and asks for one thing at most. Everything else, such as progress and talk between agents, never carries the mark.
- The shared recipes `work-with-other-agents`, `one-task-list` and `one-list-of-decisions` have a new first step. While a recipe is a draft, it stops what leaves the business, spends money, changes a permission, cannot be undone, or shows anybody what they may not know. It does not stop an agent from asking another agent, reporting to its own person, or doing work it is already authorised to do.
- `work-with-other-agents`: an agent asks everybody the person named, compares the answers and says where they differ. If the rules keep an answer from the person, it asks nobody for it, says no plainly and names who can allow it. The ten-minute set-up has the FOR YOU line to paste into each agent's instruction file.
- `one-list-of-decisions`: a decision that some readers of the list may not know, for example about a person's pay, does not go on it. Two things that can be answered differently are put to the person as two questions.
- `agent-teams`: every message meant for the owner carries the mark, whoever writes it.
- `START_HERE.md` and `COOKBOOK.md` say which three recipes have their own first step.

Scripts and example files that changed: 1, listed below.

## What changed in scripts and example files
| File | SHA-256 | What changed |
|---|---|---|
| `CONFIG.template.json` | `b9b15fe320504adc88c6cf89a71b0e6176cbed21057200081d81c10f389a16d7` | an example file; only its version number changed |

## How to go back
Go back to 1.6.0: download `Quality-management-playbook-v1.6.0.zip` from https://github.com/krystianzajac/business-os/releases/tag/quality-management-v1.6.0, check it against SHA-256 `0918204b06c28b9228050988e83b620938ad29d532e9f6742dc0704ced9eff24`, and replace the folder. Keep your task list, your list of decisions and any pages you started, with their history; never remove them. 1.6.0 does not have the new rule and first step, but your task list, decision list and pages stay as plain files that people and agents can still read.
