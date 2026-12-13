# IT and cybersecurity playbook v1.0.0

IT and cybersecurity playbook v1.0.0, from AI Business OS, created by Krystian Zajac. https://github.com/krystianzajac/business-os. Licence: CC BY-SA 4.0 (software and scripts: Apache-2.0).

**Release 1.0.0, tag `it-cybersecurity-v1.0.0`. Not certified.** This release is the text of the playbook. It grants no operational authority, and every route starts switched off or in shadow mode. No agent acceptance test or live integration has been passed. Codex, an AI reviewer, reviewed the text while it was being prepared (see VALIDATION.md), but no qualified expert has checked the content. It requires the Common Architecture v0.2, revision 2026-11-30, SHA-256 `c3586548ea6c58343a82fbe2b1c4945d27846e8b07bca31ac84d710771988d15`. That contract is still a candidate and is not in the download: [read it in the repository](https://github.com/krystianzajac/business-os/blob/it-cybersecurity-v1.0.0/core/v0.2-candidate/COMMON_ARCHITECTURE.md). Compatibility is not asserted. See [KNOWN_LIMITS.md](https://github.com/krystianzajac/business-os/blob/it-cybersecurity-v1.0.0/KNOWN_LIMITS.md).

**Links in this playbook** are written for the repository. In the ZIP, open a linked recipe in the `recipes/` folder beside this file. Any other link that leaves this playbook opens only in the [repository at this release](https://github.com/krystianzajac/business-os/tree/it-cybersecurity-v1.0.0).

## Not met at 1.0.0

This playbook set the conditions and limits below for its own release, adoption or live use. The conditions are not met, except for a check marked as done in its row, and the limits still apply. On 13 December 2026 the founder of AI Business OS decided to release the text anyway. **Every condition must be met before live use.** Where one says "release" or "adoption", it now applies before live use.

| Condition or limit, word for word | Where |
|---|---|
| "Do not install as an approved standard; reconcile with the adopted common version before release and keep any stronger existing control." | this page |
| "adoption BLOCKED pending central decision." | VALIDATION.md |
| "Adversarial review author-led PASS; independent review BLOCKED." | VALIDATION.md |
| "Operating model PASS design; real triggers BLOCKED." | VALIDATION.md |
| "Routes PASS design; enforcement BLOCKED." | VALIDATION.md |
| "AGENT_ACCEPTANCE and LIVE_INTEGRATION BLOCKED." | VALIDATION.md |
| "Credential isolation SPECIFIED and model-tested; live BLOCKED." | VALIDATION.md |
| "multi-turn agent tests BLOCKED." | VALIDATION.md |
| "Run CREDENTIAL_ISOLATION.md CI-01 to CI-10 in a sandbox with disposable canaries and test identities authorised for the drill." | DEPLOYMENT.md. The ten tests and their expected results are in [templates/AGENT_CREDENTIAL_ISSUANCE_RECORD.md](templates/AGENT_CREDENTIAL_ISSUANCE_RECORD.md), section 5. |
| Human cover for incidents: "If none exists, high-risk routes stay held." | DEPLOYMENT.md |
| "Copy-ready adoption instruction (only after reviewed release)" | this page |
| "No live action until the route's installation gate is passed." | this page |
| "No production, compliance or certification claim." | VALIDATION.md |
| "No clean ZIP extraction test; no repository CI run locally." | VALIDATION.md (done for 1.0.0: clean extraction and CI run) |

Status: released text, no operational authorisation. Compatibility target: Common Architecture v0.2 candidate revision 2026-11-30 ([in the repository](https://github.com/krystianzajac/business-os/blob/it-cybersecurity-v1.0.0/core/v0.2-candidate/COMMON_ARCHITECTURE.md), not in the download), including XFI-02 (IT owns cyber containment inside a coordinated incident), `CREDENTIAL_ISOLATION.md` and `MISSION_INTEGRITY.md`. Those two files are not in the download or the repository. The ten tests and their expected results are in [templates/AGENT_CREDENTIAL_ISSUANCE_RECORD.md](templates/AGENT_CREDENTIAL_ISSUANCE_RECORD.md), section 5. Agents share no credentials or identities, and a lead holds keys only under an approved, scoped, expiring profile entry. Released pins are unchanged. Do not install as an approved standard; reconcile with the adopted common version before release and keep any stronger existing control.

Copy-ready adoption instruction (only after reviewed release):
> Adopt the pinned IT and cybersecurity playbook alongside our existing IT systems, identity provider and security policies. Take responsibility for knowing what we run, who and what can access it, keeping it patched, backed up, observable and recoverable, and containing cyber incidents fast without causing new harm. Read CORE_RULES.md, MASTER_PLAYBOOK.md, the private profile and the relevant route in ROUTES.md. Establish entity, environments, authoritative systems, actual identities and accountable owners first. Start read-only inventory and gap work immediately. Never issue, widen or reuse a credential, change access, run a security test or touch a host without the authority the route requires. Escalate genuine exceptions, not routine work. No live action until the route's installation gate is passed.

First session or resume: verify your own effective identity and scope (not the one you were told), current policy epoch and revocation list, open incidents, leases and unresolved actions. Load only your role and the triggered route. Record which lessons you actually applied.

Map: CORE_RULES.md (mandatory); MASTER_PLAYBOOK.md (scope, roles, risk, cadence, scorecard); ROUTES.md (IT01 to IT12 and optional modules); CONTROL_AND_INTERFACES.md (authority, modes, reserved decisions, cross-functional handoffs); CONFIG.example.json (private copy only, everything disabled); DEPLOYMENT.md (bootstrap, qualification, recovery, emergency stop); WHY_THIS_PLAYBOOK_EXISTS.md (rationale and lessons); VALIDATION.md and policy_model.js (evidence); UPSTREAM.md (proposed common changes, not applied); CHANGELOG.md; MANIFEST.sha256 (excludes itself).

Check from a complete extraction: `shasum -a 256 -c MANIFEST.sha256` (Linux: `sha256sum -c MANIFEST.sha256`) and `node policy_model.js`. No credentials, network or file writes needed.

This checks the playbook's own files. To check the recipe files in the ZIP too, run `grep '  recipes/' SOURCE.txt | sed 's/^ *//' | shasum -a 256 -c -` (Linux: end with `sha256sum -c -`).

## How we work

These four principles apply to all work under this playbook. They never override a safety rule or an approval.

- 🐸 **Boiling Frog Protocol: stay focused.** Compare the work with the last plan the owner approved, not with last week. Report slow drift before it becomes a crisis.
- ✂️ **Ruthless Simplicity Protocol: keep it simple.** Delete or simplify before you add. Never remove a safeguard to make something simpler.
- 🏀 **Ball Non-Dropping Protocol: never drop a ball.** Give every commitment an owner and a date. Say at once when it is late or blocked.
- **Kitchen Council: decide better together.** For a decision that is hard or costly to reverse, ask for independent views before anyone sees the others, and keep the disagreements. The owner decides, not the council.

## What is in this package

- **Rules and control:** CORE_RULES.md, MASTER_PLAYBOOK.md (scope, roles, risk, cadence, scorecard), ROUTES.md (IT01 to IT12, each with a Templates line), CONTROL_AND_INTERFACES.md (authority, isolation profiles P0 to P2, handoffs).
- **Roles:** AGENTS/, one installable file per agent role and human role cards (AGENTS/README.md).
- **Set-up:** BOOTSTRAP/FIRST_HOUR.md (twelve owner questions with safe defaults, day-one minimum, before first live action), then DEPLOYMENT.md.
- **Practitioner templates:** templates/, fourteen artefacts (asset and SaaS register, office and endpoint baseline, tool lifecycle record, service desk and awareness programme, security test and disclosure, system assurance review and IT plan, joiner, mover, leaver checklist, agent credential issuance record, quarterly access review, security incident runbook, backup and restore test record, supplier and model-provider questionnaire, UK Cyber Essentials readiness, tabletop exercise script), each with a worked example for the fictional company Fernhill (templates/README.md). Templates never grant authority; keep filled copies in the business's own workspace, not in the installed package.
- **Evidence and housekeeping:** VALIDATION.md, policy_model.js, UPSTREAM.md, CHANGELOG.md, MANIFEST.sha256.

## Reading order

1. Always: START_HERE.md and CORE_RULES.md.
2. Then your role file in AGENTS/ (the Lead also reads MASTER_PLAYBOOK.md and, on a new business, BOOTSTRAP/FIRST_HOUR.md).
3. On demand: the route for the task in ROUTES.md and the template its Templates line names. Load CONTROL_AND_INTERFACES.md for any identity, access, containment, restore or cross-functional handoff.

## Recipes in this playbook

A recipe is a step-by-step procedure that several playbooks share. The release ZIP holds an unchanged copy of each one below, in `recipes/` beside this file. **All of them are drafts, and no independent check of them is recorded yet. Prepare and show, and stop before any effect.** Being in this release approves none of them.

| Recipe | Use it when | Version and status | In the ZIP | Use it for |
|---|---|---|---|---|
| [agent-runtime-upgrade](../../recipes/agent-runtime-upgrade/RECIPE.md) | A long-running agent moves to a new version of its runtime | v0.1.0-rc.1, candidate | `recipes/agent-runtime-upgrade/RECIPE.md` | Draft only: prepare and show |
| [brief-and-scope](../../recipes/brief-and-scope/RECIPE.md) | Someone commissions work and it needs a one-page brief | v0.2.0-rc.1, candidate | `recipes/brief-and-scope/RECIPE.md` | Draft only: prepare and show |
| [durable-memory-and-resume](../../recipes/durable-memory-and-resume/RECIPE.md) | An agent must stop, hand over and carry on without losing its place | v0.3.0-rc.1, candidate | `recipes/durable-memory-and-resume/RECIPE.md` | Draft only: prepare and show |
| [onboard-agent-identity](../../recipes/onboard-agent-identity/RECIPE.md) | A new agent joins, or an agent uses a person's login | v0.1.0-rc.1, candidate (draft, not approved) | `recipes/onboard-agent-identity/RECIPE.md` | Draft only: prepare and show |
| [qualify-agent-for-role](../../recipes/qualify-agent-for-role/RECIPE.md) | An agent first takes a role, or its performance is in question | v0.3.0-rc.2, candidate (draft, not approved) | `recipes/qualify-agent-for-role/RECIPE.md` | Draft only: prepare and show |
| [versioning](../../recipes/versioning/RECIPE.md) | You change a document that the business relies on more than once | v0.1.0-rc.1, candidate | `recipes/versioning/RECIPE.md` | Draft only: prepare and show |

The ZIP also has `independent-parallel-verification`, `register-recurring-responsibility` (named by a recipe above; draft only: prepare and show) and the recipe contract, `recipes/recipe-contract/CONTRACT.md`, which holds the rules every recipe follows. `register-recurring-responsibility` names a Scheduler candidate and a defaults catalogue that are not published; the states that its step 6 needs are in its `templates/OCCURRENCE_RECORD.md`.

**Durable memory and resume:** keep a short memory index and resume point with the shared recipe `durable-memory-and-resume` ([`recipes/durable-memory-and-resume/`](../../recipes/durable-memory-and-resume/RECIPE.md)). Memory is a hint, never authority.

**Briefs and scoping (optional reference):** where it helps, the shared recipe `brief-and-scope` ([`recipes/brief-and-scope/`](../../recipes/brief-and-scope/RECIPE.md)) turns a commissioned request into a one-page brief, and a functional spec only where the work needs one. It adds no gate, step or requirement to this playbook and grants no authority.

**Versioning:** this playbook and the documents you build with it (SOPs, processes, policies, templates) follow one scheme, MAJOR.MINOR.PATCH, with drafts marked `-rc.N`; see the shared [versioning recipe](../../recipes/versioning/RECIPE.md) and [`core/VERSIONING.md`](https://github.com/krystianzajac/business-os/blob/it-cybersecurity-v1.0.0/core/VERSIONING.md).
