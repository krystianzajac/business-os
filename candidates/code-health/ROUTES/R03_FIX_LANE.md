# R03 Fix-it-yourself lane

The steward makes safe changes that do not alter what the product does: dependency updates, safe security patches, broken or flaky tests. Inherits [CORE_RULES.md](../CORE_RULES.md) and the rules for every route in [ROUTES.md](../ROUTES.md).

## Trigger

A finding triaged as fix, and the fix lane enabled for that repository (it starts DISABLED). Eligible: a dependency update or a safe security patch that edits no test file and no test gate, and a failing or flaky test whose cause is outside the test files (a pinned or missing dependency, a build step, a cache) and can be repaired without editing them.

## Inputs

The finding; the repository's tests and required checks; the changelog of any updated dependency; the owner's `fix_lane_merge_scope` (who merges, and what).

## Steps

1. Check the change is eligible: no test file and no test gate edited, tests passing, no public interface, configuration default or data format changed, and not a repository holding money logic, customer data or production access. If in doubt, or if the change would edit a test file or a test gate, route it to the owning project (R04). A test gate is any workflow, branch-protection rule, script or configuration file (such as a scanner's) that decides whether a change may merge or release, including `.github/workflows/*`; an action pin bump there is a gate change.
2. Make one pull request for one change, with the tests, and write a [fix log](../FORMS/FIX_LOG.md) entry naming the frozen commit.
3. The fix reviewer checks the exact commit independently ([independent-parallel-verification](../../../recipes/independent-parallel-verification/RECIPE.md)) and records PASS or FAIL. A repair means a new review.
4. A different identity merges: a person, the owning project, or the separate merger identity named in `fix_lane_merge_scope` ([merge-verified-candidate](../../../recipes/merge-verified-candidate/RECIPE.md)), within that scope, on the frozen commit the reviewer passed and after the required checks pass. The steward never merges its own pull request. Branch protection is never bypassed.
5. Read back the default branch and a clean rescan; update the finding and the fix log. For a vulnerability that affects a deployed version, the finding stays open, as fixed on the default branch, until the project's release record shows a version that is no longer affected. Do not start a production deployment.

## Accepted when

A commit merged by a different identity, on the default branch, with no test file or gate edited, a fix reviewer PASS on that commit and a rescan showing the finding gone; for a vulnerability that affects a deployed version, also the deployed-version check.

## Stops when

Any test file or test gate would have to change, the merger would be the author, a review FAILS, required checks fail or are missing, the merge result is unknown, or a change in behaviour is seen later (the change is reverted and the route goes back to supervised).

## Needs a person

The merger and the merge scope (*owner decides*), and anything touching production, money or customer data.

## Next owner

The fix reviewer, due the same working day; then the fix-lane merger.
