# Worked example: the daily list of promises

*Fictional. Fernhill Software Ltd and every name, date and figure here are invented.*

**The self-check.** The founder and the support lead answered apart. Promises scored 2 of 8 and written work 3 of 8, so those are the weakest. They disagreed on questions 1, 4, 7, 8, 9 and 12. The founder thought that promises were partly written down; the support lead said no. That talk was worth more than the score.

**The workflow.** "Daily list of promises due or late": an internal list made every working day from the meeting notes and the task board. Nobody outside sees it, and a wrong line is corrected in a minute. The founder turned down a first idea, automatic refunds, because it moves money.

**The starting number.** In November, customers were the first to notice 6 of 40 late promises: 15 percent.

**The tasks.** Six, each starting at L0. Telling a customer about a delay stays with a person.

**The run.** On 4 January the founder fixed success: no late promise missed, and at most 10 percent corrected in rounds of at least 40 cases. The shadow run began on 7 January. The Friday spreadsheet stayed in charge.

| Round | Checked | Corrected | Correction rate |
|---|---|---|---|
| 1 | 50 | 9 | 18 percent |
| 2 | 50 | 6 | 12 percent |
| 3 | 50 | 4 | 8 percent |

After round 1 most corrections were about the wrong owner. The team made a lasting rule: whoever speaks the promise owns it until someone else accepts it.

**The decision.** The check finds nothing after round 3. After round 2 it refused, because 12 percent was above the limit. In round 3 the customer was still first to notice 3 of 20 late promises, 15 percent as before. That is expected, because nobody works from the new list yet; the founder will count again after the next round. All four corrections came from task 1, so it stays at L0. The founder raises tasks 2 and 3 to L1 and no others. After one more full round, Dana Reed ends the Friday spreadsheet on the day the founder sets.

## The file

```json
{
  "self_check": {"owner": [2, 2, 1, 1, 2, 1, 1, 1, 2, 1, 1, 2], "doer": [1, 2, 1, 0, 2, 1, 0, 0, 1, 1, 1, 1]},
  "workflow": {"name": "Daily list of promises due or late", "class": "INTERNAL_LOW", "never_list_checked_by": "Founder",
    "often": true, "written_rules": true, "measurable": true, "easy_to_undo": true},
  "starting_number": {"what": "late promises that the customer noticed first", "count": 6, "out_of": 40, "when": "November 2026", "source": "support inbox and task board", "better": "lower"},
  "tasks": [
    {"task": "1. Find promises in notes and on the board", "may_earn": "L2", "checked_by": "Dana Reed"},
    {"task": "2. Write each as one line with its source", "may_earn": "L2", "checked_by": "Dana Reed"},
    {"task": "3. Add the owner and date, or mark them unknown", "may_earn": "L1", "checked_by": "Dana Reed"},
    {"task": "4. Sort into late, due this week and later", "may_earn": "L2", "checked_by": "Sam Cole"},
    {"task": "5. Put the list on the team's board", "may_earn": "L1", "checked_by": "Sam Cole"},
    {"task": "6. Tell a customer about a delay", "may_earn": "L0", "checked_by": "Sam Cole"}
  ],
  "shadow": {"success": ["no late promise missed", "at most 10 percent corrected"], "success_fixed": "2027-01-04", "starts": "2027-01-07",
    "running_now": 1, "most_at_once": 1, "old_way_retired_by": "Dana Reed", "smallest_round": 40, "highest_rate_percent": 10},
  "rounds": [
    {"checked": 50, "corrected": 9, "success_held": [true, false], "reasons": [{"task": 3, "reason": "wrong owner", "kind": "lasting rule", "cases": 6}, {"task": 3, "reason": "date missed", "kind": "one case", "cases": 3}]},
    {"checked": 50, "corrected": 6, "success_held": [true, false], "reasons": [{"task": 3, "reason": "date missed", "kind": "improvement", "cases": 4}, {"task": 1, "reason": "not a promise", "kind": "one case", "cases": 2}]},
    {"checked": 50, "corrected": 4, "success_held": [true, true], "reasons": [{"task": 1, "reason": "not a promise", "kind": "one case", "cases": 4}]}
  ],
  "number_now": {"count": 3, "out_of": 20, "when": "round 3"},
  "serious_errors_open": 0
}
```
