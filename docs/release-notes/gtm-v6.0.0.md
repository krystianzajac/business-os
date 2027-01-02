# Universal GTM playbook v6.0.0

One page, one approval, first offers the same day. It builds on 5.0.0.

## What is new
- **First customers,** the front door: paths for a business that sells through its owner, a new offer to businesses, and consumers. Each step has hours, who does it, the number watched and when to stop or change.
- **Who buys and how they buy, on the first day:** a one-page customer profile and journey map, usable with no customers, changed each week. The journey starts where the buyer first hears of you.
- **The start sheet,** one approval for offer, price, claims, contacts, money, capacity and what the agent may do. Agents send, publish, follow up and run capped ads inside it.
- **The weekly scoreboard:** offers seen, conversations or checkouts, paid orders, money received, money spent.
- **The growth track,** in `TRACK/`: seven steps with their questions and rules, a checker that decides what is done, and a receipt for each agent run.
- **Less in the way:** drafting needs no approval, a first price needs no Finance model, and the map from 3.0.0 is removed.

**What you have to do:** nothing, if your team is live. To use the front door, fill the start sheet. An approved sheet lets agents act without the earlier shadow promotion; the tools must hold the limits it names.

## What changed in scripts and example files
`TRACK/` is new and needs Python 3.9 or later on macOS or Linux. Every other change is text. Scripts and example files that changed: 24, listed below, each with its SHA-256; the receipts of the two examples are in the package manifest.

| File | SHA-256 |
|---|---|
| `TRACK/examples/broken/agent-answers-for-owner.json` | `86a1b5de41a9265e13e9b0d04f3b7595b9cb18c47f67b2dccd152d73ad4b07d4` |
| `TRACK/examples/broken/agent-confirms.json` | `f3410de82cdf4f7f529d1fc004e566ca900b7b4c2c5b0f7076a66a9c6d8e6411` |
| `TRACK/examples/broken/expected.json` | `acd4d25f5f352d699908dbf42ff6fda7fc1dfe6dcd54912c876afa89492ca786` |
| `TRACK/examples/broken/fraction.json` | `c5bc2a6b7dcb8896328858cdb2b7cf2db737d92fbc96d884740886b4b86e3c28` |
| `TRACK/examples/broken/no-evidence-no-guess.json` | `33ed3d51a62449926b8ac944927a823945e4b16774a6fcac233056e8519d6a2d` |
| `TRACK/examples/broken/old-track.json` | `f4009830571368dbb17d7e5e84c68c735a32b59303c6042705d71dd617082404` |
| `TRACK/examples/broken/unknown-column.json` | `2f771ba957bee21af40ac4835cc0f7021adda12059c49a2d58802363039d01d7` |
| `TRACK/examples/broken/unknown-field.json` | `ab23ab1df83e33383b1cd87e85a373d2d43ad71c63af10a161bd8f34a13438bd` |
| `TRACK/examples/broken/unknown-path.json` | `77602688195c27ed00597a707a0397aa41fd57e5a484574f39831e5519e75ae1` |
| `TRACK/examples/broken/wrong-scope.json` | `ad64924c185111bb864c79ad1015b3f5edc8d7e1e4689bd0cba1aa95cf40a543` |
| `TRACK/examples/path-a/answers.json` | `1af2d133e41e016c9ab28030af40a8b9d3e1ef0d8a048493ec5163aaccee4324` |
| `TRACK/examples/path-c/answers.json` | `8cb3ad378adbc5dcd42bab154d5b3cd10dd684ac5f082314f85e994daa42ba5b` |
| `TRACK/rules.py` | `b14d5978c2d11b242ee6ef3e3e9f8121c9c1900bc24df0cf54be3806c6800cb9` |
| `TRACK/runs.py` | `bba62b16a4c9dd1f11f92a4d7926a346d93dfcae1748524514ae2b467f59d5dd` |
| `TRACK/schemas/answers.schema.json` | `ad0ea32934a3c02b61804480849fdc55cce437e8ca35c3bce0ef100955a88630` |
| `TRACK/schemas/receipt.schema.json` | `3c6e4e206c8add2ab66b34590c425b92a1b848cd4c8f854ef935d1dd7d4eec92` |
| `TRACK/schemas/record.schema.json` | `f53e6cff6a48f2c439648e58dac3009fb213cfd020c9a483b0910a456ebc6e18` |
| `TRACK/schemas/track.schema.json` | `89b2430edd4fb9a1d2f6c22c28b47ea1ae438ae858ca4b5891166b300e47625d` |
| `TRACK/track.json` | `0b7293150a3d15ee1d09d97de979d514236ecbe33cb6193e8471097a0eb2c59e` |
| `TRACK/track.py` | `32e1cafa699b410b067cdd8b0d68329fc7f78ad8c85dff7cf76560231dbf645c` |
| `TRACK/vectors/hashes.json` | `76cadb42a914e4e1884ef577e02484705484eec5495ffd509bb493926d9de919` |
| `TRACK/vectors/records.json` | `379dda6ebae0bf0706a8763370a61aeff286a18a4d76eb352cf10514a28a89fd` |
| `TRACK/vectors/rules.json` | `34b766e99557e6d6b530c7a98498dc50015c6103384ac6a798b1f9f8f52d4bb7` |
| `TRACK/vectors/states.json` | `d2b246bc193266469b72916dd7f9006cd5a55b7665f8acbbdc72fd17c8fc700d` |

## How to go back
Go back to 5.0.0: download `Universal-GTM-Playbook-v5.0.0.zip` from https://github.com/krystianzajac/business-os/releases/tag/gtm-v5.0.0, check it against SHA-256 `4d4c2b1a6329cdd0f99ec9ead960c6f6cdb363a3b8063f98c1d1a64c70e0c830`, and replace the folder. Withdraw an approved start sheet first and stop what it runs, since 5.0.0 does not read it. Keep your own records and any pages you started, with their history; never remove them.
