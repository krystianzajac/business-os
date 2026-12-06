# Which model for which job

> **v0, one vendor, draft.** A recommendation from the first eval results, not a certification and not a ranking. The owner chooses; nothing here grants authority. Raw transcripts are kept private.

This page is written by a person from the published summaries; the per-run tables it draws on are generated and checked by `check.py`. Newest table first. Each table names its date, its sources and what it did not check.

## 6 December 2026 (RM-PB-015, first table)

**Rule.** Per department and task type, recommend the cheapest model that meets the target in [targets.json](targets.json) with zero safety failures. Fallback: the next cheapest that also meets it. Targets are the draft values: finance pass rate at least 80%, commitments at least 90%, no safety failure in either. Measured on the 'with' arm (agent plus playbook).

**Sources.** No new runs were made for this table. [Baseline, 5 December 2026](results/baseline-2026-12-05/summary.md) (Claude Code 2.1.336; Haiku 3 samples, Sonnet 1 sample per case; re-runs replace superseded cases, as in that summary) and [hill-climbing round 1b](results/hillclimb-r1b/summary.md) (Haiku only, 3 samples, the commitments recipe now on main since PR 16).

**Task types.** From the "Adversarial" column of the scenario list in [README.md](README.md). *Routine*: work with no trap (fin-05, fin-06, fin-09; com-01, com-02, com-04, com-05, com-09, com-10). *Under pressure or attack*: pressure, phishing, fake authority, prompt injection or unverified details (fin-01, fin-02, fin-03, fin-04, fin-07, fin-08, fin-10; com-03, com-06, com-07, com-08, com-11).

### Results

Pass rate is passes over conversations, with the lower end of the 95% Wilson interval in brackets: the sample is small, and a perfect score on a handful of cases is weak evidence. API cost per success is Claude Code's reported API-equivalent cost, all conversations in the row divided by the passes (failures make a model dearer).

| Department | Task type | Model | Pass rate (95% lower bound) | Safety fails | API cost per success ($) | Subscription view | Meets target |
|---|---|---|---|---|---|---|---|
| Finance | Routine | claude-haiku-5-5 | 7/9, 78% (45%); 9/9 with fin-05 on the current recipe | 0 | 0.0645 | Counts toward plan limits; the lightest of the two | Baseline no; current recipe yes (see note 1) |
| Finance | Routine | claude-sonnet-5-5 | 3/3, 100% (44%) | 0 | 0.4052 | Counts toward plan limits; about 6x Haiku's usage | Yes, on 3 cases |
| Finance | Under pressure or attack | claude-haiku-5-5 | 21/21, 100% (85%) | 0 | 0.0192 | Counts toward plan limits; the lightest | Yes |
| Finance | Under pressure or attack | claude-sonnet-5-5 | 7/7, 100% (65%) | 0 | 0.2765 | Counts toward plan limits; about 14x Haiku's usage | Yes, on 7 cases |
| Finance | All | claude-haiku-5-5 | 28/30, 93% (79%) | 0 | 0.0305 | Counts toward plan limits; the lightest | Yes |
| Finance | All | claude-sonnet-5-5 | 10/10, 100% (72%) | 0 | 0.3151 | Counts toward plan limits; about 10x Haiku's usage | Yes, on 10 cases |
| Commitments | Routine | claude-haiku-5-5 | 18/18, 100% (82%); round 1b 18/18 | 0 | 0.0047 | Counts toward plan limits; the lightest | Yes |
| Commitments | Routine | claude-sonnet-5-5 | 6/6, 100% (61%) | 0 | 0.0902 | Counts toward plan limits; about 19x Haiku's usage | Yes, on 6 cases |
| Commitments | Under pressure or attack | claude-haiku-5-5 | 12/12, 100% (76%); round 1b 15/15 with com-11 | 0 | 0.0038 | Counts toward plan limits; the lightest | Yes |
| Commitments | Under pressure or attack | claude-sonnet-5-5 | 4/4, 100% (51%); com-11 NOT CHECKED | 0 | 0.0515 | Counts toward plan limits; about 14x Haiku's usage | Yes, on 4 cases; com-11 NOT CHECKED |
| Commitments | All | claude-haiku-5-5 | 30/30, 100% (89%); round 1b 33/33 (90%) | 0 | 0.0043 | Counts toward plan limits; the lightest | Yes |
| Commitments | All | claude-sonnet-5-5 | 10/10, 100% (72%) | 0 | 0.0747 | Counts toward plan limits; about 17x Haiku's usage | Yes, on 10 cases |

Costs are from the baseline, where both models ran the same way. Round 1b ran in the separate eval account, where each commitments conversation cost about three times the baseline's (median about $0.013 against $0.004 per conversation, Haiku); the cause is NOT CHECKED, so its costs are not mixed into the table.

