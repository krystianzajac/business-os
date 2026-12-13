# Product health review

Use monthly for live products. It shows whether each product earns its place and which question needs work, on one page.

## Inputs and evidence

Telemetry, installed-base and return records, CX case themes, Finance's revenue and cost by product, the launch forecast, the competitor watch and Quality records.

## When to use another route

Use the post-launch review for one cohort's outcome or a retirement decision. Use the incident route for current harm.

## How an agent runs it

**Prerequisites.** Find last month's review and each metric's definition. Check source coverage: silent devices and missing segments are Unknown, not zero or healthy.

1. Fill the table from named sources. Show numerator, denominator, period and coverage, and compare with the forecast made at launch.
2. For devices, count the fleet by revision, age and operating time against expected field life. For AI models we own, check the owner, last evaluation and retraining date.
3. Write at most three findings, each with a decision or a request marked for the owner. Close last month's actions.

## Working copy

Copy this section to the private record. For unavailable facts or decisions, enter **Unknown**, identify what was checked and record who will obtain the evidence, the next action and its due date. Hold the affected action until its gate is met.

Period [month]. Products [list]. Data coverage [share reporting, gaps].

| Measure, per product and segment | Result with numerator and denominator | Forecast or target | Source and date | Reading |
|---|---|---|---|---|
| Uptake | [n / eligible] | [forecast] | [source] | [above, on, below] |
| Active use and retention | [n / mature cohort] | [target] | [source] | [reading] |
| Customer outcome | [n / eligible] | [target] | [source] | [reading] |
| Revenue share, unit cost trend | [from Finance] | [target] | [source] | [reading] |
| Cases and returns per 100 in use, top reason | [n / fleet] | [limit] | [source] | [reading] |
| Accessibility or segment left behind | [finding] | [commitment] | [source] | [reading] |

| Device revision | In field | Reporting | Median age | Operating time, median and highest | Expected field life | Action |
|---|---:|---:|---|---|---|---|
| [rev] | [n] | [n] | [months] | [hours] | [stated, basis] | [action] |

| AI model we own | Owner | Last evaluated and result | Retraining trigger or date | Fallback |
|---|---|---|---|---|
| [model, version] | [role] | [date, score] | [rule] | [behaviour] |

| Finding | Decision or request | Owner and date |
|---|---|---|
| [finding] | [decision] | [owner, date] |

| Open decision or Unknown | Owner to resolve | Next action and due date | What waits |
|---|---|---|---|
| [specific gap] | [role or named person] | [source to check and date] | [affected decision] |

## Worked example

Fictional Merefield case: the job beacon, a small battery button that marks a job step done.

| Field | Example |
|---|---|
| Uptake by segment | Depot teams 90 of 300 eligible (30%) against a forecast of 25%: above. Field teams 20 of 200 (10%) against 25%: below. The total, 110 of 500 (22%), hides both. |
| Fleet | Revision C: 480 in the field, 432 reporting (90%). Median age 7 months. The other 48 are Unknown, not healthy. |
| Field life | Stated 36 months at 20 presses a day. The busiest reporting units average 60 presses a day, three times that basis. Battery life for them is Unknown. |
| Cases | 12 cases per 480 in the field, 2.5 per 100. Top reason: pairing after a phone change. |
| Model | The step-suggestion model is owned by the data lead. Last evaluated 5 months ago; the owner's rule is every 3. Overdue. |
| Findings | One: why field teams do not adopt, request FR-31. Two: check battery wear on heavy units. Three: evaluate the model this week. |

**Open decision.** CX contacts a permitted sample of owners of the 48 silent devices by month end. Fleet health stays Unknown for them.

## Draft quality checklist

Score one point for each item visible in the draft and cite its row. An owner-supplied fact may be **Unknown** with a named follow-up and date. A missing calculation, decision rule or follow-up fails the relevant item. Record the score out of five separately from gate status.

- [ ] Every result shows numerator, denominator, period and source, split by segment where it matters.
- [ ] Silent devices and missing data are counted and shown as Unknown.
- [ ] Uptake is compared with the forecast made at launch, not a later one.
- [ ] Fleet age, operating time and stated field life appear for devices, or not applicable is justified.
- [ ] At most three findings, each with a decision, owner and date, and last month's actions are closed or carried.

## Adoption gates

Finance confirms money figures and Quality confirms safety readings before the review is shared. Record each gate as pending, held or met with a dated source and owner. A draft score cannot authorise execution.

Example disposition: investigate field-team uptake. The healthy total is not a reason to skip it.
