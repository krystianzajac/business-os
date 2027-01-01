# Commercial scorecard, economics and experiments

RevOps defines sources, denominators, currency, time zone, attribution window, cohort and refresh frequency. Never silently mix booked revenue with recognised revenue, gross and net sales, tax-inclusive and exclusive amounts, leads and contacts, or organic and paid. Mark missing data and uncertainty; reconcile with finance. Report current, prior period, target, trend and confidence, with action owner.

| Metric | Definition / caveat |
|---|---|
| Incremental revenue / contribution | incremental net revenue minus relevant variable fulfilment, transaction, returns and acquisition costs for contribution; compare valid control where possible |
| CAC | acquisition cost / new acquired customers for defined cohort; distinguish paid media CAC and fully loaded CAC |
| LTV | estimated cohort contribution over defined lifetime, with assumptions/churn; avoid extrapolating immature cohorts as facts |
| Payback | time to recover CAC from realised or modelled contribution; state basis |
| Funnel conversion | unique eligible entrants progressing to next defined stage / eligible entrants; align cohorts and time windows |
| B2B pipeline | sum of qualified open opportunity values; weighted forecast uses documented calibrated probabilities, not guaranteed revenue |
| ARR/MRR | recurring revenue using approved finance definition; exclude one-offs; distinguish bookings from run-rate |
| ROAS | attributed net revenue / ad spend; not proof of incremental profit |
| Retention / repeat | retained cohort / eligible starting cohort, over defined window; monitor refunds, cancellations and churn |
| Experience and risk | complaint, unsubscribe, bounce, refund, defect, suppression and wrong-account rates, severity and absolute incident counts |
| Operating health | SLA compliance, backlog age, cost per accepted output, first-pass yield, repeat defects, human intervention minutes, agent/tool cost |

Choose 1-3 primary outcomes for the business-model pack; channel proxies (engagement, impressions, CTR, traffic, ranking) diagnose bottlenecks, not primary success. Monitor sales handover quality and time to action; track cancellations, churn and support load so growth isn't achieved at customer expense. Track campaign IDs, UTM taxonomy, events and CRM source; obtain required permissions before tracking. Platform-reported conversions overlap; deduplicate first-party events and disclose limitations.

## Advertising brake
**Before the first paid launch, the owner sets the freeze limit:** how many days running advertising may go on during a freeze. Suggestion, not a rule: 7 days. It is kept in the approval registry. Without it, no paid launch and no increase.

Use it before any increase in advertising, and at each weekly review. It covers all advertising together; the cost ceiling in ROUTES/paid-campaign.md covers one campaign.

1. **Finance supplies the costs, or the owner where there is no Finance function.** For a closed period: net sales (after discounts, refunds and sales tax) and every cost that rises with a sale, which are goods or service, delivery, payment fees and the handling of returns (the refunds are already out of net sales). Whoever supplies them also gives the source of each cost and the last day the figures are good for. The hand-off goes through FORMS/RECORDS.md. Nobody in GTM estimates a missing cost.
2. **Work out the margin.** Margin before advertising = (net sales - those costs) / net sales.
3. **Take off the profit floor.** It is the share of net sales to keep after advertising: *owner decides*. Sales needed per 1 spent = 1 / (margin - floor). With a floor of 0 that is break-even, before fixed costs.
4. **Compare twice.** The total: net sales / advertising spend. The last extra spend: extra net sales / extra spend against a comparable period of the same length. If spend did not rise, compare only the total. Before any advertising has run there is nothing to compare: the first test runs under its own caps and cost ceiling.

| Result | What happens |
|---|---|
| A cost is missing, the figures are out of date or the floor or freeze limit is not set | **Freeze.** Show no figure. No increase, no new campaign and no moving of budget. Stops and cuts stay allowed. Ask Finance or the owner. Record the day the freeze began. Running spend stays within its approved caps until the freeze limit. Then tell the owner and propose a pause, or pause at once if the owner approved that in advance |
| The total is below the need | No increase. Propose a cut |
| The total is enough, but the last extra spend is not | No increase. Propose going back to the spend before it |
| Both are enough | An increase may be proposed. It still needs its own approval and caps |

The total also counts sales that advertising did not cause, so passing does not prove that advertising pays. Where a holdout exists, use its extra sales. A business that earns its money back over months counts only the margin collected within the period that the owner has approved, never a forecast lifetime value.

**Worked example** (an invented shop). Finance: net sales of 20,000; goods 9,000, delivery 2,000, payment fees 600, returns 400. Costs are 12,000, so the margin is 8,000 / 20,000 = 40%. The owner's floor is 10%. Each 1 spent must bring 1 / 0.30 = 3.33 in sales.

