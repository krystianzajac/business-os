# Support macro library with tone rules

Executes route R1 (intake, triage and ordinary support) and supplies the routine wording used in R6 (complaint acknowledgement) and R9 (resolution and follow-up). Facts in macros come from the [knowledge base](KNOWLEDGE_BASE_ARTICLE.md); urgency and update timing come from the [severity matrix](SEVERITY_AND_ESCALATION_MATRIX.md).

## Purpose

A macro library gives every adviser and agent the same approved, accurate and kind wording for the replies they send most often. It is the main way routine replies can become standing authority under R1: an agent may send an approved macro, unchanged except for its placeholders, when the case passes the send checks. Anything outside the library is drafted for a human. Tone rules make the library sound like one company, in the voice the brand book sets, and stop the common failures: blame, false promises, jargon and selling in service messages.

## When to use (and when not)

Use it:

- for acknowledgements, known how-to answers, known defect updates, information requests, follow-up and closure messages;
- as the wording source when R1 is promoted to standing authority for named macros;
- when training a new adviser or agent.

Do not use it:

- for a novel technical answer (R2 drafts it; a reviewer checks it; it may become a macro later);
- for complaint responses beyond the acknowledgement (use the letters in [COMPLAINT_AND_SERVICE_RECOVERY.md](COMPLAINT_AND_SERVICE_RECOVERY.md));
- for incident updates (use [INCIDENT_CUSTOMER_COMMUNICATIONS.md](INCIDENT_CUSTOMER_COMMUNICATIONS.md));
- for any message that offers money, credit, a discount, a date or a contractual change.

## Inputs and evidence

| Input | Source |
|---|---|
| Brand voice and words to avoid | GTM brand book |
| Approved, current KB articles | Knowledge base |
| Contact top reasons and volumes | Helpdesk tags, last 90 days |
| Identity and authority rules (who can ask for what) | Entitlement and identity policy |
| Contact policy: service versus marketing, frequency, holds | CX contact policy |
| Accessibility needs and language | Profile, case record |

## Template

### 1. Tone rules (fill once, approve, review yearly)

| Rule | Your wording |
|---|---|
| Who we sound like | |
| Plain language level and reading age | |
| Spelling and language (customer-facing follows the target market) | |
| How we greet and sign off | |
| How we apologise (empathy without admitting fault or liability) | |
| Words we never use | |
| How we describe what happens next (always a next step and when) | |
| How we say "we don't know yet" | |
| What a service message never contains (offers, upsell, review requests tied to outcomes) | |

Default rules if none are set: write as one helpful person, short sentences, one idea per paragraph; say what we did, what happens next and when; never blame the customer; say "sorry this happened" and avoid "we accept responsibility" unless a qualified owner agreed it; no dates, refunds or fixes unless confirmed; no promotion in a service message; offer a phone or non-digital route where the customer needs one.

### 2. Macro register

| ID | Name | Use when | Do not use when | Identity level needed | Placeholders | KB source and version | Owner | Approved (ref, date) | Review by | Standing send allowed |
|---|---|---|---|---|---|---|---|---|---|---|

"Identity level needed": none (public guidance), authenticated contact, or authenticated account administrator. A macro that changes an account always needs the administrator level and is sent only after the change is verified.

### 3. Core macro set (adapt wording to your tone rules)

**M-01 Acknowledgement.** Thanks for getting in touch about [short description]. I've logged this as [case ref]. [Next step in one sentence.] You'll hear from us by [next update time from matrix], sooner if we sort it.

**M-02 Unauthenticated contact.** Thanks for your message. To protect your account, I can only share general guidance until we confirm who you are. [Public guidance link.] If you're the account administrator, please reply from the email address on the account or [approved verification route].

**M-03 Need more information.** To work out what's happening, could you send [the one or two specific items]? Please don't send passwords or card details. Once we have them we'll [next step].

**M-04 Known how-to answer.** Here's how to [task]: [steps from KB, numbered]. This applies to [version or plan]. If it doesn't match what you see, reply and I'll take a closer look.

