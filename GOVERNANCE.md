# Repository governance

## Ownership and authority

The repository owner is the initial human maintainer. Contributors may propose changes through branches and pull requests; repository write permission does not authorise external business actions or governance changes. The main branch should be protected with required review and checks. Until protections are configured and tested, these are procedural rules, not enforced guarantees.

## Layout and versioning

- core/: canonical proposed architecture, independently versioned.
- playbooks/<function>/: each functional playbook and its pinned core snapshot where applicable, with independent release versions.
- design-kit/: commissioning prompts and design records, with its own version.
- schemas/, templates/, tests/: shared artefacts when actually implemented.
- .github/: validation and packaging workflows once installed.

The first import preserves source bytes and relative paths. Standalone releases retain their bundled dependencies. GitHub becomes authoritative for subsequent development once import is verified. A change to core does not automatically upgrade deployed playbooks. Maintain a compatibility matrix, changelog, release manifest, tests and explicit migration plan.

## Change control

Use issues for scope and Lessons Learnt; branches for implementation; PRs for review; tags/releases only after validation. Independent review is required for consequential changes to governance, risk, authority or security. Maintainer approval is required for governance, licences, permissions or authority, and for any change that weakens a safeguard. A release is published when the lead engineer and an independent AI reviewer both approve it; when the reviewer's last round leaves a finding that the lead has repaired and verified, the maintainer decides. Routine documentation work can use proportionate review. Do not use a mutable branch as the production pin.

## Privacy and security

No company data or credentials in Git; do not store real configuration, logs or customer records. The licences are chosen: CC BY-SA 4.0 for documentation and Apache 2.0 for code (see LICENSING.md). Before each release, perform independent disclosure and licensing review. CI should use read-only credentials, no production secrets and isolated jobs; never execute untrusted PR content with privileged credentials.

## Evidence

Distinguish SPECIFIED, TESTED LOCALLY, INTEGRATED, EXTERNALLY ENFORCED and OBSERVED IN OPERATION. A passing offline test is not proof of live operation. Record actual evidence and residual risks.
