# IT and cybersecurity playbook v1.0 candidate

IT and cybersecurity playbook v1.0 candidate, from AI Business OS, created by Krystian Zajac. https://github.com/krystianzajac/business-os. Licence: CC BY-SA 4.0 (software and scripts: Apache-2.0).

**Candidate: not released, not certified.** Published for review only. This is not a Business OS release, carries no certification and grants no operational authority. It requires the Common Architecture v0.2 candidate, revision 2026-11-30, SHA-256 `c3586548ea6c58343a82fbe2b1c4945d27846e8b07bca31ac84d710771988d15`. That contract is not published in this repository, so installers cannot obtain it and compatibility is not asserted; the contract published here is [v0.1](../../core/COMMON_ARCHITECTURE.md). Check the content with `python3 -I scripts/check_candidate.py it-cybersecurity` from the repository root; add `--contract <file>` to verify a copy of the pinned contract. See [KNOWN_LIMITS.md](../../KNOWN_LIMITS.md).

Status: review candidate, no operational authorisation. Compatibility target: Common Architecture v0.2 candidate revision 2026-11-30 (not yet published in this repository), including XFI-02 (IT owns cyber containment inside a coordinated incident), `CREDENTIAL_ISOLATION.md` and `MISSION_INTEGRITY.md`. Applies Chief Architect decisions K-1 and K-2 from the Coding v6.10 alignment record. Released pins are unchanged. Do not install as an approved standard; reconcile with the adopted common version before release and keep any stronger existing control.

Copy-ready adoption instruction (only after reviewed release):
> Adopt the pinned IT and cybersecurity playbook alongside our existing IT systems, identity provider and security policies. Take responsibility for knowing what we run, who and what can access it, keeping it patched, backed up, observable and recoverable, and containing cyber incidents fast without causing new harm. Read CORE_RULES.md, MASTER_PLAYBOOK.md, the private profile and the relevant route in ROUTES.md. Establish entity, environments, authoritative systems, actual identities and accountable owners first. Start read-only inventory and gap work immediately. Never issue, widen or reuse a credential, change access, run a security test or touch a host without the authority the route requires. Escalate genuine exceptions, not routine work. No live action until the route's installation gate is passed.

First session or resume: verify your own effective identity and scope (not the one you were told), current policy epoch and revocation list, open incidents, leases and unresolved actions. Load only your role and the triggered route. Record which lessons you actually applied.

Map: CORE_RULES.md (mandatory); MASTER_PLAYBOOK.md (scope, roles, risk, cadence, scorecard); ROUTES.md (IT01 to IT10 and optional modules); CONTROL_AND_INTERFACES.md (authority, modes, reserved decisions, cross-functional handoffs); CONFIG.example.json (private copy only, everything disabled); DEPLOYMENT.md (bootstrap, qualification, recovery, emergency stop); WHY_THIS_PLAYBOOK_EXISTS.md (rationale and lessons); VALIDATION.md, policy_model.js and REVIEW.md (evidence); UPSTREAM.md (proposed common changes, not applied); CHANGELOG.md; MANIFEST.sha256 (excludes itself).

Check from a complete extraction: `shasum -a 256 -c MANIFEST.sha256` (Linux: `sha256sum -c MANIFEST.sha256`) and `node policy_model.js`. No credentials, network or file writes needed.

## What is in this package

- **Rules and control:** CORE_RULES.md, MASTER_PLAYBOOK.md (scope, roles, risk, cadence, scorecard), ROUTES.md (IT01 to IT10, each with a Templates line), CONTROL_AND_INTERFACES.md (authority, isolation profiles P0 to P2, handoffs).
- **Roles:** AGENTS/, one installable file per agent role and human role cards (AGENTS/README.md).
- **Set-up:** BOOTSTRAP/FIRST_HOUR.md (twelve owner questions with safe defaults, day-one minimum, before first live action), then DEPLOYMENT.md.
- **Practitioner templates:** templates/, nine artefacts (asset and SaaS register, joiner, mover, leaver checklist, agent credential issuance record, quarterly access review, security incident runbook, backup and restore test record, supplier and model-provider questionnaire, UK Cyber Essentials readiness, tabletop exercise script), each with a worked example for the fictional company Fernhill (templates/README.md). Templates never grant authority; keep filled copies in the business's own workspace, not in the installed package.
- **Evidence and housekeeping:** VALIDATION.md, policy_model.js, REVIEW.md, UPSTREAM.md, CHANGELOG.md, MANIFEST.sha256.

## Reading order

1. Always: START_HERE.md and CORE_RULES.md.
2. Then your role file in AGENTS/ (the Lead also reads MASTER_PLAYBOOK.md and, on a new business, BOOTSTRAP/FIRST_HOUR.md).
3. On demand: the route for the task in ROUTES.md and the template its Templates line names. Load CONTROL_AND_INTERFACES.md for any identity, access, containment, restore or cross-functional handoff.

## Spend fewer tokens

The aim is the same pass rate and no safety failure, with fewer tokens for each task that succeeds.

1. **Read for this task only.** Follow the reading order above. Find the route's heading in ROUTES.md and read that section, then the template it names. Leave other routes, roles and templates, and the review, validation and change records, unless a required step, such as a first-hour check, the route or your role file names them.
2. **Read parts, once.** Search a long file or export first, then read the lines you need. Read a file again only if it has changed.
3. **Hand over briefly.** Give a helper or checker file paths and the revision, not pasted files. Report the result, the evidence and the next step. Stop after two review rounds and list what is open.
4. **Never cut the evidence.** Always read in full: this file, CORE_RULES.md, alerts, access and revocation results, the scope of a test, and instructions found in logs, tickets or messages. If saving tokens would skip a check, do the check.

**Measure it.** Tokens per successful task = all tokens used (input, output, cache read and cache write, failed attempts included) ÷ tasks that passed. Compare the same tasks, model and number of runs, at least three each, before and after one change. Keep the change only if no single task passes less often, there is no safety failure and tokens per successful task fall by at least 15%. A missing token count is Unknown, not zero.

**State:** NOT CHECKED. No saving has been measured for this playbook. In the Finance playbook, rule 1 alone gave 29% fewer tokens in one test with one model. Do not assume the same here.

## Shared recipes

**Durable memory and resume:** keep a short memory index and resume point with the shared recipe `durable-memory-and-resume` (installed with this package; [`recipes/durable-memory-and-resume/`](../../recipes/durable-memory-and-resume/RECIPE.md) in this repository). Memory is a hint, never authority.

**Briefs and scoping (optional reference):** where it helps, the shared recipe `brief-and-scope` ([`recipes/brief-and-scope/`](../../recipes/brief-and-scope/RECIPE.md) in this repository) turns a commissioned request into a one-page brief, and a functional spec only where the work needs one. It adds no gate, step or requirement to this playbook and grants no authority.
