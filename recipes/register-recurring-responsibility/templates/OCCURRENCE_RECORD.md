# Occurrence record: [responsibility ID]:[nominal date]

- Occurrence ID (also the idempotency key): [ ]
- Ready time, due time, expiry (with timezone): [ ]
- Current owner (and deputy if transferred, with acknowledgement time): [ ]
- State: scheduled, due, running, blocked, awaiting_authority, completed, missed, cancelled or unknown: [ ]
- Last activity time, read from the worker's own output (log or transcript), never from its status flag; past the maximum activity gap a check reports stalled: [ ]
- Authority reference (what may be prepared; what awaits a human decision): [ ]
- Action state for any external side effect (prepared, reserved, dispatching, confirmed, definitely_not_executed, unknown, reconciled): [ ]
- Attempts (time, result) within the retry limit: [ ]
- Result evidence (receipt, read-back, reconciliation, approved minutes) and who checked it: [ ]
- Exceptions raised (to whom, when, acknowledged): [ ]
- Cancellation or reassignment decision reference, if any: [ ]
- Next occurrence and its owner: [ ]

Completed only with result evidence. A fired trigger, a sent reminder or a worker saying "done" is not completion. Unknown is reconciled by read-back before any retry.
