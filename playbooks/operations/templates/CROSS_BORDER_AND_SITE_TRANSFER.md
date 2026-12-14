# Cross-border shipment and site transfer

Executes routes O07 (logistics) and O06 (stock transfer). Domestic customer orders use the [order-to-delivery procedure](ORDER_TO_DELIVERY_AND_EXCEPTION_LOG.md). A qualified customs owner or broker decides classification, origin, value and licences.

## Purpose

Move goods between countries, companies or sites with the right papers, the right owner at every moment and no double-counted stock.

## When to use (and when not)

Use it for any import, export or return across a border, and for transfers between your own sites or group companies. Do not use it to guess a customs code or value.

## Inputs and evidence

| Input | Source |
|---|---|
| Goods list: item, revision, serials, quantity, weight | Pack list, stock record |
| Classification, origin, value, licence need | Qualified customs owner, with date |
| Importer, exporter, registration numbers, broker authority | Finance and Legal |
| Delivery terms and insurance | Order or group agreement |
| Transfer price between group companies | Finance with tax adviser |

## Template

### 1. Shipment facts

| Field | Entry |
|---|---|
| Transfer or shipment ID, reason (sale, transfer, repair, return, sample, tools) | |
| From and to: legal company, site, country | |
| Who owns the goods in transit, and when ownership changes | |
| Delivery terms, carrier, transport mode and why (cost, time, risk, emissions) | |
| Insurance: cover, limit, exclusions checked | |
| Temporary movement? Return-by date | |

### 2. Document pack

| Document | Needed? (customs owner) | Prepared by | Checked by | Reference |
|---|---|---|---|---|
| Commercial or pro forma invoice with true value | | | | |
| Packing list | | | | |
| Classification and origin evidence | | | | |
| Export and import declarations, broker instruction | | | | |
| Licence, permit, battery or dangerous goods papers | | | | |
| Product conformity documents for the destination | | | | |

Keep declarations and evidence for the period the adviser states.

### 3. Movement log

| Step | Planned | Actual | Evidence |
|---|---|---|---|
| Issued from source stock | | | Scan, custodian |
| Handed to carrier | | | Carrier scan |
| Export cleared, import cleared | | | Declaration reference |
| Duty and tax paid, by whom | | | Finance reference |
| Received and counted blind at destination | | | Receipt, custodian |
| Differences resolved | | | Exception ID |

Stock rule: the goods sit at one of source, in transit or destination, never two. They are available to promise only after the destination count.

### 4. Open decisions and next actions

| # | Decision or action | Owner | What it unblocks | Status (OPEN, PENDING approval, DONE) |
|---|---|---|---|---|

## How an agent runs it

1. Fill the facts from the order and stock record; ask the customs owner for the decisions in section 2.
2. **If prerequisites are missing.** Keep the goods in store. A missing code, value, importer or licence answer blocks dispatch; list it in section 4.
3. Compare invoice, packing list and scan file line by line before handover.
4. Track planned against actual, tell the receiving site and the customer's owner about delay, and close after the destination count and Finance's duty entry.

**What the agent may do alone.** Prepare drafts, compare, track and chase.

**What the agent may not do alone.** Decide a code, origin or value; submit a declaration; sign for the company; release goods.

## Quality checklist

### Draft quality (a first draft must pass these)

- [ ] Quantities, serials and values match across all documents.
- [ ] Goods with no sale still show a true value, not zero.
- [ ] The log has planned and actual dates.

### Adoption gates (before dispatch)

- [ ] The customs owner or broker confirmed section 2.
- [ ] Insurance covers the route and value.
- [ ] Quality hold checked at handover.

## Worked example

*Fictional example; Fernhill and all details are invented.*

Fernhill lends two tablets to a trial customer abroad. The draft invoice says "no commercial value". The agent flags it: goods on loan still have a value. The broker confirms the value basis, the battery papers and a temporary export with a return date. The stock record shows two units in transit, then at the customer, never in the store room.

| # | Decision or action | Owner | What it unblocks | Status |
|---|---|---|---|---|
| 1 | Reminder before the return-by date | Finance and operations manager | Avoiding duty on a late return | OPEN |

## Common mistakes

- **Writing zero value on samples and repairs.**
- **Counting goods at both sites while they travel.**
- **Finding out who the importer is at the border.**
