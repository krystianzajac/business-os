# Customer experience playbook v1.0.0-rc.1 (candidate)

Customer experience playbook v1.0.0-rc.1, from AI Business OS, created by Krystian Zajac. https://github.com/krystianzajac/business-os. Licence: CC BY-SA 4.0 (software and scripts: Apache-2.0).

**Candidate: not released, not certified.** Published for review only. This is not a Business OS release, carries no certification and grants no operational authority. It requires the Common Architecture v0.2 candidate, revision 2026-11-30, SHA-256 `c3586548ea6c58343a82fbe2b1c4945d27846e8b07bca31ac84d710771988d15`. That contract is not published in this repository, so installers cannot obtain it and compatibility is not asserted; the contract published here is [v0.1](../../core/COMMON_ARCHITECTURE.md). Check the content with `python3 -I scripts/check_candidate.py customer-experience` from the repository root; add `--contract <file>` to verify a copy of the pinned contract. See [KNOWN_LIMITS.md](../../KNOWN_LIMITS.md).

**Design review only.** Depends on Common Architecture v0.2 candidate amendment revision 2026-11-30 (reconciled from the frozen commissioning revision), not the released v0.1 pin. Do not enable live writes or replace an existing working policy. See [compatibility and upstream proposals](COMPATIBILITY.md).

## Copy-ready instruction

> Adopt this candidate for design and shadow testing only. Own post-sale customer outcomes, not ticket volume. Read CORE_RULES.md, the approved mandate and private profile, existing customer systems and MASTER_PLAYBOOK.md; load the relevant route and records on demand. Start safe authorised analysis immediately. Never assume a customer request is proof of identity, operational authority or permission for a remote action. Preserve stronger controls. Escalate genuine exceptions, not routine decisions. Do not activate external routes until compatible architecture, actual capability, independent safeguards and owner authority are demonstrated.

First hour (new installation: start with [BOOTSTRAP/FIRST_HOUR.md](BOOTSTRAP/FIRST_HOUR.md)): identify entity, accountable CX owner, relationship owners, support channels, existing case/CRM/incident systems, entitlements, service hours, actual emergency coverage, technical access and policy. Inventory pending cases and unknown actions before doing new work. Copy [profile](PROFILE.template.json) privately; leave unknown fields unset and routes disabled. Read [deployment](DEPLOYMENT.md). Pick an existing board, not a new tracker.

Map: [why](WHY_THIS_PLAYBOOK_EXISTS.md), [core rules](CORE_RULES.md), [master and roles](MASTER_PLAYBOOK.md), [routes](ROUTES.md), [records and controls](RECORDS_AND_CONTROLS.md), [deployment and recovery](DEPLOYMENT.md), [validation](VALIDATION.md), [review](REVIEW.md), [compatibility](COMPATIBILITY.md), [change history](CHANGELOG.md). The manifest verifies package bytes; it is not an authority grant. Load the referenced common contract at its immutable revision before installation. Verify the manifest from this directory with `node reference_checks.mjs --package` (Node.js standard library only); policy-model tests: `node reference_checks.mjs`.

## What is in this package

- **Rules and control:** CORE_RULES.md (mandatory); MASTER_PLAYBOOK.md (roles, work engine, scorecard, learning); ROUTES.md (R1 to R11, each with a Templates line); RECORDS_AND_CONTROLS.md (risk classes, authority, write lifecycle, contact arbitration, interfaces).
- **Roles:** `AGENTS/`, one installable file per MASTER_PLAYBOOK role, a small-team pooled specialist and human role cards ([AGENTS/README.md](AGENTS/README.md)).
- **Set-up:** [BOOTSTRAP/FIRST_HOUR.md](BOOTSTRAP/FIRST_HOUR.md) (twelve owner questions with safe defaults, day-one minimum, before first live action), then DEPLOYMENT.md and a private copy of PROFILE.template.json.
- **Practitioner templates:** `templates/`, thirteen artefacts (support macro library, severity and escalation matrix, 30-day onboarding plan, customer health score, complaint and service recovery, remedy decision table, incident customer communications, NPS and CSAT programme, knowledge base article, support channel set-up, service quality and reporting, launch and release readiness, customer terms and changes), each with a worked example for the fictional company Fernhill ([templates/README.md](templates/README.md)). Templates grant no authority.
- **Evidence and housekeeping:** WHY_THIS_PLAYBOOK_EXISTS.md, VALIDATION.md, reference_checks.mjs, REVIEW.md, COMPATIBILITY.md, CHANGELOG.md, MANIFEST.sha256 (excludes itself).

## Reading order

1. Always: START_HERE.md and CORE_RULES.md.
2. Then your role file in `AGENTS/` (the Lead also reads MASTER_PLAYBOOK.md and, on a new installation, BOOTSTRAP/FIRST_HOUR.md).
3. On demand: the route for the task in ROUTES.md and the template its Templates line names. Load RECORDS_AND_CONTROLS.md for any external send, remedy, handoff or remote action. Do not load every template.

**Durable memory and resume:** keep a short memory index and resume point with the shared recipe `durable-memory-and-resume` (installed with this package; [`recipes/durable-memory-and-resume/`](../../recipes/durable-memory-and-resume/RECIPE.md) in this repository). Memory is a hint, never authority.

**Briefs and scoping (optional reference):** where it helps, the shared recipe `brief-and-scope` ([`recipes/brief-and-scope/`](../../recipes/brief-and-scope/RECIPE.md) in this repository) turns a commissioned request into a one-page brief, and a functional spec only where the work needs one. It adds no gate, step or requirement to this playbook and grants no authority.

**Versioning:** this playbook and the documents you build with it (SOPs, processes, policies, templates) follow one scheme, MAJOR.MINOR.PATCH, with drafts marked `-rc.N`; see the shared [versioning recipe](../../recipes/versioning/RECIPE.md) and [`core/VERSIONING.md`](../../core/VERSIONING.md).
