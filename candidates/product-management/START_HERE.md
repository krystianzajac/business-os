# Product management playbook v0.1.0-rc.1 (candidate)

Product management playbook v0.1.0-rc.1, from AI Business OS, created by Krystian Zajac. https://github.com/krystianzajac/business-os. Licence: CC BY-SA 4.0 (software and scripts: Apache-2.0).

**Candidate: not released, not certified.** Published for review only. This is not a Business OS release, carries no certification and grants no operational authority. It requires the Common Architecture v0.2 candidate, revision 2026-11-30, SHA-256 `c3586548ea6c58343a82fbe2b1c4945d27846e8b07bca31ac84d710771988d15`. A copy is in [core/v0.2-candidate](../../core/v0.2-candidate/COMMON_ARCHITECTURE.md). Compatibility is not asserted. Check the content with `python3 -I scripts/check_candidate.py product-management` from the repository root; add `--contract <file>` to verify a copy of the pinned contract. See [KNOWN_LIMITS.md](../../KNOWN_LIMITS.md).

Product owns the decision about whose problem to solve, the outcome worth pursuing and the evidence needed to accept the result, from discovery to retirement, for services, software, hardware and connected products. Design and UX work is a cookbook inside this package.

> Adopt this candidate in shadow mode against our existing product records. Read the core rules, recover the last approved strategy and identify the accountable Product owner. Take one unresolved customer problem the owner has marked do, choose its route and copy the relevant template into the private workspace. Separate assumptions from observations, set the next decision date and name who can stop the work. Use authenticated business policy and verified capabilities for each real action.

## Reading order

1. Always: this file and [CORE_RULES.md](CORE_RULES.md).
2. Your role: [Lead](AGENTS/lead.md), [Practitioner](AGENTS/practitioner.md), [Designer](AGENTS/designer.md), [Devil's advocate](AGENTS/devils-advocate.md) or [Verifier](AGENTS/verifier.md).
3. On a new installation: [BOOTSTRAP/FIRST_HOUR.md](BOOTSTRAP/FIRST_HOUR.md), a private copy of [CONFIG.example.json](CONFIG.example.json), then [DEPLOYMENT.md](DEPLOYMENT.md).
4. For the task in hand: one route in [ROUTES.md](ROUTES.md) and the template it names. For design work: one recipe in [cookbooks/DESIGN_AND_UX.md](cookbooks/DESIGN_AND_UX.md). Do not load the rest.

## Spend fewer tokens

The aim is the same pass rate and no safety failure, with fewer tokens for each task that succeeds.

1. **Read for this task only.** Follow the reading order above. Find the route's heading in ROUTES.md and read that section, then the template it names. Leave other routes, roles and templates, and the review, validation and change records, unless a required step, such as a first-hour check, the route or your role file names them.
2. **Read parts, once.** Search a long file or export first, then read the lines you need. Read a file again only if it has changed.
3. **Hand over briefly.** Give a helper or checker file paths and the revision, not pasted files. Report the result, the evidence and the next step. Stop after two review rounds and list what is open.
4. **Never cut the evidence.** Always read in full: this file, CORE_RULES.md, the success and stop rule, harm reports, sample counts, consent limits and the exact revision tested. If saving tokens would skip a check, do the check.

**Measure it.** Tokens per successful task = all tokens used (input, output, cache read and cache write, failed attempts included) ÷ tasks that passed. Compare the same tasks, model and number of runs, at least three each, before and after one change. Keep the change only if no single task passes less often, there is no safety failure and tokens per successful task fall by at least 15%. A missing token count is Unknown, not zero.

**State:** NOT CHECKED. No saving has been measured for this playbook. In the Finance playbook, rule 1 alone gave 29% fewer tokens in one test with one model. Do not assume the same here.

## What is in this package

- **Rules and rhythm:** CORE_RULES.md (mandatory), [MASTER_PLAYBOOK.md](MASTER_PLAYBOOK.md) (roles, records, cadence, measures), [INTERFACES.md](INTERFACES.md) (handoffs).
- **Routes:** ROUTES.md, R1 to R11, from strategy to retirement.
- **Cookbook:** cookbooks/DESIGN_AND_UX.md, D1 to D7.
- **Templates:** [templates/](templates/README.md), seventeen worksheets, each with a fictional worked example.
- **Local check:** `python3 -I -B policy_model.py`, standard library only.
- **Evidence and housekeeping:** [WHY_THIS_PLAYBOOK_EXISTS.md](WHY_THIS_PLAYBOOK_EXISTS.md), [VALIDATION.md](VALIDATION.md), [policy_model.py](policy_model.py), [CHANGELOG.md](CHANGELOG.md), [NOTICE.md](NOTICE.md), MANIFEST.sha256 (excludes itself).

Keep filled copies in the business's own workspace, never in the installed package. Shared recipes: `durable-memory-and-resume` ([recipe](../../recipes/durable-memory-and-resume/RECIPE.md)) for resume points and, where a one-page brief helps, `brief-and-scope` ([recipe](../../recipes/brief-and-scope/RECIPE.md)). Neither adds a gate or grants authority.
