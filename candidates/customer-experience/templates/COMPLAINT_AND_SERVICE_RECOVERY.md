# Complaint and service recovery procedure with response letters

Executes route R6 (complaint and service recovery). Remedies are decided through the [refund, credit and replacement decision table](REMEDY_DECISION_TABLE.md); the first acknowledgement can use macro M-10 in the [macro library](SUPPORT_MACRO_LIBRARY.md). Disputed invoices link to the Finance credit control procedure, which holds chasing while the complaint is open.

## Purpose

A complaint is a customer telling the business, at some cost to themselves, that it got something wrong. Handled well, it fixes the customer's problem, keeps the relationship and finds a fault that would have hit others. This procedure makes sure every expression of dissatisfaction is recorded, acknowledged fairly, investigated by someone who did not cause it, answered in writing with a clear outcome and escalation route, and used to learn. It separates empathy from admission of liability and keeps any money or contract question with the people who own it.

## When to use (and when not)

Use it:

- whenever a customer expresses dissatisfaction with the product, the service, a charge, a person or the way a previous complaint was handled, whether or not they use the word "complaint";
- when a customer asks for escalation, a manager or a formal response;
- when an incident or defect has caused a customer loss or significant inconvenience.

Do not use it:

- for a simple request handled to the customer's satisfaction at first contact; record it as a case, with a "dissatisfaction resolved at first contact" tag if policy requires;
- to decide legal liability, regulatory reporting or a contractual dispute; those go to the qualified owner;
- to delay a legally required step because the customer is not entitled to routine support.

## Inputs and evidence

| Input | Source |
|---|---|
| Complaint policy: definition, acknowledgement and final response times, escalation, external routes | Approved complaint policy (and any sector rules that apply) |
| Original contact, date and channel | Helpdesk |
| Case history, related cases, incident links | Helpdesk, incident record |
| Billing, invoices, credits | Finance |
| Product and usage evidence | Product analytics within approved purpose, Engineering |
| Accessibility or vulnerability needs (minimised) | Case record |
| Remedy authority register | Remedy decision table |

## Template

### 1. Complaint record

| Field | Content |
|---|---|
| Complaint ID, linked case(s) and account | |
| Date first expressed (not date labelled) and channel | |
| What the customer says went wrong, in their words | |
| Outcome the customer wants | |
| Impact (money, time, their own customers, distress) | |
| Needs: accessibility, preferred channel, vulnerability flag (minimal) | |
| Deadlines: acknowledgement, final response, any legal or contract date | |
| Complaint handler (independent of the cause) | |
| Holds applied: discretionary contact, chasing, marketing (XFI-06), with relationship owner reference | |
| Status: open, response sent, accepted, not accepted, escalated, closed | |

### 2. Investigation

| Question | Finding | Evidence | Fact or assumption |
|---|---|---|---|
| What happened, in order? | | | |
| What should have happened under our terms and policy? | | | |
| Where did we fall short, if anywhere? | | | |
| Was the customer financially worse off, and by how much? | | | Finance confirms amounts |
| Is anyone else affected? | | | |
| Root cause and fix owner | | | |

### 3. Response letters

Placeholders in square brackets. Letters are sent by a human named in the complaint policy, unless the policy promotes CL1 to standing authority.

**CL1 Acknowledgement.**
Subject: Your complaint [ref]
Hello [first name], thank you for telling us about [one-line summary in their terms]. I'm sorry for the trouble this has caused. I've recorded it as a complaint and [handler role] will look into it. We'll give you a full response by [date from policy]. While we look into this, we've paused [any reminders or non-essential emails] on your account. If anything changes in the meantime, reply to this email or call [number]. [Complaint policy link.]

**CL2 Holding letter (if the final response will be late).**
Subject: Update on your complaint [ref]
Hello [first name], I want to keep you updated. We're still looking into [summary] because [honest reason]. We now expect to give you our full response by [new date]. [If the policy gives the customer a right to escalate at this point: You can also [external or internal escalation route].] I'm sorry for the extra wait.

**CL3 Final response: upheld.**
Subject: Our response to your complaint [ref]
Hello [first name], thank you for your patience. We've looked into [summary]. What we found: [plain facts]. We got this wrong: [what, without legal characterisation]. I'm sorry. To put it right we have [remedy actually confirmed, with amount and how it will appear, for example "a credit note for £X including VAT, which will show on your next invoice"]. We've also [fix to stop it happening again]. If you're not happy with this response, [escalation route and timescale].

