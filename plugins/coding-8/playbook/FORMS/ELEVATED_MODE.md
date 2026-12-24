# Elevated autonomy request - project-local pointer only

**NOT authorisation:** this file is not a signature. Activation requires an authenticated decision outside the agent's writable area.

- Project / owning legal entity: [ ]
- Decision identifier and read-only protected source (e.g. owner-sent email, protected own-account Git approval, non-agent-editable workspace): [ ]
- Authorised issuer and effective date: [ ]
- Expires or review-by: [ ]
- Accepted release profile: `lead_held_keys_accepted` [ ]
- Approved environments and services (including DNS zone/record classes): [ ]
- Data classification and expressly excluded accounts/customers: [ ]
- If named production customer data is explicitly opted in: precise class, allowed customer/environment scope, protected-customer exclusions and external enforcement proof: [ ]
- Named data opt-in only: read-only production data permissions and independent verification reference: [ ]
- Named data opt-in only: off-site/lead-inaccessible backup reference and successful restore proof reference: [ ]
- Deployment credential identity (not secret) and limitations: [ ]
- Required PR checks, protected branch configuration, base-controlled risk check: [ ]
- SHA read-back, rollback/smoke and incident escalation evidence: [ ]
- Spend envelope, metered services and hard cap evidence: [ ]
- Always-ask exceptions (minimum from OPERATIONS/ELEVATED_MODE.md): [ ]
- Exit/migration task for protected CI identity: [ ]
- Revocation contact and mechanism: [ ]
- Explicit risk acceptance including credential/prompt-injection, no routine human release review, incomplete independent enforcement and billing lag: [ ]

For an eligible project, also set `release_mode: lead_held_keys_accepted`, `elevated_decision_ref` and `elevated_data_class: low_sensitivity` in the **self-attested** project setup record. For an explicitly approved ordinary customer-data exception, instead use `elevated_data_class: named_production_customer_data` with the exact named class, scoped customer/exclusion and independent access/backup/restore evidence fields described in `OPERATIONS/ELEVATED_MODE.md`. The local linter will catch missing fields but cannot authenticate the decision. The protected owner decision remains authoritative.

No approval means no elevated mode. When any required evidence is missing, record `ELEVATED_NOT_ACTIVE`, continue permitted non-release work and create one precise owner decision card. The lead may not edit this request and thereby create its own authorisation.
