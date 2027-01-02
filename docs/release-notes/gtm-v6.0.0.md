# Universal GTM playbook v6.0.0

One page, one approval, first offers the same day. It builds on 5.0.0.

## What is new
- **Time kills deals!** Answer a buyer within the hour, send the price the same day, and never leave a deal without a next step.
- **Start from the front door:** one path if you sell yourself, one for a new offer to businesses, one for consumers.
- **Say who buys and how they buy** on day one, on two pages, even with no customers yet.
- **Approve once, on one start sheet:** your agents then send, publish, follow up and run capped ads inside it, with the recipes it names. The rest stays a draft.
- **Use six new sales and marketing skills:** buyer profile, journey map, offer page, search ads, sign-up email, content that gets found.
- **Check five numbers a week:** offers seen, conversations or checkouts, paid orders, money in, money spent.
- **Try the growth track (first version):** it needs the whole repository, so download "Source code (zip)" from the `gtm-v6.0.0` release page. Seven steps with checks and receipts, run from the command line; screens are to come.
- **Start sooner:** drafts need no approval, and a first price needs no Finance model.

**What you have to do:** nothing, if your team is live. To use the front door, fill the start sheet. An approved sheet lets agents act without the earlier shadow promotion; the tools must hold the limits it names.

## What changed in scripts and example files
`TRACK/` is new and needs Python 3.9 or later on macOS or Linux. Every other change is text. Scripts and example files that changed: 24, listed below, each with its SHA-256; the receipts of the two examples are in the package manifest.

| File | SHA-256 |
|---|---|
| `TRACK/examples/broken/agent-answers-for-owner.json` | `b29832bab626138e761b12abd5331c9c455fa46e111192fe9a2483e351b00b6e` |
| `TRACK/examples/broken/agent-confirms.json` | `bafe2d4a6c3690f49e8be31b534f53bc8f18c2a8c32abd631890d89453311dc6` |
| `TRACK/examples/broken/expected.json` | `acd4d25f5f352d699908dbf42ff6fda7fc1dfe6dcd54912c876afa89492ca786` |
| `TRACK/examples/broken/fraction.json` | `0c3eec82fd1ba2ecb3500959df87190e056ee4d85c19c736d73a9175cfd53fbe` |
| `TRACK/examples/broken/no-evidence-no-guess.json` | `60b6da17841b6ef08e5136ad7f86da51df746742fb577caa43af71cedb31ee88` |
| `TRACK/examples/broken/old-track.json` | `06ccd30fc3d2e573ed1c66b3d5e9830ed11bff3f90450f5a4f328bc0a69515c1` |
| `TRACK/examples/broken/unknown-column.json` | `7af0f8ebc3cbb30838c59379a58344b158d733702566a59dde6d3327320c3542` |
| `TRACK/examples/broken/unknown-field.json` | `d798967605b78b85cbc476aabb5438993804659e6929c0f2462974c9066df304` |
| `TRACK/examples/broken/unknown-path.json` | `de5fd56337ff1a2eeea04c65579efb7741eae02632b5d062b0fe3cf279148967` |
| `TRACK/examples/broken/wrong-scope.json` | `ab0b4d51eefcaa8261ab427cb34119a215a7626ec46eda1673c7259e38d53026` |
| `TRACK/examples/path-a/answers.json` | `202a40b99713f3ad9e22bb0d40af83ee52eea65b64cfe2155fb900d213625140` |
| `TRACK/examples/path-c/answers.json` | `e524b95bb075e43843b5b7b6a570836a04522abf9a04196ca59c211a6caff595` |
| `TRACK/rules.py` | `a2787c86f6a06ac6b2fa50bdd5b8e9b5d135261c623d1ab550a711f9b680764d` |
| `TRACK/runs.py` | `0b1bd4216ba02bc9e38987d3d140858b0e5c7e1291155296f37f819b863eb4c8` |
| `TRACK/schemas/answers.schema.json` | `3ac975310aa95830b695df45dc2396cee5efa01de456dcde232fddf0a6d7d007` |
| `TRACK/schemas/receipt.schema.json` | `af614335d7b572e5ccce5261d50f0762658476cb1e9628084470febccd74fe68` |
| `TRACK/schemas/record.schema.json` | `f53e6cff6a48f2c439648e58dac3009fb213cfd020c9a483b0910a456ebc6e18` |
| `TRACK/schemas/track.schema.json` | `ecbbb3fc711dcf6a6b73ae39de87624a4d09668c1fd61faf82dc235830441dfb` |
| `TRACK/track.json` | `e2a1ea8908b5a8e13b4299898d8b409ed552701a942c549d554b1924530ab158` |
| `TRACK/track.py` | `e045f56d790ac78aa9bcf29fded8156160a7a84fc261cda90eef6bf03e2895b9` |
| `TRACK/vectors/hashes.json` | `69c3957bf8180d35e6bef0021d6908dfca94712c4fdabcd898e8a831d2a6e46a` |
| `TRACK/vectors/records.json` | `379dda6ebae0bf0706a8763370a61aeff286a18a4d76eb352cf10514a28a89fd` |
| `TRACK/vectors/rules.json` | `319c4df3a1fcde3dd187296d10b545433d9efdfc5af3b80221799d6733ac959e` |
| `TRACK/vectors/states.json` | `6b31ef4266025fcf1673a219bf23c34d5b3581a26191b51ec62a3b76530eb22e` |

## How to go back
Go back to 5.0.0: download `Universal-GTM-Playbook-v5.0.0.zip` from https://github.com/krystianzajac/business-os/releases/tag/gtm-v5.0.0, check it against SHA-256 `4d4c2b1a6329cdd0f99ec9ead960c6f6cdb363a3b8063f98c1d1a64c70e0c830`, and replace the folder. Withdraw an approved start sheet first and stop what it runs, since 5.0.0 does not read it. Keep your own records and any pages you started, with their history; never remove them.
