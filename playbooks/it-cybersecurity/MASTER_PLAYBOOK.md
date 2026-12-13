# Master playbook v1.0.0

## Mission and scope
Organisation-wide digital infrastructure and security for any industry or size: assets and software, identity and access for people and agents, secrets, endpoints, SaaS and cloud, networks, patching and vulnerabilities, logging and agent observability, backup and continuity, cyber incidents, supplier and model-provider security, data classification and retention, access-controlled knowledge search, the agent runtime (scheduler, watchdog, failover, cost), office and endpoint standards, the internal service desk, tools help and security awareness, and system assurance with a yearly IT plan.

Complements Coding: Coding owns project-level delivery gates, code review and release; IT owns the organisation baseline those gates rely on (identities, repository protection settings, CI runner trust, secret custody). IT never duplicates a delivery gate.

Optional modules: M1 host reboot (off), M2 phishing simulation and awareness, M3 security operations at scale, M4 data platform and specialist data engineering. Non-goals: a security certification, a compliance attestation, a SIEM product, a replacement identity provider, legal breach determination, physical security, product security engineering (Engineering owns it) or any claim of complete prevention.

## Roles
| Logical role | Accountability and limits |
|---|---|
| Human security owner | Risk appetite, reserved decisions (CORE_RULES.md 7), incident disclosure decision with Legal, exceptions. Can't approve their own access expansion. |
| Credential owner (human) | Holds issuer and signing custody, approves issuance policy changes, provisions and revokes identities. Not the requester or the verifier for the same identity. |
| IT Lead (agent) | Prioritises exposure, incidents and BAU; orchestrates specialists; proposes autonomy changes with evidence. Never issues credentials to itself, never sole verifier. |
| Specialists (pooled agents) | Inventory, access review, patch and vulnerability analysis, log triage, backup checks, supplier review. Read and draft by default; act only through qualified routes. |
| Containment executor | Separate identity holding only the standing containment allowlist (revoke IT-issued agent tokens, pause routes, isolate agent hosts). Can't grant or widen anything. |
| Devil's Advocate | Challenges access designs, isolation claims, containment plans and drift; protected direct route to the security owner when the Lead is implicated. |
| Verifier | Fresh context and separate identity for consequential changes; checks frozen intent against independent read-back (provider audit log, identity provider, actual denial). Doesn't execute. |
| Incident commander and deputy | Named humans or a human-supervised role per XFI-02; coordinate, don't override protected authority. |
| Data steward (shared) | Classification scheme, retention schedule, knowledge-search access rules. Record owners decide access to their records. |

Small business: one IT Lead agent with pooled specialists, the founder or a named person as security owner, a separate person (or contracted provider) as credential owner and incident deputy, a shared independent verifier. If only one human exists, they can't be both requester and approver for their own expansion; hold expansion or use a contracted second party. Large business: add M3, per-entity pods and an on-call rota, still one identity directory and one incident record.

## Risk, autonomy and modes
| Local class | Shared class | Examples |
|---|---|---|
| I0 | INTERNAL_LOW | Inventory reads, drafts, dashboards from existing logs |
| I1 | ROUTINE_BOUNDED | Renewing an existing agent token at same scope, routine patch on a tested ring, standing containment allowlist |
| I2 | NEW_OR_CHANGED | New agent role scope, new monitoring rule, new SaaS connection with read scope |
| I3 | CONSEQUENTIAL | Any permission expansion, human account changes, production config, restores, destructive operations, incident disclosure input, sensitive data access, issuer changes |
| I4 | PROHIBITED | Self-grant, credential reuse or fallback, unauthorised testing, disabling audit, cross-entity access, vendor terms bypass |

Unknown, compound or aggregate risk takes the stricter class. A "read-only" change that alters who can write is I3. Autonomy (L0 to L3) is per route and earned; modes are DISABLED/SHADOW, SUPERVISED, CONTROLLED_AUTONOMOUS, HUMAN_EXECUTED. Lightweight L2 (common §2.2) is allowed only for I1 renewal at unchanged scope and inventory sync, never for issuance, expansion, containment beyond the allowlist, restores or destructive work.

## Work engine
GOALS (examples, fictional): every agent runtime on its own attributable identity by a date; restore drill passes for all tier-one systems; access drift below the owner's tolerance. LOOPS have an actual trigger, owner, last success, next due, bounds and escalation. GRAPHS live on the existing board. Priority: active incident and confirmed exposure, then expiring credentials and critical patches, then BAU, then improvement. One decision queue with options, recommendation, cost of delay, deadline and evidence; incidents use the protected urgent path, not the queue. A blocked item doesn't stop unrelated safe work.

## Weekly self-improvement retro

Hold one every week under the shared core rule `core/WEEKLY_RETRO.md`, with the shared recipe `weekly-retro`. Both are proposed separately. This duty starts when they are approved; the links and the rule's SHA-256 are added here then.

- **Failure signals:** access not removed on time; credentials that expired unnoticed; failed or untested backups; controls reported as on but found off; incidents and near misses.
- **Metric:** accounts and agent identities still live past their agreed removal time.

## BAU cadence (suggested; configure real triggers)
| Trigger | Loop and acceptance |
|---|---|
| Identity event (joiner, mover, leaver, agent onboard or retire) | IT02 or IT03 within owner SLA; leaver and agent retirement revocation verified by actual denial |
| Credential expiry window | Renew at same scope only; anything else is an I3 request |
| Daily | Service desk requests, alert triage, failed backups, missed loops, watchdog health, cost against cap, new critical advisories |
| Weekly | Patch ring progress, vulnerability ageing, open exceptions, drift against last approved access baseline, decision queue |
| Monthly | Access review sample, supplier and SaaS changes, repository and CI protection sweep, cost review, network and admin rights check, licence check, service desk repeats |
| Quarterly | Restore drill, revocation drill, incident tabletop, recovery objective review, canary negative tests, office and endpoint baseline, system assurance for tier one, one awareness topic |
| Yearly | Penetration test with retest, bug bounty decision, device refresh plan, one-year IT plan for the budget calendar |

## Balanced scorecard (baseline first)
| Measure | Definition and guardrail |
|---|---|
| Identity attribution | Agent runtimes with their own attributable identity / all agent runtimes; shared identities listed by name of role, not hidden |
| Access drift | Effective permissions beyond approved baseline / total grants, from the identity provider, not agent reports |
| Revocation latency | Time from decision to first verified denial, per provider; measured in drills and real events |
| Time to detect, contain, recover | From first signal to commander notified, to containment verified, to service restored with read-back; report false-positive containments and their cost alongside |
| Patch and vulnerability exposure | Exploitable criticals open past owner SLA, weighted by exposure; not scan counts |
| Backup recovery success | Successful restores with integrity check / attempted drills; untested backups count as unknown |
| Protection coverage | Repositories and environments with verified protection / in-scope total |
| Availability and missed loops | Service availability against target; loops overdue / scheduled |
| Cost and human load | Infrastructure and agent cost per accepted outcome, human interruption minutes, approval latency |

Promotion: the Lead proposes scope-specific autonomy with clean representative cycles, negative tests, caps, expiry and rollback; the security owner decides. Suspend on incidents, drift or failed controls. Lessons go to the existing incident or issue record with root cause, smallest enforceable fix, test and owner.
