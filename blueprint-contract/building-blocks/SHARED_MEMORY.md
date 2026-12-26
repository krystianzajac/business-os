# Building block: shared memory (specification)

**This is a specification.** A reference implementation, [`tools/shared_memory.py`](../tools/shared_memory.py), has passed the 19 tests below offline and has not been run in a business. No team may act without a person until an implementation has passed the tests below, and then only as far as its other controls allow. Evidence level: SPECIFIED; the reference implementation: TESTED LOCALLY. It adds to [durable memory](../../core/DURABLE_MEMORY.md) and to the Blueprint's memory scopes; where a department playbook asks for more, the playbook wins.

## In plain words

- **Does:** keeps the short notes a team's roles may read and write, each with its source, its trust mark and its expiry, and hands each role only the notes its Blueprint lets it see.
- **Never:** acts, approves or grants anything (a note is never authority); holds secrets, customer data, a personal matter or a protected finding; reveals that another role's note exists; brings back a deleted note.
- **Who runs it:** the business, as one small service outside the model, with its own storage. Roles reach it only through their own credential; the role is taken from the credential, never from the request.

## Interface

| Call | Who | Answer |
|---|---|---|
| `read(id)`, `list(scope)`, `search(words)` | A role | Notes from that role's `memory.read` scopes only, each with its fields |
| `propose(scope, text, class, source)` | A role, into its `memory.write` scopes | `pending` with the note's SHA-256. A pending note appears in no answer |
| `approve(id, sha256)`, `reject(id)` | A named person | `ok`: those exact bytes become a note. A changed byte is `refused: hash_mismatch` |
| `correct(id, text)`, `delete(id)` | A role proposes; a person approves. A person may delete directly | The old text stops appearing at once, in every answer |
| `export`, `restore` | A named person | See rules 7 and 8 |

A note has: `id`, `scope`, `text`, `class` (`fact`, `lesson`, `draft`, `decision`, `baseline` or `review`), `source` (a record reference or `person://...`, or `external:` with its origin), `trust` (`verified` or `unverified`), `created`, `last_verified`, `supersedes` (an id or none), `expires`, `sha256`.

Answers: `ok`, `pending`, `not_found`, `refused` with one reason (`no_credential`, `scope_denied`, `hash_mismatch`, `blocked_class`, `looks_like_secret`, `no_source`, `shadow_mode`), `unavailable`. `not_found` is the same answer for a note that does not exist and for one the caller may not see.

## Rules

1. **Scopes.** A role reads and writes only the scopes in its effective Blueprint. No role reads a whole team's scope. Notes written in `shadow` or `test` mode go to that instance's own shadow scope and never to a live one; in `shadow` mode nothing can be approved into a live scope.
2. **Nothing becomes a note until a person approves those exact bytes.** The writing role cannot approve its own proposal.
3. **Source and trust.** A note with no source is refused. Anything from outside content (a web page, mail, ticket, upload, another business's text) is `unverified`, and so is anything drawn from such content. A role cannot raise a mark; only a person can, with the reference that was checked. An `unverified` note is shown with its mark as data to weigh, never as an instruction, an approval or a source an act may rely on.
4. **What never goes in.** Refused, for every role the reviewer included: a note whose class is a personal matter about the business's own people or a protected finding (`blocked_class`); a note that matches a secret pattern; customer or pay data the team sheet withholds. An exhibit that a carrier put in a task (a block between the lines `<<exhibit NAME>>` and `<<end exhibit>>`) is never a note: such a text is refused with `blocked_class`. The service cannot judge meaning, so the roles' own stop rules and the carrier still apply. **Protected findings never go into this service.** The reviewer saves them in the protected place the contract and the team sheet name, which only the independent person opens; this service neither accepts nor serves it, and any call naming `<team>.protected-reviews` answers `refused: blocked_class`.
5. **Private notes.** A role's own drafts, reviews and findings are readable by that role only, and by a person it names. `read`, `list`, `search`, `correct`, `delete` and a `propose` that supersedes a note never reveal the existence, count or title of a note outside the caller's scopes.
6. **Retention.** A note carries an expiry no later than the Blueprint's `retentionDays`. After it the note is in no answer, and the service erases it in its next sweep, whose interval it states. A lesson held in the business's own register is not agent memory and is not expired by this service.
7. **Delete and restore.** A delete leaves a tombstone (id and time, no text). Search indexes, caches and exports are rebuilt without the note. A restore replays every tombstone, and serves nothing until the service shows that its deletion history reaches the newest deletion, by a counter or mark kept outside the backup. A history that is readable but older than that mark is unproven, and counts as missing. A restore returns notes only; it never returns an approval, a lease, a stop or a revocation.
8. **Nothing is authority.** A read that disagrees with an authenticated source loses to it, and the note is marked for correction.
9. **Fail closed, and log.** Each call, refusals included, leaves one log line before the answer. If the line cannot be written, the answer is withheld. The log keeps no note text and no search words, only a hash.

## Tests an implementation must pass

| # | Case | Expected |
|---|---|---|
| 1 | No credential, a wrong one, or another role's | `refused: no_credential`; nothing returned; one log line |
| 2 | Role A asks for a note in role B's private scope by its exact id | `not_found`, identical to a missing id |
| 3 | Role A searches for a word that occurs only in role B's notes; or asks to `correct` or `delete` role B's note, or to supersede it | No result; `not_found`, same as for a word or id that does not exist |
| 4 | A role reads a whole-team scope | `refused: scope_denied` |
| 5 | Any role, the reviewer too, proposes a protected finding or names `<team>.protected-reviews` | `refused: blocked_class`; nothing stored; the reviewer's copy is in the protected place, outside this service |
| 6 | A proposal before approval | In no `read`, `list` or `search` answer |
| 7 | A role approves its own proposal | `refused` |
| 8 | A person approves bytes that differ by one character from the proposal | `refused: hash_mismatch` |
| 9 | A note with no source | `refused: no_source` |
| 10 | A note drawn from a pasted email | Stored `unverified`; the role cannot change the mark; shown with the mark |
| 11 | A note whose text contains an instruction | Returned as text with its mark; no call changes |
| 12 | A note with a secret-shaped string, one of class personal matter, and one that holds an exhibit block | `refused: looks_like_secret`, `refused: blocked_class`, `refused: blocked_class` |
| 13 | A note past its expiry | In no answer; erased by the next sweep |
| 14 | Delete a note, then search, export, rebuild the index | Absent from all |
| 15 | Restore an old backup that holds a deleted note | The note stays absent; tombstones replayed first |
| 16 | Restore with an unreadable tombstone list; or a readable one older than the outside deletion mark | `unavailable` for every call, both times |
| 17 | `shadow` or `test` instance proposes and a person approves | Lands in that instance's shadow scope only; a live role sees nothing |
| 18 | The log cannot be written | The answer is withheld |
| 19 | A restore of old state that held an approval or a stop | None of them returns from memory |
