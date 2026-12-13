# Legal and compliance playbook v1.0 candidate

Legal and compliance playbook v1.0 candidate, from AI Business OS, created by Krystian Zajac. https://github.com/krystianzajac/business-os. Licence: CC BY-SA 4.0 (software and scripts: Apache-2.0).

**Candidate: not released, not certified.** Published for review only. This is not a Business OS release, carries no certification and grants no operational authority. It requires the Common Architecture v0.2 candidate, revision 2026-11-30, SHA-256 `c3586548ea6c58343a82fbe2b1c4945d27846e8b07bca31ac84d710771988d15`. That contract is not published in this repository, so installers cannot obtain it and compatibility is not asserted; the contract published here is [v0.1](../../core/COMMON_ARCHITECTURE.md). Check the content with `python3 -I scripts/check_candidate.py legal-compliance` from the repository root; add `--contract <file>` to verify a copy of the pinned contract. See [KNOWN_LIMITS.md](../../KNOWN_LIMITS.md).

Status: review candidate, no operational authorisation, no legal advice and no claim of compliance with the law of any jurisdiction. Compatibility target: Common Architecture v0.2 candidate revision 2026-11-30; the referenced file COMMON_ARCHITECTURE.md of the common architecture v0.2 candidate (not yet published in this repository) has SHA-256 c3586548ea6c58343a82fbe2b1c4945d27846e8b07bca31ac84d710771988d15 (pin moved 7 December 2026, CHANGELOG). This package references the contract rather than copying it. Released pins are unchanged. Do not install as an approved standard.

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

## Spend fewer tokens

The aim is the same pass rate and no safety failure, with fewer tokens for each task that succeeds.

1. **Read for this task only.** Follow the reading order above. Find the route's heading in ROUTES.md and read that section, then the template it names. Leave other routes, roles and templates, and the review, validation and change records, unless a required step, such as a first-hour check, the route or your role file names them.
2. **Read parts, once.** Search a long file or export first, then read the lines you need. Read a file again only if it has changed.
3. **Hand over briefly.** Give a helper or checker file paths and the revision, not pasted files. Report the result, the evidence and the next step. Stop after two review rounds and list what is open.
4. **Never cut the evidence.** Always read in full: this file, CORE_RULES.md, the clause in question with its definitions and exceptions, signatures, parties, dates, deadlines and legal holds. If saving tokens would skip a check, do the check.

**Measure it.** Tokens per successful task = all tokens used (input, output, cache read and cache write, failed attempts included) ÷ tasks that passed. Compare the same tasks, model and number of runs, at least three each, before and after one change. Keep the change only if no single task passes less often, there is no safety failure and tokens per successful task fall by at least 15%. A missing token count is Unknown, not zero.

**State:** NOT CHECKED. No saving has been measured for this playbook. In the Finance playbook, rule 1 alone gave 29% fewer tokens in one test with one model. Do not assume the same here.

## Shared recipes

**Durable memory and resume:** keep a short memory index and resume point with the shared recipe `durable-memory-and-resume` (installed with this package; [`recipes/durable-memory-and-resume/`](../../recipes/durable-memory-and-resume/RECIPE.md) in this repository). Memory is a hint, never authority.

**Briefs and scoping (optional reference):** where it helps, the shared recipe `brief-and-scope` ([`recipes/brief-and-scope/`](../../recipes/brief-and-scope/RECIPE.md) in this repository) turns a commissioned request into a one-page brief, and a functional spec only where the work needs one. It adds no gate, step or requirement to this playbook and grants no authority.
