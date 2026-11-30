# Project bootstrap - one-time, company-neutral checklist

Use for every new product; use the applicable parts when adopting an existing one. This is a **setup checklist, not another task board**. Link actions to the project's existing management system. Read this at project creation or major platform migration, not on every agent wake-up.

**Operating principle:** the accountable organisation or individual owner controls the product, accounts, credentials, infrastructure, customer data, intellectual property, billing and recovery arrangements. Never assume another person's account, another company, or a private `base-*` repository belongs to the project. Record permitted cross-entity reuse before depending on it. A separate company may choose a different stack, hosting service or approved component library; the engineering and security guarantees still apply.

**Adoption order:** first use `FIRST_HOUR.md` to start reversible work; complete the relevant production assurance items before the first live release. Mobile signing and external scanners apply only to products whose risk/profile needs them. A checklist is not authenticated authorisation or provider evidence.

## Status ladder

- **DISCOVERY:** classify project, company and risks; read-only research and design can continue.
- **READY_TO_BUILD:** ownership, repository, scope, approved platform, agent isolation and authorised tooling/cost envelope are established; safe development can proceed.
- **READY_TO_RELEASE_STAGING:** independent staging pipeline and test credentials are proven on real commits.
- **READY_TO_RELEASE_PRODUCTION:** protected production authority, exact-revision verification, monitoring, rollback and recovery are demonstrated. For iOS/Android also prove unattended signed artefacts and configured distribution.

A status is backed by actual evidence, not by ticks in this document. A passing bootstrap probe only validates the *record*, not the truth of the recorded evidence. Incomplete provisioning blocks only the affected capability; it does not suspend safe development.

## One-time owner / company administrator setup

- [ ] Name the owning **legal entity**, authorised decision-maker, GitHub organisation, project/production-data owner, billing owner and service-provider ownership. Establish any intercompany licence or permissions before importing third-party or personal-company code.
- [ ] Ratify the project goal and approved spending envelope once (protected mandate and provider caps); specify which actions agents may take without prompting, which require an exception and who can revoke access.
- [ ] Approve the technology profile and any exceptions to the defaults in `TECHNOLOGY_DEFAULTS.md` (new mobile = Flutter/Dart). Check commercial licences and ownership of dependencies and shared assets.
- [ ] Create or delegate company-owned GitHub repositories/teams, hosting/database projects, monitoring accounts and mobile developer accounts as applicable. Invite a dedicated automation identity, **not a personal admin account**.
- [ ] Complete unavoidable provider onboarding: legal agreements, billing plan, DNS ownership, Apple Developer membership, App Store Connect team/roles, Google Play developer account and financial/tax declarations if applicable.
- [ ] Provision a protected secrets store, separate production release service identity, read-only billing collector and independent emergency recovery contact. Grant project-scoped credentials to their intended runtimes only.

Bundle these into **one owner action request**, not repeated interruptions. Ask for missing secret *creation or permission* in the provider dashboard; never request raw keys to be pasted into chat or committed to Git.

## Agents' setup work once permission exists

