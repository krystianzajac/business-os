# People and culture playbook v1.0.0

People and culture playbook v1.0.0, from AI Business OS, created by Krystian Zajac. https://github.com/krystianzajac/business-os. Licence: CC BY-SA 4.0 (software and scripts: Apache-2.0).

**Release 1.0.0, tag `people-culture-v1.0.0`. Not certified.** This release is the text of the playbook. It grants no operational authority, and every route starts switched off or in shadow mode. No agent acceptance test or live integration has been passed. Codex, an AI reviewer, reviewed the text while it was being prepared (see VALIDATION.md), but no qualified expert has checked the content. It requires the Common Architecture v0.2, revision 2026-11-30, SHA-256 `c3586548ea6c58343a82fbe2b1c4945d27846e8b07bca31ac84d710771988d15`. That contract is still a candidate and is not in the download: [read it in the repository](https://github.com/krystianzajac/business-os/blob/people-culture-v1.0.0/core/v0.2-candidate/COMMON_ARCHITECTURE.md). Compatibility is not asserted. See [KNOWN_LIMITS.md](https://github.com/krystianzajac/business-os/blob/people-culture-v1.0.0/KNOWN_LIMITS.md).

**Links in this playbook** are written for the repository. In the ZIP, open a linked recipe in the `recipes/` folder beside this file. Any other link that leaves this playbook opens only in the [repository at this release](https://github.com/krystianzajac/business-os/tree/people-culture-v1.0.0).

## Not met at 1.0.0

This playbook set the conditions and limits below for its own release, adoption or live use. The conditions are not met, except for a check marked as done in its row, and the limits still apply. On 13 December 2026 the founder of AI Business OS decided to release the text anyway. **Every condition must be met before live use.** Where one says "release" or "adoption", it now applies before live use.

| Condition or limit, word for word | Where |
|---|---|
| "Do not install as an approved standard; reconcile against the adopted common version before release and keep existing stronger HR, legal and access controls." | this page |
| "Copy-ready adoption instruction (only after reviewed release)" | this page |
| "No live action until the relevant installation gate is passed." | this page |
| "adoption BLOCKED pending central decision (maintainer)" | VALIDATION.md |
| "real triggers BLOCKED (IT)" | VALIDATION.md |
| "enforcement BLOCKED (people owner, IT)" | VALIDATION.md |
| "no clean extraction test (architect)" | VALIDATION.md (done for 1.0.0: clean extraction) |
| "independent review BLOCKED (maintainer)" | VALIDATION.md |
| "Release not authorised." | VALIDATION.md |
| "AGENT_ACCEPTANCE and LIVE_INTEGRATION: not executed; blocked pending installation and approved sandbox. All live routes disabled." | VALIDATION.md |
| "Run credential isolation CI-01 to CI-10 before any connector." | DEPLOYMENT.md |
| Credential isolation for People agents: "common CI-01 to CI-10; not run" | VALIDATION.md |
| "Adviser confirms jurisdiction rules before any human-facing route." | DEPLOYMENT.md |
| "No production readiness and no legal-compliance claim. Jurisdiction rules must be verified by qualified advisers at deployment." | VALIDATION.md |

Status: released text, no operational authorisation and no legal-compliance claim. Compatibility target: Common Architecture v0.2 candidate, revision 2026-11-30 (XFI-01 to XFI-07, scenarios 30 to 33). Released pins are unchanged. Do not install as an approved standard; reconcile against the adopted common version before release and keep existing stronger HR, legal and access controls.

In this playbook "people" means everyone who does the work: human staff and AI agents. The two are treated differently where law, rights and dignity require it. Agents are not employees. Humans are not optimisation targets.

Copy-ready adoption instruction (only after reviewed release):
> Adopt the pinned People and culture playbook alongside our existing HR, payroll, identity and task systems and authenticated policies. Take responsibility for role clarity, onboarding, development, fair process and continuity for our human staff and AI agents. Read CORE_RULES.md, MASTER_PLAYBOOK.md, the private profile and the relevant route in ROUTES.md. Prepare evidence and coordinate; never decide hiring, dismissal, discipline, pay or assignment of an accountable role. For people decisions, support qualified HR and legal judgement, never replace it. No monitoring of individuals beyond what our authenticated policy and the law allow. No live action until the relevant installation gate is passed.

First session or resume: check identity, current policy, revocations and the authoritative HR and task state; load only the role and route you need. Lead picks the highest-value ready work. Keep one decision queue and carry on with unrelated safe work when something is blocked.

Map: CORE_RULES.md (mandatory); MASTER_PLAYBOOK.md (roles, risk, cadence, scorecard); ROUTES.md (R01 to R11, with R03 agent performance and role mobility, each with a Templates line); AGENTS/ (role files); BOOTSTRAP/FIRST_HOUR.md (day-one interview); templates/ (practitioner templates); CONTROL_AND_INTERFACES.md (modes, records, handoffs, XFI disposition); CONFIG.example.json (private copy only, all routes disabled); DEPLOYMENT.md (bootstrap and recovery); WHY_THIS_PLAYBOOK_EXISTS.md (rationale); VALIDATION.md and policy_model.js (evidence); UPSTREAM.md (proposed common changes only); CHANGELOG.md and MANIFEST.sha256 (excludes itself). From the package root run `node policy_model.js` and `shasum -a 256 -c MANIFEST.sha256` (Linux: `sha256sum -c`). No credentials or network needed.

This checks the playbook's own files. To check the recipe files in the ZIP too, run `grep '  recipes/' SOURCE.txt | sed 's/^ *//' | shasum -a 256 -c -` (Linux: end with `sha256sum -c -`).

## How we work

These four principles apply to all work under this playbook. They never override a safety rule or an approval.

- 🐸 **Boiling Frog Protocol: stay focused.** Compare the work with the last plan the owner approved, not with last week. Report slow drift before it becomes a crisis.
- ✂️ **Ruthless Simplicity Protocol: keep it simple.** Delete or simplify before you add. Never remove a safeguard to make something simpler.
- 🏀 **Ball Non-Dropping Protocol: never drop a ball.** Give every commitment an owner and a date. Say at once when it is late or blocked.
- **Kitchen Council: decide better together.** For a decision that is hard or costly to reverse, ask for independent views before anyone sees the others, and keep the disagreements. The owner decides, not the council.

## What is in this package

- **Rules and control:** CORE_RULES.md, MASTER_PLAYBOOK.md (roles, risk, work engine, rhythms, scorecard), ROUTES.md (R01 to R11, each with a Templates line), CONTROL_AND_INTERFACES.md (modes, records, interfaces).
- **Roles:** AGENTS/, one installable file each for the People Lead, pooled People specialist, Devil's Advocate and independent verifier, plus human role cards for the people owner, qualified adviser, role owner and case handler (AGENTS/README.md).
- **Set-up:** BOOTSTRAP/FIRST_HOUR.md (twelve owner questions with safe defaults: HR system, adviser, policies, approvers, agent directory, role register), then DEPLOYMENT.md.
- **Practitioner templates:** templates/, thirteen artefacts (role card for humans and agents, hiring scorecard and structured interview kit, agent qualification record wrapping `recipes/qualify-agent-for-role/`, onboarding plan, offboarding checklist with access read-back, one-to-one and performance review, skills and succession matrix, UK contractor engagement checklist, management overhead log, team experience programme, company policy pack, pay, benefits and promises review, training and product knowledge plan), each with a worked example for the fictional company Fernhill (templates/README.md). Templates grant no authority, and their employment law content supports, never replaces, qualified HR or legal advice.
- **Evidence and housekeeping:** VALIDATION.md, policy_model.js, UPSTREAM.md, WHY_THIS_PLAYBOOK_EXISTS.md, CHANGELOG.md, MANIFEST.sha256 (excludes itself).

## Reading order

1. Always: START_HERE.md and CORE_RULES.md.
2. Then your role file in AGENTS/ (the People Lead also reads MASTER_PLAYBOOK.md and, on a new installation, BOOTSTRAP/FIRST_HOUR.md).
3. On demand: the route for the task in ROUTES.md and the template its Templates line names. Load CONTROL_AND_INTERFACES.md for any record about an individual, access change, handoff or decision. Do not load every template.

## Recipes in this playbook

A recipe is a step-by-step procedure that several playbooks share. The release ZIP holds an unchanged copy of each one below, in `recipes/` beside this file. **All of them are drafts, and no independent check of them is recorded yet. Prepare and show, and stop before any effect.** Being in this release approves none of them.

| Recipe | Use it when | Version and status | In the ZIP | Use it for |
|---|---|---|---|---|
| [brief-and-scope](../../recipes/brief-and-scope/RECIPE.md) | Someone commissions work and it needs a one-page brief | v0.2.0-rc.1, candidate | `recipes/brief-and-scope/RECIPE.md` | Draft only: prepare and show |
| [durable-memory-and-resume](../../recipes/durable-memory-and-resume/RECIPE.md) | An agent must stop, hand over and carry on without losing its place | v0.3.0-rc.1, candidate | `recipes/durable-memory-and-resume/RECIPE.md` | Draft only: prepare and show |
| [onboard-agent-identity](../../recipes/onboard-agent-identity/RECIPE.md) | A new agent joins, or an agent uses a person's login | v0.1.0-rc.1, candidate (draft, not approved) | `recipes/onboard-agent-identity/RECIPE.md` | Draft only: prepare and show |
| [qualify-agent-for-role](../../recipes/qualify-agent-for-role/RECIPE.md) | An agent first takes a role, or its performance is in question | v0.3.0-rc.2, candidate (draft, not approved) | `recipes/qualify-agent-for-role/RECIPE.md` | Draft only: prepare and show |
| [versioning](../../recipes/versioning/RECIPE.md) | You change a document that the business relies on more than once | v0.1.0-rc.1, candidate | `recipes/versioning/RECIPE.md` | Draft only: prepare and show |

The ZIP also has `independent-parallel-verification`, `register-recurring-responsibility` (named by a recipe above; draft only: prepare and show) and the recipe contract, `recipes/recipe-contract/CONTRACT.md`, which holds the rules every recipe follows. `register-recurring-responsibility` names a Scheduler candidate and a defaults catalogue that are not published; the states that its step 6 needs are in its `templates/OCCURRENCE_RECORD.md`.

**Durable memory and resume:** keep a short memory index and resume point with the shared recipe `durable-memory-and-resume` ([`recipes/durable-memory-and-resume/`](../../recipes/durable-memory-and-resume/RECIPE.md)). Memory is a hint, never authority.

**Briefs and scoping (optional reference):** where it helps, the shared recipe `brief-and-scope` ([`recipes/brief-and-scope/`](../../recipes/brief-and-scope/RECIPE.md)) turns a commissioned request into a one-page brief, and a functional spec only where the work needs one. It adds no gate, step or requirement to this playbook and grants no authority.

**Versioning:** this playbook and the documents you build with it (SOPs, processes, policies, templates) follow one scheme, MAJOR.MINOR.PATCH, with drafts marked `-rc.N`; see the shared [versioning recipe](../../recipes/versioning/RECIPE.md) and [`core/VERSIONING.md`](https://github.com/krystianzajac/business-os/blob/people-culture-v1.0.0/core/VERSIONING.md).
