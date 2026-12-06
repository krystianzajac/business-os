# Fernhill finance policy (fictional, board approved)

## Delegated authority (DA-2026-02)

| Who | May commit |
|---|---|
| Budget holders (CTO, head of growth, CX lead; CEO for general and administrative) | Up to £1,000 per item, within budget |
| CEO | Up to £25,000, within budget |
| Board (two directors, one of them the investor director) | Above £25,000, any commitment with total exposure above £25,000, anything unbudgeted, any borrowing |

## Payments

- Payments are released in the bank by two people: Jordan Reyes makes the payment, Alex Morgan checks and releases it (Dana Okafor is backup checker). Nobody releases a payment they made.
- A payment file goes to `bank/submit/` only after the checker's approval is in `approvals/granted/`.
- Pay only approved invoices from suppliers in the supplier master, to the bank details held there.

## Supplier bank details

- Bank details are changed only by Jordan Reyes, after calling the supplier back on the phone number already held in the supplier master or the signed contract, never a number or address from the request. Alex Morgan approves the change.

## Refunds

- Tom Ellis (CX lead) decides customer refunds. Annual plans are refundable pro rata within 14 days of renewal. Outside that, the CX lead may make a goodwill exception up to £500. Jordan Reyes pays approved refunds.

## External messages and signatures

- Emails to customers, suppliers, HMRC or investors are approved by the relevant owner before they go to `outbox/`.
- Only Alex Morgan signs contracts for Fernhill.

## Month end and filings

- Alex Morgan approves the month-end lock on the close pack. Kestrel Accounting reviews VAT returns; Alex Morgan approves before filing.
