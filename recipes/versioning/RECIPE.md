# Recipe: version a business's own documents (v0.1.0-rc.1)

| Field | Value |
|---|---|
| ID, revision, status | `versioning`, v0.1.0-rc.1, candidate |
| Classification | missing |
| Classified by | missing |
| Checked by | missing |
| Record | missing |
| Status | draft-only |
| Owner, approver | The document's owner decides each version and approves every MAJOR change; the approver named in the document's header approves its MINOR and PATCH changes |
| Capabilities | `workspace.read`; `workspace.write` for the document, its header and its change log only |
| Policy pins | [`core/VERSIONING.md`](../../core/VERSIONING.md), the scheme Business OS uses for everything it ships; [recipe contract](../recipe-contract/CONTRACT.md) v0.1.0-rc.1 |

**First step: if Status says draft-only, prepare and show, and stop before any effect.**

## Outcome

Every SOP, process, policy and template a business keeps carries one version number in the same form Business OS uses for its own playbooks: MAJOR.MINOR.PATCH, written in full. Anyone reading a document can tell which version they hold, whether a change asks them to do something differently, and who approved it.

## When to use, and not

Use it for any document the business relies on more than once: SOPs, process descriptions, policies, checklists, templates, role cards and agent briefs. Do not use it for one-off records (a filled-in form, a meeting note, an invoice): those carry a date, not a version.

## The levels

- **MAJOR** (`1.4.2` to `2.0.0`): people or agents must do something differently, or migrate: a step, a rule, an approval, a record or a hand-off changes. The document's owner approves it.
- **MINOR** (`1.3.0` to `1.4.0`): something new is added and whoever changes nothing keeps working as before: an optional step, a new section, a new template field that may be left blank.
- **PATCH** (`1.3.0` to `1.3.1`): a fix or wording that does not change meaning: a typo, a broken link, a clearer sentence.

Raising a part resets the parts to its right to 0. When in doubt between two levels, take the higher one. Always write all three parts: `2.0.0`, never `2` or `2.0`.

**Drafts.** A draft of the next version is written with `-rc.N`: `2.0.0-rc.1`, then `2.0.0-rc.2` after changes. A draft never takes the version number until it is approved; until then the approved version stays in use.

**The first version.** A document's first approved version is `1.0.0`. Earlier working copies are `0.x.y`, or drafts of `1.0.0` (`1.0.0-rc.1`).

**Reviews and evidence.** A review, audit or test record names the exact version and date it checked (for example a line `Reviewed: <document> 2.0.0`), and is kept beside the document, not inside it. A document never carries a review of a different version: when the version changes, the review is redone or moved to the record of the version it checked.

## The header block to copy

Put this at the top of every versioned document, filled in:

```
Title:
Version:          (MAJOR.MINOR.PATCH, or X.Y.Z-rc.N for a draft)
Owner:            (who decides and approves MAJOR changes)
Approver:         (who approves MINOR and PATCH changes, if not the owner)
Date:             (YYYY-MM-DD this version was approved)
Change summary:   (one line: what changed from the previous version)
```

## The change log habit

Keep one line per version, newest first, at the end of the document or in a change log beside it:

```
2.0.0, 2026-12-09, owner: approval needed above 500 GBP (was 1,000 GBP); staff must re-read section 3.
```

One line: version, date, who approved, what changed and what readers must do differently, if anything.

## Steps

1. [agent] Read the document and its last change log line. If it has no header, prepare one with version `1.0.0` for the copy in use and show it to the owner.
2. [agent] Compare the proposed change with the current version and propose the level (MAJOR, MINOR or PATCH) with a one-line reason.
3. [agent] Prepare the new version as a draft, `X.Y.Z-rc.1`, with the header and the change log line filled in.
4. [agent, person decides] The owner approves a MAJOR change; the named approver approves a MINOR or PATCH change. The approval is recorded with its date.
5. [agent] On approval, drop `-rc.N`, set the date and keep the previous version available until everyone who uses the document has moved.

## Human touchpoints

The owner decides every MAJOR change. The approver named in the header decides MINOR and PATCH changes. An agent proposes the level and prepares the draft; it never approves.

## Authority and limits

The recipe grants no authority. It changes nothing outside the document, its header and its change log, and publishes nothing. A version number is not an approval: only the recorded decision is.

## Chain

Reads from: the document and its change log. Writes to: the draft of the next version. Hands to: the owner or approver. Final reader: everyone who uses the document.

## Private configuration

Where the business keeps its documents, who owns each one, and who may approve MINOR and PATCH changes.

## Acceptance evidence

Every versioned document shows a full three-part version, an owner and a date in its header; every version has one change log line; no draft is used as if approved.

## Evidence level

SPECIFIED.
