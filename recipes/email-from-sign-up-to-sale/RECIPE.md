# Recipe: turn email sign-ups into buyers (v0.1.0-rc.1)

| Field | Value |
|---|---|
| ID, revision, status | `email-from-sign-up-to-sale`, v0.1.0-rc.1, candidate |
| Classification | missing |
| Classified by | missing |
| Checked by | missing |
| Record | missing |
| Status | draft-only |
| Owner, approver | An agent writes and runs it within the start sheet; the business owner gives the sheet |
| Capabilities | `workspace.read` for the list and sales records; the email tool within the approved plan; `workspace.write` for drafts and reports |
| Policy pins | [recipe contract](../recipe-contract/CONTRACT.md) v0.1.0-rc.1 |

**First step: if Status says draft-only and no owner's start sheet names this recipe, prepare and show, and stop before any effect.**

## Outcome

More of the people who sign up buy, without losing their trust or your place in the inbox.

## When to use, and not

For people who asked to hear from you, or whom the law lets you write to. Not for cold email: see [cold email](../cold-email-send-watch-and-resume/RECIPE.md). With the GTM playbook, its [newsletter and lifecycle route](../../playbooks/gtm/ROUTES/newsletter-lifecycle.md) and stronger controls apply.

## Inputs

From `ideal-customer-profile`: *Problem in their words*, *Trigger*, *Why us*, *Why not*. From `customer-journey-map`: *What they feel*, *What they ask*, *Answer*, *Leak*. Plus offer, form, list with its sources, sending tool and sales records.

## Steps

1. [agent] **Make the mail arrive.** Set up SPF, DKIM and DMARC for the sending domain and one-click unsubscribe. Send a test to the large mail services and read the checks. Keep complaints under 0.3% ([Google's sender rules](https://support.google.com/a/answer/81126), which ask most of senders of over 5,000 a day); hold marketing at 0.1%.
2. [agent] **Check the right to write** for each source of addresses, by country ([UK rules](https://ico.org.uk/for-organisations/direct-marketing-and-privacy-and-electronic-communications/guidance-on-direct-marketing-using-electronic-mail/)). A confirmation click is good proof of sign-up; the law may ask more.
3. [agent] **Write the promise** on the form: what arrives, how often, what happens to the address. It covers the welcome messages too. Ask for the address and what the follow-up needs, no more. Never send past the promise.
4. [agent] **Write the sequence,** starting where each person's questions stand, with [copywriting](../copywriting/RECIPE.md), one action each: at once, what was promised; day 2, help with *Problem in their words*; day 4, proof; day 7, the offer; day 10, the main *Why not* answered. Purchase or reply ends it.
5. [agent] **Add follow-ups** triggered by behaviour: left basket, quote or price page without a purchase. Two at most.
6. [agent] **Split by behaviour:** bought, showed intent, neither. Use a name or detail only from a checked field.
7. [agent] **Check the owner's start sheet (what may be done, whom to contact, money cap, end date).** Messages, offer, price, claims, frequency and triggers are covered by it; ask only beyond it.
8. [agent] **Send and test** one change, both versions at once. Judge on purchases or clicks, never opens: mail apps load images by themselves. Under 100 clicks a version, call the result a lean.
9. [agent] **Quiet readers:** no click, order, reply or visit in 90 days: ask once whether they want it, then stop marketing to them.

The agent does all of it.

## What you hand over

```
Promise: ...
No. | When or trigger | Who gets it | Subject | Message | One action | Ends when
Report: sign-ups | buyers within 30 days | gross profit | unsubscribes | complaints | bounces | one change
```

## The one number

Buyers per 100 sign-ups within 30 days of joining. B2B: qualified conversations per 100.

Look weekly. Decide at every 100 sign-ups; two such groups with no rise: change the offer or the promise, before subject lines. Stop marketing mail at 0.1% complaints, a jump in bounces or a broken unsubscribe, and repair first.

## Worked example

**D2C.** Little Furrow sells seed boxes. The form says: "Five short notes in your first ten days, then two a month on what to sow." Note 1 is this month's sowing list; day 7 offers the first box at the approved price; a left basket gets one note next day. Of 200 sign-ups, 6 buy: 3 per 100.

**B2B.** Tallis runs payroll for small firms. The form offers a month-end checklist. A named person writes; the offer is a 20 minute payroll review. A reply stops the sequence and goes to a person that day.

## Human touchpoints

The start sheet. Ask only for a new offer, price, claim, trigger or more frequent mail.

## Authority and limits

The recipe grants no authority. A person approves money beyond the agreed budget, prices, claims without proof and contacting people in a new way. One approval of a plan covers the work inside it. No message goes to an address with no right to write.

## Chain

Reads from: the profile, the journey map, the form, the list, sales records. Writes to: the drafts, the send tool within the plan, the report. Hands to: whoever answers replies. Final reader: the person who signed up.

## Private configuration

The list, sender settings, margins and the quiet-reader period.

## Acceptance evidence

Sender checks pass on a received test, each message has one action inside the promise, unsubscribe works, and buyers are counted from sales records.

## Evidence level

SPECIFIED. The repository's test checks that the parts are present and the two texts agree. Results are proven only by your own numbers.
