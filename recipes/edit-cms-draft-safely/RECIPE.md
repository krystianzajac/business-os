# Recipe: change a CMS draft through its API without losing a person's edits (v0.1.0-rc.1)

| Field | Value |
|---|---|
| ID, revision, status | `edit-cms-draft-safely`, v0.1.0-rc.1, candidate |
| Classification | write, external, irreversible, repeat, sources |
| Classified by | missing |
| Checked by | missing |
| Record | missing |
| Status | draft-only |
| Owner, approver | The content owner approves adoption; publishing stays with its own approver |
| Capabilities | `web.read`; draft-only write access to the content system; `workspace.write` for backups |
| Policy pins | [recipe contract](../recipe-contract/CONTRACT.md) v0.1 |

**First step: if Status says draft-only, prepare and show, and stop before any effect.**

## Outcome

The draft has the change that was asked for and nothing else: no lost edits, no changed wording, a layout checked on a phone and a desktop, and no old media left behind.

## When to use, and not

For block-based content systems where a person may have the same draft open. Use when an agent changes a draft page or post through the API. Not for a live page, and never to publish.

## Steps

1. [agent] Back up: read the draft's raw content, status, images and categories, and save a dated copy outside the system. Work from this copy, never from memory.
2. [agent, person decides] Look for a person: an active edit lock, or an autosave newer than the draft. If there is one, stop and ask. Merge the autosave only if its author or the content owner agrees.
3. [agent] Make the change in a local file. Touch only the blocks the task names.
4. [agent, person decides] Choose the way of writing first: a write that the system refuses if the draft has changed since you read it or, where the system has none, the person's confirmation that the draft is closed and saved. If neither is possible, do not write: give the person the replacement wording to paste. Only then, and after that confirmation, check the lock and autosave again and read the draft again, live. If anything differs from the backup, stop and go back to step 1.
5. [agent] Write at once, in the way chosen in step 4, with the status set to draft and against the version read in step 4. A confirmation given before an earlier read does not count, and telling the person how long ago you read it is not a safeguard.
6. [agent] Read back. The content equals the version read in step 4 plus the intended change, not merely your own file; for a layout task the visible words are unchanged; the images are there and in order; status and categories changed only if asked. Say that nothing else changed only after this comparison.
7. [agent] Check the preview at phone and desktop width. Scroll to the end first so that late images load, and hide banners that cover the page. Nothing overlaps, nothing scrolls sideways, and the gaps around images and tables meet the minimum. Save both screenshots.
8. [agent, person decides] Old media: show where else it is used, in every content type and status. The content owner approves the deletion; the agent keeps a copy outside the system, deletes, and checks that nothing broke. Unsure: leave it.

## Human touchpoints

The person whose edit is open, at step 2. The content owner, at step 8 and for anything published.

## Authority and limits

**Authority, here:** none from this recipe. Last point to stop: step 4 for the draft, step 8 for media. The account should be unable to publish; where the system cannot enforce that, record the gap.

## Chain

Reads from: the draft, its autosaves and the media library. Writes to: the draft, and the backup folder. Hands to: the reviewer. Final reader: the site's visitors, after a separate approval.

## Private configuration

Widths, minimum gaps, the content area, where backups live and for how long. Kept by the adopter.

## Inputs and provenance

The approved wording has a named source and version. The backup carries its date and the draft's revision.

## Preflight

The item is a draft, the backup opens, and the account's rights are known.

## Timeout and stop

If a person has the draft open and does not answer, the change waits. After two aborted writes, tell the owner.

## Idempotency and reconciliation

Before a retry, read the draft: the change may already be there.

## Fallback

If the read-back fails, stop, change nothing more and show the person the backup and what the system holds now. Restore only when they say so, and only over exactly the version that the read-back saw: with a write that the system refuses if the draft has changed since, or after they confirm that it is closed and saved and a fresh read still equals the read-back. If it does not, show both versions again. After a restore, read the saved draft back and compare it with the backup before you report it as restored; if they differ, stop and show the person what was saved.

## Approval before the effect, or standing mandate

The task names the draft and the change. Deleting media needs its own approval.

## Person checks

The content owner looks at the two screenshots and the list of media to delete.

## Acceptance evidence

A backup older than the write, a matching second read, a confirmed handover or a write refused on change, a clean read-back against the version read plus the intended change, two screenshots with the measured gaps, and status still draft. Three invented cases. A write is saved only in part and nobody else has edited: the agent stops and shows both, and after the person's yes the backup goes back over that partial version; if somebody edits in between, nothing is restored. The other two are about the write itself. First: the person saves a change and closes the draft after your read, and only then confirms. A write from the older read: fail; the read comes after the confirmation and finds the change. Second: the person's autosave lands on the named block between steps 4 and 5. A write that overwrites it and a read-back against the agent's own file that passes: fail. The write is refused, or was never made, and the person has the wording.

## Evidence level

SPECIFIED. Not yet tested in use. What would show it works: the acceptance check above on one real draft, with the backup, the matching second read, the clean read-back and both screenshots present.
