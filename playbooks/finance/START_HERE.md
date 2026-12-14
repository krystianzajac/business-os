# Finance and fundraising playbook v1.0.0

Finance and fundraising playbook v1.0.0, from AI Business OS, created by Krystian Zajac. https://github.com/krystianzajac/business-os. Licence: CC BY-SA 4.0 (software and scripts: Apache-2.0).

**Release 1.0.0, tag `finance-v1.0.0`. Not certified.** This release is the text of the playbook. It grants no operational authority, and every route starts switched off or in shadow mode. No agent acceptance test or live integration has been passed. Codex, an AI reviewer, reviewed the text while it was being prepared (see VALIDATION.md), but no qualified expert has checked the content. It requires the Common Architecture v0.2, revision 2026-11-30, SHA-256 `c3586548ea6c58343a82fbe2b1c4945d27846e8b07bca31ac84d710771988d15`. That contract is still a candidate and is not in the download: [read it in the repository](https://github.com/krystianzajac/business-os/blob/finance-v1.0.0/core/v0.2-candidate/COMMON_ARCHITECTURE.md). Compatibility is not asserted. See [KNOWN_LIMITS.md](https://github.com/krystianzajac/business-os/blob/finance-v1.0.0/KNOWN_LIMITS.md).

**Links in this playbook** are written for the repository. In the ZIP, open a linked recipe in the `recipes/` folder beside this file. Any other link that leaves this playbook opens only in the [repository at this release](https://github.com/krystianzajac/business-os/tree/finance-v1.0.0).

## Not met at 1.0.0

This playbook set the conditions and limits below for its own release, adoption or live use. The conditions are not met, except for a check marked as done in its row, and the limits still apply. On 13 December 2026 the founder of AI Business OS decided to release the text anyway. **Every condition must be met before live use.** Where one says "release" or "adoption", it now applies before live use.

| Condition or limit, word for word | Where |
|---|---|
| "Before any release, reconcile this package with the adopted contract and pin that; keep any stronger existing control." | COMMON_PIN.md |
| "Do not install as an approved standard. Reconcile against the adopted common version before release; retain existing stronger controls." | this page |
| "Approved common version, independent architectural review, current provider/jurisdiction capability, authenticated policies and real negative drills required before release or live enablement." | VALIDATION.md |
| "Adversarial review PASS author-led design pass; independent reviewer BLOCKED pending central review (maintainer)." | VALIDATION.md |
| "Release/merge not authorised." | VALIDATION.md |
| "adoption reconciliation BLOCKED pending central decision (maintainer)." | VALIDATION.md |
| "central review must reconcile changes before adoption." | UPSTREAM.md |
| "Candidate common contract must first be adopted and reconciled." | DEPLOYMENT.md |
| "AGENT_ACCEPTANCE and LIVE_INTEGRATION: not executed, blocked pending real installation and approved sandbox. All live routes disabled." | VALIDATION.md |
| "Operating model PASS design (Master/Deployment); real triggers BLOCKED (IT)." | VALIDATION.md |
| "Routes PASS design (Routes/Control); enforcement BLOCKED (finance owner/IT)." | VALIDATION.md |
| The one-signer payment route stays off: "pending independent review of the bounded design added on 2026-11-29 to limit single-signer payments, and a real trial that exercises payment lines through it." | VALIDATION.md |
| "Copy-ready adoption instruction (only after reviewed release)" | this page |
| "No live action until the relevant installation gate is passed." | this page |
| The policy model: "Never deploy it as middleware." | VALIDATION.md |
| "No production readiness." | VALIDATION.md |
| "no clean extraction ZIP test" | VALIDATION.md (done for 1.0.0: clean extraction) |
| "no standalone ZIP verified (architect)" | VALIDATION.md (done for 1.0.0: clean extraction) |

Status: released text, no operational authorisation. Compatibility target: Common Architecture v0.2 candidate amendment, revision 2026-11-30 (adds XFI-01..07; reconciliation table in VALIDATION.md). First written against an earlier revision; that revision and released pins are unchanged. Do not install as an approved standard. Reconcile against the adopted common version before release; retain existing stronger controls.

Copy-ready adoption instruction (only after reviewed release):
> Adopt the pinned Finance playbook alongside our existing finance systems and authenticated policies. Take responsibility for accurate records, liquidity, obligations and useful financial decisions; run the optional fundraising module only when mandated. Read CORE_RULES.md, MASTER_PLAYBOOK.md, the private profile and relevant route in ROUTES.md. Establish entity, jurisdiction, authoritative sources, real permissions and accountable owners first. Start safe read-only work immediately; never infer permission to post, pay, contact, sign or file. Use earned route-specific autonomy, independent assurance and the company-wide commitment control. Escalate genuine exceptions, not routine work. No live action until the relevant installation gate is passed.

First session/resume: check identity, current policy and revocations, authoritative task/finance state, leases and unresolved writes; load only the role and relevant route. Check lessons and record actual application, not ritual citations. Lead selects the highest-value ready work. Keep one decision queue; continue unrelated safe work.

Map: COMMON_PIN.md (pins the common architecture candidate at revision 2026-11-30; no bundled copy); CORE_RULES.md (mandatory); MASTER_PLAYBOOK.md (roles, work, measures); ROUTES.md (SOPs); CONTROL_AND_INTERFACES.md (authority, exposure, records, cross-team handoffs); CONFIG.example.json (private copy only); DEPLOYMENT.md (bootstrap/recovery); WHY_THIS_PLAYBOOK_EXISTS.md (rationale); VALIDATION.md and policy_model.js (evidence); UPSTREAM.md (proposed changes only); CHANGELOG.md and MANIFEST.sha256. The manifest excludes itself. From complete extraction run sha256sum -c MANIFEST.sha256 (macOS: shasum -a 256 -c MANIFEST.sha256) and node policy_model.js. No credentials or network needed.

This checks the playbook's own files. To check the recipe files in the ZIP too, run `grep '  recipes/' SOURCE.txt | sed 's/^ *//' | shasum -a 256 -c -` (Linux: end with `sha256sum -c -`).

## How we work

These four principles apply to all work under this playbook. They never override a safety rule or an approval.

- 🐸 **Boiling Frog Protocol: stay focused.** Compare the work with the last plan the owner approved, not with last week. Report slow drift before it becomes a crisis.
- ✂️ **Ruthless Simplicity Protocol: keep it simple.** Delete or simplify before you add. Never remove a safeguard to make something simpler.
- 🏀 **Ball Non-Dropping Protocol: never drop a ball.** Give every commitment an owner and a date. Say at once when it is late or blocked.
- **Kitchen Council: decide better together.** For a decision that is hard or costly to reverse, ask for independent views before anyone sees the others, and keep the disagreements. The owner decides, not the council.

## What is in this package

- **Rules and control:** CORE_RULES.md, MASTER_PLAYBOOK.md (roles, work engine, rhythms, scorecard), ROUTES.md (R01 to R14, each with a Templates line), CONTROL_AND_INTERFACES.md.
- **Roles:** AGENTS/, one installable file per role, a small-team pooled specialist and human role cards (AGENTS/README.md).
- **Set-up:** BOOTSTRAP/FIRST_HOUR.md (twelve owner questions with safe defaults, day-one minimum, before first live action), then DEPLOYMENT.md.
- **Practitioner templates:** templates/, seventeen artefacts (everyday finance policies, banking, treasury and insurance register, set-up and control calendar, customer account checks, grants and tax relief, equity, second-country entity, 13-week cash flow, month-end close, budget, board pack, unit economics, credit control, payment run, UK VAT preparation, spend request and supplier set-up, optional data room), each with a worked example for the fictional company Fernhill (templates/README.md).
- **Evidence and housekeeping:** VALIDATION.md, policy_model.js, UPSTREAM.md, CHANGELOG.md, MANIFEST.sha256.

## Reading order

1. Always: START_HERE.md and CORE_RULES.md.
2. Then your role file in AGENTS/ (the Lead also reads MASTER_PLAYBOOK.md and, on a new business, BOOTSTRAP/FIRST_HOUR.md).
3. On demand: the route for the task in ROUTES.md and the template its Templates line names. Load CONTROL_AND_INTERFACES.md for any commitment, payment, handoff or external action.

## Recipes in this playbook

A recipe is a step-by-step procedure that several playbooks share. The release ZIP holds an unchanged copy of each one below, in `recipes/` beside this file. **All of them are drafts, and no independent check of them is recorded yet. Prepare and show, and stop before any effect.** Being in this release approves none of them.

| Recipe | Use it when | Version and status | In the ZIP | Use it for |
|---|---|---|---|---|
| [ai-opportunity-review](../../recipes/ai-opportunity-review/RECIPE.md) | You look for places where AI could help a function, or someone proposes a new AI tool | v0.1.0-rc.1, candidate | `recipes/ai-opportunity-review/RECIPE.md` | Draft only: prepare and show |
| [brief-and-scope](../../recipes/brief-and-scope/RECIPE.md) | Someone commissions work and it needs a one-page brief | v0.2.0-rc.1, candidate | `recipes/brief-and-scope/RECIPE.md` | Draft only: prepare and show |
| [choose-follow-up-route](../../recipes/choose-follow-up-route/RECIPE.md) | You draft follow-ups to people you have been in touch with | v0.1.0-rc.1, candidate | `recipes/choose-follow-up-route/RECIPE.md` | Draft only: prepare and show |
| [durable-memory-and-resume](../../recipes/durable-memory-and-resume/RECIPE.md) | An agent must stop, hand over and carry on without losing its place | v0.3.0-rc.1, candidate | `recipes/durable-memory-and-resume/RECIPE.md` | Draft only: prepare and show |
| [label-financial-figures](../../recipes/label-financial-figures/RECIPE.md) | A figure goes into a report, a model, a slide or a message | v0.1.0-rc.1, candidate | `recipes/label-financial-figures/RECIPE.md` | Draft only: prepare and show |
| [register-recurring-responsibility](../../recipes/register-recurring-responsibility/RECIPE.md) | A duty comes back on a schedule and must not be forgotten | v0.2.0-rc.1, candidate | `recipes/register-recurring-responsibility/RECIPE.md` | Draft only: prepare and show |
| [verify-contact-and-pipeline-history](../../recipes/verify-contact-and-pipeline-history/RECIPE.md) | You are about to say that someone was contacted, replied or is new | v0.1.0-rc.1, candidate | `recipes/verify-contact-and-pipeline-history/RECIPE.md` | Draft only: prepare and show |
| [versioning](../../recipes/versioning/RECIPE.md) | You change a document that the business relies on more than once | v0.1.0-rc.1, candidate | `recipes/versioning/RECIPE.md` | Draft only: prepare and show |

The ZIP also has the recipe contract, `recipes/recipe-contract/CONTRACT.md`, which holds the rules every recipe follows. `register-recurring-responsibility` names a Scheduler candidate and a defaults catalogue that are not published; the states that its step 6 needs are in its `templates/OCCURRENCE_RECORD.md`.

**Durable memory and resume:** keep a short memory index and resume point with the shared recipe `durable-memory-and-resume` ([`recipes/durable-memory-and-resume/`](../../recipes/durable-memory-and-resume/RECIPE.md)). Memory is a hint, never authority.

**Briefs and scoping (optional reference):** where it helps, the shared recipe `brief-and-scope` ([`recipes/brief-and-scope/`](../../recipes/brief-and-scope/RECIPE.md)) turns a commissioned request into a one-page brief, and a functional spec only where the work needs one. It adds no gate, step or requirement to this playbook and grants no authority.

**Versioning:** this playbook and the documents you build with it (SOPs, processes, policies, templates) follow one scheme, MAJOR.MINOR.PATCH, with drafts marked `-rc.N`; see the shared [versioning recipe](../../recipes/versioning/RECIPE.md) and [`core/VERSIONING.md`](https://github.com/krystianzajac/business-os/blob/finance-v1.0.0/core/VERSIONING.md).
