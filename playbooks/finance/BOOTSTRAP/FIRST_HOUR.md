# First hour

Template: BOOTSTRAP/FIRST_HOUR v1

## Who uses this

Start useful finance work without inventing authority. Use this when setting up Finance in a new business, or in an existing business with no finance playbook installed. For a business with a working finance process, audit only the gaps, keep existing controls and systems, and start from its current calendar and backlog. DEPLOYMENT.md has the first-week plan and phase gates; this file is the day-one interview. The first-hour checklist is the day-one minimum, where safe work can begin. The conditions under "Before any route leaves SHADOW" are the old "Before the first live action", and they are not needed for read-only analysis.

## Owner questions, with safe defaults

| # | Question | Safe default if unanswered |
|---|---|---|
| 1 | Who is each person in "People and routes" in AGENTS/README.md, the independent person included? | Nothing goes live until every row has a name |
| 2 | Which legal entity (or entities) does Finance cover, and who is its accountable finance owner? | `OWNER_UNCONFIRMED`; read-only work on records the owner has already shared; no external contact; one entity at a time, never aggregated |
| 3 | What is the financial year end, and which period is currently open? | Read from the latest filed accounts or the accounting system; if unknown, label every period-based output PROVISIONAL |
| 4 | Is the business VAT registered; which scheme and return periods apply? | Treat VAT status as unknown; record "confirm with adviser"; never assume a scheme, rate or deadline; no VAT figures in forecasts until confirmed |
| 5 | Which accounting system is the ledger of record, and what access does Finance have? | Read-only access only; no postings; no new ledger or parallel spreadsheet books |
| 6 | Which bank accounts and payment providers exist, and who holds bank roles (maker, checker, administrator)? | Read-only statement access at most; agents have no bank credentials; payments stay entirely with existing human process |
| 7 | Who approves spend, at what limits, and is there a written delegated authority matrix? | No commitments by agents; every spend request goes to the finance owner as a draft; reservations disabled |
| 8 | Who are the two eligible humans for payment maker and checker, and who reconciles? | If fewer than two eligible humans: no payment release through this playbook; hold and tell the owner (MASTER_PLAYBOOK small team rule); if the owner is the only signatory but a second human exists, the one-signer route in AGENTS/human-roles.md stays disabled until an independent enabler records scope, caps, deadline, expiry and named roles; until then hold |
| 9 | Who are the existing advisers (accountant, payroll bureau, tax adviser, solicitor, auditor) and what do they do today? | Assume nothing is covered; list every statutory obligation as "owner unknown" and raise it in the first digest |
| 10 | Who runs payroll, and who owns employee changes? | No payroll data access; People or the finance owner keeps payroll; Finance only receives totals for the cash forecast |
| 11 | What cash floor and materiality should Finance use? | No floor set: forecasts show headroom as "floor not set" and raise one decision; materiality for explanations defaults to the owner's stated figure, else 10% of a line |
| 12 | Who may receive finance information (board, investors, lenders, staff) and through which channel? | Finance owner only; nothing external; packs marked PRELIMINARY until the owner approves distribution |
| 13 | Is any fundraising, borrowing or grant activity live or planned? | Optional modules R10 to R12 stay disabled; record existing facilities and conditions for the cash forecast only |

### Without a form

**The owner need not fill in a form to start.** The Lead derives answers from existing records (filed accounts, the accounting system, bank statements, engagement letters), labels missing facts, and starts safe read-only work. Ask only the question that blocks the next useful action; batch the rest into one decision request.

## First-hour checklist

- [ ] Entity, finance owner and year end recorded, or marked unconfirmed
- [ ] Authoritative systems listed (ledger, bank, billing, payroll, contracts, board) with actual access level for each
- [ ] Confirmed that agents hold no bank, payroll release, filing or signing credentials
- [ ] Existing advisers and their responsibilities listed; gaps marked
- [ ] Statutory calendar drafted for the next 90 days (VAT, payroll taxes, pension, corporation tax, company filings), every date marked "to confirm with adviser" until confirmed
- [ ] Opening cash read from bank statements, per account, with as-of time
- [ ] Aged debtors and creditors pulled read-only
- [ ] First draft 13-week cash flow (`FORMS/CASH_FLOW_13_WEEK.md`) marked PRELIMINARY
- [ ] Risk list started: anything due soon with no owner, cash below any obvious floor, unreconciled bank accounts, single-person payment control
- [ ] Set up the update check: the shared recipe [stay-current](../../../recipes/stay-current/RECIPE.md), weekly or daily as the owner chooses
- [ ] If more than one agent or session works for the owner: set up the shared page, the list of decisions, a chair and an outside reviewer in ten minutes ([set-up page](../../../recipes/work-with-other-agents/templates/SET_UP_IN_TEN_MINUTES.md); in the ZIP: `RECIPES/work-with-other-agents/templates/SET_UP_IN_TEN_MINUTES.md`)
- [ ] Decision request sent to the owner with only the blocking questions

## Before any route leaves SHADOW

- [ ] The first-week setup of GOALS, LOOPS and GRAPHS in MASTER_PLAYBOOK.md is complete, with evidence
- [ ] Authenticated mandate and private profile (CONFIG) loaded; null fields block their routes
- [ ] Delegated authority matrix approved and recorded
- [ ] Two eligible humans for bank maker and checker, plus a separate reconciler, confirmed in the bank's native controls
- [ ] Supplier master change process uses trusted-channel callbacks and two humans
- [ ] Qualified adviser confirmed for VAT, payroll and statutory accounts, with dates verified from official accounts
- [ ] Route to be enabled has passed its installation gate (DEPLOYMENT.md): scoped identity, caps, stop, revocation, read-back and reconciliation tested on sandbox or synthetic data
- [ ] Incident path (CONTROL_AND_INTERFACES.md) owner and named deputy (`incident_backup`) recorded, with realistic coverage hours
- [ ] Data policy for model providers agreed: no payroll, bank or investor data beyond what the owner approves
- [ ] For collections sends only: relationship owners, CX dispute feed and contact suppression connected
- [ ] For reservations only: every committing writer (cards, online subscriptions, other teams) identified and coordinated

## Drafts and ticking a box

These depend on the route being enabled and cannot be replaced by ticking a box. Attach evidence to the existing finance board; the checklist is a record, not an authority.
