# Flash approval

Executes R3, R4 and R5 in [ROUTES.md](../ROUTES.md). A form grants no authority until the named decider signs it. Its example is for an invented business, Larkspur Greenhouses, a two-person company that makes soil-moisture sensors. Keep filled copies in the business's private workspace. Where a fact is not known, write **Unknown**, say what was checked and give a date to find out.

## Purpose

To let a person decide, once, whether one exact file may be written to named devices in a stated window, with the limits written down and, for an update, the way back already tested and the file's own bench test passed. A recovery test and a bench test need fewer earlier records: a recovery test none, and a bench test the recovery test first.

## Template

Freeze every field before the write. A change after that is a new approval, and the original is kept. Use [policy_model.py](../policy_model.py) to see what a field must look like.

| Field | Entry |
|---|---|
| Purpose | [recovery test, bench test, or update. The first two are narrow writes: one spare board the business can afford to lose, no device in the field. For a recovery test the file is the known-good file and the two records below read none; for a bench test the recovery record is needed and the bench record reads none] |
| File, by SHA-256 digest (64 lower-case hex characters) | [digest] |
| Hardware revision | [revision] |
| Devices (one, or a named small batch of at most five; the first named is the first unit, on our bench) | [identifiers] |
| Devices in the field, ours or a customer's, with IT's confirmation of this digest | [identifiers, who confirmed, date, or none] |
| Customer devices among them, with the customer's consent record for each | [identifier: record, or none] |
| Window | [start, end] |
| Recovery test: the digest of the file it restores, on a board of this revision | [digest, PASS, date and time, verifier; the record that was there before the bench test; none for a recovery test] |
| Bench test of this file on this revision | [PASS, digest, revision, date and time, verifier; the oldest date accepted; none for a recovery test or a bench test] |
| Supply voltage limits, highest temperature and the largest gap between readings | [low, high, temperature, seconds, and the instrument that reads each] |
| Hazards present (mains, battery, heat, movement, radio) | [list, or none] |
| Bench person, present at every write, and who confirmed the stop works | [person, never the author] |
| Author of the change, verifier, decider | [three different people] |
| Quality hold and certificate question | [each: clear, with the person and date] |

After the write, one row for each device:

| Device | Written | Readings kept | Read back with the expected file | Result |
|---|---|---|---|---|
| [identifier] | [time] | [where] | [yes, no, or unknown] | [clean, failed, silent] |

Decision: [approved, or sent back], by [decider], on [date]. Anything outside this form is not approved.

After the first unit and after a small batch (2 to 5), count from the devices, not the logs: written, read back clean, failed, silent. A silent device is not a success. Then the named decider, who did not write the change, records: [go wider, hold or stop], with the size and window proposed, on [date]. A wider step is carried out under the business's own release control, with its own approval.

## Worked example (invented: Larkspur Greenhouses)

A fix for a rounding fault in the moisture reading. First, the recovery test has its own approval: the previous file, one spare bench board of revision C that the business can afford to lose, the second owner as bench person; the verifier records PASS with digest, revision, date and name. The same verifier records the bench test of the new file (digest ending `...9f3a`, revision C), under its own narrow approval on that board. The update approval: one device, unit-1, a bench board; window 10:00 to 11:00 on 3 March; supply 3.0 to 3.6 volts, at most 45 degrees, longest gap 5 seconds. The author is one of the two owners; the decider is the shop's part-time adviser. No device is in the field, so no IT confirmation is needed.

On the day the model refuses once: the file in hand ends `...9f3b`, so nothing is written and the author is told. The update stays on hold: the rebuilt file needs its own bench test, a narrow approval on the spare board, and only the verifier's PASS for `...9f3b` allows a new update approval for that digest. With both, the write begins at 10:12 with the readings inside the limits, and the board is read back with the expected file: clean. The model said "conditions met: a person decides", which does not say the write is safe; the adviser's signature was the decision.

Later, a small batch: 4 written, 3 clean, 1 silent. The silent device is not a success, so no wider step is asked for; the bench person finds a loose battery contact and recovers it, and it counts as stranded until then. A new batch of 3 reads back clean. The adviser is asked about 40 units and holds, because the recovery test for the other board revision has not been passed.

## Quality checklist

- [ ] The file is a digest, and it is the digest of the file about to be written
- [ ] The records fit the purpose. Recovery test: none. Bench test: the recovery test. Update: the recovery test and, after it, the bench test of this file
- [ ] Each record that is needed is the verifier's PASS, with date and time, for this revision, and not the author's
- [ ] Limits are written down with the instrument that reads them, and a gap is a stop
- [ ] The decider did not write the change, and the names are real names
- [ ] The named bench person, not the author, is present at every write
- [ ] A device in the field has IT's confirmation of this digest; a customer's also its consent record, and an own unit was read back first
- [ ] Each device written has its own read-back, and a silent one is not counted as clean
- [ ] The counts come from the devices, and the decider to go wider is a named person who did not write the change
