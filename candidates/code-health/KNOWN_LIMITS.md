# Known limits

Template: KNOWN_LIMITS v2

## What this playbook does not do

Not for use on cases about the business's own people. The agents stop, apart from urgent warnings, and the business handles the matter under its own policy. [AGENTS/README.md](AGENTS/README.md) says how.

- It does not make changes to product behaviour: the owning project does, under the Coding playbook.
- It does not handle access, secret rotation or incidents (IT and cybersecurity), audits (Quality), or servers and pipelines (the Platform and infrastructure playbook, not yet published).
- It finds only what its scanners and reviewers can see. A clean scan is not proof of secure code, and no scanner is named or endorsed here.
- It does not decide whether the estate's code meets any legal or contractual requirement.

## What is not proven

Almost everything. One read-only sweep (R01 and R02) has been run on real repositories; no other route, loop, acceptance scenario or independent review has, so each control is SPECIFIED at most, and the checks listed in [VALIDATION.md](VALIDATION.md) are structural only. The suggested deadlines, expiry length and cadence are our starting point, not measured. Whether the fix lane really never changes behaviour has not been tested on a real estate.

## What must be in place before live use

A named human owner and deputy; a repository host with branch protection and required checks that the agents cannot bypass; approved scanners; owners for the repositories; a second model for the challenge if R07 is used; the Foreman or the human owner for conflicts; qualified security advice for any exception. This playbook supplies none of them.

## Open proposals

- A shared way to record an accepted risk with an expiry across all functions, proposed to the common architecture: owner, the repository maintainers.
- A Platform and infrastructure playbook, so that findings about servers and pipelines have an owner: owner, the repository maintainers.
