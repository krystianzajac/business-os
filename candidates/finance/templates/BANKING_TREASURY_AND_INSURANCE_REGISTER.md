# Banking, treasury and insurance register

Executes routes R05 (banking and treasury review) and R04 (who can reach money). Access findings are removed through IT ([quarterly access review](../../it-cybersecurity/templates/QUARTERLY_ACCESS_REVIEW.md)); insurance claims and notices go through Legal ([legal and compliance](../../legal-compliance/ROUTES.md) L10).

## Purpose

Answer four questions from one set of registers. Where is our money held and what does it cost? Who can reach it? What happens if a bank fails or a currency moves? What are we insured for, and what is left out? Nothing here moves money: it gives the human finance owner the facts.

## When to use (and when not)

Use it:

- once, to build the registers from bank, provider and insurer records;
- quarterly, for access, fees, foreign exchange providers and deposit protection;
- yearly, at least 60 days before each insurance renewal;
- at once when someone with access leaves or changes role, or an account is opened or closed.

Do not use it:

- to open accounts, move or invest cash, or trade currency. Humans decide and act;
- to hold full account numbers, card numbers or passwords;
- as insurance, tax or investment advice.

## Inputs and evidence

| Input | Source |
|---|---|
| Accounts, balances, mandates, fees | Bank and provider portals (read-only) and statements |
| People and agents with access | Portal user lists, ledger users, card lists; never memory |
| Deposit protection limits | The official scheme in each country, with the date read |
| Policies, schedules, exclusions, conditions | Insurer or broker documents |
| Assets, stock in transit, debtors, systems to protect | Ledger, Operations, IT asset register |

## Template

### 1. Accounts and payment services

| Reference | Entity | Bank or provider (licensed group) | Purpose | Currency | Fees in the last quarter | Signatories (roles) | Ledger account; last reconciled | Still needed? |
|---|---|---|---|---|---|---|---|---|

Include payment providers, marketplaces that hold our money, deposit, savings and dormant accounts.

### 2. Who can reach money

One row per person or agent, per service. Include anyone who can see stored card details, approve in an app, or reset another user's access.

| Person (role) or agent identity | Service | Can view, prepare, approve or release, manage users | Why needed | Limit | Signed responsibility statement (date) | Read back on | Keep, reduce or remove |
|---|---|---|---|---|---|---|---|

**Responsibility statement (the signer writes their own name and date).** "I use this access only for my work. I do not share my sign-in or device approval. I check changes to bank details by the approved callback. I report a mistake, a loss or a suspicious request at once. I give the access up when my role no longer needs it." Agents do not sign: the accountable human signs for the agent's scope. No agent holds release rights (CORE_RULES rule 8).

### 3. Deposit protection and surplus cash

| Bank (licensed group) | Cash held, all accounts | Protected amount under the official scheme | Cash above protection | What we would use to pay staff and suppliers if it closed tomorrow |
|---|---|---|---|---|

| Owner decision | Entry |
|---|---|
| Most we hold with one banking group | |
| Second bank, and how many weeks of payments it can cover | |
| Surplus: cash above the floor plus the low point of the 13-week forecast | |
| Where surplus may be placed: access time, protection, who approves | |

### 4. Currency and international transfers

| Provider | Payments in the quarter | Rate used against the mid-market rate on the same day | Fees | Total cost as % | Protection of our money | Keep or compare |
|---|---|---|---|---|---|---|

### 5. Insurance register and yearly renewal

| Policy and insurer | What it covers | Limit and excess | Main exclusions and conditions | Conditions met today? (evidence) | Renewal date | Owner |
|---|---|---|---|---|---|---|

Check each risk has a policy or a recorded decision not to insure: legally required cover, goods in transit, stock and equipment (including at other sites), customers not paying, cyber and IT, products and professional liability, directors, key people.

| Renewal step | When | Done |
|---|---|---|
| Update turnover, staff, assets, countries and activities | 60 days before | |
| List claims, near misses and uninsured losses | 60 days before | |
| Broker or insurers quote on the same facts; a human confirms the disclosures are complete and true | 45 days before | |
| Compare cover, exclusions and conditions, then price | 30 days before | |
| Owner decides; certificate received and filed; conditions given to whoever must meet them | Before expiry | |

