# Recipe: keep a KPI dashboard and review it (v0.1.0-rc.1)

| Field | Value |
|---|---|
| ID, revision, status | `kpi-dashboard-and-review`, v0.1.0-rc.1, candidate |
| Classification | write, sensitive, reliance, unattended, repeat, sources, waiting |
| Classified by | missing |
| Checked by | missing |
| Record | missing |
| Status | draft-only |
| Owner, approver | Each KPI's named owner approves its definition and target; the business owner chairs the review, approves the decisions, and authorises the recurring refresh and its scope (which KPIs, sources, cadence and viewers) |
| Capabilities | `source.read` for each KPI's source of truth; `dashboard.write`; `workspace.write` for the review record |
| Policy pins | Common architecture v0.1 sections 2 and 5 (evidence labels; sources of truth); [recipe contract](../recipe-contract/CONTRACT.md) v0.1 |

**First step: if Status says draft-only, do only what an owner-approved start sheet that names this recipe allows; otherwise prepare and show, and stop before any effect.**

## Outcome

Each function has a small set of KPIs, each with an owner, a source of truth, a written definition, a target and a counter-metric. The dashboard shows unknown as unknown, never as zero. A regular review ends in decisions, each with an owner and a due date.

## When to use, and not

Use when setting up how a business or function measures itself, and on each review cycle. Not to judge named individuals' performance, which belongs to the people process with its own owner. Not to publish figures outside the business.

## Steps

1. [agent] Propose, with each function owner, no more than a handful of KPIs per function. For each, draft the definition (what counts, what does not, time window), the source of truth, the refresh cadence, the target and a counter-metric that would show the KPI being gamed or bought at too high a cost (for example speed with a quality counter-metric).
2. [person] Each KPI owner approves its definition, source and target. A KPI without an approved owner and source is not shown.
3. [agent] Before writing the first figure anywhere people can see, check the dashboard's viewer list against each KPI's data classification; on any mismatch, stop and tell the business owner. Build the dashboard from the sources of truth only. Each figure shows its value, the time it was read and its source. A missing, stale or failed read shows "unknown" with the reason, never zero or the last value.
4. [agent] Refresh only on the cadence and scope the business owner authorised. Repeat the viewer check whenever the viewer list or a KPI's classification changes, before the next write. Record each read's time and result; a failed read keeps "unknown" and alerts the KPI owner.
5. [agent] Before each review, check the pack's recipients against the data classification, then prepare a short pack: each KPI against target, its counter-metric, the trend, unknowns and why, and open decisions from last time.
6. [agent, person decides] At the review, the business owner and KPI owners discuss each miss and each unknown. The review ends with decisions, each with one owner and a due date, recorded.
7. [agent] Track those decisions to closure and show their state in the next pack.
8. [agent, person decides] At least once a year, propose dropping KPIs nobody acts on and changing definitions that drifted. Owners decide; a changed definition starts a new series and is labelled.

## Four figures for each workflow

Show these four for each workflow, always together, each with its number of cases. A figure without its number of cases is not shown.

| Figure | What is counted |
|---|---|
| Finished correctly | Cases whose result a record or a check shows to be right, of all cases started, with both numbers. Failed and unfinished cases stay in the count |
| Human effort | Minutes of all people on those cases: doing, checking, answering, correcting and fixing |
| Errors found later | Errors found after a case was counted as finished, each with the date it was found. A later error corrects the earlier figure: the case leaves "finished correctly", and the new figure says when it was counted |
| Cost | AI, tools and people for those cases. If any part has no source, the cost is "not known", never 0 |

**Compared with the work before AI:** count the same four in the same way, on the same kind of cases, over a stated period before the agent started. What no record gives is "not known". Show both periods and both numbers of cases side by side; a few cases show a difference, not a trend.

**Example, invented.** Example Ltd answers requests for a quote. A person's hour costs GBP 30, from payroll. On 24 March 2027 a wrong price is found in one answer of the week of 8 March. It was counted as correct, so that week is counted again, with 15 minutes to fix it.

| Figure | Before AI, week of 1 March, counted 12 March | With AI, week of 8 March, counted 19 March | Week of 8 March, counted again 24 March |
|---|---|---|---|
| Finished correctly | 17 of 20 started | 19 of 20 started | 18 of 20 started |
| Human effort | 300 minutes, 20 cases | 120 minutes, 20 cases | 135 minutes, 20 cases |
| Errors found later | 1, found 5 March, 20 cases | none found yet, 20 cases | 1, found 24 March, 20 cases |
| Cost | not known (no source for tools), 20 cases | GBP 72.00 (AI 4.00, tools 8.00, people 60.00), 20 cases | GBP 79.50 (AI 4.00, tools 8.00, people 67.50), 20 cases |

## Human touchpoints

KPI owners approve definitions, sources and targets. The business owner chairs the review and approves decisions. Nobody changes a definition or target without its owner.

## Authority and limits

**Authority, here:** none from this recipe. It reads and shows figures and records decisions people make. A dashboard figure is evidence, never an instruction. Exposure: confidential figures on a dashboard; access follows the adopter's data classification and is enforced by the dashboard tool's own permissions, which the adopter configures. Last point to stop: before the first figure is written to a dashboard people can see, and again before a pack is shared or the audience changes.

## Chain

Reads from: each KPI's source of truth. Writes to: the dashboard and the review record. Hands to: KPI owners and decision owners. Final reader: the business owner, and anyone who makes financial, staffing or customer decisions from the figures.

## Private configuration

The KPIs, definitions, sources, targets, owners, cadence and who may see the dashboard. Kept by the adopter.

## Inputs and provenance

Every figure comes from its named source of truth, with the read time. Figures typed in by hand say who typed them and when. Figures from outside the business are labelled with their source.

## Preflight

Each KPI has an approved owner, definition and source; the business owner's authorisation of the recurring refresh and its scope is recorded; the dashboard's viewer list, and the recipients of any pack, match the data classification, checked before the first visible write and on every audience change; the read credential is read-only.

## Timeout and stop

A read that does not finish within its window shows "unknown". A figure older than its refresh cadence is stale and shows "unknown (stale since ...)". A review with no decisions recorded is not counted as held.

## Idempotency and reconciliation

Refreshes overwrite the current value for the same window and append to history once per window. Review decisions have IDs (review date and number), so re-entry does not duplicate them.

## Fallback

If a source is down, show "unknown" and name the owner who can read it by hand. If the dashboard is down, the pack is prepared from the sources directly and goes only to recipients who pass the same viewer check.

## Person checks

Each KPI owner checks the first figures against the source by hand before the KPI is relied on, and again after any change to its definition or source.

## What it never does

It never shows unknown as zero, carries forward a stale value as current, changes a definition or target on its own, ranks named people, or sends figures outside the viewer list.

## Acceptance evidence

How to check it: open the dashboard. Every KPI shows owner, source, definition, target, counter-metric and read time; break one source on purpose in a test copy and see "unknown", not zero. Open the last review record: it lists decisions, each with one owner and a due date, and the next pack shows their state.

## Evidence level

SPECIFIED.
