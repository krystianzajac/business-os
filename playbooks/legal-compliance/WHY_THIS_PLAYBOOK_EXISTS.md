# Why this playbook exists

Template: WHY_THIS_PLAYBOOK_EXISTS v1

## The problem

Agent-run businesses create legal exposure quickly and quietly. An agent signs up for a tool and clicks "I agree". Another publishes a repository with no licence decision. A third sends a reminder that reads like a waiver. None of these feels like legal work at the time, and each can bind the business. Most of it is preventable with a few registers, a calendar and a clear rule about who may commit the business.

## Lessons built in

General rules this package builds in:
- Review the ownership of contributed and agent-generated material before choosing a licence. The authorised owner approves the choice, and it applies only on publication. Private material is not licensed.
- A trade mark screen informs a human decision; it is not a clearance opinion.
- Check vendor subscription terms (for example "interactive use only") against the intended automated use before anyone relies on them for unattended agent work.
- Keep publication separate from private development merges. A merge to a private main branch is not a release to the public, and the publication gate has its own ownership, licence and secrets review.

Fictional examples: a supplier contract renews automatically unless notice is given 90 days before the end date; the register computes the notice deadline, alerts the owner well ahead and records the human decision. A counterparty returns a "signed" PDF whose text differs from the approved version; the signature route holds it as suspected tampering. A manager says "we accept the risk, skip the notification"; risk acceptance can't waive a legal duty, so the matter goes to the qualified owner with the deadline.

## Design choices and trade-offs

So this function is a small capability, not a legal department. It keeps the registers accurate, watches deadlines, prepares research and drafts, and routes judgement to a qualified human and commitments to an authorised signatory. It doesn't give legal advice, doesn't decide what the law requires in a jurisdiction, and never speaks for the business to a court, regulator or counterparty.

Design challenge before drafting: we rejected a standing team of legal agents (one Lead on event and weekly triggers plus a pooled specialist is enough for most businesses), a new contract lifecycle tool (use the existing document store, board or contract system), and any agent authority to accept terms, even low-value click-through terms. That last one is deliberate. Click-through acceptance is the most common way an agent binds a business without anyone noticing, and the value of a subscription says nothing about the rights it gives away.

Trade-offs: register maintenance and internal reminders can earn standing autonomy; anything external or binding stays human-executed. Research is useful only if it's honest about jurisdiction, source and date, so every research note carries them and is labelled unverified until a qualified person reviews it. Small businesses can run this with a founder, an external adviser on call and a shared spreadsheet or board; scale by matter volume and regulatory exposure, not by headcount.

## What success looks like

What an owner should notice after three months, if it works. This is an aim: no business has used this playbook yet, so none of it has been observed. Obligations are discharged or decided before their deadlines, with early warnings acknowledged on time. Vendor terms are checked before an agent relies on them, and no agent accepts terms. A signed copy matches the approved text. Questions that need a qualified person wait for that named person and are not answered by guesswork. The measures are in "Measures" in [MASTER_PLAYBOOK.md](MASTER_PLAYBOOK.md), and none of them is met by skipping a review.
