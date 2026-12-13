# Executive management templates

These templates are the working artefacts that execute the routes in `../ROUTES.md`. They implement the package's authority, risk classes and records; they never grant authority. A filled template, an "approved" field or an agent's note is not approval: decisions take effect only through the authenticated owner answer and the protected authority record (`../CONTROL_AND_INTERFACES.md`). Filled copies belong in the business's own workspace, never inside the installed package.

## Task to template

Find the request, open that one template, and start. "Needs first" lists what the template expects; if any of it is missing, follow the template's "If prerequisites are missing" step (draft with labelled assumptions and list each gap as a next action with an owner) rather than producing the prerequisites unasked or waiting. Drafting never needs an approval; using, sending or publishing the output does.

| If the owner asks | Use | Needs first | Route |
|---|---|---|---|
| Who decides what here, and what is reserved to me or the board? | [Governance charter](GOVERNANCE_CHARTER.md) | Articles, policies, board minutes | E01 |
| Where are we going this year, and what will we not do? | [Strategy one-pager](STRATEGY_ONE_PAGER.md) | Charter; functions' evidence; Finance runway | E02 |
| What are our goals this quarter, and how will we score them? | [Quarterly OKRs](QUARTERLY_OKRS.md) | Approved strategy one-pager; functions' proposals | E02 |
| When do we meet, and what does each meeting decide? | [Operating rhythm](OPERATING_RHYTHM.md) | Charter; OKRs; WIP limit | E05 (E03) |
| I need to make a decision: set out the options | [Decision memo and decision log](DECISION_MEMO_AND_LOG.md) | Charter; baseline revision | E01, E05 (E03, E04) |
| What could hurt the business, and who owns each risk? | [Corporate risk register](CORPORATE_RISK_REGISTER.md) | Functions' risk registers; charter appetite | E08 |
| Prepare the monthly investor update or the board pack | [Board and investor update](BOARD_AND_INVESTOR_UPDATE.md) | OKRs; scorecard; risk register; Finance figures | E07 |
| How did the quarter go, and what should change? | [Quarterly business review pack](QUARTERLY_BUSINESS_REVIEW.md) | Scored OKRs; rhythm measures; risk register | E07, E10 |
| I will be away: who can decide what while I am gone? | [Owner-unavailability delegation card](OWNER_UNAVAILABILITY_CARD.md) | Charter | E09 |
| Should an agent (or a person) take on this role? | [Agent role assignment record](ROLE_ASSIGNMENT_RECORD.md) | Charter; capability register | E06 |

## How to use a template

Every template has the same sections: purpose, when to use it, inputs and evidence, the template, how an agent runs it (including what the agent may and may not do alone), quality checklist, worked example and common mistakes. Fill it from authoritative records, cite source, as-of and denominator for every figure, and mark statements as evidence or assumption. Each quality checklist has two parts. **Draft quality** is what a first draft must pass; a field marked Unknown, with how and from whom the answer will be obtained, passes it, and an invented value never does. **Adoption gates** (approvals, independent review, acknowledgements, external actions and checks that need data the business has not yet supplied) stay open until the output is adopted, and nothing is used, sent or published while a gate is open. A draft is finished when draft quality passes, not when every field has text. The worked example in each template shows a draft that passes its own checklist: copy its patterns, not its figures.

## Templates

| Template | Route | Output | Depends on |
|---|---|---|---|
| [Governance charter](GOVERNANCE_CHARTER.md) | E01 | One-page charter: mission, reserved decisions, delegated authority, deputies, escalation | Existing articles, policies and board minutes |
| [Strategy one-pager](STRATEGY_ONE_PAGER.md) | E02 | Approved direction and baseline revision | Charter; functions' evidence; Finance runway |
| [Quarterly OKRs](QUARTERLY_OKRS.md) | E02 | One reconciled OKR set with scoring guide and cascade | Strategy one-pager; functions' proposals |
| [Operating rhythm](OPERATING_RHYTHM.md) | E05 (E03) | Weekly, monthly and quarterly agendas and calendar | Charter; OKRs; WIP limit |
| [Decision memo and decision log](DECISION_MEMO_AND_LOG.md) | E01, E05 (E03, E04) | Decision-ready memo; register entry with next owner and due date, or final | Charter; baseline revision |
| [Corporate risk register](CORPORATE_RISK_REGISTER.md) | E08 | Corporate risk view by reference; acceptance records | Functions' risk registers; charter appetite |
| [Board and investor update](BOARD_AND_INVESTOR_UPDATE.md) | E07 | Verified monthly update and quarterly board pack | OKRs; scorecard; risk register; Finance |
| [Quarterly business review pack](QUARTERLY_BUSINESS_REVIEW.md) | E07, E10 | Quarter outcomes, AI effectiveness, retrospective, decisions requested | OKRs; rhythm measures; risk register |
| [Owner-unavailability delegation card](OWNER_UNAVAILABILITY_CARD.md) | E09 | Scoped, expiring deputy authority for a named period | Charter |
| [Agent role assignment record](ROLE_ASSIGNMENT_RECORD.md) | E06 | Criteria, evidence and human or in-mandate decision for one role | Charter; capability register |

Suggested order at installation: governance charter, decision log, operating rhythm, strategy one-pager, quarterly OKRs, risk register, then the reporting templates when the first cycle is due. The owner-unavailability card and role assignment record are used on their triggers.

## The worked example company (fictional)

All worked examples use **Fernhill**, the fictional UK trades scheduling software company from `../../../playbooks/gtm/TEMPLATES/README.md`: 14 staff, about 900 paying customers, founder-led, a small board and a group of seed investors. Roles are named by title only. Fernhill and every figure, record ID and date about it are invented for illustration.
