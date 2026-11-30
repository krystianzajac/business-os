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

## Experiment protocol
Register hypothesis, segment, intended causal mechanism, primary metric, guardrails, baseline, design (randomised A/B or holdout when feasible), sample size or minimum useful effect rationale, duration, allocation, spend and stopping rules before launch. Randomise at appropriate level; prevent overlapping tests from contaminating cohorts; check instrumentation and sample imbalance. Do not stop on favourable noise or present before/after as causal. Low sample B2B: qualitative evidence and directional estimates, label uncertainty; use matched cohorts where appropriate. Stop immediately on safety, complaint, spend or capacity guardrail. At end: record results and intervals where available, data limitations, costs, decision (scale, iterate, stop, inconclusive), follow-up owner. Scaling must remain within approved authority; no budget increase based solely on a single promising signal.

## Reporting
Daily: exceptions, cash/spend exposure, customer follow-ups, critical goal progress. Weekly: outcomes vs target, funnel bottleneck, experiment decisions, next-week bets, top risks, decisions needed; include agent operating cost and human time. Monthly: unit economics, channel cohorts, forecast ranges, capacity, data quality and resource proposals. Archive metric definitions and dashboard versions; preserve immutable raw evidence where lawfully retained.

## Anti-Goodhart and evidence quality
For every goal pair primary outcomes with counter-metrics (incremental contribution, quality, customer harm, cancellations, fulfilment load, data freshness). RevOps, not the campaign author, reconciles raw platform/CRM events to finance and independently maintains metric definitions. Record corrections rather than overwrite inconvenient history. No promotion, bonus, budget change or scaling based solely on self-reported activity, attributed conversions, forecast or proxy improvement. Compare incremental benefit after discounts, refunds, fulfilment, channel, agent/tool and human marginal costs as appropriate; explicitly distinguish fully loaded profitability from contribution. Monitor delayed cohorts and adverse selection. When baseline, attribution or source integrity is unknown, label the result inconclusive and fix measurement; do not invent a target achievement.

Pre-register experiment analysis and decision rule, including minimum useful effect, guardrail thresholds, sample and exposure caps, and how repeated looks/multiple comparisons are handled. Record null and negative outcomes, exclusions, seasonality, sample ratio issues, holdout contamination and changed offer. Do not change primary metric after seeing results; exploratory analysis must be labelled. Scale only after independent review of evidence, operational capacity, downside scenarios and existing authorised caps; use staged ramps and rollback criteria, including delayed refund/churn checks.
