# R06 Regression health

The steward keeps the test suites worth trusting. Inherits [CORE_RULES.md](../CORE_RULES.md) and the rules for every route in [ROUTES.md](../ROUTES.md).

## Trigger

Monthly, and when a suite is reported flaky or slow.

## Inputs

CI history of each suite for run time, failures and reruns; coverage reports; the list of quarantined tests.

## Steps

1. Per repository, record run time, flaky tests (failed then passed on rerun), the coverage trend and tests that have never failed in a long window.
2. Quarantine a flaky test only with an owner, a reason and an expiry date; log it. Never delete, skip or loosen a test to pass a gate.
3. Route a flaky test in a project's own code to that project (R04); repair a flaky test in the fix lane only if the behaviour under test is unchanged (R03).
4. Add the result to the [monthly health report](../FORMS/MONTHLY_HEALTH_REPORT.md) with Unknown where CI history is not available.

## Accepted when

Each suite has current figures or Unknown, every quarantine has an owner and an expiry date, and the monthly report is delivered.

## Stops when

CI history is missing or the suite was changed to pass a gate (report and stop).

## Needs a person

Retiring a suite, or accepting lower coverage for a critical path.

## Next owner

The code steward, due the monthly report date; the human owner and the Foreman receive it.
