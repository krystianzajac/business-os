# Reviews and approvals that can be checked

**New in this version (see [CHANGELOG.md](../CHANGELOG.md)).** It grants no authority. Where another page of this playbook is stricter, that page wins.

For every T2 or T3 work item that people outside the business will see, the author keeps one hand-off file. [check_handoff.py](../VALIDATION/check_handoff.py) reads it before each step, with the claims register and the draft.

## The rules

1. **Claims, word for word.** Each claim is one whole sentence, exactly as approved in the claims register, with its qualifier inside it. The hand-off names the register revision. A paraphrase fails. To use other words, first get them approved in the register.
2. **One gate per request.** Wording, publishing, and sending or spending are three approvals, as [core/STOPS_AND_GATES.md](https://github.com/krystianzajac/business-os/blob/main/core/STOPS_AND_GATES.md) says. A yes to one is never a yes to another, and it covers one version only. A [start sheet](../FORMS/START_SHEET.md) asks each of the three on its own line and covers the work inside it; there the verifier's record replaces the hand-off file.
3. **Look at what the audience will see.** Open the page, the image at full and thumbnail size, or the email preview. The challenger opens it too. Reading the source file is not a review of the result.
4. **Checks first, then the challenge, then the approver.** Run the check, then get an independent challenge. Nothing reaches an approver without both, however small it looks. Only the latest checks of this version count: a later fail cancels an earlier pass, and a corrected version is checked again.
5. **`PASS_WITH_CONDITIONS` counts as a fail.** It lists its conditions, and it becomes a pass only when the same reviewer has confirmed each one on the corrected version.
6. **Sweep the parent, and check the live page.** When a review removes a claim from a piece, sweep the unpublished source article and every companion (graphics, video end cards) the same day. Check every link description, framework boundary and rule trigger against the live primary page, not an earlier summary.

## How to run it

From the playbook folder: `python3 VALIDATION/check_handoff.py STEP HANDOFF.json REGISTER.json DRAFT.txt`

| STEP | Run it before | It also needs |
|---|---|---|
| `challenge` | the independent challenge | live claims in their approved wording, and a render opened |
| `approver` | asking a person to approve | the challenge passed, and a request that names one gate |
| `publish`, `send_or_spend` | that action | an approval of that gate, for this version |

Exit 0 means nothing was found. Exit 1 is a refusal with its reasons. Exit 2 means a file could not be used, which is a stop too.

## The two files

- **Hand-off:** `author`, `surface`, `artifact_sha256`, `register_revision`, `claims` (`id`, `sentence`), `renders` (`form`, `artifact_sha256`, `seen_by`), `reviews` in the order they happened (`kind`: `checks` or `challenge`, `by`, `artifact_sha256`, `verdict`, `conditions`), `request` (`gates`) and `approvals` (`gate`, `by`, `artifact_sha256`). A condition has `text`, `confirmed_by` and `confirmed_sha256`.
- **Register export:** `revision` and `claims` (`id`, `status`, `wording`, `qualifier`, `expires`, `surfaces`). `surfaces` may be empty only for a claim approved without limits.
- **Names.** `author`, `by`, `seen_by` and `confirmed_by` hold the actor ID from the authority record, never a display name: lower-case letters and digits with single separators, such as `person:a.b` or `agent:writer`. Another spelling makes the file unusable. One person or agent has one ID in every role.

The draft is plain text with each claim on one line. For a page or an image, use its exported text, and let the render show the rest.

## What it cannot do

- It cannot see a claim that the author did not list. Finding those is the first job of the challenge.
- It does not prove who reviewed or approved: names in a file can be typed by anyone, and it cannot see that two IDs belong to one person. The [authority record](AUTHORITY.md) stays the proof, and this check never replaces it.
- It does not judge whether a claim is true, lawful or wise, or whether the words around it change its meaning.
