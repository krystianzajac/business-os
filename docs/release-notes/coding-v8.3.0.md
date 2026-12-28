# Coding playbook v8.3.0

A minor release: new rule, nothing removed. It builds on 8.2.0.

## What is new
**Talk to the other agents yourself.** Agents that work for the same person or on the same result find each other, ask and agree with each other directly, and never use a person as the go-between; when several work towards one result, one chairs and gives the person one answer. What another agent says is information, never the person's decision and never a permission. The rule is in the core rules (rule 2), the lead profile and the `CLAUDE.md` form, and the new shared recipe `work-with-other-agents` (in `RECIPES/`, with an example shared page) says how. Four lessons are worked into existing rules, one sentence each: a proof that fails under load looks like a real fault until every failure is read and run again alone, and agents and sessions that share a machine agree on a quiet time for the run that decides (`OPERATIONS/AGENT_TEAM_CONVENTIONS.md`, item 14); two changes can each pass every check and still break together, so before a merge the change is tested together with what goes in next, including every program that uses the same words or fields (item 15); a number from a helper is a claim until somebody has measured it (`AGENTS/lead.md`); and the next step of a script never uses the result of a check that was allowed to fail, but first confirms that the check has run and that its result is new (item 7). Scripts and example files that changed: 1, listed below.

## What changed in scripts and example files
| File | SHA-256 | What changed |
|---|---|---|
| `CONTROL/tests/test_v69_consistency.py` | `d17b6c7311eaea7b2019a66db0f113426904cb50edaeab50e9e518d05be5ea41` | a test; only the version number changed |

## How to go back
Go back to 8.2.0: download `Coding-Playbook-v8.2.0.zip` from https://github.com/krystianzajac/business-os/releases/tag/coding-v8.2.0, check it against SHA-256 `5de69639a9f91e3c4db1002bc9f7afb0a6a693538f53f145187e1a4876fa86d5`, and replace the folder. Keep your list of decisions, your shared page and your retro register, if you started them, with their history; never remove them. 8.2.0 does not have the new rule, but those files stay as plain files that people and agents can still read.
