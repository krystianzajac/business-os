# Additions to the GTM routes

**Added in GTM v2.0.0.** It grants no authority. Where another page of this playbook is stricter, that page wins.

[check_preflight.py](../VALIDATION/check_preflight.py) reads one plan before its route starts: from the playbook folder, `python3 VALIDATION/check_preflight.py KIND PLAN.json`. Exit 0 means nothing was found, 1 is a refusal with its reasons, and 2 means the plan could not be used, which is a stop too.

## Checked by the script

| Rule | KIND and fields |
|---|---|
| Test each absolute word in a claim (every, always, never, all, any, only, none, everyone) against every plan and every setting. If one case breaks it, limit the claim or rewrite it | `claim`: `text`, `absolute_words_checked` (`word`, `plans`, `settings`, `holds`) |
| Two comments on one theme are at least an hour apart | `comments`: `comments` (`theme`, `at`) |
| Read the acting account on screen just before each public action, and log it. A like is a public action | `public_action`: `action`, `expected_account`, `account_on_screen`, `seconds_before` (60 at most) |
| Silence has two explanations: "not reached" and "not valued". Each has its own stopping test, smallest activity and review date. Commitment means an order or a deposit | `outbound_test`: `explanations` (`explains`, `stop_test`, `smallest_activity`, `counts`, `review`), `commitment` |
| The owner may set a condition before paid media spends: *owner decides*. Until it is met, nothing is spent. It never replaces the budget caps. Nothing is spent either until the owner has set the freeze limit | `paid`: `spend`, `condition` (blank if none is set), `condition_met`, `freeze_limit_days` (blank if none is set) |
| Advertising grows only while the total and the last extra spend both bring the sales needed. Out-of-date margins, a missing cost, no profit floor or no freeze limit freeze it, and no figure is shown | `ad_brake`: from Finance `finance_sales`, `costs` (`cost`: goods or service, delivery, payment fees, returns; `amount`; `source`, also for 0), `good_until`; from the owner `profit_floor_percent`, `freeze_limit_days` (each blank if none is set) and `automatic_pause_approved_by` (blank if nobody did; it never covers a missing or future `frozen_since`, which goes to the owner); `frozen_since` (blank if there is no freeze); `net_sales`, `ad_spend`, `previous_net_sales`, `previous_ad_spend` |
| Without approval an agent only reads in an ad account or on another money screen. A campaign is created paused, read back, and switched on under a separate approval | `money_screen`: `action` (`read`, `create`, `edit` or `activate`), `approval` (blank if none), `created_paused`, `read_back_matches`, `create_approval` (only for `activate`: the earlier one) |
| A published item is checked later, signed out, at its public address. Extra email or share options are declined | `published`: `address`, `published_at`, `checked_at` (both with time zone), `signed_out`, `right_version_seen`, `extras_left_on` (a list) |
| Nothing goes out until the sending domain passed a real test, the owner confirmed each limit, every reply type has a person, and no company has two senders or sequences | `outbound_send`: `spf`, `dkim`, `dmarc`, `sender_matches`, `opt_out_works`, `reply_reaches_person` (true or false), `tested_on`, `last_change`, `limits_confirmed_by`, `limits` (`control`, `limit`, `now`: new prospects per day, messages in the batch, touches per prospect, days between touches, bounce percent, spam report percent, complaints), `replies` (`type`, `person`: interested, not now, wrong person, complaint, data rights), `companies` (`company`, `sender`, `sequence`) |
| The weekly deal report shows every signal that fired, every unknown, and nothing else | `deal_watch`: `limits_confirmed_by`, `times_usual`, `contact_days`, `close_moves`, `contacts`, `deals_expected`, `deals` (`deal`, `stage_days`, `usual_days`, `last_contact`, `next_step`, `moved`, `people`, each blank if unknown, and `reported`: a list of `stage`, `contact`, `next step`, `close date`, `one contact`, or `unknown: ` and the field) |
| Only a result that matches the business's own record counts | `tracking`: `last_change`, `events_expected`, `events` (`event`, `arrived`, `matched`, `reported`, `test_sent_on`, `test_found`, `test_removed`) |
| Each paid campaign gets the first result that fits, and none raises spending | `paid_weekly`: `limits_confirmed_by`, `fewest_results`, `fewest_days`, `big_move_percent`, `campaigns_expected`, `campaigns` (`campaign`, `over_ceiling`, `tracking_proven`, `page_works`, `frozen`, `results`, `days`, `moved_percent` (how far it rose or fell, without a sign), `cause_known`, `result`, `changes`, `raises_spend`) |
| A prospect meets a criterion only with the source's exact words, whole words, shown in their sentence | `prospects`: `criteria` (`prospect`, `criterion`, `met`, `quote`, `source`, `read_on`, `saved_text`, `sentence`: the whole sentence of `saved_text` that holds the quote, from its first word to its end; the checker splits the text at `.`, `!`, `?` and a blank line, and a fragment is refused) |
| Text that replaces approved public copy needs an owner preview or the owner's written waiver. Either one names the exact copy it covers. Keep a saved copy to return to, and compare the live page with the approved copy before the task closes | `replace_copy`: `stage` (`publish` or `close`), `preview_approved_by`, `waived_in_writing_by`, `approved_copy` (the file or version), `saved_copy`, `live_matches_approved_copy` |
| Each readable surface in a video says how it is made. Generated text needs a dated test of that tool and version. Each clip has a dated licence record, the frames are scanned for text nobody intended, and a new version changes only what was asked | `video`: `surfaces` (`surface`, `made_by`, `tool_tested`), `footage` (`clip`, `licence`, `dated`), `unintended_text_scan`, `unexplained_changes` |