**CL4 Final response: partly upheld.**
As CL3, with: "Some of what you raised we agree with: [items]. On [other item], we've checked [evidence] and [plain explanation]. I understand this may not be the answer you hoped for." Then the confirmed remedy for the upheld part and the escalation route.

**CL5 Final response: not upheld.**
Subject: Our response to your complaint [ref]
Hello [first name], thank you for raising this. We've looked carefully at [summary], including [evidence checked]. We found [plain facts], so we don't think we made an error on this occasion. I know that's disappointing, and I'm sorry for the frustration it has caused. [Any help still offered, for example a call to show how to avoid it.] If you'd like this looked at again, [escalation route and timescale].

**CL6 Closure note (internal).** Outcome accepted, not accepted (disagreement recorded), or no reply. Silence is not satisfaction: record "no reply" separately.

### 4. Recovery and learning

| Item | Content |
|---|---|
| Remedy decision reference (remedy table), approver, Finance confirmation | |
| Fix to prevent recurrence, owner, due | |
| Others affected and how they were contacted | |
| Lesson entry reference | |
| Holds released (who decided, when) | |
| Open decisions and next actions: each missing prerequisite, pending approval and open question, with owner, what it unblocks and status (OPEN, PENDING approval, DONE) | |

## How an agent runs it

1. **Recognise and record.** Tag dissatisfaction wherever it appears. Open the complaint record with the date first expressed. Tell the case owner and, if the complaint concerns CX or the Lead, the accountable CX owner directly.
2. **If prerequisites are missing.** If any of these is missing (an approved complaint policy with response times and escalation route, a named independent handler, a relationship owner for holds, Finance confirmation of amounts, the remedy authority register), do not wait silently: open the record and draft with labelled assumptions in their place (for example "assumed: 2 business days to acknowledge, pending complaint policy"), and list each missing prerequisite under "Open decisions and next actions" with the action, an owner and what it unblocks. If no independent reviewer is available, record your own challenge notes and list independent review as a next action with an owner; self-review never closes an adoption gate. An assumption never stands in for an approval: a missing approval blocks use, not drafting, and no letter or remedy goes to the customer on an assumption.
3. **Apply holds.** Ask the relationship owner to hold discretionary contact, chasing and marketing for the account (XFI-06). Essential service or contractual notices continue under their own authority.
4. **Acknowledge.** Draft CL1 within the policy time and queue it for the handler.
5. **Investigate.** Assemble the timeline and evidence; mark facts and assumptions; ask Finance to confirm any amounts.
6. **Propose outcome and remedy.** Draft the finding and a remedy proposal through the remedy table; the authorised human decides.
7. **Draft the response.** Choose CL3, CL4 or CL5 and fill it from confirmed facts only. The DA reviews any partly or not upheld response, and any response with a remedy.
8. **Close and learn.** Record customer disposition, release holds through the relationship owner, write the lesson, route fixes to owners.

**What the agent may do alone.** Recognise and record complaints, request holds, assemble evidence, draft letters and remedy proposals, track deadlines, and send CL1 if the policy promotes it to standing authority.

**What the agent may not do alone.** Decide whether a complaint is upheld; send CL2 to CL5; offer or confirm any remedy; admit legal liability; tell a customer their complaint is not a complaint; condition a remedy on a review, a rating or withdrawal of the complaint; handle a complaint about its own work; release holds; contact the customer through a channel they did not choose. The complaint handler (a human independent of the cause) approves and sends final responses; remedies follow the remedy table; Legal decides liability or regulatory questions.

## Quality checklist

A first draft must pass every draft quality item. Adoption gates stay open until the output is adopted, and nothing is used or published while any gate is open. A field marked Unknown, with how and from whom the answer will be obtained, passes draft quality; an invented value never does.

### Draft quality (a first draft must pass these)

- [ ] Date first expressed recorded, not the date someone labelled it.
- [ ] Acknowledgement and final response deadlines recorded from the complaint policy (or marked assumption pending the policy), with a holding letter drafted if the final response will be late.
- [ ] The proposed handler is independent of the cause.
- [ ] Holds requested from the relationship owner and recorded with the hold reference, or the request listed as a next action.
- [ ] Every finding is evidenced; assumptions marked; every amount is marked confirmed by Finance (with reference) or pending Finance.
- [ ] The draft response states facts, outcome, remedy and the escalation route; a remedy appears only as confirmed, otherwise as a placeholder marked pending decision.
- [ ] Apology without legal admission; no remedy conditional on a review.
- [ ] Missing prerequisites, pending approvals and open questions are listed under "Open decisions and next actions", each with an owner.

