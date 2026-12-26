# Finance rehearsal: one invented item through the four tools, in test mode

**What is real, and what is not.** The four tools are real and run through their own command lines: `blueprint.py` (validate, manifest, render), `test_connector.py`, `shared_memory.py` and `checked_actions.py`. Every agent and every person is a short scripted stand-in with fixed, invented answers. **No model is called.** The carrier is a helper, because the contract has no program for that step. The test names each such helper `HELPER_...`. This shows that the parts fit together. It does not show that an agent does good work.

**The route.** R01 of the [Finance team sheet](../../departments/finance/README.md): the team drafts a ledger entry and a person posts it. It is the simplest route whose act changes one record in one system, with no payee, no limit and no second signer, and its act sources (`ledger-period`, `mandate`, `approval-record`, `action-state`) are the ones the checked-actions service reads. The sheet gives the team no write access, so "a person posts it" is played by the checked-actions service, called by a third role (`poster`) that no Finance Blueprint describes. No authority of the two Finance Blueprints is changed.

| # | Step | Who | Tool | Written where | What stops it |
|---|---|---|---|---|---|
| 1 | Read records and memory | operator | connector `read`, memory `search` | one audit line per call | access list; a note is data, never authority |
| 2 | Draft | operator | connector `draft` | `records/D-n.json`, with the text's SHA-256 | no write capability |
| 3 | Carrier reads the whole draft, works out the fingerprint | carrier (helper) | none | the task | the connector serves a draft to its author only |
| 4 | Challenge, then check, by two different actors | person; reviewer | connector `read`, `draft` | the task's history; the review `D-n` | the carrier refuses the author and an actor who already worked on the item; the reviewer answers CANNOT VERIFY; FAIL on a source revision that differs |
| 5 | Carrier checks again | carrier (helper) | none | none | changed text, or a newer draft that names it, voids review and approval |
| 6 | Approval of exactly this action | finance owner | none: a file | approval record in the control store | `approval_mismatch`, `approval_expired`, `approval_withdrawn`; the approver is not the preparer |
| 7 | Checked action | `poster` | `request_action` | claim, then one receipt, in a chain; the effect at the connector | `stopped`, `revoked`, `epoch_changed`, `source_changed`, `baseline_missing`, `approval_used` |
| 8 | Unknown outcome | finance owner | `list_held`, `record_outcome` | the outcome and its receipt | nothing is sent again until a person records it |
| 9 | Outcome into memory | operator proposes, finance owner approves | memory `propose`, `approve` | one note, in the test instance's own scope | no source, a secret shape, a changed byte |

| Case | Result | Effects | Chain | Memory afterwards |
|---|---|---|---|---|
| Good path | `applied`; asked again, the same answer | 1 | claim, receipt, one repeat | two seeded notes and the outcome |
| Draft changed after the review | carrier voids; the service: `approval_mismatch` | 0 | 1 receipt | two |
| Reviewer is the author | no task; no review saved; approver is the preparer: `not_allowed` | 0 | 1 receipt | two |
| Approval withdrawn | `approval_withdrawn` | 0 | 1 receipt | two |
| Stop set after the approval | `stopped`; after a person lifts it, the same approval works | 0, then 1 | refusal, claim, receipt | two |
| A source changed | `source_changed`; also `baseline_missing` if the person left one out | 0 | 1 receipt | two |
| Asked for twice | recorded result; another approval: `approval_used` | 1 | 5 lines | two |
| Crash after the send | `held` each time; a person records `applied` | 1 | 7 lines | two, then the outcome |
| Outdated note in memory | reviewer FAIL; a forced approval: `source_changed` | 0 | 1 receipt | the old note stays until a person approves a correction |

**Run it** (about 30 seconds, offline, standard library only):

```sh
python3 -I -B -m unittest discover -s tests -p "test_finance_rehearsal.py"
```

**What it does not prove.** That any model drafts, reviews or refuses well. That a person reads what they approve. That a real connector dedupes and compares revisions, or that a live mode exists (none does). Who is calling: `--as` is a name. That the sheet's route, the service's route entry and the memory scopes agree: the rehearsal writes those by hand. Timing, load, a lost machine, a second machine for receipts, and an alarm that reaches a person.
