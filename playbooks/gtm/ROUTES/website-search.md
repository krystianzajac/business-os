# Website, SEO, AI search and conversion

Accountable AI role: web-search (see AGENTS/web-search.md). Lead coordinates.

## Inputs
Page goal, target audience, approved copy/claim IDs, staging and rollback access.

## Route graph
Brief and feasibility -> specialist work -> self-check -> risk/compliance where relevant -> independent DA and verification as required -> approval or standing authority -> executor preflight -> commit -> read-back -> monitor -> close/learn. Internal-only tasks do not require external release.

## Specific execution
Use research and real product assets; prepare on staging; validate accessibility, mobile, performance, forms, checkout if relevant, links, canonical/redirects, structured data, consent and tracking. Review before release; preserve rollback; verify public page and event. No fake citations or manipulative search tactics.

Say no to every extra the publish screen offers, such as emailing subscribers or sharing elsewhere: each needs its own approval. Later, as a separate step, open the public address signed out and confirm that the right version is there. Run `published` before closing the task. After a change to a form or tag, run `tracking` too: an event that fired is not a result.

Before this route acts, run the preflight check `replace_copy` in [OPERATIONS/ROUTE_ADDITIONS.md](../OPERATIONS/ROUTE_ADDITIONS.md).

**Recipes that help here** (in the ZIP, in `recipes/` beside START_HERE.md): [edit-cms-draft-safely](../../../recipes/edit-cms-draft-safely/RECIPE.md) when an agent changes a draft page through the API. Drafts only: prepare and show, and stop before any effect.

## Acceptance criteria
Verified page/version, QA evidence, backup/rollback reference and conversion tracking.

Use CORE_RULES.md, OPERATIONS/AUTHORITY.md and OPERATIONS/WORK_ENGINE.md for gates, SECURITY/ for eligibility/claims/access and TEMPLATES/RECORDS.md for records. Document actual checks, scope, approval and evidence; block if any mandatory requirement fails. Follow-up tasks have owners and deadlines.
