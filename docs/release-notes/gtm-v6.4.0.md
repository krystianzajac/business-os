# Universal GTM playbook v6.4.0

The growth track is a small script that asks you plain questions, checks the answers and keeps your list of who to contact next. With this version your agent checks your landing page before you pay for visitors, and asks you less. It builds on 6.3.0.

## What is new
- **A landing page check** in 10 to 15 minutes before you pay for visitors: a list of fixes, the costliest first.
- **Say yes in your own words** to the profile, journey map, landing page, search ads, email or content skill, and get one question with everything still missing, each with a proposed answer.
- **A personal referral link** for every paying customer, without losing where they first came from.
- **Somebody asks to be forgotten** and you can still mark their money as received. The words on their lines, and on messages to them, are now cleared too; numbers, dates and choices stay.
- **Left over from 6.2.0:** what still waited about a forgotten person is cleared when the file is opened.
- **Money paid is what counts:** unpaid orders are shown apart.
- **Two agents propose something different for the same place:** you see both and choose, and the other one is not treated as your no.
- A new person never gets the number, messages or deal of somebody removed earlier. A second audience keeps its own numbers.
- A forgotten person's line no longer holds a step or a run.
- A yes for a step names the waiting lines it kept.
- A value you put back is no longer held against a line.
- Copy says each fact once, with refunds and terms away from the main button.
- Prompts for generated pictures and video are compared with your reference pictures.
- Answers to you start with what you asked, and time limits are told at once.

**What you have to do:** nothing. An answers file of 6.3.0 opens as it is. Keep a copy of it before you first run this version.

## What changed in scripts and example files
Scripts and example files that changed: 8, listed below, each with its SHA-256; the receipts of the examples are in the package manifest.

| File | SHA-256 |
|---|---|
| `TRACK/records.py` | `45b9e6f20c24893e1391ab475e282bb78079d66d35a2c5ca55b5b90edc60895e` |
| `TRACK/rules.py` | `44215b94580bd133ac90c92d7513a3f5b421270118997ae9691186e4b2e4a469` |
| `TRACK/runs.py` | `c15a043e6dfb75ebd349ce6e50e0666157bf426bc29d69d0047163164d321a0c` |
| `TRACK/skills/sales.json` | `920c2081880393df7eaff1b0300aeed8bbf0b00a71e4629b092140e08eba9fdf` |
| `TRACK/track.py` | `0ba999d45cf36b6686ab64d327d34a586621b7c20b3dcdb51babf2ce4a3f7333` |
| `TRACK/vectors/hashes.json` | `202c9a154127fd16fecb964d735690dc5253b8994547693f7521c30c9b1f0844` |
| `TRACK/vectors/records.json` | `3c5081f203e8792e0e19741db46070b2d119b608fd06a3383f3174a251dc6270` |
| `TRACK/vectors/states.json` | `9f685420bbb3504f692046310b4ff0dea71a016c80871e772fff5f10433af3cd` |

## How to go back
Go back to 6.3.0: download `Universal-GTM-Playbook-v6.3.0.zip` from https://github.com/krystianzajac/business-os/releases/tag/gtm-v6.3.0, check it against SHA-256 `69a14f549253341cb272f245edea44939bb99d5799ac9f8905bb6a59dfea162a`, and replace the folder. 6.3.0 may not read an answers file this version has written: use the copy you kept. Keep your own records and any pages you started, with their history; never remove them.
