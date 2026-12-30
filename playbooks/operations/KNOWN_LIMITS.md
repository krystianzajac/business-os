# Known limits

Template: KNOWN_LIMITS v2

## What this playbook does not do

Not for use on cases about the business's own people. The agents stop, apart from urgent warnings, and the business handles the matter under its own policy. [AGENTS/README.md](AGENTS/README.md) says how.

- It does not design or manufacture engineering specifications (Product and Engineering do), give legal or customs professional advice (qualified local owners do), execute payments (Finance does), set customer account strategy, release or certify quality (Quality does), perform physical work (competent authorised humans do), make HR decisions or replace the organisation's ERP.
- It does not act on plant or devices remotely by default. A separate qualified route and policy would be needed, and none is supplied here.
- It does not claim continuous coverage. No 24/7 service is claimed, and a time-critical route needs incident cover before it is activated.
- A digital or service-only business omits the physical routes with a stated reason. It still needs capacity, supplier commitments, acceptance, continuity and financial exposure control.

## What is not proven

Where this playbook lists a check as "Not run", there is no recorded result for that check on this version. It does not mean that nobody uses the playbooks.

- No agent acceptance test has been passed (A01 to A27 are NOT RUN) and no live integration has been tested. The policy model is checked only by 41 synthetic cases in a single-process oracle. It is not middleware, not a concurrency test and not an authentication or physical inventory control. See [VALIDATION.md](VALIDATION.md).
- The scheduler, provider caps, credentials, shared exposure, WMS and QMS holds, read-back, physical evidence and recovery are SPECIFIED only. INTEGRATED, EXTERNALLY ENFORCED and OBSERVED IN OPERATION are not demonstrated.
- No qualified expert has checked the content, no independent reviewer has reviewed 1.1.0 or 1.1.1 (see [REVIEW.md](REVIEW.md)), and an independent disclosure review is still pending.
- The Common Architecture v0.2 it requires is still a candidate, and compatibility is not asserted. Every condition listed on the first page under "Not met" is still not met.

## What must be in place before live use

- A named Ops owner, a named custodian for any stock, a named qualified Quality owner for any goods, and named after-hours or explicit-absence cover. If any is missing, affected routes stay SHADOW.
- A named person for every row of "People and routes" in [AGENTS/README.md](AGENTS/README.md), the independent person included.
- The existing systems of record for stock, purchasing, orders, capacity, tasks and quality, read access to them, scoped identities, a scheduler or a person who starts each loop, and an authority record held outside the agents' write access. Finance's exposure ledger and payment controls are Finance's own.
- Confirmation of trade, product safety, labour and site, customs, privacy, waste and tax obligations with qualified local owners before the relevant module, and a named competent person for health and safety. This playbook makes no universal legal claim.
- The conditions on the first page, met before any live use.

## Open proposals

Proposal 5 in [UPSTREAM.md](UPSTREAM.md) is open: the reconciliation of Operations standing consequential purchasing with the stricter GTM and Coding authority controls on the approved migration to the Common Architecture v0.2. It is for the maintainers of the shared contract. Proposal 4 is resolved in part, and what is left, the independent identity and direct escalation of a Quality function nested in the organisation, belongs to the Quality playbook. Proposals 1 to 3 were resolved by the common contract.
