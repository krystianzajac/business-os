# System assurance review and IT plan

Executes route IT12 (system assurance and the yearly IT plan). Systems come from [ASSET_AND_SAAS_REGISTER.md](ASSET_AND_SAAS_REGISTER.md) in tier order; recovery evidence from [BACKUP_RESTORE_TEST_RECORD.md](BACKUP_RESTORE_TEST_RECORD.md); test findings from [SECURITY_TEST_AND_DISCLOSURE.md](SECURITY_TEST_AND_DISCLOSURE.md).

## Purpose

Ask the same short set of questions of each important system, once a quarter, and turn the gaps into a one-year plan the owner can approve and fund. IT asks for evidence and records it; the team that owns the system does the work. That keeps responsibilities clear: Engineering owns the product, Legal owns the law, Finance owns the money.

## When to use (and when not)

Use it:

- quarterly for tier-one systems, yearly for the rest, and when a system is about to change in a big way;
- yearly, with the budget calendar, to write the IT plan;
- before taking card payments or starting subscriptions.

Do not use it:

- as a compliance certificate. It records evidence and gaps;
- to set product requirements or engineering methods;
- for every small tool. Start with tier one.

## Inputs and evidence

| Input | Source |
|---|---|
| System list, tiers, owners, data classes | Asset register |
| Records of processing, legal duties per sector and country | Legal |
| Logs, alerts, access lists | Systems, read back with the date |
| Test, performance and release evidence | Engineering |
| Product certificates and renewal dates | Quality (product certification) |
| Insurance cover and conditions | Legal (obligations and renewals register) |
| Budget timetable | Finance |

## Template

### 1. Assurance questions (one table per system)

Answer is yes (with evidence and date), no, unknown or does not apply (with reason).

| ID | Question | Evidence owner | Answer and evidence | Gap, owner, due |
|---|---|---|---|---|
| S1 | Is the personal data in it listed in the records of processing, with a lawful basis, retention and a tested way to find and delete one person's data? | Legal; system owner | | |
| S2 | For each database holding personal data, does a log show who read, changed or exported what, kept where those people cannot alter it? | System owner | | |
| S3 | Do alerts exist for behaviour that is technically allowed but suspicious (for example mass export, unusual refunds, sign-in from a new country)? When did one last fire or get tested? | System owner | | |
| S4 | Is leaving handled in one step because it uses single sign-on? If not, is the exception recorded and on the leaver list? | IT | | |
| S5 | Who may reach designs, source, recipes and other trade secrets in it? Does that match Legal's register and the approved list? | Legal; IT | | |
| S6 | Does it meet the rules of the sectors and countries we sell into? Which rules were checked, by whom, when? | Legal; system owner | | |
| S7 | Is there a named architecture owner, and a short decision record for each significant change: options, reason, consequence? | Engineering | | |
| S8 | Do automated tests cover the paths that earn or collect money? Was a pre-mortem held before the last risky change? | Engineering | | |
| S9 | Are response time, load and availability targets set by the owner, and tested at expected peak and beyond? Do our promises to customers match the results? | Engineering | | |
| S10 | For its databases: backups restored, changes applied through reviewed migrations, access minimal, and size and slow queries watched? | Engineering | | |
| S11 | Does it store, process or pass on card details? If so, which PCI DSS duties apply, and can the payment provider take the card data instead? | Finance; payment provider | | |
| S12 | Would cyber insurance cover its loss? Are the insurer's conditions (for example multi-factor authentication, backups) met today? | Legal; Finance | | |

### 2. Connected products (only if we make or supply devices)

Engineering owns these controls and how they are built. IT records whether evidence exists, because a device at a customer's site is also an entry to our systems.

| ID | Question | Evidence owner | Answer and evidence | Gap, owner, due |
|---|---|---|---|---|
| D1 | Will the device run only software we signed, and is tampering resisted or detected? | Engineering | | |
| D2 | Can a faulty update be stopped and rolled back, after a staged release, without visiting the device? | Engineering | | |
| D3 | Are firmware and device-to-cloud agreements tested automatically, including on real hardware or test rigs? | Engineering | | |
| D4 | Does the device keep its data when the connection drops, and send it once when it returns? | Engineering | | |
| D5 | Are certificates, test reports and the technical file complete for each market, with renewal dates? | Quality | | |

### 3. Quarterly summary

| Field | Entry |
|---|---|
| Systems reviewed, and due but not reviewed | |
| New gaps, gaps closed, gaps past their date | |
| The three that matter most, and the decision needed | |
| Reported to | |

### 4. One-year IT plan

| # | Change wanted | Gap or need it answers (ID) | Outcome and how we will know | Quarter | Cost: one-off and running | Owner | Decision |
|---|---|---|---|---|---|---|---|

