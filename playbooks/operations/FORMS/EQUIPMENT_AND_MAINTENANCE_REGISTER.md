# Equipment and maintenance register

Executes route O13 (equipment, workplace and office). Serves O04 and O14 (production equipment), O08 (field tools) and O12 (electrical and other safety checks). Calibration rules belong to Quality; computers and phones stay in IT's asset register.

## Purpose

Know what equipment and tools you own, who has them, when each needs service, calibration or a safety check, and what happens when it fails. An item that is overdue for a required check is not used.

## When to use (and when not)

Use it for production equipment, moulds and test rigs, lab and field tools, vehicles and building equipment. Review it every week for due work and every half year in full.

Do not use it for stock for sale, for computers and phones, or to set a calibration limit (Quality decides).

## Inputs and evidence

| Input | Source |
|---|---|
| Asset list and purchase records | Finance fixed asset record, purchase orders |
| Service interval and method | Maker's manual; competent person where there is none |
| Calibration need and tolerance | Quality's controlled document |
| Safety checks needed | Health and safety file |
| Warranty and insurance | Purchase record, Finance's insurance schedule |

## Template

### 1. Register

| Column | Heading | Rule |
|---|---|---|
| A | Equipment ID, name, serial | Label on the item matches |
| B | Owner company, custodian, location | Include items held by a supplier or at home |
| C | Criticality | High if its failure stops work or could hurt someone |
| D | Who may use it | Qualification needed; "anyone" must be a decision |
| E | Checks needed | Service, calibration, electrical safety, statutory inspection |
| F | Interval and source | Maker, law (per adviser) or owner decision |
| G | Last done, by, evidence | |
| H | Next due | `=EDATE(last_done,interval_months)` |
| I | Status | OK, DUE (within 30 days), OVERDUE, OUT OF USE |
| J | Warranty end, insured? | |
| K | Spares held, repair contact | |

Status formula, with next due in H and a required-check result in G: `=IF(OR(G2="",G2="Unknown",NOT(ISNUMBER(H2))),"OVERDUE",IF(H2<TODAY(),"OVERDUE",IF(H2<=TODAY()+30,"DUE","OK")))`. A missing or Unknown last check, or a next due that is not a real date, shows OVERDUE. OUT OF USE is set by a person and overrides it. Where an item needs several checks, give each its own row.

For calibration, copy the last date, the valid-until date and the status from Quality's calibration record, and cite its reference. Do not work out your own next date. If the two differ, Quality's record wins.

### 2. Maintenance plan (next 12 months)

| Month | Item | Work | Done by (competent person or contractor) | Downtime, agreed with planning | Cost, approved by |
|---|---|---|---|---|---|

### 3. Check-out log (shared tools)

| Item | Taken by | Qualified? | Out | Due back | Returned, condition | Damage or loss reported |
|---|---|---|---|---|---|---|

### 4. Breakdown record

| Field | Entry |
|---|---|
| Item, time found, found by | |
| Made safe and labelled OUT OF USE by | |
| Work stopped, minutes lost | |
| Could it have affected product already made? (ask Quality) | |
| Cause, repair, cost, returned to use by (competent person) | |
| Change to the plan | |

### 5. Half-yearly review

Items lost or unused; repeat breakdowns; repair or replace; spares to hold; warranties about to end; items bought or built in-house against using an outside lab or hire. Each decision has an owner.

### 6. Open decisions and next actions

| # | Decision or action | Owner | What it unblocks | Status (OPEN, PENDING approval, DONE) |
|---|---|---|---|---|

## How an agent runs it

1. Build the register from purchase, asset and site lists. Ask each custodian to confirm by looking at the item.
2. **If prerequisites are missing.** Mark the interval or last check Unknown, treat the item as OVERDUE if the check is a safety or calibration one, and list the gap in section 6.
3. Each week, list DUE and OVERDUE items, ask planning for a slot and request the work from the approved contractor within authority.
4. For every overdue required check, tell the custodian and the planner that the item must not be used or booked.
5. After work, file the evidence and set the next date from the date it was done. For calibration, take both dates from Quality's record.

**What the agent may do alone.** Keep the register, calculate dates, remind, propose slots, draft purchase requests.

**What the agent may not do alone.** Service, test or return an item to use; extend an interval; approve spend; clear a person to use equipment. A competent person does the work and signs; Quality decides on affected product.

## Quality checklist

### Draft quality (a first draft must pass these)

- [ ] Every item has an owner company, a custodian and a place, including items at suppliers.
- [ ] Every interval has a source.
- [ ] Unknown safety and calibration dates show as OVERDUE.

### Adoption gates (before the register is relied on)

- [ ] Custodians confirmed items by sight.
- [ ] Quality agreed the calibration list and the competent person agreed the safety checks.
- [ ] Overdue items are labelled and removed from planning.

## Worked example

*Fictional example; Fernhill and all details are invented.*

Fernhill registers one leased van, a label printer, a battery tester and a step ladder. The battery tester has no record of a calibration, so it shows OVERDUE. The agent tells the operations assistant not to use it for goods-in checks and asks the Quality owner whether tablets checked with it need another look. The Quality owner orders a calibration and a recheck of one lot. The ladder has no inspection interval; the competent person sets one. The van service is booked on a day with no Setup Day visits.

| # | Decision or action | Owner | What it unblocks | Status |
|---|---|---|---|---|
| 1 | Calibrate the battery tester | Head of Product (Quality owner) | Using it at goods-in | OPEN |

## Common mistakes

- **Using an overdue tester "just for today".** Every result since the last good check is now in doubt.
- **Leaving out equipment held by suppliers.** You own it, so you track it.
- **Setting the next date from the due date, not the date done.**
