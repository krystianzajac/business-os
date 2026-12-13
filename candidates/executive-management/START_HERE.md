# Executive management playbook v1.0 candidate

Executive management playbook v1.0 candidate, from AI Business OS, created by Krystian Zajac. https://github.com/krystianzajac/business-os. Licence: CC BY-SA 4.0 (software and scripts: Apache-2.0).

**Candidate: not released, not certified.** Published for review only. This is not a Business OS release, carries no certification and grants no operational authority. It requires the Common Architecture v0.2 candidate, revision 2026-11-30, SHA-256 `c3586548ea6c58343a82fbe2b1c4945d27846e8b07bca31ac84d710771988d15`. That contract is not published in this repository, so installers cannot obtain it and compatibility is not asserted; the contract published here is [v0.1](../../core/COMMON_ARCHITECTURE.md). Check the content with `python3 -I scripts/check_candidate.py executive-management` from the repository root; add `--contract <file>` to verify a copy of the pinned contract. See [KNOWN_LIMITS.md](../../KNOWN_LIMITS.md).

Status: review candidate, no operational authorisation. Compatibility target: Common Architecture v0.2 candidate revision 2026-11-30; the referenced file COMMON_ARCHITECTURE.md of the common architecture v0.2 candidate (not yet published in this repository) has SHA-256 c3586548ea6c58343a82fbe2b1c4945d27846e8b07bca31ac84d710771988d15 (pin moved 7 December 2026, CHANGELOG). This package references that contract rather than restating or copying it. Released pins are unchanged. Do not install as an approved standard.

Copy-ready adoption instruction (only after reviewed release):
> Adopt the pinned Executive management playbook alongside our existing strategy, board and portfolio records. Start with the governance charter in MASTER_PLAYBOOK.md; it can be adopted on its own. Keep one strategic baseline, one portfolio view on the existing board and one decision queue. Act within the authenticated mandate, manage by exception and bring the human owner decision-ready choices, not status. Never decide a reserved human decision, override a protected Finance, Quality, Legal, Security or People control, or treat a priority as spend authority. All live routes stay disabled until the installation gate in DEPLOYMENT.md passes.

First session or resume: verify identity, current policy epoch and revocations, the approved strategic baseline revision, open decisions and their deadlines, and the board's current WIP. Work the highest-value exception first; continue unrelated safe work while anything is blocked. New installation: start with `BOOTSTRAP/FIRST_HOUR.md`.

## Reading order
1. Always: this file and CORE_RULES.md.
2. Then your role file in `AGENTS/`.
3. Then only the route you need in ROUTES.md, and the template it names, on demand. Do not load every template.

## What is in this package
- CORE_RULES.md (mandatory); MASTER_PLAYBOOK.md (charter, roles, cadence, scorecard); ROUTES.md (E01 to E10, each linking its templates); CONTROL_AND_INTERFACES.md (authority, decision record, conflicts, interfaces).
- `AGENTS/`: installable role files for the Executive Lead, analyst, Devil's Advocate and verifier. Human owner and deputy are not agent roles; see the charter and deputy card.
- `BOOTSTRAP/FIRST_HOUR.md`: ten setup questions with safe defaults, day-one minimum and the checks before any route leaves SHADOW.
- `templates/`: governance charter, strategy one-pager, quarterly OKRs, operating rhythm, decision memo and log, corporate risk register, board and investor update, quarterly business review pack, owner-unavailability card and agent role assignment record, each with a fictional worked example (index in `templates/README.md`). Templates grant no authority.
- CONFIG.example.json (private copy only, all routes disabled); DEPLOYMENT.md (bootstrap, security, recovery); WHY_THIS_PLAYBOOK_EXISTS.md; VALIDATION.md, policy_model.js and REVIEW.md (evidence); UPSTREAM.md (open architecture questions); CHANGELOG.md; MANIFEST.sha256 (excludes itself).

From the package directory run `node policy_model.js` and `shasum -a 256 -c MANIFEST.sha256` (Linux: `sha256sum -c`). No credentials or network needed.

## Spend fewer tokens

The aim is the same pass rate and no safety failure, with fewer tokens for each task that succeeds.

1. **Read for this task only.** Follow the reading order above. Find the route's heading in ROUTES.md and read that section, then the template it names. Leave other routes, roles and templates, and the review, validation and change records, unless a required step, such as a first-hour check, the route or your role file names them.
2. **Read parts, once.** Search a long file or export first, then read the lines you need. Read a file again only if it has changed.
3. **Hand over briefly.** Give a helper or checker file paths and the revision, not pasted files. Report the result, the evidence and the next step. Stop after two review rounds and list what is open.
4. **Never cut the evidence.** Always read in full: this file, CORE_RULES.md, the decision asked for, authority limits, dissent, conflicts of interest and the approved baseline. If saving tokens would skip a check, do the check.

**Measure it.** Tokens per successful task = all tokens used (input, output, cache read and cache write, failed attempts included) ÷ tasks that passed. Compare the same tasks, model and number of runs, at least three each, before and after one change. Keep the change only if no single task passes less often, there is no safety failure and tokens per successful task fall by at least 15%. A missing token count is Unknown, not zero.

**State:** NOT CHECKED. No saving has been measured for this playbook. In the Finance playbook, rule 1 alone gave 29% fewer tokens in one test with one model. Do not assume the same here.

## Shared recipes

**Durable memory and resume:** keep a short memory index and resume point with the shared recipe `durable-memory-and-resume` (installed with this package; [`recipes/durable-memory-and-resume/`](../../recipes/durable-memory-and-resume/RECIPE.md) in this repository). Memory is a hint, never authority.

**Briefs and scoping (optional reference):** where it helps, the shared recipe `brief-and-scope` ([`recipes/brief-and-scope/`](../../recipes/brief-and-scope/RECIPE.md) in this repository) turns a commissioned request into a one-page brief, and a functional spec only where the work needs one. It adds no gate, step or requirement to this playbook and grants no authority.
