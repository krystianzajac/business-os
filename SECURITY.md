# Security policy

## Reporting a vulnerability

Report it privately through GitHub's private vulnerability reporting: **Report a vulnerability** on this repository's **Security** tab. If that is not shown, contact the repository owner through their GitHub profile. Never in an issue, pull request or discussion, and with no real credentials, personal data or business records in it.

Include what is affected (file, commit or release), how to reproduce it, and what an attacker could do. We acknowledge within five working days and agree a disclosure date with you.

## Scope

Playbooks, recipes and their checks (scripts/, tests/, every CONTROL/scripts/ and policy model). Most of this repository is guidance: a weakness in what a playbook tells an agent to do (for example, a rule that lets a merge, payment or disclosure happen without the stated check) is in scope, not only code.

Not in scope: deployments run by others, third-party services and dependencies (report those upstream), and findings that need an attacker who already controls the host account.

## Supported versions

Only the current main branch and the latest release receive fixes.
