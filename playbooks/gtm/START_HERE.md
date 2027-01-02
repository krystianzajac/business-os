# Universal GTM Playbook v6.3.0

Template: START_HERE v2

**Time kills deals!** Every hour a buyer waits costs the sale. Whoever holds the next step moves it today.

**Little or no revenue from marketing and sales? Read [FIRST_CUSTOMERS.md](FIRST_CUSTOMERS.md) and [CORE_RULES.md](CORE_RULES.md) now, and nothing else here.** One approval, first offers today.

**Raising money?** The [growth track](TRACK/README.md) also takes you through closing a funding round, with Raise.

**Version 6.3.0, release tag `gtm-v6.3.0`.** An autonomous commercial operating system for AI agents and their human principals, for B2B, B2C, B2B2C, self-serve software, services, e-commerce and mixed models. It grants no authority, and every route starts in SHADOW until the owner approves it. It is a portable Markdown system with offline checks and a [growth track](TRACK/README.md) that runs from the command line, not a deployed service. What was checked is in [VALIDATION.md](VALIDATION.md) and [REVIEW.md](REVIEW.md).

**In use today.** Krystian, who created this project, uses the Business OS playbooks on Krystian's own projects, in Krystian's own business and in businesses of friends. The Coding playbook is at the core of all of that work and has been tested on numerous projects.

