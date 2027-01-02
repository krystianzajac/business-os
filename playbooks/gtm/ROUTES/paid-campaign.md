# Paid campaign and pacing

Accountable AI role: paid-media (see AGENTS/paid-media.md). Lead coordinates.

## Inputs
Hypothesis, audience, creative, tracking eligibility, budget authority, hard cap, capacity and stop rules.

## Route graph
Brief and feasibility -> specialist work -> self-check -> risk/compliance where relevant -> independent DA and verification as required -> approval or standing authority -> executor preflight -> commit -> read-back -> monitor -> close/learn. Internal-only tasks do not require external release.

## Specific execution
Plan costed test; verify creative, platform targeting and landing page; reserve budget and account exposure; set enforceable limits; check actor and destination; launch and read back; monitor exposure, guardrails and lagged reporting; pause if limits uncertain; reconcile spend and outcomes; no unapproved budget or audience expansion.

- **Money screens.** Without a recorded approval, an agent opens no create or edit screen in an ad account, or on any other screen that can spend: some save on their own. It reads reports only. With approval, create a new campaign paused and read it back against the approved settings. Switching it on needs a separate approval; under a start sheet, the verifier's recorded read-back is it. Run `money_screen` before each of these.
- **Landing page.** Before spending, run the [check before paid traffic](../../../recipes/offer-and-landing-page/SKILL.md#check-before-paid-traffic).
- **Search groups.** Give each one intent and one theme from the intent map (FORMS/SEO_AND_AI_SEARCH_BRIEF.md), with matching ad text and the brief's naming pattern. List excluded searches before launch; update them from real searches at each review.
- **Cost ceiling.** Highest cost per primary outcome, and the spend after which it is read: *owner decides*. Until then, hold the launch. Above it, pause and report.
- **Advertising brake.** Before any increase, and weekly, run `ad_brake` in OPERATIONS/ROUTE_ADDITIONS.md and follow "Advertising brake" in OPERATIONS/MEASUREMENT.md. Out-of-date margins or a missing cost freeze every increase. No paid launch without the owner's freeze limit.
- **Weekly check.** One result per campaign, fix, hold, investigate or test, from "Weekly check of paid accounts" in OPERATIONS/MEASUREMENT.md. Prove tracking first with `tracking`: an event that fired is not a result.
- **Variants.** Swap only approved variants, at the point set in the brief. When none is left, pause and ask; never write a new one. Under a start sheet, write new ones from its claims and have them verified.

Before this route acts, run the preflight check `paid` in [OPERATIONS/ROUTE_ADDITIONS.md](../OPERATIONS/ROUTE_ADDITIONS.md).

## Acceptance criteria
Campaign ID, verified settings, reconciled exposure and experiment readout; stop or scale decision.

Use CORE_RULES.md, OPERATIONS/AUTHORITY.md and OPERATIONS/WORK_ENGINE.md for gates, SECURITY/ for eligibility/claims/access and FORMS/RECORDS.md for records. Document actual checks, scope, approval and evidence; block if any mandatory requirement fails. Follow-up tasks have owners and deadlines.
