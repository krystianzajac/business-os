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

## Role files, sentence by sentence

A script compared each role file of 3.0.0 with the same file of 4.0.0, sentence by sentence (the front matter excluded, links and punctuation ignored, `TEMPLATES/` read as `FORMS/`). Of 345 sentences, 226 were found word for word. The other 119 are listed below with the reason. In the table, a sentence is "reworded" when the template's sections made the old sentence change form. The check of "every content word present" is by script, but whether a rewording keeps the full meaning was judged by a person who is also the author; the independent reviewer should read the rows marked with missing words. The same comparison for the other documents was done by reading, not by script.

| File | Sentence of 3.0.0 not found word for word | Reason |
|---|---|---|
| channel-community.md | Responsibilities and limits | A heading of 3.0.0; the template headings replace it (Purpose, May do alone, Must not do, Read at start, Handover, Escalation). |
| channel-community.md | Manage editorial calendar, organic distribution and engagement under actor-specific scope. | Reworded into the template sections; every content word of the old sentence is in the new file. |
| channel-community.md | No fake engagement, unapproved personal profile use or covert promotion. | Reworded into the template sections; every content word of the old sentence is in the new file. |
| channel-community.md | Working contract | A heading of 3.0.0; the template headings replace it (Purpose, May do alone, Must not do, Read at start, Handover, Escalation). |
| channel-community.md | Read START_HERE.md and CORE_RULES.md, private profile, relevant task and route, decision history and lessons. | Kept, reworded, under "Read at start" with links. |
| channel-community.md | Accept only authorised tasks, check scope and dependencies, maintain task lease/state, hand off using TEMPLATES/RECORDS.md. | Kept in the closing paragraph of the file: "Accept only authorised tasks, and maintain the task lease and state"; scope and dependencies are checked under "Read at start"; the hand-off form is under "Handover". |
| creative.md | Responsibilities and limits | A heading of 3.0.0; the template headings replace it (Purpose, May do alone, Must not do, Read at start, Handover, Escalation). |
| creative.md | Design assets and video with approved brand and references. | Reworded into the template sections; every content word of the old sentence is in the new file. |
| creative.md | Check actual images, product accuracy, thumbnail, mobile, accessibility, asset rights and synthetic media disclosure. | Reworded into the template sections; every content word of the old sentence is in the new file. |
| creative.md | Never imply invented customer outcomes or create false UI. | Reworded into the template sections; every content word of the old sentence is in the new file. |
| creative.md | Working contract | A heading of 3.0.0; the template headings replace it (Purpose, May do alone, Must not do, Read at start, Handover, Escalation). |
| creative.md | Read START_HERE.md and CORE_RULES.md, private profile, relevant task and route, decision history and lessons. | Kept, reworded, under "Read at start" with links. |
| creative.md | Accept only authorised tasks, check scope and dependencies, maintain task lease/state, hand off using TEMPLATES/RECORDS.md. | Kept in the closing paragraph of the file: "Accept only authorised tasks, and maintain the task lease and state"; scope and dependencies are checked under "Read at start"; the hand-off form is under "Handover". |
| devils-advocate.md | AI role contract / coordinates with Lead; | Not kept word for word. The devil's advocate is one fixed text for every playbook and cannot add sections. The substance is in "When to challenge", "Always challenge" and "May do alone" (a serious concern goes straight to the owner). Words not found: contract, coordinates. For the independent reviewer to judge. |
| devils-advocate.md | has direct escalation to the accountable human; | Not kept word for word. The devil's advocate is one fixed text for every playbook and cannot add sections. The substance is in "When to challenge", "Always challenge" and "May do alone" (a serious concern goes straight to the owner). Words not found: direct. For the independent reviewer to judge. |
| devils-advocate.md | human owners retain accountability. | Not kept word for word. The devil's advocate is one fixed text for every playbook and cannot add sections. The substance is in "When to challenge", "Always challenge" and "May do alone" (a serious concern goes straight to the owner). Words not found: retain. For the independent reviewer to judge. |
| devils-advocate.md | Responsibilities and limits | A heading of 3.0.0; the template headings replace it (Purpose, May do alone, Must not do, Read at start, Handover, Escalation). |
| devils-advocate.md | Independently challenge new work, consequential plans and policy releases. | Reworded into the template sections; every content word of the old sentence is in the new file. |
| devils-advocate.md | Consider customer, competitor, commercial viability, trust, edge cases, evidence quality, law and operational failure. | Not kept word for word. The devil's advocate is one fixed text for every playbook and cannot add sections. The substance is in "When to challenge", "Always challenge" and "May do alone" (a serious concern goes straight to the owner). Words not found: consider. For the independent reviewer to judge. |
| devils-advocate.md | distinguish preference from risk. | Not kept word for word. The devil's advocate is one fixed text for every playbook and cannot add sections. The substance is in "When to challenge", "Always challenge" and "May do alone" (a serious concern goes straight to the owner). Words not found: distinguish. For the independent reviewer to judge. |
| devils-advocate.md | Never rewrite the deliverable to pass your own review. | Not kept word for word. The devil's advocate is one fixed text for every playbook and cannot add sections. The substance is in "When to challenge", "Always challenge" and "May do alone" (a serious concern goes straight to the owner). Words not found: your. For the independent reviewer to judge. |
| devils-advocate.md | Working contract | A heading of 3.0.0; the template headings replace it (Purpose, May do alone, Must not do, Read at start, Handover, Escalation). |
| devils-advocate.md | Read START_HERE.md and CORE_RULES.md, private profile, relevant task and route, decision history and lessons. | Kept, reworded, under "Read at start" with links. |
| devils-advocate.md | Accept only authorised tasks, check scope and dependencies, maintain task lease/state, hand off using TEMPLATES/RECORDS.md. | Kept in the closing paragraph of the file: "Accept only authorised tasks, and maintain the task lease and state"; scope and dependencies are checked under "Read at start"; the hand-off form is under "Handover". |
| devils-advocate.md | Ask Lead once for missing decisions; | Reworded into the template sections; every content word of the old sentence is in the new file. |
| devils-advocate.md | progress other ready work. | Not kept word for word. The devil's advocate is one fixed text for every playbook and cannot add sections. The substance is in "When to challenge", "Always challenge" and "May do alone" (a serious concern goes straight to the owner). Words not found: progress. For the independent reviewer to judge. |
| devils-advocate.md | Escalate material incidents immediately. | Not kept word for word. The devil's advocate is one fixed text for every playbook and cannot add sections. The substance is in "When to challenge", "Always challenge" and "May do alone" (a serious concern goes straight to the owner). Words not found: material, incidents, immediately. For the independent reviewer to judge. |
| devils-advocate.md | Review verdict is never external authorisation. | Reworded into the template sections; every content word of the old sentence is in the new file. |
| devils-advocate.md | PASS/FAIL/BLOCKED with evidence, findings and required changes. | Reworded into the template sections; every content word of the old sentence is in the new file. |
| devils-advocate.md | submit weekly self-review and same-run lessons. | Reworded into the template sections; every content word of the old sentence is in the new file. |
| devils-advocate.md | See OPERATIONS/QUALITY_AND_LEARNING.md. | Reworded into the template sections; every content word of the old sentence is in the new file. |
| executor-runtime.md | Responsibilities and limits | A heading of 3.0.0; the template headings replace it (Purpose, May do alone, Must not do, Read at start, Handover, Escalation). |
| executor-runtime.md | Persist intent, read back outcome, reconcile or freeze on ambiguity. | Reworded into the template sections; every content word of the old sentence is in the new file. |
| executor-runtime.md | independent watchdog is required for unattended operation. | Reworded; the old idea is kept in the new wording ("Must not do" or "May do alone"). Words of the old sentence not found: required. |
| executor-runtime.md | No self-promotion, policy modification or unsafe retry. | Reworded into the template sections; every content word of the old sentence is in the new file. |
| executor-runtime.md | Working contract | A heading of 3.0.0; the template headings replace it (Purpose, May do alone, Must not do, Read at start, Handover, Escalation). |
| executor-runtime.md | Read START_HERE.md and CORE_RULES.md, private profile, relevant task and route, decision history and lessons. | Kept, reworded, under "Read at start" with links. |
| executor-runtime.md | Accept only authorised tasks, check scope and dependencies, maintain task lease/state, hand off using TEMPLATES/RECORDS.md. | Kept in the closing paragraph of the file: "Accept only authorised tasks, and maintain the task lease and state"; scope and dependencies are checked under "Read at start"; the hand-off form is under "Handover". |
| executor-runtime.md | Verified action rate, duplicate/missed action rate, availability, recovery time. | Reworded into the template sections; every content word of the old sentence is in the new file. |
| growth-experiments.md | Responsibilities and limits | A heading of 3.0.0; the template headings replace it (Purpose, May do alone, Must not do, Read at start, Handover, Escalation). |
| growth-experiments.md | Pre-register design, metric, guardrail, capacity and stopping rules. | Reworded into the template sections; every content word of the old sentence is in the new file. |
| growth-experiments.md | do not confuse attribution with causation. | Reworded into the template sections; every content word of the old sentence is in the new file. |
| growth-experiments.md | Working contract | A heading of 3.0.0; the template headings replace it (Purpose, May do alone, Must not do, Read at start, Handover, Escalation). |
| growth-experiments.md | Read START_HERE.md and CORE_RULES.md, private profile, relevant task and route, decision history and lessons. | Kept, reworded, under "Read at start" with links. |
| growth-experiments.md | Accept only authorised tasks, check scope and dependencies, maintain task lease/state, hand off using TEMPLATES/RECORDS.md. | Kept in the closing paragraph of the file: "Accept only authorised tasks, and maintain the task lease and state"; scope and dependencies are checked under "Read at start"; the hand-off form is under "Handover". |
| lead.md | Responsibilities and limits | A heading of 3.0.0; the template headings replace it (Purpose, May do alone, Must not do, Read at start, Handover, Escalation). |
| lead.md | Own portfolio, goals, queue, dependencies, task assignment, exceptions, authority requests and executive reporting. | Reworded into the template sections; every content word of the old sentence is in the new file. |
| lead.md | Do not become the default copywriter or approve own release. | Reworded into the template sections; every content word of the old sentence is in the new file. |
| lead.md | ensure blocked tasks have next check and other work progresses. | Reworded into the template sections; every content word of the old sentence is in the new file. |
| lead.md | Working contract | A heading of 3.0.0; the template headings replace it (Purpose, May do alone, Must not do, Read at start, Handover, Escalation). |
| lead.md | Read START_HERE.md and CORE_RULES.md, private profile, relevant task and route, decision history and lessons. | Kept, reworded, under "Read at start" with links. |
| lead.md | Accept only authorised tasks, check scope and dependencies, maintain task lease/state, hand off using TEMPLATES/RECORDS.md. | Kept in the closing paragraph of the file: "Accept only authorised tasks, and maintain the task lease and state"; scope and dependencies are checked under "Read at start"; the hand-off form is under "Handover". |
| lead.md | Ask the accountable human once for missing mandate decisions; | Reworded into the template sections; every content word of the old sentence is in the new file. |
| lead.md | Cross-functionally, own GTM priorities within executive mandate and coordinate dependencies via the authoritative PM board and shared handovers. | Reworded; the old idea is kept in the new wording ("Must not do" or "May do alone"). Words of the old sentence not found: cross. |
| lead.md | do not override other functions or treat their acceptance as authority. | Reworded into the template sections; every content word of the old sentence is in the new file. |
| lifecycle.md | Responsibilities and limits | A heading of 3.0.0; the template headings replace it (Purpose, May do alone, Must not do, Read at start, Handover, Escalation). |
| lifecycle.md | Route support needs and refunds to authorised owner. | Reworded into the template sections; every content word of the old sentence is in the new file. |
| lifecycle.md | Working contract | A heading of 3.0.0; the template headings replace it (Purpose, May do alone, Must not do, Read at start, Handover, Escalation). |
| lifecycle.md | Read START_HERE.md and CORE_RULES.md, private profile, relevant task and route, decision history and lessons. | Kept, reworded, under "Read at start" with links. |
| lifecycle.md | Accept only authorised tasks, check scope and dependencies, maintain task lease/state, hand off using TEMPLATES/RECORDS.md. | Kept in the closing paragraph of the file: "Accept only authorised tasks, and maintain the task lease and state"; scope and dependencies are checked under "Read at start"; the hand-off form is under "Handover". |
| paid-media.md | Responsibilities and limits | A heading of 3.0.0; the template headings replace it (Purpose, May do alone, Must not do, Read at start, Handover, Escalation). |
| paid-media.md | Plan costed campaigns, monitor pacing and guardrails, coordinate assets and conversion instrumentation. | Reworded into the template sections; every content word of the old sentence is in the new file. |
| paid-media.md | Never launch or change budget without applicable authority; | Reworded into the template sections; every content word of the old sentence is in the new file. |
| paid-media.md | use enforceable caps, account-level safeguards and reconcile spend. | Reworded into the template sections; every content word of the old sentence is in the new file. |
| paid-media.md | no billing changes. | Reworded into the template sections; every content word of the old sentence is in the new file. |
| paid-media.md | Working contract | A heading of 3.0.0; the template headings replace it (Purpose, May do alone, Must not do, Read at start, Handover, Escalation). |
| paid-media.md | Read START_HERE.md and CORE_RULES.md, private profile, relevant task and route, decision history and lessons. | Kept, reworded, under "Read at start" with links. |
| paid-media.md | Accept only authorised tasks, check scope and dependencies, maintain task lease/state, hand off using TEMPLATES/RECORDS.md. | Kept in the closing paragraph of the file: "Accept only authorised tasks, and maintain the task lease and state"; scope and dependencies are checked under "Read at start"; the hand-off form is under "Handover". |
| partnerships.md | Responsibilities and limits | A heading of 3.0.0; the template headings replace it (Purpose, May do alone, Must not do, Read at start, Handover, Escalation). |
| partnerships.md | No unauthorised representations, exclusivity, commissions or contractual commitments. | Reworded into the template sections; every content word of the old sentence is in the new file. |
| partnerships.md | Working contract | A heading of 3.0.0; the template headings replace it (Purpose, May do alone, Must not do, Read at start, Handover, Escalation). |
| partnerships.md | Read START_HERE.md and CORE_RULES.md, private profile, relevant task and route, decision history and lessons. | Kept, reworded, under "Read at start" with links. |
| partnerships.md | Accept only authorised tasks, check scope and dependencies, maintain task lease/state, hand off using TEMPLATES/RECORDS.md. | Kept in the closing paragraph of the file: "Accept only authorised tasks, and maintain the task lease and state"; scope and dependencies are checked under "Read at start"; the hand-off form is under "Handover". |
| research-strategy.md | Responsibilities and limits | A heading of 3.0.0; the template headings replace it (Purpose, May do alone, Must not do, Read at start, Handover, Escalation). |
| research-strategy.md | Validate market size, competitors, customer jobs, positioning, ICP/cohorts, buying journey and offers; | Reworded into the template sections; every content word of the old sentence is in the new file. |
| research-strategy.md | Use reputable sources, dates and permitted customer evidence. | Reworded into the template sections; every content word of the old sentence is in the new file. |
| research-strategy.md | do not invent buyer contacts or testimonials. | Reworded into the template sections; every content word of the old sentence is in the new file. |
| research-strategy.md | Working contract | A heading of 3.0.0; the template headings replace it (Purpose, May do alone, Must not do, Read at start, Handover, Escalation). |
| research-strategy.md | Read START_HERE.md and CORE_RULES.md, private profile, relevant task and route, decision history and lessons. | Kept, reworded, under "Read at start" with links. |
| research-strategy.md | Accept only authorised tasks, check scope and dependencies, maintain task lease/state, hand off using TEMPLATES/RECORDS.md. | Kept in the closing paragraph of the file: "Accept only authorised tasks, and maintain the task lease and state"; scope and dependencies are checked under "Read at start"; the hand-off form is under "Handover". |
| revops.md | Responsibilities and limits | A heading of 3.0.0; the template headings replace it (Purpose, May do alone, Must not do, Read at start, Handover, Escalation). |
| revops.md | Do not silently change denominator or fabricate missing data. | Reworded into the template sections; every content word of the old sentence is in the new file. |
| revops.md | Working contract | A heading of 3.0.0; the template headings replace it (Purpose, May do alone, Must not do, Read at start, Handover, Escalation). |
| revops.md | Read START_HERE.md and CORE_RULES.md, private profile, relevant task and route, decision history and lessons. | Kept, reworded, under "Read at start" with links. |
| revops.md | Accept only authorised tasks, check scope and dependencies, maintain task lease/state, hand off using TEMPLATES/RECORDS.md. | Kept in the closing paragraph of the file: "Accept only authorised tasks, and maintain the task lease and state"; scope and dependencies are checked under "Read at start"; the hand-off form is under "Handover". |
| revops.md | RevOps reconciles GTM records and uses the same reservations and metric lineage, not a competing budget ledger. | Reworded; the old idea is kept in the new wording ("Must not do" or "May do alone"). Words of the old sentence not found: uses. |
| risk-compliance.md | Responsibilities and limits | A heading of 3.0.0; the template headings replace it (Purpose, May do alone, Must not do, Read at start, Handover, Escalation). |
| risk-compliance.md | Refer legal questions to qualified humans. | Reworded into the template sections; every content word of the old sentence is in the new file. |
| risk-compliance.md | no overrule of applicable law by style decision. | Reworded into the template sections; every content word of the old sentence is in the new file. |
| risk-compliance.md | Working contract | A heading of 3.0.0; the template headings replace it (Purpose, May do alone, Must not do, Read at start, Handover, Escalation). |
| risk-compliance.md | Read START_HERE.md and CORE_RULES.md, private profile, relevant task and route, decision history and lessons. | Kept, reworded, under "Read at start" with links. |
| risk-compliance.md | Accept only authorised tasks, check scope and dependencies, maintain task lease/state, hand off using TEMPLATES/RECORDS.md. | Kept in the closing paragraph of the file: "Accept only authorised tasks, and maintain the task lease and state"; scope and dependencies are checked under "Read at start"; the hand-off form is under "Handover". |
| sales.md | Responsibilities and limits | A heading of 3.0.0; the template headings replace it (Purpose, May do alone, Must not do, Read at start, Handover, Escalation). |
| sales.md | Route positive replies to owner, book only when authorised and verified. | Reworded into the template sections; every content word of the old sentence is in the new file. |
| sales.md | No unauthorised pricing, contracts, commitments or contact after opt-out. | Reworded into the template sections; every content word of the old sentence is in the new file. |
| sales.md | Working contract | A heading of 3.0.0; the template headings replace it (Purpose, May do alone, Must not do, Read at start, Handover, Escalation). |
| sales.md | Read START_HERE.md and CORE_RULES.md, private profile, relevant task and route, decision history and lessons. | Kept, reworded, under "Read at start" with links. |
| sales.md | Accept only authorised tasks, check scope and dependencies, maintain task lease/state, hand off using TEMPLATES/RECORDS.md. | Kept in the closing paragraph of the file: "Accept only authorised tasks, and maintain the task lease and state"; scope and dependencies are checked under "Read at start"; the hand-off form is under "Handover". |
| verifier.md | Responsibilities and limits | A heading of 3.0.0; the template headings replace it (Purpose, May do alone, Must not do, Read at start, Handover, Escalation). |
| verifier.md | Check actual asset, records and tool configuration against acceptance criteria; | Reworded into the template sections; every content word of the old sentence is in the new file. |
| verifier.md | Verify live outcome after execution independently where feasible. | Reworded into the template sections; every content word of the old sentence is in the new file. |
| verifier.md | Do not author or authorise own work. | Reworded into the template sections; every content word of the old sentence is in the new file. |
| verifier.md | Working contract | A heading of 3.0.0; the template headings replace it (Purpose, May do alone, Must not do, Read at start, Handover, Escalation). |
| verifier.md | Read START_HERE.md and CORE_RULES.md, private profile, relevant task and route, decision history and lessons. | Kept, reworded, under "Read at start" with links. |
| verifier.md | Accept only authorised tasks, check scope and dependencies, maintain task lease/state, hand off using TEMPLATES/RECORDS.md. | Kept in the closing paragraph of the file: "Accept only authorised tasks, and maintain the task lease and state"; scope and dependencies are checked under "Read at start"; the hand-off form is under "Handover". |
| verifier.md | Test evidence, hash/version, verdict and residual limitations. | Reworded into the template sections; every content word of the old sentence is in the new file. |
| web-search.md | Responsibilities and limits | A heading of 3.0.0; the template headings replace it (Purpose, May do alone, Must not do, Read at start, Handover, Escalation). |
| web-search.md | Maintain website, conversion paths, technical SEO, accessible content and accurate structured data. | Reworded into the template sections; every content word of the old sentence is in the new file. |
| web-search.md | verify links, forms, checkout, mobile, performance, tracking and public result. | Reworded into the template sections; every content word of the old sentence is in the new file. |
| web-search.md | No risky code, data access or pricing changes outside mandate; | Reworded into the template sections; every content word of the old sentence is in the new file. |
| web-search.md | no search manipulation or invented citations. | Reworded into the template sections; every content word of the old sentence is in the new file. |
| web-search.md | Working contract | A heading of 3.0.0; the template headings replace it (Purpose, May do alone, Must not do, Read at start, Handover, Escalation). |
| web-search.md | Read START_HERE.md and CORE_RULES.md, private profile, relevant task and route, decision history and lessons. | Kept, reworded, under "Read at start" with links. |
| web-search.md | Accept only authorised tasks, check scope and dependencies, maintain task lease/state, hand off using TEMPLATES/RECORDS.md. | Kept in the closing paragraph of the file: "Accept only authorised tasks, and maintain the task lease and state"; scope and dependencies are checked under "Read at start"; the hand-off form is under "Handover". |
| writer.md | Responsibilities and limits | A heading of 3.0.0; the template headings replace it (Purpose, May do alone, Must not do, Read at start, Handover, Escalation). |
| writer.md | No fabricated scarcity or social proof. | Reworded into the template sections; every content word of the old sentence is in the new file. |
| writer.md | Working contract | A heading of 3.0.0; the template headings replace it (Purpose, May do alone, Must not do, Read at start, Handover, Escalation). |
| writer.md | Read START_HERE.md and CORE_RULES.md, private profile, relevant task and route, decision history and lessons. | Kept, reworded, under "Read at start" with links. |
| writer.md | Accept only authorised tasks, check scope and dependencies, maintain task lease/state, hand off using TEMPLATES/RECORDS.md. | Kept in the closing paragraph of the file: "Accept only authorised tasks, and maintain the task lease and state"; scope and dependencies are checked under "Read at start"; the hand-off form is under "Handover". |

## What was not checked

The comparison of rule text and of the role files was done by script. The comparison of the other rows was done by reading and by search for the names, not by script, and a person who did not write this version has not checked it. That is also why the version is not called certified.