**Links in this playbook** are written for the repository. In the ZIP, open a linked recipe in the `RECIPES/` folder beside this file. Any other link that leaves this playbook opens only in the [repository](https://github.com/krystianzajac/business-os/tree/main) on its main branch, which can be newer than this version.

**Use at your own risk.** This playbook is general information. It is not legal, financial, tax, employment, security or other professional advice. It is provided as is, without warranty of any kind. Whoever adopts it, and whoever runs agents with it, is responsible for what those agents do: test every route in shadow mode first, and keep the human approvals it names. To the extent the law allows, no liability is accepted for any loss or damage arising from its use. The full disclaimer is in the repository and in every release ZIP.

Read the [known limits](KNOWN_LIMITS.md) before relying on this playbook.

## Adoption instruction

Take the Lead role in [AGENTS/lead.md](AGENTS/lead.md). Read this file, [CORE_RULES.md](CORE_RULES.md) and [COMMON/COMPATIBILITY.md](COMMON/COMPATIBILITY.md) first. Then inspect, read-only: the business profile (a private copy of [CONFIG/BUSINESS_PROFILE.template.json](CONFIG/BUSINESS_PROFILE.template.json), never sent outside), the claims register, the CRM, commerce, finance and analytics records, and the tools and permissions that really exist. Alone, you may research, plan, draft, analyse and run the checks in VALIDATION/. Bring to a person: strategy, budget, claims, prices, audiences and jurisdictions, anything that contacts someone or spends money outside an approved [start sheet](FORMS/START_SHEET.md), any change to an agent's permission, and any matter about what somebody in the business did, failed to do or hid, which goes only to the independent person in [AGENTS/README.md](AGENTS/README.md). Every route starts in SHADOW; an approved start sheet starts the work it names. A stronger local safeguard always stays.

## Reading order

1. Always: this file and [CORE_RULES.md](CORE_RULES.md).
2. Your role file, listed in [AGENTS/README.md](AGENTS/README.md). The Lead also reads [MASTER_PLAYBOOK.md](MASTER_PLAYBOOK.md) and, on a new installation, [BOOTSTRAP/FIRST_HOUR.md](BOOTSTRAP/FIRST_HOUR.md).
3. When the task needs it: the route in [ROUTES.md](ROUTES.md) and the recipes and forms it links. [COOKBOOK.md](COOKBOOK.md) lists every recipe used here.

Also read [COMMON/COMPATIBILITY.md](COMMON/COMPATIBILITY.md) (and check the pinned [COMMON/COMMON_ARCHITECTURE.md](COMMON/COMMON_ARCHITECTURE.md) version and hash), then load the approved business profile and authority policy. Nothing else is always read.

## What is in this package

- [CORE_RULES.md](CORE_RULES.md): the rules that always apply. [MASTER_PLAYBOOK.md](MASTER_PLAYBOOK.md): the operating contract, roles, risk, goals, loops and graphs, gates and measures.
- [ROUTES.md](ROUTES.md): the index of the 15 routes, with each route's page in ROUTES/. [COOKBOOK.md](COOKBOOK.md): the recipes used here.
- AGENTS/: the role files and [AGENTS/README.md](AGENTS/README.md), which lists the people the playbook needs.
- [BOOTSTRAP/FIRST_HOUR.md](BOOTSTRAP/FIRST_HOUR.md): the owner's first questions and the first-hour checklist. [DEPLOYMENT.md](DEPLOYMENT.md): first week, capability register, enablement, stop and recovery.
- [CONTROL_AND_INTERFACES.md](CONTROL_AND_INTERFACES.md): the control boundary, records and the interfaces to other functions.
- OPERATIONS/: strategy, authority and autonomy, work engine, control plane, runtime, measurement, quality, review and approvals, live teams, route additions, and the twenty sales and marketing methods ([SALES_METHODS.md](OPERATIONS/SALES_METHODS.md), [MARKETING_METHODS.md](OPERATIONS/MARKETING_METHODS.md)).
- SECURITY/: data and channels, claims and brand, incidents and access.
- FORMS/: reusable records and the practitioner forms (start at [FORMS/README.md](FORMS/README.md)).
- CONFIG/: the private deployment profile template ([CONFIG/BUSINESS_PROFILE.template.json](CONFIG/BUSINESS_PROFILE.template.json)).
- COMMON/: the pinned common architecture and the compatibility record.
- [VALIDATION.md](VALIDATION.md) and VALIDATION/: what was tested and what was not; 82 acceptance scenarios; two reference suites; the path guard of the confidential deposit ([protected_findings_guard.py](VALIDATION/protected_findings_guard.py)); three checks to run on live work ([check_handoff.py](VALIDATION/check_handoff.py), [check_board.py](VALIDATION/check_board.py), [check_preflight.py](VALIDATION/check_preflight.py)). [REVIEW.md](REVIEW.md): who reviewed what. [KNOWN_LIMITS.md](KNOWN_LIMITS.md): what it does not do and what is not proven.
- [WHY_THIS_PLAYBOOK_EXISTS.md](WHY_THIS_PLAYBOOK_EXISTS.md): the reasons. [CHANGELOG.md](CHANGELOG.md): versions. [NOTICE.md](NOTICE.md): credit and licences.
- If you are on 3.0.0, read the first section of [CHANGELOG.md](CHANGELOG.md).

## Spend fewer tokens

Read in this order and stop when the task is clear: [CORE_RULES.md](CORE_RULES.md), your role file, then the one route and recipe the task needs. Do not load the other routes, OPERATIONS/ or FORMS/ unless the task names them. Never cut, summarise away or skip: the approval record and its scope and expiry, the claims register entry, the suppression and opt-out lists, the exact asset or payload, the read-back, and any stop or incident record. What has been measured: NOT CHECKED. No saving in tokens has been measured for this playbook.

## How we work

These four principles apply to all work under this playbook. They never override a safety rule or an approval.

- 🐸 **Boiling Frog Protocol: stay focused.** Compare the work with the last plan the owner approved, not with last week. Report slow drift before it becomes a crisis.
- ✂️ **Ruthless Simplicity Protocol: keep it simple.** Delete or simplify before you add. Never remove a safeguard to make something simpler.
- 🏀 **Ball Non-Dropping Protocol: never drop a ball.** Give every commitment an owner and a date. Say at once when it is late or blocked.
- **Kitchen Council: decide better together.** For a decision that is hard or costly to reverse, ask for independent views before anyone sees the others, and keep the disagreements. The owner decides, not the council.

## Human adoption (read first)

1. Read [WHY_THIS_PLAYBOOK_EXISTS.md](WHY_THIS_PLAYBOOK_EXISTS.md), [MASTER_PLAYBOOK.md](MASTER_PLAYBOOK.md), [COMMON/COMMON_ARCHITECTURE.md](COMMON/COMMON_ARCHITECTURE.md) and [COMMON/COMPATIBILITY.md](COMMON/COMPATIBILITY.md). Pin the common baseline before adoption; configure shared owners and interfaces or explicitly mark standalone scope.
2. Appoint a human accountable owner, budget owner, risk/privacy owner and incident contact; one person may fill several roles, but independent review stays mandatory (a small firm: [OPERATIONS/DEPLOYMENT_RUNBOOK.md](OPERATIONS/DEPLOYMENT_RUNBOOK.md), installation step 4). Appoint the Lead agent. Establish an authenticated decision channel.
3. Copy [CONFIG/BUSINESS_PROFILE.template.json](CONFIG/BUSINESS_PROFILE.template.json) into a private workspace, populate it and validate with the Lead. Never send a completed profile externally. If a field is unknown, disable affected capabilities; do not invent values.
4. Choose business-model packs in [OPERATIONS/BUSINESS_MODELS.md](OPERATIONS/BUSINESS_MODELS.md). Define measurable goals and strategy in [OPERATIONS/STRATEGY_AND_GOALS.md](OPERATIONS/STRATEGY_AND_GOALS.md). Populate the claims register, channel rules, approval registry and source-of-truth systems.
5. Follow [OPERATIONS/BOOTSTRAP_AND_RUNTIME.md](OPERATIONS/BOOTSTRAP_AND_RUNTIME.md), [OPERATIONS/CONTROL_PLANE.md](OPERATIONS/CONTROL_PLANE.md) and [OPERATIONS/DEPLOYMENT_RUNBOOK.md](OPERATIONS/DEPLOYMENT_RUNBOOK.md). Map capability to actual tools, configure independent controls and run [VALIDATION/ACCEPTANCE_TESTS.md](VALIDATION/ACCEPTANCE_TESTS.md) in a sandbox. Start in shadow mode (no external actions). No approval in the package grants a live permission.
6. The owner signs the launch record, specifically identifying enabled capabilities, routes, autonomy level, limits, expiry and tested safeguards. Ramp up gradually under [OPERATIONS/AUTHORITY.md](OPERATIONS/AUTHORITY.md). Retain an immediately accessible kill switch.

## Agent startup (every new session and resume)

Read [CORE_RULES.md](CORE_RULES.md) and [COMMON/COMPATIBILITY.md](COMMON/COMPATIBILITY.md) (verify pinned [COMMON/COMMON_ARCHITECTURE.md](COMMON/COMMON_ARCHITECTURE.md) version/hash), then load the approved business profile and authority policy revision. Load your own role card, task record (including current comments and decision history), relevant route, relevant lessons, and only the required standards. Verify workspace identity and task lease; reconcile in-flight actions before any retry. If the task is missing, claim a ready task or signal idle to Lead; never invent authority. Lead loads goals, queues, budgets, incidents and state. Each hand-off begins with `Lessons checked:` and `Principles used:` (actual applications, not decorative citations). See [MASTER_PLAYBOOK.md](MASTER_PLAYBOOK.md) and [OPERATIONS/WORK_ENGINE.md](OPERATIONS/WORK_ENGINE.md).

## Recipes in this playbook

A recipe is a step-by-step procedure that several playbooks share. The release ZIP holds an unchanged copy of each one below, in `RECIPES/` beside this file. All of them are drafts and nobody has checked them yet. The sheet decides: a recipe named on an approved [start sheet](FORMS/START_SHEET.md) may do what the sheet allows, and its first step says so. Otherwise prepare and show, and stop before any effect. Writing and sending are two jobs: under an approved start sheet that names `copywriting` and allows sending, the sheet is the approval, the verifier checks each message against it and the run sends; otherwise the message owner approves and sends. Three recipes, `work-with-other-agents`, `one-task-list` and `one-list-of-decisions`, say in their own first step what this stops and what goes on, such as asking another agent; there, that first step counts. Being in this release approves none of them. A recipe grants no authority. Where it differs from this playbook, the stricter rule holds.

| Recipe | Use it when | Version and status | In the ZIP | Draft? |
|---|---|---|---|---|
| [book-a-meeting](../../recipes/book-a-meeting/RECIPE.md) | An agent creates, moves or sends a calendar invite | v0.1.0-rc.1, candidate | `RECIPES/book-a-meeting/RECIPE.md` | Draft, not checked |
| [brief-and-scope](../../recipes/brief-and-scope/RECIPE.md) | Someone commissions work and it needs a one-page brief | v0.2.0-rc.1, candidate | `RECIPES/brief-and-scope/RECIPE.md` | Draft, not checked |
| [ask-for-public-reviews](../../recipes/ask-for-public-reviews/RECIPE.md) | You want public reviews from your customers | v0.1.0-rc.1, candidate | `RECIPES/ask-for-public-reviews/RECIPE.md` | Draft, not checked |
| [choose-follow-up-route](../../recipes/choose-follow-up-route/RECIPE.md) | You draft follow-ups to people you have been in touch with | v0.1.0-rc.1, candidate | `RECIPES/choose-follow-up-route/RECIPE.md` | Draft, not checked |
| [buyer-lens-check](../../recipes/buyer-lens-check/RECIPE.md) | You test a price, message, offer or feature against your main buyer | v0.1.0-rc.1, candidate | `RECIPES/buyer-lens-check/RECIPE.md` | Draft, not checked |
| [cold-email-send-watch-and-resume](../../recipes/cold-email-send-watch-and-resume/RECIPE.md) | You send cold business email and handle what comes back | v0.1.0-rc.1, candidate | `RECIPES/cold-email-send-watch-and-resume/RECIPE.md` | Draft, not checked |
| [durable-memory-and-resume](../../recipes/durable-memory-and-resume/RECIPE.md) | An agent must stop, hand over and carry on without losing its place | v0.3.0-rc.1, candidate | `RECIPES/durable-memory-and-resume/RECIPE.md` | Draft, not checked |
| [ai-ready-website](../../recipes/ai-ready-website/RECIPE.md) | You check how your website looks to AI search and to AI agents that browse | v0.1.0-rc.1, candidate | `RECIPES/ai-ready-website/RECIPE.md` | Draft, not checked |
| [edit-cms-draft-safely](../../recipes/edit-cms-draft-safely/RECIPE.md) | An agent changes a draft page that a person may have open | v0.1.0-rc.1, candidate | `RECIPES/edit-cms-draft-safely/RECIPE.md` | Draft, not checked |
| [kpi-dashboard-and-review](../../recipes/kpi-dashboard-and-review/RECIPE.md) | You set up how a function measures itself, and at each review | v0.1.0-rc.1, candidate | `RECIPES/kpi-dashboard-and-review/RECIPE.md` | Draft, not checked |
| [public-review-monitoring-and-reply](../../recipes/public-review-monitoring-and-reply/RECIPE.md) | Customers review or mention the business in public | v0.1.0-rc.1, candidate | `RECIPES/public-review-monitoring-and-reply/RECIPE.md` | Draft, not checked |
| [register-recurring-responsibility](../../recipes/register-recurring-responsibility/RECIPE.md) | A duty comes back on a schedule and must not be forgotten | v0.2.0-rc.1, candidate | `RECIPES/register-recurring-responsibility/RECIPE.md` | Draft, not checked |
| [render-brand-graphics-from-html](../../recipes/render-brand-graphics-from-html/RECIPE.md) | A graphic must show every word exactly | v0.1.0-rc.1, candidate | `RECIPES/render-brand-graphics-from-html/RECIPE.md` | Draft, not checked |
| [shared-enquiry-triage](../../recipes/shared-enquiry-triage/RECIPE.md) | Several functions share one inbox or support queue | v0.1.0-rc.1, candidate | `RECIPES/shared-enquiry-triage/RECIPE.md` | Draft, not checked |
| [verify-contact-and-pipeline-history](../../recipes/verify-contact-and-pipeline-history/RECIPE.md) | You are about to say that someone was contacted, replied or is new | v0.1.0-rc.1, candidate | `RECIPES/verify-contact-and-pipeline-history/RECIPE.md` | Draft, not checked |
| [versioning](../../recipes/versioning/RECIPE.md) | You change a document that the business relies on more than once | v0.1.0-rc.1, candidate | `RECIPES/versioning/RECIPE.md` | Draft, not checked |
| [stay-current](../../recipes/stay-current/RECIPE.md) | You set up the playbook and want to hear when a newer version is published | v0.1.0-rc.1, candidate | `RECIPES/stay-current/RECIPE.md` | Draft, not checked |
| [copywriting](../../recipes/copywriting/RECIPE.md) | You write anything another person will read | v0.1.0-rc.1, candidate | `RECIPES/copywriting/RECIPE.md` | Draft only: prepare and show |
| [weekly-retro](../../recipes/weekly-retro/RECIPE.md) | You hold the weekly retro | v0.1.0-rc.1, candidate | `RECIPES/weekly-retro/RECIPE.md` | Draft only: prepare and show |
| [one-list-of-decisions](../../recipes/one-list-of-decisions/RECIPE.md) | More than one agent works for a person | v0.1.0-rc.1, candidate | `RECIPES/one-list-of-decisions/RECIPE.md` | Draft only: prepare and show |
| [work-with-other-agents](../../recipes/work-with-other-agents/RECIPE.md) | More than one agent works for a person or on one result | v0.1.0-rc.1, candidate | `RECIPES/work-with-other-agents/RECIPE.md` | Draft only: prepare and show |
| [one-task-list](../../recipes/one-task-list/RECIPE.md) | More than one worker, person or agent, can pick up the same work | v0.1.0-rc.1, candidate | `RECIPES/one-task-list/RECIPE.md` | Draft only: prepare and show |
| [company-knowledge-pages](../../recipes/company-knowledge-pages/RECIPE.md) | More than one person or agent relies on the same facts, such as prices or opening times | v0.1.0-rc.1, candidate | `RECIPES/company-knowledge-pages/RECIPE.md` | Draft only: prepare and show |
| [one-job-several-departments](../../recipes/one-job-several-departments/RECIPE.md) | Several departments have something due to one customer | v0.1.0-rc.1, candidate | `RECIPES/one-job-several-departments/RECIPE.md` | Draft only: prepare and show |
| [ideal-customer-profile](../../recipes/ideal-customer-profile/RECIPE.md) | You decide who to sell to and who to approach first | v0.1.0-rc.1, candidate | `RECIPES/ideal-customer-profile/RECIPE.md` | Draft, not checked |
| [customer-journey-map](../../recipes/customer-journey-map/RECIPE.md) | You map how a buyer comes to buy and repair the biggest leak | v0.1.0-rc.1, candidate | `RECIPES/customer-journey-map/RECIPE.md` | Draft, not checked |
| [offer-and-landing-page](../../recipes/offer-and-landing-page/RECIPE.md) | You turn an offer into a page that sells | v0.1.0-rc.1, candidate | `RECIPES/offer-and-landing-page/RECIPE.md` | Draft, not checked |
| [search-ads-that-bring-buyers](../../recipes/search-ads-that-bring-buyers/RECIPE.md) | You run paid search for new customers | v0.1.0-rc.1, candidate | `RECIPES/search-ads-that-bring-buyers/RECIPE.md` | Draft, not checked |
| [email-from-sign-up-to-sale](../../recipes/email-from-sign-up-to-sale/RECIPE.md) | You turn sign-ups into buyers by email | v0.1.0-rc.1, candidate | `RECIPES/email-from-sign-up-to-sale/RECIPE.md` | Draft, not checked |
| [content-that-gets-found](../../recipes/content-that-gets-found/RECIPE.md) | You want buyers to find you in search and AI answers | v0.1.0-rc.1, candidate | `RECIPES/content-that-gets-found/RECIPE.md` | Draft, not checked |

**Check for a newer version by hand:** open the [published release list](https://raw.githubusercontent.com/krystianzajac/business-os/main/releases.json), find this playbook's entry, take its published version (the entry's own `version` when `published` is true, otherwise `last_published.version`; an entry for a candidate keeps the last published version there), and compare it with the number in the first line of this file. If the list shows a newer one, read that version's change log, section "If you are on", before you change anything. The shared recipe `stay-current` does this check on a schedule and asks the owner before any upgrade. Nothing here installs a version by itself.

The ZIP also has `agent-runtime-upgrade`, `agent-teams`, `drafter-reviewer-owner-loop`, `independent-parallel-verification`, `keep-every-promise`, `label-financial-figures`, `research-notebook` and `trade-secret-capture` (named by a recipe above) and the recipe contract, `RECIPES/recipe-contract/CONTRACT.md`, which holds the rules every recipe follows. For reviews and approvals of GTM work, [OPERATIONS/REVIEW_AND_APPROVALS.md](OPERATIONS/REVIEW_AND_APPROVALS.md) is the rule, also where a recipe names another way.

**Links in this playbook:** they are written for the repository. In the ZIP, open a linked recipe in the `RECIPES/` folder beside this file. The same holds for the links in ROUTES/ and OPERATIONS/, which start with `../../../recipes/`. Any other link that leaves this playbook opens only in the [repository at this release](https://github.com/krystianzajac/business-os/tree/main).

**Durable memory and resume:** keep a short memory index and resume point with the shared recipe `durable-memory-and-resume` ([`recipes/durable-memory-and-resume/`](../../recipes/durable-memory-and-resume/RECIPE.md)). Memory is a hint, never authority.

**Briefs and scoping (optional reference):** where it helps, the shared recipe `brief-and-scope` ([`recipes/brief-and-scope/`](../../recipes/brief-and-scope/RECIPE.md)) turns a commissioned request into a one-page brief, and a functional spec only where the work needs one. It adds no gate, step or requirement to this playbook and grants no authority.

**Versioning:** this playbook and the documents you build with it (SOPs, processes, policies, templates) follow one scheme, MAJOR.MINOR.PATCH, with drafts marked `-rc.N`; see the shared [versioning recipe](../../recipes/versioning/RECIPE.md) and [`core/VERSIONING.md`](../../core/VERSIONING.md).

## Precedence and common architecture

Precedence: applicable law and platform requirements, enforced organisational security controls, core rules, authenticated approved business policy within core rules, master, route/role, task, lessons. A lesson cannot grant permission. If inconsistent, stop affected action, ask Lead to resolve; continue safe work. No human approval authorises an illegal or prohibited action.

Common architecture adoption: GTM local tiers are unchanged; use semantic classes and explicit receiver classification across departments. See [COMMON/COMPATIBILITY.md](COMMON/COMPATIBILITY.md) and [FORMS/CROSS_FUNCTIONAL_HANDOVER.md](FORMS/CROSS_FUNCTIONAL_HANDOVER.md). Common v0.1 is a proposed design baseline, not deployed infrastructure. Existing stricter GTM gates remain binding.
