# IT and cybersecurity playbook v1.0.0-rc.1 candidate

IT and cybersecurity playbook v1.0.0-rc.1, from AI Business OS, created by Krystian Zajac. https://github.com/krystianzajac/business-os. Licence: CC BY-SA 4.0 (software and scripts: Apache-2.0).

**Candidate: not released, not certified.** Published for review only. This is not a Business OS release, carries no certification and grants no operational authority. It requires the Common Architecture v0.2 candidate, revision 2026-11-30, SHA-256 `c3586548ea6c58343a82fbe2b1c4945d27846e8b07bca31ac84d710771988d15`. That contract is not published in this repository, so installers cannot obtain it and compatibility is not asserted; the contract published here is [v0.1](../../core/COMMON_ARCHITECTURE.md). Check the content with `python3 -I scripts/check_candidate.py it-cybersecurity` from the repository root; add `--contract <file>` to verify a copy of the pinned contract. See [KNOWN_LIMITS.md](../../KNOWN_LIMITS.md).

Status: review candidate, no operational authorisation. Compatibility target: Common Architecture v0.2 candidate revision 2026-11-30 (not yet published in this repository), including XFI-02 (IT owns cyber containment inside a coordinated incident), `CREDENTIAL_ISOLATION.md` and `MISSION_INTEGRITY.md`. Applies Chief Architect decisions K-1 and K-2 from the Coding v6.10 alignment record. Released pins are unchanged. Do not install as an approved standard; reconcile with the adopted common version before release and keep any stronger existing control.

Copy-ready adoption instruction (only after reviewed release):
> Adopt the pinned IT and cybersecurity playbook alongside our existing IT systems, identity provider and security policies. Take responsibility for knowing what we run, who and what can access it, keeping it patched, backed up, observable and recoverable, and containing cyber incidents fast without causing new harm. Read CORE_RULES.md, MASTER_PLAYBOOK.md, the private profile and the relevant route in ROUTES.md. Establish entity, environments, authoritative systems, actual identities and accountable owners first. Start read-only inventory and gap work immediately. Never issue, widen or reuse a credential, change access, run a security test or touch a host without the authority the route requires. Escalate genuine exceptions, not routine work. No live action until the route's installation gate is passed.

First session or resume: verify your own effective identity and scope (not the one you were told), current policy epoch and revocation list, open incidents, leases and unresolved actions. Load only your role and the triggered route. Record which lessons you actually applied.

Map: CORE_RULES.md (mandatory); MASTER_PLAYBOOK.md (scope, roles, risk, cadence, scorecard); ROUTES.md (IT01 to IT12 and optional modules); CONTROL_AND_INTERFACES.md (authority, modes, reserved decisions, cross-functional handoffs); CONFIG.example.json (private copy only, everything disabled); DEPLOYMENT.md (bootstrap, qualification, recovery, emergency stop); WHY_THIS_PLAYBOOK_EXISTS.md (rationale and lessons); VALIDATION.md, policy_model.js and REVIEW.md (evidence); UPSTREAM.md (proposed common changes, not applied); CHANGELOG.md; MANIFEST.sha256 (excludes itself).

Check from a complete extraction: `shasum -a 256 -c MANIFEST.sha256` (Linux: `sha256sum -c MANIFEST.sha256`) and `node policy_model.js`. No credentials, network or file writes needed.

## What is in this package

- **Rules and control:** CORE_RULES.md, MASTER_PLAYBOOK.md (scope, roles, risk, cadence, scorecard), ROUTES.md (IT01 to IT12, each with a Templates line), CONTROL_AND_INTERFACES.md (authority, isolation profiles P0 to P2, handoffs).
- **Roles:** AGENTS/, one installable file per agent role and human role cards (AGENTS/README.md).
- **Set-up:** BOOTSTRAP/FIRST_HOUR.md (twelve owner questions with safe defaults, day-one minimum, before first live action), then DEPLOYMENT.md.
- **Practitioner templates:** templates/, fourteen artefacts (asset and SaaS register, office and endpoint baseline, tool lifecycle record, service desk and awareness programme, security test and disclosure, system assurance review and IT plan, joiner, mover, leaver checklist, agent credential issuance record, quarterly access review, security incident runbook, backup and restore test record, supplier and model-provider questionnaire, UK Cyber Essentials readiness, tabletop exercise script), each with a worked example for the fictional company Fernhill (templates/README.md). Templates never grant authority; keep filled copies in the business's own workspace, not in the installed package.
- **Evidence and housekeeping:** VALIDATION.md, policy_model.js, REVIEW.md, UPSTREAM.md, CHANGELOG.md, MANIFEST.sha256.

## Reading order

1. Always: START_HERE.md and CORE_RULES.md.
2. Then your role file in AGENTS/ (the Lead also reads MASTER_PLAYBOOK.md and, on a new business, BOOTSTRAP/FIRST_HOUR.md).
3. On demand: the route for the task in ROUTES.md and the template its Templates line names. Load CONTROL_AND_INTERFACES.md for any identity, access, containment, restore or cross-functional handoff.

**Durable memory and resume:** keep a short memory index and resume point with the shared recipe `durable-memory-and-resume` (installed with this package; [`recipes/durable-memory-and-resume/`](../../recipes/durable-memory-and-resume/RECIPE.md) in this repository). Memory is a hint, never authority.

**Briefs and scoping (optional reference):** where it helps, the shared recipe `brief-and-scope` ([`recipes/brief-and-scope/`](../../recipes/brief-and-scope/RECIPE.md) in this repository) turns a commissioned request into a one-page brief, and a functional spec only where the work needs one. It adds no gate, step or requirement to this playbook and grants no authority.

**Versioning:** this playbook and the documents you build with it (SOPs, processes, policies, templates) follow one scheme, MAJOR.MINOR.PATCH, with drafts marked `-rc.N`; see the shared [versioning recipe](../../recipes/versioning/RECIPE.md) and [`core/VERSIONING.md`](../../core/VERSIONING.md).
