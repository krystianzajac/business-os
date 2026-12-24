# Technology policy - default choices, exceptions and evidence

This policy is **universally usable by any company**. It sets preferred options, not a requirement to depend on the owner's private repositories. Choose and document the least complex secure architecture that meets the product's actual needs. Preserve incumbent platforms in existing software unless a migration is justified, accepted and separately authorised.

## Starting defaults for new software

| Product type | Default | When to diverge |
|---|---|---|
| **New native mobile app (iOS/Android)** | **Flutter stable / Dart** for both platforms; test on each OS. Riverpod, GoRouter and a shared brand-token system are reasonable ecosystem choices. | An exceptional platform or performance requirement supported by evidence and explicit owner ratification. Do not silently choose React Native, Swift or Kotlin for a new mobile project. Native plugins/platform code *within a Flutter app* are allowed where necessary. |
| Interactive web app / SaaS | TypeScript, React, Next.js where server rendering/routing and its operating model fit | Existing React/Vite, static website, privacy/latency, backend or hosting requirements warrant another stack. Avoid Next.js for a simple API/CLI. |
| Backend/API | TypeScript on current supported Node LTS for web-aligned applications; Python with typed APIs for ML, numerical/scientific or data-heavy systems | Go, Rust, Java, .NET etc for measured performance, safety, team competence or integration constraints. |
| Data storage | PostgreSQL for transactional relational data; explicit schema/migrations/backup; Supabase is a **choice**, not a requirement | SQLite for a local single-user utility; managed Postgres on Render/Fly/other provider; NoSQL/time series when justified. |
| Hosting | Project-appropriate hosting (Render, Fly, cloud or existing approved stack) inside the owning company's account | No provider is universally mandated. Choose by data residency, price, operational requirements, existing company contracts and recovery capability. |
| Testing | Deterministic unit/integration checks, static and dependency checks, focused end-to-end/browser/mobile tests for relevant user journeys | Add AI-assisted exploratory testing only if it improves defect discovery, cost and flakiness after a pilot. Keep deterministic safety assertions. |
| Infrastructure | Declarative configuration, pinned dependency/toolchain versions, lockfiles, separate staging/prod, trusted CI and rollback | A project-specific established harness may be safer than a new generic one. |

## Architecture review - one decision, not endless committees

1. Start with data sensitivity, tenant isolation, uptime/recovery targets, platforms, offline requirements, external APIs, auth, payments, telemetry/IoT and expected load. Record facts versus forecasts.
2. Check the owning company's approved component library and current platform standards, including whether another legal entity owns any source. Adopt *guarantees*, not a blanket list of technologies or heavyweight SaaS features.
3. Compare at most two credible stack options against delivery time, security, ongoing spend, migration burden, maintainability, testability and autonomous deployability. The DA challenges the proposal before foundational code.
4. Record a brief ADR with chosen default, version/pin policy, known compromises and exception approval where needed. Do not repeatedly re-open a ratified architecture on ordinary tasks.
5. Build a real minimal vertical slice including test, CI and (where applicable) deploy. Upgrade deliberately with release notes and regression evidence, not via blanket dependency updates on every agent start.

## Choosing a technology

Compare at most two options and doing nothing, once. Hold your own design to the same questions as a vendor's, mark a question that does not apply "not applicable" instead of scoring it, and settle the cheap unknowns before deciding:

| Question | Option A | Option B | Do nothing |
|---|---|---|---|
| What need does it meet, and whose? | | | |
| Security, data location and licence | | | |
| Cost over two years, including running it | | | |
| What a small real trial showed | | | |
| How we would leave, and what that costs | | | |
| Who maintains it | | | |

Decide, record why and set one date to check that it did what was hoped. If it did not, remove it.

## Quality guarantees that travel across companies

- Secret minimisation, least privilege and no production keys in coding-worker context; no customer data in test fixtures without an approved sanitisation route.
- Authentication and tenant-isolation tests **where accounts or tenancy exist**. Don't invent multi-tenancy for a local utility.
- Privacy/security controls appropriate to actual data and obligations; audit of important changes; clear feedback for state-changing UI actions; accessibility for UI, including keyboard and screen-reader paths as applicable.
- Observability and recovery proportionate to impact. Before handling real business/customer data, prove backup and restore, alerts and deployment rollback rather than relying on documentation.
- Payments need signed/idempotent webhooks, reconciliation and correct store billing rules where applicable. Don't install Stripe/RevenueCat in projects that do not need payments.
- British English for English user-facing copy unless the product's approved localisation decision says otherwise. No mandatory language, CMS, SSO, SMS or SEO feature unless the business requirement justifies it.

## Anti-patterns

- Blindly copying private shared-platform repositories across legal entities without reuse rights and current compatibility evidence.
- Auto-upgrading all Flutter packages at every session start; unpinned Git branch references to shared libraries; building on a scaffold and assuming it is complete.
- Putting production tokens in a developer-host coding user environment or confusing a separate worktree with a security boundary.
- Making framework choice an owner checkpoint for every small feature, instead of one deliberate decision at foundation/meaningful migration.
