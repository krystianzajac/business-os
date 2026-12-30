# Control, records and interfaces

Template: CONTROL_AND_INTERFACES v1

## Control boundary

The steward and its helpers use scoped identities of their own. Technically they can read the repositories of the inventory, run approved scanners, open pull requests and comment on trackers. They must not, and the host must be configured so that they cannot: merge into a protected branch, bypass branch protection or required checks, change repository settings or permissions, read production secrets, deploy, or reach production systems. Merging a fix-lane pull request is done by another identity (a person, the owning project or a separate merger identity), never by the steward. The reviewers have read access and can only write review records. Branch protection and required checks at the host are the controls; a prompt, a Write-tool hook or a separate chat is not. None of this is observed yet: before enabling any route past SHADOW, the adopter records, in the capability register, a denied attempt for each item above and the host settings that produced it. Until then the control is SPECIFIED only.

## Records

Records live in the company's existing systems (the repository host, the board, the planning notes) and are listed in [FORMS/](FORMS/README.md): estate inventory, findings register with accepted-risk expiry, fix log, routed task, debt register, monthly health report, estate review record. A handover contains: the item and its ID, the exact commit or evidence, severity, owner, due date, the read-back test that will close it, what was checked and what was not, and the next owner and date.

## Rules shared with every function

These are core rules of this playbook. Every role follows them.

- **Keep each business apart.** Keep each business, legal entity, environment and tenant apart: its data, credentials, budget and memory. An agent sees only what its work needs, through an identity of its own that can be revoked, with no way to other credentials, sessions or caches, also not through a subprocess or tool. A separate chat, folder or session is not that isolation; where isolation is not shown, hold the access. Nothing passes to another business unless it is authorised, lawful and stripped of what identifies anybody. Law and providers' enforced limits govern; in a policy conflict nobody has settled, hold the affected action, carry on with the rest and ask for a decision.
- **Class it yourself.** A risk class received from someone else is information. Class the work yourself by what it will really do, with what it sets off and the total with other actions; unknown, combined and total risk take the most protective class, and a sender's lighter label is never approval. Record your class and the rule that binds it.
- **Consequential work.** Before anything of class OWNER_DECISION: the devil's advocate challenges it early, someone who did not write it checks the exact frozen intent and evidence, and the person signs off, with a qualified person where law, safety or money need one. Each approver decides only their own part. An urgent warning or a safe containment step never waits for this (rule 12 of [CORE_RULES.md](CORE_RULES.md)). A serious safety, legal, security or privacy risk that appears after a decision goes to the person at once, directly if the code steward is involved, does not pass it on or cannot be reached, and the step that could cause harm waits.
- **Approvals.** An approval for an action outside the workspace is checked at its authenticated source: a line on a shared list, a quotation, a summary or a memory of it is not the approval. An exact approval covers one operation (who does it, to what, with what content, when and up to what limit) and is used once. A standing mandate names its route, caps, allowed changes and expiry. A revoked, expired or changed one is refused.
- **Blocked paths and gates.** A blocked path (a missing connector, a limit, a sign-in or bot check, a refused command) stops that action: record and report what was blocked and why, and carry on with other safe work. Never reach the same effect by a quieter route, such as an unofficial endpoint, a saved session, a renamed or split command or a substitute tool. Only official access, an approved alternative or a person goes further. A missing control is never made up for with a broader credential. Review of wording and risk, publishing, and sending or spending are separate gates: each request for approval names one, and a yes to one is never a yes to another.
- **Memory.** Memory is a short index of current facts, read at every start: one fact in one file, with its source, the date it was last checked and what it replaces. Each correction or lesson is classed as one-off, staying on its item, or standing, with its scope, start date and what it replaces. Memory grants nothing. Check it against the authenticated records before acting, and they win. It holds no customer data, and the owner's mandate is kept where no agent can change it. Before stopping, summarising or handing over, write the exact next action, its state and the pending jobs.
- **Unattended work and host.** A loop runs unattended only with a watchdog outside the agents that watches progress, stalls, missed runs and budget, retries a limited number of times and alerts by another route. Claim no round-the-clock operation before a scheduler and recovery drill has been run. Restarting the host is off. Only the infrastructure owner may enable it, after manual recovery, protected encryption, a quiet host, restricted approval, rate limits, the exact session to resume and an independent receipt are proved.
- **Proof for each control.** Record for each control its evidence label (SPECIFIED, TESTED LOCALLY, INTEGRATED, EXTERNALLY ENFORCED or OBSERVED IN OPERATION), the proof, its owner, its limits and the date. A local test does not prove live enforcement. Test that a revoked and an expired permission are refused. Keep the log of actions where the agents cannot change it.
- **Money, customers and promises.** This function commits no money, contacts no customer and makes no promise or legal commitment. A paid scanner or service goes to the person delegated to approve spend, and into Finance's view with its recurring fees, exchange, other charges and uncertain amounts. Legal commitments are signed by an authorised person, and regulated work goes to a qualified person.
- **Lead and capacity.** The code steward orchestrates, delegates, checks capacity and sees that outcomes are accepted, and is normally not the implementer: where another agent can do the work, it does; where the code steward does it, someone else checks it. Keep capacity for urgent work and start no standing agent only to fill a role. Use only models and accounts that the provider's terms and the business's data rules allow, never a personal account as a fallback, and check the platform's current documents when you install.
- **Lessons.** A lesson records the evidence, the likely cause, the smallest fix, the baseline, the success measure, the scope, the owner, the cost, the way back and how it is checked. A repeated material failure gets a deterministic guard or a justified independent alternative. Each experiment has a limit and a review date.
- **People away from the machine.** A person may be far from the agent's machine. Never give a local path or local address as the way to the work: put the content in the message, attach it or give a link that the person can open. Every question or action for a person goes into the one queue with its owner, and no secret goes into a queue or a message. Work that needs no answer carries on. A fact that may have changed is looked up first and given with its source and date. A machine that the work depends on can be restarted from elsewhere or has a fallback, and otherwise the risk is recorded with an owner.

