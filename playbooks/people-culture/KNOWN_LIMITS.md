# Known limits

Template: KNOWN_LIMITS v2

## What this playbook does not do

Not for use on cases about the business's own people. The agents stop, apart from urgent warnings, and the business handles the matter under its own policy. [AGENTS/README.md](AGENTS/README.md) says how.

- It is not an employment law adviser, payroll system, background check provider, occupational health service, union negotiator or replacement HR system. Employment law belongs to Legal and the qualified adviser, payroll to Finance and the payroll provider, and access to IT.
- It does not decide hiring, rejection, dismissal, discipline, pay, a human performance outcome or the assignment of an accountable role. The human owner does, with the qualified adviser where required (rule 3 in [CORE_RULES.md](CORE_RULES.md)). Agents prepare evidence, options and logistics.
- Jurisdiction-specific employment law is out of scope. Qualified advisers must verify it at deployment. There is no production readiness and no legal-compliance claim.
- A business with no human staff can omit R02 and R06 to R08 for humans, and still needs R03 for agents.

## What is not proven

Where this playbook lists a check as "Not run", there is no recorded result for that check on this version. It does not mean that nobody uses the playbooks.

- No agent has passed an acceptance test, and no live integration has been tested. The policy model passes 30 synthetic cases, and it checks logic only. It does not model authentication, real identities, concurrency, record tampering, jurisdiction rules, fairness statistics, appeal handling or IT revocation. See [VALIDATION.md](VALIDATION.md).
- Credential isolation CI-01 to CI-10 for People agents has not been run. Real HR system permissions and real board integration are untested.
- No qualified expert has checked the content, and no independent reviewer has reviewed this version (see [REVIEW.md](REVIEW.md)).
- The Common Architecture it requires is still a candidate, and compatibility is not asserted. Every condition listed on the first page under "Not met" is still not met.

## What must be in place before live use

- A named human people owner with a deputy, and a route to a qualified HR or employment law adviser, before any human-facing route leaves SHADOW.
- The business's own HR record, payroll, identity directory, task board and restricted case record, with the access level of each recorded. Agents hold no write access to HR sensitive fields, payroll, identity grants or the case record.
- Scoped identities for each agent, a scheduler or a person who starts each loop, and an authority record, stop and revocation held outside the agents' write access.
- An independent reviewer with a different identity from the author, and for material agent role decisions preferably a different vendor. Without one, material agent role decisions are held.
- A named person for every row of "People and routes" in [AGENTS/README.md](AGENTS/README.md), the independent person included, and a human backup for the urgent path with realistic coverage hours.
- Finance, Legal and IT owners, or a named accountable person for each missing one.
- The conditions on the first page, met before any live use.

## Open proposals

Four proposals in [UPSTREAM.md](UPSTREAM.md) are open, all for the maintainers of the shared contract: (1) common §5 names People as owner of role assignment records and IT as owner of identity and the directory (central architect with IT); (2) independent review across vendors for material decisions where roles concentrate (central architect); (3) the agent lifecycle as a shared contract (central architect with all leads); (4) one shared definition of management overhead (with Executive and Mission Control).
