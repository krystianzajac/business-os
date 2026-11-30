# Standing mandate - authorisation specification (NOT authority on its own)

**This file is deliberately a template.** Copying it into a repository, setting `owner_approved: true`, writing 'APPROVED' in chat or signing it with a key that the same agent controls does NOT grant any authority. Real authorisation requires trusted owner/organisation action and an externally protected release mechanism. Document where and how the installed policy is authenticated.

```yaml
schema_version: 1
project: "[project/repository identity]"
issuer: "[owner or delegated authorised person]"
authority_record: "[protected owner decision / external policy URL or ID]"
revision: "[protected policy revision]"
valid_from: "[UTC date/time]"
expires_or_review_by: "[UTC date/time or explicit no-expiry policy]"
source_of_requirements: "[ratified brief / board / ADR]"
allowed_change_classes:
  - "[bounded product features within existing scope]"
  - "[ordinary bug fixes and in-mandate security repairs]"
allowed_environments:
  - "[development/staging/production as explicitly authorised]"
release_mode: protected_ci  # alternate only via authenticated opt-in: lead_held_keys_accepted
trusted_elevated_decision: "[external protected owner decision ID, or NONE]"
autonomous_release:
  enabled: false # a local edit never grants authority; real mode requires trusted decision and installed gates
  required_ci_checks:
    - "[actual external required check name]"
  deploy_identity: "[protected CI identity, or owner-accepted scoped lead identity; no secret values]"
  rollback_and_readback: "[runbook link]"
forbidden_operations:
  - "[unapproved data destruction / privilege expansion / new paid services]"
limits:
  cumulative_attempts_per_task: "[integer/policy]"
  spend_or_subscription: "[approved fixed-price plans and quota limits]"
  recurring_spend_policy: "[owner-authenticated protected policy reference, not this editable file]"
  metered_services: "[costed inventory, billing source, authorised cycle limits and warning thresholds]"
  provider_hard_caps: "[protected billing-account evidence for applicable hard-stop controls]"
  new_meters_or_ci_expansion: "[only inside preapproved spending envelope and proved cost; otherwise exception]"
  emergency_paid_ci_reserve: "[amount and scope approved in advance, or zero]"
  parallel_writers: "[maximum, based on CI capacity]"
exception_decision_channel: "[trusted owner interface]"
revocation_reference: "[protected location and procedure]"
```

**Installation proof checklist:** who protects the real mandate from agent writes? Can coding agents forge the issuer, required checks or deploy identities? Does release validation read a trusted copy rather than the PR's version? Has the provider billing cap been verified outside the agent's write permissions? Can the collector independently see billed usage and missing-service changes? Has the real project owner ratified product scope? If elevated mode is requested, is the data eligible and has the real owner accepted all listed limits outside this file? Has revocation been tested? Where is the audit event? Mark each **ENFORCED / NOT ENFORCED**, with evidence; do not assert security because a YAML file exists.
