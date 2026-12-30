# Known limits

Template: KNOWN_LIMITS v2

## What this playbook does not do

Not for use on cases about the business's own people. The agents stop, apart from urgent warnings, and the business handles the matter under its own policy. [AGENTS/README.md](AGENTS/README.md) says how.

- The stop rule above is a new, stricter control in 1.1.0. A case of falsified training or fabricated evidence (a prohibited action, MASTER_PLAYBOOK Q4) may be about what somebody in the business did or hid, and so may trigger it: the agents then stop on that item and say only that it is a matter for the independent person, and the business needs its own route for it. Urgent warnings still go out.
- It does not replace the ERP, MES, ticketing, source control, laboratory systems, certification bodies, engineering gates or incident command of the business. It links to their evidence and does not copy it.
- It is not a certification scheme and makes no claim of conformity. The clause maps in the forms are a convenience. Certification is a separate external process.
- It gives no legal advice and makes no legal determination. Legal or a qualified adviser decides obligations, reporting and recall duties.
- It does not inspect, measure or sign. A competent person does, and agents record what they supply. Hold issue and lift, narrowing of scope, disposition and concession, residual risk acceptance, recall scope, verified restart, CAPA closure and document approval are reserved to qualified humans. No agent makes them, even with an exact approval.
- It gives no universal authorisation for certification, patient or customer safety decisions, physical safety control or regulatory filings.

## What is not proven

Where this playbook lists a check as "Not run", there is no recorded result for that check on this version. It does not mean that nobody uses the playbooks.

- No agent has passed an acceptance test, and no live integration has been tested (AGENT_ACCEPTANCE and LIVE_INTEGRATION: NOT RUN). The policy model is checked by synthetic cases only, and all live control requirements remain SPECIFIED. See [VALIDATION.md](VALIDATION.md).
- No qualified person has checked the product compliance topics or the security readiness list against any standard.
- No qualified expert has checked the content, and no independent reviewer has reviewed 1.1.0 or 1.1.1 (see [REVIEW.md](REVIEW.md)).
- The Common Architecture v0.2 it requires is still a candidate, and compatibility is not asserted. Every condition listed on the first page under "Not met" is still not met.

## What must be in place before live use

- A named qualified Quality human, a named deputy, independent escalation and an auditor independent of each area. If any is missing, affected routes stay in SHADOW and material releases are BLOCKED ([AGENTS/human-roles.md](AGENTS/human-roles.md)).
- A person named for every human role in [AGENTS/README.md](AGENTS/README.md), the independent person included.
- An existing QMS, with read access, scoped identities for each agent and an authority record held outside the agents' write access.
- A hold store protected from delivery identities, and downstream gates (stock allocation, picking, shipping, deployment and service fulfilment) that check the current hold at the last reversible step. If this cannot be shown, there is no unattended release or disposition.
- A scheduler or a person who starts each loop (every loop is NOT AUTOMATED until one is tested).
- Legal or a qualified adviser for the legal and sector obligations, and qualified people for any regulated or safety-critical work.
- The conditions on the first page, met before any live use.

## Open proposals

Two proposals from [UPSTREAM.md](UPSTREAM.md) are not closed. UQ-03 (protected escalation coverage and acknowledgement) is partly resolved by the common contract, and its open part is the common acknowledgement deadline, coverage evidence for serious incidents and the direct route when the commander or delivery owner is conflicted. UQ-04 (cross-functional qualification and evidence freshness) is open: measurement-time validity metadata is not defined centrally. Both are for the maintainers of the shared contract, with Executive and Legal for UQ-03 and Engineering and Ops for UQ-04.
