# Master playbook v0.1.1

Template: MASTER_PLAYBOOK v1

## Scope

**Owns:** the estate inventory; scans and triage; the findings register with accepted-risk expiry; the fix-it-yourself lane; routing behaviour-changing findings to project owners with severity deadlines and following them up; the health and release notes of shared base repositories; the health of the regression suites; the periodic review of the whole estate; the technical debt register; the monthly health report.

**Optional:** the whole-estate review and the shared base repository route start only when the owner switches them on. A company with one repository may keep one inventory line and skip R05.

**Does not do:** changes to product behaviour (the owning project, under the Coding playbook); access, secrets handling and incident response (IT and cybersecurity); nonconformities and audits (Quality); servers and pipelines (the Platform and infrastructure playbook when it exists; until then a named person covers it); choosing between a feature and maintenance (the Foreman); anything touching production, money, customer data or a security exception (the human owner).

Writing for people. For anything another person will read, follow the [copywriting recipe](../../recipes/copywriting/RECIPE.md); your brand book wins where they differ.

## Roles

| Role | Owns | Cannot do |
|---|---|---|
| Code steward (the Lead) | The inventory, findings register, fix log, debt register and monthly report; the fix lane; follow-up of routed tasks; shared base repository health | Change product behaviour, accept a risk, merge work it authored, touch production, money, customer data or a security exception, approve its own work |
| Fix reviewer | An independent check of each fix-lane pull request on its frozen commit | Review work it wrote or helped to write, merge, or review its own repair |
| Fix-lane merger (a person, the owning project or a separate merger identity) | Merging a reviewed steward-authored pull request within the owner's recorded scope | Merge without the reviewer's PASS on the frozen commit and green required checks, or merge work it authored |
| Security owner (IT and cybersecurity) | The one accountable disposition and deadline for each repository vulnerability and exposed secret | Be replaced by the steward on severity or deadline |
| Estate reviewer | The deep review of each repository in the whole-estate review, with findings and evidence | Act on its own findings before they are challenged |
| Project agents (Coding playbook) | Fixes that change behaviour in their project; the routed tasks they accept, by the due date | Set their own severity, or close a routed task without read-back |
| Foreman (engineering head) | Settles when maintenance and new features compete for the same time; receives missed dates | Accept a risk or approve production, money, customer data or security exceptions |
| Human owner, with a deputy | Everything touching production, money, customer data and security exceptions; every accepted risk; the decisions marked *owner decides* | Be replaced by an agent decision |
| Devil's advocate | Challenges anything the team does, where a challenge is warranted | Approve or edit the work, or hold up sound work |

A small team combines the steward with the estate reviewer, and the fix reviewer with the devil's advocate only if that identity never reviews a pull request or a finding it helped to write. The steward never reviews its own fix-lane pull request, and the estate reviewer's findings are challenged by a different model. If no independent reviewer is available, the fix lane is BLOCKED: the steward keeps scanning and routing, and opens no fix-lane pull request for merge.

## Risk, authority and modes

Local classes map to the common classes and are always written by name, never by number. Risk is not authority. The highest realistic consequence wins, and an unknown rises to OWNER_DECISION until triaged.

| Local class | Common class | Example and who decides |
|---|---|---|
| READ_ONLY | INTERNAL_LOW | Inventory, scan, triage draft, report. The steward |
| FIX_LANE | ROUTINE_BOUNDED | A patch-level dependency update or a test failure caused outside the test files, with test files and gates unchanged and a second agent's review. The steward proposes; a different identity merges; the merge scope is *owner decides* |
| ROUTED_CHANGE | NEW_OR_CHANGED | A finding whose fix changes behaviour, a breaking change to a shared base repository. The owning project decides how, the steward proposes the severity and follows up |
| OWNER_DECISION | CONSEQUENTIAL | An accepted risk, a security exception, anything touching production, money or customer data, a missed critical date. The human owner |
| PROHIBITED | PROHIBITED | Hiding or editing a finding, weakening a gate, using or copying a found secret, scanning systems the business does not own. Never executed |

