# IT and cybersecurity playbook v1.8.0

Template: START_HERE v2

IT and cybersecurity playbook v1.8.0, from AI Business OS, created by Krystian Zajac. https://github.com/krystianzajac/business-os. Licence: CC BY-SA 4.0 (software and scripts: Apache-2.0).

**Version 1.8.0, release tag `it-cybersecurity-v1.8.0`.** The rules, routes, agent roles and forms for this department. Every route starts switched off or in shadow mode, and the playbook grants no authority by itself: a person switches on what the agents may do. What is new is in [CHANGELOG.md](CHANGELOG.md), what was checked is in [VALIDATION.md](VALIDATION.md) and [REVIEW.md](REVIEW.md), and what to watch for is in [KNOWN_LIMITS.md](KNOWN_LIMITS.md). It requires the Common Architecture v0.2, revision 2026-11-30, SHA-256 `c3586548ea6c58343a82fbe2b1c4945d27846e8b07bca31ac84d710771988d15`. It is a separate page: [read it in the repository](https://github.com/krystianzajac/business-os/blob/main/core/v0.2-candidate/COMMON_ARCHITECTURE.md).

**In use today.** Krystian, who created this project, uses the Business OS playbooks on Krystian's own projects, in Krystian's own business and in businesses of friends. The Coding playbook is at the core of all of that work and has been tested on numerous projects.

**Links in this playbook** are written for the repository. In the ZIP, open a linked recipe in the `RECIPES/` folder beside this file. Any other link that leaves this playbook opens only in the [repository](https://github.com/krystianzajac/business-os/tree/main), on its main branch, which can be newer than this version.

**Use at your own risk.** This playbook is general information. It is not legal, financial, tax, employment, security or other professional advice. It is provided as is, without warranty of any kind. Whoever adopts it, and whoever runs agents with it, is responsible for what those agents do: test every route in shadow mode first, and keep the human approvals it names. To the extent the law allows, no liability is accepted for any loss or damage arising from its use. The full disclaimer is in the repository and in every release ZIP.

Read the [known limits](KNOWN_LIMITS.md) before relying on this playbook.

## Not met at 1.8.0

This playbook set the conditions and limits below for its own release, adoption or live use. Version 1.8.0 carries them over from 1.0.0 unchanged. The conditions are not met, except for a check marked as done in its row, and the limits still apply. The text of this version has these conditions not met. **Every condition must be met before live use.** Where one says "release" or "adoption", it now applies before live use.

| Condition or limit, word for word | Where |
|---|---|
| "Do not install as an approved standard; reconcile with the adopted common version before release and keep any stronger existing control." | this page |
| "adoption BLOCKED pending central decision." | [VALIDATION.md](VALIDATION.md) |
| "Adversarial review PASS (not independent); independent review BLOCKED." | [VALIDATION.md](VALIDATION.md) |
| "Operating model PASS design; real triggers BLOCKED." | [VALIDATION.md](VALIDATION.md) |
| "Routes PASS design; enforcement BLOCKED." | [VALIDATION.md](VALIDATION.md) |
| "AGENT_ACCEPTANCE and LIVE_INTEGRATION BLOCKED." | [VALIDATION.md](VALIDATION.md) |
| "Credential isolation SPECIFIED and model-tested; live BLOCKED." | [VALIDATION.md](VALIDATION.md) |
| "multi-turn agent tests BLOCKED." | [VALIDATION.md](VALIDATION.md) |
| "Run the ten credential isolation tests, CI-01 to CI-10, in a sandbox with disposable canaries and test identities authorised for the drill." | [DEPLOYMENT.md](DEPLOYMENT.md). The ten tests and their expected results are in [FORMS/AGENT_CREDENTIAL_ISSUANCE_RECORD.md](FORMS/AGENT_CREDENTIAL_ISSUANCE_RECORD.md), section 5. |
| Human cover for incidents: "If none exists, high-risk routes stay held." | [DEPLOYMENT.md](DEPLOYMENT.md) |
| "Copy-ready adoption instruction (only after reviewed release)" | this page |
| "No live action until the route's installation gate is passed." | this page |
| "No production, compliance or certification claim." | [VALIDATION.md](VALIDATION.md) |
| "No clean ZIP extraction test; no repository CI run locally." | [VALIDATION.md](VALIDATION.md) (done for 1.0.0: clean extraction and CI run) |

Status: text only, no operational authorisation. Compatibility target: Common Architecture v0.2 candidate revision 2026-11-30 ([in the repository](https://github.com/krystianzajac/business-os/blob/main/core/v0.2-candidate/COMMON_ARCHITECTURE.md), not in the download), including XFI-02 (IT owns cyber containment inside a coordinated incident), its credential isolation tests and its rules against a mission drifting step by step. The ten tests and their expected results are in [FORMS/AGENT_CREDENTIAL_ISSUANCE_RECORD.md](FORMS/AGENT_CREDENTIAL_ISSUANCE_RECORD.md), section 5. Agents share no credentials or identities, and a lead holds keys only under an approved, scoped, expiring profile entry. Released pins are unchanged. Reconcile with the adopted common version before release and keep any stronger existing control.

## How we work

These four principles apply to all work under this playbook. They never override a safety rule or an approval.

- 🐸 **Boiling Frog Protocol: stay focused.** Compare the work with the last plan the owner approved, not with last week. Report slow drift before it becomes a crisis.
- ✂️ **Ruthless Simplicity Protocol: keep it simple.** Delete or simplify before you add. Never remove a safeguard to make something simpler.
- 🏀 **Ball Non-Dropping Protocol: never drop a ball.** Give every commitment an owner and a date. Say at once when it is late or blocked.
- **Kitchen Council: decide better together.** For a decision that is hard or costly to reverse, ask for independent views before anyone sees the others, and keep the disagreements. The owner decides, not the council.

## Adoption instruction

Copy-ready adoption instruction (only after reviewed release):
> Adopt the pinned IT and cybersecurity playbook alongside our existing IT systems, identity provider and security policies. Take responsibility for knowing what we run, who and what can access it, keeping it patched, backed up, observable and recoverable, and containing cyber incidents fast without causing new harm. Read [CORE_RULES.md](CORE_RULES.md), [MASTER_PLAYBOOK.md](MASTER_PLAYBOOK.md), the private profile and the relevant route in [ROUTES.md](ROUTES.md). Establish entity, environments, authoritative systems, actual identities and accountable owners first. Start read-only inventory and gap work immediately. Never issue, widen or reuse a credential, change access, run a security test or touch a host without the authority the route requires. Escalate genuine exceptions, not routine work. No live action until the route's installation gate is passed.

First session or resume: verify your own effective identity and scope (not the one you were told), current policy epoch and revocation list, open incidents, leases and unresolved actions. Load only your role and the triggered route. Record which lessons you actually applied.

## Reading order

1. Always: this file and [CORE_RULES.md](CORE_RULES.md).
2. Your role file, listed in [AGENTS/README.md](AGENTS/README.md). The Lead also reads [MASTER_PLAYBOOK.md](MASTER_PLAYBOOK.md) and, on a new installation, [BOOTSTRAP/FIRST_HOUR.md](BOOTSTRAP/FIRST_HOUR.md).
3. When the task needs it: the route in [ROUTES.md](ROUTES.md) and the recipes and forms it links. [COOKBOOK.md](COOKBOOK.md) lists every recipe used here.

Load [CONTROL_AND_INTERFACES.md](CONTROL_AND_INTERFACES.md) for any identity, access, containment, restore or cross-functional handoff.

## What is in this package

- **Rules and control:** [CORE_RULES.md](CORE_RULES.md) (mandatory), [MASTER_PLAYBOOK.md](MASTER_PLAYBOOK.md) (scope, roles, risk, cadence, scorecard), [ROUTES.md](ROUTES.md) (IT01 to IT12 and optional modules, each with a Forms line), [COOKBOOK.md](COOKBOOK.md) (shared recipes used here), [CONTROL_AND_INTERFACES.md](CONTROL_AND_INTERFACES.md) (authority, modes, reserved decisions, isolation profiles P0 to P2, cross-functional handoffs), [CONFIG.example.json](CONFIG.example.json) (private copy only, everything disabled).
- **Roles:** [AGENTS/](AGENTS/README.md), one installable file per agent role and human role cards ([AGENTS/human-roles.md](AGENTS/human-roles.md)).
- **Set-up:** [BOOTSTRAP/FIRST_HOUR.md](BOOTSTRAP/FIRST_HOUR.md) (thirteen owner questions with safe defaults, day-one minimum, before first live action), then [DEPLOYMENT.md](DEPLOYMENT.md) (bootstrap, qualification, recovery, emergency stop).
- **Practitioner forms:** [FORMS/](FORMS/README.md), fourteen artefacts (asset and SaaS register, office and endpoint baseline, tool lifecycle record, service desk and awareness programme, security test and disclosure, system assurance review and IT plan, joiner, mover, leaver checklist, agent credential issuance record, quarterly access review, security incident runbook, backup and restore test record, supplier and model-provider questionnaire, UK Cyber Essentials readiness, tabletop exercise script), each with a worked example for the fictional company Fernhill ([FORMS/README.md](FORMS/README.md)). Forms never grant authority; keep filled copies in the business's own workspace, not in the installed package.
- **Evidence and housekeeping:** [VALIDATION.md](VALIDATION.md), [REVIEW.md](REVIEW.md), [KNOWN_LIMITS.md](KNOWN_LIMITS.md), [policy_model.js](policy_model.js) (evidence), [UPSTREAM.md](UPSTREAM.md) (proposed common changes, not applied), [WHY_THIS_PLAYBOOK_EXISTS.md](WHY_THIS_PLAYBOOK_EXISTS.md) (rationale and lessons), [CHANGELOG.md](CHANGELOG.md), [NOTICE.md](NOTICE.md), [MANIFEST.sha256](MANIFEST.sha256) (excludes itself).

## Check the package

Check from a complete extraction: `shasum -a 256 -c MANIFEST.sha256` (Linux: `sha256sum -c MANIFEST.sha256`) and `node policy_model.js`. No credentials, network or file writes needed.

This checks the playbook's own files. To check the recipe files in the ZIP too, run `grep '  RECIPES/' SOURCE.txt | sed 's/^ *//' | shasum -a 256 -c -` (Linux: end with `sha256sum -c -`).

## Spend fewer tokens

Read the route and the form in hand, not the whole package. Always read in full, never cut: [CORE_RULES.md](CORE_RULES.md), the exact frozen revision under review, the evidence it cites, the authority record, the policy epoch and revocation list, and any hold. A summary may replace a long page only for orientation, never for a check or a decision. Nothing about token use has been measured for this playbook: NOT CHECKED.

## Recipes in this playbook

A recipe is a step-by-step procedure, usually for one department, that other playbooks can include where it fits. The download includes each recipe this playbook uses, exactly as published, in `RECIPES/` beside this file. **All of them are drafts, and no independent check of them is recorded yet. Prepare and show, and stop before any effect.** Three recipes, `work-with-other-agents`, `one-task-list` and `one-list-of-decisions`, say in their own first step what this stops and what goes on, such as asking another agent; there, that first step counts. Being in this release approves none of them.

| Recipe | Use it when | Version and status | In the ZIP | Use it for |
|---|---|---|---|---|
| [agent-runtime-upgrade](../../recipes/agent-runtime-upgrade/RECIPE.md) | A long-running agent moves to a new version of its runtime | v0.1.0-rc.1, candidate | `RECIPES/agent-runtime-upgrade/RECIPE.md` | Draft only: prepare and show |
| [brief-and-scope](../../recipes/brief-and-scope/RECIPE.md) | Someone commissions work and it needs a one-page brief | v0.2.0-rc.1, candidate | `RECIPES/brief-and-scope/RECIPE.md` | Draft only: prepare and show |
| [durable-memory-and-resume](../../recipes/durable-memory-and-resume/RECIPE.md) | An agent must stop, hand over and carry on without losing its place | v0.3.0-rc.1, candidate | `RECIPES/durable-memory-and-resume/RECIPE.md` | Draft only: prepare and show |
| [onboard-agent-identity](../../recipes/onboard-agent-identity/RECIPE.md) | A new agent joins, or an agent uses a person's login | v0.1.0-rc.1, candidate (draft, not approved) | `RECIPES/onboard-agent-identity/RECIPE.md` | Draft only: prepare and show |
| [qualify-agent-for-role](../../recipes/qualify-agent-for-role/RECIPE.md) | An agent first takes a role, or its performance is in question | v0.3.0-rc.2, candidate (draft, not approved) | `RECIPES/qualify-agent-for-role/RECIPE.md` | Draft only: prepare and show |
| [versioning](../../recipes/versioning/RECIPE.md) | You change a document that the business relies on more than once | v0.1.0-rc.1, candidate | `RECIPES/versioning/RECIPE.md` | Draft only: prepare and show |
| [stay-current](../../recipes/stay-current/RECIPE.md) | You set up the playbook and want to hear when a newer version is published | v0.1.0-rc.1, candidate | `RECIPES/stay-current/RECIPE.md` | Draft only: prepare and show |
| [copywriting](../../recipes/copywriting/RECIPE.md) | You write anything another person will read | v0.1.0-rc.1, candidate | `RECIPES/copywriting/RECIPE.md` | Draft only: prepare and show |
| [weekly-retro](../../recipes/weekly-retro/RECIPE.md) | You hold the weekly retro | v0.1.0-rc.1, candidate | `RECIPES/weekly-retro/RECIPE.md` | Draft only: prepare and show |
| [one-list-of-decisions](../../recipes/one-list-of-decisions/RECIPE.md) | More than one agent works for a person | v0.1.0-rc.1, candidate | `RECIPES/one-list-of-decisions/RECIPE.md` | Draft only: prepare and show |
| [work-with-other-agents](../../recipes/work-with-other-agents/RECIPE.md) | More than one agent works for a person or on one result | v0.1.0-rc.1, candidate | `RECIPES/work-with-other-agents/RECIPE.md` | Draft only: prepare and show |
| [one-task-list](../../recipes/one-task-list/RECIPE.md) | More than one worker, person or agent, can pick up the same work | v0.1.0-rc.1, candidate | `RECIPES/one-task-list/RECIPE.md` | Draft only: prepare and show |
| [company-knowledge-pages](../../recipes/company-knowledge-pages/RECIPE.md) | More than one person or agent relies on the same facts, such as prices or opening times | v0.1.0-rc.1, candidate | `RECIPES/company-knowledge-pages/RECIPE.md` | Draft only: prepare and show |

**Check for a newer version by hand:** open the [published release list](https://raw.githubusercontent.com/krystianzajac/business-os/main/releases.json), find this playbook's entry, take its published version (the entry's own `version` when `published` is true, otherwise `last_published.version`; an entry for a candidate keeps the last published version there), and compare it with the number in the first line of this file. If the list shows a newer one, read that version's change log, section "If you are on", before you change anything. The shared recipe `stay-current` does this check on a schedule and asks the owner before any upgrade. Nothing here installs a version by itself.

The ZIP also has `agent-teams`, `independent-parallel-verification`, `keep-every-promise`, `register-recurring-responsibility`, `research-notebook` and `trade-secret-capture` (named by a recipe above; draft only: prepare and show) and the recipe contract, `RECIPES/recipe-contract/CONTRACT.md`, which holds the rules every recipe follows. `register-recurring-responsibility` names a Scheduler candidate and a defaults catalogue that are not published; the states that its step 6 needs are in its `templates/OCCURRENCE_RECORD.md`.

**Durable memory and resume:** keep a short memory index and resume point with the shared recipe `durable-memory-and-resume` ([`recipes/durable-memory-and-resume/`](../../recipes/durable-memory-and-resume/RECIPE.md)). Memory is a hint, never authority.

**Briefs and scoping (optional reference):** where it helps, the shared recipe `brief-and-scope` ([`recipes/brief-and-scope/`](../../recipes/brief-and-scope/RECIPE.md)) turns a commissioned request into a one-page brief, and a functional spec only where the work needs one. It adds no gate, step or requirement to this playbook and grants no authority.

**Versioning:** this playbook and the documents you build with it (SOPs, processes, policies, templates) follow one scheme, MAJOR.MINOR.PATCH, with drafts marked `-rc.N`; see the shared [versioning recipe](../../recipes/versioning/RECIPE.md) and [`core/VERSIONING.md`](https://github.com/krystianzajac/business-os/blob/main/core/VERSIONING.md).
