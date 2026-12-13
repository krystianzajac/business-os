# People and culture templates

These templates are the working artefacts that execute the routes in `../ROUTES.md`. They implement the playbook's reserved decisions, fairness, privacy and access controls; they never grant authority. A filled template, a "decision" field or an agent's note is not a decision: people decisions take effect only when the eligible human records them through the authenticated decision interface (`../CONTROL_AND_INTERFACES.md`). Filled copies about real people belong in the business's own HR system or restricted workspace, never inside the installed package, in Git, in prompts or in shared agent memory.

Employment law content in these templates is generic orientation for a UK small business. It supports, and never replaces, a qualified HR or employment law adviser. Where a template says "confirm with adviser", the field stays open until the adviser has confirmed it.

## Task to template

Find the request, open that one template, and start. "Needs first" lists what the template expects; if any of it is missing, follow the template's "If prerequisites are missing" step (draft with labelled assumptions and list each gap as a next action with an owner) rather than producing the prerequisites unasked or waiting. The route and role column is a suggestion; confirm it in `../ROUTES.md`.

| If the task is | Use | Needs first | Likely route and accountable role |
|---|---|---|---|
| We need someone (or an agent) to do this work: write the role down | [Role card](ROLE_CARD.md) | Approved goal, charter, leaver or capacity gap; authority record | R01; role owner, Executive for headcount |
| Help me hire for this role fairly | [Hiring scorecard and interview kit](HIRING_SCORECARD_AND_INTERVIEW_KIT.md) | Approved requisition, current role card, adviser check | R02; hiring manager |
| Is this agent good enough for this role? | [Agent qualification record](AGENT_QUALIFICATION_RECORD.md) | Role card, agent identity, sandbox or shadow lane | R03; role owner (founder for accountable roles) |
| Someone (or an agent) starts soon: plan their first weeks | [Onboarding plan](ONBOARDING_PLAN.md) | Hiring or assignment decision, role card, IT request | R04; manager or role owner |
| Someone is leaving, or an agent is moving off a role | [Offboarding checklist](OFFBOARDING_CHECKLIST.md) | Leaver or role change record, grant list from IT | R04; manager with IT |
| Prepare a one-to-one or a performance review | [One-to-one and performance review](ONE_TO_ONE_AND_PERFORMANCE_REVIEW.md) | Agreed objectives, evidence the person can see | R06; manager |
| What happens if this person or agent is unavailable? | [Skills and succession matrix](SKILLS_AND_SUCCESSION_MATRIX.md) | Role register, reserved authorities, agreed levels | R10; people owner |
| Plan recognition, events, culture, surveys or the retention review | [Team experience programme](TEAM_EXPERIENCE_PROGRAMME.md) | Values, opt-ins, budget, minimum group size | R11; people owner |
| Write or change a company policy, or collect acceptance | [Company policy pack](COMPANY_POLICY_PACK.md) | Policy owner's decisions, adviser check | R09; policy owner |
| Benchmark pay, run the pay review, track what we promised | [Pay, benefits and promises review](PAY_AND_PROMISES_REVIEW.md) | Levels, dated market sources, budget | R08; people owner with Finance |
| Plan training, the product knowledge pack or mentoring | [Training and product knowledge plan](TRAINING_AND_KNOWLEDGE_PLAN.md) | Role cards, content owners | R05; people owner |
| Bring in a freelancer or contractor | [Contractor engagement checklist](CONTRACTOR_ENGAGEMENT_CHECKLIST.md) | Statement of work, Finance reservation, adviser's view | R08; engaging manager and people owner |
| How much of our time do the agents take? | [Management overhead log](MANAGEMENT_OVERHEAD_LOG.md) | Agent role list with budgets, humans' own weekly entries | R03; role owner |

## How to use a template

Every template has the same sections: purpose; when to use (and when not); inputs and evidence; the template; how an agent runs it (including what the agent may and may not do, and who decides); quality checklist; worked example; common mistakes. Fill from authoritative records (HR system, role register, task board, identity directory, decision log), cite source and as-of for every fact, and mark assumptions. Each quality checklist has two parts. **Draft quality** is what a first draft must pass. **Adoption gates** (human decisions, approvals, sign-offs, independent verification, adviser and Legal checks, IT read-backs, anything sent to a person, and checks that need data the business has not yet supplied) stay open until the output is adopted; nothing is used, sent or relied on while a gate is open. A field marked Unknown, with how and from whom the answer will be obtained, passes draft quality; an invented value never does, and nothing about a named person is ever inferred. Every output ends with "Open decisions and next actions": each missing prerequisite, pending approval and open question, with an owner, what it unblocks and a status (OPEN, PENDING approval, DONE). A draft is finished when draft quality passes, not when every field has text; the output is adopted only when every gate has closed, and self-review never closes a gate. The worked example at the end of each template shows a draft that passes its own checklist: copy its patterns, not its figures.

