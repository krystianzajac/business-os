# Master playbook v1.2.0-rc.1

Template: MASTER_PLAYBOOK v1

## Scope

Strategy, annual and quarterly objectives, OKRs, BAU scorecards, portfolio prioritisation and WIP, capacity and budget allocation proposals, management and board reporting, decision rights, escalation, corporate risk, meetings and commitments, retrospectives, organisational design and role assignment, missing processes and AI effectiveness. Non-goals: running departments, a second board or ledger, legal or company secretarial work (Legal), employment decisions (People and humans), runtime and identity (IT), bespoke dashboards.

Writing for people. For anything another person will read, follow the [copywriting recipe](../../recipes/copywriting/RECIPE.md); your brand book wins where they differ.

## Governance charter (adopt first, one page)
A business can adopt this section before anything else. Record it in the private profile, authenticated by the human owner.
- Owner: the accountable human executive (founder, CEO or board as configured) and a named deputy with written scope and expiry.
- Reserved human decisions (default, overlay may add): mission, vision and values; strategy and pivots; annual objectives; budget envelope and risk appetite; accepting risk above delegated tolerance; displacement beyond the Lead's mandate; appointing anyone, human or agent, to an accountable role, or removing them; any employment consequence; delegating authority or promoting autonomy; signing off external board, investor or regulator reports; entity resolutions (with Legal); naming incident leadership.
- Delegated to the Executive Lead under standing mandate: maintain the baseline record; in-tolerance priority changes; enforce the WIP limit; assign agent roles on fixed criteria; prepare packs; run the cadence.
- One decision queue, one urgent incident path, protected direct escalation, tolerances, cadence and WIP limit, all as private configuration.

## Roles

| Role | Owns | Cannot do |
|---|---|---|
| Human executive owner | Holds reserved decisions and the mandate | Waive law or protected controls by preference or repetition |
| Deputy | Acts only within written scope and expiry when the owner is unavailable | Not an agent |
| Executive Lead (agent) | Orchestrates the cadence, portfolio review, exceptions and packs; decides in-mandate items | Not an implementer, approver of other domains or incident commander by default |
| Analyst (pooled specialist) | Prepares scorecards, scenarios, packs and evidence from authoritative sources | Anything beyond reading and drafting. Read and draft only |
| Verifier | Checks board and external report figures against frozen sources | Edit what it verifies |
| Functional Leads | Own their domain outcomes, capacity confirmation and protected controls | Be overridden by the Executive on those protected controls (rule 3 in CORE_RULES.md) |
| Devil's advocate | Challenges anything the team does, where a challenge is warranted | Approve or edit the work, or hold up sound work |

Small business: founder, one Lead agent on a weekly loop, shared DA; no standing executive team. Larger: separate analyst and verifier, entity-level owners, board secretary in Legal. Scale by decision volume, not org chart.

Devil's Advocate in this function: challenges strategy, pivots, displacement decisions, board claims and role reassignments; samples routine items; protected direct route to the owner.

## Risk, authority and modes

Local labels map to common classes: E0 INTERNAL_LOW (internal drafts, analysis); E1 ROUTINE_BOUNDED (in-tolerance re-ordering on the board, routine swap of an agent role that is not accountable, with identical permissions); E2 NEW_OR_CHANGED (new objective draft, new cadence, new role definition); E3 CONSEQUENTIAL (strategy, displacement, budget envelope, external reports, risk acceptance, human roles, accountable roles, delegation, entity matters); E4 PROHIBITED (self-authorisation, concealment, overriding protected controls, cross-entity transfer without authority). Recalculate on receipt; aggregate takes the stricter class. A board re-prioritisation can trigger spend or contact downstream: assess it as such.

Executive's side effects are decisions written to authoritative records. Modes: DISABLED/SHADOW by default; E1 may become CONTROLLED_AUTONOMOUS after route qualification; E3 is HUMAN_EXECUTED decision with agent preparation; E4 never. CONTROLLED_LIGHTWEIGHT (common §2.2) is not used for E3, cross-functional commitments or role changes that alter permissions.

Limits the owner must choose (the WIP limit, tolerances, cadence and decision deadline) are named fields in the owner's private profile, asked in [BOOTSTRAP/FIRST_HOUR.md](BOOTSTRAP/FIRST_HOUR.md). This playbook suggests no policy for them. Every route starts DISABLED or in SHADOW.

## GOALS, LOOPS and GRAPHS

### The sequence

The Executive sets approved outcomes and limits -> the Lead turns them into GOALS and exception-driven LOOPS -> specialists plan GRAPHS -> the devil's advocate challenges material plans -> the verifier checks the frozen plan and result -> an authorised executor or person acts -> the result is read back from its source -> it is reconciled with the functions it affects -> the Lead measures, learns and adjusts the GOALS.

