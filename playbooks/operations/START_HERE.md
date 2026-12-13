# Universal Operations Playbook v1.0.0

Operations playbook v1.0.0, from AI Business OS, created by Krystian Zajac. https://github.com/krystianzajac/business-os. Licence: CC BY-SA 4.0 (software and scripts: Apache-2.0).

**Release 1.0.0, tag `operations-v1.0.0`. Not certified.** This release is the text of the playbook. It grants no operational authority, and every route starts switched off or in shadow mode. No agent acceptance test or live integration has been passed. Codex, an AI reviewer, reviewed the text while it was being prepared (see VALIDATION.md), but no qualified expert has checked the content. It requires the Common Architecture v0.2, revision 2026-11-30, SHA-256 `c3586548ea6c58343a82fbe2b1c4945d27846e8b07bca31ac84d710771988d15`. That contract is still a candidate and is not in the download: [read it in the repository](https://github.com/krystianzajac/business-os/blob/operations-v1.0.0/core/v0.2-candidate/COMMON_ARCHITECTURE.md). Compatibility is not asserted. See [KNOWN_LIMITS.md](https://github.com/krystianzajac/business-os/blob/operations-v1.0.0/KNOWN_LIMITS.md).

**Links in this playbook** are written for the repository. In the ZIP, open a linked recipe in the `recipes/` folder beside this file. Any other link that leaves this playbook opens only in the [repository at this release](https://github.com/krystianzajac/business-os/tree/operations-v1.0.0).

## Not met at 1.0.0

This playbook set the conditions and limits below for its own release, adoption or live use. The conditions are not met, except for a check marked as done in its row, and the limits still apply. On 13 December 2026 the founder of AI Business OS decided to release the text anyway. **Every condition must be met before live use.** Where one says "release" or "adoption", it now applies before live use.

| Condition or limit, word for word | Where |
|---|---|
| "Before any release, reconcile this package with the adopted contract and pin that; keep any stronger existing control." | COMMON_PIN.md |
| "independent central review pending" | VALIDATION.md |
| "clean extraction and independent disclosure review still pending" | VALIDATION.md (clean extraction and an AI disclosure review are done; an independent disclosure review is still pending, so this is not met) |
| "Before adoption reconcile approved common version/pins, retain stronger incumbent controls; no live permission from package." | DEPLOYMENT.md |
| "Do not make live writes until compatible released pins, authenticated route-specific authority, tested controls and owner launch approval exist." | this page |
| "All following AGENT_ACCEPTANCE and LIVE_INTEGRATION cases are NOT RUN; evidence SPECIFIED only." | VALIDATION.md |
| "No live writes until relevant cases pass and owner authorises." | VALIDATION.md |
| "Confirm trade, product safety, labour/site, customs, privacy, waste and tax obligations with qualified local owners before relevant module" | DEPLOYMENT.md |
| "Do not install as authority." | this page |

Design review only, 27 November 2026. Reconciled to the Common Architecture v0.2 candidate amendment, revision 2026-11-30, including cross-functional interface rules XFI-01 to XFI-07; current released pins remain unchanged. Do not install as authority.

## How we work

These four principles apply to all work under this playbook. They never override a safety rule or an approval.

- 🐸 **Boiling Frog Protocol: stay focused.** Compare the work with the last plan the owner approved, not with last week. Report slow drift before it becomes a crisis.
- ✂️ **Ruthless Simplicity Protocol: keep it simple.** Delete or simplify before you add. Never remove a safeguard to make something simpler.
- 🏀 **Ball Non-Dropping Protocol: never drop a ball.** Give every commitment an owner and a date. Say at once when it is late or blocked.
- **Kitchen Council: decide better together.** For a decision that is hard or costly to reverse, ask for independent views before anyone sees the others, and keep the disagreements. The owner decides, not the council.

## Adoption instruction (copy-ready)
> Adopt this Operations playbook as a design candidate. Read CORE_RULES.md, the pinned common contract and MASTER_PLAYBOOK.md; inspect the existing operational systems, approved goals, mandates and coverage before proposing any change. Start useful read-only work, reconcile outstanding commitments and exceptions, use existing records, and follow the relevant route in ROUTES.md. Do not make live writes until compatible released pins, authenticated route-specific authority, tested controls and owner launch approval exist. Within proven authority act autonomously; escalate only genuine exceptions. Never override Quality, Finance exposure controls or qualified physical work. Preserve stronger existing safeguards.

Start with [CORE_RULES.md](CORE_RULES.md), [MASTER_PLAYBOOK.md](MASTER_PLAYBOOK.md) and [ROUTES.md](ROUTES.md). Load the relevant route and current policy on demand. [WHY_THIS_PLAYBOOK_EXISTS.md](WHY_THIS_PLAYBOOK_EXISTS.md) is for adoption, not every task. [DEPLOYMENT.md](DEPLOYMENT.md) covers capability, setup and recovery; [RECORDS.md](RECORDS.md) defines interface and record contracts; [SCORECARD.md](SCORECARD.md) defines outcomes; [CONFIG.template.json](CONFIG.template.json) and [RECORDS.template.json](RECORDS.template.json) are inert examples. [VALIDATION.md](VALIDATION.md), [UPSTREAM.md](UPSTREAM.md) and [CHANGELOG.md](CHANGELOG.md) are review evidence. The common contract pin is in [COMMON_PIN.md](COMMON_PIN.md); the contract itself is not bundled. Verify MANIFEST.sha256 from package root with sha256sum -c MANIFEST.sha256 (macOS: shasum -a 256 -c MANIFEST.sha256); run node reference_checks.js. No installation, connectors or live credentials are included.

This checks the playbook's own files. To check the recipe files in the ZIP too, run `grep '  recipes/' SOURCE.txt | sed 's/^ *//' | shasum -a 256 -c -` (Linux: end with `sha256sum -c -`).

## What is in this package
- **Rules and control:** CORE_RULES.md (mandatory), MASTER_PLAYBOOK.md (roles, authority and risk, work engine, commitment protocol, improvement), ROUTES.md (O01 to O14, each with a Templates line, plus inventory and matching invariants), RECORDS.md and RECORDS.template.json (interfaces and records), SCORECARD.md (measures), CONFIG.template.json (inert).
- **Roles:** AGENTS/, installable files for the Ops Lead, planning, procurement, inventory and fulfilment, service and field, a small-team pooled specialist, Devil's Advocate, verifier and executor, plus human and other-function role cards (AGENTS/README.md).
- **Set-up:** BOOTSTRAP/FIRST_HOUR.md (thirteen owner questions with safe defaults: what is sold, fulfilment model, suppliers, systems, standing purchasing authority, Quality owner, safety), then DEPLOYMENT.md.
- **Practitioner templates:** templates/, sixteen artefacts (SOP meta-template usable by every function, supplier onboarding and due diligence, supplier scorecard, capacity plan and ATP check, order-to-delivery procedure and exception log, business continuity plan, cost-to-serve calculator, stock count procedure, sales and operations review, installation readiness and proof, cross-border and site transfer, health and safety file, equipment and maintenance register, workplace and office routine, and for the manufacturing module the contract manufacturer file and design-to-cost review), each with a worked example for the fictional company Fernhill (templates/README.md). Templates grant no authority.
- **Evidence and housekeeping:** VALIDATION.md, reference_checks.js, UPSTREAM.md, WHY_THIS_PLAYBOOK_EXISTS.md, COMMON_PIN.md (common architecture pin), CHANGELOG.md, MANIFEST.sha256 (excludes itself).

## Reading order
1. Always: START_HERE.md and CORE_RULES.md.
2. Then your role file in AGENTS/ (the Ops Lead also reads MASTER_PLAYBOOK.md and, on a new installation, BOOTSTRAP/FIRST_HOUR.md).
3. On demand: the route for the task in ROUTES.md and the template its Templates line names; RECORDS.md for any handoff or commitment. Do not load every template.

## Recipes in this playbook

A recipe is a step-by-step procedure that several playbooks share. The release ZIP holds an unchanged copy of each one below, in `recipes/` beside this file. **All of them are drafts, and no independent check of them is recorded yet. Prepare and show, and stop before any effect.** Being in this release approves none of them.

| Recipe | Use it when | Version and status | In the ZIP | Use it for |
|---|---|---|---|---|
| [brief-and-scope](../../recipes/brief-and-scope/RECIPE.md) | Someone commissions work and it needs a one-page brief | v0.2.0-rc.1, candidate | `recipes/brief-and-scope/RECIPE.md` | Draft only: prepare and show |
| [durable-memory-and-resume](../../recipes/durable-memory-and-resume/RECIPE.md) | An agent must stop, hand over and carry on without losing its place | v0.3.0-rc.1, candidate | `recipes/durable-memory-and-resume/RECIPE.md` | Draft only: prepare and show |
| [versioning](../../recipes/versioning/RECIPE.md) | You change a document that the business relies on more than once | v0.1.0-rc.1, candidate | `recipes/versioning/RECIPE.md` | Draft only: prepare and show |

The ZIP also has `register-recurring-responsibility` (named by a recipe above; draft only: prepare and show) and the recipe contract, `recipes/recipe-contract/CONTRACT.md`, which holds the rules every recipe follows. `register-recurring-responsibility` names a Scheduler candidate and a defaults catalogue that are not published; the states that its step 6 needs are in its `templates/OCCURRENCE_RECORD.md`.

**Durable memory and resume:** keep a short memory index and resume point with the shared recipe `durable-memory-and-resume` ([`recipes/durable-memory-and-resume/`](../../recipes/durable-memory-and-resume/RECIPE.md)). Memory is a hint, never authority.

**Briefs and scoping (optional reference):** where it helps, the shared recipe `brief-and-scope` ([`recipes/brief-and-scope/`](../../recipes/brief-and-scope/RECIPE.md)) turns a commissioned request into a one-page brief, and a functional spec only where the work needs one. It adds no gate, step or requirement to this playbook and grants no authority.

**Versioning:** this playbook and the documents you build with it (SOPs, processes, policies, templates) follow one scheme, MAJOR.MINOR.PATCH, with drafts marked `-rc.N`; see the shared [versioning recipe](../../recipes/versioning/RECIPE.md) and [`core/VERSIONING.md`](https://github.com/krystianzajac/business-os/blob/operations-v1.0.0/core/VERSIONING.md).
