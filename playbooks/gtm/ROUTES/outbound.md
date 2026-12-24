# Outbound sales, email and direct messages

Accountable AI role: sales (see AGENTS/sales.md). Lead coordinates.

## Inputs
Segment, jurisdiction/channel policy, eligible recipients, sender identity, offer, legal basis, suppression, volume and approval.

## Route graph
Brief and feasibility -> specialist work -> self-check -> risk/compliance where relevant -> independent DA and verification as required -> approval or standing authority -> executor preflight -> commit -> read-back -> monitor -> close/learn. Internal-only tasks do not require external release.

## Specific execution
Research and deduplicate eligible list; sample per segment; review claims and personalised facts; validate batch manifest and template rules; recheck current consent/eligibility, suppression, actor and frequency before each send; respect rate limits; log actual message ID; stop on bounce/complaint/anomaly thresholds; process replies and opt-outs; no cross-channel evasion.

Before this route acts, run the preflight checks `outbound_send`, `prospects` and `outbound_test` in [OPERATIONS/ROUTE_ADDITIONS.md](../OPERATIONS/ROUTE_ADDITIONS.md).

**Buying signals.** A weekly log of businesses showing a trigger from the ideal customer profile is in [SALES_METHODS.md](../OPERATIONS/SALES_METHODS.md), "Buying-signal log". It is input to this route, never a list to send to.

**Recipes that help here** (in the ZIP, in `RECIPES/` beside START_HERE.md): [verify-contact-and-pipeline-history](../../../recipes/verify-contact-and-pipeline-history/RECIPE.md) before you say that someone is new or was contacted; [cold-email-send-watch-and-resume](../../../recipes/cold-email-send-watch-and-resume/RECIPE.md) for cold business email. Its numbers are examples; the approved limits apply. Drafts only: prepare and show, and stop before any effect.

## Acceptance criteria
Verified send counts, CRM outcomes, suppression and handovers; campaign monitored through response window.

Use CORE_RULES.md, OPERATIONS/AUTHORITY.md and OPERATIONS/WORK_ENGINE.md for gates, SECURITY/ for eligibility/claims/access and FORMS/RECORDS.md for records. Document actual checks, scope, approval and evidence; block if any mandatory requirement fails. Follow-up tasks have owners and deadlines.
