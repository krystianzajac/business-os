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

## What is in this package

- **Rules and rhythm:** CORE_RULES.md (mandatory), [MASTER_PLAYBOOK.md](MASTER_PLAYBOOK.md) (roles, records, cadence, measures), [INTERFACES.md](INTERFACES.md) (handoffs).
- **Routes:** ROUTES.md, R1 to R11, from strategy to retirement.
- **Cookbook:** cookbooks/DESIGN_AND_UX.md, D1 to D7.
- **Templates:** [templates/](templates/README.md), seventeen worksheets, each with a fictional worked example.
- **Local check:** `python3 -I -B policy_model.py`, standard library only.
- **Evidence and housekeeping:** [WHY_THIS_PLAYBOOK_EXISTS.md](WHY_THIS_PLAYBOOK_EXISTS.md), [VALIDATION.md](VALIDATION.md), [policy_model.py](policy_model.py), [CHANGELOG.md](CHANGELOG.md), [NOTICE.md](NOTICE.md), MANIFEST.sha256 (excludes itself).

Keep filled copies in the business's own workspace, never in the installed package. Shared recipes: `durable-memory-and-resume` ([recipe](../../recipes/durable-memory-and-resume/RECIPE.md)) for resume points and, where a one-page brief helps, `brief-and-scope` ([recipe](../../recipes/brief-and-scope/RECIPE.md)). Neither adds a gate or grants authority.
