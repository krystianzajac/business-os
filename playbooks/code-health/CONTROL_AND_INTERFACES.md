# Control, records and interfaces

Template: CONTROL_AND_INTERFACES v1

## Control boundary

The steward and its helpers use scoped identities of their own. Technically they can read the repositories of the inventory, run approved scanners, open pull requests and comment on trackers. They must not, and the host must be configured so that they cannot: merge into a protected branch, bypass branch protection or required checks, change repository settings or permissions, read production secrets, deploy, or reach production systems. Merging a fix-lane pull request is done by another identity (a person, the owning project or a separate merger identity), never by the steward. The reviewers have read access and can only write review records. Branch protection and required checks at the host are the controls; a prompt, a Write-tool hook or a separate chat is not. None of this is observed yet: before enabling any route past SHADOW, the adopter records, in the capability register, a denied attempt for each item above and the host settings that produced it. Until then the control is SPECIFIED only.

## Records

Records live in the company's existing systems (the repository host, the board, the planning notes) and are listed in [FORMS/](FORMS/README.md): estate inventory, findings register with accepted-risk expiry, fix log, routed task, debt register, monthly health report, estate review record. A handover contains: the item and its ID, the exact commit or evidence, severity, owner, due date, the read-back test that will close it, what was checked and what was not, and the next owner and date.

## Interfaces

| Function | This function gives | This function receives | Boundary |
|---|---|---|---|
| Coding (project agents) | Routed tasks with severity, due date and evidence; for a vulnerability, the security owner's disposition and deadline | Fixes that change behaviour, closed with their own evidence | A receipt is not a fix; closure needs a read-back |
| IT and cybersecurity | Exposed secrets and exploited findings at once; repository vulnerabilities with evidence; the inventory | The security owner's disposition and deadline for each vulnerability; containment, rotation, access decisions | The steward tracks the disposition and the project's remediation, and never rotates or revokes |
| Quality | Findings that are also nonconformities | Audit requests for code records | Quality's records are not edited here |
| Platform and infrastructure (later; until it exists, a named person) | Findings about images and pipelines | Changes to servers and pipelines | Not applicable until the playbook or the person exists |
| Foreman | Missed dates and the maintenance-versus-feature queue | Priority decisions | Cannot accept a risk |
| Project management | The debt register for the weekly planning session | Planning slots | A planned slot is not acceptance of a risk |

## Who decides conflicts

Inside this function, the code steward settles questions of triage and order; a disagreement with a project about the severity or deadline of a vulnerability goes to the security owner, and about risk to the human owner. The Foreman settles only the scheduling of other work, including a maintenance-versus-feature conflict. Where a protected control is involved (branch protection, a required check, a security exception), the control stands until the human owner decides. Between functions, the person named in the private profile decides, and an agent never breaks a tie by itself.
