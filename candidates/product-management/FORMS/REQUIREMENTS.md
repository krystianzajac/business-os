# Requirements

Executes R5 in [ROUTES.md](../ROUTES.md). Use the [brief-and-scope recipe](../../../recipes/brief-and-scope/RECIPE.md) for the one-page brief. A form grants no authority.

## Purpose

To say what must be true before building starts, in terms a person can observe, so that the builder and the checker work from the same words.

## Template

| Field | Entry |
|---|---|
| Revision and date | [id] |
| Who uses it, and the starting state | [actors, conditions] |
| What they can observe afterwards | [observable result] |
| Cases: normal, refused, accessible, recovery | [one line each] |
| Not in scope | [non-goals] |
| Design: who draws, who signs off, user test planned | [names or roles, date] |
| Builder's feasibility and how it is verified | [answer, proof method] |
| Open points | [owner, date] |

## Worked example (invented: Pennywhistle Bakery)

Revision 1. A buyer with a past order sees a "Reorder" button on the order email. Pressing it shows the same basket and the next available delivery slot. Refused: if an item is no longer sold, the buyer is told which and offered the closest one. Accessible: the button works with a screen reader. Not in scope: subscriptions. Design: the owner draws, a friend who is a designer signs off on 20 March, five buyers test it on paper first. Feasibility: the shop's web builder can do it; the check is an order placed with the button and read back from the order list. Open: the closest-item rule, owner, 15 March.

## Quality checklist

- [ ] Every case says state, action and observable result
- [ ] Design and user test have time, a named person and a sign-off by someone who did not draw it
- [ ] The builder acknowledged the exact revision
- [ ] Open points have an owner and a date
