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
cp "$TRACK/examples/path-a/receipts/20270102T140153Z-44713b5e.output.json" output.json
python3 -I "$TRACK/track.py" finish RUN output.json answers.json
python3 -I "$TRACK/track.py" status answers.json
python3 -I "$TRACK/track.py" confirm buyer answers.json --by "Sam Okafor" --seen N
python3 -I "$TRACK/track.py" verify RUN answers.json
python3 -I "$TRACK/track.py" event refusal answers.json
```

`RUN` is the id that `start` prints, and `N` the number in the line `status` prints for what waits. `owner.json` holds the owner's own answers; money is in the smallest unit. The sheet names `copywriting`, the skill of the one step that needs a sheet, tactics. A step marked `needs_sheet: false` sends, publishes and spends nothing: it starts without the sheet, and any such effect fails its run. The other steps need an approved sheet. `start` prints the run id and everything the agent gets; `pack` prints the same without opening a run. The agent hands back answers, each with evidence or a dated guess, and what it sent, published or spent, each with its record. A send or follow-up says how many it reached, 1 or more, and they count together towards the daily maximum; a spend says its amount and currency.

A run writes only what it changed itself: where a line or answer was changed, removed or erased since `start`, it stays as it is and the receipt names it. While a run is open its receipt holds `given`, a random `salt` and the SHA-256 of `[salt, cells]` for each line handed out (`[salt, value]` for other answers); `finish` removes it. Forgetting a person removes it from every open run and sets `erased_meanwhile`: that run writes no answers, and the step is started again. Whatever closes it (`finish`, `end`, `settle`), its receipt keeps of what was done only the kind, number and sum of each effect that passed its check, `{"unreadable": true}` for any other (you then settle the run), and not the reason it ended; so does a run already closed that still waits for you. The pack says from the sheet what this run may do; everything else is draft only. At finish both the limits frozen at the start and the sheet then in force hold, and the receipt lists under `withdrawn` what the owner took back during the run. The same record of money reported twice is not proof, so each part payment has its own reference.

Whether a run may act is decided once, at its start, and kept in the receipt (`may_act`): a run that was draft only may report no effect and never waits for the owner. A run that may act and hands back a result without `effects` is unclear, so the receipt holds one empty effect, `{}`, in its place; an empty list says that nothing was done, and a draft-only run may leave the field out. An effect that is unclear fails its run; until the owner settles it, and likewise a run that could act and was left open since an earlier day, no later run that reports an effect is proven, and `status` names those runs beside today's runs in progress. An effect that a receipt cannot hold as a value (one with a fraction, for example) is kept as canonical JSON text, with sorted keys, no spaces, text not escaped and numbers as they were sent, and a second report is compared with the record as values. The owner states what really happened as a list of effects in `effects.json`, empty if nothing was sent or spent, and from then on that list is what counts (a run known to be dead can be settled the same day):

```
python3 -I "$TRACK/track.py" settle RUN effects.json answers.json --by "Sam Okafor"
```

Whoever runs the track closes a run that is over without a result with `end RUN answers.json --reason "time was up"`, and one that could act then waits for the owner at once.

Also: `check STEP`, `audience ID` for another kind of buyer, `waive RULE --reason` for the owner, `skill STEP`, `version`, and `--json` on any command. `examples/path-a` and `examples/path-c` are invented businesses taken through all seven steps; `examples/broken` holds files that are refused.

Deals live in each audience's `records`, shaped by `schemas/record.schema.json`. The track's stages say which amounts count. A friendly yes never does. A signature can carry `proof` too, seen in `document`. Money received carries `proof`: where it was seen (`bank`, `payment_provider` or `accounts`), the reference and the day. `status` lists who to contact next. With `--json` it gives every open record (`open_records`), the one that has waited longest for us (`longest_wait`, empty when nobody waits), the money at each stage (`by_stage`), what counted in the last seven days (`counted_7_days`) and, on a track with a round, the round's figures (`round`). Nobody types a sum the records already hold.

A step is not started or confirmed while a step it needs is not confirmed (`needs_open`), whether it is new or out of date.

A waiver lasts while what its rule reads stays the same, the list of records included. A least or a most held against money is written as money, with its currency; another currency never meets it.

The track's events say which come from the clock: `every` (`day` or `week`) or `days_before_sheet_ends`. The program that runs the track fires them with `event`.

A track names its own steps, audience, paths, stages and events. Another one goes in `tracks/NAME.json` and starts with `init --track ID`.

## A normal day

You type one line for each thing that happens. Nobody edits a file, and there is nothing to confirm. Say once who you are on this computer, then work from your business's folder with the short command `track`, which is beside `track.py` (Ferry Lodge and Lena Ash are invented; the lines below assume it is on your path; `status` prints the next line ready to paste, with the right path and name in it):

```
track me "Sam Okafor"                        # once
track new "Ferry Lodge"                      # a new name
track talking "Ferry Lodge"                  # they replied
track offered "Ferry Lodge"                  # price sent
track friendly_yes "Ferry Lodge"             # yes
track paid "Ferry Lodge" --proof bank "statement line 7"   # money received
track fix "Ferry Lodge" --amount "GBP 180"   # a typing mistake put right
```

A funding round is the same, with its own stages, and two lines for a question somebody asks you:

```
track question "Lena Ash" "Who owns the designs?" no
track answered "Lena Ash" "The company does."
```

`no` means the answer does not change what others may be told; with `yes`, new approaches wait for it. Every answer ends by saying who to contact next and why.

- **What was sent:** a price to a buyer, or asking an investor, records the message from your sheet and the price or open amount it quoted that day. When several messages fit, add `--sent ID`.
- **The next step:** a new stage proposes the usual next step and day and shows them. `--next`, `--on` and `--move us|them` say otherwise.
- **Who is typing:** `me` is kept on this computer only, and counts only when a person types at a terminal. A command without a terminal, or in an agent's session (`CLAUDECODE`, `CODEX_...`), doesn't take it and says why. Without a name and without `--by`, progress is kept as "not named", and a change to a decision waits for the owner. Somebody not named may answer only what an agent may answer; for the rest, say who you are. The owner cannot be written as "not named"; `track.py owner "Your Name"` puts right a file where it is. An agent always adds `--by` and its own name.
- **Somebody new in a round:** asking a person who is not on the investor list adds them to it, and their message is recorded like anybody's.
- **Proof:** the day is today unless you give it.
- **What waits for you:** an agent's change to a decision is kept apart as a proposal, and nothing counts, quotes or hands it out until you confirm the step, the question or the one line. Your own change counts at once.
- **Money that counts:** signed counts when the owner records it, or when the signed document is named: `track signed "Lena Ash" --proof document "subscription form" 2027-01-04`. Anybody else's word alone is kept and shown, and counts nowhere. Once money counts, only the owner lowers it or takes it back, and says why. An amount on the investor list that somebody else moves by more than a tenth is said in `status`, and the old figure is kept.
- **One person, one line:** in a round a second record under the same name is refused, and the answer shows the command for the first one.

A record is changed by its name or its id, which `record list` shows. `record withdraw NAME --why "..."` takes out one written by mistake: it counts nowhere and stays on the list with `--all`. The owner withdraws any record, anybody else only one they added. Each change is kept as a version with who, when and why, and the newest is the record. A move to a stage that means something, such as a no, reopens the steps it should.

To forget a person: `track record erase "Lena Ash"` (the owner only). The owner, and nobody else, can still change such a deal's stage, amount and day by its number (`record change d1 --stage received`) or withdraw it, and nothing about the person is written again. What waited for your yes or no about them is dropped, and you are told. The words on their own lines, and on messages to them, are cleared; numbers, dates and choices stay. Their lines stay on your lists: you may change the amounts, dates and choices on them or take them out, nobody writes words on them again, no record is linked to them, and they go into no pack or message. A list that belongs to an audience has its own numbers per audience; a business-wide list shares its numbers with all of them. A line whose number is not on the list at that moment is a new line, and a new line never takes a number that the list, or anything pointing to it, still names (another list's `w1` is another number): it gets the next one, also when you write back a line you removed earlier, what points to it follows, and the reply says so. What a waiting line kept of an old value that named them is dropped, so that line waits for your yes. A line typed for the same name with no link is somebody new. The sums stay, and the name, in the spelling it is written in, goes from the answers, records, proposals and messages. Receipts and outputs that still name them are listed so that you can delete them; text that calls them something else, such as a nickname, is not found, and where a part of their name is still written the reply asks you to read it yourself. A name of one word, such as "Will", is shown first with each place it changes, and goes only with `--yes`. The same lines in another order are the same value, and only you change the order. Investors are kept inside, then warm, then new, and questions oldest first: the program does that itself. A value handed back unchanged is nothing new, unless it brings evidence the answer does not have, or a guess where it has neither: that is a proposal too, shown as `evidence: old -> new`, and your yes replaces the evidence.

## What counts, and who says so

The file trusts who types: `--by` is taken as written. A server that runs the track for several people must check who each one is and set `--by` itself.

- **Yes and no:** `status` shows each proposal on one line with its number, the old and new value, who and when. `confirm p3` takes one; any other for the same place is then out of date, and the reply says so. Until you take one of two that compete for a place, the step is not ready and `status` gives both numbers. `reject p3 --reason "..."` turns one down. A step, a question or a line is taken or turned down with `--seen 5`, up to the last number you read, as in `confirm story --seen 5` or `reject story.facts#f1 --seen 5`. Where two proposals compete for one place, it asks for the number of the one you mean. Only `reject` says no: saving a value unchanged leaves what waits for it. Where you change the words a proposal was made on, it is shown as out of date and only its own number takes it; one your words already hold is done. One left with nothing to be about, on a line you removed or as evidence for a value you changed, is dropped, and the command says so. An agent that hands back the value that is there withdraws its own proposal. `status` says what you turned down in the last 7 days, and an agent's pack carries the last 30 days, 20 at most.
- **In force and proposed:** `answers` holds only what is in force, and `proposals` what waits for the owner. Totals, quoted amounts, limits and packs read `answers` and the records. A step not yet confirmed is judged with its proposals.
- **Writing:** what the owner changes goes straight into `answers`. Anybody else's decision is a proposal. Progress, such as a link done or a message sent, goes straight in. `confirm` moves exactly what it names.
- **Who:** `confirm`, `waive`, `sheet`, `settle` and `record erase` are the owner's; a question may let another agent than the proposer verify it. `record` and `question` take `--by`, else the saved name, else "not named".
- **Money:** only the owner, or a named document or payment, makes it count. Only the owner lowers it or takes it back.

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

