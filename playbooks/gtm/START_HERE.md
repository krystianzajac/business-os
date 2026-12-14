# Universal GTM Playbook v3.0.0

GTM playbook v3.0.0, from AI Business OS, created by Krystian Zajac. https://github.com/krystianzajac/business-os. Licence: CC BY-SA 4.0 (software and scripts: Apache-2.0).

13 December 2026 | Sales and marketing methods release | Adoption-ready design, not operational authorisation

An autonomous commercial operating system for AI agents and their human principals. Designed for B2B, B2C, B2B2C, self-serve SaaS, services, e-commerce and mixed models. No business-specific details are embedded. This is a portable Markdown system, not executable agent infrastructure.

## How we work

These four principles apply to all work under this playbook. They never override a safety rule or an approval.

- 🐸 **Boiling Frog Protocol: stay focused.** Compare the work with the last plan the owner approved, not with last week. Report slow drift before it becomes a crisis.
- ✂️ **Ruthless Simplicity Protocol: keep it simple.** Delete or simplify before you add. Never remove a safeguard to make something simpler.
- 🏀 **Ball Non-Dropping Protocol: never drop a ball.** Give every commitment an owner and a date. Say at once when it is late or blocked.
- **Kitchen Council: decide better together.** For a decision that is hard or costly to reverse, ask for independent views before anyone sees the others, and keep the disagreements. The owner decides, not the council.

## Human adoption (read first)
1. Read WHY_THIS_PLAYBOOK_EXISTS.md, MASTER_PLAYBOOK.md, COMMON/COMMON_ARCHITECTURE.md and COMMON/COMPATIBILITY.md. Pin the common baseline before adoption; configure shared owners and interfaces or explicitly mark standalone scope.
2. Appoint a human accountable owner, budget owner, risk/privacy owner and incident contact; one person may fill several roles, but independent review stays mandatory (a small firm: OPERATIONS/DEPLOYMENT_RUNBOOK.md, installation step 4). Appoint the Lead agent. Establish an authenticated decision channel.
3. Copy CONFIG/BUSINESS_PROFILE.template.json into a private workspace, populate it and validate with the Lead. Never send a completed profile externally. If a field is unknown, disable affected capabilities; do not invent values.
4. Choose business-model packs in OPERATIONS/BUSINESS_MODELS.md. Define measurable goals and strategy in OPERATIONS/STRATEGY_AND_GOALS.md. Populate the claims register, channel rules, approval registry and source-of-truth systems.
5. Follow OPERATIONS/BOOTSTRAP_AND_RUNTIME.md, OPERATIONS/CONTROL_PLANE.md and OPERATIONS/DEPLOYMENT_RUNBOOK.md. Map capability to actual tools, configure independent controls and run VALIDATION/ACCEPTANCE_TESTS.md in a sandbox. Start in shadow mode (no external actions). No approval in the package grants a live permission.
6. The owner signs the launch record, specifically identifying enabled capabilities, routes, autonomy level, limits, expiry and tested safeguards. Ramp up gradually under OPERATIONS/AUTHORITY.md. Retain an immediately accessible kill switch.

## Agent startup (every new session and resume)
Read CORE_RULES.md and COMMON/COMPATIBILITY.md (verify pinned COMMON/COMMON_ARCHITECTURE.md version/hash), then load the approved business profile and authority policy revision. Load your own role card, task record (including current comments and decision history), relevant route, relevant lessons, and only the required standards. Verify workspace identity and task lease; reconcile in-flight actions before any retry. If the task is missing, claim a ready task or signal idle to Lead; never invent authority. Lead loads goals, queues, budgets, incidents and state. Each hand-off begins with `Lessons checked:` and `Principles used:` (actual applications, not decorative citations). See MASTER_PLAYBOOK.md and OPERATIONS/WORK_ENGINE.md.

## Recipes in this playbook

A recipe is a step-by-step procedure that several playbooks share. The release ZIP holds an unchanged copy of each one below, in `recipes/` beside this file. All of them are drafts and nobody has checked them yet. Prepare and show, and stop before any effect. Being in this release approves none of them. A recipe grants no authority. Where it differs from this playbook, the stricter rule holds.

