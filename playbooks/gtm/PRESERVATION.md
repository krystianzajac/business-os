# What was kept from 3.0.0

This page maps what 3.0.0 required to where it is in 4.0.0, so that the move to the shared templates removed nothing. Where a place says "same words", the text was compared with 3.0.0 and found equal. Where a document was rebuilt on the template, the old text is kept under its own heading in the same file or in the file named. Nothing was loosened. The only new duties are listed in [CHANGELOG.md](CHANGELOG.md) under "If you are on 3.0.0".

## Core rules

The 23 rules of 3.0.0 keep their numbers and words. Rules 24 and 25 are new in 4.0.0, and the rules are now grouped under headings. The text of the rules was compared by script with 3.0.0 on 15 December 2026, and no rule differs.

| Rule in 3.0.0 | What it says | Where it is in 4.0.0 |
|---|---|---|
| 1 | Pursue only approved business goals | Same number, same words: [CORE_RULES.md](CORE_RULES.md) rule 1 |
| 2 | Every material action has a business/workspace ID, accountable owner, task, route, evidence and outcome | Same number, same words: [CORE_RULES.md](CORE_RULES.md) rule 2 |
| 3 | Only authenticated authorised humans set strategy, change authority, approve budgets or accept risks within la... | Same number, same words: [CORE_RULES.md](CORE_RULES.md) rule 3 |
| 4 | No agent widens its own permissions, budget, tools, data access, audience, channels or autonomy level | Same number, same words: [CORE_RULES.md](CORE_RULES.md) rule 4 |
| 5 | Review, verification, approval and execution are separate functions | Same number, same words: [CORE_RULES.md](CORE_RULES.md) rule 5 |
| 6 | Prepare and optimise autonomously | Same number, same words: [CORE_RULES.md](CORE_RULES.md) rule 6 |
| 7 | For new or materially changed external work, consequential decisions and policy releases, use independent Devi... | Same number, same words: [CORE_RULES.md](CORE_RULES.md) rule 7 |
| 8 | Respect settled decisions | Same number, same words: [CORE_RULES.md](CORE_RULES.md) rule 8 |
| 9 | Truth is non-negotiable | Same number, same words: [CORE_RULES.md](CORE_RULES.md) rule 9 |
| 10 | Respect privacy, channel law, platform rules, customer choice and accessibility | Same number, same words: [CORE_RULES.md](CORE_RULES.md) rule 10 |
| 11 | Isolate every business, brand, tenant, account, browser profile, identity, data store and budget | Same number, same words: [CORE_RULES.md](CORE_RULES.md) rule 11 |
| 12 | Keep secrets in an approved managed secret store | Same number, same words: [CORE_RULES.md](CORE_RULES.md) rule 12 |
| 13 | No blind retries of side effects | Same number, same words: [CORE_RULES.md](CORE_RULES.md) rule 13 |
| 14 | Stop affected capabilities on material incident, expired policy, unavailable guardrail, abnormal spend, identi... | Same number, same words: [CORE_RULES.md](CORE_RULES.md) rule 14 |
| 15 | Every goal has a metric definition, baseline, target, deadline, owner, dependencies and guardrails | Same number, same words: [CORE_RULES.md](CORE_RULES.md) rule 15 |
| 16 | Every task has acceptance criteria and next action | Same number, same words: [CORE_RULES.md](CORE_RULES.md) rule 16 |
| 17 | Record feedback, failures and lessons in the same run | Same number, same words: [CORE_RULES.md](CORE_RULES.md) rule 17 |
| 18 | Be useful, concise, brand-appropriate and commercially literate | Same number, same words: [CORE_RULES.md](CORE_RULES.md) rule 18 |
| 19 | External authority binds the whole operation, not just the creative | Same number, same words: [CORE_RULES.md](CORE_RULES.md) rule 19 |
| 20 | Treat commitments and potentially continuing exposure as spent capacity until positively reconciled | Same number, same words: [CORE_RULES.md](CORE_RULES.md) rule 20 |
| 21 | Human control survives outages and restores | Same number, same words: [CORE_RULES.md](CORE_RULES.md) rule 21 |
| 22 | Optimise the whole commercial system, including customer trust, fulfilment, contribution and human time | Same number, same words: [CORE_RULES.md](CORE_RULES.md) rule 22 |
| 23 | Pin the common architecture version and use semantic shared risk classes, original local tiers, receiver class... | Same number, same words: [CORE_RULES.md](CORE_RULES.md) rule 23 |

## Safeguards and checks

