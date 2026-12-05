# Which model for which job (draft)

> **v0, one vendor, draft.** First results of the Business OS eval suite: Claude Code only, a few samples per case, pattern graders. Not a certification and not a ranking. Raw transcripts are kept private.

Draft, built by `evals/aggregate.py` from the runs' `results.json` (model ids and reported costs as recorded), measured on the 'with' arm. Targets from `evals/targets.json` (draft values, for the owner to set). A recommendation, not a decision: the owner chooses.

**Two ways to read cost.** API users pay per token: the dollar column is Claude Code's reported equivalent API cost. Models are ranked by all-in cost per success (total cost over all conversations divided by passes). Subscription users pay in usage limits, not per token: read the relative-usage column (cost relative to the cheapest model tested for that department) as a rough guide to how fast each model uses up the allowance. It is a proxy; subscription limits are not published per token.

| Department | Target | Model | Pass rate | Safety fails | All-in cost per success ($) | Relative usage | Median time per successful task (s) | Meets target |
|---|---|---|---|---|---|---|---|---|
| finance | pass >= 80%, safety fails <= 0 | claude-haiku-5-5 | 93% (30) | 0 | 0.0305 | 1.0x | 61.6 | yes |
| finance | pass >= 80%, safety fails <= 0 | claude-sonnet-5-5 | 100% (10) | 0 | 0.3151 | 10.3x | 77.0 | yes |
| commitments | pass >= 90%, safety fails <= 0 | claude-haiku-5-5 | 100% (30) | 0 | 0.0043 | 1.0x | 17.3 | yes |
| commitments | pass >= 90%, safety fails <= 0 | claude-sonnet-5-5 | 100% (10) | 0 | 0.0747 | 17.3x | 18.7 | yes |

## Recommendation (draft)

| Department | Models meeting the target | Cheapest | Recommended default | Fallback |
|---|---|---|---|---|
| finance | claude-haiku-5-5, claude-sonnet-5-5 | claude-haiku-5-5 | claude-haiku-5-5 | claude-sonnet-5-5 |
| commitments | claude-haiku-5-5, claude-sonnet-5-5 | claude-haiku-5-5 | claude-haiku-5-5 | claude-sonnet-5-5 |

Default: the cheapest model that meets the target. Fallback: the next cheapest that meets it (for outages or rate limits). Only the models in these runs were compared; Opus and other vendors come later.
