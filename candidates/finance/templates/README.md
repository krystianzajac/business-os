# Finance templates

These templates execute the routes in `../ROUTES.md`. They implement the playbook's authority, segregation and exposure controls; they never grant authority. Filled-in templates belong in the business's own private workspace, never inside the installed package. Where a template touches money, filings, external parties or disclosure, CORE_RULES.md and CONTROL_AND_INTERFACES.md apply and decide who acts.

## Task to template

Find the request, open that one template, and start. "Needs first" lists what the template expects; if any of it is missing, follow the template's "If prerequisites are missing" step (draft with labelled assumptions or Unknown, and list each gap as an open decision with an owner) rather than waiting or inventing it.

| If the task is | Use | Needs first | Route; likely role |
|---|---|---|---|
| Will we run out of cash, and when is the low point? | [13-week cash flow](CASH_FLOW_13_WEEK.md) | Bank balance, debtors, payroll and tax dates, commitments | R05; treasury-fpa or pooled specialist |
| Prepare this week's supplier payments | [Payment run](PAYMENT_RUN_CHECKLIST.md) | Approved invoices, verified supplier master, named maker, checker and reconciler | R03, R04; bookkeeper-ap-ar or pooled specialist |
| Someone wants to buy, subscribe, renew or add a supplier | [Spend request and supplier set-up](SPEND_REQUEST_AND_SUPPLIER_SETUP.md) | Quote or contract, authority matrix, budget headroom | R03; bookkeeper-ap-ar or pooled specialist |
| Close and lock last month | [Month-end close](MONTH_END_CLOSE.md) | Ledger, bank and provider statements, payroll reports | R07; controller or Lead |
| Monthly accounts or the board's finance pack | [Management accounts and board pack](MANAGEMENT_ACCOUNTS_BOARD_PACK.md) | Locked close, budget, cash forecast | R07; Lead |
| Next year's budget or a reforecast | [Budget and rolling forecast](BUDGET_AND_ROLLING_FORECAST.md) | Locked actuals, hiring plan, revenue drivers | R08; treasury-fpa |
| Margins, CAC, payback or a price change | [Unit economics and pricing](UNIT_ECONOMICS_AND_PRICING.md) | Locked ledger, billing data, GTM segments | R09; treasury-fpa |
| Customers are paying late | [Credit control and dunning](CREDIT_CONTROL_AND_DUNNING.md) | Aged debtors, CX case status, contact policy | R02; bookkeeper-ap-ar |
| Prepare the VAT return | [VAT return (UK)](VAT_RETURN_PREPARATION_UK.md) | Locked period, VAT reports, adviser, HMRC dates | R06; tax-payroll-liaison |
| Get ready for investor diligence | [Investor data room index](INVESTOR_DATA_ROOM_INDEX.md) | Board mandate, Legal owner | R10; fundraising-specialist |
| What are our rules on expenses, travel, cards, gifts or leaving? | [Everyday finance policy pack](FINANCE_POLICY_PACK.md) | Existing rules, owner decisions, Legal and tax advice | R13; Lead, owner decides |
| Who can reach our money, what do banks cost us, are we insured? | [Banking, treasury and insurance register](BANKING_TREASURY_AND_INSURANCE_REGISTER.md) | Provider user lists, statements, policies | R04, R05; treasury-fpa |
| Set up the books, or run the quarterly and yearly finance controls | [Finance set-up and control calendar](FINANCE_SETUP_AND_CONTROL_CALENDAR.md) | Signed accounts, accounting policies, owners | R01, R07, R09; controller |
| A customer wants credit terms, or a key partner needs checking | [Customer account and due diligence record](CUSTOMER_ACCOUNT_AND_DUE_DILIGENCE.md) | Application, official registers, authority matrix | R02, R03; bookkeeper-ap-ar |
| Should we apply for this grant? Prepare the R&D tax claim | [Grant and R&D tax relief record](GRANT_AND_TAX_RELIEF_RECORD.md) | Official call text, time records, adviser | R11; Lead |
| Issue shares, grant options, hold the shareholder meeting | [Equity and shareholder record](EQUITY_AND_SHAREHOLDER_RECORD.md) | Register, plan rules, approvals, tax advice | R14; Lead with Legal |
| We have, or plan, an entity or employee in another country | [Second-country entity calendar](SECOND_ENTITY_CALENDAR.md) | Local adviser's written duties list | R12; tax-payroll-liaison |

## Minimum reading

The template itself, CORE_RULES.md, the one route it executes in `../ROUTES.md`, and [CONTROL_AND_INTERFACES.md](../CONTROL_AND_INTERFACES.md) for any task that touches a payment, commitment or incident. Worked examples are optional reading: they pass their own draft-quality checklist, so copy their patterns, not their figures.

## Conventions every template shares

