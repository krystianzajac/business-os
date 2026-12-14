# UK GDPR and personal data by design

**Use where UK GDPR applies**; assess other territories and PECR/e-privacy separately. This is an engineering and governance implementation checklist, not a claim of legal compliance or substitute for accountable legal review. Apply proportionality but do not omit statutory obligations. The controller determines purposes/legal basis and rights decisions; a processor follows the documented controller instructions. Record who is controller, processor or joint controller before design decisions.

## Processing accountability and authorisation

- Maintain a processing inventory/ROPA as required (or proportionate equivalent): purpose, data categories, data subjects, controller/processor roles, lawful basis and any special-category condition, recipients, location, transfers, security, lifecycle and owner. Map the data flow from ingestion through databases, logs, backups, support, AI agents and deletion. UK GDPR exemptions require a documented basis, not a guess that small companies are exempt.
- Explain the processing transparently via privacy notice; verify applicable lawful bases individually rather than defaulting to consent. Treat PECR cookie/marketing requirements separately. Data minimisation, purpose limitation, accurate records, retention schedules, least-privilege and privacy-friendly defaults are technical acceptance criteria.
- Screen new/high-risk processing for a DPIA and complete one where required before launch; escalate residual high risks for appropriate consultation. Assess whether a DPO or UK representative is legally required; record the rationale. Obtain appropriate governance/legal sign-off for high-risk decisions, never from the agent itself.
- Establish Article 28 processor terms and documented instructions for vendors, hosting, analytics, error reporting and AI/model providers that process personal data. Maintain subprocessor register, access/scope, retention, training/use-of-data terms and international transfer mechanisms and assessments where required. UK-hosted infrastructure alone does not establish no restricted transfer.

## AI agents are data recipients and access pathways

Default agents, coding tools and prompts to **synthetic/redacted data**, not production personal data. Inventory IDE assistant, hosted model, remote context, MCP connectors, telemetry and transcript retention. Explicitly authorised named customer-data classes under v6.6 elevated-mode rules do not waive UK GDPR, processor terms, access minimisation, transfer checks, audit or privacy notices. Enforce tenant/customer exclusions in *tools and credentials*, not just prompt text. Keep separate human owner of privacy decisions. Red-team prompt-injection exfiltration, malicious repository content and a model/tool sending customer content to an unapproved endpoint. No secrets/personal data in test fixtures, support screenshots or external issue trackers.

## Rights, lifecycle and breach handling

- Provide tested discovery, identity verification, access/export, rectification, objection/restriction where applicable and erasure workflows, including downstream processors and pertinent log/backup handling. Track the applicable response deadline (generally one calendar month for subject-access requests, subject to lawful extensions/exceptions) with owner and audit trail. Preserve an exception decision instead of silently deleting evidence needed under law.
- Configure per-class minimisation, production retention, log/transcript/analytics retention, backup expiry and deletion jobs; tests must show deletion propagates to caches, search indexes, replicas and processors, with restore anti-resurrection controls.
- Maintain breach and near-miss register, including facts, potential effects, containment, assessment and decision rationale **even for incidents not notified**. Processor escalates to controller without undue delay; controller assesses if ICO notification is required, generally within 72 hours after awareness for a reportable personal data breach, and communicates to individuals without undue delay when high risk. Exercise a timed simulated breach and prove independent human escalation. Agents may flag and prepare information but cannot independently decide not to notify.
- Maintain a subject request and breach runbook with a trained accountable human contact; record evidence and applicable rights/notification exceptions.

## Release checks and verification

For production processing personal data, ensure: (1) named owner and role; (2) mapped data classes and lawful purpose/basis; (3) vendor and transfer review; (4) retention and deletion; (5) rights request drill; (6) breach alert and 72-hour decision clock drill; (7) no unauthorised personal data in agent context, logs or error reports; (8) DPIA screen (and DPIA if indicated); (9) protected evidence references. Relevant controls become T1 when a change affects their enforcement. Missing legal decision blocks the affected processing, not safe unrelated development. The reference operational probe checks evidence *metadata* only.

## Primary guidance (checked 22 November 2026)

- ICO accountability and privacy by design: https://ico.org.uk/for-organisations/uk-gdpr-guidance-and-resources/accountability-and-governance/guide-to-accountability-and-governance/
- ICO personal data breach guide: https://ico.org.uk/for-organisations/report-a-breach/personal-data-breach/personal-data-breaches-a-guide/
- ICO processor contract requirements: https://ico.org.uk/for-organisations/uk-gdpr-guidance-and-resources/accountability-and-governance/contracts-and-liabilities-between-controllers-and-processors-multi/what-needs-to-be-included-in-the-contract/
- ICO retention audit guidance: https://ico.org.uk/for-organisations/advice-and-services/audits/data-protection-audit-framework/toolkits/records-management/retention
- Current UK GDPR and Data Protection Act at legislation.gov.uk; ICO notes some guidance is being revised after the Data (Use and Access) Act 2025. Confirm current requirements at implementation time.
