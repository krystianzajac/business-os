# Customer experience templates

These templates execute the routes in `../ROUTES.md`. They implement the playbook's identity, authority, contact and remedy controls; they never grant authority. Filled-in templates belong in the business's own private workspace, never inside the installed package. Where a template produces a customer message, a remedy, a public statement or a change to contact rules, CORE_RULES.md and RECORDS_AND_CONTROLS.md apply and decide who acts.

## Task to template

Find the request, open that one template, and start. "Needs first" lists what the template expects; if any of it is missing, follow the template's "If prerequisites are missing" step (draft with labelled assumptions and list each gap as a next action with an owner) rather than producing the prerequisites unasked or waiting. Drafting never needs an approval; using, sending or publishing the output does.

| If the owner asks | Use | Needs first | Route |
|---|---|---|---|
| Give the team ready replies and tone rules for common questions | [Support macro library with tone rules](SUPPORT_MACRO_LIBRARY.md) | Brand voice (GTM brand book); KB; contact policy | R1 (with R6, R9) |
| How urgent is this, and who do we escalate to? | [Severity and escalation matrix](SEVERITY_AND_ESCALATION_MATRIX.md) | Coverage; incident owner; contract terms | R1, R4 (with R2) |
| Plan the first 30 days for a new customer | [Customer onboarding plan, first 30 days](ONBOARDING_PLAN_30_DAYS.md) | GTM handover; entitlement; KB | R5 |
| Which customers are at risk of leaving? | [Customer health score](CUSTOMER_HEALTH_SCORE.md) | Consented usage data; cases; billing status | R5 |
| A customer has complained: handle it and put it right | [Complaint and service recovery procedure](COMPLAINT_AND_SERVICE_RECOVERY.md) | Complaint policy; remedy decision table | R6 |
| Can we refund, credit or replace this, and who decides? | [Refund, credit and replacement decision table](REMEDY_DECISION_TABLE.md) | Terms; billing; Finance; remedy register | R7 (with R6) |
| Something is down: what do we tell customers? | [Incident customer communication templates](INCIDENT_CUSTOMER_COMMUNICATIONS.md) | Severity matrix; incident record; essential-notice authority | R4 |
| Ask customers how we are doing, and act on the answers | [Customer survey programme](CUSTOMER_SURVEY_PROGRAMME.md) | Contact policy; case closure data | R8 (with R9) |
| Open a phone line, chat or community, or check the channels we have | [Support channel set-up and review](SUPPORT_CHANNEL_SETUP.md) | Case volumes, roster, channel owner | R10 (with R1) |
| How good is our support? Prepare the monthly report or the weekly triage | [Service quality and reporting](SERVICE_QUALITY_AND_REPORTING.md) | Case data, privacy purpose, named reviewer | R10 |
| Can we promise this service level? | [Service quality and reporting](SERVICE_QUALITY_AND_REPORTING.md) section 2 | Achieved times at peak, roster | R10 |
| Get support ready for a launch or release | [Launch and release readiness](LAUNCH_AND_RELEASE_READINESS.md) | Brief, test version, approved claims | R10 (with R8) |
| Change terms or prices, handle a renewal, a damage claim or a trade account | [Customer terms and changes](CUSTOMER_TERMS_AND_CHANGES.md) | Current terms, Legal's notice rules | R11 |
| Write a help article | [Knowledge base article](KNOWLEDGE_BASE_ARTICLE.md) | Tested evidence; product version | R8 (with R1, R2) |

## How to use a template

Every template has the same sections: purpose; when to use (and when not); inputs and evidence; the template; how an agent runs it (including what the agent may and may not do alone, and who approves); quality checklist; worked example; common mistakes. Fill from authoritative sources (helpdesk, CRM, billing, product analytics with consent, incident record), record source and as-of for every figure, and mark assumptions. Each quality checklist has two parts. **Draft quality** is what a first draft must pass; a field marked Unknown, with how and from whom the answer will be obtained, passes it, and an invented value never does. **Adoption gates** (approvals, independent review, acknowledgements, external actions and checks that need data the business has not yet supplied) stay open until the output is adopted, and nothing is used, sent or published while a gate is open. A draft is finished when draft quality passes, not when every field has text. The worked example in each template shows a draft that passes its own checklist: copy its patterns, not its figures. Targets in a template are internal targets until the owner publishes them; never present a target as a guarantee.

## Index

