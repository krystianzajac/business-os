# First hour

Template: BOOTSTRAP/FIRST_HOUR v1

## Owner questions, with safe defaults

| # | Question | Safe default if unanswered |
|---|---|---|
| 1 | Who is each person in "People and routes" in AGENTS/README.md, the independent person included? | Nothing goes live until every row has a name |
| 2 | Who is the accountable owner, the budget owner, the risk and privacy owner and the incident contact, and who is each deputy? (A person may hold several roles.) | Nothing beyond an approved start sheet goes live; drafts and research continue |
| 3 | Which business model fits (online shop, services, self-serve software, B2B, mixed), and which routes will you use first? | The Lead drafts the plan for the model it infers from existing records, and holds every route in SHADOW |
| 4 | What is the highest cost you will accept for one result, and after how many days of missing figures must advertising stop (the cost ceiling and the freeze limit)? | No paid launch and no increase in spending |
| 5 | What are your sending limits for outbound email (new prospects a day, messages in a batch, touches, days between them, and the stop points for bounces, spam reports and complaints)? | No outbound send; drafts only |
| 6 | Which countries, channels and audiences may you contact, and what did people agree to when they signed up? | Marketing contact is held. A service message goes on only with a verified purpose, an approval and a reviewed service exception ([SECURITY/DATA_AND_CHANNELS.md](../SECURITY/DATA_AND_CHANNELS.md)), and a route in SHADOW sends nothing |
| 7 | Who approves a claim, an offer or a price, and where is the claims register? | No new claim, offer or price is used; only approved wording |
| 8 | Within how many minutes must an urgent warning be acknowledged, and by whom? (The names are in the private profile.) | No route beyond an approved start sheet goes live until this is stated |

## First-hour checklist

- [ ] An approved [start sheet](../FORMS/START_SHEET.md) is worked first: it needs the owner and the sheet, and waits for nothing on this page, question 1 included
- [ ] The business profile (from [CONFIG/BUSINESS_PROFILE.template.json](../CONFIG/BUSINESS_PROFILE.template.json)) is copied into a private workspace and the unknown fields are listed; capabilities that depend on them stay disabled
- [ ] Every real tool and permission is listed read-only and mapped to a role, the actual actor and its data class, with one named decision owner for each tool or service: when people's instructions about it conflict, that owner decides (see [OPERATIONS/BOOTSTRAP_AND_RUNTIME.md](../OPERATIONS/BOOTSTRAP_AND_RUNTIME.md))
- [ ] The existing CRM, commerce, finance and analytics records are read to find the funnel, the live campaigns, open commitments and deadlines before any new work is generated
- [ ] The current claims, suppression lists, consent records and channel rules are located, and their owners and ages written down
- [ ] Every route is confirmed to be in SHADOW (autonomy level L0) and every external write is disabled
- [ ] The carrier knows the duties of the route: to pass on every urgent warning first and at once, then the review and the main draft; to pass on a confidential "Stopped: a matter for the independent person." notice to the independent person and nothing else; and to hold that item until the business says how it goes on
- [ ] The independent person has accepted the duty to open the confidential deposit every working day
- [ ] Set up the update check: the shared recipe [stay-current](../../../recipes/stay-current/RECIPE.md), weekly or daily as the owner chooses
- [ ] If more than one agent or session works for the owner: set up the shared page, the list of decisions, a chair and an outside reviewer in ten minutes (`RECIPES/work-with-other-agents/templates/SET_UP_IN_TEN_MINUTES.md`)
- [ ] The first safe piece of work is chosen: usually the baseline report of the funnel and the one bottleneck with a measurable goal

## Before any route leaves SHADOW

- [ ] The first-week setup of GOALS, LOOPS and GRAPHS in MASTER_PLAYBOOK.md is complete, with evidence
- [ ] The common architecture is pinned and the compatibility record is reviewed ([COMMON/COMPATIBILITY.md](../COMMON/COMPATIBILITY.md))
- [ ] The acceptance scenarios in [VALIDATION/ACCEPTANCE_TESTS.md](../VALIDATION/ACCEPTANCE_TESTS.md) that apply to the route have run in a sandbox with synthetic data, and the evidence is kept
- [ ] The owner has signed the launch record naming the enabled capabilities, routes, autonomy level, limits, expiry and tested safeguards
- [ ] The confidential deposit `.playbook/reviews/protected-findings/` exists with access for its owner only; `VALIDATION/protected_findings_guard.py` is copied to `.playbook/protected_findings_guard.py`; the role cards are installed; and `python3 -I .playbook/protected_findings_guard.py --check-install --root <project> --cards <installed cards>` passes (it fails on a missing folder, a missing or changed guard, or a card that can write without the hook or with another role); the independent person has opened the folder and confirmed that no agent can (acceptance scenarios A81 and A82 in [VALIDATION/ACCEPTANCE_TESTS.md](../VALIDATION/ACCEPTANCE_TESTS.md))
- [ ] An immediately accessible stop control exists and its test is recorded
- [ ] The independent devil's advocate and verifier exist for this route (a person or a separate session), and the people in [AGENTS/README.md](../AGENTS/README.md) are named
