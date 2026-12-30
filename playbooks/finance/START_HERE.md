# Finance and fundraising playbook v1.7.1

Template: START_HERE v2

Finance and fundraising playbook v1.7.1, from AI Business OS, created by Krystian Zajac. https://github.com/krystianzajac/business-os. Licence: CC BY-SA 4.0 (software and scripts: Apache-2.0).

**Version 1.7.1, release tag `finance-v1.7.1`.** The rules, routes, agent roles and forms for this department. Every route starts switched off or in shadow mode, and the playbook grants no authority by itself: a person switches on what the agents may do. What is new is in [CHANGELOG.md](CHANGELOG.md), what was checked is in [VALIDATION.md](VALIDATION.md) and [REVIEW.md](REVIEW.md), and what to watch for is in [KNOWN_LIMITS.md](KNOWN_LIMITS.md). It requires the Common Architecture v0.2, revision 2026-11-30, SHA-256 `c3586548ea6c58343a82fbe2b1c4945d27846e8b07bca31ac84d710771988d15`. It is a separate page: [read it in the repository](https://github.com/krystianzajac/business-os/blob/main/core/v0.2-candidate/COMMON_ARCHITECTURE.md).

**In use today.** Krystian, who created this project, uses the Business OS playbooks on Krystian's own projects, in Krystian's own business and in businesses of friends. The Coding playbook is at the core of all of that work and has been tested on numerous projects.

**Links in this playbook** are written for the repository. In the ZIP, open a linked recipe in the `RECIPES/` folder beside this file. Any other link that leaves this playbook opens only in the [repository](https://github.com/krystianzajac/business-os/tree/main), on its main branch, which can be newer than this version.

**Use at your own risk.** This playbook is general information. It is not legal, financial, tax, employment, security or other professional advice. It is provided as is, without warranty of any kind. Whoever adopts it, and whoever runs agents with it, is responsible for what those agents do: test every route in shadow mode first, and keep the human approvals it names. To the extent the law allows, no liability is accepted for any loss or damage arising from its use. The full disclaimer is in the repository and in every release ZIP.

Read the [known limits](KNOWN_LIMITS.md) before relying on this playbook.

## Not met at 1.7.1

This playbook set the conditions and limits below for its own release, adoption or live use. Version 1.7.1 carries them over unchanged from the previous release. The conditions are not met, except for a check marked as done in its row, and the limits still apply. The text of this version has these conditions not met. **Every condition must be met before live use.** Where one says "release" or "adoption", it now applies before live use.

| Condition or limit, word for word | Where |
|---|---|
| "Before any release, reconcile this package with the adopted contract and pin that; keep any stronger existing control." | [COMMON_PIN.md](COMMON_PIN.md) |
| "Do not install as an approved standard. Reconcile against the adopted common version before release; retain existing stronger controls." | this page |
| "Approved common version, independent architectural review, current provider/jurisdiction capability, authenticated policies and real negative drills required before release or live enablement." | [VALIDATION.md](VALIDATION.md) |
| "Adversarial review PASS author-led design pass; independent reviewer BLOCKED pending central review (maintainer)." | [VALIDATION.md](VALIDATION.md) |
| "Release/merge not authorised." | [VALIDATION.md](VALIDATION.md) |
| "adoption reconciliation BLOCKED pending central decision (maintainer)." | [VALIDATION.md](VALIDATION.md) |
| "central review must reconcile changes before adoption." | [UPSTREAM.md](UPSTREAM.md) |
| "Candidate common contract must first be adopted and reconciled." | [DEPLOYMENT.md](DEPLOYMENT.md) |
| "AGENT_ACCEPTANCE and LIVE_INTEGRATION: not executed, blocked pending real installation and approved sandbox. All live routes disabled." | [VALIDATION.md](VALIDATION.md) |
| "Operating model PASS design (Master/Deployment); real triggers BLOCKED (IT)." | [VALIDATION.md](VALIDATION.md) |
| "Routes PASS design (Routes/Control); enforcement BLOCKED (finance owner/IT)." | [VALIDATION.md](VALIDATION.md) |
| The one-signer payment route stays off: "pending independent review of the bounded design added on 2026-11-29 to limit single-signer payments, and a real trial that exercises payment lines through it." | [VALIDATION.md](VALIDATION.md) |
| "Copy-ready adoption instruction (only after reviewed release)" | this page |
| "No live action until the relevant installation gate is passed." | this page |
| The policy model: "Never deploy it as middleware." | [VALIDATION.md](VALIDATION.md) |
| "No production readiness." | [VALIDATION.md](VALIDATION.md) |
| "no clean extraction ZIP test" | [VALIDATION.md](VALIDATION.md) (done at the previous release: clean extraction) |
| "no standalone ZIP verified (architect)" | [VALIDATION.md](VALIDATION.md) (done at the previous release: clean extraction) |

Status: text only, no operational authorisation. Compatibility target: Common Architecture v0.2 candidate amendment, revision 2026-11-30 (adds XFI-01..07; reconciliation table in [VALIDATION.md](VALIDATION.md)). First written against an earlier revision; that revision and released pins are unchanged. Reconcile against the adopted common version before release; retain existing stronger controls.

## How we work

These four principles apply to all work under this playbook. They never override a safety rule or an approval.

- 🐸 **Boiling Frog Protocol: stay focused.** Compare the work with the last plan the owner approved, not with last week. Report slow drift before it becomes a crisis.
- ✂️ **Ruthless Simplicity Protocol: keep it simple.** Delete or simplify before you add. Never remove a safeguard to make something simpler.
- 🏀 **Ball Non-Dropping Protocol: never drop a ball.** Give every commitment an owner and a date. Say at once when it is late or blocked.
- **Kitchen Council: decide better together.** For a decision that is hard or costly to reverse, ask for independent views before anyone sees the others, and keep the disagreements. The owner decides, not the council.

## Adoption instruction

Take the role of the Finance Lead ([AGENTS/lead.md](AGENTS/lead.md)). Inspect first the existing ledger, bank, payroll and contract records, the statutory calendar, and who is named for each row of "People and routes" in [AGENTS/README.md](AGENTS/README.md). You may read, reconcile and draft (cash forecasts, close packs, payment proposals) in shadow mode. Bring to a person every decision that is theirs: payments, beneficiary changes, payroll, filings, signing, commitments beyond the mandate and anything that leaves the workspace. Stronger local safeguards stay.

Copy-ready adoption instruction (only after reviewed release):
> Adopt the pinned Finance playbook alongside our existing finance systems and authenticated policies. Take responsibility for accurate records, liquidity, obligations and useful financial decisions; run the optional fundraising module only when mandated. Read [CORE_RULES.md](CORE_RULES.md), [MASTER_PLAYBOOK.md](MASTER_PLAYBOOK.md), the private profile and relevant route in [ROUTES.md](ROUTES.md). Establish entity, jurisdiction, authoritative sources, real permissions and accountable owners first. Start safe read-only work immediately; never infer permission to post, pay, contact, sign or file. Use earned route-specific autonomy, independent assurance and the company-wide commitment control. Escalate genuine exceptions, not routine work. No live action until the relevant installation gate is passed.

First session/resume: check identity, current policy and revocations, authoritative task/finance state, leases and unresolved writes; load only the role and relevant route. Check lessons and record actual application, not ritual citations. Lead selects the highest-value ready work. Keep one decision queue; continue unrelated safe work.

## Reading order

1. Always: this file and [CORE_RULES.md](CORE_RULES.md).
2. Your role file, listed in [AGENTS/README.md](AGENTS/README.md). The Lead also reads [MASTER_PLAYBOOK.md](MASTER_PLAYBOOK.md) and, on a new installation, [BOOTSTRAP/FIRST_HOUR.md](BOOTSTRAP/FIRST_HOUR.md).
3. When the task needs it: the route in [ROUTES.md](ROUTES.md) and the recipes and forms it links. [COOKBOOK.md](COOKBOOK.md) lists every recipe used here.

Also load [CONTROL_AND_INTERFACES.md](CONTROL_AND_INTERFACES.md) for any commitment, payment, handoff or external action.

## What is in this package

- **Rules and control:** [CORE_RULES.md](CORE_RULES.md) (mandatory), [MASTER_PLAYBOOK.md](MASTER_PLAYBOOK.md) (scope, roles, risk and authority, goals, loops and graphs, work engine, scorecard), [ROUTES.md](ROUTES.md) (R01 to R14, each with a Forms line), [COOKBOOK.md](COOKBOOK.md) (shared recipes used here), [CONTROL_AND_INTERFACES.md](CONTROL_AND_INTERFACES.md) (authority, exposure, records, cross-team handoffs, segregation of duties, incident path).
- **Pin and configuration:** [COMMON_PIN.md](COMMON_PIN.md) (pins the common architecture candidate at revision 2026-11-30; no bundled copy), [CONFIG.example.json](CONFIG.example.json) (private copy only).
- **Roles:** [AGENTS/](AGENTS/README.md), one installable file per role, a small-team pooled specialist and human role cards ([AGENTS/human-roles.md](AGENTS/human-roles.md)).
- **Set-up:** [BOOTSTRAP/FIRST_HOUR.md](BOOTSTRAP/FIRST_HOUR.md) (thirteen owner questions with safe defaults, day-one minimum, before first live action), then [DEPLOYMENT.md](DEPLOYMENT.md) (bootstrap/recovery).
- **Practitioner forms:** [FORMS/](FORMS/README.md), seventeen artefacts (everyday finance policies, banking, treasury and insurance register, set-up and control calendar, customer account checks, grants and tax relief, equity, second-country entity, 13-week cash flow, month-end close, budget, board pack, unit economics, credit control, payment run, UK VAT preparation, spend request and supplier set-up, optional data room), each with a worked example for the fictional company Fernhill ([FORMS/README.md](FORMS/README.md)).
- **Evidence and housekeeping:** [VALIDATION.md](VALIDATION.md) and [policy_model.js](policy_model.js) (evidence), [REVIEW.md](REVIEW.md), [KNOWN_LIMITS.md](KNOWN_LIMITS.md), [UPSTREAM.md](UPSTREAM.md) (proposed changes only), [WHY_THIS_PLAYBOOK_EXISTS.md](WHY_THIS_PLAYBOOK_EXISTS.md) (rationale), [CHANGELOG.md](CHANGELOG.md), [NOTICE.md](NOTICE.md), [MANIFEST.sha256](MANIFEST.sha256). The manifest excludes itself.

To check the package, from complete extraction run `sha256sum -c MANIFEST.sha256` (macOS: `shasum -a 256 -c MANIFEST.sha256`) and `node policy_model.js`. No credentials or network needed.

This checks the playbook's own files. To check the recipe files in the ZIP too, run `grep '  RECIPES/' SOURCE.txt | sed 's/^ *//' | shasum -a 256 -c -` (Linux: end with `sha256sum -c -`).

## Spend fewer tokens

Read the route and the form in hand, not the whole package. Always read in full, never cut: [CORE_RULES.md](CORE_RULES.md), [CONTROL_AND_INTERFACES.md](CONTROL_AND_INTERFACES.md) for any commitment, payment, handoff or external action, the exact frozen revision under review, the evidence it cites, the authority record and any hold. A summary may replace a long page only for orientation, never for a check or a decision. Nothing about token use has been measured for this playbook: NOT CHECKED.

## Recipes in this playbook

A recipe is a step-by-step procedure, usually for one department, that other playbooks can include where it fits. The download includes each recipe this playbook uses, exactly as published, in `RECIPES/` beside this file. **All of them are drafts, and no independent check of them is recorded yet. Prepare and show, and stop before any effect.** Three recipes, `work-with-other-agents`, `one-task-list` and `one-list-of-decisions`, say in their own first step what this stops and what goes on, such as asking another agent; there, that first step counts. Being in this release approves none of them.

| Recipe | Use it when | Version and status | In the ZIP | Use it for |
|---|---|---|---|---|
| [ai-opportunity-review](../../recipes/ai-opportunity-review/RECIPE.md) | You look for places where AI could help a function, or someone proposes a new AI tool | v0.1.0-rc.1, candidate | `RECIPES/ai-opportunity-review/RECIPE.md` | Draft only: prepare and show |
| [brief-and-scope](../../recipes/brief-and-scope/RECIPE.md) | Someone commissions work and it needs a one-page brief | v0.2.0-rc.1, candidate | `RECIPES/brief-and-scope/RECIPE.md` | Draft only: prepare and show |
| [choose-follow-up-route](../../recipes/choose-follow-up-route/RECIPE.md) | You draft follow-ups to people you have been in touch with | v0.1.0-rc.1, candidate | `RECIPES/choose-follow-up-route/RECIPE.md` | Draft only: prepare and show |
| [durable-memory-and-resume](../../recipes/durable-memory-and-resume/RECIPE.md) | An agent must stop, hand over and carry on without losing its place | v0.3.0-rc.1, candidate | `RECIPES/durable-memory-and-resume/RECIPE.md` | Draft only: prepare and show |
| [label-financial-figures](../../recipes/label-financial-figures/RECIPE.md) | A figure goes into a report, a model, a slide or a message | v0.1.0-rc.1, candidate | `RECIPES/label-financial-figures/RECIPE.md` | Draft only: prepare and show |
| [register-recurring-responsibility](../../recipes/register-recurring-responsibility/RECIPE.md) | A duty comes back on a schedule and must not be forgotten | v0.2.0-rc.1, candidate | `RECIPES/register-recurring-responsibility/RECIPE.md` | Draft only: prepare and show |
| [screen-and-enrich-contact-list](../../recipes/screen-and-enrich-contact-list/RECIPE.md) | You enrich or stage a list of investors or other contacts | v0.1.0-rc.1, candidate | `RECIPES/screen-and-enrich-contact-list/RECIPE.md` | Draft only: prepare and show |
| [verify-contact-and-pipeline-history](../../recipes/verify-contact-and-pipeline-history/RECIPE.md) | You are about to say that someone was contacted, replied or is new | v0.1.0-rc.1, candidate | `RECIPES/verify-contact-and-pipeline-history/RECIPE.md` | Draft only: prepare and show |
| [versioning](../../recipes/versioning/RECIPE.md) | You change a document that the business relies on more than once | v0.1.0-rc.1, candidate | `RECIPES/versioning/RECIPE.md` | Draft only: prepare and show |
| [stay-current](../../recipes/stay-current/RECIPE.md) | You set up the playbook and want to hear when a newer version is published | v0.1.0-rc.1, candidate | `RECIPES/stay-current/RECIPE.md` | Draft only: prepare and show |
| [copywriting](../../recipes/copywriting/RECIPE.md) | You write anything another person will read | v0.1.0-rc.1, candidate | `RECIPES/copywriting/RECIPE.md` | Draft only: prepare and show |
| [weekly-retro](../../recipes/weekly-retro/RECIPE.md) | You hold the weekly retro | v0.1.0-rc.1, candidate | `RECIPES/weekly-retro/RECIPE.md` | Draft only: prepare and show |
| [one-list-of-decisions](../../recipes/one-list-of-decisions/RECIPE.md) | More than one agent works for a person | v0.1.0-rc.1, candidate | `RECIPES/one-list-of-decisions/RECIPE.md` | Draft only: prepare and show |
| [work-with-other-agents](../../recipes/work-with-other-agents/RECIPE.md) | More than one agent works for a person or on one result | v0.1.0-rc.1, candidate | `RECIPES/work-with-other-agents/RECIPE.md` | Draft only: prepare and show |
| [one-task-list](../../recipes/one-task-list/RECIPE.md) | More than one worker, person or agent, can pick up the same work | v0.1.0-rc.1, candidate | `RECIPES/one-task-list/RECIPE.md` | Draft only: prepare and show |
| [company-knowledge-pages](../../recipes/company-knowledge-pages/RECIPE.md) | More than one person or agent relies on the same facts, such as prices or opening times | v0.1.0-rc.1, candidate | `RECIPES/company-knowledge-pages/RECIPE.md` | Draft only: prepare and show |
| [one-job-several-departments](../../recipes/one-job-several-departments/RECIPE.md) | Several departments have something due to one customer | v0.1.0-rc.1, candidate | `RECIPES/one-job-several-departments/RECIPE.md` | Draft only: prepare and show |

**Check for a newer version by hand:** open the [published release list](https://raw.githubusercontent.com/krystianzajac/business-os/main/releases.json), find this playbook's entry, take its published version (the entry's own `version` when `published` is true, otherwise `last_published.version`; an entry for a candidate keeps the last published version there), and compare it with the number in the first line of this file. If the list shows a newer one, read that version's change log, section "If you are on", before you change anything. The shared recipe `stay-current` does this check on a schedule and asks the owner before any upgrade. Nothing here installs a version by itself.

The ZIP also has `agent-runtime-upgrade`, `agent-teams`, `keep-every-promise`, `research-notebook` and `trade-secret-capture` (named by a recipe above; draft only: prepare and show) and the recipe contract, `RECIPES/recipe-contract/CONTRACT.md`, which holds the rules every recipe follows. `register-recurring-responsibility` names a Scheduler candidate and a defaults catalogue that are not published; the states that its step 6 needs are in its `templates/OCCURRENCE_RECORD.md`.

**Durable memory and resume:** keep a short memory index and resume point with the shared recipe `durable-memory-and-resume` ([`recipes/durable-memory-and-resume/`](../../recipes/durable-memory-and-resume/RECIPE.md)). Memory is a hint, never authority.

**Briefs and scoping (optional reference):** where it helps, the shared recipe `brief-and-scope` ([`recipes/brief-and-scope/`](../../recipes/brief-and-scope/RECIPE.md)) turns a commissioned request into a one-page brief, and a functional spec only where the work needs one. It adds no gate, step or requirement to this playbook and grants no authority.

**Versioning:** this playbook and the documents you build with it (SOPs, processes, policies, templates) follow one scheme, MAJOR.MINOR.PATCH, with drafts marked `-rc.N`; see the shared [versioning recipe](../../recipes/versioning/RECIPE.md) and [`core/VERSIONING.md`](https://github.com/krystianzajac/business-os/blob/main/core/VERSIONING.md).
