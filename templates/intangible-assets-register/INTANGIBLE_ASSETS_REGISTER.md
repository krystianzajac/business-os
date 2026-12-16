# Intangible Assets Register

Version 1.0.0. Owner: the business owner. Change log: 1.0.0, first version.

A short list of what the business has made that is valuable and not a thing you can touch: its campaigns, code, know-how, brand and data. It shows what the business owns, who made it, how it is protected and what it would cost to build again.

This file is a template. Copy it to a private place, delete the example row and fill in your own entries. Never put a filled-in register in a public repository.

## The privacy rule

The register is private, and only named people can open it. It shows what the business values, and a trade secret stays a secret only if the business takes reasonable steps to keep it secret. So:

- Keep it where only the business owner and the named owners of entries can read it. Controlled access means the system's own permissions, not a promise.
- Never put the register, or any entry from it, in a public repository, a shared drive link, a ticket, a chat or an AI tool that others can read.
- Record where an asset lives and why it matters. Never copy a trade secret itself into the register.
- Never record personal data. A dataset enters the register by name and description only.

Where it is kept is the business's choice: a spreadsheet, a database, or a Markdown or CSV file in its own private repository. If you have no preference, use a private Markdown file, a copy of this one.

## What to record, and when

| Type | What it is | Fed by | Record it when |
|---|---|---|---|
| Marketing asset | Campaigns, copy, case studies, decks, ideal customer profiles and personas | GTM | A new one is finished and approved |
| Software and inventions | Features, algorithms, data models and tools that could be intellectual property | Coding | A change is new and hard to copy |
| Know-how and SOPs | Processes, checklists, recipes and pricing models that are unique to the business | Every department | Someone invents a process that others could not easily copy |
| Brand | Names, logos and domains | GTM, Legal | One is chosen, bought or registered |
| Data | Datasets, evaluation sets and insight. Never personal data | Any function that builds one | One is built or becomes worth keeping |

The check is part of each playbook's done step. The agent drafts the entry. The owner approves it. Nothing enters the register without that approval.

## Each entry

| Field | What to write |
|---|---|
| ID | A short number, such as IA-001. Never reused |
| Type | One of the five types above |
| Name | A name that does not reveal the content |
| What it is | One or two plain sentences |
| Owner or creator | The person who answers for it, and who or what made it (a person, an agent, a supplier) |
| Date | When it was made or first used |
| Where it lives | The system and place that holds the full content |
| Why it is valuable | What is unique, and what a competitor could not copy easily |
| Protection | Public, Confidential, Trade secret, or To assess (see below) |
| Cost to rebuild | Hours of people time and agent spend, with currency and the date it was measured. Take them from time and spend records, not from a guess. Write Unknown, with a date to find out, when there is no record |
| Review date | When the entry is next checked |
| Approved by, date | The owner who approved the entry |

### Protection

- **Public.** Meant to be seen by anyone, such as a published campaign or a logo.
- **Confidential.** Shared only with people who need it, under a duty to keep it private.
- **Trade secret.** Valuable because it is secret, and kept secret by reasonable steps: limited access, handling rules and agreements.
- **To assess.** Not yet decided. Use this for anything that might be patentable and for anything that might be a trade secret. Legal checks it before the asset is shown to anyone outside the business, in a demo, an article, a public code release or a customer trial. Showing something in public first can end the chance to protect it.

Copyright in what the business writes, draws or codes arises automatically. The register still records it, because it shows what the business holds. It does not prove who owns what. For that, and for any legal question, take advice from a qualified person.

## Who does what

- **The agent** drafts each entry from the work it has just finished, and fills the cost to rebuild from the records it can read.
- **The owner** approves, changes or refuses each entry.
- **Legal** checks the protection of each entry, and always before a to-assess asset is disclosed.
- **Finance** reviews the cost to rebuild figures every quarter, and corrects any that no longer match the records.
- **The business owner** reviews the whole register on the review dates, and decides what to retire.

## The register

Copy this table into your private register. The first row is an invented example. Delete it.

| ID | Type | Name | What it is | Owner or creator | Date | Where it lives | Why it is valuable | Protection | Cost to rebuild | Review date | Approved by, date |
|---|---|---|---|---|---|---|---|---|---|---|---|
| IA-000 | Know-how and SOPs | Example: supplier price check | A weekly method that compares supplier quotes with the last three orders and flags a rise above the agreed limit. Invented example. | Example owner (operations lead); drafted by an agent | 2026-11-03 | Private wiki, page "Supplier price check" | Cuts quote checking from half a day to ten minutes. The limit rule is not published anywhere | Trade secret | 14 hours of people time and about 40 of agent spend; measured 2026-12-01 | 2027-03-01 | Example owner, 2026-11-10 |

## Related records

- Licences, ownership and name screens: the legal playbook's IP and licence register.
- Inventions and trade secrets: the legal playbook's invention and know-how record, and the recipe `trade-secret-capture`, which controls who may open each secret.
