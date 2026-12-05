# Knowledge base article template

Executes the knowledge part of route R8 and implements the KB entry fields in MASTER_PLAYBOOK "Learning and knowledge". Articles are the factual source for the [macro library](SUPPORT_MACRO_LIBRARY.md) (R1) and record known errors and workarounds found in R2 investigations.

## Purpose

A knowledge base article gives customers and support staff one correct, current answer to a specific question for a specific product version. Because macros and agents quote it, an article is effectively customer-facing policy: if it is wrong or stale, every reply built on it is wrong. This template makes every article version-scoped, tested, reviewed, dated to expire and easy to withdraw, and separates the customer-facing text from the internal notes that support staff need but customers should not see.

## When to use (and when not)

Use it:

- when the same question or problem appears repeatedly (for example three or more cases in a month, or any question likely to recur);
- when a known defect has an approved workaround;
- when a release changes how something works, to update or withdraw affected articles;
- when a macro needs a factual source.

Do not use it:

- for one-off answers specific to one account;
- for safety-critical procedures without qualified sign-off;
- for marketing content, comparisons or roadmap promises;
- for internal policy (authority, limits, escalation); those live in the playbook and the private profile.

## Inputs and evidence

| Input | Source |
|---|---|
| Case cluster: count, product version, symptoms | Helpdesk, R8 analysis |
| Tested steps on the stated version | Test account or sandbox walk-through |
| Product behaviour and limitations | Product owner, release notes |
| Known error record and workaround | Engineering, R2 output |
| Accessibility guidance | House style |
| Existing articles on the topic (to supersede, not duplicate) | Knowledge base |
| Current specification, contract terms and approved technical decisions the article depends on | Product owner, contracts register, decision log |

## Template

### 1. Article metadata (internal)

