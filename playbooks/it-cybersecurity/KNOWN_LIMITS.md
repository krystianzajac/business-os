# Known limits

Template: KNOWN_LIMITS v2

## What this playbook does not do

Not for use on cases about the business's own people. The agents stop, apart from urgent warnings, and the business handles the matter under its own policy. [AGENTS/README.md](AGENTS/README.md) says how.

- It is not a security certification, a compliance attestation, a SIEM product or a replacement identity provider, and it makes no claim of complete prevention.
- It does not make a legal breach determination. Legal decides reporting and disclosure with the security owner.
- It does not cover physical security, or product security engineering, which Engineering owns.
- It does not own delivery gates, code review or release, which Coding owns. IT owns the organisation baseline that those gates rely on.
- It does not replace the business's own identity provider, inventory, incident record, board or secret store (rule 13 in [CORE_RULES.md](CORE_RULES.md)).

## What is not proven

Where this playbook lists a check as "Not run", there is no recorded result for that check on this version. It does not mean that nobody uses the playbooks.

- No agent has passed an acceptance test, and no live integration has been tested. The policy model checks synthetic cases only. See [VALIDATION.md](VALIDATION.md).
- The model does not prove real authentication, signatures, token formats, provider revocation latency, concurrency, distributed leases, audit integrity, host isolation, detector quality, physical containment or any agent's behaviour.
- The scheduler, the watchdog, machine health, repository protection sweeps, backup restores and the out-of-band channel are specified and have not been installed or run.
- No qualified expert has checked the content, and no independent reviewer has reviewed this version (see [REVIEW.md](REVIEW.md)).
- The Common Architecture v0.2 it requires is still a candidate, and compatibility is not asserted. Every condition listed on the first page under "Not met" is still not met.

## What must be in place before live use

- A named human security owner, a separate credential owner (a person or a contracted provider) and an incident commander with a deputy, with the actual human incident hours stated. If no human cover exists, high-risk routes stay held.
- An existing identity provider, inventory, incident record, board and secret store, with read access, and an issuer that agents cannot modify.
- Scoped identities for each agent, a proven isolation profile, a scheduler or a person who starts each loop, and an authority record held outside the agents' write access.
- Legal advice on incident reporting and disclosure, and Finance and People owners for the interfaces in [CONTROL_AND_INTERFACES.md](CONTROL_AND_INTERFACES.md).
- The conditions on the first page, met before any live use.

## Open proposals

Five proposals in [UPSTREAM.md](UPSTREAM.md) are open: host isolation for consequential routes, a standing containment class, a containment state vocabulary, isolation profile labels, and protection as evidence. Each is for the Chief Architect, with IT, and none is applied.
