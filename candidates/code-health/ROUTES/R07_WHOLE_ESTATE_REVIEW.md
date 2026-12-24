# R07 Whole-estate review (optional)

A periodic deep review of every repository. Off by default. Inherits [CORE_RULES.md](../CORE_RULES.md) and the rules for every route in [ROUTES.md](../ROUTES.md).

## Trigger

The cadence the owner set (our starting point, not measured: each quarter), or the owner's request.

## Inputs

The inventory, the findings register, the debt register, each repository.

## Steps

1. The estate reviewer reads each repository and fills an [estate review record](../FORMS/ESTATE_REVIEW_RECORD.md) with findings, evidence and severity.
2. Every record is labelled unchallenged. The devil's advocate challenges it on a different model from the estate reviewer's ([independent-parallel-verification](../../../recipes/independent-parallel-verification/RECIPE.md)) and records what held, what failed and what was unclear. A helper that cannot call a different model returns the record, unchallenged, to the steward and stops.
3. Only findings that survive the challenge go to triage (R02); unclear ones go back to the reviewer with a named question.
4. Summarise for the human owner and the Foreman: what was found, what was challenged away, and the debt items proposed for R08.

## Accepted when

Every repository has a record and a challenge; no finding was routed or fixed from an unchallenged record.

## Stops when

No second model is available (the review stays unchallenged and nothing is acted on, except that an exposed secret, an actively exploited vulnerability or a suspected compromise goes to the human owner at once, unchallenged), or a repository cannot be read.

## Needs a person

Switching the route on, its cadence, and anything it finds that touches production, money or customer data.

## Next owner

The code steward for triage of challenged findings; the human owner reads the summary.