Across every template, agents prepare and humans decide. Agents never decide hiring, rejection, dismissal, discipline, pay or the assignment of an accountable role, never rate or rank a person, and never use monitoring or activity counts (messages, commits, hours online, tickets touched) as evidence about an individual.

## Index

| Template | Route | Output | Depends on |
|---|---|---|---|
| [Role card](ROLE_CARD.md) | R01 (R02, R03) | One role definition in the same format for a human or an agent; role register entry | Approved goal or capacity gap; authority record |
| [Hiring scorecard and structured interview kit](HIRING_SCORECARD_AND_INTERVIEW_KIT.md) | R02 | Criteria fixed before applications open; question bank; scoring sheet; human decision record | Role card; approved requisition; adviser check |
| [Agent qualification record](AGENT_QUALIFICATION_RECORD.md) | R03 | Frozen criteria, evidence, cause per unmet criterion, People recommendation, human decision | Role card; `recipes/qualify-agent-for-role/` |
| [Onboarding plan](ONBOARDING_PLAN.md) | R04 (R05) | 30/60/90 plan for a human; first-week checklist for an agent | Role card; decision record; IT access request |
| [Offboarding checklist with access read-back](OFFBOARDING_CHECKLIST.md) | R04 | Revocation, knowledge transfer, payroll input and read-back evidence | Leaver or role change record; identity directory |
| [One-to-one and performance review](ONE_TO_ONE_AND_PERFORMANCE_REVIEW.md) | R06 | Regular one-to-one notes; periodic review with the person's response | Role card objectives; agreed evidence sources |
| [Skills and succession matrix](SKILLS_AND_SUCCESSION_MATRIX.md) | R10 (R01, R05) | Capability coverage, single points of knowledge or authority, named backups | Role register; role cards |
| [Contractor engagement checklist (UK)](CONTRACTOR_ENGAGEMENT_CHECKLIST.md) | R08 (R01, R04) | Engagement record with status considerations, adviser sign-off, access and exit | Approved budget; scope of work |
| [Management overhead log](MANAGEMENT_OVERHEAD_LOG.md) | R03 (R01; ADR-032) | Human minutes per agent role per week, per accepted outcome | Decision queue; task board |
| [Team experience programme](TEAM_EXPERIENCE_PROGRAMME.md) | R11 | Yearly plan, recognition and events routine, retention review, people measures | Values, opt-ins, budget |
| [Company policy pack](COMPANY_POLICY_PACK.md) | R09 | Policy register, one-page policies, acceptance record | Policy owners, adviser |
| [Pay, benefits and promises review](PAY_AND_PROMISES_REVIEW.md) | R08 | Benchmark, review pack, promise register | Role cards, market sources, Finance |
| [Training and product knowledge plan](TRAINING_AND_KNOWLEDGE_PLAN.md) | R05 (R04) | Required training list, product pack, mentoring, effect check | Content owners, skills matrix |

Suggested order at installation: role card (start the role register from existing roles), skills and succession matrix (find single points of failure early), offboarding checklist (stale access is an incident), onboarding plan, management overhead log, agent qualification record, then the company policy pack and the training plan; hiring, one-to-one, contractor, pay and team experience templates on their triggers.

## Interfaces with other functions

- **Executive.** Executive decides workforce strategy, headcount and agent role assignment within mandate; People recommends (ADR-027). The decision itself is recorded on Executive's [agent role assignment record](../../executive-management/templates/ROLE_ASSIGNMENT_RECORD.md), which cites the People qualification record. Accountable roles are founder decisions.
- **IT.** IT provisions and revokes identities and access. People supplies the approved role change and reads back the state. People never holds directory write access for grants.
- **Finance.** Payroll inputs, pay budget and contractor spend go through Finance routes and reservations. No template here changes pay.
- **Legal.** Contracts of employment, contractor agreements, right to work and data protection questions go to Legal or the adviser.

## The worked example company (fictional)

All worked examples use **Fernhill Software Ltd**, the fictional UK trades scheduling software company from `../../../playbooks/gtm/TEMPLATES/README.md` and the Executive, Finance, CX and PM templates: 14 staff (16 from January 2027), about 900 paying customers, founder-led. Roles are named by title only: Founder and CEO (people owner, decides accountable roles), CTO (IT owner), Head of Product, Head of Growth, Engineering lead, CX lead, Customer success lead, Finance and operations manager (HR administration and payroll inputs), two support and onboarding advisers, engineers and inside sales. External: an HR consultancy on retainer (qualified HR adviser), an employment solicitor on call, and the external accountant (payroll bureau). Agents: a People Lead agent (also the pooled specialist in this small team), a shared independent reviewer agent from a different vendor (DA and verifier), and the other functions' agents, including the Executive exception sweep owner moved from Runtime A to Runtime B (RAR-2026-007). Two hires start in January 2027: a third support and onboarding adviser (REQ-2026-03) and a software engineer (REQ-2026-04). Fernhill, its people and every figure, date and record ID are invented for illustration.
