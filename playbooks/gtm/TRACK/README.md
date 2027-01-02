# The growth track

Time kills deals!

Seven steps: buyer, journey, offer, price, strategy, tactics, scoreboard. `track.json` holds their questions and rules, `schemas/` the shapes, `track.py` decides. Python 3.9 or later on macOS or Linux, nothing to install. In a copy of the repository it reads the skills from `recipes/`; unpacked from the release ZIP it reads them from `skills/`. `vectors/` shows what each rule, state and hash comes to, so another implementation can show it agrees. This is format 4; a file of 6.0.0's format 3 is taken over with `upgrade`. After any change to a track, a schema or a skill file, remake `vectors/hashes.json` from the repository root with `python3 -B tests/test_growth_track.py --remake-hashes`.

## A run

Run this in an empty folder, with `TRACK` set to where this folder is. It takes the first step for an invented business; `output.json`, what an agent hands back, is copied from the example.

```
TRACK=/path/to/business-os/playbooks/gtm/TRACK
python3 -I "$TRACK/track.py" init answers.json --business "Redfern" --owner "Sam Okafor" --path A
python3 -I "$TRACK/track.py" status answers.json
python3 -I "$TRACK/track.py" sheet answers.json --by "Sam Okafor" --expires 2027-04-02 --skill copywriting --may send --money-cap 30000 --per-day 20
echo '{"buyer.worth": {"value": {"amount": 140000, "currency": "GBP"}}, "buyer.turn_away": {"value": "One-off call-outs from homes"}}' > owner.json
python3 -I "$TRACK/track.py" answer owner.json answers.json --by "Sam Okafor"
python3 -I "$TRACK/track.py" start buyer answers.json --agent helper --model NAME
cp "$TRACK/examples/path-a/receipts/20270102T055139Z-1bef9e97.output.json" output.json
python3 -I "$TRACK/track.py" finish RUN output.json answers.json
python3 -I "$TRACK/track.py" confirm buyer answers.json --by "Sam Okafor"
python3 -I "$TRACK/track.py" verify RUN answers.json
python3 -I "$TRACK/track.py" event refusal answers.json
```

`RUN` is the id that `start` prints. `owner.json` holds the owner's own answers; money is in the smallest unit. The sheet names `copywriting`, the skill of the one step that needs a sheet, tactics. A step marked `needs_sheet: false` sends, publishes and spends nothing: it starts without the sheet, and any such effect fails its run. The other steps need an approved sheet. `start` prints the run id and everything the agent gets; `pack` prints the same without opening a run. The agent hands back answers, each with evidence or a dated guess, and what it sent, published or spent, each with its record. A send or follow-up says how many it reached, 1 or more, and they count together towards the daily maximum; a spend says its amount and currency.

The pack says from the sheet what this run may do; everything else is draft only. At finish both the limits frozen at the start and the sheet then in force hold, and the receipt lists under `withdrawn` what the owner took back during the run. The same record of money reported twice is not proof, so each part payment has its own reference.

Whether a run may act is decided once, at its start, and kept in the receipt (`may_act`): a run that was draft only may report no effect and never waits for the owner. A run that may act and hands back a result without `effects` is unclear, so the receipt holds one empty effect, `{}`, in its place; an empty list says that nothing was done, and a draft-only run may leave the field out. An effect that is unclear fails its run; until the owner settles it, and likewise a run that could act and was left open since an earlier day, no later run that reports an effect is proven, and `status` names those runs beside today's runs in progress. An effect that a receipt cannot hold as a value (one with a fraction, for example) is kept as canonical JSON text, with sorted keys, no spaces, text not escaped and numbers as they were sent, and a second report is compared with the record as values. The owner states what really happened as a list of effects in `effects.json`, empty if nothing was sent or spent, and from then on that list is what counts (a run known to be dead can be settled the same day):

```
python3 -I "$TRACK/track.py" settle RUN effects.json answers.json --by "Sam Okafor"
```

Whoever runs the track closes a run that is over without a result with `end RUN answers.json --reason "time was up"`, and one that could act then waits for the owner at once.

Also: `check STEP`, `audience ID` for another kind of buyer, `waive RULE --reason` for the owner, `skill STEP`, `version`, and `--json` on any command. `examples/path-a` and `examples/path-c` are invented businesses taken through all seven steps; `examples/broken` holds files that are refused.

Deals live in each audience's `records`, shaped by `schemas/record.schema.json`. The track's stages say which amounts count. A friendly yes never does. Money received carries `proof`: where it was seen (`bank`, `payment_provider` or `accounts`), the reference and the day. `status` lists who to contact next. With `--json` it gives every open record (`open_records`), the one that has waited longest for us (`longest_wait`, empty when nobody waits), the money at each stage (`by_stage`), what counted in the last seven days (`counted_7_days`) and, on a track with a round, the round's figures (`round`). Nobody types a sum the records already hold.

A step is not started or confirmed while a step it needs is not confirmed (`needs_open`), whether it is new or out of date.

A waiver lasts while what its rule reads stays the same, the list of records included. A least or a most held against money is written as money, with its currency; another currency never meets it.

The track's events say which come from the clock: `every` (`day` or `week`) or `days_before_sheet_ends`. The program that runs the track fires them with `event`.

A track names its own steps, audience, paths, stages and events. Another one goes in `tracks/NAME.json` and starts with `init --track ID`.

## Raise: closing a funding round

Time kills deals!

`tracks/raise.json` is a second track, for an owner raising money. Start it with:

