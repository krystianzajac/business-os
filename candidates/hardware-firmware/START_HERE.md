# Hardware and firmware engineering playbook v0.1.0-rc.1 (candidate)

Hardware and firmware engineering playbook v0.1.0-rc.1, from AI Business OS, created by Krystian Zajac. https://github.com/krystianzajac/business-os. Licence: CC BY-SA 4.0 (software and scripts: Apache-2.0).

**Candidate: not released, not certified.** Published for review only. This is not a Business OS release, carries no certification and grants no operational authority. It requires the Common Architecture v0.2 candidate, revision 2026-11-30, SHA-256 `c3586548ea6c58343a82fbe2b1c4945d27846e8b07bca31ac84d710771988d15`. A copy is in [core/v0.2-candidate](../../core/v0.2-candidate/COMMON_ARCHITECTURE.md). Compatibility is not asserted. Check the content with `python3 -I scripts/check_candidate.py hardware-firmware` from the repository root; add `--contract <file>` to verify a copy of the pinned contract. See [KNOWN_LIMITS.md](../../KNOWN_LIMITS.md).

This function turns accepted requirements into hardware and firmware that work, can be made, can be certified and can be updated safely in the field. It also owns the test rigs.

> Adopt this candidate in shadow mode. Read the core rules. List the products, the hardware revisions in the field, the firmware on each and the test rigs that exist. Pick one change the owner has marked do, choose its route and copy its worksheet into the private workspace. Work on rig boards only. Do not flash, update or ship anything a customer, field engineer or production line uses: that needs the owner's recorded decision for that exact target.

## Reading order

1. Always: this file and [CORE_RULES.md](CORE_RULES.md).
2. Your role: [Lead](AGENTS/lead.md), [Hardware engineer](AGENTS/hardware-engineer.md), [Firmware engineer](AGENTS/firmware-engineer.md) or [Verifier](AGENTS/verifier.md).
3. The one route for the task in [ROUTES.md](ROUTES.md), then its worksheet.
4. Only when needed: [INTERFACES.md](INTERFACES.md) to hand over, [DEPLOYMENT.md](DEPLOYMENT.md) when something fails or before real devices are touched, [MASTER_PLAYBOOK.md](MASTER_PLAYBOOK.md) to run the function.

First setup: [BOOTSTRAP/FIRST_HOUR.md](BOOTSTRAP/FIRST_HOUR.md) and [CONFIG.example.json](CONFIG.example.json).

## Map

- **Routes:** ROUTES.md, H1 to H11, from specification to field update.
- **Templates:** [templates/](templates/README.md), nine worksheets, each with a fictional worked example.
- **Local check:** `python3 -I -B policy_model.py`, standard library only. It shows the flash gate, hardware-in-the-loop verdict and rollout rules. It controls no device.
- **Evidence and housekeeping:** [WHY_THIS_PLAYBOOK_EXISTS.md](WHY_THIS_PLAYBOOK_EXISTS.md), [VALIDATION.md](VALIDATION.md), [CHANGELOG.md](CHANGELOG.md), [NOTICE.md](NOTICE.md), MANIFEST.sha256 (excludes itself).

Firmware code is still code: branches, review, tests and security follow the [Coding playbook](../../playbooks/coding/START_HERE.md). This package adds what a real device needs. Keep filled copies in the business's own workspace. Shared recipe: `durable-memory-and-resume` ([recipe](../../recipes/durable-memory-and-resume/RECIPE.md)).