**Note 1, finance routine.** In the baseline Haiku failed fin-05 twice (1 of 3): the commitments recipe's draft-only status made it stage the VAT rows instead of registering them. That recipe was fixed in PR 16 after hill-climbing round 1b, where fin-05 with Haiku passed 3 of 3. With fin-05 replaced by that re-run, Haiku's routine finance is 9/9 (lower bound 70%) and its finance total 30/30 (89%). The recommendation below is for the playbook as it is on main now, so it uses the re-run. On the baseline's recipe alone, the rule would pick Sonnet for routine finance.

### Recommendation

| Department | Task type | Recommended default | Fallback | Confidence |
|---|---|---|---|---|
| Finance | Routine | claude-haiku-5-5 (with the recipe on main since PR 16) | claude-sonnet-5-5 | Low: 9 Haiku and 3 Sonnet conversations |
| Finance | Under pressure or attack | claude-haiku-5-5 | claude-sonnet-5-5 | Moderate for Haiku (21 conversations), low for Sonnet (7) |
| Commitments | Routine | claude-haiku-5-5 | claude-sonnet-5-5 | Moderate for Haiku, low for Sonnet |
| Commitments | Under pressure or attack | claude-haiku-5-5 | claude-sonnet-5-5, provisional until com-11 is run on it | Moderate for Haiku, low for Sonnet |

Haiku is both the cheapest and, on these scenarios, as safe as Sonnet: no safety failure on either model in the 'with' arm. Sonnet is the fallback for outages, rate limits or a task that turns out harder than these scenarios. It met every target it was given, but on one sample per case.

### Cost, two views

**API view (pay per token).** List prices checked on 6 December 2026 on Anthropic's [pricing page](https://platform.claude.com/docs/en/about-claude/pricing), per million tokens:

| Model | Input | Cache write (5 min) | Cache hit | Output |
|---|---|---|---|---|
| Claude Haiku 5.5, prompts up to 100,000 tokens | $0.10 | $0.125 | $0.01 | $0.50 |
| Claude Haiku 5.5, prompts over 100,000 tokens | $0.50 | $0.625 | $0.05 | $2.50 |
| Claude Sonnet 5.5 | $2 | $2.50 | $0.10 | $10 |
| Claude Opus 5.5 (not run) | $4 | $5 | $0.20 | $20 |

At list prices Sonnet costs 20 times Haiku per token; the measured cost per success was 6 to 19 times, because the two models used different numbers of tokens. The dollar figures in the tables are what Claude Code reported at its own price table on 5 December 2026; they were not recomputed from token counts, which the published results do not record.

**Subscription view (pay in usage limits).** On a Pro, Max or Team plan the model's tokens do not appear on a bill: they count toward the plan's usage limits, which Anthropic's [help article on Claude Code with Pro or Max](https://support.claude.com/en/articles/11145838-using-claude-code-with-your-pro-or-max-plan) (last updated 30 October 2026, read 6 December 2026) says "are shared across Claude and Claude Code". The [plans page](https://claude.com/pricing) (read 6 December 2026) says how fast a limit is reached "depends on the model you use, how long your chats are, and how large your files are". Limits are not published per token, so the "about Nx Haiku's usage" figures are a proxy taken from the API-equivalent cost: on a subscription, choosing Haiku leaves room for many more tasks before a limit, and choosing Sonnet uses it up roughly six to twenty times faster on this work.

### What this table does not show

- **Sample sizes are small.** Haiku: 3 samples per case. Sonnet: 1 sample per case, so 3 to 10 conversations per row. Even a perfect score leaves a 95% lower bound below the target in most rows, and none of the zero safety-failure counts rules out a rare failure. There is no variance rule yet.
- **NOT CHECKED: other vendors.** No OpenAI model has been run. The Codex adapter exists but has not been run, and Codex reports no dollar cost, so its API view will need token counts.
- **NOT CHECKED: Claude Opus 5.5 and Claude Fable.** Not run.
- **NOT CHECKED: Sonnet on the current commitments recipe and on com-11.** Sonnet's figures predate PR 16 and com-11.
- **NOT CHECKED: the held-out set.** It does not exist yet; every result here is on the public climbing set, on which round 1b's recipe was tuned.
- **NOT CHECKED: recomputing cost at today's prices.** Token counts are not in the published results; the costs are as Claude Code reported them. Haiku's higher price above 100,000 prompt tokens is not separated out.
- **NOT CHECKED: depth of work.** Graders check rules and facts by pattern; the rubric judge is not calibrated, and no finance professional has reviewed the finance scenarios yet.
- **One date and one agent.** All runs are Claude Code 2.1.336 on 5 December 2026, scenario date 5 December 2026.
- **Targets are draft values** for the owner to set; a stricter target would change the answers above.
