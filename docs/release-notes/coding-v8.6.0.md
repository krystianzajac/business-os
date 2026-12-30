# Coding playbook v8.6.0

A minor release: something new, nothing removed. It builds on 8.5.0.

## What is new
- **Start with FOR YOU.** What is meant for you is marked, short and asks for one thing: a decision or a fault stands out from the build steps.
- **Agents ask each other.** A draft recipe does not stop an agent from asking another agent or reporting to you.
- **What not everybody may know stays off the shared list.**

### Details

- `CORE_RULES.md`, core rule 17, "Start with FOR YOU": a message meant for a person starts with `FOR YOU:`, says first what it means for them, and asks for one thing at most. Everything else, such as progress and talk between agents, never carries the mark.
- The shared recipes `work-with-other-agents`, `one-task-list` and `one-list-of-decisions` have a new first step. While a recipe is a draft, it stops what leaves the business, spends money, changes a permission, cannot be undone, or shows anybody what they may not know. It does not stop an agent from asking another agent, reporting to its own person, or doing work it is already authorised to do.
- `work-with-other-agents`: an agent asks everybody the person named, compares the answers and says where they differ. If the rules keep an answer from the person, it asks nobody for it, says no plainly and names who can allow it. The ten-minute set-up has the FOR YOU line to paste into each agent's instruction file.
- `one-list-of-decisions`: a decision that some readers of the list may not know, for example about a person's pay, does not go on it. Two things that can be answered differently are put to the person as two questions.
- `agent-teams`: every message meant for the owner carries the mark, whoever writes it.
- `START_HERE.md` and `COOKBOOK.md` say which three recipes have their own first step.
- `CORE_RULES.md` is shorter in places to stay under 800 words; no rule is removed. `AGENTS/lead.md` and `FORMS/CLAUDE.md` have the new rule too. In the plugin, the skills for agents, tasks and decisions point to the first step of their recipe.

Scripts and example files that changed: 2, listed below.

## What changed in scripts and example files
| File | SHA-256 | What changed |
|---|---|---|
| `CONTROL/tests/test_claude_md.py` | `a2c07e7a35129c9cbe95252f91775296733b817fc144b05aa8c158b67ac5d3cc` | a test; it expects seventeen rules |
| `CONTROL/tests/test_v69_consistency.py` | `1162210269e21c088160e51cfda1ccda0166d89e3e4abde34b49dc465434f693` | a test; only the version number changed |

## How to go back
Go back to 8.5.0: download `Coding-Playbook-v8.5.0.zip` from https://github.com/krystianzajac/business-os/releases/tag/coding-v8.5.0, check it against SHA-256 `ba561d13372df7dd0b7f2f3f941e27d27ce19eef0a72eceb5c5770a7d233c742`, and replace the folder. Keep your task list, your list of decisions and any pages you started, with their history; never remove them. 8.5.0 does not have the new rule and first step, but your task list, decision list and pages stay as plain files that people and agents can still read.
