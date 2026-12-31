# Product brief - [product/project]

**Status:** DRAFT / RATIFIED
**Owner/source of authority:** [authenticated decision or trusted mandate link]
**Revision/date:** [reference and date]

## The problem and intended value (WHAT / WHY)

What problem matters, to whom and why now? Which real-world outcomes would prove the product valuable? Distinguish confirmed facts from assumptions and unknowns. Keep technical stack/architecture in a later design decision.

## Users and observed journeys

Primary users, end-to-end use cases and constraints. What should happen for success, failure, invalid input, permission denial and recovery? Include only cases relevant to this product. What existing services or workflows must remain unchanged?

**Design of what people see:** [who agrees designs: the owner, or the person the owner names; who makes them: the agent or a designer; the existing design system, if any; link to the agreed design]

## Product outcomes and acceptance

| Outcome / stable ID if useful | Observable success and evidence | Negative/boundary behaviour | Impact/risk |
|---|---|---|---|
| [real user outcome] | [falsifiable acceptance] | [important failure state] | [T1/T2/T3 if known] |

## Boundaries, assumptions and decisions

Explicit non-goals, compatibility contracts and hard constraints. Clarify contradictory or underspecified expectations with existing evidence first. Record assumptions, their reversibility and who may resolve them inside standing authority. Escalate only material unknown product direction or privileged exceptions.

## Security, data and operational quality

Only where applicable: identity/tenant roles, privacy/retention, accessibility, resilience, observability, performance, internationalisation, dependency/third-party requirements, deployment, rollback and support. Mark genuinely inapplicable concerns N/A; do not invent SaaS-specific features.

## Technical design and feature specifications (links only)

Link existing architecture/ADRs and substantial feature specifications created after the intent is clear. Feature specs derive from this brief, and their tasks live in the existing board. Do not duplicate all feature requirements or invent another governing constitution here.

## Adversarial challenge and ratification

DA findings, missing negative cases, potential contradiction and disposition: [evidence]. Owner-ratified intent/version: [authenticated evidence]. Ratification occurs for new or materially changed product direction, not each feature, implementation plan or merge. Requirements-quality checks do not authorise release.