Modes: every route starts DISABLED or SHADOW. SUPERVISED means a person confirms each effect. CONTROLLED_AUTONOMOUS is only for the fix lane, only after the owner records it, and only for the bounded kinds of change the owner listed. HUMAN_EXECUTED means a person does the step.

**Owner decides: who may merge fix-lane work, and what.** The steward never merges its own work. Our starting point, not measured: a person or the owning project merges, and only after the fix reviewer's PASS on the frozen commit and green required checks. The owner may instead name a separate merger identity, with a daily number, for fix-lane pull requests only; the owning project merges everything else. The named field is `fix_lane_merge_scope` in the private profile ([FORMS/PRIVATE_PROFILE.md](FORMS/PRIVATE_PROFILE.md)); if it is empty, nothing is merged by an agent.

**Severity.** One scale for every finding, vulnerability or not:

| Level | Test | Example |
|---|---|---|
| critical | Harm is happening or one step away | An exposed secret; an actively exploited vulnerability |
| high | A mandatory control is absent or can be bypassed, or a flaw can be exploited now, with nothing else in the way | A required secret scan that can fail without blocking a merge; a reachable vulnerability with a known exploit |
| medium | The same weakness, but another control is shown to stop the harm, or the flaw is reachable only with effort or a precondition | The same scan, where a required job that depends on it blocks the merge; a vulnerable library in a path that needs a precondition |
| low | Hygiene; no direct path to harm | An outdated library with no known vulnerability; a dependency licence with unclear terms and no known conflict |

A missing or optional required check is rated by the test, and the rating names the other control or says there is none. A check that is not itself required still blocks if a required job depends on it and fails when the check fails, is skipped or is cancelled; a required job that is merely skipped does not block. To rate a missing mandatory scan below high, record evidence from the workflow that the merge verdict succeeds only when the scan succeeded: failed, skipped and cancelled each hold the merge. A required check tied to no source app is an inventory finding, not a lower rating: a same-named status from another source must also pass, but the check's own source is not fixed. The steward proposes the level with its reason. The security owner sets it for a vulnerability; the human owner confirms it for anything else. Only that person may lower it, in writing, citing evidence that meets the lower row. Accepting a risk that is left unchanged is a separate decision with its own approval and expiry (R02).

**Owner decides: severity deadlines.** They apply to findings the steward routes. A repository vulnerability has one accountable disposition and deadline, set by the security owner; the steward tracks that disposition and the owning project's remediation, and uses the deadlines below only where the security owner has set none. Our starting point, not measured: critical 2 working days, high 10 working days, medium 30 days, low at the next planned change or within a quarter. These are placeholders to be replaced from the first baseline. Fields: `deadline_critical`, `deadline_high`, `deadline_medium`, `deadline_low`.

**Owner decides: how long an accepted risk lasts.** Our starting point, not measured: no more than 90 days, shorter for critical and high. Field: `accepted_risk_max_days`.

## GOALS, LOOPS and GRAPHS

### The sequence

The Executive sets approved outcomes and limits -> the Lead turns them into GOALS and exception-driven LOOPS -> specialists plan GRAPHS -> the devil's advocate challenges material plans -> the verifier checks the frozen plan and result -> an authorised executor or person acts -> the result is read back from its source -> it is reconciled with the functions it affects -> the Lead measures, learns and adjusts the GOALS.

The security owner holds the disposition and deadline of every repository vulnerability, the Foreman holds the step "decide when maintenance and features compete", the project agents hold their behaviour fixes, and the steward holds every other step; the human owner holds each decision above. What proves a result is a read-back from the source: a clean rescan, a merged commit on the default branch, a task closed by the owning project with its own evidence.

