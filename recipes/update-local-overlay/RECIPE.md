# Recipe: bring a local overlay onto a new base version without dropping its safeguards (v0.1.0-rc.1)

| Field | Value |
|---|---|
| ID, revision, status | `update-local-overlay`, v0.1.0-rc.1, candidate |
| Classification | missing |
| Classified by | missing |
| Checked by | missing |
| Record | missing |
| Status | draft-only |
| Owner, approver | The owner of the overlay signs; a reviewer who did not write the new overlay checks it |
| Capabilities | `workspace.read` for the old overlay and both bases; `workspace.write` for the draft overlay, the deletion log and the open list only |
| Policy pins | [stay-current](../stay-current/RECIPE.md) proposes the new base version; [versioning](../versioning/RECIPE.md) and `core/VERSIONING.md` for the version numbers; [recipe contract](../recipe-contract/CONTRACT.md) v0.1 |

**First step: if Status says draft-only, prepare and show, and stop before any effect.**

## Outcome

A team's local overlay (its own rules, added to a base playbook) is moved onto a new base release and made shorter, and nothing that protects is lost. Every old rule is in the new overlay, moved elsewhere, on the owner's open list, or in the deletion log.

## When to use, and not

Use when the owner has decided to move to a new base version and the overlay has grown, repeats the base, or may clash with it. Not to decide whether to upgrade (that is [stay-current](../stay-current/RECIPE.md)), and never to install: it ends at the owner's signature.

## Steps

1. [agent] **Pin and snapshot.** Name the old base version and the new one, and keep read-only copies of both bases and of the overlay as it is now.
2. [agent] **Sort every item** of the overlay into one of four: covered by the new base (name where); a local variance that stays, in fewer words; moves to the tool's own repository or settings; or an open decision.
3. [agent] **Keep a deletion log.** For every rule removed, merged or shortened: its old heading, what happened to it, and one line why. A safeguard, an approval, a consent or suppression rule, or a limit is never removed because it looks long, old or repeated; if the base is weaker, it stays as a local variance.
4. [agent] **Draft the new overlay.** Put every open decision in one numbered list for the owner, each with a recommendation.
5. [agent] **Independent attack.** A reviewer who did not write the new overlay, given both pinned bases, compares the effective rules before and after (approvals, conditions, limits), including rules the overlay only inherited from the old base. Where the new base is weaker, the old, stronger rule is written into the draft as a local variance and stays in force until the owner explicitly authorises a change; a proposal to relax it goes on the owner's open list and changes nothing by itself, open or closed. The reviewer also looks for any weakened safeguard and any old rule that is not accounted for.
6. [agent, person decides] Restore what the reviewer finds; the reviewer confirms that the final text still requires every old approval, condition and limit, unless the owner has explicitly authorised that change under the existing rules. Then the owner reads the log and the open list and signs, or sends it back.

## Human touchpoints

The owner answers the open list and signs. The reviewer is another person or a separate session with its own identity; the author never reviews the author's own overlay.

## Authority and limits

**Authority, here:** none from this recipe. It changes only drafts. Exposure: a quiet safeguard lost in a rewrite is found only when the harm it prevented happens. Last point to stop: the owner's signature, step 6.

## Chain

Reads from: the old overlay, the old base, the new base. Writes to: the draft overlay, the deletion log and the open list. Hands to: the reviewer, then the owner. Final reader: the owner.

## Private configuration

Where the overlay lives, who may review it, and the owner's signing route. Kept by the adopter.

## Acceptance evidence

On an invented overlay with one planted safeguard that is easy to overlook: the reviewer finds it before the owner is asked to sign; every old heading appears in the new overlay, a move, the open list or the log; an invented old base that needs two approvers and a new base that needs one, with an overlay that only inherited the rule, is found, and the draft still requires two approvers until the owner explicitly authorises a change; a rule shortened without a log line is a fault.

## Evidence level

SPECIFIED. Not yet tested in use. The acceptance check above was run once on a small invented case, with separate author and reviewer agents of one model: every planted safeguard was kept. What would show it works: the same check on a real overlay, done by someone who did not write this recipe.