Under a start sheet, `money_screen` records the sheet as the approval to create, and the sheet with the verifier's read-back as the approval to activate.

Run `replace_copy` twice: at stage `publish`, and again at stage `close`, which also needs the live page to match the approved copy. A waiver skips the preview, not the comparison. A refusal always means stop.

**Count first.** `deals_expected`, `campaigns_expected` and `events_expected` come from the system itself, not from the exported list. An empty or short list is refused, because a failed export looks like a good week. Each row also needs its own identifier from the system (`deal`, `campaign`, `event`), and a repeated one is refused: a row copied twice would leave another unchecked. In `outbound_send`, each of the seven controls has exactly one row, whatever its capitals or spaces, and any other label is refused.

## Checked by a reviewer

- **The words of a comment.** Start with substance, not praise for the wording. Use only what the post itself says. Do not ask what the linked page already answers.
- **The business's own posts.** One check before a post goes out: its sources, a reviewer who did not write it, and the account used. Use [REVIEW_AND_APPROVALS.md](REVIEW_AND_APPROVALS.md); there is no separate recipe.
- **Four quiet faults in copy.** No script finds these, so a person reads for them: a condition that was dropped ("free" without "for the first month"); a hint written as a fact ("used by teams like yours" becomes "your competitors use it"); a credential, award or number of years that nobody supplied; and "we did not find it" written as "they do not have it".
- **Real things.** Show real footage for the real product. Label a generated scene that a viewer could take for real.
- **One ID.** Each content item gets a fixed ID when it is created, used for its file, folder, task and hand-off. It is never changed or used again.
- **Palettes.** The brand record lists every approved palette and where each may be used, so that a chart in an approved second colour is not reported as an error.
- **A team that is already live.** List the live routes, give each a tier, keep the approvals that exist, close the gaps in an agreed order and write down what remains. Pause a live route that has no tier or no approval. New routes still start in shadow.
- **Counting results.** Where no separate person counts, a routine or another reviewer reads the raw records, and the report says how. The author's own count alone is refused.

## What it cannot do

The script reads what the plan says. It cannot tell whether a test was really run, whether an account reading is true, or whether a claim holds. It finds only the absolute words listed above, so a reviewer still looks for others, such as "easy to".