- [ ] **Preflight:** identify `NEW_SOFT`, `EXISTING_SOFT` or `CONFIG_AS_CODE`, business criticality, personal-data/payment/multi-tenancy footprint, affected environments, special legal requirements and whether an existing working harness must be preserved.
- [ ] **Operational and privacy assurance:** classify audit/log/error/backup needs and UK personal-data footprint. Use `OPERATIONS/OBSERVABILITY_AND_RECOVERY.md` and `SECURITY/UK_DATA_PROTECTION.md`; no production release for affected capabilities before independent evidence and accountable review. The optional evidence linter is only self-attestation.
- [ ] **Relevant quality baseline:** use `QUALITY_BASELINE.md` to select risk-appropriate accessibility, privacy, security, payments, recovery and UX guarantees rather than forcing all SaaS features on a simple utility.
- [ ] **Reuse first:** inspect the owning organisation's approved scaffolds, design systems, libraries and operations platforms. Use `REUSE_AND_BASE_REPOS.md` for optional reference repositories approved for this owning entity. Verify permission and package maturity. Pin and test chosen versions.
- [ ] **Repo and instructions:** create project in the correct organisation, restrict write/release permissions, protect default branch, set code ownership as necessary, generate root `AGENTS.md` and `CLAUDE.md` from the two explicit templates, with exact single-test and full-suite commands. Use the existing issue board, no duplicate PLAN.md.
- [ ] **Machine:** verify runtime versions, package manager and lockfile, separate user/container/worktree, least-privileged network/secrets, durable coordinator with watchdog and recovery, reachable independent CI and logs. Prove restart after crash/reboot without duplicate writers.
- [ ] **Environments:** set up development, isolated staging/preview and production as applicable; distinct databases, service identities, domains, API keys and blast radii. Run real migration/rollback tests. Never use production data for casual development.
- [ ] **Access inventory:** complete `SERVICE_ACCESS.md`, record where each token lives by *reference only*, scope, expiry and rotation owner. Test a canary access denial from the implementation worker. Agents cannot self-enrol as administrators.
- [ ] **Security-sensitive path inventory:** list the real project's auth, tenancy, payment, deployment, cloud, secrets, mobile-signing, CI and governance files, even where their names are innocuous. Extend the sample risk-tier path policy in a protected change. Prove a `Tier 2` declaration on representative sensitive paths is rejected; verify the ordinary documentation-only `Tier 3` fast lane still passes. Do not mistake filename patterns for semantic review.
- [ ] **Security coverage:** complete `SECURITY/CONTINUOUS_SECURITY.md` and, if useful, `TEMPLATES/SECURITY_PROFILE.md`. Inventory deployed artefacts, public assets, dependencies and threat boundaries. Prove protected secret/SAST/SCA checks on PRs and appropriate container/IaC/mobile/IoT checks, plus a real scheduled deployed-CVE monitor and monitored incident channel. Exercise missing/stale scan, new critical finding, expired exception and credential-rotation drill. Any gap is `NOT ENFORCED`; a checked box cannot substitute for a running scanner.
- [ ] **Financial controls:** configure the inherited spend envelope and real provider caps, then verify metered usage/CI run-count collection. Cost the proposed workflow DAG including all shards, retries and environments *before* starting 24/7 loops.
- [ ] **CI/CD:** prove unresolved critical DA findings and independent exact-tree review evidence feed a protected release-blocking mechanism; agent-authored PASS strings or checklists are not trusted gates. Require trusted risk/security/build/test checks on the exact release tree, configure provider-specific protected deployment identity, approve/test automatic merge/release within standing authority, observable smoke/read-back, alerts and rollback.
- [ ] **Business continuity:** choose retention/RPO/RTO appropriate to product risk, verify encrypted backups of data AND files, store offline recovery credentials, and perform at least one isolated restore drill before relying on real customer data. A repository saying 'backups configured' is not proof.
- [ ] **Mobile if applicable:** complete `MOBILE_DELIVERY.md`; command-line iOS/Android builds and signed test-distribution must work from a clean unattended CI run. Apple/Google external review can still prevent public publication.
- [ ] **Acceptance:** on a harmless change, prove build -> test -> protected merge -> authorised deploy -> smoke -> rollback readiness -> monitoring; force one failing test, revoked credential and budget alert. Record *VERIFIED*, *BLOCKED* or *NOT APPLICABLE* per capability with evidence and owner of unfinished work.

## The one artefact agents must leave behind

For low-sensitivity elevated mode, record an externally approved decision and explicit eligible data class in the setup record; this is checked for completeness, not authenticated by the linter. Complete `TEMPLATES/PROJECT_SETUP_RECORD.json` (no secrets) and generate **two** project files from `TEMPLATES/CLAUDE.md` and `TEMPLATES/AGENTS.md`. Run the optional local `CONTROL/scripts/bootstrap_probe.py` to catch missing fields. Keep the setup record in the approved existing project location; do not duplicate its board or invent owner approval. Revisit it when adding a provider, a new company, a new release target or materially more spend.

Hold a short weekly lessons-learnt review using the existing board; record only meaningful discoveries and test proposed improvements before promotion. See `OPERATIONS/LESSONS_AND_IMPROVEMENT.md`.

The probe reports **SELF_ATTESTED** and must never be configured as the sole trusted release gate. Protected CI/credentials, provider billing and real build/deployment evidence are external responsibilities.
