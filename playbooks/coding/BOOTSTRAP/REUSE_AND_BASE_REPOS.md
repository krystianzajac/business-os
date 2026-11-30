# Reuse approved assets without creating hidden dependencies

**Universal rule:** no company must use the maintainer's private code repositories, personal accounts or preferred hosting. Inspect what the **owning organisation** already supports, and reuse only when permission, technical fit, cost and maintenance evidence justify it. A reachable private Git repository is not a licence to use its contents in another legal entity.

## Discover the organisation's existing platform

Use the organisation's own inventory, not names embedded in this public playbook. Look for:

| Asset category | What to check | What would make it usable |
|---|---|---|
| Web design system and application packages | Framework coupling, styles, auth, API, CMS, validation, test utilities, package dependency graph | Appropriate stack; pinned release; compatibility and independent consumer test |
| Mobile component libraries and Flutter packages | Dart/Flutter compatibility, navigation, localisation, security, monitoring, platform plugins, backend assumptions | Flutter build on both OSes; pinned interdependent releases; working example app |
| Shared backend contracts | Schema, tenant/RLS boundaries, auth, audit, functions and migration ownership | Real negative isolation tests, deployment and restore proof, versioned contract |
| Project scaffolder | Generated identity/bundle IDs, default repo owner, version pins, private package access, onboarding TODOs | Actual company context and project values; tested clean generation and first build |
| Backup/operations platform | Provisioning, secret custody, off-site retention, repo/data backups, restore drills | **Observed** successful restore and alert, not just documents/workflows |
| Historical agent tooling and hooks | Tests, real enforcement scope, platform compatibility, ownership, recurring cost | Targeted adoption of proven controls; no wholesale reinstall of obsolete ceremony |

**Known failure classes:** a scaffolder can pin a human-readable tag while its consumer guide requires the same resolved commit SHA for interdependent Flutter packages; a scaffold can still contain placeholder bundle identifiers; copy-in web components can require different handling from cross-dependent packages; and backup documentation can describe automation that has never been provisioned. Test all four possibilities. Do not presume a generator's tests cover deployment or legal authorisation.

## Decision record (short, in the existing project board)

- Who legally owns the proposed code, brand, package and account? Has the destination organisation been granted the needed reuse rights, including maintenance and sublicensing where relevant?
- What exact immutable tag/SHA and compatibility matrix were tested? Are backend assumptions (for example Supabase) applicable, and is the dependency actually portable?
- What alternative would be simpler? What is the ongoing upgrade, licence, risk and spend cost?
- Can an **independent downstream consumer** install, build, test and deploy the chosen pinned revision using read-only package credentials in that company's CI? Are negative security and restore tests appropriate and passed?
- What is the upgrade and exit strategy if the upstream is unavailable, changes licence, or becomes incompatible?

For a shared-platform update found while developing a product, fix upstream when it is the right long-term location **under the upstream's own mandate**, with focused tests, a published pinned version and downstream consumer proof. Do not silently push to another organisation's `main`, upgrade every dependent app at each session start, or create a long-lived local workaround with no issue record.

## Guarantees travel; code may not

Carry the applicable *outcomes*: data isolation, validated inputs, secure auth, user-visible confirmation, privacy, accessible UI, observability, tested backup/restore, cost visibility and safe deployment. Do not impose SaaS features on a small CLI, IoT firmware or internal utility just because a shared platform implements them. For company products, check the company's adopted quality/security standards and legal policies first.