**Capture before closing.** Before the Lead closes a piece of work, it asks: did we invent a process that is ours and hard to copy, such as a triage rule, a way of proving a change kept behaviour or a scan script? If so, the agent drafts an entry for the [Intangible Assets Register](https://github.com/krystianzajac/business-os/blob/main/templates/intangible-assets-register/INTANGIBLE_ASSETS_REGISTER.md) and the owner approves it. Legal checks the protection of each entry, and Finance reviews the cost-to-rebuild figures every quarter. The register is private. Its contents never go in a public repository.

### GOALS

Each GOAL records: approved outcome, owner, measure, baseline, target, deadline, limits it must not break, budget and review date.

Example (fictional company Hollowbrook, nine repositories): the goal "no critical finding is older than its deadline", with owner the human owner, measure "open critical findings by age", baseline Unknown (the first scan measures it, due in week one), target zero overdue, deadline the end of the first quarter, limits "no behaviour change through the fix lane", budget "no new paid scanner", review at each monthly report. Records live in the findings register ([FORMS/FINDINGS_REGISTER.md](FORMS/FINDINGS_REGISTER.md)) on the company's existing board.

### LOOPS

Each LOOP records: owner, trigger, last success, next due, time and cost limit, number of attempts, who hears about a missed run, and the fallback.

| Loop | Trigger | What it checks | Result and who gets it | Automated, or NOT AUTOMATED and who starts it |
|---|---|---|---|---|
| Estate inventory update | Weekly | Repositories, owners, languages, dependencies, shared base repositories, users of each | A diff of the inventory to the steward's weekly note; a repository with no owner goes to the human owner | NOT AUTOMATED: the code steward starts it |
| Scan | Weekly and on every release | Vulnerabilities, outdated libraries, licences, secrets, container images, on redacted output | New findings triaged; a scan that did not run is reported as a missed run to the human owner | NOT AUTOMATED: the code steward starts it |
| Fix-lane queue | Daily when work is waiting | Open fix-lane pull requests, review state, required checks | Merge-ready list to the fix-lane merger | NOT AUTOMATED: the code steward starts it |
| Routed-task follow-up | Daily | Routed tasks against their due dates | A reminder to the project; a missed date to the Foreman the same day | NOT AUTOMATED: the code steward starts it |
| Accepted-risk expiry | Daily | Expiry dates in the findings register | An expiring or expired item back to triage, and to the human owner | NOT AUTOMATED: the code steward starts it |
| Shared base repository notice | A breaking change is proposed | Users of the repository and the migration note | Notice to every dependent project before the change | NOT AUTOMATED: the code steward starts it |
| Regression health | Monthly | Suite run time, flaky tests, coverage trend, tests that never fail | A section of the monthly health report | NOT AUTOMATED: the code steward starts it |
| Whole-estate review | Periodic (our starting point, not measured: each quarter) | Deep review of every repository, then a challenge on a different model | A challenged findings list to the human owner and the Foreman | NOT AUTOMATED: the code steward starts it |
| Debt register review | Weekly planning session | Owner, cost of leaving and proposed date of each item | Decisions recorded in the planning notes | NOT AUTOMATED: the code steward prepares it |
| Weekly self-improvement retro | Weekly, with the recipe `weekly-retro` (see below) | This function's failure signals and its metric | The code steward and the human owner | NOT AUTOMATED. The code steward starts it |

### GRAPHS

Each step records: owner, what must come first, how it is accepted, deadline, limits, number of attempts and next action. Steps live on the existing board.

Main chain: scan or review result -> triage (fix, route, owner action on a host setting or accept-with-evidence) -> then one of four paths. Fix: pull request with tests -> fix reviewer on the frozen commit -> merge by a different identity -> read-back on the default branch -> for a vulnerability that affects a deployed version, verification of the deployed version -> finding closed. Route: task to the owning project with severity and due date -> the project's own Coding process -> follow-up -> read-back by rescan -> for a vulnerability that affects a deployed version, the deployed-version check in R04 against the release record -> closed, or a missed date to the Foreman. Owner action: routed task to the human owner with the setting, the wanted value and a due date -> daily follow-up -> the owner changes the setting -> read back from the host -> closed. Accept: evidence and expiry drafted -> devil's advocate challenges -> human owner approves, with name and date -> expiry date set -> back to triage at expiry. A blocked step holds only the steps that depend on it.

### First-week setup

1. **Goals.** The Lead proposes one to three GOALS from the owner's approved outcomes. The owner approves them. Done when each has an owner, a measure, and a baseline or a date to measure one.
2. **Loops.** The Lead sets up every loop in the table above. For each automated loop, run it once on time and once as a missed run, and check that the right person hears about the miss. Mark every other loop NOT AUTOMATED and name who starts it.
3. **Graphs.** Specialists put one GRAPH for each goal on the existing board. Done when every step has an owner and a way to accept it, and no step waits on itself.
4. **Dry run.** Take one real item through the whole sequence in SHADOW, with the challenge, the check and the read-back. Change nothing outside the workspace.
5. **Review.** The Lead shows the owner the goals, the loop states, the board and the dry run. The owner decides what may start.

The first goal area is the inventory and the first scan, in SHADOW. The first loops to set up are the weekly inventory, the weekly scan and the accepted-risk expiry check. The item for the dry run is one patch-level dependency update in one low-risk repository, taken through triage, pull request and fix review, then stopped before merge. If none exists, route a documentation or workflow-pin change instead, or record NOT RUN with the reason.

## Priorities and decision queue

Order of work: 1. an exposed secret or an actively exploited vulnerability (urgent path below); 2. critical findings past or near their date; 3. accepted risks about to expire; 4. broken tests that block a project's release; 5. high findings, then the fix-lane queue; 6. shared base repository notices; 7. debt register items and the rest.

One queue goes to the human owner: each entry has the question, the options, a recommendation, the evidence, the deadline and the effect of delay. Maintenance against feature time goes to the Foreman in the same format. Silence is never consent. The urgent path for an exposed secret or an actively exploited finding is the immediate warning in CORE_RULES.md, to the human owner first and to the IT and cybersecurity function, with the first step only.

## Safe action protocol

For any effect outside the workspace (a pull request merge, a routed task in a project's tracker, a repository setting; the steward never carries out the merge of its own work): freeze the intent (the exact commit or task text) -> confirm the mandate and its limits -> reserve what it uses (the daily merge number, a project's agreed time) -> check again just before acting (base, required checks, the review still valid, no new owner objection) -> act once -> read back from the repository host -> reconcile with the findings register and the fix log -> close. While a result is unknown, the affected finding stays open, nothing else is merged into the same repository by this playbook, and the outcome is looked up before any retry.

## Measures

| Measure | Formula and source | What it must not hide |
|---|---|---|
| Open critical and high findings by age | Count of open findings of those severities, grouped by days open, in the findings register on the weekly scan date | An item moved to "accepted" or "routed" to leave the count: also report accepted and overdue ones |
| Median time to fix | Median days from first seen to read-back closure, per severity, over the last 90 days | Closing without read-back; a median that ignores findings still open |
| Flaky test count | Tests that failed and then passed on rerun in the last 30 days, per repository, from CI history (R06 gives the run-level proxy) | A quarantine that hides a test: report quarantined tests with their expiry |
| Dependency age | Median and oldest days since a dependency's latest release was available, per repository, from the lock files | Pinning to avoid updates: report pins with a reason and date |
| Repositories with no owner | Repositories in the inventory with no named owner, divided by all repositories. Target zero | A repository left off the inventory: compare with the host's own list for the owner's scope (R01) |
| Fix-lane changes that changed behaviour | Fix-lane merges later reverted or found to change behaviour, divided by fix-lane merges, per quarter. Target zero | The harm measure: a fast fix lane that breaks things shows here |
| Accepted risks past expiry | Accepted findings with an expiry date earlier than today, from the register. Target zero | Extending an expiry without the owner's approval |

## Weekly self-improvement retro

- **Failure signals:** a finding closed without a read-back; an accepted risk past its expiry date; a fix-lane pull request that turned out to change behaviour; a routed task past its due date with no message to the Foreman; a repository with no owner in two weekly inventories in a row
- **Metric:** median days from first seen to read-back closure for critical and high findings, with the number of fix-lane changes that had to be reverted beside it

### Retro duty

Hold one every week with the recipe [`weekly-retro`](../../recipes/weekly-retro/RECIPE.md), which has its own check.
