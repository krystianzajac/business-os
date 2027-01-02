# Universal GTM playbook v6.4.0

The growth track is a small script that asks you plain questions, checks the answers and keeps your list of who to contact next. With this version your agent checks your landing page before you pay for visitors, and asks you less. It builds on 6.3.0.

## What is new
- **A landing page check** in 10 to 15 minutes before you pay for visitors: a list of fixes, the costliest first.
- **Say yes in your own words** to the profile, journey map, landing page, search ads, email or content skill, and get one question with everything still missing, each with a proposed answer.
- **A personal referral link** for every paying customer, without losing where they first came from.
- **Somebody asks to be forgotten** and you can still mark their money as received. The words on their lines, and on messages to them, are now cleared too; numbers, dates and choices stay.
- **Left over from an earlier version:** what is still written or waiting about a forgotten person is cleared when the file is opened.
- **While an agent works, what you change stays:** its run writes only what it changed itself, and only where you have not. If you forget a person meanwhile, it writes no answers and you start the step again.
- **Money paid is what counts:** unpaid orders are shown apart.
- **Two agents propose something different for the same place:** you see both and choose, and the other one is not treated as your no.
- A new person never gets the number, messages or deal of somebody removed earlier. A second audience keeps its own numbers.
- A forgotten person's line no longer holds a step or a run.
- A yes for a step names the waiting lines it kept.
- A value you put back is no longer held against a line.
- Prompts for generated pictures and video are compared with your reference pictures.

**What you have to do:** nothing. An answers file of 6.3.0 opens as it is. Keep a copy of it before you first run this version.

## What changed in scripts and example files
Scripts and example files that changed: 9, listed below, each with its SHA-256; the receipts of the examples are in the package manifest.

| File | SHA-256 |
|---|---|
| `TRACK/records.py` | `fbd3cdf24f80aaf253aec8c01d7414ce2dd0264889d53f48ea92025313c44ceb` |
| `TRACK/rules.py` | `44215b94580bd133ac90c92d7513a3f5b421270118997ae9691186e4b2e4a469` |
| `TRACK/runs.py` | `f5ee3e3028c1e849bff899eb38e7ad302d1bfee2fce3ee61e36b6596f9918d4a` |
| `TRACK/schemas/receipt.schema.json` | `e3367cc376068ecfd25ee91c539bcdb4dfddab126f2b11f18dc161c23bdeaafe` |
| `TRACK/skills/sales.json` | `920c2081880393df7eaff1b0300aeed8bbf0b00a71e4629b092140e08eba9fdf` |
| `TRACK/track.py` | `02d3ab5281d11edb85d7bccbdaf001a100c69e92032444ff414c4eaa33ab1e0b` |
| `TRACK/vectors/hashes.json` | `4e31a40d9f1e743c185b8db8d90a0bb78cd02b0b907b90467ceb1651bc04851b` |
| `TRACK/vectors/records.json` | `5a27678f2cf1015ecf2b173f96f7bda419cc8b3ac7c423b5269fe9e9b09cef5e` |
| `TRACK/vectors/states.json` | `c5965df43bd3819d06224c31a65f902fad780cce0086db1f4bd35dcc2f0a1242` |

## How to go back
Go back to 6.3.0: download `Universal-GTM-Playbook-v6.3.0.zip` from https://github.com/krystianzajac/business-os/releases/tag/gtm-v6.3.0, check it against SHA-256 `69a14f549253341cb272f245edea44939bb99d5799ac9f8905bb6a59dfea162a`, and replace the folder. 6.3.0 may not read an answers file this version has written: use the copy you kept. Keep your own records and any pages you started, with their history; never remove them.
