# The growth track

Time kills deals!

Seven steps: buyer, journey, offer, price, strategy, tactics, scoreboard. `track.json` holds their questions and rules, `schemas/` the shapes, `track.py` decides. Python 3.9 or later on macOS or Linux, nothing to install, in a copy of the whole repository: it reads the skills from `recipes/`. `vectors/` shows what each rule, state and hash comes to, so another implementation can show it agrees. This is format 3; files of an earlier format are not read.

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
cp "$TRACK/examples/path-a/receipts/20270102T011831Z-be93b677.output.json" output.json
python3 -I "$TRACK/track.py" finish RUN output.json answers.json
python3 -I "$TRACK/track.py" confirm buyer answers.json --by "Sam Okafor"
python3 -I "$TRACK/track.py" verify RUN answers.json
python3 -I "$TRACK/track.py" event refusal answers.json
```

`RUN` is the id that `start` prints. `owner.json` holds the owner's own answers; money is in the smallest unit. The sheet names `copywriting`, the skill of the one step that needs a sheet, tactics. A step marked `needs_sheet: false` sends, publishes and spends nothing: it starts without the sheet, and any such effect fails its run. The other steps need an approved sheet. `start` prints the run id and everything the agent gets; `pack` prints the same without opening a run. The agent hands back answers, each with evidence or a dated guess, and what it sent, published or spent, each with its record. A send or follow-up says how many it reached, 1 or more, and they count together towards the daily maximum; a spend says its amount and currency.

The pack says from the sheet what this run may do; everything else is draft only. At finish both the limits frozen at the start and the sheet then in force hold, and the receipt lists under `withdrawn` what the owner took back during the run. The same record of money reported twice is not proof, so each part payment has its own reference.

An effect that is unclear fails its run; until the owner settles it, and likewise a run that could act and was left open since an earlier day, no later run that reports an effect is proven, and `status` names those runs beside today's runs in progress. The owner states what really happened as a list of effects in `effects.json`, empty if nothing was sent or spent, and from then on that list is what counts (a run known to be dead can be settled the same day):

```
python3 -I "$TRACK/track.py" settle RUN effects.json answers.json --by "Sam Okafor"
```

Whoever runs the track closes a run that is over without a result with `end RUN answers.json --reason "time was up"`, and one that could act then waits for the owner at once.

Also: `check STEP`, `audience ID` for another kind of buyer, `waive RULE --reason` for the owner, `skill STEP`, `version`, and `--json` on any command. `examples/path-a` and `examples/path-c` are invented businesses taken through all seven steps; `examples/broken` holds files that are refused.

Deals live in each audience's `records`, shaped by `schemas/record.schema.json`. The track's stages say which amounts count. A friendly yes never does. `status` lists who to contact next, and with `--json` every open record, longest wait first, and the money at each stage.

A waiver lasts while what its rule reads stays the same, the list of records included. A least or a most held against money is written as money, with its currency; another currency never meets it.

The track's events say which come from the clock: `every` (`day` or `week`) or `days_before_sheet_ends`. The program that runs the track fires them with `event`.

A track names its own steps, audience, paths, stages and events. Another one goes in `tracks/NAME.json` and starts with `init --track ID`.

## What a receipt proves

Which track, skill, files and answers were handed over, to which agent and model, what came back, which checks passed, failed, did not run or were waived by the owner, and what was reported as sent or spent. `verify` says what has changed since.

It cannot prove that a model read or obeyed a text. That is why the output is checked.

## What the runner must enforce

There is no login here. `--by`, `--agent` and `--today` are taken as given, and the files can be edited by anyone who can write them. The program that runs the track must:

- know who is the owner and who is an agent, and let only the owner confirm, waive, approve and settle;
- supply today's date;
- keep receipts where agents cannot change them;
- hold caps, daily limits and end dates in the tools that send and spend, and report every effect.
