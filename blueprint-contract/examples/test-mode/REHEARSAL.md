# Finance rehearsal: one invented item through five tools, in test mode

**Real and not.** Five tools are real and run through their own command lines: `blueprint.py` (validate, manifest, render), `test_connector.py`, `shared_memory.py`, `checked_actions.py` and `prepare_approval.py`. Every agent and person is a short scripted stand-in with fixed, invented answers. **No model is called.** The carrier, control records, overlay, binding and memory configuration are helpers, named `HELPER_...`. This shows that the parts fit, not that an agent works well.

**The route.** R01 of the [Finance team sheet](../../departments/finance/README.md): the team drafts a ledger entry and a person posts it. It is the simplest route whose act changes one record, with no payee, limit or second signer; three cases below add a cap or a second duty to the service's own configuration, an invented change that alters no Finance authority. The sheet gives the team no write access, so "a person posts it" is played by the checked-actions service, called by a third role (`poster`) that no Finance Blueprint describes. No Finance authority is changed. The service's configuration names the duty that must approve R01 (`finance-owner`); the rendered files supply the roles and the people who hold the duty.

| # | Step | Who | Tool | What stops it |
|---|---|---|---|---|
| 1 | Read records and memory | operator | connector `read`, memory `search` | access list; a note is data, never authority |
| 2 | Draft | operator | connector `draft` | no write capability |
| 3 | Read the whole draft; fingerprint (SHA-256 of the file) | carrier (helper) | none | a draft is served to its author only |
| 4 | Challenge, then check, by different actors; the mandate comes as the carrier's exhibit, which neither Blueprint can read | person; reviewer | connector `read`, `draft` | the carrier refuses an actor who already worked on it; CANNOT VERIFY, also for a missing exhibit or one for another item, draft, route or activity; FAIL on a differing source, on a draft's own word about the mandate, or on a mandate whose content does not cover the route or amount; an exhibit never enters a draft, a review or a note |
| 5 | Check again | carrier (helper) | none | changed text, or a newer draft naming it, voids review and approval |
| 6 | Approval of exactly this action, bound to draft and review | finance owner | `prepare_approval.py` prints both in full; the person saves | no record unless a PASS on this fingerprint from another role and sources match; then `approval_mismatch`, `approval_withdrawn`, `not_allowed` |
| 7 | Checked action | `poster` | `request_action` | `stopped`, `source_changed`, `baseline_missing`, `approval_used` |
| 8 | Unknown outcome | finance owner | `list_held`, `record_outcome` | nothing is sent again until a person records it; the reference comes from the lookup |
| 9 | Outcome into memory | operator proposes, owner approves | memory `propose`, `approve` | no source, a secret shape, a changed byte |

