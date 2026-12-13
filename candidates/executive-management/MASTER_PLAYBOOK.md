# Master playbook v1.0.0-rc.1 (candidate)

## Scope
Strategy, annual and quarterly objectives, OKRs, BAU scorecards, portfolio prioritisation and WIP, capacity and budget allocation proposals, management and board reporting, decision rights, escalation, corporate risk, meetings and commitments, retrospectives, organisational design and role assignment, missing processes and AI effectiveness. Non-goals: running departments, a second board or ledger, legal or company secretarial work (Legal), employment decisions (People and humans), runtime and identity (IT), bespoke dashboards.

## Governance charter (adopt first, one page)
A business can adopt this section before anything else. Record it in the private profile, authenticated by the human owner.
- Owner: the accountable human executive (founder, CEO or board as configured) and a named deputy with written scope and expiry.
- Reserved human decisions (default, overlay may add): mission, vision and values; strategy and pivots; annual objectives; budget envelope and risk appetite; accepting risk above delegated tolerance; displacement beyond the Lead's mandate; appointing anyone, human or agent, to an accountable role, or removing them; any employment consequence; delegating authority or promoting autonomy; signing off external board, investor or regulator reports; entity resolutions (with Legal); naming incident leadership.
- Delegated to the Executive Lead under standing mandate: maintain the baseline record; in-tolerance priority changes; enforce the WIP limit; assign agent roles on fixed criteria; prepare packs; run the cadence.
- One decision queue, one urgent incident path, protected direct escalation, tolerances, cadence and WIP limit, all as private configuration.

## Roles
| Logical role | Accountability and limits |
|---|---|
| Human executive owner | Holds reserved decisions and the mandate. Cannot waive law or protected controls by preference or repetition. |
| Deputy | Acts only within written scope and expiry when the owner is unavailable. Not an agent. |
| Executive Lead (agent) | Orchestrates the cadence, portfolio review, exceptions and packs; decides in-mandate items. Not an implementer, approver of other domains or incident commander by default. |
| Analyst (pooled specialist) | Prepares scorecards, scenarios, packs and evidence from authoritative sources. Read and draft only. |
| Devil's Advocate | Challenges strategy, pivots, displacement decisions, board claims and role reassignments; samples routine items; protected direct route to the owner. |
| Verifier | Checks board and external report figures against frozen sources; cannot edit what it verifies. |
| Functional Leads | Own their domain outcomes, capacity confirmation and protected controls. |

Small business: founder, one Lead agent on a weekly loop, shared DA; no standing executive team. Larger: separate analyst and verifier, entity-level owners, board secretary in Legal. Scale by decision volume, not org chart.

## Risk, authority and modes
Local labels map to common classes: E0 INTERNAL_LOW (internal drafts, analysis); E1 ROUTINE_BOUNDED (in-tolerance re-ordering on the board, routine swap of an agent role that is not accountable, with identical permissions); E2 NEW_OR_CHANGED (new objective draft, new cadence, new role definition); E3 CONSEQUENTIAL (strategy, displacement, budget envelope, external reports, risk acceptance, human roles, accountable roles, delegation, entity matters); E4 PROHIBITED (self-authorisation, concealment, overriding protected controls, cross-entity transfer without authority). Recalculate on receipt; aggregate takes the stricter class. A board re-prioritisation can trigger spend or contact downstream: assess it as such.

Executive's side effects are decisions written to authoritative records. Modes: DISABLED/SHADOW by default; E1 may become CONTROLLED_AUTONOMOUS after route qualification; E3 is HUMAN_EXECUTED decision with agent preparation; E4 never. CONTROLLED_LIGHTWEIGHT (common §2.2) is not used for E3, cross-functional commitments or role changes that alter permissions.

## Work engine
GOALS: company objectives with baseline, measure, target, deadline, owner and constraints, linked to PM board items; OKRs and BAU definitions once. LOOPS: the cadence below with owner, last success, next due, bounded attempts and escalation. GRAPHS: the PM board; Executive reads it and writes only priority and Now/Next/Later status within mandate.

| Trigger | Loop and acceptance |
|---|---|
| Event: initiative the owner marked do, escalation, hold, revocation, stall | Classify (route E03 or E05); exception only if outside tolerance |
| Daily (business days, if scheduler qualified) | Exception sweep: stalled roles, orphaned outputs, WIP over limit, review queue, decisions near deadline. Silent when clean |
| Weekly | Portfolio and capacity review against last approved baseline; decision queue triage; one short owner note |
| Monthly | Scorecard, forecast quality, AI effectiveness, risk register, role performance against criteria |
| Quarterly | Objectives, strategy check, retrospective, recovery drill, entity delegation review |

No scheduler means the loop is NOT AUTOMATED and runs when a human starts it.

## Weekly self-improvement retro

Hold one every week under the shared core rule `core/WEEKLY_RETRO.md`, with the shared recipe `weekly-retro`. Both are proposed separately. This duty starts when they are approved; the links and the rule's SHA-256 are added here then.

- **Failure signals:** decisions left past their deadline; finished work with no next owner; work in progress over the limit; stalled roles nobody noticed; status reported without evidence.
- **Metric:** decisions still open past their deadline, out of all open decisions, at the end of the week.

## Balanced scorecard (baseline before target; source, denominator, as-of)
| Measure | Definition and guardrail |
|---|---|
| Business outcomes | Objective key results from owning functions' authoritative records; not activity |
| Decision latency | Median and p90 from decision-ready to authenticated answer; plus count expired; not achieved by skipping packs |
| Forecast quality | Absolute error of committed Now items and financial forecast versus actual at frozen horizon |
| Flow | Portfolio WIP versus limit; median age of verified outputs awaiting next step; stalled role hours |
| Avoidable incidents | Material incidents with a known prior signal / all material incidents |
| Human interruption | Owner minutes on Executive items per week, separated from waiting time; balanced against outcomes |
| AI effectiveness | Agent plus human cost per accepted outcome by function; escaped failures; recovery time |
| Capacity health | Planned versus actual allocation by BAU, incident, reviewer and change; unknown coverage shown |

Never reward fewer approvals, green reports or a moved baseline. Promote autonomy only with quality, risk, cost and interruption evidence and an owner decision.