**M-05 Known defect, update.** We know about this and our product team is working on it under [reference]. In the meantime [approved workaround, or "there isn't a workaround yet"]. We'll update you by [time] or when it changes. We can't give a fix date yet.

**M-06 Account change done (administrator only).** I've [change] for [account]. You can check it in [location]. If you didn't ask for this, reply straight away.

**M-07 Resolution check.** I think this is now sorted: [what changed]. Could you check [specific thing] and let me know? If it's not right, just reply and the case stays open with me.

**M-08 No reply, first attempt.** I haven't heard back about [case ref], so I wanted to check in. [One-line status.] Reply any time and we'll pick it up.

**M-09 No reply, closing administratively.** We haven't heard back, so we'll stop chasing for now. [If unresolved: The issue may not be fixed; here is what we know.] You can reopen this by replying to this email within [period], and your history stays with us.

**M-10 Complaint acknowledgement.** Thank you for telling us. I'm sorry you've had this experience. I've recorded it as a complaint under [ref], and [named role] will look into it. You'll hear from us by [date from complaint policy]. [Complaint policy link and escalation route.]

**M-11 Linked to an incident.** This is part of a wider issue we're working on, [status page link]. I've linked your case so you'll get our updates. [Only approved incident wording.]

### 4. Send checks before a standing send

Recipient is the verified contact for this account; identity level met; macro matches the case reason; placeholders filled from authoritative records; KB source current for the customer's version; no open complaint hold on discretionary content; not a duplicate of a message already sent or in flight; frequency within the contact policy; accessibility needs met.

### 5. Approval and open decisions

Library version, approval reference (CX owner; contact policy owner for anything touching frequency or holds), date, next review. Open decisions and next actions: each missing prerequisite, pending approval and open question, with owner, what it unblocks and status (OPEN, PENDING approval, DONE).

## How an agent runs it

1. **Build the register.** Pull the top contact reasons for the last 90 days, map each to an approved KB article and draft one macro per reason in the tone rules.
2. **If prerequisites are missing.** If any of these is missing (a brand book or approved tone rules, approved and current KB articles, contact reasons and volumes, the identity and authority rules, the contact policy), do not wait silently: draft with labelled assumptions in their place (the default tone rules in section 1 stand in for missing tone rules; a macro with no current KB source is marked "KB source: Unknown" and cannot be approved), and list each missing prerequisite under "Open decisions and next actions" with the action, an owner and what it unblocks. If no independent reviewer is available, record your own challenge notes and list independent review as a next action with an owner; self-review never closes an adoption gate. An assumption never stands in for an approval: a missing approval blocks use, not drafting, and no unapproved macro goes to a customer.
3. **Review.** The DA checks for promises, blame, missing next steps and identity gaps; a human adviser tests each macro on three real (redacted) cases; the CX owner approves and records the reference.
4. **Use.** Select the macro, fill placeholders from records, run the section 4 checks, record the macro ID on the case.
5. **Learn.** Weekly, list cases where a macro was edited heavily or reopened within seven days; propose changes.
6. **Expire.** When a KB article changes or expires, block linked macros until re-reviewed.

**What the agent may do alone.** Draft macros; select and fill an approved macro; send it unchanged except for placeholders where R1 has been promoted to standing authority for that macro ID and the send checks pass; otherwise queue it for a human to send.

**What the agent may not do alone.** Edit approved wording in a send; invent a macro; send any message offering a remedy, date, discount or contract change; send M-06 before the account change is verified; send to an unverified recipient; add promotion or a review request to a service message; approve or change tone rules. The CX owner approves the library and each new or changed macro; the contact policy owner approves anything touching frequency or holds.

## Quality checklist

A first draft must pass every draft quality item. Adoption gates stay open until the output is adopted, and nothing is used or published while any gate is open. A field marked Unknown, with how and from whom the answer will be obtained, passes draft quality; an invented value never does.

### Draft quality (a first draft must pass these)

