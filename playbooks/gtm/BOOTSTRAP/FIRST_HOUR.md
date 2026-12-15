# First hour

Template: BOOTSTRAP/FIRST_HOUR v1

## Owner questions, with safe defaults

| # | Question | Safe default if unanswered |
|---|---|---|
| 1 | Who is each person in "People and routes" in AGENTS/README.md, the independent person included? | Nothing goes live until every row has a name |
| 2 | Who is the accountable owner, the budget owner, the risk and privacy owner and the incident contact, and who is each deputy? (A person may hold several roles.) | Nothing goes live; drafts and research continue |
| 3 | Which business model fits (online shop, services, self-serve software, B2B, mixed), and which routes will you use first? | The Lead drafts the plan for the model it infers from existing records, and holds every route in SHADOW |
| 4 | What is the highest cost you will accept for one result, and after how many days of missing figures must advertising stop (the cost ceiling and the freeze limit)? | No paid launch and no increase in spending |
| 5 | What are your sending limits for outbound email (new prospects a day, messages in a batch, touches, days between them, and the stop points for bounces, spam reports and complaints)? | No outbound send; drafts only |
| 6 | Which countries, channels and audiences may you contact, and what did people agree to when they signed up? | Marketing contact is held; service messages go on |
| 7 | Who approves a claim, an offer or a price, and where is the claims register? | No new claim, offer or price is used; only approved wording |

## First-hour checklist

- [ ] The business profile (from [CONFIG/BUSINESS_PROFILE.template.json](../CONFIG/BUSINESS_PROFILE.template.json)) is copied into a private workspace and the unknown fields are listed; capabilities that depend on them stay disabled
- [ ] Every real tool and permission is listed read-only and mapped to a role, the actual actor and its data class (see [OPERATIONS/BOOTSTRAP_AND_RUNTIME.md](../OPERATIONS/BOOTSTRAP_AND_RUNTIME.md))
- [ ] The existing CRM, commerce, finance and analytics records are read to find the funnel, the live campaigns, open commitments and deadlines before any new work is generated
- [ ] The current claims, suppression lists, consent records and channel rules are located, and their owners and ages written down
- [ ] Every route is confirmed to be in SHADOW (autonomy level L0) and every external write is disabled
- [ ] The first safe piece of work is chosen: usually the baseline report of the funnel and the one bottleneck with a measurable goal

## Before any route leaves SHADOW

- [ ] The first-week setup of GOALS, LOOPS and GRAPHS in MASTER_PLAYBOOK.md is complete, with evidence
- [ ] The common architecture is pinned and the compatibility record is reviewed ([COMMON/COMPATIBILITY.md](../COMMON/COMPATIBILITY.md))
- [ ] The acceptance scenarios in [VALIDATION/ACCEPTANCE_TESTS.md](../VALIDATION/ACCEPTANCE_TESTS.md) that apply to the route have run in a sandbox with synthetic data, and the evidence is kept
- [ ] The owner has signed the launch record naming the enabled capabilities, routes, autonomy level, limits, expiry and tested safeguards
- [ ] An immediately accessible stop control exists and its test is recorded
- [ ] The independent devil's advocate and verifier exist for this route (a person or a separate session), and the people in [AGENTS/README.md](README.md) are named