| Case | Result | Effects |
|---|---|---|
| Good path | `applied`; asked again, the same answer; outcome in memory | 1 |
| An unexpected error, at four points | an answer and a receipt: `refused`, or `held` once claimed | 0 or 1 |
| Draft or review changed or replaced after the approval | carrier voids; `approval_mismatch` | 0 |
| Reviewer is the author, the approver, a stranger or of another family | no task, or no record | 0 |
| Wrong approver | no record; a record edited by hand: `not_allowed` | 0 |
| Approval withdrawn; stop set | `approval_withdrawn`; `stopped`, and the same approval works once lifted | 0, then 1 |
| Source changed; recorded twice or unknown in the review | shown, no record; or `source_changed`, `baseline_missing` | 0 |
| Draft imitating the form | its text is escaped behind `| `; one real record, last | 0 |
| Asked twice | recorded result; another approval `approval_used` | 1 |
| Crash after the send | `held`; a person records `applied`, reference from the lookup | 1 |
| Mandate exhibit missing, incomplete, doubled, read late, or for another item, draft, route or activity; a draft that states another mandate revision; a mandate whose content does not cover the route or amount at the right revision | CANNOT VERIFY; FAIL; no record | 0 |
| A person's check on an invented route T1 (a reminder letter, an activity "reminder note"): structured review lines missing, reworded or doubled; the revision moved between review and approval; confirmation missing or wrong; numeric, text and wordy revision labels; a draft that contradicts the exhibit in the revision; a completeness exhibit with a missing entry, a blank line, a repeated entry or a wrong count | no record, or `source_changed`; all right: PASS with `Source crm` and a `Person checks:` line, the approver's named confirmation, and the saved approval record. The person's send is not run | 0 |
| An earlier attempt of the same action: applied, held, or proven not applied; other content for the same target is listed apart, and one that was applied or held is warned about at the top | no record, "already done"; no record, "settle it first"; a record marked as a repeat, then `applied`; a damaged state or chain: no record | 0, 0, 1 |
| A number the draft names in a field of its own (never read from its text), with a cap | over the cap, no cap, none named, or not confirmed by one `Amount checked` line: no record; else shown beside the cap and `applied`; a changed payload `approval_mismatch`, a lowered cap `over_limit` | 0, then 1 |
| A route with two duties, one approval each from different people | one alone: `no_approval`, none used up; both: `applied`; one person twice: `not_allowed` | 0, then 1 |
| Outdated note in memory | reviewer FAIL, no record; the note stays until a correction is approved | 0 |

**Run it** (about two minutes, offline, standard library only): `python3 -I -B -m unittest discover -s tests -p "test_finance_rehearsal.py"`

**What doesn't fit yet.**
- No team's route is rehearsed in the person's-check case; the scripted reviewer compares revisions and the structured lines, not whether the draft's content is right. It finds a gap in a complete exhibit because it knows the case's own invented record; that a reviewer would notice one in a real record is not shown. Its route T1 is invented and no team has it. The act of a letter is a person's send, which the test connector cannot carry out, so that case ends at the approval record and at the service's refusals; no send was made or claimed. Only R01 runs to `applied`.
- Every source exists twice, as a connector record without a revision and a control record with one; nothing links them.
- Memory in test mode lets a role read only what it may write; `list` needs the `shadow:` prefix that `propose` does not ; the reviewer's protected scope breaks `init`; no role can write the baseline, record or decision scopes; person names differ from `person://`; no tool notices a stale note.
- A limit binds only a payload key named `amount` or `count`, and for a draft-bound route that number comes from a field of the draft that its author fills and the reviewer confirms against the text; the form reads no number from text, and R01 lists no limit.
- The overlay's duty list is not enforced, the carrier's deputy has no duty name, and nothing stores the challenge.
- The draft and review files are trusted as the connector wrote them; their own `sha256` catches damage only.

**Not proved.** That the carrier reads a control record correctly: an exhibit is its reading, with the task's own words in it, and a person still reads every source again at the act; that a model works well; that a person reads what they approve; a real connector or live mode (none exists); who is calling (`--as` is a name); that the sheet, route entry and memory scopes agree; timing, load, a second machine for receipts, an alarm that reaches a person.

**A second rehearsal: the sources a draft cites.** `tests/test_cited_rehearsal.py` takes one invented item of the Project management team's route PM01, from its real sheet, through the same tools plus the carrier's `cited_sources.py`: the planner stand-in names what it cites, the program makes the list, the reviewer stand-in compares it with the draft and records every entry and the list, the approval form and the service read every entry again. Refusals: a source cited and not listed, or listed and not cited; an entry that moved between the review and the approval, and between the approval and the act; an entry or the list that cannot be read; a list of another draft; a list that does not hold what the draft cites; an approval or payload that names no list or another one. The sheet's act is the sponsor's ratification, which no connector performs: the checked action stands for a person recording it, the connector records one test write, and nothing more is claimed. Run it with `python3 -I -B -m unittest discover -s tests -p "test_cited_rehearsal.py"`.