### 6. Open decisions and next actions

| ID | Decision, data request or gap | Owner | Unblocks | Due date | Status |
|---|---|---|---|---|---|


## How an agent runs it

1. **Read.** Export user lists, fees and balances with read-only access, each with its as-at time.
2. **Match.** Compare section 2 with leavers and role changes from People, and section 1 with the ledger's bank accounts.
3. **If prerequisites are missing.** If any of these is missing (a provider's user list, a signed statement, an official protection limit, a policy document, or a second person to check), do not wait silently: proceed with labelled assumptions in its place, and list each missing prerequisite under "Open decisions and next actions" at the end of the output, with the action, an owner and what it unblocks. If no independent reviewer or verifier is available, record your own check notes and list independent review as a next action with an owner; self-review never closes an adoption gate. An assumption never stands in for an approval or evidence: a missing approval blocks use, not drafting. Access that cannot be read is treated as still open, and cover that cannot be shown is treated as not in place.
4. **Flag.** Send access to remove, cash above the owner's limit, costly providers and unmet insurance conditions to the finance owner, highest risk first.
5. **Prepare.** Draft the renewal facts and comparison; the human checks and sends them.
6. **Verify.** A separate identity reads section 2 back after each removal.

**What the agent may do alone.** Read within scope, reconcile lists, calculate costs and exposure, draft comparisons and reminders.

**What the agent may not do alone.** Add or remove a bank user, open or close an account, move, place or convert money, sign a statement, tell an insurer anything, or choose or cancel cover.

## Quality checklist

A first draft must pass every draft quality item. Adoption gates stay open until the output is adopted, and nothing is used, sent, filed or paid while any gate is open. A field marked Unknown, with how and from whom it will be obtained, passes draft quality; an invented value never does.

### Draft quality (a first draft must pass these)

- [ ] Every bank, provider and cash account in the ledger has a row, and the other way round.
- [ ] Every person and agent with access has a row, read from the service, with the date.
- [ ] Nobody who has left appears as needing access.
- [ ] Protected amounts cite the official scheme and the date; accounts in one licensed group are added together.
- [ ] Currency cost compares the same day and includes the fee.
- [ ] Each insured risk shows its exclusions and whether its conditions are met today.
- [ ] Open decisions are listed, each with an owner and a due date.

### Adoption gates (before the output is used or published)

- [ ] Every human with access has signed the statement.
- [ ] Removals were carried out by the authorised human and read back by someone else.
- [ ] The finance owner decided the limit per bank and where surplus goes.
- [ ] A human confirmed the insurance disclosures before they were sent.

## Worked example

*Fictional example. Fernhill Software Ltd and every figure below are invented for illustration.*

**Quarterly review, 27 November 2026.** Prepared by the treasury specialist agent; read back by the verifier.

| Finding | Evidence | Proposed action |
|---|---|---|
| A former bookkeeper still has view access to the payment provider | Provider user list, 27 November | Remove today; CEO |
| Two accounts sit in one licensed group, so their balances share one protection limit | Official scheme's register, 26 November | Owner sets the most held with one group |
| Transfers in euros cost 2.1% all in; a second quote is 0.6% | 6 payments in the quarter, same-day mid-market rate | Compare properly before January |
| Cyber policy requires a tested restore each year | Policy schedule; IT restore test, 12 November | Condition met; reference filed |

**Open decisions and next actions.**

| ID | Decision, data request or gap | Owner | Unblocks | Due date | Status |
|---|---|---|---|---|---|
| N-BT-01 | Remove the former bookkeeper's access, then read back | CEO | Section 2 complete | 27 November 2026 | DONE |
| N-BT-02 | Most cash held with one banking group | CEO | Second bank decision | 18 December 2026 | OPEN |
| N-BT-03 | Signed statements from two users | Finance and operations manager | Adoption | 4 December 2026 | OPEN |

## Common mistakes

- **Counting brands, not licences.** Two bank names can share one protection limit.
- **Forgetting who can reset access.** An administrator who cannot pay may still let someone in.
- **Comparing insurance by price.** The exclusion is what you find out at claim time.
- **Starting renewal in the last week.** You then accept what is offered.