| Field | Content |
|---|---|
| Article ID and title (a question or task in the customer's words) | |
| Type: how-to, troubleshooting, known issue, explanation | |
| Audience: customers, administrators only, internal only | |
| Product, plan and version scope | |
| Jurisdiction or entitlement scope, if relevant | |
| Source evidence (cases, test record, release note) | |
| Tested by, date, on version | |
| Author | |
| Reviewer (independent of author) and, where needed, qualified reviewer | |
| Status: draft, in review, published, expired, withdrawn | |
| Effective date and expiry date | |
| Supersedes and superseded by | |
| Linked macros and known error ID | |
| Withdrawal and rollback: what replaces it if pulled | |

### 2. Customer-facing article

**Title.** [Question or task, in the customer's words]

**Applies to.** [Plan, version, device; "If your screen looks different, [link]".]

**Before you start.** [What they need: role, permissions, information.]

**Steps.**
1. [One action per step, with the exact label they will see.]
2. [...]

**What you should see.** [How they know it worked.]

**If it doesn't work.** [Most common reasons and fixes, ranked. Then: "Still stuck? Contact us at [route]."]

**Known limitations.** [Honest limits, for example device or plan restrictions.]

**Related articles.** [Two or three at most.]

### 3. Internal notes (not shown to customers)

| Field | Content |
|---|---|
| Diagnostic hints for advisers | |
| When to escalate to R2 | |
| Linked known error and engineering reference | |
| Things never to suggest (unsafe or unsupported steps) | |

### 4. Review record

| Check | Result | By | Date |
|---|---|---|---|
| Steps reproduced on stated version | | | |
| Facts match product behaviour | | | |
| No promise of dates, features or outcomes | | | |
| Plain language and accessibility | | | |
| Qualified sign-off (if safety, security, legal or financial content) | | | |
| Publication approval (CX owner or named knowledge owner) | | | |

Open decisions and next actions: each missing prerequisite, pending approval, unsettled source conflict and open question, with owner, what it unblocks and status (OPEN, PENDING approval, DONE).

## How an agent runs it

1. **Spot the need.** From weekly R8 clustering, propose articles where cases repeat, with counts and versions.
2. **If prerequisites are missing.** If any of these is missing (a test account on the stated version, case counts for the need, a named knowledge owner, an independent reviewer, a qualified reviewer for safety, security, legal or financial content, the approved publishing route), do not wait silently: draft with labelled assumptions in their place (a step not yet walked through is marked "untested"), and list each missing prerequisite under "Open decisions and next actions" with the action, an owner and what it unblocks. If no independent reviewer is available, record your own challenge notes and list independent review as a next action with an owner; self-review never closes an adoption gate. An assumption never stands in for an approval: a missing approval blocks publication, not drafting. A conflict between sources is the exception that stays a hold: record it and ask the owners to settle it (next step).
3. **Check what exists.** Search the KB; update or supersede rather than add a duplicate. If sources disagree (article, specification, contract, release note), hold the draft and ask their owners to settle it; do not pick one.
4. **Draft.** Fill sections 1 to 3. Write steps from a walk-through on the stated version in a test account, not from memory or older articles.
5. **Review.** An independent reviewer reproduces the steps and completes section 4. Safety, security, legal or financial content needs the qualified reviewer.
6. **Publish.** Through the approved publishing route only, with effective and expiry dates; link macros.
7. **Watch.** Track views, "did this help" answers and cases citing the article in the next 30 days. A rise in contacts after publication is a signal the article is wrong or unclear.
8. **Expire and withdraw.** Before expiry, re-test or withdraw. On a release, incident or material change to a specification or contract affecting the article, mark it under review and block linked macros until re-tested. Change the article first, then linked macros, FAQs and training material, and retire superseded copies. Tell case owners who used it.

**What the agent may do alone.** Analyse clusters, draft and update drafts, run walk-throughs in a test account, prepare the review record, and track readership and outcomes.

**What the agent may not do alone.** Publish or withdraw a customer-facing article (unless R8 standing authority covers that article type and the review record is complete); review its own draft; include roadmap, dates or outcomes; publish safety, security, legal or financial guidance without the qualified reviewer; copy customer data or raw logs into an article; keep an expired article live. The CX owner, or the knowledge owner they name, approves publication.

## Quality checklist

A first draft must pass every draft quality item. Adoption gates stay open until the output is adopted, and nothing is used or published while any gate is open. A field marked Unknown, with how and from whom the answer will be obtained, passes draft quality; an invented value never does.

### Draft quality (a first draft must pass these)

- [ ] Title is a question or task in the customer's words.
- [ ] Version, plan and device scope stated, in the metadata and in "Applies to".
- [ ] Steps written from the author's own walk-through on the stated version in a test account, or marked untested.
- [ ] "What you should see" and "if it doesn't work" sections present.
- [ ] Known limitations stated honestly.
- [ ] No promises of dates, features or outcomes; no unsafe steps.
- [ ] Source evidence cited with counts, denominators and dates.
- [ ] Proposed effective date, expiry date and supersession recorded.
- [ ] Linked macros listed, to be blocked when the article changes.
- [ ] Any conflict between sources is recorded and sent to its owners, with the draft held on that point.
- [ ] No personal data, account details or raw logs.
- [ ] Missing prerequisites, pending approvals and open questions are listed under "Open decisions and next actions", each with an owner.

### Adoption gates (before the output is used or published)

- [ ] Steps reproduced on the stated version by someone other than the author, and the section 4 review record completed.
- [ ] Qualified sign-off where required.
- [ ] Conflicting sources were settled by their owners, with the decision recorded; dependent macros, FAQs and training were updated after the article and superseded copies retired.
- [ ] Publication approved by the CX owner or the knowledge owner they name, through the approved publishing route.

## Worked example

*Fictional example. Fernhill Software Ltd and every figure below are invented for illustration.*

**Metadata.** KB-044 "How do I get my engineers onto the Fernhill app?" Type: how-to. Audience: account administrators. Scope: Core and Plus, release 4.9 and later, iOS and Android. Evidence: 9% of contacts (187 of 2,078, helpdesk tags, 1 September to 31 October 2026) tagged "engineers not seeing jobs"; GTM customer journey map onboarding friction "engineers not invited in week 1" (product analytics); walk-through on 4.9.1 in a test account by the pooled specialist on 2 November. Author: pooled CX specialist. Reviewer: support adviser (independent of the author), steps reproduced on an Android test phone and an iPhone, 4 November; review record complete (facts match 4.9.1 behaviour, no promises, plain language checked). Publication approved by the CX lead as knowledge owner named by the CX owner (KB-APR-2026-044). Status: published 5 November 2026, expires 5 May 2027 or at the next release changing user invitations. Supersedes KB-019 (pre-4.9 invitation screen), retired 5 November. Linked macros: M-04b (re-approved 6 November against KB-044); known error: none. Withdrawal and rollback: if pulled, advisers use M-04b with a walk-through call. No safety or legal content, so no qualified sign-off needed.

**Customer-facing article (extract).**

*Applies to:* Core and Plus, Fernhill 4.9 or later, on iPhone and Android. If your screen looks different, check you have the latest version.

*Before you start:* you need to be an account administrator, and each engineer needs a mobile number or email address.

*Steps:* 1. Open Settings, then Users. 2. Tap Invite engineer. 3. Enter the engineer's name and mobile number or email. 4. Choose which jobs they can see: their own jobs, or all jobs. 5. Tap Send invite. The engineer gets a text or email with a link to download the app and sign in.

*What you should see:* the engineer appears in Users with the status "Invited", changing to "Active" once they sign in.

*If it doesn't work:* the invite text didn't arrive (check the number; landlines can't receive texts; try email); the engineer can sign in but sees no jobs (check step 4, and that jobs are assigned to them); the app won't install (older phones need at least the free storage shown in KB-061).

*Known limitations:* offline mode needs enough free storage on the phone; see KB-061. Location is shown to the office only during the working hours you set; see KB-052.

**Internal notes.** If an engineer is "Active" but sees no jobs after assignment, collect device, app version and time, and escalate to R2; do not suggest reinstalling more than once. Never suggest sharing one login between engineers (breaks the audit trail and the per-user terms).

**Outcome check.** In the four weeks after publication, "engineers not seeing jobs" contacts fell from 58 (four weeks before) to 41 (helpdesk tags), with stable new-customer volumes; not yet enough to attribute the fall to the article alone. Day-7 multi-engineer activation is tracked by the onboarding plan.

**Honest gap.** The article was tested on two phones only; the minimum storage figure in KB-061 came from Engineering and has not been tested on the oldest supported Android version.

**Open decisions and next actions.**

| # | Action | Owner | What it unblocks | Status |
|---|---|---|---|---|
| 1 | Test the KB-061 storage figure on the oldest supported Android version | Head of product | Storage advice in "If it doesn't work" | OPEN |
| 2 | Re-test KB-044 at the next release that changes invitations, or before 5 May 2027 | Pooled CX specialist; independent reviewer | Keeping the article live | OPEN |

## Common mistakes

- **Writing from memory.** Steps written from last year's screens cause the next contact.
- **No version.** An article without a version scope will be wrong after the next release and nobody will know.
- **No expiry.** Stale articles look as trustworthy as fresh ones.
- **Duplicates.** Two articles with different answers; update and supersede instead.
- **Promises in help content.** "Coming soon" is a roadmap commitment.
- **Internal notes on the public page.** Diagnostic hints and escalation rules belong in the internal section.
