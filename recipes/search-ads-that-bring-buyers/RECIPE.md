# Recipe: run search ads that bring buyers (v0.1.0-rc.1)

| Field | Value |
|---|---|
| ID, revision, status | `search-ads-that-bring-buyers`, v0.1.0-rc.1, candidate |
| Classification | missing |
| Classified by | missing |
| Checked by | missing |
| Record | missing |
| Status | draft-only |
| Owner, approver | An agent plans and runs it within the start sheet; the business owner gives the sheet |
| Capabilities | `workspace.read` for sales records and pages; ad account access within the approved plan; `workspace.write` for the plan and reports |
| Policy pins | [recipe contract](../recipe-contract/CONTRACT.md) v0.1.0-rc.1 |

**First step: if Status says draft-only, do only what an owner-approved start sheet that names this recipe allows; otherwise prepare and show, and stop before any effect.**

## Outcome

New paying customers from search, each costing less than the most you can afford to pay for one.

## When to use, and not

For things people already search for. With the GTM playbook, its [paid campaign route](../../playbooks/gtm/ROUTES/paid-campaign.md) and stronger controls apply.

## Inputs

From `ideal-customer-profile`: *Worth*, *Problem in their words*, *Trigger*, *Turn away*. From `customer-journey-map`: *What they ask*, *Leak*. Plus the budget, offer page, ad account and sales records.

## Steps

1. [agent] **Set the ceiling.** Most you pay for one customer = gross profit per new customer times the share the owner gives up to win one. Most you pay per click = that ceiling times the share of clicks that become customers (start with 2 in 100 until measured).
2. [agent] **Collect words** from *Problem in their words*, *Trigger*, *What they ask*, emails, call notes, reviews and the keyword planner. Narrow costly phrases. Sort by intent: ready to buy (product plus price, supplier, order, near me), comparing (best, against, alternative), learning. Test only the first two.
3. [agent] **Prove tracking.** Count one real action, a sale or a qualified enquiry, tested end to end. Feed offline sales back. No ad runs to an enquiry route not answered within the hour in working time.
4. [agent] **Build.** Search network only. One campaign per budget and area, one ad group per need, exact and phrase match. Add broad match only when sales are tracked. Exclude jobs, free, course, what *Turn away* names and what you do not sell, with each plural and variant: [excluded words do not match close variants](https://support.google.com/google-ads/answer/2453972).
5. [agent] **Write ads** with [copywriting](../copywriting/RECIPE.md): the searched words, the offer, one proof, the action. Switch automatically written ad text off.
6. [agent] **Match the page** to the ad: same words, same offer, one next step (`offer-and-landing-page`).
7. [agent] **Size the test** at three to five times the ceiling, over at most four weeks. Daily budget = sum / days; [a single day can cost twice that](https://support.google.com/google-ads/answer/10486637).
8. [agent] **Check the owner's start sheet (what may be done, whom to contact, money cap, end date).** Budget, claims and launch are covered by it; ask only if they aren't.
9. [agent] **Create it paused.** A verifier reads back and records every setting; then switch on.
10. [agent] **Weekly:** exclude wasted searches; pause any phrase that spent one ceiling with no customer; change one ad or page element; match enquiries to sales.


## What you hand over

```
Ceiling per customer: £__   Per click: £__   Test: £__ from __ to __
Ad group (need) | Phrases | Excluded | Headlines | Page | £ a day
Weekly: spend | clicks | enquiries | customers | cost per customer | excluded this week | one change | next
```

## The one number

Cost per new customer = ad spend divided by new customers from the ads.

- At or under the ceiling: raise the budget by a fifth, only with current margins and costs, under the owner's freeze limit.
- Over it: pause and report. With customers, fix the weakest step (searches, ad, page) and run one more round inside the approved sum.
- Three ceilings spent and no customer: stop.

Long sales: use cost per qualified enquiry, ceiling times the share that buy.

## Worked example

**B2B.** Brightwell services office coffee machines. A contract earns £600; a third is £200, the ceiling. One qualified enquiry in four buys: £50 an enquiry. Test £800. Ad group "breakdown": "office coffee machine repair company". Excluded: job, jobs, domestic, manual.

**D2C.** Marrow and Pine's ceiling is £12. At 3 buyers in 100 clicks, a click is worth £0.36, so test "wool slippers with rubber sole", not "slippers".

## Human touchpoints

The start sheet. Ask only for more money, a new claim or price.

## Authority and limits

The recipe grants no authority. A person approves money beyond the agreed budget, prices, claims without proof and contacting people in a new way. One approval of a plan covers the work inside it. The business owner decides which proof to use and how to present it.

## Chain

Reads from: the profile, the journey map, sales records, pages, search reports. Writes to: the plan and a weekly report. Hands to: the owner. Final reader: the buyer who searched.

## Private configuration

Margins, budgets, ceilings, account access and the excluded word list.

## Acceptance evidence

Each ad group has a page, tracking is tested, and spend and customers match the records.

## Evidence level

SPECIFIED. The repository's test checks that the parts are present and the two texts agree.