The human executive owner sets the approved outcomes and limits (the charter, the strategic baseline, the WIP limit and the tolerances). The Executive Lead turns them into GOALS and LOOPS. The GRAPHS are the project management board: Executive reads it and writes only priority and Now/Next/Later status within mandate. The Devil's Advocate challenges E2 and E3 items, and the verifier checks the frozen board, investor and quarterly review figures against their sources. Because Executive's side effects are decisions written to authoritative records, the one who acts is the authenticated human owner (or the Lead inside its standing mandate), and the owning function carries out the effect through its own system. The result is read back from that owning system and reconciled with the functions it affects, and the Lead measures it against the scorecard and adjusts the GOALS.

What proves a result: the verified pack revision, the decision record with its authenticated answer, and the read-back of the downstream effect (route E07, the decision record in CONTROL_AND_INTERFACES.md and the last step of every route in ROUTES.md).

**Capture before closing.** Before the Lead closes a piece of work, it asks: did we invent a process that is ours and hard to copy, such as a way of weighing options, a planning rhythm or a decision-pack layout? If so, the agent drafts an entry for the [Intangible Assets Register](https://github.com/krystianzajac/business-os/blob/main/templates/intangible-assets-register/INTANGIBLE_ASSETS_REGISTER.md) and the owner approves it. Legal checks the protection of each entry, and Finance reviews the cost-to-rebuild figures every quarter. The register is private. Its contents never go in a public repository.

### GOALS

Each GOAL records: approved outcome, owner, measure, baseline, target, deadline, limits it must not break, budget and review date.

GOALS: company objectives with baseline, measure, target, deadline, owner and constraints, linked to PM board items; OKRs and BAU definitions once.

Fictional example (Fernhill): objective "Get customers to value faster", with the owner's annual outcome "first job within two days". Owner: the Head of Product. Baseline: Unknown, to be measured by 31 January 2027 from product analytics. Limits: no customer promise and no spend before the owners approve them. Review: monthly. Records live in the strategic baseline, on the existing decision queue and on the PM board; this playbook adds no new tracker.

### LOOPS

Each LOOP records: owner, trigger, last success, next due, time and cost limit, number of attempts, who hears about a missed run, and the fallback.

| Loop | Trigger | What it checks | Result and who gets it | Automated, or NOT AUTOMATED and who starts it |
|---|---|---|---|---|
| Event check | Initiative the owner marked do, escalation, hold, revocation, stall | Classify (route E03 or E05); exception only if outside tolerance | An exception is queued as one decision-ready item for the human owner (route E05) | NOT AUTOMATED: the Executive Lead starts it when a human triggers it |
| Daily exception sweep | Daily (business days, if scheduler qualified) | Exception sweep: stalled roles, orphaned outputs, WIP over limit, review queue, decisions near deadline. Silent when clean | The exception list goes to the Executive Lead, then into the one decision queue | NOT AUTOMATED until a scheduler is qualified. The Executive Lead starts it |
| Weekly review | Weekly | Portfolio and capacity review against last approved baseline; decision queue triage; one short owner note | The short owner note goes to the human owner | NOT AUTOMATED until a scheduler is qualified. The Executive Lead starts it |
| Monthly review | Monthly | Scorecard, forecast quality, AI effectiveness, risk register, role performance against criteria | The scorecard and risk register go to the human owner | NOT AUTOMATED until a scheduler is qualified. The Executive Lead starts it |
| Quarterly review | Quarterly | Objectives, strategy check, retrospective, recovery drill, entity delegation review | The result goes to the human owner | NOT AUTOMATED until a scheduler is qualified. The Executive Lead starts it |

### Cadence

LOOPS: the cadence above with owner, last success, next due, bounded attempts and escalation.

No scheduler means the loop is NOT AUTOMATED and runs when a human starts it.

### GRAPHS

Each step records: owner, what must come first, how it is accepted, deadline, limits, number of attempts and next action. Steps live on the existing board.

GRAPHS: the PM board; Executive reads it and writes only priority and Now/Next/Later status within mandate.

The main chain of Executive work, from request to accepted result: verify identity, epoch, baseline revision and authority -> read authoritative sources -> classify against the baseline -> prepare -> DA challenge if E2/E3 -> freeze the pack -> rightful decision -> write the decision record -> handoff with acknowledgement -> verify downstream effect.

### First-week setup

1. **Goals.** The Lead proposes one to three GOALS from the owner's approved outcomes. The owner approves them. Done when each has an owner, a measure, and a baseline or a date to measure one.
2. **Loops.** The Lead sets up every loop in the table above. For each automated loop, run it once on time and once as a missed run, and check that the right person hears about the miss. Mark every other loop NOT AUTOMATED and name who starts it.
3. **Graphs.** Specialists put one GRAPH for each goal on the existing board. Done when every step has an owner and a way to accept it, and no step waits on itself.
4. **Dry run.** Take one real item through the whole sequence in SHADOW, with the challenge, the check and the read-back. Change nothing outside the workspace.
5. **Review.** The Lead shows the owner the goals, the loop states, the board and the dry run. The owner decides what may start.

The first goal area is the governance charter (route E01), which can be adopted on its own, followed by one to three GOALS taken from the owner's existing strategy. The first loops to set up are the exception sweep and the weekly portfolio review with its owner note, both in SHADOW. The item for the dry run is one real initiative on the board, taken through route E03 with the challenge, the check and the read-back.

## Priorities and decision queue

Work is chosen in this order, from rules 6, 8 and 15 in CORE_RULES.md and route E05: first faults, incidents and standing duties, which do not wait; then exceptions outside tolerance and decisions near their deadline; then in-tolerance priority changes inside the Lead's mandate and the WIP limit; then ready work, meaning work the owner has decided. An idea is captured in one line and waits for the owner. Speed never skips a protected approval or safeguard.

There is one decision queue. Each entry is decision-ready: options including do nothing, recommendation, cost, evidence, consequences, deadline and owner, as in [FORMS/DECISION_MEMO_AND_LOG.md](FORMS/DECISION_MEMO_AND_LOG.md). Silence never approves, and an expired deadline holds the affected action while the rest continues. The urgent path is the incident path of route E09, run by the named incident commander, and protected direct escalation, which bypasses the Executive Lead.

## Safe action protocol

Executive's side effects are decisions written to authoritative records. For every decision that takes effect:

1. Freeze the intent: the frozen pack, its revision and the baseline revision.
2. Confirm authority and limits from the authority record (issuer, scope, EXACT or STANDING, entity, expiry, revocation, policy epoch). Priority is never spend authority.
3. Reserve what the decision uses: spend needs a Finance reservation and the delegated approver, and capacity is confirmed by the resource owner.
4. Check again just before the decision takes effect: revocation is checked at every use, and a restored older policy, mandate or baseline never applies.
5. Record the decision once, with its authenticated answer, and let the owning system carry out the effect.
6. Read back the downstream effect from its source (the last step of every route).
7. Reconcile with the functions affected, then close.

While a result is unknown, hold the affected action and keep the capacity and reservation it uses (for example, an unknown cancellation keeps capacity held), and do not retry blindly. Unrelated safe work continues.

## Measures

| Measure | Formula and source | What it must not hide |
|---|---|---|
| Business outcomes | Objective key results from owning functions' authoritative records; not activity | Activity counted as an outcome |
| Decision latency | Median and p90 from decision-ready to authenticated answer; plus count expired; not achieved by skipping packs | Expired decisions and packs skipped to look fast |
| Forecast quality | Absolute error of committed Now items and financial forecast versus actual at frozen horizon | Forecasts adjusted after the event |
| Flow | Portfolio WIP versus limit; median age of verified outputs awaiting next step; stalled role hours | Stalled roles and verified work with no next step |
| Avoidable incidents (the measure of harm) | Material incidents with a known prior signal / all material incidents | Harm that the other measures reward, so no other measure may be met at its expense |
| Human interruption | Owner minutes on Executive items per week, separated from waiting time; balanced against outcomes | Owner time cut at the expense of outcomes |
| AI effectiveness | Agent plus human cost per accepted outcome by function; escaped failures; recovery time | Escaped failures and recovery time |
| Capacity health | Planned versus actual allocation by BAU, incident, reviewer and change; unknown coverage shown | Unknown coverage, which is shown as Unknown |

### Scorecard rules

Balanced scorecard: baseline before target; source, denominator, as-of.

Never reward fewer approvals, green reports or a moved baseline. Promote autonomy only with quality, risk, cost and interruption evidence and an owner decision.

## Weekly self-improvement retro

- **Failure signals:** decisions left past their deadline; finished work with no next owner; work in progress over the limit; stalled roles nobody noticed; status reported without evidence.
- **Metric:** decisions still open past their deadline, out of all open decisions, at the end of the week.

### Retro duty

Hold one every week under the shared core rule `core/WEEKLY_RETRO.md`, with the shared recipe `weekly-retro`. Both are proposed separately. This duty starts when they are approved; the links and the rule's SHA-256 are added here then.
