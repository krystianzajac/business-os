# Flash approval

Executes R3, R4 and R5 in [ROUTES.md](../ROUTES.md). A form grants no authority until the named decider signs it. Its example is for an invented business, Larkspur Greenhouses, a two-person company that makes soil-moisture sensors. Keep filled copies in the business's private workspace. Where a fact is not known, write **Unknown**, say what was checked and give a date to find out.

## Purpose

To let a person decide, once, whether one exact file may be written to named devices in a stated window, with the way back already tested and the limits written down.

## Template

Freeze every field before the write. A change after that is a new approval, and the original is kept. Use [policy_model.py](../policy_model.py) to see what a field must look like.

| Field | Entry |
|---|---|
| File, by SHA-256 digest (64 lower-case hex characters) | [digest] |
| Hardware revision | [revision] |
| Devices (one, or a named small batch of at most five; the first named is the first unit and is one of ours) | [identifiers] |
| Customer devices among them, with the customer's consent record for each | [identifier: record, or none] |
| Window | [start, end] |
| Way back: the digest of the file it restores, tested on a board of this revision | [digest, date, who read it] |
| Supply voltage limits and highest temperature | [low, high, temperature, and the instrument that reads each] |
| Longest gap between readings | [seconds] |
| Hazards present (mains, battery, heat, movement, radio) | [list, or none] |
| Bench person, and who confirmed the stop works | [person] |
| Author of the change | [person] |
| Decider (not the author) | [person] |
| Quality hold, certificate question and IT confirmation | [each: clear, with the person and date] |

After the write, one row for each device:

| Device | Written | Readings kept | Read back with the expected file | Result |
|---|---|---|---|---|
| [identifier] | [time] | [where] | [yes, no, or unknown] | [clean, failed, silent] |

Decision: [approved, or sent back], by [decider], on [date]. Anything outside this form is not approved.

After the first unit and after a small batch (2 to 5), count from the devices, not the logs: written, read back clean, failed, silent. A silent device is not a success. Then the named decider, who did not write the change, records: [go wider, hold or stop], with the size and window proposed, on [date]. A wider step is carried out under the business's own release control, with its own approval.

## Worked example (invented: Larkspur Greenhouses)

A fix for a rounding fault in the moisture reading. File digest ending `...9f3a`, revision C, one device, unit-1, a bench board of the business; window 10:00 to 11:00 on 3 March. The way back is the previous file, tested the day before on a board of revision C, which was read back. Supply 3.0 to 3.6 volts, at most 45 degrees, read by the bench meter; longest gap 5 seconds. Hazard: battery (a coin cell). The bench person confirmed that the stop cuts the supply. The author is one of the two owners; the decider is the shop's part-time adviser, because the author wrote the change. Quality hold: none. Certificate question: not applicable, the change touches no radio, power or safety part. IT confirmation: not needed, the board is not at a customer and no key is used.

On the day the model refuses once: the file in hand ends `...9f3b`, a different file, so nothing is written and the author is told. A new approval is made for the new digest. The write begins at 10:12, the readings stay inside the limits with no gap over 3 seconds, and the board is read back with the expected file: clean. The model said "conditions met: a person decides", which does not say the write is safe; the adviser's signature was the decision.

Later, a small batch: 4 written, 3 clean, 0 failed, 1 silent. The silent device is not a success, so no wider step is asked for; the bench person finds a loose battery contact, recovers it, and it is counted as stranded until then. A new batch of 3 reads back clean. The adviser is asked about 40 units and holds, because the way back for the other board revision has not been tested.

## Quality checklist

- [ ] The file is a digest, and it is the digest of the file about to be written
- [ ] The way back was tested for this revision, with a digest that is not the file's
- [ ] Limits are written down with the instrument that reads them, and a gap is a stop
- [ ] The decider did not write the change, and the names are real names
- [ ] A person is at the bench for the first unit and for every unit while a hazard is present
- [ ] A customer's device has its consent record, and an own unit was read back first
- [ ] Each device written has its own read-back, and a silent one is not counted as clean
- [ ] The counts come from the devices, and the decider to go wider is a named person who did not write the change