| Safeguard of 3.0.0 | Where it is in 4.0.0 |
|---|---|
| Every route starts in SHADOW (autonomy level L0) | [ROUTES.md](ROUTES.md), [MASTER_PLAYBOOK.md](MASTER_PLAYBOOK.md), [OPERATIONS/AUTHORITY.md](OPERATIONS/AUTHORITY.md) |
| Authority tiers T0 to T4 and autonomy levels L0 to L3, no promotion without the owner | [MASTER_PLAYBOOK.md](MASTER_PLAYBOOK.md) (risk classes), [OPERATIONS/AUTHORITY.md](OPERATIONS/AUTHORITY.md), [DEPLOYMENT.md](DEPLOYMENT.md) |
| Safe action protocol for outside actions (freeze, check again, act once, read back, reconcile) | [MASTER_PLAYBOOK.md](MASTER_PLAYBOOK.md), [OPERATIONS/WORK_ENGINE.md](OPERATIONS/WORK_ENGINE.md) |
| Release gates G0 to G7 | [MASTER_PLAYBOOK.md](MASTER_PLAYBOOK.md), under "Release gates" |
| Independent devil's advocate and verifier; no self-review | [AGENTS/devils-advocate.md](AGENTS/devils-advocate.md), [AGENTS/verifier.md](AGENTS/verifier.md), [OPERATIONS/REVIEW_AND_APPROVALS.md](OPERATIONS/REVIEW_AND_APPROVALS.md) |
| Outbound send check `outbound_send` and the sending limits table | [VALIDATION/check_preflight.py](VALIDATION/check_preflight.py), [FORMS/OUTBOUND_SEQUENCES.md](FORMS/OUTBOUND_SEQUENCES.md), [ROUTES/outbound.md](ROUTES/outbound.md) |
| Paid campaign checks `money_screen`, `ad_brake`, `paid_weekly` | [VALIDATION/check_preflight.py](VALIDATION/check_preflight.py), [ROUTES/paid-campaign.md](ROUTES/paid-campaign.md), [OPERATIONS/MEASUREMENT.md](OPERATIONS/MEASUREMENT.md) |
| Tracking proof (`tracking`) and `deal_watch` | [OPERATIONS/MEASUREMENT.md](OPERATIONS/MEASUREMENT.md), [FORMS/SALES_PLAYBOOK.md](FORMS/SALES_PLAYBOOK.md), [OPERATIONS/ROUTE_ADDITIONS.md](OPERATIONS/ROUTE_ADDITIONS.md) |
| Hand-off check and board check | [VALIDATION/check_handoff.py](VALIDATION/check_handoff.py), [VALIDATION/check_board.py](VALIDATION/check_board.py) |
| The 76 acceptance scenarios, A01 to A76 | [VALIDATION.md](VALIDATION.md) (all 76, state NOT RUN), [VALIDATION/ACCEPTANCE_TESTS.md](VALIDATION/ACCEPTANCE_TESTS.md) |
| Opt-out, suppression and consent before any contact | [CORE_RULES.md](CORE_RULES.md) rules 10 and 11, [SECURITY/DATA_AND_CHANNELS.md](SECURITY/DATA_AND_CHANNELS.md) |
| Claims need an approved source and a live approval | [CORE_RULES.md](CORE_RULES.md) rule 9, [SECURITY/CLAIMS_AND_BRAND.md](SECURITY/CLAIMS_AND_BRAND.md) |
| Incident, access and stop controls | [SECURITY/INCIDENTS_AND_ACCESS.md](SECURITY/INCIDENTS_AND_ACCESS.md), [OPERATIONS/CONTROL_PLANE.md](OPERATIONS/CONTROL_PLANE.md), [DEPLOYMENT.md](DEPLOYMENT.md) |
| Weekly self-improvement retro, with its failure signals and metric | [MASTER_PLAYBOOK.md](MASTER_PLAYBOOK.md), under "Measures" and "Retro duty" |
| Common architecture pin and the local tiers | [COMMON/COMPATIBILITY.md](COMMON/COMPATIBILITY.md), [CORE_RULES.md](CORE_RULES.md) rule 23 |

## Parts of the package

| Part in 3.0.0 | Where it is in 4.0.0 |
|---|---|
| The 15 role files | [AGENTS/](AGENTS/README.md): same roles, rebuilt on the role template; each also carries the rule on matters about the business's own people |
| The 15 routes | [ROUTES.md](ROUTES.md) indexes them; the route pages in [ROUTES/](ROUTES/campaign-launch.md) are unchanged except for the new folder name |
| The 14 recipes | [COOKBOOK.md](COOKBOOK.md); the recipe files are unchanged |
| The practitioner and record forms in TEMPLATES/ | The same files in [FORMS/](FORMS/README.md), renamed from TEMPLATES/; the text is unchanged except for the folder name in links |
| START_HERE: how we work, human adoption, agent startup, recipes, precedence | [START_HERE.md](START_HERE.md), each under its own heading |
| MASTER_PLAYBOOK: operating model, work portfolio, gates, cadence, success, control plane, common architecture | [MASTER_PLAYBOOK.md](MASTER_PLAYBOOK.md), each under its own heading |
| WHY_THIS_PLAYBOOK_EXISTS | [WHY_THIS_PLAYBOOK_EXISTS.md](WHY_THIS_PLAYBOOK_EXISTS.md), the old text under the template headings |
| The strategy session skill and the offline tests | Unchanged except for the folder name; see the repository's `skills/gtm-strategy-session` |

## What was not checked

The comparison of rule text was done by script. The comparison of the other rows was done by reading and by search for the names, not by script, and a person who did not write this version has not checked it. That is also why the version is not called certified.
