# Review

Template: REVIEW v1

## Who reviewed what

Codex, an AI reviewer from another vendor, reviewed the text of 1.0.0 while it was being prepared (13 December 2026, content, disclosure and licensing, on the release commit named in [VALIDATION.md](VALIDATION.md)) and asked for no change to this playbook. The reviewer was independent of the author as a tool, not as a qualified person. On 14 December 2026 second readers, who were not the author, compared the 1.0.0 text with this version and found nothing lost outright. They found some things weakened, and the findings are in the table below. No qualified expert has checked the content. The author's own review of the earlier candidate is kept in the repository under `docs/reviews/`. It is not a review of this version.

## Findings

| Finding | Severity | What was done | Proof, and what is left |
|---|---|---|---|
| The devil's advocate list "Challenge every time", and the rules that require an independent challenge (core rule 7, and Q3 in the master playbook), sat beside "challenge only where it is warranted" without saying which wins | Major | A new section "Always challenge" lists the mandatory cases with their rule numbers. The default stays: challenge only where it is warranted | AGENTS/devils-advocate.md. Left: nothing |
| Five prohibitions of the old devil's advocate (release, lift or disposition; verify the same item later; withdraw a finding without the owner's recorded answer; send blocking findings also to the decision owner; a repair invalidates the prior review) were reduced to run-on sentences under Escalation | Major | Restored word for word under "Also must not do here" and Handover | AGENTS/devils-advocate.md. Left: nothing |
| The Escalation paragraph of the devil's advocate was garbled, with a leftover fragment | Minor | Rewritten as a short list, losing nothing | AGENTS/devils-advocate.md. Left: nothing |
| The devil's advocate description lost "releases anything", and the lead's "Read at start or resume" lost "or resume" | Minor | "or resume" restored. The description is fixed template text, so "release" is restored as a prohibition under "Also must not do here" instead | AGENTS/devils-advocate.md and AGENTS/lead.md. Left: the description line still lacks "releases" |
| The stop rule on cases about the business's own people can be triggered by a case of falsified training or fabricated evidence, which are prohibited actions (Q4) | Minor | Said plainly in KNOWN_LIMITS.md and CHANGELOG.md as a new, stricter control | KNOWN_LIMITS.md. Left: the business needs its own route for such cases |
| The executor file is longer than the 450-word guide of the template | Note | No action: the word range is only a guide | Left: as it is |
| UPSTREAM.md no longer named the Coding and GTM versions that 1.0.0 named | Minor | The names with their versions are restored in UPSTREAM.md | UPSTREAM.md. Left: nothing |

## Open points

A qualified expert has not checked the content, and the manual anonymisation review that [VALIDATION.md](VALIDATION.md) asks for is not recorded as done (see [KNOWN_LIMITS.md](KNOWN_LIMITS.md)).
