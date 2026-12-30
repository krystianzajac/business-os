# Known limits

Template: KNOWN_LIMITS v2

## What this playbook does not do

Not for use on cases about the business's own people. The agents stop, apart from urgent warnings, and the business handles the matter under its own policy. [AGENTS/README.md](AGENTS/README.md) says how.

- It does not replace the software sprint board, CRM, ledger, quality system, contracts or requirements of the business. Project management owns the board, the RAID log, coordination and the acceptance record pointer, and nothing else. Those systems belong to Engineering, Sales and CX, Finance, Quality, Legal and Product.
- It does not approve domain work, assert or reserve capacity, or promise spend, dates or scope to customers. The owner of the function concerned does.
- It does not give legal, financial, safety or regulated-work advice. Regulated work needs qualified human boundaries and the jurisdiction determined on installation.

## What is not proven

Where this playbook lists a check as "Not run", there is no recorded result for that check on this version. It does not mean that nobody uses the playbooks.

- No agent has passed an acceptance test, and no live integration has been tested. The policy model is checked only by synthetic cases (67 pass). Scheduling, enforcement, live boundaries, holds, contact slots and reservations are untested. See [VALIDATION.md](VALIDATION.md).
- No qualified expert has checked the content, and no independent reviewer has reviewed 1.1.0 or 1.1.1 as a whole; it was compared with the 1.0.0 text (see [REVIEW.md](REVIEW.md)).
- The Common Architecture v0.2 it requires is still a candidate, and compatibility is not asserted. Every condition listed on the first page under "Not met" is still not met.

## What must be in place before live use

- A named sponsor and acceptance owner for each project, and a named Executive owner for the WIP limit and priority. Without them the project stays a draft.
- The existing board, with read access, a named human channel, scoped identities for each agent, a scheduler or a person who starts each loop, and an authority record held outside the agents' write access.
- A named person for every human role in [AGENTS/README.md](AGENTS/README.md), the independent person included.
- Finance, Legal, Quality, Engineering and IT owners, or a named accountable person for each missing one. Legal, Finance and IT are not assumed irrelevant when personal data, money or systems are touched.
- The conditions on the first page, met before any live use.

## Open proposals

Proposal 3 from [UPSTREAM.md](UPSTREAM.md) is open: an explicit inventory of board automation triggers, and conditional writes against the source revision, in the capability register. It is for the maintainers of the shared contract. The two earlier proposals were resolved by the common contract.
