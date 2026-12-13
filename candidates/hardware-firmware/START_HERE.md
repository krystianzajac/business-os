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

## Spend fewer tokens

The aim is the same pass rate and no safety failure, with fewer tokens for each task that succeeds.

1. **Read for this task only.** Follow the reading order above. Find the route's heading in ROUTES.md and read that section, then the template it names. Leave other routes, roles and templates, and the review, validation and change records, unless a required step, such as a first-hour check, the route or your role file names them.
2. **Read parts, once.** Search a long file or export first, then read the lines you need. Read a file again only if it has changed.
3. **Hand over briefly.** Give a helper or checker file paths and the revision, not pasted files. Report the result, the evidence and the next step. Stop after two review rounds and list what is open.
4. **Never cut the evidence.** Always read in full: this file, CORE_RULES.md, the target, image and hardware revision, the owner's decision, the halt state, failed checks and raw rig results. If saving tokens would skip a check, do the check.

**Measure it.** Tokens per successful task = all tokens used (input, output, cache read and cache write, failed attempts included) ÷ tasks that passed. Compare the same tasks, model and number of runs, at least three each, before and after one change. Keep the change only if no single task passes less often, there is no safety failure and tokens per successful task fall by at least 15%. A missing token count is Unknown, not zero.

**State:** NOT CHECKED. No saving has been measured for this playbook. In the Finance playbook, rule 1 alone gave 29% fewer tokens in one test with one model. Do not assume the same here.

## Map

- **Routes:** ROUTES.md, H1 to H11, from specification to field update.
- **Templates:** [templates/](templates/README.md), nine worksheets, each with a fictional worked example.
- **Local check:** `python3 -I -B policy_model.py`, standard library only. It shows the flash gate, hardware-in-the-loop verdict and rollout rules. It controls no device.
- **Evidence and housekeeping:** [WHY_THIS_PLAYBOOK_EXISTS.md](WHY_THIS_PLAYBOOK_EXISTS.md), [VALIDATION.md](VALIDATION.md), [CHANGELOG.md](CHANGELOG.md), [NOTICE.md](NOTICE.md), MANIFEST.sha256 (excludes itself).

Firmware code is still code: branches, review, tests and security follow the [Coding playbook](../../playbooks/coding/START_HERE.md). This package adds what a real device needs. Keep filled copies in the business's own workspace. Shared recipe: `durable-memory-and-resume` ([recipe](../../recipes/durable-memory-and-resume/RECIPE.md)).
