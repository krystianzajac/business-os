# Recipe: map the customer journey and repair the biggest leaks (v0.1.0-rc.1)

| Field | Value |
|---|---|
| ID, revision, status | `customer-journey-map`, v0.1.0-rc.1, candidate |
| Classification | missing |
| Classified by | missing |
| Checked by | missing |
| Record | missing |
| Status | draft-only |
| Owner, approver | An agent walks, writes and repairs within the start sheet; the business owner gives the sheet |
| Capabilities | `workspace.read` for analytics, support and sales records; the public site and a test account; test purchases within the approved sum; `workspace.write` for the map |
| Policy pins | [recipe contract](../recipe-contract/CONTRACT.md) v0.1.0-rc.1 |

**First step: if Status says draft-only and no owner's start sheet names this recipe, prepare and show, and stop before any effect.**

## Outcome

More buyers get from first need to payment and come back, starting with the step that loses the most money.

## When to use, and not

After `ideal-customer-profile`, and after any change to price, checkout or onboarding. One buyer and one situation per map. It fills the [journey map form](../../playbooks/gtm/FORMS/CUSTOMER_JOURNEY_MAP.md).

## Inputs

From `ideal-customer-profile`: *Who*, *Problem in their words*, *Trigger*, *Where to reach them*, *Why not*. Plus analytics, support messages, sales records and the live site.

## Steps

1. [agent] **Lay out seven stages:** trigger, first contact, decision, purchase, use, repeat, recommendation. Use the form's finer stages inside them.
2. [agent] **Check the owner's start sheet (what may be done, whom to contact, money cap, end date).** Test purchase, enquiry and customer contact are covered by it; ask only if they aren't.
3. [agent] **Walk it as the buyer** on a phone: search the problem, land, compare, enquire, buy, read every message, wait for the reply. Time each answer.
4. [agent] **Walk the unhappy path:** a wrong item, a return, a cancellation, a complaint, finding a person. Count the steps.
5. [agent] **Fill each stage** from records and the walk: evidence or guess. Keep only detail someone can act on.
6. [agent] **Check the promise holds:** the ad, page, message, product and reply say the same thing.
7. [agent] **Count the loss** from each stage to the next, and price it in gross profit. Note what works well and must be kept.
8. [agent] **Show the map to a few customers,** where approved, and record what they change.
9. [agent] **Choose three repairs** that should earn most for the effort, each with owner and number. Make those the start sheet covers; ask for the rest.

The agent does all of it; the owner sees changes in the weekly scoreboard.

## What you hand over

The filled form, and:

```
Stage | Does | Asks | Feels and doubts | Where | We show or say | Who answers, how fast | Loss number | Leak
Repair | Owner | Number now | Target | Gross profit at stake | Check on (date)
```

## The one number

The share lost at the biggest leak.

Repair that leak the same week and look at the number weekly. Decide once 100 buyers (B2B: 20) have reached the step: keep the change if the share lost falls without more refunds or complaints; otherwise undo it and take the next. Where nothing is counted yet, the first repair is counting.

## Worked example

**B2B.** Oakhurst's walk: the quote form asks twelve questions and the reply takes two days. Asks at decision: "What will the report look like?" Nothing shows one. Repairs: sample report on the page; form cut to four fields; same-day reply, owned by the office.

**D2C.** Marrow and Pine: checkout works, but the size guide is three taps away and a return needs an email. Of 100 buyers, 14 send sizes back. Repairs: size guide beside the button; printed return label; a second-pair note after 60 days.

## Human touchpoints

The start sheet. Ask only for what it does not cover.

## Authority and limits

The recipe grants no authority. A person approves money beyond the agreed budget, prices, claims without proof and contacting people in a new way. One approval of a plan covers the work inside it. Test under your own name with the owner's leave, and cancel or refund test orders.

## Chain

Reads from: the profile, records, the live site and inbox. Writes to: the filled form and the repair list. Hands to: `offer-and-landing-page`, `search-ads-that-bring-buyers`, `email-from-sign-up-to-sale`, `content-that-gets-found` and the repair owners. Final reader: the owners of the repairs.

## Private configuration

Records, test accounts, walk notes and margins.

## Acceptance evidence

The walk is dated and covers the unhappy path, every cell is evidence or guess, and each of three repairs has an owner and a number.

## Evidence level

SPECIFIED. The repository's test checks that the parts are present and the two texts agree. Results are proven only by your own numbers.
