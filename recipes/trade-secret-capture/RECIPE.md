# Recipe: capture and protect trade secrets (v0.1.0-rc.1)

| Field | Value |
|---|---|
| ID, revision, status | `trade-secret-capture`, v0.1.0-rc.1, candidate |
| Classification | write, external, sensitive, irreversible, control, reliance, sources, waiting |
| Classified by | missing |
| Checked by | missing |
| Record | missing |
| Status | draft-only |
| Owner, approver | The business owner owns the register and approves each entry and access list; each secret's named owner keeps its handling rules; a qualified adviser confirms any legal position |
| Capabilities | `register.write` for the private register only; `access.read` for the systems that hold the secrets; changes to access stay with the system's administrator |
| Policy pins | Common architecture v0.1 sections 1 and 6 (minimum necessary data; no live secrets in packages); [recipe contract](../recipe-contract/CONTRACT.md) v0.1 |

**First step: if Status says draft-only, prepare and show, and stop before any effect.**

## Outcome

Know-how that gives the business an advantage is identified and recorded in a controlled private register, each item with an owner, an access list and handling rules. It stays out of public repositories, AI prompts and shared tools, and access is reviewed whenever someone leaves.

## When to use, and not

Use when a business first takes stock of what it knows that others do not (for example a method, a recipe, a supplier term, a pricing model or a process), when new know-how is created, and when people join, change role or leave. Not as legal advice on whether something is protectable: a qualified adviser decides that. Not for credentials, which belong in a secrets manager, or for personal data, which follows the privacy process.

## Steps

1. [agent] With each function owner, list candidate know-how: what gives an edge, would be costly if a competitor had it, and is not already public. Record only a short description of each, never the secret itself, in a draft list.
2. [agent, person decides] The business owner decides which items enter the register. For each: a name that does not reveal the content, an owner, where the full content lives, who may access it and why, and handling rules (for example no copies outside the named system, no use in AI tools, no sharing without a signed confidentiality agreement). Write the register only if it is unchanged since you read it; otherwise read it again, merge, and say so.
3. [agent] Compare each item's access list with the access the holding system actually grants. Report differences to the item's owner; the system's administrator makes any change after the owner decides.
4. [agent, person decides] Draft, in the private register only, a proposed block list (item names and agreed markers) for public repository scans, AI tool prompts and shared drives. Before the markers leave the register, only the business owner and the item's owner see them; the business owner decides whether to proceed and the authorised administrator of each tool installs them. The item's owner verifies the control took effect from the administrator's evidence, and the agent confirms by reading where its read access allows. Where no tool can enforce it, the rule binds by instruction only and the register says so.
5. [agent] When someone joins, changes role or leaves, list every register item they can access. On leaving, the item owners confirm removal, and the administrator removes access; the agent checks by reading the system afterwards.
6. [agent, person decides] Review the register on a fixed cadence: items no longer secret or no longer useful, access lists that grew, rules that are not followed. The business owner decides changes.
7. [person] On any suspected disclosure, the business owner decides the response with a qualified adviser. The agent records the facts and does not contact anyone outside the business.

## Human touchpoints

The business owner decides what enters the register and approves access lists. Item owners decide handling rules. Administrators change access. A qualified adviser advises on legal protection and on any suspected disclosure.

## Authority and limits

**Authority, here:** none from this recipe. It records descriptions, compares access and reports. It never changes access, installs or changes a control in any tool, reads the secret content, or contacts anyone outside the business. Exposure: the register itself shows what the business values, so it is held with the strictest access the adopter has, enforced by that system's permissions. Last point to stop: before any change to access or any message about a disclosure. A disclosed secret cannot be made secret again.

## Chain

Reads from: function owners' answers, the holding systems' access lists, the people directory. Writes to: the private register. Hands to: item owners, and administrators (access changes and proposed block lists, after the business owner decides). Final reader: the business owner, and anyone deciding a legal or employment matter from the register.

## Private configuration

The register's location and access, item owners, holding systems, block-list markers, review cadence. Kept by the adopter, never in a public repository.

## Inputs and provenance

Access lists are read from the holding systems, not from memory or a message. Leavers come from the people directory or the people owner, with the date.

## Preflight

The register is in a private system with access limited to the business owner and named item owners; the agent's access is read-only for holding systems and write only for the register; no secret content is in the agent's working notes or prompts.

## Timeout and stop

A leaver's access review is due by their last day. Overdue items escalate to the business owner. Stop and report on finding secret content in a public or shared place; do not move or delete it without the owner's decision.

## Idempotency and reconciliation

One register entry per item, by its ID. Access comparisons are read-only and safe to repeat. After an access change, read the system again to confirm before recording it as done.

## Fallback

If a holding system cannot report its access list, the item's owner confirms it by hand and the register records that. If the item owner is away, the business owner acts.

## Person checks

The business owner checks each new entry and access list. An item owner checks each access comparison before any change is requested. A qualified adviser checks any legal statement.

## What it never does

It never copies the secret itself into the register, a prompt, a ticket, a chat or a public repository. It never changes anyone's access, accuses anyone of disclosure, contacts a former employee or a competitor, or claims an item is legally protected.

## Acceptance evidence

How to check it: open the register. Each item has an owner, a holding system, an access list and handling rules, and none contains the secret itself. Pick one item and compare its access list with the holding system: they match or the difference is reported. Pick the last leaver: every item they could access has a dated removal confirmed by reading the system.

## Evidence level

SPECIFIED.
