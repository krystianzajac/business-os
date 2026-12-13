# Component and BOM review

Use when choosing parts for a new revision, every half-year for live products, and when a maker announces a change or end of life.

## Inputs and evidence

The released parts list with revision, maker lifecycle notices, datasheets, current quotes with date and volume, compliance declarations, and field failure data.

## When to use another route

Use the revision and change notice (H10) to carry out a substitution. Operations places orders and manages stock.

## How an agent runs it

**Prerequisites.** Get the exact parts list revision and quotes less than the age Finance accepts. Never use a price without its date and volume.

1. Check each critical part for lifecycle, second source, operating margin, lead time, declarations and price. Start with the most costly and the hardest to replace.
2. Rebuild the total cost from the lines and compare it with the last review and the target. Explain each change.
3. For each risk or saving, give the options with requalification cost, tests and certificate effect. Recommend one.

## Working copy

Copy this section to the private record. For unavailable facts or decisions, enter **Unknown**, identify what was checked and record who will obtain the evidence, the next action and its due date. Hold the affected action until its gate is met.

Parts list [ID, revision]. Product revision [rev]. Volume used [n a year]. Review date [date]. Last review [date, total].

| Part and function | Lifecycle: active, not for new designs, end of life; source, date | Second source, tested? | Margin at worst case | Lead time | Declarations | Unit price, volume, date |
|---|---|---|---|---|---|---|
| [ref] | [state] | [part, yes/no] | [%] | [weeks] | [held, missing] | [price] |

| Cost | Last review | Now | Reason for change |
|---|---:|---:|---|
| Parts | [n] | [n] | [reason] |
| Assembly and test | [n] | [n] | [reason] |
| Total against target | [n / n] | [n / n] | [gap] |

| Risk or saving | Options | One-off cost and tests | Yearly effect | Certificate effect, who confirmed | Recommendation |
|---|---|---|---|---|---|
| [item] | [options] | [n, tests] | [n] | [effect] | [choice, owner, date] |

| Open decision or Unknown | Owner to resolve | Next action and due date | What waits |
|---|---|---|---|
| [specific gap] | [role or named person] | [source to check and date] | [affected decision] |

## Worked example

Fictional Merefield case: the job beacon, a small battery button that marks a job step done.

| Field | Example |
|---|---|
| Basis | Parts list BL-2 revision C, volume 5,000 a year, quotes from week 20. |
| Radio module | Maker's notice: not for new designs, last order in 18 months. No tested second source. Highest risk. |
| Battery holder | Active. Second source tested on revision C. |
| Cost | Parts 7.40, assembly and test 4.10, total 11.50 units against a target of 12.00. Last review 11.20: up 0.30 because of the module price. |
| Saving offered | A cheaper charger part saves 0.12 a unit, 600 a year. Repeating safety and battery tests costs 4,000. It pays back in 6.7 years, longer than the design will be sold. Rejected. |
| Recommendation | Start a module replacement now: 18 months covers one design, one certification and one spare attempt. |

**Open decision.** The compliance owner states by week 24 which tests a new radio module needs. The replacement budget waits for that.

## Draft quality checklist

Score one point for each item visible in the draft and cite its row. An owner-supplied fact may be **Unknown** with a named follow-up and date. A missing calculation, decision rule or follow-up fails the relevant item. Record the score out of five separately from gate status.

- [ ] Critical parts show lifecycle state with source and date.
- [ ] Parts with no tested second source are visible and ranked.
- [ ] The total is the sum of its lines, with volume and quote date, compared with target and last review.
- [ ] Each saving includes the cost of testing and certification.
- [ ] Each risk has a recommendation, owner and date; nothing is substituted here.

## Adoption gates

Engineering approves technical changes, the compliance owner their certificate effect and Finance any spend. Record each gate as pending, held or met with a dated source and owner. A draft score cannot authorise execution.

Example disposition: replace the radio module. Leave the charger part alone.
