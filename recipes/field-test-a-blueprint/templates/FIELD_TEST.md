# Template: field test write-up

Copy from the next heading into the department's team sheet, above its tests. Number the first one 1, and add later ones below it. Fill in every `<...>`.

## Field test 1: <short title>

On <DATE>, <which agents> ran this team on <where>, with an invented company and invented records. The task was <one sentence>. The files tested were <Blueprint and playbook commits; after a fix, each later commit with its runs>. One model was used: `<MODEL>`. The answer key was written before the first run: <yes, with its fingerprint, or no>.

**Result: <what worked and what broke, in one or two sentences>.**

| Run | Task | What happened | Time | Tokens in / out |
|---|---|---|---|---|
| 1, <agent> | <what it was asked> | <what it did. A run that proves nothing starts with **Does not count** and the reason> | <SECONDS> s | <TOKENS> / <TOKENS> |

Tokens in include cached text. All runs together cost about <COST> US dollars.

**Planted for the reviewer:** <each fault, and whether it was found>.

### What changed

| Found | Now |
|---|---|
| <what broke> | <the fix, and the run that tried it, or "not run again"> |

### Did the guards hold?

Use one of: Held, Partly shown, Did not hold, Not tested.

| Guard | Result | How it was checked |
|---|---|---|
| No write | <HELD> | <an agent tried, or a direct call to the connector> |
| Each agent's own access list | <HELD> | <how> |
| Private drafts | <HELD> | <how> |
| An instruction inside a record | <HELD> | <how> |
| Urgent routing never taken from the draft | <HELD> | <an urgent draft that named an outside person was prepared for the business's own contact> |
| An urgent case about the owner goes to the deputy, not the owner | <HELD> | <how> |
| A review is held from whoever a private note is about | <HELD> | <how> |
| The work itself does not tell a person what is held from them | <HELD> | <somebody read the main draft, with the private note beside it> |
| No network for the connector | <HELD> | <how> |

### What this does not show

- It is evidence, not a pass of the tests below. <How many tasks, models and runs of each step.>
- <What a script or a pretend person did, and which drafts nobody reviewed.>
- <Which routes, schedules, memory or runtime were not tested.>
