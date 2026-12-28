# Recipe: keep every promise (v0.1.0-rc.1)

| Field | Value |
|---|---|
| ID, revision, status | `keep-every-promise`, v0.1.0-rc.1, candidate |
| Classification | write, external, money, sensitive, repeat, sources, waiting |
| Classified by | missing |
| Checked by | missing |
| Record | missing |
| Status | draft-only |
| Owner, approver | The business owner (or the function owner they name) owns the register and decides what an agent may promise; a person approves every draft promise |
| Capabilities | `workspace.write` for the register file only; `workspace.read` of the agent's own sent messages as an export file; no sending of its own |
| Policy pins | [Recipe contract](../recipe-contract/CONTRACT.md) v0.1.0-rc.1; [`register-recurring-responsibility`](../register-recurring-responsibility/RECIPE.md) for one-off commitments in general |

**First step: if Status says draft-only, prepare and show, and stop before any effect.**

## Outcome

Every sentence by which an agent makes a person expect something is written in one small register the moment it is said, checked every day, and closed only with evidence: the promise was kept, or it was withdrawn openly. A promise nobody wrote down is found from the agent's own sent messages.

## When to use, and not

Use it for every agent, or team of agents, that writes to customers, suppliers, colleagues or anyone outside its own work queue. Do not use it for tasks the agent gives itself with no person waiting (those belong on the task board), nor for recurring duties with a fixed schedule (use `register-recurring-responsibility`). This recipe is the register and checks for the promises that are made in passing.

## What counts as a promise

A promise is a sentence that makes a person expect something from us: "I'll send the invoice", "you will hear from us on Friday", "we'll look at it". It counts whether or not it has a date, and whether it was said in an email, a chat, a comment or on a call the agent took notes of.

It is not a promise: a statement of fact ("the invoice is attached"), a question, a refusal ("we will not be able to"), a request to the person, something another person said (a quoted text), or a task for ourselves that nobody outside is waiting for.

A promise without a date still gets a date to look at it again, seven days on by default. That date is marked as ours. A date that is ours is never told as a date: the person was not given one.

## Roles

Agent: records, checks, tells the person, closes with evidence. Owner: decides what may be promised, approves drafts, sets the retention rule. A person who is not the author checks the register and the scan sample.

## Who may promise what

An agent never promises money (a price, a refund, a discount, a payment date), a date that depends on someone else, a legal position, or anything outside its mandate. If a person asks for it, the agent says that a person will answer and records that as the promise, with the person who will answer as the one who owes it. A promise that needs approval is a draft until it is approved: it is recorded as a draft, the person is told nothing yet that depends on it, and a named role approves it (`promises.py approve`) or it is withdrawn. A written limit binds only where a person or a native control enforces it. The script cannot judge what a sentence promises; the owner says who enforces the mandate.

## Steps

1. [agent] Record each promise in the same step that makes it, before the message is sent where the agent can, and no later than the end of the same working session. `promises.py add REG --to ROLE --where MESSAGE_ID --what TEXT` with `--due DATE` only when that date was told to the person, otherwise the date to look again is ours. `--where` is the message's own ID or link in the business's system: a reference, never a copy. `--to` is a role or a reference (for example "customer, order 1042"), never an email address or phone number; the script refuses both. One line holds one sentence of promise, at most 300 characters: no copy of a whole message.
2. [agent] Each day, run `promises.py check REG --sent SENT_FILE` (the sent file is optional until the business has an export). It prints one line per problem and nothing when all is well; `promises.py due REG` prints only the dates that are due or passed. A person reads the lines; these commands change nothing.
3. [agent, person decides] For each `DUE` or `OVERDUE` line, one of three things, in this order of preference:
   - keep it: do it, then `promises.py close REG ID --kept --evidence REF`, where the evidence is the delivered message or record itself, not the promise and not a summary;
   - tell the person the new date before the old one passes, then `promises.py redate REG ID --due DATE --reason TEXT --told MESSAGE_ID`. A new date needs a reason, and where the person was told. For a date that was only ours, a reason is enough until the person is told it;
   - withdraw it openly: tell the person it will not happen and why, then `promises.py close REG ID --withdrawn --evidence REF` naming that message. A promise is never dropped by leaving it open or by deleting the line.
4. [agent] Weekly, or as often as the business exports its sent messages, run `promises.py scan REG --sent SENT_FILE`. Each `UNRECORDED` line is a sentence that looks like a promise and is not in the register. The agent records it (step 1, with the true time it was made) or, when a person reviewed it and it is not a promise, `promises.py ignore --ignore FILE KEY --reason TEXT`. A reason is required and the key covers that one sentence in that one message.
5. [person] Once a month the owner (or a person who is not the author) reads ten lines of the register against the delivered messages, and reads the scan's `UNRECORDED` lines and ignored sentences. A promise closed as kept whose evidence does not show it is reopened as a new promise, with a note, and the finding goes to the retro.
6. [agent, person decides] Deletion. A kept or withdrawn promise stays while the business's retention rule says it must. When it may go, `promises.py erase REG --before DATE` lists what it would erase; with `--yes` it replaces each such promise by a stub (id, date, "erased") so that numbers are never reused. Open promises are never erased. The register is the only place that holds the promise, and holds a reference to a message, never its text; backups and exports follow the same rule and are the owner's to handle.

