# Known limits

Template: KNOWN_LIMITS v2

## What this playbook does not do

Not for use on cases about the business's own people. The agents stop, apart from urgent warnings, and the business handles the matter under its own policy. [AGENTS/README.md](AGENTS/README.md) says how.

- It is not a law firm, a source of legal advice, a compliance certification, a court or regulator interface, a replacement contract lifecycle system, document management or e-signature system, a standing legal department or a privilege guarantee, and it holds no jurisdiction-specific legal content (the non-goals in "Scope" in [MASTER_PLAYBOOK.md](MASTER_PLAYBOOK.md)). Advice and reserved legal activities belong to the named qualified owner, and signing, filing, accepting terms, waiving, settling, disclosing and representing the business belong to an authorised human (CORE_RULES.md rules 2 and 3).
- It does not own the customer message, the remedy, the money or the employment decision (CORE_RULES.md rule 12). Customer experience, Finance and People do.
- The forms support qualified advice and never replace it. None states a current threshold, fee, deadline or limit as fact; the qualified owner confirms each one for the configured jurisdiction before anyone relies on it ([FORMS/README.md](FORMS/README.md)).

## What is not proven

Where this playbook lists a check as "Not run", there is no recorded result for that check on this version. It does not mean that nobody uses the playbooks.

- Only a synthetic policy model has been run (30 cases, serial and in-memory). It encodes routing rules, not law. Concurrency, real identity or e-signature verification, a real browser or connector denying an "I agree" control, jurisdiction content, deadline rules of any real jurisdiction, document hashing, register synchronisation, scheduler behaviour and privilege as a legal question are not modelled. No agent acceptance test and no live integration has been run. See [VALIDATION.md](VALIDATION.md).
- No qualified legal practitioner has checked the content, and no independent reviewer has reviewed 1.1.0 or 1.1.1 (see [REVIEW.md](REVIEW.md)).
- The Common Architecture v0.2 it requires is still a candidate, and compatibility is not asserted. Every condition listed on the first page under "Not met" is still not met.

## What must be in place before live use

- A named human legal owner with a deputy, and a qualified owner or adviser for each jurisdiction and matter type in use, confirmed in writing. This playbook gives no legal advice and supplies neither.
- Named authorised signatories for each entity, document class and value, a company secretary or whoever files where one is configured, and a named backup for each of these people with realistic availability near deadlines.
- The business's existing contract, document and board systems with read access, registers kept in them, a scheduler or a person who starts each loop, and an authority record held outside the agents' write access.
- Scoped agent identities that hold no e-signature, filing, regulator or court portal, outbound legal mailbox, vendor sign-up or payment credential, and no browser session that can reach an "I agree" control, with a negative test showing it.
- A named person for every row of "People and routes" in [AGENTS/README.md](AGENTS/README.md), the independent person included.
- The conditions on the first page, met before any live use.

## Open proposals

Five questions in [UPSTREAM.md](UPSTREAM.md) are open. Each is for the maintainers of the shared contract: standing essential-notice determinations and a named deputy (Q1); who may accept vendor, platform or API terms (Q2); who owns the publication gate (Q3); an optional legal hold reference in the common record (Q4); and a common definition of qualified owner (Q5).
