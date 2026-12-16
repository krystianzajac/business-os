# Recurring-spend envelope - owner-approved project record

**Do not treat this Markdown template, agent signature or agent-written JSON as budget authorisation.** This is the information the lead must collect for an owner-authenticated, protected budget. The actual authorised values live in the chosen protected system, and the provider enforces its own metered-product hard cap where supported.

| Property | Record |
|---|---|
| Project / billing account | [authoritative link] |
| Budget issuer / approval ID / effective and expiry dates | [authenticated owner reference] |
| Currency / cycle boundaries | [e.g. GBP, 1st to 1st] |
| Existing subscription inclusions / usage allowance | [provider plan and reset date] |
| Metered services, with actual billing source per service | [all CI, cloud, model APIs, storage, egress, email/SMS, monitoring] |
| Each workflow's event triggers, runner types, jobs, matrix legs, retries, schedules | [source-linked inventory] |
| Estimated total gross billable job-minutes and price per full run | [measured duration x current listed rates] |
| Actual runs in previous 7/30 days, reruns, cancellations | [read-only provider-derived counts] |
| Base recurring cost and incremental proposal (run/week/cycle) | [amount + assumptions + evidence] |
| Approved billing-cycle cap and weekly trigger ceiling | [protected budget values] |
| Warning thresholds, forecast alert, emergency reserved budget | [specified values] |
| Provider hard stop and independent observer | [verified settings and read permissions] |
| Self-hosted option: hardware, maintenance, availability, OS isolation, data risk | [evidence, not merely $0] |
| Missing source / cap exhaustion response | [no new chargeable work; preserve required checks; block unsafe release] |

## Change discipline

For any new paid service or CI runner/shard/trigger/matrix change, calculate marginal billed minutes **per event** and multiply by the observed event rate, including `pull_request`, `push`, `merge_group`, reruns and schedules. Include storage retention, API, cloud and other external charges. Note exact assumptions and confidence. Compare with the authenticated standing budget; proceed unattended **only** within it. New recurring spend beyond the envelope is one owner exception, not automatic approval from a test result or agent message.

## Operational monitoring

Collect billed cost and usage from a read-only provider source at least daily; collect run counts often enough to spot spikes, with a weekly owner summary showing actual charges, trend, forecast, and thresholds. Validate data completeness and alert on a missing service, no billing visibility, disabled cap, uncosted job or unusual run frequency. The starter `cost_probe.py` checks a normalised snapshot but **does not independently retrieve billing or enforce a hard cap**. Verify the collector's identity and the provider budget before marking `SPEND_ENFORCED`.

## Security and continuity

Do not stop/skip a necessary T1 check merely because it is expensive; use an authorised low-cost alternative or leave the release blocked. Protect runner and billing identities from the coding agents, especially on self-hosted Macs. Budget exhaustion can halt release automation: report that transparently, and use a separately authorised emergency reserve if one exists.
