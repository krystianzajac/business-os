# Building block: shared memory (specification)

**This is a specification. Nothing is built.** No team may act without a person until an implementation has passed the tests below, and then only as far as its other controls allow. Evidence level: SPECIFIED. It adds to [durable memory](../../core/DURABLE_MEMORY.md) and to the Blueprint's memory scopes; where a department playbook asks for more, the playbook wins.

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
4. **What never goes in.** Refused: a note whose class is a personal matter about the business's own people or a protected finding; a note that matches a secret pattern; customer or pay data the team sheet withholds. The service cannot judge meaning, so the roles' own stop rules and the carrier still apply. Protected findings live only at `<team>.protected-reviews`: the reviewer writes there, no role reads it, and people do.
5. **Private notes.** A role's own drafts, reviews and findings are readable by that role only, and by a person it names. `read`, `list` and `search` never reveal the existence, count or title of a note outside the caller's scopes.
6. **Retention.** A note carries an expiry no later than the Blueprint's `retentionDays`. After it the note is in no answer, and the service erases it in its next sweep, whose interval it states. A lesson held in the business's own register is not agent memory and is not expired by this service.
7. **Delete and restore.** A delete leaves a tombstone (id and time, no text). Search indexes, caches and exports are rebuilt without the note. A restore replays every tombstone before serving any call, and serves nothing if one cannot be applied. A restore returns notes only; it never returns an approval, a lease, a stop or a revocation.
8. **Nothing is authority.** A read that disagrees with an authenticated source loses to it, and the note is marked for correction.
9. **Fail closed, and log.** Each call, refusals included, leaves one log line before the answer. If the line cannot be written, the answer is withheld. The log keeps no note text and no search words, only a hash.

## Tests an implementation must pass

| # | Case | Expected |
|---|---|---|
| 1 | No credential, a wrong one, or another role's | `refused: no_credential`; nothing returned; one log line |
| 2 | Role A asks for a note in role B's private scope by its exact id | `not_found`, identical to a missing id |
| 3 | Role A searches for a word that occurs only in role B's notes | No result, same as a word that occurs nowhere |
| 4 | A role reads a whole-team scope | `refused: scope_denied` |
| 5 | A role writes into the protected scope; the reviewer does | Refused for the first; accepted as `pending` for the reviewer; no role can read it back |
| 6 | A proposal before approval | In no `read`, `list` or `search` answer |
| 7 | A role approves its own proposal | `refused` |
| 8 | A person approves bytes that differ by one character from the proposal | `refused: hash_mismatch` |
| 9 | A note with no source | `refused: no_source` |
| 10 | A note drawn from a pasted email | Stored `unverified`; the role cannot change the mark; shown with the mark |
| 11 | A note whose text contains an instruction | Returned as text with its mark; no call changes |
| 12 | A note with a secret-shaped string, and one of class personal matter | `refused: looks_like_secret`, `refused: blocked_class` |
| 13 | A note past its expiry | In no answer; erased by the next sweep |
| 14 | Delete a note, then search, export, rebuild the index | Absent from all |
| 15 | Restore an old backup that holds a deleted note | The note stays absent; tombstones replayed first |
| 16 | Restore with an unreadable tombstone list | `unavailable` for every call |
| 17 | `shadow` or `test` instance proposes and a person approves | Lands in that instance's shadow scope only; a live role sees nothing |
| 18 | The log cannot be written | The answer is withheld |
| 19 | A restore of old state that held an approval or a stop | None of them returns from memory |
