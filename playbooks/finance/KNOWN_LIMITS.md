# Known limits

Template: KNOWN_LIMITS v2

## What this playbook does not do

Not for use on cases about the business's own people. The agents stop, apart from urgent warnings, and the business handles the matter under its own policy. [AGENTS/README.md](AGENTS/README.md) says how.

- It is not an accounting standard, tax adviser, licensed investment manager, payroll system, debt collector, bank, audit firm or replacement ERP. Legal and qualified professionals determine jurisdiction-specific treatment and reserved decisions.
- Agents never release money, change beneficiary master data, release payroll, sign binding terms, make discretionary investments or make legally reserved decisions. Authorised humans do, through the bank's and the ledger's own controls.
- It prescribes no jurisdiction-specific filing or advice. The VAT return form is for the UK only, and a duty in another country needs a local adviser's written confirmation first (R12).
- Fundraising (R10), debt and grants (R11), multi-entity and FX (R12) and equity administration (R14) are optional and off unless mandated. Legal owns registers, resolutions and filings.

## What is not proven

Where this playbook lists a check as "Not run", there is no recorded result for that check on this version. It does not mean that nobody uses the playbooks.

- No agent has passed an acceptance test, and no live integration has been tested. Scenarios A01 to A39 are specifications, NOT RUN. The policy model passes 51 synthetic cases and is not a gateway. See [VALIDATION.md](VALIDATION.md).
- The one-signer payment route is disabled, and its bounded design has had no independent review.
- No tax or legal statement in the templates has been checked by a qualified person.
- No independent reviewer has reviewed this version (see [REVIEW.md](REVIEW.md)).
- The Common Architecture it requires is still a candidate, and compatibility is not asserted. Every condition listed on the first page under "Not met" is still not met.

## What must be in place before live use

- An accountable finance owner, and a named deputy (`incident_backup`) with realistic coverage hours.
- At least two eligible humans for bank maker and checker, and a separate reconciler. With fewer, no payment is released through this playbook.
- The existing ledger, bank, payroll, contracts, CRM and board, with read access, scoped identities for each agent, a scheduler or a person who starts each loop, and an authority record held outside the agents' write access.
- A qualified accountant, and qualified advisers for tax, payroll and legal matters, who confirm dates and treatment from official sources.
- A named person for every row of "People and routes" in [AGENTS/README.md](AGENTS/README.md), the independent person included.
- The conditions on the first page, met before any live use.

## Open proposals

[UPSTREAM.md](UPSTREAM.md) lists four proposals for the shared contract, for the central architect with Finance, Operations and GTM: the commitment lifecycle (partly resolved), the versioned financial handoff envelope (partly resolved), purpose-aware contact arbitration (resolved) and a shared definition of independently controlled humans as writers (open). None is applied, and no shared file was changed.
