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

**First step: if Status says draft-only, do only what an owner-approved start sheet that names this recipe allows; otherwise prepare and show, and stop before any effect.**

## Outcome

More of the visitors you already have buy or enquire.

## When to use, and not

For one offer to one kind of buyer, before paying for traffic. Test a doubtful offer with [buyer lens check](../buyer-lens-check/RECIPE.md); record wording in [positioning and messaging](../../playbooks/gtm/FORMS/POSITIONING_AND_MESSAGING.md).

## Inputs

From `ideal-customer-profile`: *Who*, *Problem in their words*, *Why us*, *Why not*. From `customer-journey-map`: *What they feel*, *What they ask*, *Answer*, *What validates it*, *Leak*. Plus price, proof and page numbers.

## Steps

1. [agent] **Write the offer:** for whom, which problem, what beats their other options (doing nothing too), what they get, price, what removes the risk in *Why not*. Show answer, price and payment unasked, the same price and terms on every page; the next step works at night too.
2. [agent] **One lead message** in their words, at most three reasons, each with proof.
3. [agent] **Draft the page** with [copywriting](../copywriting/RECIPE.md): headline (what, for whom) keeping the promise that brought them; why; button; problem; how; proof; price; open questions; button. Each section answers one question. Careful purchases get full facts.
4. [agent] **One action.** Mark the plan to take. Let them make it theirs (choose, name, set up) before they pay. Show a true limit or end date beside the button, if there is one, and a count only when few are left. Run [AI ready website](../ai-ready-website/RECIPE.md).
5. [agent] **Check the owner's start sheet** for offer, price, guarantee, claims and contact; ask only beyond it. Ask three buyers: what is this, for whom, what next?
6. [agent] **Publish,** do the check below before paying for visitors, then **test** one change, biggest first: offer, headline, proof, form, button. Under 100 sales a version is a lean; with few visitors, compare whole weeks.
7. [agent] **Keep buyers coming.** Give every paying customer a personal link to share, recorded apart from where they first came from, which stays.


## Check before paid traffic

Before paid visitors arrive, run the [10 to 15 minute check](SKILL.md#check-before-paid-traffic) on the live page.

## Early proof

Swap in stronger proof as it arrives.

| Rung | Ask, and when | How to show it so it sells |
|---|---|---|
| Own use and demonstration | Film it today | Before and after, your daily use, years in the trade, test results, a sample, a strong guarantee, a count of work done |
| Friends and family | After first use | Their words beside the worry they answer: "one of our first ten customers" |
| First users | A week after delivery | Quote, first name, situation; a pilot customer's logo |
| Own score, 0 to 5 | Every user | "4.6 out of 5 from 14 early users, asked by us in January" |
| Public reviews | After a good result ([how](../ask-for-public-reviews/RECIPE.md)) | The rating and best line, beside the button |
| Named cases | After a measured result | Name, problem, number, their sentence |

Messages:

- First use: "How happy are you with it, 0 to 5? What nearly stopped you? May I quote you?"
- Public review: "Would you write a short review here? [link]"
- Case: "May we show your result, with your name and numbers?"

"What nearly stopped you?" is also your repair list.

## What you hand over

```
For: | Problem: | They get: | Price: | Risk removed: | Next step: | Lead message:
Reason | Proof | Section
Test log: date | change | visitors | buyers | profit a visitor | keep or undo
```

## The one number

Buyers (B2B: qualified enquiries) per 100 visitors; for price changes, gross profit per visitor. Money paid is what counts: show unpaid orders separately. Keep a change that raises it without more refunds, complaints or unfit enquiries. Three changes with no movement: stop and go back to the profile and map.

## Worked example

**B2B.** Oakhurst checks fire doors. "Complete compliance solutions" becomes "Fire door checks for managers of blocks of flats. Report within five working days", with a sample report and "Book a check".

**D2C.** Marrow and Pine: a grid of slippers becomes one page, "Wool slippers that grip on wooden stairs", price, free returns for 30 days, "Buy now".

**Check.** An Oakhurst advert promises "report within five working days", but the page never says it. That is fix one, with the new headline written out. The spending waits for it.

## Human touchpoints

The start sheet. Ask only for a new price, offer, claim or contact.

## Authority and limits

The recipe grants no authority. A person approves money beyond the agreed budget, prices, claims without proof and contacting people in a new way. One approval of a plan covers the work inside it. The business owner decides which proof to use and how to present it.

## Chain

Reads from: the profile, the journey map, facts and proof, analytics. Writes to: the offer sheet, the page, the test log. Hands to: `search-ads-that-bring-buyers` and `content-that-gets-found`. Final reader: the buyer.

## Private configuration

Margins, prices under discussion, customer quotes and permissions.

## Acceptance evidence

Each claim on the page points to whatever proof the owner has chosen (which proof that is, is the owner's decision), one action is offered, the check before paid traffic is done, as the skill sets out, and the log shows each change with its numbers.

## Evidence level

SPECIFIED. The repository's test checks that the parts are present and the two texts agree.
