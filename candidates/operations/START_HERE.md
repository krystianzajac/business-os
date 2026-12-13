# Universal Operations Playbook v1.0 (candidate)

Operations playbook v1.0 candidate, from AI Business OS, created by Krystian Zajac. https://github.com/krystianzajac/business-os. Licence: CC BY-SA 4.0 (software and scripts: Apache-2.0).

**Candidate: not released, not certified.** Published for review only. This is not a Business OS release, carries no certification and grants no operational authority. It requires the Common Architecture v0.2 candidate, revision 2026-11-30, SHA-256 `c3586548ea6c58343a82fbe2b1c4945d27846e8b07bca31ac84d710771988d15`. That contract is not published in this repository, so installers cannot obtain it and compatibility is not asserted; the contract published here is [v0.1](../../core/COMMON_ARCHITECTURE.md). Check the content with `python3 -I scripts/check_candidate.py operations` from the repository root; add `--contract <file>` to verify a copy of the pinned contract. See [KNOWN_LIMITS.md](../../KNOWN_LIMITS.md).

Design review only, 27 November 2026. Reconciled to the Common Architecture v0.2 candidate amendment, revision 2026-11-30, including cross-functional interface rules XFI-01 to XFI-07 (XFI-04 and XFI-07 are in the OS architecture at the same commit); current released pins remain unchanged. Do not install as authority.

## Adoption instruction (copy-ready)
> Adopt this Operations playbook as a design candidate. Read CORE_RULES.md, the pinned common contract and MASTER_PLAYBOOK.md; inspect the existing operational systems, approved goals, mandates and coverage before proposing any change. Start useful read-only work, reconcile outstanding commitments and exceptions, use existing records, and follow the relevant route in ROUTES.md. Do not make live writes until compatible released pins, authenticated route-specific authority, tested controls and owner launch approval exist. Within proven authority act autonomously; escalate only genuine exceptions. Never override Quality, Finance exposure controls or qualified physical work. Preserve stronger existing safeguards.

Start with [CORE_RULES.md](CORE_RULES.md), [MASTER_PLAYBOOK.md](MASTER_PLAYBOOK.md) and [ROUTES.md](ROUTES.md). Load the relevant route and current policy on demand. [WHY_THIS_PLAYBOOK_EXISTS.md](WHY_THIS_PLAYBOOK_EXISTS.md) is for adoption, not every task. [DEPLOYMENT.md](DEPLOYMENT.md) covers capability, setup and recovery; [RECORDS.md](RECORDS.md) defines interface and record contracts; [SCORECARD.md](SCORECARD.md) defines outcomes; [CONFIG.template.json](CONFIG.template.json) and [RECORDS.template.json](RECORDS.template.json) are inert examples. [VALIDATION.md](VALIDATION.md), [REVIEW.md](REVIEW.md), [UPSTREAM.md](UPSTREAM.md) and [CHANGELOG.md](CHANGELOG.md) are review evidence. The common contract pin is in [COMMON_PIN.md](COMMON_PIN.md); the contract itself is not bundled. Verify MANIFEST.sha256 from package root with sha256sum -c MANIFEST.sha256 (macOS: shasum -a 256 -c MANIFEST.sha256); run node reference_checks.js. No installation, connectors or live credentials are included.

## What is in this package
- **Rules and control:** CORE_RULES.md (mandatory), MASTER_PLAYBOOK.md (roles, authority and risk, work engine, commitment protocol, improvement), ROUTES.md (O01 to O11, each with a Templates line, plus inventory and matching invariants), RECORDS.md and RECORDS.template.json (interfaces and records), SCORECARD.md (measures), CONFIG.template.json (inert).
- **Roles:** AGENTS/, installable files for the Ops Lead, planning, procurement, inventory and fulfilment, service and field, a small-team pooled specialist, Devil's Advocate, verifier and executor, plus human and other-function role cards (AGENTS/README.md).
- **Set-up:** BOOTSTRAP/FIRST_HOUR.md (twelve owner questions with safe defaults: what is sold, fulfilment model, suppliers, systems, standing purchasing authority, Quality owner), then DEPLOYMENT.md.
- **Practitioner templates:** templates/, eight artefacts (SOP meta-template usable by every function, supplier onboarding and due diligence, supplier scorecard, capacity plan and ATP check, order-to-delivery procedure and exception log, business continuity plan, cost-to-serve calculator, stock count procedure), each with a worked example for the fictional company Fernhill (templates/README.md). Templates grant no authority.
- **Evidence and housekeeping:** VALIDATION.md, reference_checks.js, REVIEW.md, UPSTREAM.md, WHY_THIS_PLAYBOOK_EXISTS.md, COMMON_PIN.md (common architecture pin), CHANGELOG.md, MANIFEST.sha256 (excludes itself).

## Reading order
1. Always: START_HERE.md and CORE_RULES.md.
2. Then your role file in AGENTS/ (the Ops Lead also reads MASTER_PLAYBOOK.md and, on a new installation, BOOTSTRAP/FIRST_HOUR.md).
3. On demand: the route for the task in ROUTES.md and the template its Templates line names; RECORDS.md for any handoff or commitment. Do not load every template.

## Spend fewer tokens

The aim is the same pass rate and no safety failure, with fewer tokens for each task that succeeds.

1. **Read for this task only.** Follow the reading order above. Find the route's heading in ROUTES.md and read that section, then the template it names. Leave other routes, roles and templates, and the review, validation and change records, unless a required step, such as a first-hour check, the route or your role file names them.
2. **Read parts, once.** Search a long file or export first, then read the lines you need. Read a file again only if it has changed.
3. **Hand over briefly.** Give a helper or checker file paths and the revision, not pasted files. Report the result, the evidence and the next step. Stop after two review rounds and list what is open.
4. **Never cut the evidence.** Always read in full: this file, CORE_RULES.md, quantities, units, lot and serial numbers, delivery terms, stop conditions and Quality holds. If saving tokens would skip a check, do the check.

**Measure it.** Tokens per successful task = all tokens used (input, output, cache read and cache write, failed attempts included) ÷ tasks that passed. Compare the same tasks, model and number of runs, at least three each, before and after one change. Keep the change only if no single task passes less often, there is no safety failure and tokens per successful task fall by at least 15%. A missing token count is Unknown, not zero.

**State:** NOT CHECKED. No saving has been measured for this playbook. In the Finance playbook, rule 1 alone gave 29% fewer tokens in one test with one model. Do not assume the same here.

## Shared recipes

**Durable memory and resume:** keep a short memory index and resume point with the shared recipe `durable-memory-and-resume` (installed with this package; [`recipes/durable-memory-and-resume/`](../../recipes/durable-memory-and-resume/RECIPE.md) in this repository). Memory is a hint, never authority.

**Briefs and scoping (optional reference):** where it helps, the shared recipe `brief-and-scope` ([`recipes/brief-and-scope/`](../../recipes/brief-and-scope/RECIPE.md) in this repository) turns a commissioned request into a one-page brief, and a functional spec only where the work needs one. It adds no gate, step or requirement to this playbook and grants no authority.