Include: the device refresh plan, support end dates, licences to renew or drop, tests and drills, certification target, capacity needed for expected growth, and items put off earlier with the trigger that brings each one back.

### 5. Open decisions and next actions

| # | Decision or action | Owner | What it unblocks | Status (OPEN, PENDING approval, DONE) |
|---|---|---|---|---|


## How an agent runs it

1. **Pick.** List the systems due, in tier order.
2. **Ask.** Draft each evidence owner's questions for the IT owner to send: only their own, with last quarter's answers.
3. **If prerequisites are missing.** If any of these is missing (a system owner, read access to a log or setting, Legal's list of duties, Engineering's test evidence, or the budget timetable), do not wait silently: proceed with labelled assumptions in its place, and list each missing prerequisite under "Open decisions and next actions" at the end of the output, with the action, an owner and what it unblocks. If no independent reviewer or verifier is available, record your own check notes and list independent review as a next action with an owner; self-review never closes an adoption gate. An assumption never stands in for an approval or evidence: a missing approval blocks use, not drafting. An Unknown answer is counted as a gap.
4. **Check.** Open the evidence; a description of a control is not evidence of it.
5. **Summarise.** Draft section 3 for the security owner.
6. **Plan.** Yearly, turn gaps into section 4 with costs and sources, and hand it to the owner, who passes it to Finance for the budget calendar.

**What the agent may do alone.** Draft questions and reminders, read evidence within scope, and draft summaries and the plan. A person, or an executor on a qualified route, sends every message.

**What the agent may not do alone.** Decide whether a law or standard applies, accept a risk, set a service target, approve spend, change a system, or run a load or security test without an exact written scope.

## Quality checklist

A first draft must pass every draft quality item. Adoption gates stay open until the output is adopted, and nothing is used or published while any gate is open. A field marked Unknown, with how and from whom the answer will be obtained, passes draft quality; an invented value never does.

### Draft quality (a first draft must pass these)

- [ ] Every system due was reviewed or is listed as overdue.
- [ ] Every "yes" has evidence that was opened, with its date.
- [ ] Every "does not apply" has a reason and the evidence it rests on; until the evidence is in, the answer is "unknown".
- [ ] Duties under law or a standard name who decided they apply.
- [ ] Every plan line answers a named gap or need and has a cost source.
- [ ] Open decisions are listed, each with an owner.

### Adoption gates (before the output is used or published)

- [ ] A separate identity opened the evidence behind a sample of "yes" answers, including S2.
- [ ] Legal confirmed S1 and S6; Finance confirmed S11 with the payment provider.
- [ ] The security owner decided each accepted gap, with an expiry date.
- [ ] The IT plan and its budget were approved by the owner.

## Worked example

*Fictional example. Fernhill Software Ltd and every detail below are invented for illustration.*

**Quarter 4, 2026: production database and product app (tier one).** Extract.

| ID | Answer and evidence | Gap, owner, due |
|---|---|---|
| S2 | No: changes are logged, reads and exports are not (settings read back 25 November) | Turn on read and export logging; CTO, 18 December |
| S3 | Yes: alert on mass export, tested 19 November | None |
| S4 | Yes: single sign-on only, read back 26 November | None |
| S9 | Unknown: no load test on record | Owner to set targets; CTO, 15 January 2027 |
| S11 | Unknown: we believe the payment provider's page takes all card details, but the provider has not confirmed it, or which PCI DSS self-assessment we owe. Counts as a gap until then | Finance and operations manager asks the provider, 11 December |
| D1 to D5 | Does not apply: no devices | None |

**One-year plan, two lines.**

| # | Change wanted | Answers | Outcome | Quarter | Cost | Owner | Decision |
|---|---|---|---|---|---|---|---|
| 1 | Read and export logging on the production database | S2 | A test export appears in the log within 5 minutes | Q4 2026 | Within the hosting budget; host price list, 25 November | CTO | Approved 27 November |
| 2 | Load test at twice the expected peak | S9 | Targets met, or a fix list | Q1 2027 | Not known: quote needed | CTO | PENDING approval |

**Open decisions and next actions.**

| # | Decision or action | Owner | What it unblocks | Status |
|---|---|---|---|---|
| 1 | Set response time and availability targets | CEO and CTO | Load test, S9 | OPEN |
| 2 | Get the provider to confirm in writing who handles card details, and which PCI DSS self-assessment applies | Finance and operations manager | S11 | OPEN |

## Common mistakes

- **Accepting "we do that" as evidence.** Open the log, the test run, the record.
- **IT answering for Engineering or Legal.** Record their answer, and which role gave it.
- **A plan without costs.** It cannot be approved, so it will not happen.
- **"When we grow."** Give it a trigger and a date, or it never comes back.
