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

More of the people who hear of us buy, come back and recommend, starting with the step that loses the most money or trust.

## When to use, and not

After `ideal-customer-profile`, and again after a change to price, checkout or onboarding. One buyer and one situation per map.

## Inputs

From `ideal-customer-profile`: *Who*, *Problem in their words*, *Trigger*, *Ask and trust*, *First hear*. Plus buyers' answers, reviews, mentions, sales, support and analytics.

## Steps

1. [agent] **Check the owner's start sheet** for buyer contact and test purchases; ask only for what it doesn't cover.
2. [agent] **Find the real first touches.** Ask every recent buyer "Where did you first hear of us, and what did they say?" Then read referrals, reviews, mentions and search words. Analytics last: it sees the last click. A friend, post, event, marketplace, AI assistant or van can come first, and some buyers never see the site.
3. [agent] **Per touch:** who said what, how trusted, the next move (ask someone, read reviews, look up the owner, forget), the gap to a visit and what brings them back.
4. [agent] **Lay out the stages:** life before us (their day, what they live with and believe), first hearing, looking around, first contact, decision, purchase, use, repeat, recommendation.
5. [agent] **Write the inner talk,** first person: How do I feel? What am I asking? Do I have all the answers, and do they satisfy me? Who or what confirms I am right? What would I be embarrassed or afraid of? Mark each answer satisfying, weak or none, and where it is found. Weak or none is a leak, with or without a number.
6. [agent] **Validate each stage** with [Robert Cialdini's principles](https://www.influenceatwork.com/7-principles-of-persuasion/): reciprocity (a useful thing first), commitment and consistency (a small step before a big one), social proof (others like me), authority (real expertise), liking (people like and similar to me), scarcity (a real limit or end date), unity (one of us). Note which one is needed, the true proof we have, what is missing and how to get it. Never invented.
7. [agent] **Walk it three times,** on a phone: told by a friend, caught by a post or advert, searching. Start at that touch, read what others say about us, enquire, buy, time the replies. Then return, complain and cancel.
8. [agent] **Count the loss** between stages in gross profit.
9. [agent] **Choose three repairs** from money lost and the strongest unanswered doubt, each with owner and number; ask only beyond the start sheet.

## What you hand over

One page, and the [journey map form](../../playbooks/gtm/FORMS/CUSTOMER_JOURNEY_MAP.md) filled:

```
Stage | Where they are, who they hear it from | What they do | What they feel | What they ask | Answer | What validates it | Loss number | Leak
Repair | Owner | Number now | Target | Check on (date)
```

## The one number

The share lost at the biggest leak. Repair it the same week and look weekly. Decide once 100 buyers (B2B: 20) have reached the step: keep the change if the share falls without more complaints or refunds; otherwise undo it.

## Worked example

**B2B.** A managing agent hears of Oakhurst from a colleague. Feeling: "If the report is poor, it is my name on it." Asking "Will the board accept it?" gets a weak answer: a list of services. Principle: social proof. Repair: a sample report and a named agent, with leave.

**D2C.** A friend's post shows Marrow and Pine slippers. Feeling: "I hate sending things back." "Will they fit?" is weakly answered by a chart three taps away. Principle: liking and social proof. Repair: the friend's kind of words, real buyers on sizing, beside the button.

## Human touchpoints

The start sheet. Ask only for what it does not cover.

## Authority and limits

The recipe grants no authority. A person approves money beyond the agreed budget, prices, claims without proof and contacting people in a new way. One approval of a plan covers the work inside it. Only true proof: invented scarcity, reviews or familiarity breaks the core rules and the law. Test under your own name with the owner's leave, and cancel or refund test orders.

## Chain

Reads from: the profile, records, the live site and inbox. Writes to: the filled form and the repair list. Hands to: `offer-and-landing-page`, `search-ads-that-bring-buyers`, `email-from-sign-up-to-sale`, `content-that-gets-found` and the repair owners. Final reader: the owners of the repairs.

## Private configuration

Records, test accounts, walk notes and margins.

## Acceptance evidence

First touches come from buyers' own answers, three walks and the unhappy path are dated, every answer has a verdict and every repair an owner and a number.

## Evidence level

SPECIFIED. The repository's test checks that the parts are present and the two texts agree. Results are proven only by your own numbers.
