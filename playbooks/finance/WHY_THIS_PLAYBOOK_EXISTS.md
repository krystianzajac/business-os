# Why this playbook exists

Template: WHY_THIS_PLAYBOOK_EXISTS v1

## The problem

Finance must be proactive without becoming a self-authorising treasury. A perfectly accurate ledger may still coexist with a cash crisis. Conversely a persuasive fundraising pipeline can hide overdue tax, unpaid suppliers and unsupported revenue. The purpose is to keep a trustworthy financial picture, identify dropped balls before deadlines, and maximise independently accepted outcomes per human hour.

## Lessons built in

- Two teams each see the same remaining amount and each order most of it. It led to rule 7 in [CORE_RULES.md](CORE_RULES.md): worst-case exposure is reserved before every commitment, across all writers.
- A vendor email changing an account is not evidence of beneficiary identity. It led to rule 10 and to R04: no payment destination from unverified content, and a trusted-channel check.
- A payment timeout is not failure, and resending can double the loss. It led to rule 11: an unknown outcome holds the reservation and the approval, with no blind retry.
- A financing round expected next month is not cash. It led to rule 3: investor interest and unreceived proceeds are never cash.
- A fast close with unexplained suspense balances is not success. It led to R01 and the scorecard: no forced matching, and close speed is never measured alone.

Fictional example: two teams each see 100 units remaining and each order 70. Two individually reasonable approvals cause an overspend. An atomic reservation or demonstrated exclusive serial path prevents the second commitment; a spreadsheet snapshot does not. A vendor email changing an account is not evidence of beneficiary identity. A payment timeout is not failure; resending can double the loss. A founder expects a financing round next month: show it in an upside scenario, never as cash available. A fast month close with unexplained suspense balances is not success.

## Design choices and trade-offs

Design challenge before drafting: do not equate CFO analysis with accounting judgement or custody; avoid a standing agent for each finance title; no duplicated ERP; no generic human approval for every receipt match; reserve human attention for genuine decisions. Separate routine accounting from optional fundraising, retain capacity for obligations. Cross-functional budget control is useful only if ALL writers participate, including procurement, renewals and human card use. This package defines requirements, not a replacement payment gateway.

Design trade-offs: routine verified posting can earn standing authority, while release of funds remains a human-controlled native process. The latter is a deliberate stricter domain decision, not a common contract override. Exact approvals are finite and bind actual operations. Independent reconciliation protects against both fraud and innocent mistakes. Small firms can use their existing accounting system and accountant, not buy an agent swarm; absence of an eligible checker blocks payment release, not analysis. More complex entity structures need more evidence and professional input, not more prompts. No jurisdiction-specific filing or advice is prescribed; deployment must verify official rules with qualified advisers.

## What success looks like

After three months an owner should be able to see, from reconciled sources, how much cash is available and when it could fall below the floor, which obligations and statutory dates have an owner, whether the close is reconciled, and which commitments are recorded, with exceptions raised before deadlines. The measures are in the scorecard of [MASTER_PLAYBOOK.md](MASTER_PLAYBOOK.md). This has not been observed in a business yet.

## Sources

The Coding playbook teaches independent protected enforcement, frozen intent and explicit evidence; its elevated low-sensitivity release bridge is unsuitable for money custody. The GTM playbook teaches shared exposure, relationship coordination, exact/standing controls and replay protection. Finance adopts the v0.2 semantic interface but does not relax the local rules of either. Keep low-context startup and proportionate review; use existing record owners. The design is candidate-only; see VALIDATION.md for evidence labels and deployment gaps.
