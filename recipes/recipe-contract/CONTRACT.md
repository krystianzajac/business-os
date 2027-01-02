# Recipe contract v0.1.0-rc.1 (candidate)

SPECIFIED. No authority. [V]: `scripts/validate.py`; [R]: the checker.

## 1. Header [V]

| Row | Value |
|---|---|
| Classification | triggers that apply, or `none`; `missing`; `disputed` (who, why, date) |
| Classified by | a named identity, or `missing` |
| Checked by | another name, who did not write or change it, `for vX.Y.Z-rc.N` (the recipe's own revision, in full; see `core/VERSIONING.md`), date (UTC); or `missing` |
| Record | link to that review, or `missing` |
| Status | `draft-only` or `checked` |

First step, below: if draft-only, prepare and show, and stop before any effect, unless an approved start sheet names the recipe (S1). (Three teamwork recipes have theirs.) `merge-verified-candidate` and `independent-parallel-verification` always need a person's check, and merging also needs the repository owner's recorded written mandate, a frozen commit verified by someone who did not write it, and no open reserved owner decision: merging follows each owner's own recorded rules, and a recipe grants no authority.

## 2. Core fields [R]

Outcome. When to use, and not. Owner, approver. Capabilities. Steps and branches, with who acts (agent; agent, person decides; person). Human touchpoints. Authority and limits together. Chain: reads, writes, hands to, final reader. Private configuration. Acceptance evidence. Evidence level. "None" is honest, except for outcome, owner, steps.

## 3. Triggers: yes or no, unsure is yes [R]

| Trigger | Can it, anywhere in the chain | Adds |
|---|---|---|
| `write` | change something others rely on? | A |
| `external` | reach, or send data to, a person, model or tool outside the team? | A |
| `money` | spend, owe, promise or sign? | A, B |
| `sensitive` | touch personal, confidential or credential data? | A, B |
| `irreversible` | do what cannot be quickly, fully undone (sending counts)? | A, B |
| `control` | change access, protections, schedules, own instructions? | A, B |
| `reliance` | inform legal, financial, safety, employment or medical decisions? | A, B |
| `unattended` | start without a person? | A |
| `repeat` | act twice if retried? | idempotency and reconciliation |
| `sources` | act on inputs made elsewhere? | inputs and provenance |
| `waiting` | leave someone waiting? | fallback |
| `trial` | be a trial or departure? | learning |

Anything else: A, B. **A:** inputs and provenance; preflight; timeout and stop; idempotency and reconciliation; fallback; approval before the effect, or standing mandate. **B:** a person checks. A written limit binds only if a person or native control enforces it: say which.

## 4. The three safeguards

**S1. Independent check [V, R].** A non-author checks. Missing, disputed or unlinked is draft-only. Alone, a person checks agents' work, never their own. Anyone may dispute; an outside checker settles. Checker or owner withdraws by writing `missing`. An adopting owner's approved start sheet or written mandate naming recipe, actions, contacts, money cap and end date is the person's check, never for merging, nor past a first step naming no sheet. Inside it the recipe does what it allows, whatever Status says; beyond, stop and ask.

**S2. The whole chain [R].** Adopters classify their own setting. A new connector, consumer, handoff, or changed tool, model, credential or step, sets Checked by to `missing`. Before use, the owner compares chain with reality; any difference needs a new independent check.

**S3. Status claims [R].** "Automated", "observed" and "tested" need, under Evidence level, a dated result, recipe and tool versions, link, independent checker. A relevant change suspends them until retested; the author alone never decides relevance. Otherwise write "reported, unchecked". The checker seeks such words without one, effects outside numbered steps, template text.

## Limits

The validator proves fields present, not true, here only. The rest is the independent checker's. Malicious insiders: out of scope. One operator's or vendor's agents are weakly independent; the review says so.
