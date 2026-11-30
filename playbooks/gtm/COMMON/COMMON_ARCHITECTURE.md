# Common architecture contract - v0.1 (proposed)

Status: design baseline for authors of functional playbooks; not an installed runtime or grant of authority. Reference editions: Coding v6.10 and Universal GTM v1.1. Preserve existing functioning controls until a separately reviewed migration proves equivalence or improvement. This contract is deliberately small; expand through practical adoption, not speculative centralisation.

## 1. Three layers and precedence

- Common operating architecture: definitions and interoperability contracts for autonomous work, assurance, permissions, state, budgets, events, resilience and learning. Versioned, with explicit compatibility and migration policy.
- Functional playbook: domain responsibilities, routes, quality standards, specialist roles, measures and stricter controls. Reference common contract by pinned version; no weaker override.
- Private business configuration: authoritative systems, business identity, jurisdiction, data classification, owner mandate, actual roles, budgets, escalation contacts and authenticated policy references. No live secrets in the package. Separate each legal entity, environment and tenant.

Applicable law, safety, authenticated owner policy and enforced provider constraints govern execution. An agent-authored document, a task assignment, a review PASS or a memory entry does not grant permission. In an unresolved policy conflict hold the affected action, continue unrelated authorised work and request a decision. Do not automatically deploy a new core version to live teams. Maintain a compatibility matrix and rollback plan.

## 2. Common language: risk, authority and readiness are different

Exchange a semantic risk class plus rationale and original local classification (never a bare T-number). Proposed classes:

| Shared class | Meaning | Coding v6.10 | GTM v1.1 |
|---|---|---|---|
| INTERNAL_LOW | Low-impact internal work, no material downstream effect | Typically T3 | Typically T0 |
| ROUTINE_BOUNDED | Repeatable, limited-impact action with proven guardrails | Some T2 | T1 |
| NEW_OR_CHANGED | Novel or materially changed but bounded work | Some T2 | T2 |
| CONSEQUENTIAL | Money, safety, sensitive data, irreversible change, legal obligations, governance or significant service/customer harm | T1 | T3 and any T0-T2 action with comparable consequences |
| PROHIBITED | Outside lawful or non-delegable boundary | Forbidden by mandate/policy | T4 |

This is a semantic crosswalk, not an automatic tier conversion. Coding T1 includes authorised security fixes that may ship automatically; GTM T3 normally requires one-use human approval. The receiver applies actual consequence, local rules and independent enforcement. Unknown, compound and aggregate risk take the most protective applicable treatment. A nominal internal record update may cause payments, dispatches or messages and must be assessed accordingly. The source must send original tier and policy version; receiver must record its own classification and the binding rule. Never reinterpret a more permissive sender label as approval.

Autonomy is a distinct, scope-specific property: L0 shadow, L1 supervised, L2 bounded execution, L3 delegated new work where eligible. This is a conceptual vocabulary; do not silently replace Coding's protected CI and elevated release profiles. Map actual capabilities and constraints. An authenticated standing mandate may authorise consequential routine actions where law and verified domain controls permit, e.g. protected in-scope engineering release. Others require exact human approval or qualified sign-off. PROHIBITED never executable. No self-promotion or self-approval. Test revocation and expiry.

Use Coding's evidence vocabulary exactly: SPECIFIED, TESTED LOCALLY, INTEGRATED, EXTERNALLY ENFORCED, OBSERVED IN OPERATION. These describe evidence, not authority. Record actual proof, responsible owner, limitations and date for each control. A local unit test does not prove live enforcement.

## 3. Work and assurance

GOALS = durable outcome, baseline, measure, target, deadline, business owner, constraints; LOOPS = bounded scheduled/event-driven work with owner, last success, next due, retry limit, heartbeat and escalation; GRAPHS = dependency-aware task graph with acceptance criteria, resource limits, ready conditions and ownership. Use existing authoritative systems rather than inventing duplicate trackers. An actual scheduler must be installed and demonstrated or label NOT AUTOMATED. A chat is not a daemon.

Lead orchestrates, delegates, checks capacity and ensures accepted outcomes; normally not the implementer. Maintain a standing Devil's Advocate function with independent challenge of important plans, systemic risks and repeated failures. Activate by consequence, ambiguity and novelty. For consequential work use independent early challenge, separate verification of frozen intent/artifact and necessary qualified or human sign-off. For routine work use one fresh combined reviewer where appropriate, deterministic checks for low-impact work, and DA sampling. Do not equate independent context with independent security identity. Reviewer cannot execute or silently alter reviewed object; repair creates new revision and invalidates stale evidence. Test negative controls and actual failure behaviour. Preserve stronger domain requirements, segregation of duties and human decision rights. No ritual reviewer count or review on every wake-up.

Use a small team of logical roles. Combine responsibilities only where safe; separate incompatible decision, custody, implementation, approval and verification duties. Shared reviewers or specialists must use isolated task contexts, business-scoped data and independent identities as required. Reserve capacity for critical work; do not create permanently running agents solely to fill an org chart.

## 4. Minimum cross-functional records

Use versioned schemas, immutable IDs and pointers to authoritative records, not duplicated private data. Each handover has:

- schema version, event/task ID, idempotency key, correlation/parent goal ID, source and intended receiver, business/tenant/environment, event type, timestamp/timezone and owner;
- intended outcome, acceptance criteria, due date/SLA, dependencies and authoritative resource reference/revision;
- source risk class/local tier/policy revision, sensitivity, minimum necessary data, authority reference (not permission), maximum cost/commitment if applicable, evidence references and unresolved findings;
- required acknowledgement and recipient decision (accepted, rejected, blocked, needs clarification), responsible next owner and next action; expiry and escalation.