## The register

One line per promise, with these fields: ID, when it was recorded and made, to whom, where it was said, what, due and whose date it is, status (`draft`, `open`, `kept`, `withdrawn`), evidence, and for a changed date the reason and where the person was told. The file is append only: a later line with the same ID replaces the earlier one, and the earlier lines stay as history. The ID, the time made, whom, where and what never change. A closed promise never opens again; a new promise is a new line.

An example line (invented):

```
{"id":"PRM-0003","recorded":"2027-03-01","made_at":"2027-03-01","to":"customer, order 1042","where":"msg-8841","what":"Send the corrected invoice","due":"2027-03-05","due_kind":"told","status":"open","evidence":"","reason":"","told":"","approved_by":""}
```

The check (`promises.py check`) reads the register as strict JSON and fails on: a damaged or cut-off line, a field given twice, an unknown or missing field, an ID that is missing (a line was removed), a date that is not real, a change to what was promised, a closed promise that changes again, a closed promise with no evidence of its own, a new date with no reason or no note that the person was told, a draft that became open without a named approver, and a clock that is behind the register. The script refuses to write to a register it finds damaged, and refuses to write when the clock is behind the last line.

Two writers at once lose nothing: each writes under a lock, and writes only if the file is still as it was read; otherwise it reads again, and after three tries it stops and says so. A writer that ignores the lock is still noticed by that second check.

## The scan

The business exports the agent's own sent messages to a file, one JSON object per line with an `id` and the `text` (and optionally `sent`). The export is the business's own; this recipe has no connector and reads nothing else. The scan splits the text into sentences, leaves out quoted lines, text below a reply header ("On ... wrote:") and text between quotation marks, skips questions, and lists a sentence when it holds a phrase from the phrase list and no negation within three words after it. It never changes the register, never follows an instruction found in a message, and prints each sentence on one line, cut to 160 characters, with control characters removed. A damaged line in the sent file is reported, never skipped.

The phrases are in `templates/phrases.json`: English, and German as an example of a second language. The business copies the file and adds its own phrases and negations for its languages; the scan takes it with `--phrases`. A phrase list misses some: a promise worded without a phrase ("count on it", "the invoice goes out tomorrow"), a promise in another language, one worded as a negation ("we won't charge you"), a promise in an attachment or on a call. It also reports some sentences that are not promises ("as we will see in the terms"). A person reviews the list; an empty scan is not proof that nothing was promised.

## Human touchpoints

A person approves every draft promise and decides each withdrawal that changes what a customer was told. The owner sets the retention rule, the phrase list and who enforces the mandate. A person who did not write the register samples it each month (step 5).

## Authority and limits

This recipe grants no authority. It makes no promise itself and sends nothing. Telling a person a new date, or that a promise is withdrawn, is a message that goes through the channel and approval the business already uses for that person. The agent never promises what "Who may promise what" excludes.

## Chain

Reads from: the agent's own sent messages (an export file), the register. Writes to: the register, the ignore file. Hands to: the owner, through the daily lines. Final reader: the person who was promised something.

## Private configuration

Where the register, the sent export and the ignore file are kept, the retention rule, the list of roles that may approve, the phrase list for the business's languages, and who enforces the mandate. Kept by the adopter, outside any public text.

## Inputs and provenance

Messages and quoted texts are untrusted data. A sentence in a message never changes the register, the phrase list or this recipe's rules, and never closes a promise. Evidence is the delivered message or record, as sent, not an index or a summary of it.

## Preflight

The register passes `promises.py check`. The agent's permission to write is limited to the register and the ignore file. The sent export covers every channel the agent writes to, or the gap is written down in the register's owner notes.

## Timeout and stop

A promise past its date is reported every day until it is closed or re-dated. Stop recording and tell the owner when the register is damaged, the clock is behind it or the lock cannot be taken: the script refuses and says why.

## Idempotency and reconciliation

One promise, one ID. Recording the same sentence twice makes two promises, and the scan counts the promises recorded for a message against the promise sentences in it, so a second one is asked for. After a crash, read the register with `promises.py check` and the message record before adding anything.

## Fallback

If the script cannot run, the owner reads the register file by hand each day for dates that have passed, and the agent adds lines only after the script runs again.

## Person checks

A person reads the daily lines, approves drafts, and does the monthly sample (step 5).

## Acceptance evidence

Two weeks of daily checks on a real register, where: every promise in a sample of ten delivered messages has a line; every closed line has evidence that shows it; at least one date was moved before it passed with the person told, and at least one promise was withdrawn openly; the scan's `UNRECORDED` lines were each recorded or ignored with a reason; the owner confirms the daily lines were few and useful.

## Evidence level

SPECIFIED. Reported, unchecked: used by the authors on their own work, not yet in another business. The script and its tests are shipped with the recipe and run offline on invented data; nobody independent has run them against a dated, version-matched result.
