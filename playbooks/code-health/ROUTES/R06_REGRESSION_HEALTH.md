# R06 Regression health

The steward keeps the test suites worth trusting. Inherits [CORE_RULES.md](../CORE_RULES.md) and the rules for every route in [ROUTES.md](../ROUTES.md).

## Trigger

Monthly, and when a suite is reported flaky or slow.

## Inputs

CI history of each suite for run time, failures and reruns; coverage reports; the list of quarantined tests.

## Steps

1. Run the owner's suites one at a time, offline, noting free disk space first. Per repository, record run time (over 10 minutes is a note, not a finding), interpreter, flaky tests (failed then passed on rerun), the coverage trend and tests that have never failed in the window (our starting point, not measured: 90 days). Unknown is the expected first result where CI keeps no test-level history. The run-level proxy is a run that failed and then passed on rerun on the same commit.
2. The owning project quarantines a flaky test, with an owner, a reason and an expiry date; log it. Never delete, skip or loosen a test to pass a gate.
3. Route every edit to a test file or a test gate to the owning project (R04). Only a failure caused outside the test files, repairable without editing them, may go through the fix lane (R03).
4. Add the result to the [monthly health report](../FORMS/MONTHLY_HEALTH_REPORT.md) with Unknown where CI history is not available.

## Accepted when

Each suite has current figures or Unknown, every quarantine has an owner and an expiry date, and the monthly report is delivered.

## Stops when

CI history is missing or the suite was changed to pass a gate (report and stop).

## Needs a person

Retiring a suite, or accepting lower coverage for a critical path.

## Next owner

The code steward, due the monthly report date; the human owner and the Foreman receive it.
