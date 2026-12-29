# Worked example: Brightside Garden Centre renews, owes money and has a complaint

Everything here is invented. Example Ltd sells and repairs garden furniture. Its agents are Agent Chair (works for the relationship owner), Agent Accounts (Finance, drafts only), Agent Dispatch (the routine sender), Agent Sales and Agent Support (Customer experience). Agent Accounts' Blueprint allows `mail.draft` and sets `externalWrite` to false, and the Finance guide says a routine sender needs its own Blueprint and identity. So Agent Dispatch has its own identity and its own Blueprint with write access (`mail.send`); that Blueprint does not exist in this repository yet, and a business needs it before any reminder is sent. The relationship owner is Ms Okafor, a person. In this small business she is also the CX owner, who approves the exact text of every reply to a customer. Agent Sales has no Blueprint sheet yet, so it reads only the shared page and its own customer records. Today is Tuesday 9 March 2027.

**The case.** Brightside's contract renews on 30 March. Invoice 1042 (4,800 pounds) fell due on 19 February, so it is 18 days overdue and the second reminder is due today. Complaint C-311, about a delivery that came four days late, is open. Done separately, Brightside would get a reminder, a quote and a complaint reply. Done as one job, it gets one message.

**Example Ltd's own rules** (kept by the business, not by the recipe):

- **H1.** When the relationship owner is about to meet a customer, Finance holds that customer's reminder for up to 3 days. A longer hold is a question to the relationship owner. When a hold ends with no answer and no payment, the reminder goes on its next scheduled day.
- **H2.** A complaint holds a reminder only if it is about the amount. This is the business's own choice; without such a rule any open complaint would hold it.
- **D-9** (Ms Okafor, 2 March, on the list of decisions): "The Brightside renewal quote goes in my message, after we have answered the delivery complaint."

## One day, in order

Each scene says who decided, by which rule, and what proof was kept. A person is asked in only one scene.

**Scene 1, 08:00. An ordinary reminder (Hollis Timber).** Invoice H-2210 (620 pounds) is 7 days overdue and its first reminder date has come. Agent Accounts checks the 07:55 bank reconciliation (unpaid) and the case status (no complaint open), and prepares the approved reminder. Agent Dispatch checks the contact policy at the moment of sending (no hold, no reminder in the last week) and sends it. Nobody is asked. *Decided by Agent Accounts, sent by Agent Dispatch, under the standing reminder mandate: Finance core rule 6 and route R02.* Proof: reminder set v3, unpaid at the 07:55 bank reconciliation, accepted by the mail service, not yet confirmed, next date 16 March.

**Scene 2, 08:10. A second agent takes over (Hollis Timber).** Agent Accounts' session drops. Agent Accounts 2 resumes from the resume point, and the schedule fires the same reminder a second time. Agent Accounts 2 reads the balance and the delivery history again, finds the 08:00 reminder with an unconfirmed outcome, and sends nothing. At 09:30 the delivery receipt arrives and the outcome becomes confirmed. *Decided by Agent Accounts 2: Finance core rule 11 (unknown outcome, no blind retry) and the durable-memory recipe.* Proof: one reminder in the log although the request came twice; unconfirmed until the receipt at 09:30.

**Scene 3, 09:00. The ledger cannot be read.** The daily check cannot read the ledger. Agent Accounts withholds every reminder due today, including Brightside's, writes "ledger unreadable since 09:00, last good check 8 March 18:00, next try 10:00", and gives the recovery to the finance owner's deputy, Mr Lind. Support and Sales carry on. At 10:40 the ledger is readable again and the screen runs. *Decided by Agent Accounts: Finance core rule 14 and the credit-control form ("missing source: hold every reminder whose screen is incomplete").* Proof: failed source, last good check, next retry, owner of the recovery.

**Scene 4, 11:05. The page opens.** The screen finds three open items for Brightside. Agent Chair opens the shared page (moment 1 below). Agent Accounts sees only that a complaint is open, not what it is about. It asks Agent Support, who may read the case, whether H2 applies: is it about the amount? Agent Support answers no, and nothing more. So H2 does not hold the reminder. From this minute every item for Brightside that is not an essential notice waits for Ms Okafor's one message (recipe step 1), so the reminder is not sent although nothing yet holds it. At 12:00 the reminder schedule runs: Agent Dispatch finds one reminder due, reads the page, sends nothing and leaves the item waiting. *Decided by recipe step 1, applied by Agent Dispatch.* Proof: the run at 12:00, one item due, none sent.

**Scene 5, 14:30. Sales flags a meeting.** Agent Sales tells Agent Accounts, on the page, that Ms Okafor meets Brightside's director at 15:00 about the renewal. Only the time and the flag are shared, not her notes. Agent Accounts puts the reminder on hold for 3 days under H1. *Decided by Ms Okafor's rule H1, applied by Agent Accounts.* The hold now carries what the wait did not: the reason, the last day and the next check. Proof: hold H-7, reason "renewal meeting", source "CRM flag and calendar entry, 9 March", owner Ms Okafor, last day 12 March, next check 11 March.

**Scene 6, 14:35. The three agents differ, and the person is asked once.** Moment 2 below. Agent Chair collects the positions and asks Ms Okafor one question (shown below). The question holds only what the page says: no amount, no invoice number and no count of days. The chair has read nothing else, and the shared rules put no customer data in messages. She can open the invoice herself. The same decision, D-12 version 1, appears in her work list and in Chat; only she can answer it, in one place. *Decided by Ms Okafor alone: recipe steps 6 and 7; the tables' rule that a decision is answered in one place.* Proof: decision D-12, version 1, answerable by Ms Okafor.

