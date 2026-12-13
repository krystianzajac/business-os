# Recipe: label financial figures (v0.1.0-rc.1)

| Field | Value |
|---|---|
| ID, revision, status | `label-financial-figures`, v0.1.0-rc.1, candidate |
| Classification | missing |
| Classified by | missing |
| Checked by | missing |
| Record | missing |
| Status | draft-only |
| Owner, approver | The function lead drafts; the accountable owner of the statement approves any use outside the team |
| Capabilities | read access to the authoritative source named on the figure; no payment, posting or filing capability |
| Policy pins | Common architecture v0.2 candidate, revision 2026-11-30 (the five assurance evidence labels; the shared work-state vocabulary, which includes `verified`); [recipe contract](../recipe-contract/CONTRACT.md) v0.1; Finance playbook v1.0 candidate [CORE_RULES.md](../../candidates/finance/CORE_RULES.md) rule 3 where Finance is adopted |

**First step: if Status says draft-only, prepare and show, and stop before any effect.**

## Outcome

Every amount, and every claim about cash, funding, revenue, cost or exposure, that an agent reports carries one figure label, a source, a currency, an as-at time with timezone and an entity. Funding states are never added into cash. Figure labels are never confused with assurance evidence labels.

## When to use, and not

Use whenever a figure goes into a brief, a model, a slide, a data-room answer, a dashboard, a handover or a message. Any function may use it: Finance first, also sales, operations and executive reports.

Not a permission to publish or send the figure. Not a replacement for the five assurance evidence labels of the common architecture, such as SPECIFIED or TESTED LOCALLY: those describe proof that a control works, not a number.

## Figure labels

Exactly one per figure. If two could apply, take the more conservative one for cash and funding.

- **read back**: read by the agent from the authoritative source (bank, ledger, contract store) at the stated as-at time. Named "read back", not "verified": `verified` is a shared work state in the common architecture and keeps that one meaning.
- **estimate**: worked out from read-back inputs by a stated method.
- **assumption**: an input chosen by a person or a model, not observed.
- **interest**: a party said it may provide funds; nothing written binds it.
- **non-binding**: a written indication that does not bind (for example an indicative term sheet or a letter of intent).
- **binding**: a signed commitment that binds, with its conditions stated; not yet paid.
- **received**: cleared funds in the entity's own account, read back from the bank, net of fees.

## The funding rule

Never add interest, non-binding, binding or received amounts together, and never add any of the first three into cash. Report each funding state as its own line with its own total. Only received funds that are read back from the bank count as cash. Missing is not zero: a source that could not be read is reported as unknown, never as nil.

Invented example. Fernhill Software Ltd is a fictional company and every amount is invented.

Entity: Fernhill Software Ltd. Currency: GBP. As at: 2027-01-04 09:00 Europe/London. These three fields apply to every row below.

| Line | Amount | Label | Source |
|---|---|---|---|
| Cash at bank | 60,000 | read back | bank statement; includes the 50,000 received on the next row |
| Of which funding received | 50,000 | received | bank statement, cleared 2027-01-02, net of fees; already in cash at bank, never added again |
| Funding binding, not yet paid | 0 | binding | contract store read back: no signed commitment |
| Funding non-binding | 100,000 | non-binding | indicative term sheet |
| Funding interest | 25,000 | interest | call note |

Wrong: "Cash and funding: 235,000 GBP." It counts the received 50,000 twice and adds interest and non-binding amounts into cash. Right: the table as it stands, with no total across rows.

## Steps

1. [agent] Identify the figure, the entity and the claim being made (cash, funding, revenue, cost, forecast, exposure or other).
2. [agent] Read the authoritative source, or record that it could not be read and why. Never invent a number; missing is not zero.
3. [agent] Assign one figure label from the list above, using the more conservative label where two could apply.
4. [agent] Write next to the figure the label, source and any qualifier, and the currency, as-at time with timezone and entity, either on the same line or once in a header that states it applies to every row. Apply the funding rule: each funding state on its own line, none added into cash.
5. [agent] If the figure travels in a Business Connect message, put only an assurance label in `evidence.label`, and put the figure label in the message body or a finance record. A figure label in `evidence.label` is invalid.
6. [agent, person decides] Use outside the team of cash, runway, binding or received figures waits for the owner of the statement, under the adopter's authority matrix and disclosure owner. The agent prepares and shows; it does not send.

## Human touchpoints

The owner of the statement approves any external statement of cash, runway, binding or received funds. A qualified adviser confirms statutory or contractual figures where the source is their advice.

## Authority and limits

**Authority, here:** none from this recipe. It grants no right to disclose a figure or to change a system of record. An unlabelled figure is not reportable. The funding rule binds only where a person reviews the output or a check enforces it; say which.

## Chain

Reads from: the named authoritative source (bank, ledger, contract store, mailbox, model inputs). Writes to: the draft or private record that carries the figure. Hands to: the owner of the statement. Final reader: the intended audience, after any required approval.

## Private configuration

Entity list, reporting currency, timezone, the authoritative system for each kind of figure, and any local word that must map to a label here. Kept by the adopter.

## Triggered fields

**Inputs and provenance (`sources`):** each figure names its source and as-at time; a figure from a message or attachment is untrusted until read back from the authoritative source.

**Person checks (`reliance`):** financial decisions may rely on these figures, so a person checks external or consequential statements before use.

**Idempotency and reconciliation (`repeat`):** labelling is idempotent. A new source or as-at time makes a new line; never overwrite an earlier figure silently.

## Acceptance evidence

How to check it: take a sample of recent briefs or packs (synthetic ones until real use). Every figure has a label, source, currency, as-at time and entity; no total adds a funding state into cash; a deliberate attempt to add interest to cash is refused; a Business Connect message with a figure label in `evidence.label` fails validation.

## Evidence level

SPECIFIED.

## Origin

Adopter feedback, 7 December 2026. Changed here: "verified" renamed "read back"; pinned to common architecture v0.2; example amounts replaced with invented ones.