### Adoption gates (before the output is used or published)

- [ ] The complaint handler decided the outcome and approved and sent each response; acknowledgement and final response went within policy times, or a holding letter was sent.
- [ ] Holds confirmed applied by the relationship owner.
- [ ] Any remedy decided by the authorised human under the remedy table, with Finance exposure confirmation.
- [ ] DA review recorded for any partly or not upheld response and any response with a remedy.
- [ ] Before closure: customer disposition recorded (silence recorded as no reply), holds released by the relationship owner, lesson recorded and fix assigned with an owner and due date.

## Worked example

*Fictional example. Fernhill Software Ltd and every figure below are invented for illustration.*

**Record.** Complaint CMP-2026-031, linked to case C-2291, account FH-A-0297 (invoiced customer, 30-day terms). First expressed 19 November 2026 in a reply to a payment reminder: "We told you in August to take three users off. You said done. We're still being charged and now you're chasing us." Wants: the overcharge back and the chasing to stop. Handler: CX lead (the original "done" reply came from an adviser, not the CX lead). Deadlines from Fernhill complaint policy v2: acknowledge within 2 business days (by 23 November); final response within 15 business days (by 10 December). The CX lead told the founder, as accountable CX owner, because the complaint concerns a CX adviser. CL1 approved and sent by the CX lead on 19 November.

**Holds.** The CX lead, as relationship owner, put a hold on discretionary contact and chasing on 19 November (HOLD-2026-044). The finance and operations manager confirmed the account is marked disputed in the aged debt report. A Plus upgrade email planned by growth was suppressed. Invoice delivery (an essential contractual notice) continues.

**Investigation.** Support inbox shows a removal request from the account administrator on 4 August; adviser replied "Done" on 5 August; billing shows no change. Finance confirmed the overcharge: three Core users at £46.80 each including VAT on the September, October and November invoices, £421.20, less £21.20 already credited for part of September, leaves £400 including VAT across the open invoices (FIN-CONF-2026-088). No other accounts found with unactioned removals in a search of the same period, though the search covered only replies containing "removed" (assumption marked).

**Outcome.** Upheld. Remedy proposal under the remedy table: correction of a verified billing error, credit note £400 including VAT, within the CX lead's limit; plus a goodwill credit of £46.80 (one Core user for one month including VAT) for the chasing. Both approved by the CX lead (REM-2026-061), exposure confirmed by Finance (FIN-CONF-2026-088), credit note issued by Finance through its own route on 20 November. The DA reviewed the draft CL3 and remedy on 20 November (DA-2026-112): no findings open. The three users were removed in billing on 20 November and the removal read back.

**CL3 approved and sent by the CX lead on 20 November (extract).** "We got this wrong: when you asked us in August to remove three users, we told you it was done, but it wasn't, and we kept charging you and then sent you a reminder. I'm sorry. To put it right we have issued a credit note for £400 including VAT for the extra users, and a further £46.80 credit as an apology for the reminders. Both will show on your December invoice. The three users are now removed, and you can see this under Settings, Users. We've changed how we handle these requests so that we only confirm once the change shows in billing."

**Disposition.** Office manager replied "thanks, appreciated" on 23 November: accepted. Hold released by the CX lead on 26 November after Finance confirmed the credit note was issued and the disputed flag was cleared. Lesson LES-2026-07 created the macro and identity rules in the macro library; fix (confirm only once the change shows in billing) owned by the CX lead, done 27 November.

**Honest gap.** The search for other affected accounts relied on keywords; a fuller check of every removal request since June is scheduled for December.

**Open decisions and next actions.**

| # | Action | Owner | What it unblocks | Status |
|---|---|---|---|---|
| 1 | Check every user removal request since June against billing | CX lead, with the finance and operations manager | "Others affected" row; confirms or retires the keyword assumption | OPEN, due 18 December |

## Common mistakes

- **Waiting for the word.** Customers rarely say "complaint". Dissatisfaction is enough.
- **Chasing during a complaint.** A reminder letter in an open complaint is the fastest way to escalate it.
- **The cause investigating itself.** The adviser who said "done" should not decide the complaint.
- **Apology as liability.** "Sorry this happened" is kind; "we are liable for your losses" is a legal position.
- **Remedy before Finance.** Promising an amount nobody has confirmed creates a second complaint.
- **Silence as acceptance.** No reply is not a happy customer; record it honestly.