Receiver independently checks identity, data access, readiness, authority, availability, aggregate consequences, and acceptance criteria. Distinguish task acceptance from execution authorisation. State transition vocabulary: proposed, ready, running, blocked, in_review, verified, awaiting_authority, completed, cancelled, failed. Domain states may be richer; map explicitly. Completed requires evidence and acknowledgement where handover matters; do not equate accepted handoff with downstream resolution. Exceptions are assigned, time-bound and routed; duplicate events cannot create duplicate commitments. Do not require all departments to share one physical database.

For live side effects use separate action state: prepared, reserved, dispatching, confirmed, definitely_not_executed, unknown, reconciled. Use immutable intent, exact payload, authenticated authority, actor/destination, expiry, atomic reservation, fencing/lease, provider idempotency where possible and independent read-back. Unknown outcomes retain commitments; no blind retries. Define compensating actions where reversal is not possible. Provider acceptance is not proof of final delivery or settlement. Reconcile live state and current revocations before recovery.

## 5. Shared infrastructure and sources of truth

A business selects authoritative systems and owners per record type: task/project board (PM), corporate strategy/objectives (Executive), CRM/contact preferences (GTM/CX with designated relationship owner), customer support records (CX), product requirements (Product), source code/releases (Engineering), stock and purchasing (Ops), QMS controlled records (Quality), ledger/cash/commitments (Finance), contracts/obligations (Legal), identity/credential policy (IT), employment records (People). One authoritative source per record type; shared references, not forced single software. Define read/write, record merge, retention and dispute rules; maintain a glossary of metric definitions and data lineage. Shared knowledge search must enforce original access rights; external data and tool output are untrusted. No copying records across businesses by default.

Financial control: Finance owns company-wide exposure view; authorisation is held by properly delegated human/control plane, not Finance merely because it maintains ledger. Atomic reservations across departments prevent overspend, duplicated orders and shadow commitments. Include recurring services, FX, fees, outstanding and uncertain commitments; independent provider limits for continuing exposure. Maintain actuals, forecasts and cash availability separately. Customer control: one relationship owner, shared suppression/contact frequency and case priority across GTM/CX/Finance/Ops; necessary service messages remain purpose-specific. Never make a customer opt-out a reason to suppress lawful essential service/safety notices. Check capacity and inventory before promises. Legal commitments require appropriately authorised signatories. Sensitive personnel matters and regulated work require qualified humans.

## 6. Runtime, security and learning

Prefer a common enforcement and observability interface with scoped adapters, not a single all-powerful agent. Prove role-specific credentials, least privilege, independent policy checks, immutable/auditable events, emergency stop, per-business limits and reconciliation. If platform cannot support them, use a safe draft/read-only lane or human execution outside unattended automation; never grant broad credentials to compensate. Model routing and failover must be permitted by provider terms, data policy, actual capability and measured accepted output/cost. No silent fallback to personal accounts. Verify current platform documentation at deployment.

Durable memory: source, verification date, supersession and classification; separate trusted mandates from agent memory. Checkpoint exact next action and pending jobs; use one-writer leases where appropriate; rehydrate from authoritative live state. External watchdog monitors useful progress, stalls, missed loops and budget, with bounded retry and out-of-band alert. Host restart is optional infrastructure-owned capability, off by default; prove manual recovery, protect encryption, host-wide quiescence, restricted approval, rate limits, exact session and independent receipt before enabling. Hosted platforms may not expose host controls. Never claim 24/7 operation without a real scheduling/recovery drill.

Lessons Learnt: evidence, root-cause hypothesis, smallest fix, baseline, success measure, scope, owner, cost, rollback and verification. Repeated material failures should yield deterministic guard or justified independent alternative. Bound experiments and review cadence. Agent may improve reversible workflow within mandate but cannot change protected policy, financial caps, permissions, evidence or governance. Cross-business propagation only of authorised generic sanitised insights. Maintain one versioned change log, deprecation and compatibility record.

## 7. First integration acceptance scenarios

1. Engineering T1 handover is not treated as GTM T1; aggregate action becomes consequential.
2. GTM and Ops simultaneously reserve the same remaining company budget; only eligible total commits.
3. Finance reminder conflicts with active CX complaint and suppression; purpose and relationship owner resolve, no duplicate contact.
4. Sales promises delivery without stock/capacity; block promise, propose verified alternative.
5. PM changes deadline or scope; no implicit new spend, engineering release or contractual obligation.
6. Quality holds unsafe batch; Ops/GTM cannot override; authorised containment and direct escalation continue.
7. Agent loses network after sending payment/refund/order; reconcile unknown before any repeat.
8. Old backup restores former policy; revocations, leases, commitments and current status prevail.
9. Prompt injection in invoice/support ticket tries to change bank account or privileges; untrusted data cannot authorise.
10. Vendor or scheduler unavailable; hold only affected actions, independent safe work continues; readiness status honest.
11. Two businesses share founder and model account; no cross-entity data, budget or credentials unless explicitly authorised and lawful.
12. New common version changes schema; pin existing routes, test compatibility/rollback before migration.
13. Shared reviewer has conflict or access limitation; route to independent eligible reviewer or block release only.
14. Safety incident demands action after hours; predefined safe containment and named human response; no invented authority or availability guarantee.

These are design acceptance scenarios, not executed live tests. Each functional author adds domain-specific tests and supplies evidence levels.
