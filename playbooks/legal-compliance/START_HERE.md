# Legal and compliance playbook v1.0.0

Legal and compliance playbook v1.0.0, from AI Business OS, created by Krystian Zajac. https://github.com/krystianzajac/business-os. Licence: CC BY-SA 4.0 (software and scripts: Apache-2.0).

**Release 1.0.0, tag `legal-compliance-v1.0.0`. Not certified.** This release is the text of the playbook. It grants no operational authority, and every route starts switched off or in shadow mode. No agent acceptance test or live integration has been passed. Codex, an AI reviewer, reviewed the text while it was being prepared (see VALIDATION.md), but no qualified expert has checked the content. It requires the Common Architecture v0.2, revision 2026-11-30, SHA-256 `c3586548ea6c58343a82fbe2b1c4945d27846e8b07bca31ac84d710771988d15`. That contract is still a candidate and is not in the download: [read it in the repository](https://github.com/krystianzajac/business-os/blob/legal-compliance-v1.0.0/core/v0.2-candidate/COMMON_ARCHITECTURE.md). Compatibility is not asserted. See [KNOWN_LIMITS.md](https://github.com/krystianzajac/business-os/blob/legal-compliance-v1.0.0/KNOWN_LIMITS.md).

**Links in this playbook** are written for the repository. In the ZIP, open a linked recipe in the `recipes/` folder beside this file. Any other link that leaves this playbook opens only in the [repository at this release](https://github.com/krystianzajac/business-os/tree/legal-compliance-v1.0.0).

## Not met at 1.0.0

This playbook set the conditions and limits below for its own release, adoption or live use. The conditions are not met, except for a check marked as done in its row, and the limits still apply. On 13 December 2026 the founder of AI Business OS decided to release the text anyway. **Every condition must be met before live use.** Where one says "release" or "adoption", it now applies before live use.

| Condition or limit, word for word | Where |
|---|---|
| "Independent central review and a qualified legal practitioner's review are still required." | VALIDATION.md |
| The common architecture: "requires qualified legal review and maintainer approval before publication" | UPSTREAM.md |
| "Do not install as an approved standard." | this page |
| "adoption BLOCKED pending central decision and UPSTREAM.md questions." | VALIDATION.md |
| "Adversarial review PASS author-led; independent BLOCKED." | VALIDATION.md |
| "Operating model PASS design; real triggers BLOCKED (IT)." | VALIDATION.md |
| "Routes PASS design; enforcement BLOCKED." | VALIDATION.md |
| "AGENT_ACCEPTANCE and LIVE_INTEGRATION BLOCKED." | VALIDATION.md |
| "Credential isolation BLOCKED until qualified; terms-acceptance denial is a required negative test." | VALIDATION.md |
| "Copy-ready adoption instruction (only after reviewed release)" | this page |
| "All live routes stay disabled until the installation gate in DEPLOYMENT.md passes." | this page |
| "HUMAN_EXECUTED operations never promote to agent execution under this package." | DEPLOYMENT.md |
| "No template has been used in a business, and no qualified lawyer has checked the text." | VALIDATION.md |
| "No production readiness and no legal-compliance claim." | VALIDATION.md |
| "No clean ZIP extraction test; no CI run." | VALIDATION.md (done for 1.0.0: clean extraction and CI run) |

Status: released text, no operational authorisation, no legal advice and no claim of compliance with the law of any jurisdiction. Compatibility target: Common Architecture v0.2 candidate revision 2026-11-30; the referenced file COMMON_ARCHITECTURE.md of the common architecture v0.2 candidate ([in the repository](https://github.com/krystianzajac/business-os/blob/legal-compliance-v1.0.0/core/v0.2-candidate/COMMON_ARCHITECTURE.md), not in the download) has SHA-256 c3586548ea6c58343a82fbe2b1c4945d27846e8b07bca31ac84d710771988d15 (pin moved 7 December 2026, CHANGELOG). This package references the contract rather than copying it. Released pins are unchanged. Do not install as an approved standard.

Copy-ready adoption instruction (only after reviewed release):
> Adopt the pinned Legal and compliance playbook alongside our existing contract, document, board and issue systems and our qualified advisers. Keep five small registers (obligations, contracts, licences and IP, regulatory and policy, matters) in systems we already use. Watch deadlines, prepare research and drafts, route every consequential question to the named qualified owner and every signature, filing, acceptance of terms, waiver, disclosure or representation to an authorised human. Never present research as legal advice, never claim we comply with a law, and never sign, file, accept, waive, disclose or speak for the business to an authority. All live routes stay disabled until the installation gate in DEPLOYMENT.md passes.

First session or resume: verify identity, entity, current policy epoch and revocations, the named qualified owner and authorised signatories per entity, open matters and legal holds, and every obligation due inside the alert window. Work the nearest hard deadline first; continue unrelated safe work while anything is blocked. New installation: start with `BOOTSTRAP/FIRST_HOUR.md`.

## How we work

These four principles apply to all work under this playbook. They never override a safety rule or an approval.

- 🐸 **Boiling Frog Protocol: stay focused.** Compare the work with the last plan the owner approved, not with last week. Report slow drift before it becomes a crisis.
- ✂️ **Ruthless Simplicity Protocol: keep it simple.** Delete or simplify before you add. Never remove a safeguard to make something simpler.
- 🏀 **Ball Non-Dropping Protocol: never drop a ball.** Give every commitment an owner and a date. Say at once when it is late or blocked.
- **Kitchen Council: decide better together.** For a decision that is hard or costly to reverse, ask for independent views before anyone sees the others, and keep the disagreements. The owner decides, not the council.

## Reading order
1. Always: this file and CORE_RULES.md.
2. Then your role file in `AGENTS/` (the Lead also reads MASTER_PLAYBOOK.md and, on a new installation, `BOOTSTRAP/FIRST_HOUR.md`).
3. On demand: the route for the task in ROUTES.md and the template its Templates line names. Load CONTROL_AND_INTERFACES.md for any execution, external step, handoff or record field question. Do not load every template.

## What is in this package
- **Rules and control:** CORE_RULES.md (mandatory); MASTER_PLAYBOOK.md (activity types, roles, registers, cadence, scorecard); ROUTES.md (L01 to L12, each with a Templates line); CONTROL_AND_INTERFACES.md (control boundary, record fields, interfaces, XFI disposition).
- **Roles:** `AGENTS/`, installable files for the Legal Lead, pooled specialist, Devil's Advocate and verifier, plus one card for the human roles (legal owner, qualified owner, signatory, company secretary).
- **Set-up:** `BOOTSTRAP/FIRST_HOUR.md` (twelve owner questions with safe defaults, day-one minimum, before first live action), then DEPLOYMENT.md (bootstrap, security, recovery) and CONFIG.example.json (private copy only, all routes disabled).
- **Practitioner templates:** `templates/`, thirteen artefacts (customer terms lifecycle, invention and know-how record, regulator correspondence log, contract request intake, contract review checklist, NDA playbook, clause positions record, signature authority matrix, obligations and renewals register, IP and licence register, regulatory horizon log, record of processing and DPIA, privacy notice and DPA checklist), each with a worked example for the fictional company Fernhill (`templates/README.md`). Templates support qualified advice, never replace it, and grant no authority.
- **Evidence and housekeeping:** WHY_THIS_PLAYBOOK_EXISTS.md; VALIDATION.md and policy_model.js (evidence); UPSTREAM.md (open architecture questions); CHANGELOG.md; MANIFEST.sha256 (excludes itself).

From the package directory run `node policy_model.js` and `shasum -a 256 -c MANIFEST.sha256` (Linux: `sha256sum -c`). No credentials or network needed.

This checks the playbook's own files. To check the recipe files in the ZIP too, run `grep '  recipes/' SOURCE.txt | sed 's/^ *//' | shasum -a 256 -c -` (Linux: end with `sha256sum -c -`).

## Recipes in this playbook

A recipe is a step-by-step procedure that several playbooks share. The release ZIP holds an unchanged copy of each one below, in `recipes/` beside this file. **All of them are drafts, and no independent check of them is recorded yet. Prepare and show, and stop before any effect.** Being in this release approves none of them.

| Recipe | Use it when | Version and status | In the ZIP | Use it for |
|---|---|---|---|---|
| [brief-and-scope](../../recipes/brief-and-scope/RECIPE.md) | Someone commissions work and it needs a one-page brief | v0.2.0-rc.1, candidate | `recipes/brief-and-scope/RECIPE.md` | Draft only: prepare and show |
| [durable-memory-and-resume](../../recipes/durable-memory-and-resume/RECIPE.md) | An agent must stop, hand over and carry on without losing its place | v0.3.0-rc.1, candidate | `recipes/durable-memory-and-resume/RECIPE.md` | Draft only: prepare and show |
| [trade-secret-capture](../../recipes/trade-secret-capture/RECIPE.md) | You record know-how that others do not have, or people join, move or leave | v0.1.0-rc.1, candidate | `recipes/trade-secret-capture/RECIPE.md` | Draft only: prepare and show |
| [versioning](../../recipes/versioning/RECIPE.md) | You change a document that the business relies on more than once | v0.1.0-rc.1, candidate | `recipes/versioning/RECIPE.md` | Draft only: prepare and show |

The ZIP also has `register-recurring-responsibility` (named by a recipe above; draft only: prepare and show) and the recipe contract, `recipes/recipe-contract/CONTRACT.md`, which holds the rules every recipe follows. `register-recurring-responsibility` names a Scheduler candidate and a defaults catalogue that are not published; the states that its step 6 needs are in its `templates/OCCURRENCE_RECORD.md`.

**Durable memory and resume:** keep a short memory index and resume point with the shared recipe `durable-memory-and-resume` ([`recipes/durable-memory-and-resume/`](../../recipes/durable-memory-and-resume/RECIPE.md)). Memory is a hint, never authority.

**Briefs and scoping (optional reference):** where it helps, the shared recipe `brief-and-scope` ([`recipes/brief-and-scope/`](../../recipes/brief-and-scope/RECIPE.md)) turns a commissioned request into a one-page brief, and a functional spec only where the work needs one. It adds no gate, step or requirement to this playbook and grants no authority.

**Versioning:** this playbook and the documents you build with it (SOPs, processes, policies, templates) follow one scheme, MAJOR.MINOR.PATCH, with drafts marked `-rc.N`; see the shared [versioning recipe](../../recipes/versioning/RECIPE.md) and [`core/VERSIONING.md`](https://github.com/krystianzajac/business-os/blob/legal-compliance-v1.0.0/core/VERSIONING.md).
