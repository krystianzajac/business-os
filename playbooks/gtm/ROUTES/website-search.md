# Website, SEO, AI search and conversion

Accountable AI role: web-search (see AGENTS/web-search.md). Lead coordinates.

## Inputs
Page goal, target audience, approved copy/claim IDs, staging and rollback access.

## Route graph
Brief and feasibility -> specialist work -> self-check -> risk/compliance where relevant -> independent DA and verification as required -> approval or standing authority -> executor preflight -> commit -> read-back -> monitor -> close/learn. Internal-only tasks do not require external release.

## Specific execution
Use research and real product assets; prepare on staging; validate accessibility, mobile, performance, forms, checkout if relevant, links, canonical/redirects, structured data, consent and tracking. For how the site looks to search crawlers and to AI agents that browse, use the recipe below and the [SEO and AI search brief](../FORMS/SEO_AND_AI_SEARCH_BRIEF.md). Review before release; preserve rollback; verify public page and event. No fake citations or manipulative search tactics.

Say no to every extra the publish screen offers, such as emailing subscribers or sharing elsewhere: each needs its own approval. Later, as a separate step, open the public address signed out and confirm that the right version is there. Run `published` before closing the task. After a change to a form or tag, run `tracking` too: an event that fired is not a result.

Before this route acts, run the preflight check `replace_copy` in [OPERATIONS/ROUTE_ADDITIONS.md](../OPERATIONS/ROUTE_ADDITIONS.md).

**Booking page.** A page where people book a visit, a call or a quote has this extra check before it goes live or changes. The web-search role prepares it and a person approves going live.
1. The form asks only for what the next step needs, such as a name, a way to reply and the address where the work is done. Marketing is a separate, unticked choice, never needed to book ([DATA_AND_CHANNELS.md](../SECURITY/DATA_AND_CHANNELS.md)).
2. The confirmation says what was booked, the time with its time zone, the place or video link, how to change or cancel, and who has been told. A reminder is sent only if the confirmation says so.
3. On staging, with test recipients only, make a test booking in each time zone the page serves, and at least two. Read each back: the confirmation, the calendar entry and the notice to the owner, each showing the right time and place or link. A promised reminder must arrive, and where none is promised none may be sent ([book-a-meeting](../../../recipes/book-a-meeting/RECIPE.md) covers the invite itself). Remove the test bookings and keep them out of the results. Never report the page as working without this read-back (core rule 13).
4. One wrong time, link or notice keeps the page off.

**Recipes that help here** (in the ZIP, in `RECIPES/` beside START_HERE.md): [edit-cms-draft-safely](../../../recipes/edit-cms-draft-safely/RECIPE.md) when an agent changes a draft page through the API. Drafts only: prepare and show, and stop before any effect. [ai-ready-website](../../../recipes/ai-ready-website/RECIPE.md) for a dated report on one site, a change list and the owner's crawler decision. Read-only on the live site; every change and every crawler setting needs the owner's approval first.

## Acceptance criteria
Verified page/version, QA evidence, backup/rollback reference and conversion tracking.

Use CORE_RULES.md, OPERATIONS/AUTHORITY.md and OPERATIONS/WORK_ENGINE.md for gates, SECURITY/ for eligibility/claims/access and FORMS/RECORDS.md for records. Document actual checks, scope, approval and evidence; block if any mandatory requirement fails. Follow-up tasks have owners and deadlines.
