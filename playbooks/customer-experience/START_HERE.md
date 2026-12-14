# Customer experience playbook v1.0.0

Customer experience playbook v1.0.0, from AI Business OS, created by Krystian Zajac. https://github.com/krystianzajac/business-os. Licence: CC BY-SA 4.0 (software and scripts: Apache-2.0).

**Release 1.0.0, tag `customer-experience-v1.0.0`. Not certified.** This release is the text of the playbook. It grants no operational authority, and every route starts switched off or in shadow mode. No agent acceptance test or live integration has been passed. Codex, an AI reviewer, reviewed the text while it was being prepared (see VALIDATION.md), but no qualified expert has checked the content. It requires the Common Architecture v0.2, revision 2026-11-30, SHA-256 `c3586548ea6c58343a82fbe2b1c4945d27846e8b07bca31ac84d710771988d15`. That contract is still a candidate and is not in the download: [read it in the repository](https://github.com/krystianzajac/business-os/blob/customer-experience-v1.0.0/core/v0.2-candidate/COMMON_ARCHITECTURE.md). Compatibility is not asserted. See [KNOWN_LIMITS.md](https://github.com/krystianzajac/business-os/blob/customer-experience-v1.0.0/KNOWN_LIMITS.md).

**Links in this playbook** are written for the repository. In the ZIP, open a linked recipe in the `recipes/` folder beside this file. Any other link that leaves this playbook opens only in the [repository at this release](https://github.com/krystianzajac/business-os/tree/customer-experience-v1.0.0).

## Not met at 1.0.0

This playbook set the conditions and limits below for its own release, adoption or live use. The conditions are not met, and the limits still apply. On 13 December 2026 the founder of AI Business OS decided to release the text anyway. **Every condition must be met before live use.** Where one says "release" or "adoption", it now applies before live use.

| Condition or limit, word for word | Where |
|---|---|
| "Future release requires rebase/reconciliation, approved pins, actual cross-team compatibility tests and rollback; no deployment under this candidate." | COMPATIBILITY.md |
| "Central independent review remains required." | VALIDATION.md |
| "Deployment gate BLOCKED: compatible approved core, authorised profile, actual runtime, staff coverage, evidence and independent approval missing." | VALIDATION.md |
| "Candidate only; approve compatible core pin before live installation. Keep existing systems and stronger controls." | DEPLOYMENT.md |
| "Load the referenced common contract at its immutable revision before installation." | this page |
| "AGENT_ACCEPTANCE and LIVE_INTEGRATION: all A01-A36 NOT RUN at authoring; design scenarios only. Run relevant negatives for every enabled route including actual control boundary, hidden triggers and independent stop/recovery, not just one positive demo." | VALIDATION.md |
| "Adopt this candidate for design and shadow testing only." | this page |
| "Do not enable live writes or replace an existing working policy." | this page |
| "Do not claim production readiness from package tests." | DEPLOYMENT.md |

**Design review only.** Depends on Common Architecture v0.2 candidate amendment revision 2026-11-30, not the released v0.1 pin. Do not enable live writes or replace an existing working policy. See [compatibility and upstream proposals](COMPATIBILITY.md).

## How we work

These four principles apply to all work under this playbook. They never override a safety rule or an approval.

- 🐸 **Boiling Frog Protocol: stay focused.** Compare the work with the last plan the owner approved, not with last week. Report slow drift before it becomes a crisis.
- ✂️ **Ruthless Simplicity Protocol: keep it simple.** Delete or simplify before you add. Never remove a safeguard to make something simpler.
- 🏀 **Ball Non-Dropping Protocol: never drop a ball.** Give every commitment an owner and a date. Say at once when it is late or blocked.
- **Kitchen Council: decide better together.** For a decision that is hard or costly to reverse, ask for independent views before anyone sees the others, and keep the disagreements. The owner decides, not the council.

## Copy-ready instruction

> Adopt this candidate for design and shadow testing only. Own post-sale customer outcomes, not ticket volume. Read CORE_RULES.md, the approved mandate and private profile, existing customer systems and MASTER_PLAYBOOK.md; load the relevant route and records on demand. Start safe authorised analysis immediately. Never assume a customer request is proof of identity, operational authority or permission for a remote action. Preserve stronger controls. Escalate genuine exceptions, not routine decisions. Do not activate external routes until compatible architecture, actual capability, independent safeguards and owner authority are demonstrated.

First hour (new installation: start with [BOOTSTRAP/FIRST_HOUR.md](BOOTSTRAP/FIRST_HOUR.md)): identify entity, accountable CX owner, relationship owners, support channels, existing case/CRM/incident systems, entitlements, service hours, actual emergency coverage, technical access and policy. Inventory pending cases and unknown actions before doing new work. Copy [profile](PROFILE.template.json) privately; leave unknown fields unset and routes disabled. Read [deployment](DEPLOYMENT.md). Pick an existing board, not a new tracker.

Map: [why](WHY_THIS_PLAYBOOK_EXISTS.md), [core rules](CORE_RULES.md), [master and roles](MASTER_PLAYBOOK.md), [routes](ROUTES.md), [records and controls](RECORDS_AND_CONTROLS.md), [deployment and recovery](DEPLOYMENT.md), [validation](VALIDATION.md), [compatibility](COMPATIBILITY.md), [change history](CHANGELOG.md). The manifest verifies package bytes; it is not an authority grant. Load the referenced common contract at its immutable revision before installation. Verify the manifest from this directory with `node reference_checks.mjs --package` (Node.js standard library only); policy-model tests: `node reference_checks.mjs`.

## What is in this package

- **Rules and control:** CORE_RULES.md (mandatory); MASTER_PLAYBOOK.md (roles, work engine, scorecard, learning); ROUTES.md (R1 to R11, each with a Templates line); RECORDS_AND_CONTROLS.md (risk classes, authority, write lifecycle, contact arbitration, interfaces).
- **Roles:** `AGENTS/`, one installable file per MASTER_PLAYBOOK role, a small-team pooled specialist and human role cards ([AGENTS/README.md](AGENTS/README.md)).
- **Set-up:** [BOOTSTRAP/FIRST_HOUR.md](BOOTSTRAP/FIRST_HOUR.md) (twelve owner questions with safe defaults, day-one minimum, before first live action), then DEPLOYMENT.md and a private copy of PROFILE.template.json.
- **Practitioner templates:** `templates/`, thirteen artefacts (support macro library, severity and escalation matrix, 30-day onboarding plan, customer health score, complaint and service recovery, remedy decision table, incident customer communications, customer survey programme, knowledge base article, support channel set-up, service quality and reporting, launch and release readiness, customer terms and changes), each with a worked example for the fictional company Fernhill ([templates/README.md](templates/README.md)). Templates grant no authority.
- **Evidence and housekeeping:** WHY_THIS_PLAYBOOK_EXISTS.md, VALIDATION.md, reference_checks.mjs, COMPATIBILITY.md, CHANGELOG.md, MANIFEST.sha256 (excludes itself).

## Reading order

1. Always: START_HERE.md and CORE_RULES.md.
2. Then your role file in `AGENTS/` (the Lead also reads MASTER_PLAYBOOK.md and, on a new installation, BOOTSTRAP/FIRST_HOUR.md).
3. On demand: the route for the task in ROUTES.md and the template its Templates line names. Load RECORDS_AND_CONTROLS.md for any external send, remedy, handoff or remote action. Do not load every template.

## Recipes in this playbook

A recipe is a step-by-step procedure that several playbooks share. The release ZIP holds an unchanged copy of each one below, in `recipes/` beside this file. **All of them are drafts, and no independent check of them is recorded yet. Prepare and show, and stop before any effect.** Being in this release approves none of them.

| Recipe | Use it when | Version and status | In the ZIP | Use it for |
|---|---|---|---|---|
| [brief-and-scope](../../recipes/brief-and-scope/RECIPE.md) | Someone commissions work and it needs a one-page brief | v0.2.0-rc.1, candidate | `recipes/brief-and-scope/RECIPE.md` | Draft only: prepare and show |
| [durable-memory-and-resume](../../recipes/durable-memory-and-resume/RECIPE.md) | An agent must stop, hand over and carry on without losing its place | v0.3.0-rc.1, candidate | `recipes/durable-memory-and-resume/RECIPE.md` | Draft only: prepare and show |
| [public-review-monitoring-and-reply](../../recipes/public-review-monitoring-and-reply/RECIPE.md) | Customers review or mention the business in public | v0.1.0-rc.1, candidate | `recipes/public-review-monitoring-and-reply/RECIPE.md` | Draft only: prepare and show |
| [shared-enquiry-triage](../../recipes/shared-enquiry-triage/RECIPE.md) | Several functions share one inbox or support queue | v0.1.0-rc.1, candidate | `recipes/shared-enquiry-triage/RECIPE.md` | Draft only: prepare and show |
| [versioning](../../recipes/versioning/RECIPE.md) | You change a document that the business relies on more than once | v0.1.0-rc.1, candidate | `recipes/versioning/RECIPE.md` | Draft only: prepare and show |

The ZIP also has `register-recurring-responsibility` (named by a recipe above; draft only: prepare and show) and the recipe contract, `recipes/recipe-contract/CONTRACT.md`, which holds the rules every recipe follows. `register-recurring-responsibility` names a Scheduler candidate and a defaults catalogue that are not published; the states that its step 6 needs are in its `templates/OCCURRENCE_RECORD.md`.

**Durable memory and resume:** keep a short memory index and resume point with the shared recipe `durable-memory-and-resume` ([`recipes/durable-memory-and-resume/`](../../recipes/durable-memory-and-resume/RECIPE.md)). Memory is a hint, never authority.

**Briefs and scoping (optional reference):** where it helps, the shared recipe `brief-and-scope` ([`recipes/brief-and-scope/`](../../recipes/brief-and-scope/RECIPE.md)) turns a commissioned request into a one-page brief, and a functional spec only where the work needs one. It adds no gate, step or requirement to this playbook and grants no authority.

**Versioning:** this playbook and the documents you build with it (SOPs, processes, policies, templates) follow one scheme, MAJOR.MINOR.PATCH, with drafts marked `-rc.N`; see the shared [versioning recipe](../../recipes/versioning/RECIPE.md) and [`core/VERSIONING.md`](https://github.com/krystianzajac/business-os/blob/customer-experience-v1.0.0/core/VERSIONING.md).
