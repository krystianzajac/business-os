# Control and interfaces v1.0.0-rc.1 (candidate)

## Independent control boundary
Worker identities read and draft. Executors hold only their route's operations. The issuer, identity provider, protected branches, audit log store, native cost caps and the emergency stop are controlled by humans and survive agent outage. No editable file, prompt or ticket is enforcement. An agent can't change its own role, the issuer policy, protected approval paths or another identity's credentials (CI-06).

| Operation | Default mode | Release requirements |
|---|---|---|
| Inventory, analysis, drafts | SHADOW -> L2 read | Read scopes only, CI-01 to CI-03 passed |
| Token renewal at same or narrower scope | SHADOW -> lightweight L2 | Issuer-enforced scope ceiling, expiry, revocation tested, no widening path |
| New agent identity, scope change, issuance policy | HUMAN_EXECUTED or SUPERVISED exact | Credential owner approval, requester is not approver, CI-01 to CI-10 before use |
| Human account changes | HUMAN_EXECUTED or SUPERVISED exact | People event, owner approval, verified denial for leavers |
| Standing containment allowlist | SHADOW -> CONTROLLED_AUTONOMOUS | Reversible, IT-issued agent identities and IT systems only, rate limit, break-glass kept, out-of-band notification, false-positive reversal tested |
| Other containment, restore, destructive operation | HUMAN_EXECUTED or SUPERVISED exact | Incident commander coordinated, evidence preserved, rollback plan |
| Patch emergency ring | SHADOW -> CONTROLLED_AUTONOMOUS (tested ring) | Rollback proven, blast radius bounded |
| Security testing | HUMAN_EXECUTED scope, SUPERVISED execution | Exact written scope and third-party permission |
| Host reboot (M1) | DISABLED | Coding v6.10 principles and owner approval per host |
| Credential reuse, fallback, self-grant, disabling audit, cross-entity access | PROHIBITED | Never |

Exact approvals bind actor, identity, resource, permission set, lifetime, policy epoch and expiry, and are consumed once. Standing mandates bind a route, caps, expiry and revocation. A review PASS is not an execution credential.

## Isolation profiles (K-2)
| Profile | What is enforced | Allowed routes |
|---|---|---|
| P0 shared OS account, per-agent git/GitHub identity, protected CI | Attribution and repository writes through protected CI only | Non-consequential work and routes whose whole consequence passes protected CI |
| P1 separate OS principal or isolated container per agent, scoped mounts and secret store | Host files, sessions, keychains, sockets | Consequential routes (recommended minimum) |
| P2 separate host or VM per trust boundary | As P1 plus kernel and hardware separation | High-sensitivity data, signing, production administration |

A shared human account used by agents meets no profile. Status must name the profile actually proven, for example "P0: transport isolated, host not isolated".

## Records
Use the existing identity provider (identities), issuer audit log (tokens), inventory (assets), incident record (incidents), board (tasks) and secret store (secrets, by reference only). Each IT handoff carries the common §4 fields plus identity reference, profile, policy epoch and revocation check time. Action states follow common §4; containment adds `contained_verified`, `contained_unverified` and `not_contained`, mapped to shared `completed`, `blocked` and `failed` respectively.

## Cross-functional interfaces
| Interface | Contract |
|---|---|
| IT <-> every function | Provides scoped identities and qualification evidence; functions prove eligibility and keep their own route rules |
| IT <-> Coding/Engineering | IT owns identities, repository protection settings, runner trust and secret custody; Coding owns delivery gates and releases; Engineering owns product security fixes. K-1 lead-held keys only as an approved, scoped, expiring profile entry |
| IT <-> Hardware and firmware | IT provides key custody, the signing service, a separate network for test rigs and the incident lead; Hardware provides the device inventory, vulnerabilities found in shipped firmware and, at once, any suspected key exposure. No signing and no field update without IT's confirmation |
| IT <-> People | Authenticated joiner, mover, leaver events with the date and time access must end; IT returns the closed access record with the denial evidence; IT never decides employment facts |
| IT <-> Legal | Incident facts and evidence to Legal; Legal decides reporting, disclosure and deadlines with the security owner; supplier terms; legal holds |
| IT <-> Finance | Spend reservations for tools and providers; native cost caps; Finance exposure in incidents; no IT purchase without reservation |
| IT <-> Executive | Risk register, reserved decisions, drift against baseline, incident briefings |
| IT <-> Quality/Ops/CX (XFI-02) | IT reports system and connector integrity and containment state; it never lifts a hold, asserts physical containment or messages customers |
| IT <-> data steward and record owners | Classification, retention, search access rules |

Scenario 31 from IT's side: if the hold source or the dispatch connector is degraded or suspected compromised, IT reports "hold source unavailable" or "connector integrity unknown" and the affected handoff blocks. Stopping a connector is recorded as connector state, never as units contained. IT can't lift or bypass the Quality hold. After the connector is restored, blocked work is prepared and checked afresh, never replayed from the queue.
