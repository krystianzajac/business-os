# R03 Fix-it-yourself lane

The steward makes safe changes that do not alter what the product does: dependency updates, safe security patches, broken or flaky tests. Inherits [CORE_RULES.md](../CORE_RULES.md) and the rules for every route in [ROUTES.md](../ROUTES.md).

## Trigger

A finding triaged as fix, and the fix lane enabled for that repository (it starts DISABLED).

## Inputs

The finding; the repository's tests and required checks; the changelog of any updated dependency; the owner's `steward_merge_scope`.

## Steps

1. Check the change is eligible: tests unchanged and passing, no public interface, configuration default or data format changed, and not a repository holding money logic, customer data or production access. If in doubt, route it (R04).
2. Make one pull request for one change, with the tests, and write a [fix log](../FORMS/FIX_LOG.md) entry naming the frozen commit.
3. The fix reviewer checks the exact commit independently ([independent-parallel-verification](../../../recipes/independent-parallel-verification/RECIPE.md)) and records PASS or FAIL. A repair means a new review.
4. A person, or the steward only if `steward_merge_scope` allows it ([merge-verified-candidate](../../../recipes/merge-verified-candidate/RECIPE.md)), merges after the required checks pass. Branch protection is never bypassed.
5. Read back the default branch and a clean rescan; update the finding and the fix log. Do not start a production deployment.

## Accepted when

A merged commit on the default branch with an unchanged test suite, a fix reviewer PASS on that commit, and a rescan showing the finding gone.

## Stops when

Any test would have to change, a review FAILS, required checks fail or are missing, the merge result is unknown, or a change in behaviour is seen later (the change is reverted and the route goes back to supervised).

## Needs a person

The merge right (*owner decides*), and anything touching production, money or customer data.

## Next owner

The fix reviewer, due the same working day; then whoever holds the merge right.
