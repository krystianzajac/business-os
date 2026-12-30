# Known limits

Template: KNOWN_LIMITS v2

## What this playbook does not do

Not for use on cases about the business's own people. The agents stop, apart from urgent warnings, and the business handles the matter under its own policy. [AGENTS/README.md](AGENTS/README.md) says how.

- It does not run departments, keep a second board or ledger, or build bespoke dashboards. The functions own their own execution, and the project management board is the only portfolio view.
- It does not give legal or company secretarial advice. Legal does that. It does not make employment decisions. People and a human do that.
- It does not run the runtime, identities or the stop. IT does that.
- It is not a super-agent. Strategic priority is not spend authority, quality release, legal advice or an employment decision, and it never overrides a protected Finance, Quality, Legal, Security or People control.

## What is not proven

Where this playbook lists a check as "Not run", there is no recorded result for that check on this version. It does not mean that nobody uses the playbooks.

- No agent has passed an acceptance test, and no live integration has been tested. The policy model passes 34 synthetic cases and is serial and in memory. Concurrency, real authentication, board write scope, scheduler behaviour, decision queue delivery and scorecard calculation are not modelled. See [VALIDATION.md](VALIDATION.md).
- No qualified expert has checked the content, and no independent reviewer has reviewed 1.1.0 or 1.1.1 (see [REVIEW.md](REVIEW.md)).
- The Common Architecture v0.2 it requires is still a candidate, and compatibility is not asserted. Every condition listed on the first page under "Not met" is still not met.

## What must be in place before live use

- A named human executive owner and deputy for each legal entity, and an authenticated decision channel. Without an owner the work stays at drafts (`OWNER_UNCONFIRMED`).
- A named person for every row in "People and routes" in [AGENTS/README.md](AGENTS/README.md), the independent person included.
- The existing strategy, board, decision log and risk registers, read access to them, scoped identities for each agent, a scheduler or a person who starts each loop, and an authority record held outside the agents' write access.
- Finance, Legal, Quality, IT and People owners, or a named accountable person for each missing one. Legal advice, company secretarial work and employment decisions are not supplied here.
- The conditions on the first page, met before any live use.

## Open proposals

Five open architecture questions are in [UPSTREAM.md](UPSTREAM.md): who owns the decision and authority ledger, who decides agent role assignment, the definition and owner of the WIP limit, a mandatory next owner and due date on verified outputs, and a general deputy for reserved decisions. They are for the maintainers of the shared contract.
