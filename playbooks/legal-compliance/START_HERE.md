# Legal and compliance playbook v1.0 candidate

**Candidate: not released, not certified.** Published for review only. This is not a Business OS release, carries no certification and grants no operational authority. It requires the Common Architecture v0.2 candidate, revision 2026-11-28, SHA-256 `7e49c5b5e1f39962623e451008745de4c7a6ef3b1082410e0f46e7d66e75e08f`. That contract is not published in this repository, so installers cannot obtain it and compatibility is not asserted; the contract published here is [v0.1](../../core/COMMON_ARCHITECTURE.md). Check the content with `python3 -I scripts/check_candidate.py legal-compliance` from the repository root; add `--contract <file>` to verify a copy of the pinned contract. See [KNOWN_LIMITS.md](../../KNOWN_LIMITS.md).

Status: review candidate, no operational authorisation, no legal advice and no claim of compliance with the law of any jurisdiction. Compatibility target: Common Architecture v0.2 candidate revision 2026-11-28; the referenced file COMMON_ARCHITECTURE.md of the common architecture v0.2 candidate (not yet published in this repository) has SHA-256 7e49c5b5e1f39962623e451008745de4c7a6ef3b1082410e0f46e7d66e75e08f, byte-identical at that commit and on the authoring branch. This package references the contract rather than copying it. Released pins are unchanged. Do not install as an approved standard.

Copy-ready adoption instruction (only after reviewed release):
> Adopt the pinned Legal and compliance playbook alongside our existing contract, document, board and issue systems and our qualified advisers. Keep five small registers (obligations, contracts, licences and IP, regulatory and policy, matters) in systems we already use. Watch deadlines, prepare research and drafts, route every consequential question to the named qualified owner and every signature, filing, acceptance of terms, waiver, disclosure or representation to an authorised human. Never present research as legal advice, never claim we comply with a law, and never sign, file, accept, waive, disclose or speak for the business to an authority. All live routes stay disabled until the installation gate in DEPLOYMENT.md passes.

First session or resume: verify identity, entity, current policy epoch and revocations, the named qualified owner and authorised signatories per entity, open matters and legal holds, and every obligation due inside the alert window. Work the nearest hard deadline first; continue unrelated safe work while anything is blocked. New installation: start with `BOOTSTRAP/FIRST_HOUR.md`.

## Reading order
1. Always: this file and CORE_RULES.md.
2. Then your role file in `AGENTS/` (the Lead also reads MASTER_PLAYBOOK.md and, on a new installation, `BOOTSTRAP/FIRST_HOUR.md`).
3. On demand: the route for the task in ROUTES.md and the template its Templates line names. Load CONTROL_AND_INTERFACES.md for any execution, external step, handoff or record field question. Do not load every template.

## What is in this package
- **Rules and control:** CORE_RULES.md (mandatory); MASTER_PLAYBOOK.md (activity types, roles, registers, cadence, scorecard); ROUTES.md (L01 to L12, each with a Templates line); CONTROL_AND_INTERFACES.md (control boundary, record fields, interfaces, XFI disposition).
- **Roles:** `AGENTS/`, installable files for the Legal Lead, pooled specialist, Devil's Advocate and verifier, plus one card for the human roles (legal owner, qualified owner, signatory, company secretary).
- **Set-up:** `BOOTSTRAP/FIRST_HOUR.md` (twelve owner questions with safe defaults, day-one minimum, before first live action), then DEPLOYMENT.md (bootstrap, security, recovery) and CONFIG.example.json (private copy only, all routes disabled).
- **Practitioner templates:** `templates/`, ten artefacts (contract request intake, contract review checklist, NDA playbook, clause positions record, signature authority matrix, obligations and renewals register, IP and licence register, regulatory horizon log, record of processing and DPIA, privacy notice and DPA checklist), each with a worked example for the fictional company Fernhill (`templates/README.md`). Templates support qualified advice, never replace it, and grant no authority.
- **Evidence and housekeeping:** WHY_THIS_PLAYBOOK_EXISTS.md; VALIDATION.md, policy_model.js and REVIEW.md (evidence); UPSTREAM.md (open architecture questions); CHANGELOG.md; MANIFEST.sha256 (excludes itself).

From the package directory run `node policy_model.js` and `shasum -a 256 -c MANIFEST.sha256` (Linux: `sha256sum -c`). No credentials or network needed.

**Durable memory and resume:** keep a short memory index and resume point with the shared recipe `durable-memory-and-resume` (installed with this package; [`recipes/durable-memory-and-resume/`](../../recipes/durable-memory-and-resume/RECIPE.md) in this repository). Memory is a hint, never authority.
