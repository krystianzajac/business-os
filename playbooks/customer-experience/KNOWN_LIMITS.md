# Known limits

Template: KNOWN_LIMITS v2

## What this playbook does not do

Not for use on cases about the business's own people. The agents stop, apart from urgent warnings, and the business handles the matter under its own policy. [AGENTS/README.md](AGENTS/README.md) says how.

- It does not replace the business's own CRM, helpdesk, ERP, incident management, quality system or product analytics. Customer experience owns the case, the customer outcome and the customer contact history, and nothing else. Settlement and financial exposure belong to Finance, stock and dispatch to Ops, holds and controlled defect records to Quality, defects and releases to Engineering, requirements to Product, contracts and rights to Legal, incident, security, identity and the runtime to IT, and the renewal or expansion offer to GTM.
- It does not replace qualified emergency response, give legal determinations, run sales campaigns, deploy software or firmware, or authorise financial exposure.
- A generic CX agent never executes a hazardous physical command, a critical service isolation or restoration, a destructive reset, a privileged access change or a firmware release (rule 6 in [CORE_RULES.md](CORE_RULES.md)).
- It does not promise a 24/7 service. A loop is real only with an installed scheduler, verified coverage and a fallback; otherwise it is NOT AUTOMATED and a named human performs it.
- It does not set jurisdiction-specific legal deadlines or warranty terms. Its defaults are conservative and are not a bespoke SLA.

## What is not proven

Where this playbook lists a check as "Not run", there is no recorded result for that check on this version. It does not mean that nobody uses the playbooks.

- No agent has passed an acceptance test, and no live integration has been tested: all acceptance cases A01 to A36 are NOT RUN. The policy model is checked only by synthetic cases (82 assertions passed). Scheduling, enforcement, identity and tenant controls, contact and finance reservation, incident coverage, actual-state read-back, model privacy and recovery are SPECIFIED only. See [VALIDATION.md](VALIDATION.md).
- No qualified expert has checked the content, and no independent review of this version has been done, apart from the comparison of the 1.0.0 text with version 1.1.0 (see [REVIEW.md](REVIEW.md)).
- The Common Architecture v0.2 it requires is still a candidate, and compatibility is not asserted. Every condition listed on the first page under "Not met" is still not met.

## What must be in place before live use

- A named accountable CX owner, a relationship owner and contact policy owner with a deputy, and at least one human who can answer customers in staffed hours. A named incident owner with a tested backup, and a remedy holder other than the person who handles the case. If any is missing, the affected route stays in SHADOW (see [AGENTS/human-roles.md](AGENTS/human-roles.md)).
- The existing helpdesk, CRM and knowledge base, with read access first; scoped identities for each agent; a scheduler or a person who starts each loop; an authority record held outside the agents' write access; and an independent stop.
- Qualified advice on the points this playbook leaves to the owner: Legal for deadlines, rights and exemptions, a privacy owner for what data may reach a model provider, and a qualified technical or safety owner for any remote action.
- Finance, Ops, Quality, Engineering, Product, Legal and IT owners, or a named accountable person for each missing one.
- The conditions on the first page, met before any live use.

## Open proposals

Two proposals in [COMPATIBILITY.md](COMPATIBILITY.md) are open, CX-UP-03 and CX-UP-04: an optional shared safety-critical command boundary with actual-state evidence fields for cyber-physical teams, and common event and idempotency conformance fixtures after the Common Architecture v0.2 is adopted. Both are for the central architect, with Engineering and Quality for CX-UP-03. CX-UP-01 and CX-UP-02 are resolved by the common contract.
