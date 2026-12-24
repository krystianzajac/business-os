# R08 Technical debt register

The steward keeps a short list of debt worth planning, each with an owner, a cost and a date. Inherits [CORE_RULES.md](../CORE_RULES.md) and the rules for every route in [ROUTES.md](../ROUTES.md).

## Trigger

Weekly, before the planning session; and when a review or finding proposes a debt item.

## Inputs

The [debt register](../FORMS/DEBT_REGISTER.md); findings accepted until a date; review proposals; the estimates from the owning project.

## Steps

1. Add or update items; an item needs an owner, the cost of leaving it and a proposed date, or it is a question for the owner, not a plan.
2. Prepare a one-page summary for the weekly planning session: items due, new items, items whose date moved and why.
3. After the session, record each decision. When maintenance competes with a feature, send the choice to the Foreman with the cost of leaving the debt.
4. Close an item only on a read-back, and remove an item the owner decides to live with by recording it as an accepted risk (R02).

## Accepted when

Every item has an owner, a cost and a date; every planning decision is recorded.

## Stops when

The planning session does not happen (report the missed run, keep the register).

## Needs a person

Accepting that an item is never done.

## Next owner

The code steward, due before each planning session; the Foreman decides conflicts.
