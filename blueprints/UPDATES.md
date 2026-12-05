# Blueprint updates

The feed adopters check. Newest entry first, one entry per change, each with its own id. An entry is never edited or removed once it is on `main`: a correction, a status change or a withdrawal is a new entry. `scripts/check_updates.py` enforces this in CI.

Only the newest entry for a Blueprint says whether it is **Ready to run** or **Not ready**. Run nothing a "Not ready" entry covers. Every Blueprint here is a candidate: not released, not certified. How a business's own Claude Code uses this file: [ADOPTER-AGENT.md](ADOPTER-AGENT.md).

**Tree** is the exact content to take: the Git tree ID of the Blueprint folder. A commit holds it when `git rev-parse <commit>:<Blueprint>` prints that ID.

## UPD-0001

- **Date:** 2026-12-05
- **Blueprint:** `blueprints/finance-on-hermes`
- **Version:** 13
- **Status:** Ready to run
- **Changed:** First publication. Finance on one Mac: Hermes and basic-memory pinned, read-only memory, an egress lock, acceptance checks and a full rollback; subscription sign-in by default. The report-back bundle goes to the business's own owner and private store only, never to Business OS.
- **Do:** Stage 1 only, invented records only; not yet proven on a real machine. Follow START-HERE from a clean snapshot of this tree, the selftest first (it must end `SELFTEST PASS`), with your owner's yes at each step.
- **Tree:** `fe04373bafe2c9cf9778a0947bcb745b33ca410e`
