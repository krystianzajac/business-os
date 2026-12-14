# Sales and operations review

Executes route O01 (planning) each month, and O03, O09 and O11 each quarter. It uses the [capacity plan](CAPACITY_PLAN_AND_ATP_CHECK.md); it does not replace it, and it makes no customer promise.

## Purpose

One short meeting and one record where Sales, Operations, Engineering, CX and Finance agree what is expected, what can be made and delivered, and what Sales must be told early. Once a quarter it also looks at returns, buying outside the process, and the choice of channels and delivery partners.

## When to use (and when not)

Monthly, before orders are placed for the next period; at once when a release or production date slips by more than the owner's threshold. A pure service business uses it for people and slots instead of stock.

Do not use it for daily order problems (exception log) or to approve purchases.

## Inputs and evidence

| Input | Source |
|---|---|
| Forecast by product and confidence; named large deals | Sales pipeline |
| Stock, open purchase orders, production runs, capacity | Stock and purchasing record, capacity plan |
| Release dates and changes | Engineering board |
| Return reasons and dispositions | Return records, CX cases, Quality |
| Invoices and card spend without a purchase order | Finance |

## Template

### 1. Monthly table

| Product or service | Committed orders | Forecast (low, likely, high) | Available now | Arriving (date, confidence) | Gap or excess | Decision, owner |
|---|---|---|---|---|---|---|

### 2. Production and release notice to Sales

| Item | Last date told | Date now | Why it moved | Customers affected (owner tells them) | What Sales may say |
|---|---|---|---|---|---|

Publish the run rhythm (next run, order cut-off, expected arrival) so Sales and business customers can plan. Dates are estimates until the contracting owner confirms a reserved order. Demand for things you do not sell yet goes to Product as a request, not into the forecast.

### 3. Forecast check

Forecast against actual last month per product: `=IF(actual=0,"NO DATA",ABS(forecast-actual)/actual)`. Discuss the biggest miss; do not blame a person.

### 4. Quarterly: returns

| Reason (as found by inspection, not only as stated) | Units | Share of returns | Share of units sold in the same cohort | Product or batch | Action, owner (Product, Quality, CX, Sales) |
|---|---|---|---|---|---|

### 5. Quarterly: buying outside the process

| Supplier | Spend without a purchase order or approval | Why it happened | Fix (approve the supplier, change the process, stop) | Owner |
|---|---|---|---|---|

Also show: spend and forecast per supplier, share of spend with approved suppliers, purchase orders acknowledged on time, savings Finance confirmed. Once a year, rate purchasing in plain words (ad hoc, repeatable, measured, improving) and pick one step up.

### 6. Yearly or on growth: channels and delivery partners

Compare options on reach, margin after cost to serve, control of the customer relationship, stock tied up, returns handling, data access and exit. Include an outside fulfilment partner when volume passes the owner's trigger. Each option has a trial and an approver.

### 7. One way of working across sites

List processes that differ between sites, and say for each: keep (reason, such as law) or align (owner, date).

### 8. Open decisions and next actions

| # | Decision or action | Owner | What it unblocks | Status (OPEN, PENDING approval, DONE) |
|---|---|---|---|---|

## How an agent runs it

1. Three working days before, fill the tables from the records and send them with open actions.
2. **If prerequisites are missing.** With no forecast, show committed orders only and say so; list the gap in section 8.
3. In the meeting, record decisions as "owner to do X by date".
4. The same day, send the notice to Sales and hand purchase needs to O03.
5. Watch dates between meetings and send a slip notice at once.

**What the agent may do alone.** Prepare, calculate, record, chase and send the approved internal notice.

**What the agent may not do alone.** Commit stock, promise a date to a customer, place an order, or choose a channel or partner.

## Quality checklist

### Draft quality (a first draft must pass these)

- [ ] Committed orders and forecast are in separate columns.
- [ ] Every date shows its confidence and the earlier date told.
- [ ] Returns show units sold as well as units returned.

### Adoption gates (before Sales uses the notice)

- [ ] Operations confirmed supply dates and Engineering confirmed release dates.
- [ ] The accountable owner approved decisions that cost money.

## Worked example

*Fictional example; Fernhill and all figures are invented.*

Fernhill has 30 committed Field Kits, a likely forecast of 40 more, 64 available and 50 arriving on an unconfirmed date. Gap if the likely case happens before arrival: 6 kits. Decision: the finance and operations manager asks the supplier for a confirmed date; Sales quotes "estimated" for new orders. The quarterly returns table shows 4 returns from 120 sold (3.3%), 3 of them with a cracked charger housing. Product and Quality take the action.

| # | Decision or action | Owner | What it unblocks | Status |
|---|---|---|---|---|
| 1 | Confirmed arrival date for 50 tablets | Finance and operations manager | Firm dates for new orders | OPEN |

## Common mistakes

- **Adding forecast to orders.** One is a hope, the other a duty.
- **Telling Sales about a slip after the customer asks.**
- **Counting return reasons as the customer stated them only.** Inspect first.
