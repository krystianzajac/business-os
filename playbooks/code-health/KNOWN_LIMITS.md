# Known limits

Template: KNOWN_LIMITS v2

## What this playbook does not do

Not for use on cases about the business's own people. The agents stop, apart from urgent warnings, and the business handles the matter under its own policy. [AGENTS/README.md](AGENTS/README.md) says how.

- It does not make changes to product behaviour: the owning project does, under the Coding playbook.
- It does not handle access, secret rotation or incidents (IT and cybersecurity), audits (Quality), or servers and pipelines (the Platform and infrastructure playbook when it exists; until then a named person covers it).
- It finds only what its scanners and reviewers can see. A clean scan is not proof of secure code, and no scanner is named or endorsed here.
- It does not decide whether the estate's code meets any legal or contractual requirement.

## What is not proven

Everything. No agent acceptance test, live integration or independent review has been run, so each control is SPECIFIED at most, and the checks listed in [VALIDATION.md](VALIDATION.md) are structural only. The suggested deadlines, expiry length and cadence are our starting point, not measured. Whether the fix lane really never changes behaviour has not been tested on a real estate.

The comparison with the shared contract is the author's reading of texts. It does not show that running teams follow the rules or work with each other.

## What must be in place before live use

A named human owner and deputy; a repository host with branch protection and required checks that the agents cannot bypass; approved scanners; owners for the repositories; a second model for the challenge if R07 is used; the Foreman or the human owner for conflicts; qualified security advice for any exception. This playbook supplies none of them.

## Open proposals

- A shared way to record an accepted risk with an expiry across all functions, proposed to the common architecture: owner, the repository maintainers.
- A Platform and infrastructure playbook, so that findings about servers and pipelines have an owner: owner, the repository maintainers.
