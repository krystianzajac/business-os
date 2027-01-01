# Recipe: run search ads that bring buyers (v0.1.0-rc.1)

| Field | Value |
|---|---|
| ID, revision, status | `search-ads-that-bring-buyers`, v0.1.0-rc.1, candidate |
| Classification | missing |
| Classified by | missing |
| Checked by | missing |
| Record | missing |
| Status | draft-only |
| Owner, approver | An agent plans and runs it; the business owner approves the plan and the budget |
| Capabilities | `workspace.read` for sales records and pages; ad account access within the approved plan; `workspace.write` for the plan and reports |
| Policy pins | [recipe contract](../recipe-contract/CONTRACT.md) v0.1.0-rc.1 |

**First step: if Status says draft-only, prepare and show, and stop before any effect.**

## Outcome

New paying customers from search, each costing less than the most you can afford to pay for one.

## When to use, and not

For things people already search for. With the GTM playbook, its [paid campaign route](../../playbooks/gtm/ROUTES/paid-campaign.md) and stronger controls apply.

## Inputs

From `ideal-customer-profile`: *Worth*, *Problem in their words*, *Trigger*, *Turn away*. From `customer-journey-map`: *Asks*, *Leak*. Plus the budget, offer page, ad account and sales records.

## Steps

1. [agent] **Set the ceiling.** Most you pay for one customer = gross profit per new customer times the share the owner gives up to win one. Most you pay per click = that ceiling times the share of clicks that become customers (start with 2 in 100 until measured).
2. [agent] **Collect words** from *Problem in their words*, *Trigger*, *Asks*, customer emails, call notes, reviews and the keyword planner. If a click costs more than your most, narrow the phrase. Sort by intent: ready to buy (product plus price, supplier, order, near me), comparing (best, against, alternative), learning. Test only the first two.
3. [agent] **Prove tracking.** Count one real action, a sale or a qualified enquiry, and test it end to end. Where sales close offline, feed closed sales back to the account.
4. [agent] **Build.** Search network only. One campaign per budget and area, one ad group per need, exact and phrase match. Add broad match only when sales are tracked. Exclude jobs, free, course, what *Turn away* names and what you do not sell, with each plural and variant: [excluded words do not match close variants](https://support.google.com/google-ads/answer/2453972).
5. [agent] **Write ads** with [copywriting](../copywriting/RECIPE.md): the searched words, the offer, one proof, the action. Switch automatically written ad text off.
6. [agent] **Match the page** to the ad: same words, same offer, one next step (`offer-and-landing-page`).
7. [agent] **Size the test** at three to five times the ceiling, over at most four weeks. Daily budget = test sum divided by the days; [a single day can cost twice that](https://support.google.com/google-ads/answer/10486637).
8. [person] **Approve the plan:** budget, claims, go.
9. [agent] **Launch and read back** every setting.
10. [agent] **Weekly:** read the real searches and exclude the wasted ones; pause any phrase that spent one ceiling with no customer; change one ad or page element; match enquiries to sales.

The agent does everything but step 8 alone.

## What you hand over

```
Ceiling per customer: £__   Per click: £__   Test: £__ from __ to __
Ad group (need) | Phrases | Excluded | Headlines | Page | £ a day
Weekly: spend | clicks | enquiries | customers | cost per customer | excluded this week | one change | next
```

## The one number

Cost per new customer = ad spend divided by new customers from the ads.

- At or under the ceiling: keep, and raise the budget by a fifth at a time inside the approved sum.
- Over it, with customers: fix the weakest step (searches, ad, page) and run one more round inside the approved sum.
- Three ceilings spent and no customer: stop.

Where a sale takes months, use cost per qualified enquiry: ceiling times the share of such enquiries that buy.

## Worked example

**B2B.** Brightwell services office coffee machines. A new contract earns £600 gross profit; the owner gives up a third, so the ceiling is £200. One qualified enquiry in four buys: £50 an enquiry. Test £800. Ad group "breakdown": "office coffee machine repair company". Excluded: job, jobs, domestic, manual.

**D2C.** Marrow and Pine sells wool slippers. A first order earns £24; the ceiling is £12. If 3 clicks in 100 buy, a click is worth at most £0.36. "Slippers" costs too much; "wool slippers with rubber sole" is the test.

## Human touchpoints

Step 8, and again only for more money, a new claim or price.

## Authority and limits

The recipe grants no authority. A person approves money beyond the agreed budget, prices, claims without proof and contacting people in a new way. One approval of a plan covers the work inside it. 

## Chain

Reads from: the profile, the journey map, sales records, pages, search reports. Writes to: the plan and a weekly report. Hands to: the owner. Final reader: the buyer who searched.

## Private configuration

Margins, budgets, ceilings, account access and the excluded word list.

## Acceptance evidence

Every ad group has a page and tracking was tested; weekly spend matches the account and customers match sales.

## Evidence level

SPECIFIED. The repository's test checks that the parts are present and the two texts agree. Results are proven only by your own numbers.
