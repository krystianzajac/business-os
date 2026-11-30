# Portable quality and operations baseline

This is a **risk-proportionate checklist**, not a demand to install a feature in every product. The owning organisation's legal, safety, security and engineering policies take precedence. Start from the product's actual data, users, threat model and operational commitments.

- [ ] **Identity and authorisation:** appropriate authentication, MFA for sensitive access, clear roles, tests that unauthorised users cannot access protected actions. Test cross-tenant isolation where tenancy exists.
- [ ] **Inputs and failures:** normalise/validate data, fail safely and return actionable errors. Critical API mutations are idempotent where practical; never silently lose writes or duplicate charges.
- [ ] **Secrets and access:** no secrets in client code, commits or logs; runtime validation; service-level least privilege; tested expiry/revocation and no admin tokens in agent/dev runners.
- [ ] **Privacy and records:** appropriate consent, minimisation, retention/deletion/export and jurisdiction-specific obligations. Clear ownership of customer data and subprocessors.
- [ ] **User experience:** accessible, responsive UI, perceivable loading/success/error for state-changing actions, safe confirmation for destructive operations, localisation/RTL only as required.
- [ ] **Financial integrity:** payment/store rules when applicable, verified signatures/idempotence/reconciliation, plus metered CI/API/hosting monitoring and provider caps.
- [ ] **Operational assurance details:** for audit logs, system logs, application error reporting and backup/restore controls follow `OPERATIONS/OBSERVABILITY_AND_RECOVERY.md`; capture negative tests and evidence independent of the agent.
- [ ] **UK personal data:** where relevant, follow `SECURITY/UK_DATA_PROTECTION.md` for accountable roles, lawful processing, AI vendors, rights, deletion and breach response.
- [ ] **Observability:** health/readiness probes, structured redacted logs, actionable incident alerts, a real operator receiving them, objective release read-back.
- [ ] **Continuity:** measured RPO/RTO, independent encrypted backups for relevant data and files, periodic restore proof, recovery key custody separate from the systems they recover.
- [ ] **Continuous cyber security:** risk-proportionate threat model, scanner coverage inventory, automated secrets/source/dependency/IaC/container/mobile/device checks as applicable, **scheduled monitoring of deployed versions** for newly disclosed/known-exploited vulnerabilities, scan-failure alerts, assigned remediation and bounded exception expiry. Read `SECURITY/CONTINUOUS_SECURITY.md`.
- [ ] **Engineering assurance:** pinned toolchains/dependencies, static checks, negative and regression tests, required protected CI on exact revision, rollback and compliance checks relevant to the product.
- [ ] **Operational ownership:** company-controlled accounts, IP/licence documentation, cancellation/exit plan and evidence that the agents can run build, tests and permitted releases unattended.

**Evidence, not presence:** a schema labelled RLS is not proof of isolation; a `backup` workflow is not proof of restoration; a green agent self-report is not proof of protected release; a local hook is not a security identity. Require executable negative demonstrations for important claims.
