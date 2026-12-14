# Executive management playbook v1.0.0

Executive management playbook v1.0.0, from AI Business OS, created by Krystian Zajac. https://github.com/krystianzajac/business-os. Licence: CC BY-SA 4.0 (software and scripts: Apache-2.0).

**Release 1.0.0, tag `executive-management-v1.0.0`. Not certified.** This release is the text of the playbook. It grants no operational authority, and every route starts switched off or in shadow mode. No agent acceptance test or live integration has been passed. Codex, an AI reviewer, reviewed the text while it was being prepared (see VALIDATION.md), but no qualified expert has checked the content. It requires the Common Architecture v0.2, revision 2026-11-30, SHA-256 `c3586548ea6c58343a82fbe2b1c4945d27846e8b07bca31ac84d710771988d15`. That contract is still a candidate and is not in the download: [read it in the repository](https://github.com/krystianzajac/business-os/blob/executive-management-v1.0.0/core/v0.2-candidate/COMMON_ARCHITECTURE.md). Compatibility is not asserted. See [KNOWN_LIMITS.md](https://github.com/krystianzajac/business-os/blob/executive-management-v1.0.0/KNOWN_LIMITS.md).

**Links in this playbook** are written for the repository. In the ZIP, open a linked recipe in the `recipes/` folder beside this file. Any other link that leaves this playbook opens only in the [repository at this release](https://github.com/krystianzajac/business-os/tree/executive-management-v1.0.0).

## Not met at 1.0.0

This playbook set the conditions and limits below for its own release, adoption or live use. The conditions are not met, except for a check marked as done in its row, and the limits still apply. On 13 December 2026 the founder of AI Business OS decided to release the text anyway. **Every condition must be met before live use.** Where one says "release" or "adoption", it now applies before live use.

| Condition or limit, word for word | Where |
|---|---|
| "adoption BLOCKED pending central decision." | VALIDATION.md |
| "Operating model PASS design; real triggers BLOCKED (IT)." | VALIDATION.md |
| "Routes PASS design; enforcement BLOCKED." | VALIDATION.md |
| "AGENT_ACCEPTANCE and LIVE_INTEGRATION BLOCKED." | VALIDATION.md |
| "Adversarial review PASS author-led; independent BLOCKED." | VALIDATION.md |
| "Credential isolation BLOCKED until qualified." | VALIDATION.md |
| "No clean ZIP extraction test" | VALIDATION.md (done for 1.0.0: clean extraction) |
| "All live routes stay disabled until the installation gate in DEPLOYMENT.md passes." | this page |
| "Copy-ready adoption instruction (only after reviewed release)" | this page |
| "Do not install as an approved standard." | this page |
| "No production readiness." | VALIDATION.md |

Status: released text, no operational authorisation. Compatibility target: Common Architecture v0.2 candidate revision 2026-11-30; the referenced file COMMON_ARCHITECTURE.md of the common architecture v0.2 candidate ([in the repository](https://github.com/krystianzajac/business-os/blob/executive-management-v1.0.0/core/v0.2-candidate/COMMON_ARCHITECTURE.md), not in the download) has SHA-256 c3586548ea6c58343a82fbe2b1c4945d27846e8b07bca31ac84d710771988d15 (pin moved 7 December 2026, CHANGELOG). This package references that contract rather than restating or copying it. Released pins are unchanged. Do not install as an approved standard.

Copy-ready adoption instruction (only after reviewed release):
> Adopt the pinned Executive management playbook alongside our existing strategy, board and portfolio records. Start with the governance charter in MASTER_PLAYBOOK.md; it can be adopted on its own. Keep one strategic baseline, one portfolio view on the existing board and one decision queue. Act within the authenticated mandate, manage by exception and bring the human owner decision-ready choices, not status. Never decide a reserved human decision, override a protected Finance, Quality, Legal, Security or People control, or treat a priority as spend authority. All live routes stay disabled until the installation gate in DEPLOYMENT.md passes.

First session or resume: verify identity, current policy epoch and revocations, the approved strategic baseline revision, open decisions and their deadlines, and the board's current WIP. Work the highest-value exception first; continue unrelated safe work while anything is blocked. New installation: start with `BOOTSTRAP/FIRST_HOUR.md`.

## How we work

These four principles apply to all work under this playbook. They never override a safety rule or an approval.

- 🐸 **Boiling Frog Protocol: stay focused.** Compare the work with the last plan the owner approved, not with last week. Report slow drift before it becomes a crisis.
- ✂️ **Ruthless Simplicity Protocol: keep it simple.** Delete or simplify before you add. Never remove a safeguard to make something simpler.
- 🏀 **Ball Non-Dropping Protocol: never drop a ball.** Give every commitment an owner and a date. Say at once when it is late or blocked.
- **Kitchen Council: decide better together.** For a decision that is hard or costly to reverse, ask for independent views before anyone sees the others, and keep the disagreements. The owner decides, not the council.

## Reading order
1. Always: this file and CORE_RULES.md.
2. Then your role file in `AGENTS/` (the Lead also reads MASTER_PLAYBOOK.md).
3. Then only the route you need in ROUTES.md, and the template it names, on demand. Do not load every template.

## What is in this package
- CORE_RULES.md (mandatory); MASTER_PLAYBOOK.md (charter, roles, cadence, scorecard); ROUTES.md (E01 to E11, each linking its templates); CONTROL_AND_INTERFACES.md (authority, decision record, conflicts, interfaces).
- `AGENTS/`: installable role files for the Executive Lead, analyst, Devil's Advocate and verifier. Human owner and deputy are not agent roles; see the charter and deputy card.
- `BOOTSTRAP/FIRST_HOUR.md`: ten setup questions with safe defaults, day-one minimum and the checks before any route leaves SHADOW.
- `templates/`: governance charter, strategy one-pager, quarterly OKRs, operating rhythm, decision memo and log, corporate risk register, board and investor update, quarterly business review pack, owner-unavailability card, agent role assignment record, meetings and minutes, monthly function report, sustainability review and founder diary and brief, each with a fictional worked example (index in `templates/README.md`). Templates grant no authority.
- CONFIG.example.json (private copy only, all routes disabled); DEPLOYMENT.md (bootstrap, security, recovery); WHY_THIS_PLAYBOOK_EXISTS.md; VALIDATION.md and policy_model.js (evidence); UPSTREAM.md (open architecture questions); CHANGELOG.md; MANIFEST.sha256 (excludes itself).

From the package directory run `node policy_model.js` and `shasum -a 256 -c MANIFEST.sha256` (Linux: `sha256sum -c`). No credentials or network needed.

This checks the playbook's own files. To check the recipe files in the ZIP too, run `grep '  recipes/' SOURCE.txt | sed 's/^ *//' | shasum -a 256 -c -` (Linux: end with `sha256sum -c -`).

## Recipes in this playbook

A recipe is a step-by-step procedure that several playbooks share. The release ZIP holds an unchanged copy of each one below, in `recipes/` beside this file. **All of them are drafts, and no independent check of them is recorded yet. Prepare and show, and stop before any effect.** Being in this release approves none of them.

| Recipe | Use it when | Version and status | In the ZIP | Use it for |
|---|---|---|---|---|
| [ai-opportunity-review](../../recipes/ai-opportunity-review/RECIPE.md) | You look for places where AI could help a function, or someone proposes a new AI tool | v0.1.0-rc.1, candidate | `recipes/ai-opportunity-review/RECIPE.md` | Draft only: prepare and show |
| [brief-and-scope](../../recipes/brief-and-scope/RECIPE.md) | Someone commissions work and it needs a one-page brief | v0.2.0-rc.1, candidate | `recipes/brief-and-scope/RECIPE.md` | Draft only: prepare and show |
| [durable-memory-and-resume](../../recipes/durable-memory-and-resume/RECIPE.md) | An agent must stop, hand over and carry on without losing its place | v0.3.0-rc.1, candidate | `recipes/durable-memory-and-resume/RECIPE.md` | Draft only: prepare and show |
| [kpi-dashboard-and-review](../../recipes/kpi-dashboard-and-review/RECIPE.md) | You set up how a function measures itself, and at each review | v0.1.0-rc.1, candidate | `recipes/kpi-dashboard-and-review/RECIPE.md` | Draft only: prepare and show |
| [versioning](../../recipes/versioning/RECIPE.md) | You change a document that the business relies on more than once | v0.1.0-rc.1, candidate | `recipes/versioning/RECIPE.md` | Draft only: prepare and show |

The ZIP also has `register-recurring-responsibility` (named by a recipe above; draft only: prepare and show) and the recipe contract, `recipes/recipe-contract/CONTRACT.md`, which holds the rules every recipe follows. `register-recurring-responsibility` names a Scheduler candidate and a defaults catalogue that are not published; the states that its step 6 needs are in its `templates/OCCURRENCE_RECORD.md`.

**Durable memory and resume:** keep a short memory index and resume point with the shared recipe `durable-memory-and-resume` ([`recipes/durable-memory-and-resume/`](../../recipes/durable-memory-and-resume/RECIPE.md)). Memory is a hint, never authority.

**Briefs and scoping (optional reference):** where it helps, the shared recipe `brief-and-scope` ([`recipes/brief-and-scope/`](../../recipes/brief-and-scope/RECIPE.md)) turns a commissioned request into a one-page brief, and a functional spec only where the work needs one. It adds no gate, step or requirement to this playbook and grants no authority.

**Versioning:** this playbook and the documents you build with it (SOPs, processes, policies, templates) follow one scheme, MAJOR.MINOR.PATCH, with drafts marked `-rc.N`; see the shared [versioning recipe](../../recipes/versioning/RECIPE.md) and [`core/VERSIONING.md`](https://github.com/krystianzajac/business-os/blob/executive-management-v1.0.0/core/VERSIONING.md).
