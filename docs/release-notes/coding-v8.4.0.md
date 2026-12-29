# Coding playbook v8.4.0

A minor release: new lessons, nothing removed. It builds on 8.3.0.

## What is new

- **Agents that work together, set up in ten minutes.** For a business with more than one agent or session: one shared page, one list of the owner's decisions, one line to each agent and one outside reviewer, with a check the same day. The page is `RECIPES/work-with-other-agents/templates/SET_UP_IN_TEN_MINUTES.md`; the first-hour checklist has a new line for it.
- **Testing together.** The recipe `work-with-other-agents` has a new step 9, "Test together with care": each side writes its notes before it sees the other's, with its own known faults at the top, and rehearses alone first; no heavy job runs beside a timed test; a clean-up touches only what its owner made, or asks first; a search that finds nothing proves something only after it has found a thing that is known to be there.
- **Share the fact and its time, never the notes behind it,** when you tell another agent what you work on.
- In `OPERATIONS/AGENT_TEAM_CONVENTIONS.md`, item 6 (the independent negative control), one sentence is added: a test that takes a safeguard out proves something only if the unchanged copy passes the same test and the changed copy fails by the named assertion; an import error is not a caught fault.

Scripts and example files that changed: 1, listed below.

## What changed in scripts and example files
| File | SHA-256 | What changed |
|---|---|---|
| `CONTROL/tests/test_v69_consistency.py` | `71bb59286681b7087a00d7a2decee05e2591fc66d82a7ee6e4e0a423e0b68ea6` | a test; only the version number changed |

## How to go back
Go back to 8.3.0: download `Coding-Playbook-v8.3.0.zip` from https://github.com/krystianzajac/business-os/releases/tag/coding-v8.3.0, check it against SHA-256 `df2cb4800798c7ea9c8398a7b2820b948dbcab6fb333f24cf28d974e416f68cc`, and replace the folder. Keep your list of decisions, your shared page and your retro register, if you started them, with their history; never remove them. 8.3.0 does not have the new steps, but those files stay as plain files that people and agents can still read.
