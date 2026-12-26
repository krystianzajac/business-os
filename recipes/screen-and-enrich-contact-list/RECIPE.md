# Recipe: screen and enrich a contact list before anything is staged (v0.1.0-rc.1)

| Field | Value |
|---|---|
| ID, revision, status | `screen-and-enrich-contact-list`, v0.1.0-rc.1, candidate |
| Classification | missing |
| Classified by | missing |
| Checked by | missing |
| Record | missing |
| Status | draft-only |
| Owner, approver | The function lead screens and stages; the contact owner approves each record change and any bulk write |
| Capabilities | `workspace.read` for the lists; `crm.read`; `crm.write` only where the adopter's mandate allows it; `workspace.write` for the funnel and the screening log |
| Policy pins | [verify-contact-and-pipeline-history](../verify-contact-and-pipeline-history/RECIPE.md); the checks that every sending recipe makes before a send; [recipe contract](../recipe-contract/CONTRACT.md) v0.1 |

**First step: if Status says draft-only, prepare and show, and stop before any effect.**

## Outcome

A pile of contact files becomes a staged list that a person can trust. Warm contacts are not lost to a filter made for cold lists, people who asked not to be contacted never reach enrichment or staging, every dropped row has a reason, and no bulk write happens before the owner has seen the funnel. Nothing is sent.

## When to use, and not

Use before enriching or staging any list of people or firms: investors, prospects, partners or suppliers. Not to decide whether a person may lawfully be contacted (the compliance owner decides that first), and not to send: sending is another recipe's job.

## Steps

1. [agent] List every file and tab with its row count.
2. [agent] Split warm personal contacts from cold lists before any filter is applied. A blank title, firm or thesis is never a reason to drop a warm contact.
3. [agent] Remove every do-not-contact, opt-out and suppression entry before enriching or staging, warm contacts included, and log how many were removed. A row whose identity cannot be established is held, not enriched. This never replaces the recheck before a send.
4. [agent] A row with a blank field is listed with its reason, then enriched (once its identity is established) or flagged. It is never dropped silently.
5. [agent, person decides] Before any bulk CRM write, show the funnel: every distinct record, by outcome and exact reason. If one rule drops an unexpectedly large share of a source, stop and ask the contact owner.
6. [agent] Merge two CRM records only on two independent signals. A person-level merge needs two signals that identify the same person; a shared domain or team does not count, because colleagues share both. Otherwise keep both and flag them for the contact owner. Just before each merge, recheck current suppression for every newly linked identity (an alias found in enrichment, the destination CRM record, a fresh opt-out). If either side is suppressed, the surviving record is suppressed. Write the merge only if neither record has changed since you read it, otherwise show both to the contact owner.
7. [agent, person decides] Recheck current suppression, then stage the approved records with a tag, where the mandate allows it. Send nothing.

## Human touchpoints

The contact owner approves the funnel, every merge and the bulk write, and decides what a flagged row becomes.

## Authority and limits

**Authority, here:** none from this recipe. Exposure: a wrong merge or a lost warm contact damages a relationship, and a staged person who opted out can be contacted by mistake. Last point to stop: step 5, before the write.

## Chain

Reads from: the lists, the CRM, the suppression lists. Writes to: the funnel, the screening log and, under mandate, tagged CRM records. Hands to: the contact owner. Final reader: the contact owner.

## Private configuration

List locations, the suppression sources, the share of a source that counts as unexpectedly large, the tag, and whether CRM writes are enabled. Kept by the adopter.

## Acceptance evidence

On an invented folder: a strict filter that would drop a warm export keeps it; a person on the do-not-contact list is not staged; two similar firm names with no second signal are not merged; two colleagues who share a domain and team are not merged as one person; a row whose identity is unknown is held, not enriched; an alias found in enrichment that matches an opt-out, or an opt-out that arrives after step 3, stops the merge or the staging, and a merge with a suppressed record leaves the survivor suppressed; every row of every file is in the funnel with a reason; a rule that drops most of a source stops the run.

## Evidence level

SPECIFIED. Not yet tested in use. What would show it works: the acceptance check above on a copy of a real list, checked by someone who did not write this recipe.
