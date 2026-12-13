# GTM v1.4.0-rc.1 candidate: methods and gap list

GTM playbook v1.4.0-rc.1, from AI Business OS, created by Krystian Zajac. https://github.com/krystianzajac/business-os. Licence: CC BY-SA 4.0 (software and scripts: Apache-2.0).

**Candidate: not released, not certified.** Published for review only. These pages are not part of GTM v1.3 in [playbooks/gtm](../../playbooks/gtm/START_HERE.md), have no policy model or manifest of their own, carry no certification and grant no authority. See [KNOWN_LIMITS.md](../../KNOWN_LIMITS.md).

Use the released templates first: [playbooks/gtm/TEMPLATES](../../playbooks/gtm/TEMPLATES/README.md). These pages cover work that no template there covers yet.

| Page | What it holds |
|---|---|
| [SALES_METHODS.md](SALES_METHODS.md) | Quotes and discounts, enquiry to agreement, proposals, product questions, tenders, specifiers and distributors, events, loyalty |
| [MARKETING_METHODS.md](MARKETING_METHODS.md) | Press, reputation and crisis, communities, case studies, creators, brand accounts and rollout, print, concepts and reporting |
| [REVIEW_AND_APPROVALS.md](REVIEW_AND_APPROVALS.md) | Claims word for word, one approval per gate, reviews of the rendered result, and a script that checks the hand-off |
| [LIVE_TEAM.md](LIVE_TEAM.md) | What must not quietly lapse in a live team: waiting asks, standing duties, conflicts, live assets and the queue, with a script that checks the board |
| [ROUTE_ADDITIONS.md](ROUTE_ADDITIONS.md) | Small additions to the claims, social, outbound, paid, website and video routes, with a script that checks a plan before it starts |
| [GAPS-NEXT.md](GAPS-NEXT.md) | What GTM is still missing, where v1.4 should put it and how it would be checked |
| [Field test 1](../../docs/reviews/gtm-1.3.0-field-test-1.md) | What happened when fresh agents used GTM v1.3.0 for a campaign brief and an outbound sequence, and the fixes proposed |

`tests/test_gtm_next_methods.py` checks that each method has steps, a record and a check, and that the gap list and the methods agree. It does not prove that a method works. `tests/test_gtm_next_handoff.py`, `tests/test_gtm_next_board.py` and `tests/test_gtm_next_preflight.py` break one rule at a time and check that the script refuses it.
