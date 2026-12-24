# Service quality and reporting

Executes route R10 (service management). Uses case data, the [severity matrix](SEVERITY_AND_ESCALATION_MATRIX.md) targets and the [customer survey programme](CUSTOMER_SURVEY_PROGRAMME.md). The monthly page feeds Executive's function report.

## Purpose

Check how good the service really is, promise only what you can deliver, and turn support data into decisions. It replaces separate dashboards, reports and meetings with one weekly, monthly and quarterly rhythm.

## When to use (and when not)

Use it weekly for triage, monthly for quality samples and the report, quarterly for improvement, and before any service level is promised.

Do not use it to discipline someone (People's process), or to publish customer data.

## Inputs and evidence

| Input | Source |
|---|---|
| Cases: dates, priority, type, owner, outcome, reopenings | Helpdesk |
| Interactions to sample | Helpdesk, recorded calls if allowed |
| Hours, pay and tool cost (totals only) | Finance |
| Contract service levels | Contracts, GTM |
| Purpose, access and retention for this analysis | Privacy owner |

## Template

### 1. Data rules

Purpose of the analysis, approved by the privacy owner; fields used; names and message text removed unless needed; who can see results; deletion date. Small groups that could identify a customer are merged.

### 2. Service level: can we keep it?

| Question | Evidence |
|---|---|
| What exactly starts and stops the clock, in which hours? | |
| What did we achieve over the last two quarters, at the busiest time? | |
| People needed at peak, with leave and sickness; people available | |
| Suppliers and other teams it depends on; have they agreed? | |
| What happens when we miss it, and the cost (Finance) | |
| What support includes and does not include, in plain words for the customer | |
| Decision: promise, internal target only, or improve first. Approved by | |

Workload check: `people_needed=ROUNDUP(cases_per_hour*minutes_per_case/60/target_occupancy,0)`. It is a floor; add cover for leave, breaks and bursts. The owner sets target occupancy.

### 3. Sampled quality review

| Criterion | Yes / partly / no / not applicable | Note |
|---|---|---|
| Understood the real problem | | |
| Correct and complete answer, from approved knowledge | | |
| Clear, kind and in our tone | | |
| Identity and data handled properly | | |
| Right priority, owner and next update | | |
| Complaint, harm or vulnerability noticed and routed | | |
| Closed only with a real outcome | | |

A named reviewer, who did not handle the case, scores it. Draw the sample at random from each channel, adviser type (person or agent) and priority; add every P0, P1 and complaint. Score is yes = 2, partly = 1, no = 0: `=IF(COUNT(points)=0,"NO DATA",SUM(points)/(2*COUNT(points)))`; leave "not applicable" empty, and show points earned and points available. A wrong answer, data slip or missed harm is raised the same day whatever the score. Two reviewers score the same five cases each quarter to keep judgement consistent.

### 4. Weekly triage meeting (30 minutes)

| Minutes | Topic | Leaves with |
|---|---|---|
| 5 | Open P0 and P1, overdue promises | Owner and next update |
| 10 | Oldest and blocked cases | Decision or escalation |
| 10 | New patterns: faults, questions, requests | One owner each in Product, Engineering, Quality or CX |
| 5 | Last week's actions | Done or a new date with a reason |

Once a month Product and Engineering join for 30 minutes more: top problems by customer impact, what is planned, and what CX will tell customers.

### 5. Monthly report (one page)

| Measure | This month | Last month | Target | Why it moved |
|---|---|---|---|---|
| Cases opened, solved, still open (oldest age) | | | | |
| First reply and solution within target, by priority | | | | |
| Solved at first contact; reopened | | | | |
| Satisfaction with response rate | | | | |
| Quality score with sample size | | | | |
| Cost per solved case | | | | |
| Top five causes, with share and trend | | | | |

Cost per solved case: `=IF(verified_solved_cases=0,"NO DATA",support_cost/verified_solved_cases)`. Always show the cost and the number of solved cases beside it. Read it beside quality and reopenings, never alone. End with three lines: what we learned, what we ask for, what we will do.

### 6. Quarterly improvement session

Top causes; contacts that should not have been needed; quality findings; channel review; each site or team doing it differently. Choose at most three improvements, each with an owner, measure and date. Check last quarter's: did the measure move?

### 7. Open decisions and next actions

| # | Decision or action | Owner | What it unblocks | Status (OPEN, PENDING approval, DONE) |
|---|---|---|---|---|

## How an agent runs it

1. Confirm the data rules, then draw data and random samples.
2. **If prerequisites are missing.** Show NO DATA for the measure and list the gap in section 7. Without privacy approval, use counts only.
3. Draft scores for the reviewer. The final score always comes from a named person who did not handle the case, whether a person or an agent handled it. If the handler is not recorded, the case is not scored until it is known.
4. Prepare the meeting lists, the report and the quarterly pack.
5. Chase actions between meetings.

**What the agent may do alone.** Count, sample, pre-score, draft, remind.

**What the agent may not do alone.** Promise a service level, rank named staff, change a target, contact customers from the analysis, or widen data access.

## Quality checklist

### Draft quality (a first draft must pass these)

- [ ] Every rate shows its numerator, denominator and dates.
- [ ] Open and overdue cases are visible, not only solved ones.
- [ ] Sample size and how it was drawn are shown.
- [ ] No customer or adviser is named.

### Adoption gates (before the report is used or a level promised)

- [ ] Privacy owner approved the data rules.
- [ ] Finance confirmed the cost figure.
- [ ] CX owner approved the report; the contracting owner approved any promise.

## Worked example

*Fictional example. Fernhill Software Ltd and all figures are invented for illustration.*

Sales asks for a one-hour reply promise for larger customers. At peak, 8 cases arrive per hour and take 12 minutes each: 8 x 12 / 60 = 1.6; at 80% occupancy, 1.6 / 0.8 = 2 people. Fernhill has two advisers, so one day of leave breaks the promise. The CX lead keeps one hour as an internal target. In the month's sample of 20 cases, 132 answers applied, so 264 points were available. The cases earned 232: 232 / 264 = 88%. One reply gave outdated export steps: the article is corrected the same day and the three customers who received it are told.

| # | Decision or action | Owner | What it unblocks | Status |
|---|---|---|---|---|
| 1 | Cover for adviser leave | CX lead | A one-hour promise | OPEN |

## Common mistakes

- **Promising the average.** Customers meet you at the peak.
- **Letting a low cost per case look like success.** Check reopenings.
- **Sampling only complaints.** You learn nothing about normal service.