| Recipe | Use it when | Version and status | In the ZIP | Draft? |
|---|---|---|---|---|
| [book-a-meeting](../../recipes/book-a-meeting/RECIPE.md) | An agent creates, moves or sends a calendar invite | v0.1.0-rc.1, candidate | `recipes/book-a-meeting/RECIPE.md` | Draft, not checked |
| [brief-and-scope](../../recipes/brief-and-scope/RECIPE.md) | Someone commissions work and it needs a one-page brief | v0.2.0-rc.1, candidate | `recipes/brief-and-scope/RECIPE.md` | Draft, not checked |
| [ask-for-public-reviews](../../recipes/ask-for-public-reviews/RECIPE.md) | You want public reviews from your customers | v0.1.0-rc.1, candidate | `recipes/ask-for-public-reviews/RECIPE.md` | Draft, not checked |
| [choose-follow-up-route](../../recipes/choose-follow-up-route/RECIPE.md) | You draft follow-ups to people you have been in touch with | v0.1.0-rc.1, candidate | `recipes/choose-follow-up-route/RECIPE.md` | Draft, not checked |
| [cold-email-send-watch-and-resume](../../recipes/cold-email-send-watch-and-resume/RECIPE.md) | You send cold business email and handle what comes back | v0.1.0-rc.1, candidate | `recipes/cold-email-send-watch-and-resume/RECIPE.md` | Draft, not checked |
| [durable-memory-and-resume](../../recipes/durable-memory-and-resume/RECIPE.md) | An agent must stop, hand over and carry on without losing its place | v0.3.0-rc.1, candidate | `recipes/durable-memory-and-resume/RECIPE.md` | Draft, not checked |
| [edit-cms-draft-safely](../../recipes/edit-cms-draft-safely/RECIPE.md) | An agent changes a draft page that a person may have open | v0.1.0-rc.1, candidate | `recipes/edit-cms-draft-safely/RECIPE.md` | Draft, not checked |
| [kpi-dashboard-and-review](../../recipes/kpi-dashboard-and-review/RECIPE.md) | You set up how a function measures itself, and at each review | v0.1.0-rc.1, candidate | `recipes/kpi-dashboard-and-review/RECIPE.md` | Draft, not checked |
| [public-review-monitoring-and-reply](../../recipes/public-review-monitoring-and-reply/RECIPE.md) | Customers review or mention the business in public | v0.1.0-rc.1, candidate | `recipes/public-review-monitoring-and-reply/RECIPE.md` | Draft, not checked |
| [register-recurring-responsibility](../../recipes/register-recurring-responsibility/RECIPE.md) | A duty comes back on a schedule and must not be forgotten | v0.2.0-rc.1, candidate | `recipes/register-recurring-responsibility/RECIPE.md` | Draft, not checked |
| [render-brand-graphics-from-html](../../recipes/render-brand-graphics-from-html/RECIPE.md) | A graphic must show every word exactly | v0.1.0-rc.1, candidate | `recipes/render-brand-graphics-from-html/RECIPE.md` | Draft, not checked |
| [shared-enquiry-triage](../../recipes/shared-enquiry-triage/RECIPE.md) | Several functions share one inbox or support queue | v0.1.0-rc.1, candidate | `recipes/shared-enquiry-triage/RECIPE.md` | Draft, not checked |
| [verify-contact-and-pipeline-history](../../recipes/verify-contact-and-pipeline-history/RECIPE.md) | You are about to say that someone was contacted, replied or is new | v0.1.0-rc.1, candidate | `recipes/verify-contact-and-pipeline-history/RECIPE.md` | Draft, not checked |
| [versioning](../../recipes/versioning/RECIPE.md) | You change a document that the business relies on more than once | v0.1.0-rc.1, candidate | `recipes/versioning/RECIPE.md` | Draft, not checked |

The ZIP also has `drafter-reviewer-owner-loop`, `independent-parallel-verification` and `label-financial-figures` (named by a recipe above) and the recipe contract, `recipes/recipe-contract/CONTRACT.md`, which holds the rules every recipe follows. For reviews and approvals of GTM work, OPERATIONS/REVIEW_AND_APPROVALS.md is the rule, also where a recipe names another way.

**Links in this playbook:** they are written for the repository. In the ZIP, open a linked recipe in the `recipes/` folder beside this file. The same holds for the links in ROUTES/ and OPERATIONS/, which start with `../../../recipes/`. Any other link that leaves this playbook opens only in the [repository at this release](https://github.com/krystianzajac/business-os/tree/gtm-v3.0.0).

**Durable memory and resume:** keep a short memory index and resume point with the shared recipe `durable-memory-and-resume` ([`recipes/durable-memory-and-resume/`](../../recipes/durable-memory-and-resume/RECIPE.md)). Memory is a hint, never authority.

**Briefs and scoping (optional reference):** where it helps, the shared recipe `brief-and-scope` ([`recipes/brief-and-scope/`](../../recipes/brief-and-scope/RECIPE.md)) turns a commissioned request into a one-page brief, and a functional spec only where the work needs one. It adds no gate, step or requirement to this playbook and grants no authority.

**Versioning:** this playbook and the documents you build with it (SOPs, processes, policies, templates) follow one scheme, MAJOR.MINOR.PATCH, with drafts marked `-rc.N`; see the shared [versioning recipe](../../recipes/versioning/RECIPE.md) and [`core/VERSIONING.md`](../../core/VERSIONING.md).

## Map
- CORE_RULES.md: mandatory policy invariants; MASTER_PLAYBOOK.md: operating contract and architecture.
- OPERATIONS/: strategy, execution, autonomy, metrics, runtime, quality and continual improvement.
- AGENTS/: role contracts. Roles are logical, not a requirement to purchase one agent per role.
- OPERATIONS/SALES_METHODS.md and MARKETING_METHODS.md: sixteen short methods, such as quotes and discounts, proposals, tenders, events, press and crisis. OPERATIONS/REVIEW_AND_APPROVALS.md, LIVE_TEAM.md and ROUTE_ADDITIONS.md: rules for the hand-off, the board and a plan, each with a check in VALIDATION/.
- ROUTES/: route library, end-to-end work and completion tests.
- SECURITY/: data, security, claims and jurisdiction controls.
- CONFIG/: private deployment template; TEMPLATES/: reusable operational records and 17 practitioner templates (start at TEMPLATES/README.md).
- VALIDATION/: 76 deployment acceptance scenarios and two illustrative offline reference test suites, and three checks to run on live work (check_handoff.py, check_board.py, check_preflight.py).
- CHANGELOG.md: versions.

Precedence: applicable law and platform requirements, enforced organisational security controls, core rules, authenticated approved business policy within core rules, master, route/role, task, lessons. A lesson cannot grant permission. If inconsistent, stop affected action, ask Lead to resolve; continue safe work. No human approval authorises an illegal or prohibited action.

Common architecture adoption: GTM local tiers are unchanged; use semantic classes and explicit receiver classification across departments. See COMMON/COMPATIBILITY.md and TEMPLATES/CROSS_FUNCTIONAL_HANDOVER.md. Common v0.1 is a proposed design baseline, not deployed infrastructure. Existing stricter GTM gates remain binding.
