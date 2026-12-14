# Flutter application profile - optional on-demand product supplement

Use this alongside the **authoritative product brief** for a substantive new Flutter mobile application. Keep the root `CLAUDE.md` and `AGENTS.md` short; this profile describes the product, not coding-agent authority. Delete irrelevant fields. Do not copy outdated API signatures from other apps.

## Product and platform

- **App / accountable organisation / users / value:** [facts]
- **Targets:** [iOS, Android, tablets, offline/low-connectivity]
- **Brand tokens and assets:** [palette, fonts, logo, theme, icon licensing, asset source]
- **Accessibility and localisation:** [target WCAG/platform expectations, supported locales, RTL, units]
- **Minimum OS / device and plugin constraints:** [real tested versions]

## Approved Flutter architecture

- **Flutter/Dart pins:** [versions]
- **State, routing and storage:** [e.g. Riverpod, GoRouter, local database, offline queue; alternatives if justified]
- **Shared packages:** [licence, source, compatible immutable SHA/tag per package, real downstream build evidence]
- **Backend contract:** [company-owned API/schema version, environment separation, tenant isolation and auth strategy]
- **Security settings:** [session policy, storage encryption, biometrics, pinning threat model if applicable, recovery rules]
- **Observability:** [error reporting, redacted logs, crash and performance signals]

## Experience and functional scope

- **Navigation and screen map:** [onboarding, sign-in, key routes, settings, critical workflows; omit features not required]
- **Core domain models and sensitive fields:** [names, owner, invariants, data lifecycle]
- **Permissions and integrations:** [camera, Bluetooth, location, push, deep links, payments, AI service, other]
- **Notifications and content:** [types, localisation, user consent, remote config/CMS only when justified]
- **Monetisation:** [none, store IAP/subscriptions, other permitted model; reconciliation and refund rules]
- **Failure/negative scenarios:** [offline, expired auth, lost permission, sync conflict, partial payment, revoked tenant role]
- **Feature flags and staged rollout:** [only what is needed, owner and rollback]

## Delivery and shared-platform contribution

- **Acceptance evidence:** Flutter analyse, unit/widget tests, target-device integration/visual checks, specific signed iOS/Android build and internal-distribution proof, real install/smoke and release read-back.
- **Disk:** [DerivedData path, Gradle home, simulator set, shared caches and who clears each; see `OPERATIONS/DISK.md`]
- **Upstream improvements:** fix reusable package defects upstream only when authorised for that upstream; test/publish a versioned release and then update this product's pin deliberately. Never silently edit another organisation's shared code or run `flutter pub upgrade` on every session.
- **App-specific secrets and access:** list *secret names and protected store references only*. Provider accounts, App Store Connect keys, Android signing keys and CI entitlements belong in company-owned protected provisioning, never here.

See `BOOTSTRAP/MOBILE_DELIVERY.md` for actual toolchain and signing prerequisites. A checked profile does not prove that a build is signed or that a store has accepted it.