```
python3 -I track.py init round.json --track raise --business "Hartwell" --owner "Robin Vale"
python3 -I track.py status round.json
```

| Step | What you answer |
|---|---|
| round | Target, maximum, minimum, price, what the documents allow |
| story | One fact sheet with a source and date for each figure, and the hard question with its answer |
| investors | Who has not signed, how much each can bring and on what basis: inside first, then warm, then new |
| chain | Each link to the first closing, who holds it, by when |
| waiting | Every investor question, oldest first, answered |
| ask | One message per person, one question, a day. A draft does not count |
| scoreboard | What the round waits for today, and what happens 7 days after your first ask |

Put money already signed into the investor records.

There is no command that writes a record. To add one, add it to `records` under its audience in the answers file, with `id`, `who`, `amount` (in the smallest unit), `currency`, `stage` (one of the track's `stages`), `since`, `next_move` (`us` or `them`), `next_step`, `next_step_by` and, on Raise, `row`, then run `python3 -I track.py status round.json`, which refuses a record it cannot read. To change one, edit it there, with `since` set to the day its stage changed and `proof` added for money received, then run the same `status` command.

`status` works out signed (received included), received, open, yes in words (not counted) and, past the target, by how much the round is oversubscribed and whether the maximum and the documents allow it. A signature changes these figures and asks for no new confirmation. Give each record the `row` of its line in the investor list; a record with none is counted and shown as not on the list. Once the investor list has been confirmed, a smaller signature or a no stops nothing: `status` says by how much the list is short. Only signed or received money counts. Each open question says yes or no to one thing: does its answer change what other investors may be told (terms, numbers, a fact in the story)? While one with yes is open, the `ask` step is due again and its runs are draft only (the owner can waive `ask.r7`). Every other open question is listed first by `status`, and new approaches go on. The round is the business's: its figures, its rules, the pack and whom to contact come from every record, whichever audience is picked. Each investor is a record with a stage and a next step, so `status` says who to contact next. Run `event investor_asked` when a question arrives. A change to the target, maximum, minimum, price or documents reopens the later steps. Every rule can be waived by the owner. `examples/raise` is an invented round taken through all seven steps.

## The skill files

`skills/sales.json` and `skills/raise.json` hold, for each step, the whole text an agent gets (what `skill STEP` prints), its skill, version and SHA-256. A program of your own that runs the track needs these files and the pack, not the repository. A text that does not match its SHA-256 is refused. They are made from the recipes and forms, never written by hand: after any change to one, run `python3 -I track.py skill-files`; `--check` says whether they are up to date. A step whose text asks the agent to look something up also says what to do without web access: a dated guess, marked as one, and what the owner could paste in. The pack of a step, skill included, stays under 64 KB.

## Changes in format 4

Since the format 3 of 6.0.0. A file of that track is taken over, not opened directly:

```
python3 -I track.py upgrade OLD-FILE NEW-FILE
```

The new file goes in the same folder, where the receipts stay; the old one is not changed. Answers and confirmations are carried over, except `scoreboard.longest_wait` and `scoreboard.money_received`. Money received needs its `proof` and the journey map needs `we_say` before their steps are confirmed again, and so do the steps that stand on the journey map.

- `gtm-growth` is 4.1.0: `scoreboard.longest_wait` and `scoreboard.money_received` are gone, and `status` works both out.
- A record may name its row in the investor list (`row`). Money is matched by that id, never by name.
- Money received has `proof`: `seen_in` (`bank`, `payment_provider` or `accounts`), `reference` and `day`.
- A track may have a `round` block; `sum_min` may have `plus` and `notice`; new rule kind `same_by`.
- A rule with `notice` stops nothing once its step has been confirmed. The answers file remembers that in `confirmed_once`, a check's outcome may be `notice`, and `status` lists `notices`.
- `status --json` also gives `round`, `longest_wait`, `counted_7_days` and each step's `needs_open`.
- A step is not started or confirmed while a step it needs is not, in every scope.
- `journey.map` has `we_say`, the words we give the buyer: filled where the answer is satisfying or weak, empty where there is none (new rule kind `blank`).
- Each track and step has a `name`. `path_ask` is the question whose choices are `paths`; a track with one path has neither, and `init` needs no `--path`.
- `skills/*.json` and the `skill-files` command are new.
- `vectors/effects.json` is new: what a run reported, held to the sheet and to earlier runs, with the expected checks and verdict, second reports on a closed run, and what `settle` and `end` leave in a receipt.
- A rule may have `range`: `business` reads every audience's records, and without it the audience's own. `holds` makes a failing rule keep its step's runs draft only. A track may have `questions_to_us`, the table `status` lists first.
- `next_question` also names an answer that lacks the evidence it must have, with `missing`.
- `settle` refuses an open run that was draft only: it can simply be ended.
- A track file that differs from the one last released has a new `track_version`.
- `vectors/round.json` is new; `vectors/hashes.json` covers both tracks.

## What a receipt proves

Which track, skill, files and answers were handed over, to which agent and model, what came back, which checks passed, failed, did not run or were waived by the owner, and what was reported as sent or spent. `verify` says what has changed since.

It cannot prove that a model read or obeyed a text. That is why the output is checked.

## What the runner must enforce

There is no login here. `--by`, `--agent` and `--today` are taken as given, and the files can be edited by anyone who can write them. The program that runs the track must:

- know who is the owner and who is an agent, and let only the owner confirm, waive, approve and settle;
- supply today's date;
- keep receipts where agents cannot change them;
- hold caps, daily limits and end dates in the tools that send and spend, and report every effect.
