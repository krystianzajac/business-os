# Blueprint updates

The feed adopters check. Newest entry first, one entry per change, each with its own id. An entry is never edited or removed once it is on `main`: a correction, a status change or a withdrawal is a new entry. `scripts/check_updates.py` enforces this in CI.

Only the newest entry for a Blueprint says whether it is **Ready to run** or **Not ready**. Run nothing a "Not ready" entry covers. Every Blueprint here is a candidate: not released, not certified. How a business's own Claude Code uses this file: [ADOPTER-AGENT.md](ADOPTER-AGENT.md).

**Version** follows [`core/VERSIONING.md`](../core/VERSIONING.md): MAJOR.MINOR.PATCH in full, `-rc.N` for a candidate. Entries before this rule say "Version: 13" for Finance on Hermes: those builds 1 to 13 were pre-release and read as 0.13.0. Its next release will be 1.0.0. Past entries are never edited.

**Tree** is the exact content to take: the Git tree ID of the Blueprint folder. A commit holds it when `git rev-parse <commit>:<Blueprint>` prints that ID.

## UPD-0004

- **Date:** 2026-12-24
- **Blueprint:** `blueprints/finance-on-hermes`
- **Version:** 0.13.1
- **Status:** Ready to run
- **Changed:** Repairs to the kit's scripts and their checks, with no change of purpose and no check made weaker. Who is affected: everyone who took UPD-0001, UPD-0002 or UPD-0003 (0.13.0). In 0.13.0 the permission checks of steps 20 and 30 could print PASS when the command behind them had failed or been refused; step 60 could take a records folder it could not read as empty, and a role left with no records only logged a note; the egress tunnel could stall on a large transfer in both directions and logged an allowed connection only when it closed; the report-back hand-off did not check the bundle again before showing its receipt; a count of model files, records or file modes, and a search of the process table, could be cut short by a failing command and still be taken as a full answer; a stray test setting could point the selftest at a real folder; and a malformed inputs file ended in a traceback, not a message. All of these now fail with a clear message. New: `scripts/verify-existing.sh` runs the repaired checks of steps 20, 30 and 60 on an installation that already exists, and only reads; it counts nothing it has not first shown to be there, and a check that cannot run is reported as such, never as a pass. The selftest has 53 more checks and the repository's secret scan is stricter. Two recipes, `agent-runtime-upgrade` and `agent-teams`, are repaired in the same change; they are not part of this tree.
- **Do:** Take this tree instead of UPD-0003's. Run the selftest from a clean snapshot first; it must end `SELFTEST PASS 271/271`. If your machine is already set up with 0.13.0, do not repeat steps 20, 30 or 60: they stop at the folders that already exist. Run `sh scripts/verify-existing.sh` from the new snapshot, as the admin account. It only reads: it installs, creates, changes and removes nothing, and prints TRUSTED or NOT TRUSTED for each of the three steps. If one is NOT TRUSTED, tell your owner before relying on it. It does not check that the records are indexed. Repeat the steps only on a new machine. If you do nothing, you keep 0.13.0: it still works, but a PASS from those checks does not prove the step worked, and the hand-off receipt is not rechecked. Stage 1 only, invented records only; still not proven on a real machine.
- **Tree:** `e92596b25f6898c7236a0133652d9390dc47b394`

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
