# Deployment and recovery

Template: DEPLOYMENT v1

## First week

1. Do the first-week setup of GOALS, LOOPS and GRAPHS in MASTER_PLAYBOOK.md.
2. Create a separate private workspace and environment, copy the disabled profile, and set up the decision and emergency channels. Confirm the business model, offer catalogue, goals, constraints, claims, data classes and the legal and channel matrix ([OPERATIONS/DEPLOYMENT_RUNBOOK.md](OPERATIONS/DEPLOYMENT_RUNBOOK.md), installation steps 1 and 2).
3. Inventory the real tools and permissions, remove direct writes from every agent except the controlled executor interface, and set budget, exposure, contact and review limits with an independent stop (steps 2 and 3).
4. Appoint the author, devil's advocate, verifier, RevOps and executor contexts. Independent review stays mandatory for a firm of any size (step 4).
5. Run SHADOW with representative tasks, compare with a human baseline, then enable specific routes at supervised level with exact one-use approvals (step 5).

## Capability register

For each role and tool, record: the identity in use, what it can read and write, proof of what it cannot do, the scheduler or NOT AUTOMATED, rate limits, idempotency and read-back, revocation, secrets mechanism, logging, sandbox proof, how to stop it, its owner and the fallback. Record what was observed, never what is assumed. The full register is in [OPERATIONS/BOOTSTRAP_AND_RUNTIME.md](OPERATIONS/BOOTSTRAP_AND_RUNTIME.md). A tool that cannot be shown to be scoped keeps its agent in planning, analysis and drafting; execution goes to a separately verified service or a person.

## Phased enablement

Autonomy levels are per role, route and channel: L0 shadow, L1 supervised (an approval for each action or finite batch, exact versions only), L2 bounded repeats of approved work, L3 elevated (bounded new variants within approved messaging, audience, claims, offers, channels and spend). The Lead proposes a promotion with an audit sample, the completed acceptance tests, incident history, quality and economic results, scope and rollback. A suggested pilot, not a universal threshold: at least two review cycles and twenty representative verified actions with no material incident, every control working and the quality thresholds met. The owner decides and signs, and tests the stop control and the rollback on every promotion. An incident, drift or a failed control sends the route back a level. A change of role, system, provider or model means qualifying it again. See [OPERATIONS/AUTHORITY.md](OPERATIONS/AUTHORITY.md).

## Emergency stop

The accountable owner, the incident contact and the Lead can each stop the agents with the stop control, which is independent of any agent and of the queue. Test it at every promotion and whenever the host or the tools change. After a stop: unrelated safe work (research, drafts, analysis) carries on; in-flight actions that cannot be cancelled are listed with the most exposure they can still cause; the Lead and the incident contact reconcile them against the sources before anything restarts. No accepted provider operation is promised to reverse instantly. See [OPERATIONS/CONTROL_PLANE.md](OPERATIONS/CONTROL_PLANE.md) and [SECURITY/INCIDENTS_AND_ACCESS.md](SECURITY/INCIDENTS_AND_ACCESS.md).

## Recovery and resume

After a crash, restart, restore or outage, before work resumes: restore into a fenced environment with the stop control on and a new policy epoch; take current revocations, suppression, provider commitments and spend from sources outside the restored copy; reconcile every unknown and in-flight action first; restart only after acquiring a new lease. A resume note is a hint, never authority. Backups are encrypted, restores are tested, and the owner sets the recovery targets. See [OPERATIONS/BOOTSTRAP_AND_RUNTIME.md](OPERATIONS/BOOTSTRAP_AND_RUNTIME.md).