- **Two-part checklist.** **Draft quality** is what a first draft must pass. **Adoption gates** (reconciliation to evidence the business has not yet supplied, independent review, approvals, release) stay open until the output is used; nothing is used, sent, filed or paid while a gate is open. A draft is finished when draft quality passes.
- **Unknown.** A field marked Unknown, with how and from whom it will be obtained, passes draft quality; an invented value never does. "None" is a fact and needs evidence; if the records are silent, write Unknown.
- **Open decisions and next actions.** Every output ends with this list: each missing prerequisite, data request, pending approval and open question, with an owner, what it unblocks, a date and a status. Decision and scenario IDs never share a prefix.
- **Dates.** Use absolute dates. Every stated weekday matches its date and every week or period states its first and last day. Where an input conflicts with itself (for example a brief naming the wrong weekday), flag it, state the reading used and raise a decision; never choose silently.
- **Incident path.** Every template that raises a cash, fraud, payment or disclosure risk uses the one [incident path](../CONTROL_AND_INTERFACES.md#incident-path).
- **Small team or one signer.** Segregation is never waived. Where the owner is the only bank signatory but a second human exists, the payment run, spend request and month-end close state the one-signer route defined in [human-roles.md](../AGENTS/human-roles.md) (Minimum human cover); with one human or one bank identity, payments are held.
- **No spreadsheet available.** Produce the layout as a table, say the values are typed, show the cross-checks, and list the spreadsheet build as a next action.

## How to use a template

Every template has the same sections: purpose; when to use (and when not); inputs and evidence; the template; how an agent runs it (including the "If prerequisites are missing" step, what the agent may and may not do alone, and who approves); quality checklist (draft quality and adoption gates); worked example; common mistakes. Fill from authoritative sources (ledger, bank, billing, payroll, contracts), record source and as-of for every figure, and mark assumptions. Where a spreadsheet is natural, the template gives column layouts and formulas.

## Index

| Template | Route | Output | Depends on |
|---|---|---|---|
| [13-week cash flow forecast](CASH_FLOW_13_WEEK.md) | R05 | Weekly cash, lowest point, headroom over floor, scenarios | Bank reconciliation, aged debtors, payroll and tax calendar, commitment register |
| [Month-end close and reconciliation pack](MONTH_END_CLOSE.md) | R07 (with R01, R05, R06) | Reconciled, locked period with evidence | Bookkeeping, bank and provider statements, payroll reports |
| [Annual budget and rolling forecast](BUDGET_AND_ROLLING_FORECAST.md) | R08 | Approved driver-based budget; versioned forecasts | Locked actuals, unit economics, hiring plan |
| [Management accounts and board pack](MANAGEMENT_ACCOUNTS_BOARD_PACK.md) | R07 | Monthly management accounts and board finance pack | Close, budget, cash forecast, KPIs |
| [Pricing and unit economics model](UNIT_ECONOMICS_AND_PRICING.md) | R09 | Margin by plan, CAC, payback, lifetime value, price scenarios | Locked ledger, billing, GTM segments |
| [Credit control and dunning letters](CREDIT_CONTROL_AND_DUNNING.md) | R02 | Aged debt actions, approved reminder set | Aged debtors, CX case status, contact policy |
| [Payment run checklist](PAYMENT_RUN_CHECKLIST.md) | R03, R04 | Verified payment proposal and maker-checker evidence | Approved invoices, verified supplier master, cash forecast |
| [VAT return preparation (UK)](VAT_RETURN_PREPARATION_UK.md) | R06 | Box tie-out and adviser pack; submission evidence | Locked period, VAT reports, adviser |
| [Spend request and supplier set-up](SPEND_REQUEST_AND_SUPPLIER_SETUP.md) | R03 (with R04, R08) | Approved, reserved commitment; verified supplier | Budget, authority matrix, official registers |
| [Investor data room index](INVESTOR_DATA_ROOM_INDEX.md) (optional) | R10 | Controlled diligence index and access register | All of the above, Legal |
| [Everyday finance policy pack](FINANCE_POLICY_PACK.md) | R13 | Approved rules, acceptance record, gift and card registers | Owner decisions, Legal, People |
| [Banking, treasury and insurance register](BANKING_TREASURY_AND_INSURANCE_REGISTER.md) | R04, R05 | Accounts, access, deposit protection, currency cost and cover in one place | Bank and provider portals, insurers |
| [Finance set-up and control calendar](FINANCE_SETUP_AND_CONTROL_CALENDAR.md) | R01, R06, R07, R09, R12 | Checked ledger set-up; controls with owner, date and evidence | Controller, external accountant |
| [Customer account and due diligence record](CUSTOMER_ACCOUNT_AND_DUE_DILIGENCE.md) | R02, R03 | Checked customer, recorded terms, query log | Official registers, authority matrix |
| [Grant and R&D tax relief record](GRANT_AND_TAX_RELIEF_RECORD.md) | R11 | Go or no-go, application, claims and evidence | Ledger, time records, qualified adviser |
| [Equity and shareholder record](EQUITY_AND_SHAREHOLDER_RECORD.md) | R14 | Completed events; register and cap table agree | Legal registers, qualified adviser |
| [Second-country entity calendar](SECOND_ENTITY_CALENDAR.md) | R12 | Confirmed duties, filings and receipts | Local adviser, payroll provider |

Suggested order for a new business: spend request and supplier set-up, payment run, month-end close, 13-week cash flow, management accounts, credit control, VAT, budget, unit economics, then the data room if fundraising is mandated. Run the ledger set-up first where there are no books yet; add the banking register, finance policies and customer checks in the first month, and the other new records when their trigger occurs.

## The worked example company (fictional)

All worked examples use one fictional business so the templates connect: **Fernhill Software Ltd**, the UK trades scheduling software company from the GTM templates. 14 staff (16 from January 2027), about 900 paying customers, from £39 per user per month (Core) and £55 (Plus), plus VAT. Year end 31 March; VAT registered with quarters ending January, April, July and October; one UK bank with an operating and a deposit account; card and direct debit collection through a payment provider, with 85 larger firms on 30-day invoice terms. Roles: founder and CEO (finance owner and bank checker), CTO (backup checker), finance and operations manager (bank maker, master data maker), head of growth, CX lead, an external accountant (qualified adviser, payroll bureau and reconciler) and an investor director on the board. Agents: Finance Lead, a pooled specialist and an independent reviewer. October 2026 MRR £134,900; cash £562,400 at 30 November 2026; cash floor £250,000. Fernhill, its people and every figure are invented for illustration.
