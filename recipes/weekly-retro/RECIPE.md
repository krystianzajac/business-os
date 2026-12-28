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

1. **Prepare (agent).** First compare the register with last week's signed note: the date and the last number must be the same. If not, stop and tell the person; nothing is added until it is put right. Then, from the week's records, list what went wrong or nearly did, what was late, and what an agent was corrected on. Take the open changes in the register. Copy the [template](templates/RETRO.md). Leave out every name of a person: say "the reviewer".
2. **Close last week (agent, person decides).** The business keeps one small register of changes, `changes.json` ([template](templates/changes.json)), and every retro carries it on. Each change has a number (no gaps), the date it was opened, the change, an owner who is a role, a due date, a sign, a status (`open`, `held` or `dropped`), the date of the last retro that looked at it and, as needed, the evidence that it held or the reason and the role that dropped it. A change is built the day it is decided, and `built` names the merged change; one only "proposed" does not hold. Look at every open change. Mark it `held` with one line of evidence, or leave it open. Evidence is the message or record as delivered, link targets, attachments and formatting included: an index, export or summary only points to it, and a lesson is never recorded as failed from one. Only a person may mark a change `dropped`. Nothing is ever deleted: closed changes stay in the register.
3. **Find the cause (agent drafts, person confirms).** For each item: one cause, stated as a fact about the work and not about a person. Several items with one cause are one finding.
4. **Choose the change (person decides).** One change to the way of working for each finding: a checklist step, a required field, a check that runs, a time limit, a handover. "Be more careful" and "remind people" are not changes. Each change has an owner, a date, and a sign: something seen in the records that would look different if the change did not work. The agent adds it under the next number.
5. **A quiet week.** If there is nothing to report, write the one line `Nothing to report this week.` and still compare the register, look at every open change and write the closing date and number into the note.
6. **Check.** Run `python3 -I -B scripts/check_retro.py changes.json`. It reads only the register, never the retro text: it fails on a gap or a doubled number, a change not looked at in this retro, a held change without evidence, an earlier change with no `built`, a dropped change without a reason and a role, a bad date or order, a wrong type, an unknown or doubled field. A new register simply has `last_id` 0. The check cannot see whether the evidence is true, or whether someone reset `last_id` together with the last change: that is why every signed note, a quiet one too, records the date and the last number, and step 1 compares them. A person checks the evidence.
7. **Repeats (agent proposes, person decides).** A point that comes back in three retros becomes a written proposal to the playbook's owner. The agent never edits a playbook, a control or an instruction file itself.
8. **File it.** The person who decided signs the note off by name in the business's own records, outside the public text of any playbook. A copy of that week's `changes.json` is kept with it.

## Human touchpoints

The person decides each change in step 4 and each closing result in step 2. Nothing is sent to anyone outside the business.

## Authority and limits

This recipe grants no authority. A change that alters access, a protection, a schedule or an agent's own instructions needs the approval that rule already requires; the retro only proposes it. The agent writes the retro record and nothing else. No blame and no scores for people: a retro that names a person as the cause is rewritten as a cause in the work, or the matter goes to the independent person.

## Chain

Reads: the week's task, ticket and correction records and the previous retro. Writes: the retro record. Hands to: the owner, who decides. Final reader: the owner.

## Private configuration

Where the retro is kept, who the independent person is, and the day it is held are the business's own and are not in this recipe.

## Acceptance evidence

Three weekly retros in a row that pass the check, where at least one change was closed as `held` with evidence from the records or as `dropped` with a reason, and the owner confirms the fifteen minutes were enough. Each `held` line and each lesson recorded as failed cites the delivered message or record itself (fails: a lesson marked failed because an export shows no link, when the delivered message holds it).

## Evidence level

SPECIFIED. The check script is tested offline on invented retros; nothing here has yet been observed in a real business.
