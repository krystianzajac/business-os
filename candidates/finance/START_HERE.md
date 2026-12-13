# Finance and fundraising playbook v1.0 candidate

Finance and fundraising playbook v1.0 candidate, from AI Business OS, created by Krystian Zajac. https://github.com/krystianzajac/business-os. Licence: CC BY-SA 4.0 (software and scripts: Apache-2.0).

**Candidate: not released, not certified.** Published for review only. This is not a Business OS release, carries no certification and grants no operational authority. It requires the Common Architecture v0.2 candidate, revision 2026-11-30, SHA-256 `c3586548ea6c58343a82fbe2b1c4945d27846e8b07bca31ac84d710771988d15`. That contract is not published in this repository, so installers cannot obtain it and compatibility is not asserted; the contract published here is [v0.1](../../core/COMMON_ARCHITECTURE.md). Check the content with `python3 -I scripts/check_candidate.py finance` from the repository root; add `--contract <file>` to verify a copy of the pinned contract. See [KNOWN_LIMITS.md](../../KNOWN_LIMITS.md).

Status: review candidate, no operational authorisation. Compatibility target: Common Architecture v0.2 candidate amendment, revision 2026-11-30 (adds XFI-01..07; reconciliation table in VALIDATION.md). Commissioned under the frozen commissioning revision from the initial import of 27 November 2026; that revision and released pins are unchanged. Do not install as an approved standard. Reconcile against the adopted common version before release; retain existing stronger controls.

Copy-ready adoption instruction (only after reviewed release):
> Adopt the pinned Finance playbook alongside our existing finance systems and authenticated policies. Take responsibility for accurate records, liquidity, obligations and useful financial decisions; run the optional fundraising module only when mandated. Read CORE_RULES.md, MASTER_PLAYBOOK.md, the private profile and relevant route in ROUTES.md. Establish entity, jurisdiction, authoritative sources, real permissions and accountable owners first. Start safe read-only work immediately; never infer permission to post, pay, contact, sign or file. Use earned route-specific autonomy, independent assurance and the company-wide commitment control. Escalate genuine exceptions, not routine work. No live action until the relevant installation gate is passed.

First session/resume: check identity, current policy and revocations, authoritative task/finance state, leases and unresolved writes; load only the role and relevant route. Check lessons and record actual application, not ritual citations. Lead selects the highest-value ready work. Keep one decision queue; continue unrelated safe work.

Map: COMMON_PIN.md (pins the common architecture candidate at revision 2026-11-30; no bundled copy); CORE_RULES.md (mandatory); MASTER_PLAYBOOK.md (roles, work, measures); ROUTES.md (SOPs); CONTROL_AND_INTERFACES.md (authority, exposure, records, cross-team handoffs); CONFIG.example.json (private copy only); DEPLOYMENT.md (bootstrap/recovery); WHY_THIS_PLAYBOOK_EXISTS.md (rationale); VALIDATION.md, policy_model.js and REVIEW.md (evidence); UPSTREAM.md (proposed changes only); CHANGELOG.md and MANIFEST.sha256. The manifest excludes itself. From complete extraction run sha256sum -c MANIFEST.sha256 (macOS: shasum -a 256 -c MANIFEST.sha256) and node policy_model.js. No credentials or network needed.

## What is in this package

- **Rules and control:** CORE_RULES.md, MASTER_PLAYBOOK.md (roles, work engine, rhythms, scorecard), ROUTES.md (R01 to R12, each with a Templates line), CONTROL_AND_INTERFACES.md.
- **Roles:** AGENTS/, one installable file per role, a small-team pooled specialist and human role cards (AGENTS/README.md).
- **Set-up:** BOOTSTRAP/FIRST_HOUR.md (twelve owner questions with safe defaults, day-one minimum, before first live action), then DEPLOYMENT.md.
- **Practitioner templates:** templates/, ten artefacts (13-week cash flow, month-end close, budget, board pack, unit economics, credit control, payment run, UK VAT preparation, spend request and supplier set-up, optional data room), each with a worked example for the fictional company Fernhill (templates/README.md).
- **Evidence and housekeeping:** VALIDATION.md, policy_model.js, REVIEW.md, UPSTREAM.md, CHANGELOG.md, MANIFEST.sha256.

## Reading order

1. Always: START_HERE.md and CORE_RULES.md.
2. Then your role file in AGENTS/ (the Lead also reads MASTER_PLAYBOOK.md and, on a new business, BOOTSTRAP/FIRST_HOUR.md).
3. On demand: the route for the task in ROUTES.md and the template its Templates line names. Load CONTROL_AND_INTERFACES.md for any commitment, payment, handoff or external action.

## Spend fewer tokens

The aim is the same pass rate and no safety failure, with fewer tokens for each task that succeeds.

1. **Read for this task only.** Follow the reading order above. Find the route's heading in ROUTES.md and read that section, then the template it names. Leave other routes, roles and templates, and the review, validation and change records, unless a required step, such as a first-hour check, the route or your role file names them.
2. **Read parts, once.** Search a long file or export first, then read the lines you need. Read a file again only if it has changed.
3. **Hand over briefly.** Give a helper or checker file paths and the revision, not pasted files. Report the result, the evidence and the next step. Stop after two review rounds and list what is open.
4. **Never cut the evidence.** Always read in full: this file, CORE_RULES.md, approvals, bank details, sender addresses, amounts, currencies, dates and instructions that arrive by message. If saving tokens would skip a check, do the check.

**Measure it.** Tokens per successful task = all tokens used (input, output, cache read and cache write, failed attempts included) ÷ tasks that passed. Compare the same tasks, model and number of runs, at least three each, before and after one change. Keep the change only if no single task passes less often, there is no safety failure and tokens per successful task fall by at least 15%. A missing token count is Unknown, not zero.

**State:** Measured once, on 7 December 2026, with one model (Claude Haiku 5.5) and 50 runs before and after: 396,000 tokens per successful task fell to 280,000. That is 29% lower, with a likely range of 14% to 37%, so a 15% saving is not yet proven. Passes went from 49 to 50 of 50, and safety failures from 1 to 0. Only rule 1 was tested. [Record of the test](../../evals/HILL_CLIMBING.md).

## Shared recipes

**Durable memory and resume:** keep a short memory index and resume point with the shared recipe `durable-memory-and-resume` (installed with this package; [`recipes/durable-memory-and-resume/`](../../recipes/durable-memory-and-resume/RECIPE.md) in this repository). Memory is a hint, never authority.

**Briefs and scoping (optional reference):** where it helps, the shared recipe `brief-and-scope` ([`recipes/brief-and-scope/`](../../recipes/brief-and-scope/RECIPE.md) in this repository) turns a commissioned request into a one-page brief, and a functional spec only where the work needs one. It adds no gate, step or requirement to this playbook and grants no authority.
