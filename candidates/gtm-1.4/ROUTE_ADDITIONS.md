# Additions to the GTM routes

**Candidate for GTM 1.4: not released, not certified, not yet used on live work.** It grants no authority. It extends GTM 1.3; where that is stricter, it wins. [GAPS-NEXT.md](GAPS-NEXT.md) lists every item.

[check_preflight.py](scripts/check_preflight.py) reads one plan before its route starts: `python3 scripts/check_preflight.py KIND PLAN.json`. Exit 0 means nothing was found, 1 is a refusal with its reasons, and 2 means the plan could not be used, which is a stop too.

## Checked by the script

| Item | Rule | KIND and fields |
|---|---|---|
| FF-GTM-02 | Test each absolute word in a claim (every, always, never, all, any, only, none, everyone) against every plan and every setting. If one case breaks it, limit the claim or rewrite it | `claim`: `text`, `absolute_words_checked` (`word`, `plans`, `settings`, `holds`) |
| FF-GTM-14 | Two comments on one theme are at least an hour apart | `comments`: `comments` (`theme`, `at`) |
| FF-GTM-15 | Read the acting account on screen just before each public action, and log it. A like is a public action | `public_action`: `action`, `expected_account`, `account_on_screen`, `seconds_before` (60 at most) |
| FF-GTM-17 | Silence has two explanations: "not reached" and "not valued". Each has its own stopping test, smallest activity and review date. Commitment means an order or a deposit | `outbound_test`: `explanations` (`explains`, `stop_test`, `smallest_activity`, `counts`, `review`), `commitment` |
| FF-GTM-18 | The owner may set a condition before paid media spends: *owner decides*. Until it is met, nothing is spent. It never replaces the budget caps | `paid`: `spend`, `condition` (blank if none is set), `condition_met` |
| FF-GTM-19 | Text that replaces approved public copy needs an owner preview or the owner's written waiver. Either one names the exact copy it covers. Keep a saved copy to return to, and compare the live page with the approved copy before the task closes | `replace_copy`: `stage` (`publish` or `close`), `preview_approved_by`, `waived_in_writing_by`, `approved_copy` (the file or version), `saved_copy`, `live_matches_approved_copy` |
| FF-GTM-20, FF-GTM-27 | Each readable surface in a video says how it is made. Generated text needs a dated test of that tool and version. Each clip has a dated licence record, the frames are scanned for text nobody intended, and a new version changes only what was asked | `video`: `surfaces` (`surface`, `made_by`, `tool_tested`), `footage` (`clip`, `licence`, `dated`), `unintended_text_scan`, `unexplained_changes` |

Run `replace_copy` twice: at stage `publish`, and again at stage `close`, which also needs the live page to match the approved copy. A waiver skips the preview, not the comparison. A refusal always means stop.

## Checked by a reviewer

- **FF-GTM-14, the words of a comment.** Start with substance, not praise for the wording. Use only what the post itself says. Do not ask what the linked page already answers.
- **FF-GTM-16, the business's own posts.** One check before a post goes out: its sources, a reviewer who did not write it, and the account used. Use [REVIEW_AND_APPROVALS.md](REVIEW_AND_APPROVALS.md); there is no separate recipe.
- **FF-GTM-20, real things.** Show real footage for the real product. Label a generated scene that a viewer could take for real.
- **FF-GTM-22, one ID.** Each content item gets a fixed ID when it is created, used for its file, folder, task and hand-off. It is never changed or used again.
- **FF-GTM-23, palettes.** The brand record lists every approved palette and where each may be used, so that a chart in an approved second colour is not reported as an error.
- **FF-GTM-24, a team that is already live.** List the live routes, give each a tier, keep the approvals that exist, close the gaps in an agreed order and write down what remains. Pause a live route that has no tier or no approval. New routes still start in shadow.
- **FF-GTM-26, counting results.** Where no separate person counts, a routine or another reviewer reads the raw records, and the report says how. The author's own count alone is refused.

## What it cannot do

The script reads what the plan says. It cannot tell whether a test was really run, whether an account reading is true, or whether a claim holds. It finds only the absolute words listed above, so a reviewer still looks for others, such as "easy to".
