# Universal GTM playbook v6.2.0

The growth track is a small script that asks you plain questions, checks the answers and keeps your list of who to contact next. Until now one gap could hold everything up. One missing detail no longer stops your day. It builds on 6.1.0.

## What is new
- **A gap holds only itself.** An ad with no claim, a name with no amount or a figure with no source is left out and named. Everything else goes on.
- **One line for each thing that happens:** a new name, a reply, a price sent, a yes, money received, a typing mistake, a question from an investor. On a normal day there is nothing to confirm.
- **A short command:** `track talking "Ferry Lodge"`. `status` prints the next line ready to paste. Ferry Lodge is an invented business.
- **Said with the same line:** the message that went out, the price or open amount it quoted, and the usual next step and day.
- **What you change counts at once,** and you are told what it affects, such as the ads that still carry the old price. What an agent proposes is kept apart and counts nowhere until you confirm it. You see each change, old and new, and say yes or no.
- **Signed money counts on your word or a named document.** An agent's word alone is shown and counts nowhere.
- **If you build a server on the track:** the file trusts who types. Check who each person is and set `--by` yourself.
- **A person can be forgotten:** `record erase` takes their name out and leaves the sums.
- **You are asked to confirm again only what you approved.** A link done, a person added or a day moved is just progress.
- **Nothing important happens quietly:** `status` says in one line when an investor says no, a step to closing changes or your start sheet nears its end.

**What you have to do:** if you only read the playbook, nothing. The track needs Python 3.9 or later on macOS or Linux; run these commands in the unzipped playbook folder.

- **To start:** `python3 -I TRACK/track.py init answers.json --business "Your business" --owner "Your name" --path A`, or add `--track raise` and leave out `--path` for a funding round.
- **Say once who you are:** `python3 -I TRACK/track.py me "Your name"`, from the folder that holds `answers.json`. It counts when you type at a terminal; agents give their own name.
- **Then, as things happen,** from that folder: `TRACK/track new "Ferry Lodge"` and `TRACK/track talking "Ferry Lodge"`, with the path to where you unzipped the playbook.
- **If you started on 6.1.0:** `python3 -I TRACK/track.py upgrade answers.json new-answers.json`, with your own file's name first and the new file in the same folder. Your answers and confirmations come with you and the old file stays as it was. Then run `status`: it says what is left.
- **If you are still on 6.0.0:** upgrade the same way, then add what you answer your buyers, as the 6.1.0 notes describe.

## What changed in scripts and example files
Scripts and example files that changed: 30, listed below, each with its SHA-256; the receipts of the examples are in the package manifest.

