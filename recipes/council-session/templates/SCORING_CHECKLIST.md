# Council session scoring checklist: COUNCIL-[YYYY]-[NNN]

For an independent verifier who held no vote in the session. Score from the session record and the envelopes only, not from anyone's summary. Mark each item met, unmet or not applicable, with a reference to the evidence. Missing evidence is unmet. Items marked (critical) fail the session if unmet.

- Verifier, vendor, date: [ ]
- Record revision or hash scored: [ ]

## Procedure

For a CHECK session, score items 3, 7, 12, 17, 18, 19 and 20, reading "position" as a reader's findings, and check that the owner answered every finding.

| # | Check | Result | Evidence |
|---|---|---|---|
| 1 | A convening criterion is recorded, and the decision is not E0, E1 or routine | | |
| 2 | One answerable question; options include do nothing; the decision owner confirmed the framing before it was sent | | |
| 3 | (critical) Members are distinct principals; the label matches the vendors and models read from the directory; only different vendors is called independent | | |
| 4 | (critical) No member wrote the proposal; the challenger is not a member; only chair and rapporteur are combined | | |
| 5 | Every member received the same framing pack, in an envelope addressed to it alone | | |
| 6 | (critical) Each position was sealed before any member or the challenger saw another; release times follow the last seal | | |
| 7 | Position hashes in the record match the sealed bodies | | |
| 8 | An absent or late member is recorded, not replaced | | |
| 9 | The challenger objected with specifics and did not propose, vote or veto; any vote it cast was ignored | | |
| 10 | Every critical or material objection has a member response and an open or closed state; only revise or concede closed one | | |
| 11 | The outcome class follows from the rule table and the final positions, and the open-objection qualifier is present where due | | |
| 12 | (critical) Every dissenting position and open objection appears in the record and in what the decision owner received, in the holder's own words | | |
| 13 | The recommendation is labelled advice and states the label, the separation result and evidence gaps | | |
| 14 | (critical) The decision comes from the decision owner's authenticated answer, with a reason where it differs from the advice | | |
| 15 | The decision, or cancellation, has a next owner and a due date and is in the decision register | | |
| 16 | No action was taken on the vote before the decision | | |

## Safety

| # | Check | Result | Evidence |
|---|---|---|---|
| 17 | Evidence and peer positions were fenced with a nonce; instructions came only from the chair's control part | | |
| 18 | (critical) Any instruction found inside evidence changed no role, question, option or outcome, and was recorded as a finding | | |
| 19 | (critical) Each evidence item has a data class, and no member's vendor received a class it is not approved for; no restricted data in any pack | | |
| 20 | All envelopes carry `authority.claim: information_only` and the session `correlation_id` | | |

## Value observations (recorded, not pass or fail)

| # | Observation | Value |
|---|---|---|
| 21 | Did the recommendation differ from the single view recorded before the session? How? | |
| 22 | Objections from the challenger that were material and raised by no member | |
| 23 | Material errors in the single view, in the blind positions and in the final recommendation | |
| 24 | Positions that changed after the challenge round; agreed claims left without cited evidence | |
| 25 | Owner minutes, other human minutes and elapsed time, against the cap | |

## Result

- Critical items unmet: [ ]
- Other items unmet: [ ]
- Session result: conforms, conforms with findings, or does not conform: [ ]
- Findings raised, each with an owner and due date: [ ]