Records are written with the `record` commands above, never by hand: a record that differs from its newest version is refused.

`status` works out signed (received included), received, open, yes in words (not counted) and, past the target, by how much the round is oversubscribed and whether the maximum and the documents allow it. A signature changes these figures and asks for no new confirmation. Give each record the `row` of its line in the investor list; a record with none is counted and shown as not on the list. A smaller signature or a no stops nothing: `status` says by how much the list is short. Only signed or received money counts. Each open question says yes or no to one thing: does its answer change what other investors may be told (terms, numbers, a fact in the story)? While one with yes is open, the `ask` step is due again and a new run may only follow up with people already approached, where the sheet allows follow-ups, and is draft only otherwise (the owner can waive `ask.r7`). Every other open question is listed first by `status`, and new approaches go on. The round is the business's: its figures, its rules, the pack and whom to contact come from every record, whichever audience is picked. Each investor is a record with a stage and a next step, so `status` says who to contact next. Run `event investor_asked` when a question arrives. A change you make to the target, maximum, minimum, price or documents counts at once, and the command says what it affects. Every rule can be waived by the owner. `examples/raise` is an invented round taken through all seven steps.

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
- A rule may have `range`: `business` reads every audience's records, and without it the audience's own. `holds` makes a failing rule leave its step's runs follow-ups only. A track may have `questions_to_us`, the table `status` lists first.
- `next_question` also names an answer that lacks the evidence it must have, with `missing`.
- `settle` refuses an open run that was draft only: it can simply be ended.
- A track file that differs from the one last released has a new `track_version`.
- `vectors/round.json` is new; `vectors/hashes.json` covers both tracks.

