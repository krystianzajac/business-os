# Universal GTM playbook v6.1.0

The growth track is a small script that asks you plain questions, one step at a time, checks the answers and hands the writing to your agents. 6.0.0 had one, for winning customers. This release adds a second, for closing a funding round. It builds on 6.0.0.

## What is new
- **Raise money step by step:** plain questions on the round, your story and numbers, your investors and the steps to the first closing.
- **Always know who to contact next** and what the round is waiting for. Investors waiting for an answer come first.
- **Never add it up yourself:** signed, received, a yes in words and the open amount come from your records. Only signed or received money counts.
- **Keep going when someone signs for less or says no:** you are told by how much the list is short, and nothing stops.
- **Run both tracks from this ZIP alone,** without the whole repository.
- **Write down what you answer your buyers** at each stage of the journey map.

**What you have to do:** if you only read the playbook, nothing. The track needs Python 3.9 or later on macOS or Linux; run these commands in the unzipped playbook folder.

- **To raise a round:** `python3 -I TRACK/track.py init raise.json --track raise --business "Your business" --owner "Your name"`, then `python3 -I TRACK/track.py status raise.json`.
- **If you started the growth track of 6.0.0:** `python3 -I TRACK/track.py upgrade answers.json new-answers.json`, with your own file's name first and the new file in the same folder. Your answers and confirmations come with you and the old file stays as it was.
  - Proof of money received has no command: in the new file, add `"proof": {"seen_in": "bank", "reference": "statement line", "day": "2027-01-02"}` to each record that `upgrade` names (`seen_in` is `bank`, `payment_provider` or `accounts`).
  - Add `we_say`, what you answer your buyers, to each row of `journey.map`: copy the rows into `journey.json` as `{"journey.map": {"value": [rows]}}` and record them: `python3 -I TRACK/track.py answer journey.json new-answers.json --by "Your name"`. Then confirm each step again, as `status` lists them: `python3 -I TRACK/track.py confirm STEP new-answers.json --by "Your name"`.
- **If an agent of your own reports to the track:** it always says what it sent, published or spent, in the field `effects`, as an empty list if nothing was done. Without it, a run your start sheet allows to send or spend fails and waits for you.

## What changed in scripts and example files
Scripts and example files that changed: 28, listed below, each with its SHA-256; the receipts of the examples are in the package manifest.

| File | SHA-256 |
|---|---|
| `TRACK/examples/broken/agent-answers-for-owner.json` | `95e84ea020c6b68e49fa169a7cb0d4746e7b5a7d3e906ffb542bc285bd8e9615` |
| `TRACK/examples/broken/agent-confirms.json` | `3183cbadc18df012dca92e12df7fe7bb0da58335669b320d63e11902e394e333` |
| `TRACK/examples/broken/fraction.json` | `ddd76cd2ee677f175c51ac881a711ac5493ce2ab04dfddf522d94ebf5c487863` |
| `TRACK/examples/broken/no-evidence-no-guess.json` | `75c1a17bd1e855fd2923c8af1dfa29818bd686704346766a7961852034ca1a1e` |
| `TRACK/examples/broken/old-track.json` | `a089833be92b44139fde767112a8170f2f99d184d956f07d61d5aa33da22ae65` |
| `TRACK/examples/broken/unknown-column.json` | `cdebc96bd64b22045768dfdfc5ba1090cb23fc36776608a6dbd7e5d5ecb408d2` |
| `TRACK/examples/broken/unknown-field.json` | `4fa061f4f235800c4bbd8e9f019254a10cb11d672fc5de4359a3c1b2dbe43445` |
| `TRACK/examples/broken/unknown-path.json` | `a48c09119c9bae823e3ae92b7dd8166061a3417fc7d15e61ebe5b2cde4a264f4` |
| `TRACK/examples/broken/wrong-scope.json` | `dd77485c17143ff5f4382eaa6c6aa9a3304bed447e860e652410ca9ca1ec5f36` |
| `TRACK/examples/path-a/answers.json` | `d08607dc106e1f30caea3ea827649fc3edba550b7ec108870c8a85f0fadf0c54` |
| `TRACK/examples/path-c/answers.json` | `00517127b2d06687bbc4f22efb4ca18037f6b34cf8f349f6752b116599f3f170` |
| `TRACK/examples/raise/answers.json` | `c9f68b537769473f98f45b831af1f73a6d5b78679be0069d4aa162b1ab4cafb3` |
| `TRACK/rules.py` | `08bb66321b13b90254317e9d226b7e603c723f3814222a7fd9cde9a1c5ef3b8a` |
| `TRACK/runs.py` | `2ca86d19727662ff6e88d7cec64aba7517b169b92b6e0e33a618092610912b72` |
| `TRACK/schemas/answers.schema.json` | `7c459c4f3e8068dcc5622fe322a6629eb212eba1e5ae4641aa892d2dbe492933` |
| `TRACK/schemas/receipt.schema.json` | `79e9c474146c75da0f0e4bb4fe633f1cae15c57a7a06924e7a599c17dd74e4ff` |
| `TRACK/schemas/record.schema.json` | `2fc0fd59635c03767a5bfc04b6b926b4eeda6701e4a4300fea9692238d7fc276` |
| `TRACK/schemas/track.schema.json` | `783130d9839b6d167f5ff89d9923ef959d04877b7ac56660e6be3b89747f4f98` |
| `TRACK/skills/raise.json` | `b0defe1249885e90ca085029e3a5c6162f2c4a31b74c21480e79606bc13bcbb6` |
| `TRACK/skills/sales.json` | `f653786c0ef5f99c40cb66c8fa51844b868187b365a66b1655121c04cb40b41e` |
| `TRACK/track.json` | `ce002781ac0d6220f030e5f55ca486dad12acbc6f62da7afcfb37e77495ed049` |
| `TRACK/track.py` | `4772bcf2d40b24abddc05085d22afc52df27857aad85aaaa97c1423d81046f21` |
| `TRACK/tracks/raise.json` | `1549f97193c8983454b58670bcec01159773f94154f70307a5a5685702263b34` |
| `TRACK/vectors/effects.json` | `79475fa938096eebef99b8f6de7ad013209ef9d7cfabf869c56c819886d263bb` |
| `TRACK/vectors/hashes.json` | `53e2891a4eef3fb14bc10f2df61f5321618677d1fd1e48251b6738d38d680399` |
| `TRACK/vectors/round.json` | `96587387b3d6c6eafa4c87bb429bf45c94d1aa3495d3e56438b0d0be6d7cf7f8` |
| `TRACK/vectors/rules.json` | `ca407190604abbe6e7fb27ac20da44e08f0fc65ee72ee1712af6cd50662e4978` |
| `TRACK/vectors/states.json` | `6f336e830ce89f356725848ac412570823ef28bd3ea917ea3ebb37453f05950d` |

## How to go back
Go back to 6.0.0: download `Universal-GTM-Playbook-v6.0.0.zip` from https://github.com/krystianzajac/business-os/releases/tag/gtm-v6.0.0, check it against SHA-256 `80649591e24cae2b44dce1e87a8889bec4a8be37d9259cd8c7432c830b23451d`, and replace the folder. Use your old answers file again: `upgrade` did not change it. 6.0.0 does not read the new one. Keep your own records and any pages you started, with their history; never remove them.
