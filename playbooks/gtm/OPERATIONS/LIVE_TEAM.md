# Running a live team: what must not quietly lapse

**Added in GTM v2.0.0. Not yet used on live work.** It grants no authority. Where another page of this playbook is stricter, that page wins.

A written rule lapses when nothing notices. Export the team's board once a day and run, from the playbook folder, `python3 VALIDATION/check_board.py BOARD.json YYYY-MM-DD`, with today's date in UTC. [The check](../VALIDATION/check_board.py) prints one line for each thing to act on.

## The rules

1. **Waiting for a person.** Each ask says when it will be chased. Chase it once, on that day, and list it first in the next update. No reply never means yes. A stop does not wait for anyone: stop first, then report.
2. **A rule names its mechanism.** Something must make each standing duty happen: a scheduled routine, a field in a template, or a gate that a reviewer holds. Each run leaves a record, also when there was nothing to do. The recipe [register-recurring-responsibility](../../../recipes/register-recurring-responsibility/RECIPE.md) (in the ZIP, `recipes/register-recurring-responsibility/RECIPE.md`) shows how to prepare one. It is a draft: prepare and show, and stop before any effect.
3. **Conflicting instructions from one person** become one open question. Follow the stricter reading meanwhile, ask once, and never choose silently.
4. **When the way is blocked, stop and say so.** Never reach the same effect by another way: [core/STOPS_AND_GATES.md](https://github.com/krystianzajac/business-os/blob/main/core/STOPS_AND_GATES.md), section 1.
5. **Criticism of something live** raises one question at once: does it come down now, or stay up during the fix? Record the answer before the fix starts. Taking it down counts as publishing, so it needs its own yes.
6. **A list of live assets**, updated the same day: what, where, version, link, owner. Once a week, compare a sample with the real pages.
7. **Requests go to the board.** An agent asked in private copies the request there, without the private details.
8. **The queue is for committed work.** Each entry has a task, a person as owner and a target period. Everything else is an idea, on its own list.

## The board file

`people` lists who can own or answer. All dates are `YYYY-MM-DD`; a blank text means "not yet".

| List | Fields |
|---|---|
| `queue` | `task`, `owner`, `period` |
| `waiting` | `ask`, `on`, `chase_by`, `chased`, `stop`, `stopped`, `acted`, `answer` |
| `duties` | `rule`, `mechanism`, `every_days`, `last_trace` |
| `conflicts` | `question`, `interim`, `asked`, `settled`, `answer` |
| `live` | `asset`, `surface`, `version`, `link`, `owner`, `changed`, `recorded`, `criticism`, `decision` |

`stop` says that the row is a stop, and `stopped` that it has been done. `acted` is anything else done about the ask, a restart included, and it always needs an answer. A chase counts once its date has come.

`decision` is `take down` or `leave while fixing`. The owner decides the usual chase-by period; until then, set a date on each ask.

## What it cannot do

- It cannot see work that is missing from the board: a private request nobody copied, or a page nobody listed. The weekly sample is for that.
- It does not check rule 4, whether an answer was really given, or whether a trace is true.
- It reports. It never chases, takes down or closes anything.