## What a receipt proves

Which track, skill, files and answers were handed over, to which agent and model, what came back, which checks passed, failed, did not run or were waived by the owner, and what was reported as sent or spent. `verify` says what has changed since.

It cannot prove that a model read or obeyed a text. That is why the output is checked.

## One fault holds one thing

Every rule, and every required question, says `fault`. `line`: the lines at fault are left out of the work and named at the top of `status` with what they need; everything complete goes on, and a number that is short is told. `step`: the step waits, because nothing in it is usable or what is missing would make what we send wrong. A step's own pack shows every line, so it can be put right; later steps get only the sound ones (`set_aside` lists the rest).

## When the owner confirms again

Only for decisions. A question or column marked `progress` (a link done, a person added, a day or a next step moved) changes without it. A list with `approved_kind` is contacted only inside the kinds the owner has confirmed: somebody of another kind whom an agent adds is listed and left out until the owner approves that kind (before any kind is approved, that is everybody an agent adds), by confirming any line of it or the step. A yes to a proposed change of something else on the line, such as its name, is not that. A step is ready for your yes on what is in force in earlier steps and on what waits in the step itself. A decision an agent changes waits: the confirmed version goes on working until the owner confirms the step. What the owner changes in their own name is the decision: it counts at once where the rules pass, and the command says what changed and what it affects. Later lines that carry the old value are left out until no cell of theirs says it (a line that names another by its id, until it names another), say yes to one as it stands (`confirm tactics.pieces#m1`) or confirm the step, which names the lines it kept and what they still carry; such a line asks again if what it waited on changes again. An old value that is in force again is not held against a line. A line that only names another line by its id, such as a piece in a renamed channel, is also released by new words for it. Your yes to a proposal, or your own writing, counts for the cells it changes and for no other: it does not confirm a line, or keep a line of another audience, that you were not shown. What a yes leaves out of date is named with its number. This reaches every audience that uses a business-wide answer. Where it cannot be told, the later step asks again. Where a rule fails, the step waits and the command says what is missing. A line added to an earlier step asks for nothing later on.

## What the runner must enforce

There is no login here. `--by`, `--agent` and `--today` are taken as given, and the files can be edited by anyone who can write them. The program that runs the track must:

- know who is the owner and who is an agent, and let only the owner confirm, waive, approve and settle;
- supply today's date;
- keep receipts where agents cannot change them;
- hold caps, daily limits and end dates in the tools that send and spend, and report every effect;
- where it sends by itself, look at the open questions before every message to somebody new.
