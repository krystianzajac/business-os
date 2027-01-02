# Universal GTM playbook v6.1.0

The growth track is a small script that asks you plain questions, one step at a time, checks the answers and hands the writing to your agents. 6.0.0 had one, for winning customers. This release adds a second, for closing a funding round. It builds on 6.0.0.

## What is new
- **Raise money step by step:** plain questions on the round, your story and numbers, your investors and the steps to the first closing.
- **Always know who to contact next** and what the round is waiting for. Investors waiting for an answer come first.
- **One question does not stop the round:** you say whether an answer changes what other investors may be told. Only then do new approaches wait.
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
| `TRACK/examples/broken/agent-answers-for-owner.json` | `fb25c21bdbcbe2d4817d4ab2255d85f27cc872b9715f5993640ee698881d4319` |
| `TRACK/examples/broken/agent-confirms.json` | `5684a4a8f8a8afff35e6441049d47f183d168f902e10070b6ce33985f22f76db` |
| `TRACK/examples/broken/fraction.json` | `fb04e1d042b54244288f3ca7bbb0844d77b1e3075c7069027b95531f75b0d421` |
| `TRACK/examples/broken/no-evidence-no-guess.json` | `7f8ebeaeee41fc9ef3c6f8c49b64b0b2fde26ecee7308257fd811115d244c12e` |
| `TRACK/examples/broken/old-track.json` | `a089833be92b44139fde767112a8170f2f99d184d956f07d61d5aa33da22ae65` |
| `TRACK/examples/broken/unknown-column.json` | `a4b121b56713b28106f3f6c696aae13dd1c2fd9e1c5089808918f32c8e067ccc` |
| `TRACK/examples/broken/unknown-field.json` | `89074dffa521c361072c6eb0a159bee1e1b00dbd672c68b8669fd7d8de1e44cf` |
| `TRACK/examples/broken/unknown-path.json` | `0600e146b94444370345db5aec2a1180d58a2f24fa5e4aa787836bb12b095d67` |
| `TRACK/examples/broken/wrong-scope.json` | `8725583eab3315a2ea4d4009d307f12f0b994e37a52e402c5c4f1a6453ac7920` |
| `TRACK/examples/path-a/answers.json` | `058e104aaf28a5f5ff1a642c9891c1249dab68a68648ab0f29cb7689cf0aa164` |
| `TRACK/examples/path-c/answers.json` | `2006acae70cba9d70e3cf0a799afa567779cae60c2e048711862bf250856fa0d` |
| `TRACK/examples/raise/answers.json` | `1cca84b9b7a8065bd00f9d623094a8a9a9dd18a765bb9bc064aa222fb9461664` |
| `TRACK/rules.py` | `f1ec98c9c6372854535c6d2f44cc540f3f9ca76430c9d93aec191ae1521a7b51` |
| `TRACK/runs.py` | `40c7ed639b752fc9b1f58243f3f4adf65846f54f768e2ad48ed9fb913eb4b550` |
| `TRACK/schemas/answers.schema.json` | `7c459c4f3e8068dcc5622fe322a6629eb212eba1e5ae4641aa892d2dbe492933` |
| `TRACK/schemas/receipt.schema.json` | `79e9c474146c75da0f0e4bb4fe633f1cae15c57a7a06924e7a599c17dd74e4ff` |
| `TRACK/schemas/record.schema.json` | `2fc0fd59635c03767a5bfc04b6b926b4eeda6701e4a4300fea9692238d7fc276` |
| `TRACK/schemas/track.schema.json` | `ef4c0e60616d185d0012076ee2f52199cef19c3a625e27200734c0c922eda711` |
| `TRACK/skills/raise.json` | `f98c6cf837dc233bf968dfc2b46f5e37797341c55452bdde5db5d0f72cac5a7e` |
| `TRACK/skills/sales.json` | `df76cd76cc8cd8272343a14877fc0b57dde51cd296824c4d4c58a44e01770e76` |
| `TRACK/track.json` | `eb96ad2dbe71cb100560f07da350b578f4d599c2b3759876f76761ba742ea528` |
| `TRACK/track.py` | `59e78056721c15d1859412d88661c9a685a5692d6889d3bf4288b8af27550f51` |
| `TRACK/tracks/raise.json` | `4aff1f1bbea3c49befa98bb5f8b4699fd0a372bd592c3b74974e734e3bdc8707` |
| `TRACK/vectors/effects.json` | `283a4512a671e1a4c0e9d9bdc03260079eb94494891ceca1f96f9e03013f724a` |
| `TRACK/vectors/hashes.json` | `85ae1d5136ecf127ddeece3f50095063852acd178534198fd96748ec08b1f1b3` |
| `TRACK/vectors/round.json` | `96587387b3d6c6eafa4c87bb429bf45c94d1aa3495d3e56438b0d0be6d7cf7f8` |
| `TRACK/vectors/rules.json` | `613b6a58b98f3b690cf5f6d58d20d8f0a269c52a20946122746c50b325cceb75` |
| `TRACK/vectors/states.json` | `2f02c927cd1b28f0231a2214ce81c3f7578187c7af64e22b6f8a36da3af09882` |

## How to go back
Go back to 6.0.0: download `Universal-GTM-Playbook-v6.0.0.zip` from https://github.com/krystianzajac/business-os/releases/tag/gtm-v6.0.0, check it against SHA-256 `80649591e24cae2b44dce1e87a8889bec4a8be37d9259cd8c7432c830b23451d`, and replace the folder. Use your old answers file again: `upgrade` did not change it. 6.0.0 does not read the new one. Keep your own records and any pages you started, with their history; never remove them.