**Scene 7, 14:50. Brightside pays.** The bank feed shows 4,800 pounds from Brightside. Agent Accounts matches it to invoice 1042, cancels the held reminder, and tells Agent Chair. The chair retires D-12 in the work list and in Chat and tells Ms Okafor in one line. At 14:52 she taps the recommended answer on the old question. It is refused, and the record says so: it was given for a balance that no longer exists. She is not asked again, because there is nothing left to decide. *Decided by Agent Accounts: Finance core rule 9 (read back and match); the tables' rule that an answer counts only for the content it was given for.* Proof: 4,800 pounds matched to invoice 1042, reminder H-7 cancelled, the question retired with the line "Brightside has paid, so there is nothing to decide. The reminder is cancelled."

**Scene 8, 16:30. One message.** Support drafts the delivery reply, Sales adds the quote that D-9 already placed in her message, Finance adds a thank-you for payment. Ms Okafor reads the exact text, approves it as relationship owner and as CX owner, and sends it (below). Where these are two people, the CX owner approves the exact text first. The promise in it goes into the register. *Decided by Ms Okafor: recipe step 7; Support, Sales and Finance Blueprints draft only.*

**Scene 9, 16:45. A hold ends with no answer (Ivy Lane Nursery).** Hold H-5 on Ivy Lane's reminder was set on 6 March for a meeting. It ends today, 9 March, and its next check was 8 March. The meeting ended with no answer and no payment. H1 says what then happens, so nobody is asked: the reminder goes on its next scheduled day, 10 March. *Decided by rule H1, applied by Agent Accounts.* Proof: no hold left open, next date 10 March, the end of the hold in the record. Had Example Ltd written no such fallback, the finance owner's deputy would be asked.

## The shared page, three moments

No amounts and no bank details are on the page, because Agent Support must not see them.

**Moment 1, 11:05, start.** Brightside Garden Centre. Relationship owner: Ms Okafor. Chair: Agent Chair.

| Agent | Now | Waiting for |
|---|---|---|
| Agent Accounts | A reminder is due; checking the screen | Nothing |
| Agent Dispatch | One reminder due; sends nothing while the page is open | Ms Okafor's one message |
| Agent Sales | Renewal quote for 30 March, ready | Nothing |
| Agent Support | Reply to the open delivery complaint | Cause from Operations |

Settled: D-9, the quote goes in Ms Okafor's message after the delivery reply.

**Moment 2, 14:35, disagreement.** Agent Accounts: the invoice is long overdue and should be named in the message. Agent Support: the delivery reply should carry no chasing. Agent Sales: nothing to add. Hold H-7 on the reminder until 12 March. Waiting for: Ms Okafor, one question (D-12).

**Moment 3, 16:30, end.** Reminder cancelled, paid. D-12 retired, no answer needed. One message approved and sent by Ms Okafor at 16:30. Promise P-31 recorded: the delivery schedule by 12 March. Nothing waiting.

## What the agents said to each other

- Agent Accounts to Agent Support: "This customer has an open complaint. Is it about the amount of an invoice? Yes or no is enough."
- Agent Support to Agent Accounts: "No."
- Agent Sales to Agent Accounts: "Ms Okafor meets the customer's director at 15:00 about the renewal. Please do not send the reminder before she has spoken to them."
- Agent Accounts to Agent Sales: "Held for 3 days under the owner's rule, until 12 March. I will tell you if it is paid."
- Agent Accounts to Agent Chair: "The reminder date is today. I would name the invoice in her message. Support disagrees."
- Agent Support to Agent Chair: "The customer has an open complaint. The reply should not chase money."
- Agent Chair to Agent Accounts, Agent Support and Agent Sales: "I am asking Ms Okafor one question. Nobody else asks her."
- Agent Accounts to Agent Chair: "Paid at 14:50. The reminder is cancelled. Your question no longer applies."

## The one question to Ms Okafor (14:35)

"Brightside has an invoice that is long overdue. Do you want one sentence about it in your message after today's meeting? We recommend yes: it keeps everything in one message, and the reminder stays off. The alternative is to leave it out, and the reminder goes on Friday 12 March as the hold ends. Please answer by 16:30. If we hear nothing, we leave it out and the reminder goes on Friday."

At 14:50 the question is withdrawn with this line: "Brightside has paid, so there is nothing to decide. The reminder is cancelled."

## The one message to Brightside (16:30)

"Dear Mr Patel, thank you for meeting us today, and thank you for settling invoice 1042. I am sorry that your order of 2 March arrived four days late. The cause was a missed lorry slot at our depot, and we have moved your orders to another carrier. I will send you the new delivery schedule by Friday 12 March. Our renewal quote for 30 March is attached, and I would be glad to go through it with you. Amara Okafor"

Brightside gets nothing else: no reminder, no separate quote, no second complaint note.

## What each department wrote in its own records

- **Finance:** Hollis Timber reminder log, confirmed 09:30; ledger outage note; Brightside run at 12:00, one reminder due, none sent; hold H-7 and its cancellation with the payment match; Ivy Lane hold end and next date.
- **Customer experience:** case C-311 note with the cause and the reply, linked to the one message. No amount.
- **Sales:** renewal flag and the quote linked to the message. No meeting notes on the page.
- **Chair:** the page, decision D-12 retired, decision D-9 in force, promise P-31.
- **Project management:** nothing. A department that is not in the job writes nothing.
