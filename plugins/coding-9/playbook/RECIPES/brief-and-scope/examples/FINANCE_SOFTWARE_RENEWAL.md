# Worked example: other departments (Finance), brief only

*Fictional example. Fernhill Software Ltd and every role, figure, date and reference below are invented for illustration.*

**The request, in the Finance channel:** "Accounts software renews next month. Sort it, and see if annual is cheaper." From the Founder and CEO, 4 December 2026, logged as FIN-118.

**Read first:** the asset and SaaS register (current plan: monthly, five users, renews 31 January 2027) and the supplier's published price list. **Skipped:** C1 and C7 (the request and the register give the outcome and date), C2 (the register says the software is needed for the books and VAT returns), C4 (answer 2 settled it), C6 (Finance's spend rules name the approver), C8 (the Finance and operations manager owns renewals). Four questions asked: O1, C5, O2, C3.

## Brief: renew the accounting software, on the cheaper plan if it fits

- Brief ID and version: FIN-118 v1
- Variant: other (Finance)
- Requester: Founder and CEO | Owner of the work: Finance and operations manager
- Hands to: FIN-118 spend request (Finance playbook `SPEND_REQUEST_AND_SUPPLIER_SETUP.md`)

### Outcome

The accounting software is renewed before 31 January 2027 with no break in access, on the plan that costs least for the users we need.

### Why

Needed for the books and the VAT returns (source: asset and SaaS register). Principle: "Don't lock us in for a year if we might switch." (answer 2)

### Done when

- The renewal is confirmed by the supplier before 31 January 2027.
- The plan chosen, its yearly cost and the option not chosen are recorded on FIN-118 with the figures from the supplier's price list.
- Users on the plan match the people who need access. (answer 3)

### Scope in

- Renewal of the current product; choice between monthly and annual billing; the number of users.

### Scope out

- Looking at other accounting products. (answer 2)

### Constraints

- Spend within Finance's approval limits; approval goes through the spend request, not this brief.
- `ASSUMPTION`: no price change before renewal (the price list is dated 1 November 2026).

### Stakeholders

| Who (role) | Part they play | Agreed? |
|---|---|---|
| Founder and CEO | Asked; approves the spend if above the manager's limit | Yes, 4 Dec 2026 |
| Finance and operations manager | Does it | Yes, 4 Dec 2026 |
| Bookkeeper (contractor) | Uses it; is informed of any change | Not yet asked |

### Deadline

31 January 2027, the renewal date (source: register).

### Next action

Finance and operations manager compares the monthly and annual cost for four users and opens the spend request, 9 December 2026.

### Assumptions and unknowns

| Item | Marked | Who confirms or finds out | By when |
|---|---|---|---|
| Four users, not five | ASSUMPTION | Founder and CEO, from answer 3 | At confirmation |
| Annual plan can be cancelled with a refund | UNKNOWN | Finance and operations manager, from the supplier's terms | 9 Dec 2026 |

### Spec needed?

No: one owner, one decision, and the requester accepts it. The done-when is the spec.

### Answer log

| # | Question asked | Answer, verbatim | Who, when |
|---|---|---|---|
| 1 | Is this a one-off, or something that will keep happening? | Every year, but just do this one. | Founder and CEO, 4 Dec 14:02 |
| 2 | Is there anything it must not do? | Don't lock us in for a year if we might switch. But we're not switching now. | Founder and CEO, 4 Dec 14:03 |
| 3 | Will this spend, owe or promise money? | Yes, and I sign it off if it's over the usual. We only need four seats now, one person left. | Founder and CEO, 4 Dec 14:05 |
| 4 | What would you check to know it's done? | It's renewed and I can see what we picked and why. | Founder and CEO, 4 Dec 14:06 |

Note from answer 1: the yearly renewal is recurring; registering it with `register-recurring-responsibility` is listed as a follow-on for the owner, not done by this brief.

### Confirmation

- Confirm, change, or not now: confirm
- By: Founder and CEO | When: 4 Dec 2026 14:09 UTC | Version confirmed: v1
- How: typed "confirm"