- [ ] Every macro has an ID, owner, review date and KB source, and an approval reference or "PENDING approval".
- [ ] Every macro states the identity level needed.
- [ ] Every macro names a next step and when.
- [ ] No macro promises a date, refund, fix or outcome.
- [ ] No macro contains promotion, referral asks or review requests.
- [ ] Apologies express empathy without admitting liability.
- [ ] Readability checked against the tone rules.
- [ ] Macros linked to expired KB articles are blocked.
- [ ] Missing prerequisites, pending approvals and open questions are listed under "Open decisions and next actions", each with an owner.

### Adoption gates (before the output is used or published)

- [ ] DA review recorded (promises, blame, missing next steps, identity gaps) and findings closed.
- [ ] A human adviser tested each macro on three real (redacted) cases and read each one aloud.
- [ ] CX owner approved the library and each new or changed macro, with the reference recorded; the contact policy owner approved anything touching frequency or holds.
- [ ] Standing-send macros are listed by ID in the R1 authority record.

## Worked example

*Fictional example. Fernhill Software Ltd and every figure below are invented for illustration.*

**Tone rules (from the GTM brand book, approved by the CX lead and CEO, TR-2026-01).** Sound like a helpful office manager who knows the trade: friendly, brisk, no jargon. UK English. First names, sign off with the adviser's first name and "Fernhill support". Never "unfortunately" twice; never "as per my last email"; never "user error". Always end with what happens next and when. Customers are often on a job site: lead with the one thing they need to do.

**Top reasons, September to November 2026 (helpdesk tags, share of all tagged cases, exported 25 November).** Invoice template set-up 14%; adding or removing users 11%; engineers not seeing jobs 9%; reminder texts failing 7%; billing questions 7%.

**Register extract.**

| ID | Name | Identity | KB source | Owner | Approved | Review by | Standing send |
|---|---|---|---|---|---|---|---|
| M-04a | Set up invoice template | Authenticated contact | KB-031 v4.9 | CX lead | MAC-2026-04, 3 Oct | 3 Apr 2027 | Yes, AUTH-R1-002 |
| M-04b | Invite your engineers | Authenticated contact | KB-044 v4.9 | CX lead | MAC-2026-05, 6 Nov (replaced the KB-019 version) | 6 May 2027 | Yes, AUTH-R1-002 |
| M-06a | Users removed | Account administrator | KB-012 v4.8 | CX lead | MAC-2026-06, 3 Oct | 3 Apr 2027 | No: human sends after billing shows the change |
| M-10 | Complaint acknowledgement | Authenticated contact | Complaint policy v2 | CX lead | MAC-2026-09, 10 Oct | 10 Apr 2027 | No |

**Why M-06a is human-only.** Case C-2291 (account FH-A-0297) began when a request to remove three users in August was answered "Done" by an adviser before the change was made in billing; the firm kept being charged. The lesson (LES-2026-07) produced two rules: M-06 is sent only after the billing record shows the change, and removal requests must come from the account administrator. The pooled specialist drafts M-06a with a link to the billing record; the adviser checks and sends.

**Weekly learning.** In the week to 22 November, M-04a was edited heavily in 9 of 41 uses because KB-031 did not cover VAT-exempt jobs. The specialist proposed a KB update and a new variant; both went through review before use.

**Open decisions and next actions.**

| # | Action | Owner | What it unblocks | Status |
|---|---|---|---|---|
| 1 | KB-031 update and M-04a variant for VAT-exempt jobs | Pooled specialist; CX lead approves | Fewer heavy edits of M-04a | PENDING approval |
| 2 | Fix the merge rule so reopened cases keep the macro tag | Helpdesk administrator | Reopen rate per macro | OPEN |

**Honest gap.** Reopen rate per macro is not yet measured because reopened cases lose the macro tag on merge; the helpdesk administrator is fixing the merge rule.

## Common mistakes

- **"Done" before it is done.** Confirm after the change is verified in the system of record, not when it is requested.
- **Macros that sell.** A service reply with an upgrade link breaks the contact policy and the customer's trust.
- **Copy-paste drift.** Advisers edit wording to fix a gap and the library never learns. Track edits.
- **Stale macros.** A how-to for last version's screen generates the next contact.
- **No identity level.** The friendliest macro can still leak account details to the wrong person.
- **Apology as admission.** "We accept full responsibility" is a legal position, not a tone choice.
