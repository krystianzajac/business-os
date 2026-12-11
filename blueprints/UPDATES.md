# Blueprint updates

The feed adopters check. Newest entry first, one entry per change, each with its own id. An entry is never edited or removed once it is on `main`: a correction, a status change or a withdrawal is a new entry. `scripts/check_updates.py` enforces this in CI.

Only the newest entry for a Blueprint says whether it is **Ready to run** or **Not ready**. Run nothing a "Not ready" entry covers. Every Blueprint here is a candidate: not released, not certified. How a business's own Claude Code uses this file: [ADOPTER-AGENT.md](ADOPTER-AGENT.md).

**Tree** is the exact content to take: the Git tree ID of the Blueprint folder. A commit holds it when `git rev-parse <commit>:<Blueprint>` prints that ID.

## UPD-0004

- **Date:** 2026-12-09
- **Blueprint:** `blueprints/finance-on-hermes`
- **Version:** 13
- **Status:** Ready to run
- **Changed:** Fixes from a quality scan; no new step and no new permission. Checks in steps 20 and 30 now pass only when the check really ran, so a refused sudo or a failed search is a FAIL, never a PASS. Step 60 stops when it cannot list a records folder and fails a role left with no records. The byte search for the canary reads it as plain text, never as a pattern. The selftest's stand-in for sudo now works only inside the selftest's own temporary folder, never under a real sudo. The egress proxy logs each allowed connection when it opens and relays both directions at once, so a slow side no longer stalls the other. The records config refuses a path that climbs out of its root. The inputs reader refuses `.` and `..` in the provider path, escapes every value it writes into a role's config, gives a plain message for a malformed line or a missing argument, and runs nothing when imported. Before it shows or offers anything, the report hand-off runs the full bundle check again and confirms that the folder holds exactly the files its scan read, with nothing added, changed, linked or made writable, and its receipt names exactly those. The tool check also reads model requests that carry a query string.
- **Do:** Take this tree instead of UPD-0003's. Run the selftest from a clean snapshot first; it must end `SELFTEST PASS 245/245`. On a Mac that already ran the kit, take it before the next step you run; nothing already done needs redoing, and the new proxy logging starts at the next run of step 50.
- **Tree:** `8d14a3ef258b5e2b847c51884bf529aac8078cad`

## UPD-0003

- **Date:** 2026-12-06
- **Blueprint:** `blueprints/finance-on-hermes`
- **Version:** 13
- **Status:** Ready to run
- **Changed:** Wording only: the kit is named by its outcome, not the machine. No action needed.
- **Do:** Nothing if you already took UPD-0002's tree. A new adopter takes this tree and runs the selftest from a clean snapshot first; it must end `SELFTEST PASS 218/218`.
- **Tree:** `bdbd6f6338f565dd5de8202ef06228edaa5cc067`

## UPD-0002

- **Date:** 2026-12-05
- **Blueprint:** `blueprints/finance-on-hermes`
- **Version:** 13
- **Status:** Ready to run
- **Changed:** `scripts/report.sh` now renames the report-back folder only while it is writable, then locks it and scans it again where it is offered; macOS 15 refused to rename the read-only folder, so the bundle was never offered. The selftest emulates that refusal (218 checks).
- **Do:** Take this tree instead of UPD-0001's. Run the selftest from a clean snapshot first; it must end `SELFTEST PASS 218/218`.
- **Tree:** `4a1cb098ca2471478dbda8c22ddcbe687bce6c44`

## UPD-0001

- **Date:** 2026-12-05
- **Blueprint:** `blueprints/finance-on-hermes`
- **Version:** 13
- **Status:** Ready to run
- **Changed:** First publication. Finance on one Mac: Hermes and basic-memory pinned, read-only memory, an egress lock, acceptance checks and a full rollback; subscription sign-in by default. The report-back bundle goes to the business's own owner and private store only, never to Business OS.
- **Do:** Stage 1 only, invented records only; not yet proven on a real machine. Follow START-HERE from a clean snapshot of this tree, the selftest first (it must end `SELFTEST PASS`), with your owner's yes at each step.
- **Tree:** `fe04373bafe2c9cf9778a0947bcb745b33ca410e`
