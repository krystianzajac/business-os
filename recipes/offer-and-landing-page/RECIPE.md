# Recipe: make one offer and the page that sells it (v0.1.0-rc.1)

| Field | Value |
|---|---|
| ID, revision, status | `offer-and-landing-page`, v0.1.0-rc.1, candidate |
| Classification | missing |
| Classified by | missing |
| Checked by | missing |
| Record | missing |
| Status | draft-only |
| Owner, approver | An agent drafts, publishes and tests within the start sheet; the business owner gives the sheet |
| Capabilities | `workspace.read` for facts, proof and analytics; `workspace.write` for drafts; publishing within the approved plan |
| Policy pins | [recipe contract](../recipe-contract/CONTRACT.md) v0.1.0-rc.1 |

**First step: if Status says draft-only and no owner's start sheet names this recipe, prepare and show, and stop before any effect.**

## Outcome

More of the visitors you already have buy or enquire.

## When to use, and not

Use it for one offer to one kind of buyer, before paying for traffic. A whole website is a different job. Check an offer you doubt with [buyer lens check](../buyer-lens-check/RECIPE.md); record wording in [positioning and messaging](../../playbooks/gtm/FORMS/POSITIONING_AND_MESSAGING.md).

## Inputs

From `ideal-customer-profile`: *Who*, *Problem in their words*, *Why us*, *Why not*. From `customer-journey-map`: *What they feel*, *What they ask*, *Answer*, *What validates it*, *Leak*. Plus price, proof and the page's numbers.

## Steps

1. [agent] **List what the buyer does instead,** doing nothing included, and what is better about yours for this buyer.
2. [agent] **Write the offer:** for whom, which problem, what they get, the price, what removes the risk in *Why not*, the next step.
3. [agent] **Choose one lead message** in the buyer's words and at most three reasons, each with proof. A claim without proof goes out of the page.
4. [agent] **Draft the page** with [copywriting](../copywriting/RECIPE.md), in this order: headline (what it is, for whom); why it matters; the button; the problem; how it works; proof beside each claim; price; the open questions answered; the same button. Open with what the friend, post or advert promised. Each section answers one question or feeling from the map, with its proof. A big, careful purchase gets the facts in full; a small one stays short.
5. [agent] **Cut choices.** One action. Several plans: mark the one to take. Show a limit or deadline only if it is real.
6. [agent] **Check** on a phone: fast, readable, shortest form that still sells, images described, button and payment work. Run [AI ready website](../ai-ready-website/RECIPE.md).
7. [agent] **Check the owner's start sheet (what may be done, whom to contact, money cap, end date)** for offer, price, guarantee and claims; ask only for what it doesn't cover. Show the page to three buyers: what is this, who is it for, what do you do next?
8. [agent] **Publish and test,** one change at a time, biggest first: what they get, headline, proof, form or checkout, button words. Under 100 sales a version, call the result a lean. With few visitors, test only big changes and compare whole weeks.

The agent does all of it.

## What you hand over

```
For:            Problem:            They get:            Price:
Risk removed:   Next step:          Lead message:
Reason | Proof | Where on the page
Page: headline / why / button / problem / how / proof / price / worries / button
Test log: date | change | visitors | buyers | gross profit a visitor | keep or undo
```

## The one number

Buyers (B2B: qualified enquiries) per 100 visitors. For a price change, use gross profit per visitor.

Keep a change that raises it without raising refunds, complaints or unfit enquiries; undo the rest. Three changes with no movement: stop testing the page and go back to the profile and journey map.

## Worked example

**B2B.** Oakhurst checks fire doors. Before: "Complete compliance solutions." After: "Fire door checks for managers of blocks of flats. Written report within five working days." Proof: a sample report and a customer named with their permission. One button: "Book a check".

**D2C.** Marrow and Pine. Before: twelve slippers in a grid. After, for one page: "Wool slippers that grip on wooden stairs", two colours, sizes, the price, free returns for 30 days, "Buy now". Each line is a fact the owner gave.

## Human touchpoints

The start sheet. Ask only for what it does not cover: a new price, offer, claim or way of contacting people.

## Authority and limits

The recipe grants no authority. A person approves money beyond the agreed budget, prices, claims without proof and contacting people in a new way. One approval of a plan covers the work inside it. No invented reviews, numbers, scarcity or deadlines.

## Chain

Reads from: the profile, the journey map, facts and proof, analytics. Writes to: the offer sheet, the page, the test log. Hands to: `search-ads-that-bring-buyers` and `content-that-gets-found`. Final reader: the buyer.

## Private configuration

Margins, prices under discussion, customer quotes and permissions.

## Acceptance evidence

Every claim on the page points to proof, one action is offered, the checks pass on a phone, and the log shows each change with its numbers.

## Evidence level

SPECIFIED. The repository's test checks that the parts are present and the two texts agree. Results are proven only by your own numbers.