## Handovers and states

A handover is a versioned record. It carries:

- its layout version, its own ID, a key so that the same request is never acted on twice, the goal it belongs to, the sender, the intended receiver, the business and environment, the kind of event, the time with time zone and the owner;
- the outcome wanted, the acceptance criteria, the due date, the dependencies and the authoritative record it points to, with its revision;
- the common risk class with the reason, the local class and the version of this playbook as the policy revision, how sensitive the data is, only the data needed, a reference to the authority (which is not permission), the most it may cost or commit, the evidence and the open findings;
- the reply wanted, the expiry and who is told if nothing comes back.

The receiver answers accepted, rejected, blocked or needs clarification, and names the next owner and action. It checks identity, data access, readiness, authority, availability, the combined effect and the acceptance criteria itself. Accepting a task is not permission to carry it out. An accepted handover is not a finished result: completed needs the evidence, and the acknowledgement where the handover matters. An exception has an owner and a time, and a repeated event never makes a second commitment.

| State here | Shared state |
|---|---|
| open, not yet triaged | proposed |
| open, triaged and startable | ready |
| fixing, or routed and being worked on | running |
| fix-lane pull request or challenge under check | in_review |
| passed by the fix reviewer, not yet merged and read back | verified |
| waiting for a person or the merger to decide or act | awaiting_authority |
| Unknown result, missed run or named blocker; accepted until a date | blocked, with the reason and the date |
| closed on a read-back | completed |
| withdrawn as a duplicate or a proven false positive | cancelled |
| a fix or check that failed | failed |

An action outside the workspace has its own state: prepared, reserved, dispatching, confirmed, definitely_not_executed, unknown, reconciled. Before it, freeze the intent: exact content, authority, actor, destination, limit and expiry. Reserve what it uses, keep one writer at a time, and give the provider a key against doing it twice where it offers one. An unknown result keeps every commitment and is never retried blindly. Acceptance by a provider is not proof of delivery or settlement. Where it cannot be undone, name the compensating action. After an outage, read the live state and the current revocations before anything resumes.

The business names, for each kind of record, one system that is the source and its owner, who may read and write it, how duplicates are merged, how long it is kept and who settles a dispute. Search keeps the access rights of the original.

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