| | Month 1 | Month 2 | Extra |
|---|---|---|---|
| Advertising | 4,000 | 5,000 | 1,000 |
| Net sales | 20,000 | 22,000 | 2,000 |
| Sales per 1 spent | 5.00 | 4.40 | 2.00 |
| Left after advertising, at 40% | 4,000 | 3,800 | -200 |

The total of 4.40 looks healthy. The last 1,000 brought only 2.00 and lost 200, so there is no increase, and the proposal is to go back to 4,000.

Run the check `ad_brake` in [ROUTE_ADDITIONS.md](ROUTE_ADDITIONS.md). It does this arithmetic and freezes in the same cases.

## Tracking proof

A result passes three states. Count only the third.

1. **Fired:** the page or app tried to send the event.
2. **Arrived:** the measuring tool received it.
3. **Matched:** it belongs to a real order, booking or enquiry in the business's own record. This is the number you report.

Before launch, and again after every change to the site, form or tag: send one marked test through as a customer would, without real personal data, find it at the other end, and take it out of the figures. Run `tracking` in [ROUTE_ADDITIONS.md](ROUTE_ADDITIONS.md).

## Weekly check of paid accounts

Each campaign gets one result. The first row that fits wins. The cost ceiling and stop rules come first: above them, the result is **Pause** and you report it.

| Result | When | What may happen |
|---|---|---|
| **Fix** | Tracking is not proven, or the landing page does not work | Repair it. Judge nothing until it is proven again |
| **Hold** | The advertising brake froze spending, or there is too little data: fewer than 20 matched results or 7 days | Change nothing |
| **Investigate** | Cost per result rose or fell by more than 30% and nobody knows why | Find the cause. Change nothing yet |
| **Test** | Everything else | Propose one change, with its own approval |

The three numbers are our starting point, not measured; the owner confirms them. **No result here raises spending.** Only the advertising brake lets an increase be proposed. Run `paid_weekly` in [ROUTE_ADDITIONS.md](ROUTE_ADDITIONS.md).

## Experiment protocol
Register hypothesis, segment, intended causal mechanism, primary metric, guardrails, baseline, design (randomised A/B or holdout when feasible), sample size or minimum useful effect rationale, duration, allocation, spend and stopping rules before launch. Randomise at appropriate level; prevent overlapping tests from contaminating cohorts; check instrumentation and sample imbalance. Do not stop on favourable noise or present before/after as causal. Low sample B2B: qualitative evidence and directional estimates, label uncertainty; use matched cohorts where appropriate. Stop immediately on safety, complaint, spend or capacity guardrail. At end: record results and intervals where available, data limitations, costs, decision (scale, iterate, stop, inconclusive), follow-up owner. Scaling must remain within approved authority; no budget increase based solely on a single promising signal.

## Reporting
Daily: exceptions, cash/spend exposure, customer follow-ups, critical goal progress. Weekly: outcomes vs target, funnel bottleneck, experiment decisions, next-week bets, top risks, decisions needed; include agent operating cost and human time. Monthly: unit economics, channel cohorts, forecast ranges, capacity, data quality and resource proposals. Archive metric definitions and dashboard versions; preserve immutable raw evidence where lawfully retained.

## Anti-Goodhart and evidence quality
For every goal pair primary outcomes with counter-metrics (incremental contribution, quality, customer harm, cancellations, fulfilment load, data freshness). RevOps, not the campaign author, reconciles raw platform/CRM events to finance and independently maintains metric definitions. Record corrections rather than overwrite inconvenient history. No promotion, bonus, budget change or scaling based solely on self-reported activity, attributed conversions, forecast or proxy improvement. Compare incremental benefit after discounts, refunds, fulfilment, channel, agent/tool and human marginal costs as appropriate; explicitly distinguish fully loaded profitability from contribution. Monitor delayed cohorts and adverse selection. When baseline, attribution or source integrity is unknown, label the result inconclusive and fix measurement; do not invent a target achievement.

Pre-register experiment analysis and decision rule, including minimum useful effect, guardrail thresholds, sample and exposure caps, and how repeated looks/multiple comparisons are handled. Record null and negative outcomes, exclusions, seasonality, sample ratio issues, holdout contamination and changed offer. Do not change primary metric after seeing results; exploratory analysis must be labelled. Scale only after independent review of evidence, operational capacity, downside scenarios and existing authorised caps; use staged ramps and rollback criteria, including delayed refund/churn checks.
