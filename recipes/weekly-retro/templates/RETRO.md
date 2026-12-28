# Weekly retro, week of YYYY-MM-DD

Keep the next line only for a quiet week, and then delete the section after "The register" that asks what went wrong. Otherwise delete the line. The other sections stay every week.

Nothing to report this week.

## The register

| | Date of the retro | Last number in `changes.json` (`last_id`) |
|---|---|---|
| Last week, copied from last week's signed note | YYYY-MM-DD | (...) |
| At the start of this retro, read from the register before anything is added | (...) | (...) |
| At the end of this retro | YYYY-MM-DD | (...) |

In the very first retro there is no earlier note: write "none" in the first row, and the register starts at 0. In every later retro, the first two rows must be the same. If they are not, stop: a change was lost or the wrong register is open. Compare with last week's copy of the register and put it right first.

## What went wrong, nearly did, ran late or needed correcting

For each item: what happened, the one cause in the work (no names), and the number in `changes.json` of the change that answers it.

- What happened: (...). Cause: (...). Change number: (...)

## Last week's changes

Update `changes.json`: set each change you looked at to `looked_at` = this week's date and `status` `open`, `held` (with evidence) or `dropped` (with the role in `by` and the reason). Add each new change at the end with the next number (build it the same day and name the merged change in `built`, or drop it with the reason), and raise `last_id` and set `last_retro` to this week's date. Never delete or renumber a change. Then fill in the last row of the table above, and keep a copy of `changes.json` with this note.