| Template | Route | Output | Depends on |
|---|---|---|---|
| [Support macro library with tone rules](SUPPORT_MACRO_LIBRARY.md) | R1 (with R6, R9) | Approved reply set, tone rules, macro register | Brand voice (GTM brand book), KB, contact policy |
| [Severity and escalation matrix](SEVERITY_AND_ESCALATION_MATRIX.md) | R1, R4 (with R2) | P0 to P3 definitions, response and update targets, escalation paths | Coverage, incident owner, contract terms |
| [Customer onboarding plan, first 30 days](ONBOARDING_PLAN_30_DAYS.md) | R5 | Milestone plan per new account, verified value evidence | GTM handover, entitlement, KB |
| [Customer health score](CUSTOMER_HEALTH_SCORE.md) | R5 | Scored accounts, risk bands, retention handover to GTM | Consented usage data, cases, billing status |
| [Complaint and service recovery procedure](COMPLAINT_AND_SERVICE_RECOVERY.md) | R6 | Complaint record, response letters, recovery plan | Complaint policy, remedy decision table |
| [Refund, credit and replacement decision table](REMEDY_DECISION_TABLE.md) | R7 (with R6) | Remedy authority register, frozen remedy intent, Finance exposure confirmation | Terms, billing, Finance, remedy register |
| [Incident customer communication templates](INCIDENT_CUSTOMER_COMMUNICATIONS.md) | R4 | Status page and email updates by stage, evidence log for each claim | Severity matrix, incident record, essential-notice authority |
| [Customer survey programme](CUSTOMER_SURVEY_PROGRAMME.md) | R8 (with R9) | Survey design, cadence, close-the-loop queue, theme report | Contact policy, case closure data |
| [Knowledge base article](KNOWLEDGE_BASE_ARTICLE.md) | R8 (with R1, R2) | Version-scoped, reviewed, expiring article | Tested evidence, product version |
| [Support channel set-up and review](SUPPORT_CHANNEL_SETUP.md) | R10 (with R1) | Tested channel register, scripts, community rules | Roster, IT, Legal on recording |
| [Service quality and reporting](SERVICE_QUALITY_AND_REPORTING.md) | R10 | Deliverability check, quality sample, triage meeting, monthly page | Case data, Finance cost, privacy approval |
| [Launch and release readiness](LAUNCH_AND_RELEASE_READINESS.md) | R10 (with R8) | Trained support, approved help, recorded impact view | Product brief, test version, approved claims |
| [Customer terms and changes](CUSTOMER_TERMS_AND_CHANGES.md) | R11 (with R7) | Where terms are shown, acceptance proof, notices, claim record, account decision | Legal, GTM, Finance |

Suggested order for a new business: support channel set-up and customer terms first, then severity and escalation matrix, support macro library, knowledge base article, complaint and service recovery, remedy decision table, incident communications, onboarding plan, health score, then service quality and reporting, launch readiness with the next release, and the customer survey programme once closure and contact data are reliable.

## The worked example company (fictional)

All worked examples use one fictional business so the templates connect with the GTM and Finance templates: **Fernhill Software Ltd**, a UK scheduling and job-management tool for small trades businesses (plumbers, electricians, heating engineers; 2 to 25 staff). 14 staff (16 from January 2027), about 900 paying firms and 3,297 users in October 2026, Core £39 and Plus £55 per user per month plus VAT, monthly subscription with no fixed term for self-serve firms, and 85 larger firms on 30-day invoice terms through inside sales. Plus includes automated appointment reminder texts to the firm's own customers.

Roles: founder and CEO (accountable CX owner and contracting owner above remedy limits; qualified essential-notice owner, advised by an external solicitor); CX lead (relationship owner and contact policy owner, case quality, budget holder up to £1,000 per item); two support and onboarding advisers (human); head of growth (marketing consent and suppression, renewal and expansion offers); head of product; CTO (incident owner for service and security incidents, engineering releases); finance and operations manager (Finance: exposure, credit notes and refunds through the Finance payment route). Agents: CX Lead agent, a pooled CX specialist (support, success and knowledge), an advanced support specialist used on demand, and an independent reviewer (DA and verifier, separate identity). Channels: in-app chat, email and phone callback; public status page. Staffed hours: Monday to Friday 07:30 to 18:00 and Saturday 08:00 to 12:00 (chat and email), UK time. Out of hours: the CTO is paged for P0 and P1 service incidents on a best-efforts basis, last tested in an October 2026 drill; there is no 24/7 support promise.

Shared reference points: monthly logo churn 2.4% in October 2026 against a 2.0% budget; first contact resolution 68% (target 75%); firms with two or more engineers active by day 7, 48% (target 60%); first invoice sent within 14 days, 39% (target 50%); the CX day-3 onboarding call reach rate key result of 80%; disputed account FH-A-0297 (CX case C-2291); sales handover FH-A-0912 (Plus, 12 users, start 6 January 2027). Fernhill, its people and every figure are invented for illustration.

**Known example inconsistency, carried from GTM and Finance:** cohort retention (88%, 79%, 71%) and 2.4% blended monthly logo churn use different bases and do not yet reconcile. The health score example uses neither as a model input.
