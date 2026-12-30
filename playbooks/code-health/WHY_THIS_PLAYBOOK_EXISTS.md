# Why this playbook exists

Template: WHY_THIS_PLAYBOOK_EXISTS v1

## The problem

Code that already exists decays: libraries age, vulnerabilities are published, tests become flaky, and shared repositories change under the projects that use them. Each project looks after its own change, so what nobody owns, and what crosses projects, is looked after by nobody. Findings pile up, and a risk accepted once is never looked at again.

## Lessons built in

- A scan nobody triages is noise, so every finding becomes fix, route, owner action on a host setting or accept-with-evidence.
- An accepted risk that never expires becomes a permanent exception, so it expires and returns to triage.
- A task marked done is not a fix, so a finding closes on a read-back from its source.
- A "safe" automatic update can change behaviour, so the fix lane has a second agent's review and a hard boundary: tests unchanged.
- A repository with no owner is a risk in itself, so zero unowned repositories is a measure.
- A single model reviewing the whole estate repeats its own blind spots, so its findings are challenged by another.

## Design choices and trade-offs

One steward for the estate keeps records in one place, at the cost of a single point of failure, so the steward's powers are narrow and reviewed. The fix lane trades some speed for safety by requiring a second agent. The whole-estate review costs time and money and is optional. A small business can start with R01, R02 and R04 and leave the rest out.

## What success looks like

After three months an owner would see: no repository without an owner, no critical finding past its date without a message to the Foreman, a monthly health report with trends, a trustworthy test suite, and accepted risks with expiry dates. The measures are in [MASTER_PLAYBOOK.md](MASTER_PLAYBOOK.md).
