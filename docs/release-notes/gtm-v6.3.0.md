# Universal GTM playbook v6.3.0

The growth track is a small script that asks you plain questions, checks the answers and keeps your list of who to contact next. This version makes your yes last, and asks only where something really changed. It builds on 6.2.0.

## What is new
- **Fixed:** in 6.2.0, after a second change, a step could count as confirmed again although nobody had looked at it.
- **Your yes lasts:** `confirm QUESTION#ROW` keeps a waiting line as it stands, and confirming the step does the same. It asks again only when the same value changes again; a line 6.2.0 left waiting may ask once more often than needed. A yes to a change of one cell does not release a line that still carries an old value.
- **One change, every audience:** a business-wide answer changed from one audience holds only the lines that carry the old value.
- **One truth per line:** a line somebody writes in is no longer shown as confirmed. The kind of person you approved stays approved.
- **Caps and left-out lines:** when channel caps are over your total only with a line that is left out, you are told.
- **Also fixed:** a rule this version does not know holds its step; a new order of rows no longer ends a waiver; a changed value no longer keeps the evidence of the old one.
- **A file from a newer version** says what to do.

**What you have to do:** run `status` and look at the steps you count as confirmed; if you changed an earlier answer twice under 6.2.0, confirm those steps again. An answers file of 6.2.0 opens as it is. Once this version has written to it, 6.2.0 may no longer read it.

Coming from 6.1.0 or 6.0.0, run `track.py upgrade OLD-FILE NEW-FILE` first. `upgrade` puts decisions you neither gave nor confirmed up for your yes or no.

## What changed in scripts and example files
Scripts and example files that changed: 8, listed below, each with its SHA-256; the receipts of the examples are in the package manifest.

| File | SHA-256 |
|---|---|
| `TRACK/records.py` | `4a8f122b2ec168104a3bd44b49bcbc6be680515db39415cdf397651cbe67d8df` |
| `TRACK/rules.py` | `a7760848910e02b340e50590e1a81c24eb9aa292f1214ef8c70a9759e4c67b54` |
| `TRACK/runs.py` | `94e919f0c704a5b465b13838264e8bd1845d2fe514a4747eb0a3253c009fb2b2` |
| `TRACK/schemas/answers.schema.json` | `ed97c3677bfdefb966b6b8faad449ca189a34813ea5bd61069609f8d4e051939` |
| `TRACK/track.py` | `644632a28ae0dd09adeb8a4d1281bae5b24ebb4572381bd8b6882ef9465c09c1` |
| `TRACK/vectors/hashes.json` | `4d6f1f2a2179c9576f5b1a971a91148719e29bca972ebf6f67c58e41be7c5879` |
| `TRACK/vectors/records.json` | `a6e78039dcd7f7130e94904c0d0c6b4525a8db2c71e1fae19c324391b335a07a` |
| `TRACK/vectors/states.json` | `c520b588177562523ecaac26d9251612236e89d9f2897b6a61392c42ef651969` |

## How to go back
Go back to 6.2.0: download `Universal-GTM-Playbook-v6.2.0.zip` from https://github.com/krystianzajac/business-os/releases/tag/gtm-v6.2.0, check it against SHA-256 `f3290a448767c901fc631ff9968340bf7a629caf52f5548db7d8845fde883667`, and replace the folder. 6.2.0 may not read an answers file this version has written: keep a copy of yours before you first run this version, and use that copy. Keep your own records and any pages you started, with their history; never remove them.
