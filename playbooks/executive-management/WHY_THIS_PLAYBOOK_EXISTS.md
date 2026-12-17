# Why this playbook exists

Template: WHY_THIS_PLAYBOOK_EXISTS v1

## The problem

Every functional playbook can be locally excellent while the business drifts. Teams optimise their own metrics, start more than they finish, and wait for someone to decide. Executive management is the thin layer that keeps one strategy, one portfolio and one decision queue honest, and gets the founder's attention onto the few decisions only a human should make.

It's deliberately not a super-agent. Strategic priority is not spend authority, quality release, legal advice or an employment decision. An Executive agent that could override those would be the single most valuable thing to compromise, so it can't.

Fictional example: GTM wants a discount campaign that lifts sign-ups, Ops wants fewer small orders, Finance wants margin. Each case is reasonable. Executive puts one trade-off against the company scorecard to the owner with options, cost and deadline, rather than letting the loudest metric win.

## Lessons built in

Rules for any business that runs agents:
- The WIP limit is part of the approved baseline. Starting more is a displacement decision, not a default.
- Count reviewer capacity in the portfolio like any scarce resource. Relieve it by pooling or scheduling, never by skipping mandatory review.
- Every verified output names its next owner and due date. Without them it is an exception.
- Reassign a role on demonstrated delivery against criteria fixed in advance, after an improvement period whose criteria don't move. Keep platform limits apart from poor execution: they need a fix or another runtime, not an improvement period. That is the default role assignment procedure (route E06).
- Assign a role to a runtime only if its verified wake mode fits the duty. Treat no useful progress past a threshold as an exception.

These led to rule 6 (the WIP limit and reviewer capacity), rule 7 (a named next owner and due date), rule 10 and route E06 (role assignment on fixed criteria and verified capability) in [CORE_RULES.md](CORE_RULES.md) and [ROUTES.md](ROUTES.md).

## Design choices and trade-offs

Design challenge before drafting: does this need a standing agent team? Usually not. In a small business it's a weekly loop run by one Lead agent with the founder, plus the existing DA. A standing executive staff is justified only where the portfolio is large enough that exceptions arrive daily.

Trade-offs: management by exception risks missing slow drift, so the weekly loop compares cumulative change against the last approved baseline (Boiling Frog Protocol), not last week. Agent role assignment inside the mandate is fast, but anything touching a human's employment goes to People and a human.

## What success looks like

After three months an owner should see one strategy, one portfolio view and one decision queue. The decisions reaching them should be few and decision-ready, with options, cost and a deadline. Work that is finished should have a named next owner and due date, and work in progress should stay within the limit. The measures are in the scorecard of [MASTER_PLAYBOOK.md](MASTER_PLAYBOOK.md). Nothing has yet been measured in a business.