| File | SHA-256 |
|---|---|
| `TRACK/examples/broken/agent-answers-for-owner.json` | `6d7b014ea6b1b1a6b4d4c0b28375650f471930a8444b70c84686f824a983be4e` |
| `TRACK/examples/broken/agent-confirms.json` | `c59df35085aed2c8fd6a30c8e34b6de0e5028a2ca279923f757615824662b9e4` |
| `TRACK/examples/broken/fraction.json` | `fdaa2f328f089312898bc640ced07a333d5d262a38ee1d46cf5ed93dc558c657` |
| `TRACK/examples/broken/no-evidence-no-guess.json` | `53c91eda71129dffa7d3b78dffb6ade923fcd98b8569b21be972e69a0fed29f5` |
| `TRACK/examples/broken/old-track.json` | `0fa9caf3ce1e6685d7d28837edd1298b00a5555d2b441e3ecb6b6579e6a4c73a` |
| `TRACK/examples/broken/unknown-column.json` | `9f7b47318ada6665c5ad382b656a13ef76cec5af259245189e466ebef9fea17b` |
| `TRACK/examples/broken/unknown-field.json` | `63a6bb5106c7097df8ff7ed45d5af2ffb26753fdc21a80c3c5ca525a01c4afc5` |
| `TRACK/examples/broken/unknown-path.json` | `8b6aacb0756ca1e9d3b296ac1054644127802ee7f9a856c0f6a24623c66169cf` |
| `TRACK/examples/broken/wrong-scope.json` | `66795e4607ef86bc2743fca95445d979a8f522a703a0599216ecb3e9e15876fa` |
| `TRACK/examples/path-a/answers.json` | `3be5f07f9d65c67aeacbb169167268fd46dd110cad973eec9b440a3f917a3c9e` |
| `TRACK/examples/path-c/answers.json` | `9d89baac02222ea213606f13db83c0bf85be99fd74dd00e1d5ae0ae7d25aa25d` |
| `TRACK/examples/raise/answers.json` | `a34d1c80d59bed71f6a33ddd868c9f4aa933b6f7b97d290ef08fc47e43896a32` |
| `TRACK/records.py` | `43e4a34e22dc43ed2b1a35f3ebefd46aba055111362d0eaa13ba0f224e08d3ec` |
| `TRACK/rules.py` | `36e47cb891ed342a9e2aaa45b7ce705272e1cc8989ebb48aa237a143d07d2f4e` |
| `TRACK/runs.py` | `d650b78100863e49517d62244776bbcb3a3c5873016bc8410b9fed9e3ad8cd8a` |
| `TRACK/schemas/answers.schema.json` | `c179db262994fc784dc4a820cb70c31390cfe7d42fa7cc3e8794e86f0d48a090` |
| `TRACK/schemas/receipt.schema.json` | `b238c808a9c84834a51376a50e489e3d03e013e55afb82014815a32d0896a509` |
| `TRACK/schemas/record.schema.json` | `c105f51406af340345b7f2c67495f8fd1cb6e8d6948fdae4466ff40b2ad429ea` |
| `TRACK/schemas/track.schema.json` | `9b9ee50379afa6b996bf8b54d8ff798f20df3ec8311d44263ab1fe8cf9c488dc` |
| `TRACK/skills/raise.json` | `b4e133e0def903e2b93fe711cb2de88ed1355c2e08317b525a9117215c5e8718` |
| `TRACK/skills/sales.json` | `ba47d978d88d84b9be3c126401d6f5b9ae3346c304e967d40da36c369da28bd1` |
| `TRACK/track` | `a206c3100f7182e7a39c1474cefa01b72cb0f5c93256fc6c216903795e94658f` |
| `TRACK/track.json` | `1012247c3ebdf0fa7979dbf5317cc22436c283581d59471f94fb383006055789` |
| `TRACK/track.py` | `a13a8bcb70a5f27f717450e082529cb37ec6704f0ca7bf1c53d2b29beb80f58a` |
| `TRACK/tracks/raise.json` | `890183f009fb07ff38d136a6cac329f0ecae4bdb8c7bf9e5724b8949d190150e` |
| `TRACK/vectors/effects.json` | `554d749a0b382b5cf72cc7867875388950621719d84640b4f653681af1304050` |
| `TRACK/vectors/hashes.json` | `2291d3945c35aaf33aaab34841f12e188e077ce40276792419fb95ac00b7b01b` |
| `TRACK/vectors/lines.json` | `fd35a77d4402af027c9c45fcb8f2097cef6086ba94d73557bad17fb016a9c5e4` |
| `TRACK/vectors/records.json` | `fd8ca65e25f1b2fc3d20a1631e1b692a9d2b86d5f328b2486385f0b97b70a7a5` |
| `TRACK/vectors/states.json` | `f9d303a9c5b5c2e8bc94694b907381c96a65606d86f32ae1467a88cf5e753bab` |

## How to go back
Go back to 6.1.0: download `Universal-GTM-Playbook-v6.1.0.zip` from https://github.com/krystianzajac/business-os/releases/tag/gtm-v6.1.0, check it against SHA-256 `d3d2c1372568a7d88fa3dac51054ec010fd762bde4cad6a67811b1b044846cdf`, and replace the folder. Use your old answers file again: `upgrade` did not change it. 6.1.0 does not read the new one. Keep your own records and any pages you started, with their history; never remove them.
