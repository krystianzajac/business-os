# Recipe: weekly retro (v0.1.0-rc.1)

| Field | Value |
|---|---|
| ID, revision, status | `weekly-retro`, v0.1.0-rc.1, candidate |
| Classification | write, control, sensitive |
| Classified by | missing |
| Checked by | missing |
| Record | missing |
| Status | draft-only |
| Owner, approver | The business owner (or the function owner they name) decides every change the retro proposes |
| Capabilities | `workspace.read` of the week's tickets, incident notes, task board and corrections; `workspace.write` for the retro record only |
| Policy pins | [Recipe contract](../recipe-contract/CONTRACT.md) v0.1.0-rc.1; [`core/STOPS_AND_GATES.md`](../../core/STOPS_AND_GATES.md) for what only a person may change |

**First step: if Status says draft-only, prepare and show, and stop before any effect.**

## Outcome

Once a week, in fifteen minutes, a small business learns from its own week: each thing that went wrong, nearly did, ran late or needed an agent to be corrected gets one cause and one change to the way of working, with an owner, a date and a sign that shows whether it worked. Next week starts by checking whether last week's changes held.

## When to use, and not

Use it weekly, for the whole business or for one function. Do not use it for an incident that needs action today (handle that first, then it may appear here), and never for a matter about somebody's conduct: that goes to the independent person the business has named for it, not into the retro. The retro holds no scores or rankings of people.

## Steps

1. **Prepare (agent).** From the week's records, list what went wrong or nearly did, what was late, and what an agent was corrected on. Take the previous retro's open changes. Copy the [template](templates/RETRO.md). Leave out every name of a person: say "the reviewer" or "the owner of the task".
2. **Close last week (agent, person decides).** Every change has an ID: the date of its retro and a number, such as `2027-01-08-1`. The retro lists one row for each change the previous retro left open, that is its new changes and its own changes still NOT HELD or NOT DONE, under the same ID. Write HELD, NOT HELD or NOT DONE with one line of evidence: what the sign showed. A change that is not HELD stays open under its ID, week after week. Only a person may write DROPPED, and the evidence then names the role and the reason (`role: reason`). Nothing is dropped silently.
3. **Find the cause (agent drafts, person confirms).** For each item: one cause, stated as a fact about the work and not about a person. Several items with one cause are one finding.
4. **Choose the change (person decides).** One change to the way of working for each finding: a checklist step, a required field, a check that runs, a time limit, a handover. "Be more careful" and "remind people" are not changes. Each change has an owner, a date, and a sign: something that will be seen in the records, and that would look different if the change did not work.
5. **A quiet week.** If there is nothing to report, write the one line `Nothing to report this week.` and still close last week's changes.
6. **Check.** Run `python3 -I -B scripts/check_retro.py <this retro> <previous retro>`. It fails when an open change is missing, listed twice, unknown or renamed, or a finding lacks an ID, cause, change, owner, date or sign. Only for the very first retro, when there is no previous one, run it with `--first` and no previous file; later weeks without a previous file are an error. The check reads the form only: a person checks that each cause is right and each piece of evidence is true.
7. **Repeats (agent proposes, person decides).** A point that comes back in three retros becomes a written proposal to the playbook's owner. The agent never edits a playbook, a control or an instruction file itself.
8. **File it.** The person who decided signs it off by name in the business's own records, outside the public text of any playbook.

## Human touchpoints

The person decides each change in step 4 and each closing result in step 2. Nothing is sent to anyone outside the business by this recipe.

## Authority and limits

This recipe grants no authority. A change that alters access, a protection, a schedule or an agent's own instructions needs the approval that rule already requires; the retro only proposes it. The agent writes the retro record and nothing else. No blame and no scores for people: a retro that names a person as the cause is rewritten as a cause in the work, or the matter goes to the independent person.

## Chain

Reads: the week's task, ticket and correction records and the previous retro. Writes: the retro record. Hands to: the owner, who decides. Final reader: the owner.

## Private configuration

Where the retro is kept, who the independent person is, and the day it is held are the business's own and are not in this recipe.

## Acceptance evidence

Three consecutive weekly retros that pass the check, where at least one change was closed HELD or NOT HELD with evidence from the records, and the owner confirms the fifteen minutes were enough.

## Evidence level

SPECIFIED. The check script is tested offline on invented retros; nothing here has yet been observed in a real business.
