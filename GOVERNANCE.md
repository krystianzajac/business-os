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

Use issues for scope and Lessons Learnt; branches for implementation; PRs for review; tags/releases only after validation. Independent review is required for consequential changes to governance, risk, authority or security. Maintainer approval is required for protected policies and for everything listed under "What the owner still approves" below. Releases follow the release rule. Routine documentation work can use proportionate review. Do not use a mutable branch as the production pin.

## Release rule

The repository owner has given one standing approval: **a release-ready pull request may be merged, tagged and published by the engineering lead, without waiting for the owner.** It covers releases of packages from this repository and nothing else. It is not approval to deploy, to change a business's own setup, to spend or to contact anyone.

A pull request is **release-ready** only when all of these are true:

1. **The reviewer approved the exact commit.** The reviewer is an AI agent from a different maker than the author, with its own account. Today that is Codex. Any later commit, even a small one, cancels the approval.
2. **Every check passed on that same commit.** A skipped, missing or cancelled check is not a pass.
3. **No finding is open.** Each one is fixed, or recorded as a known limit that the reviewer accepted.
4. **The version, change history, `releases.json` pin and tag agree** with each other and with the package's manifest.
5. **The review covered disclosure and licensing,** as "Privacy and security" below requires.
6. **Nothing in it needs the owner** under the next heading, or the owner has approved that part in writing.

If any of these is unknown, the pull request is not release-ready.

### What the owner still approves

- **Brand,** including names, logos and the design kit's look.
- **Published wording:** what Business OS says about itself to the public, such as the root README, the manifesto, the website and announcements. A package's own working text is checked by the reviewer instead.
- **Licences,** credit and notice wording.
- **Governance:** this file, protected files, permissions and authority.

Money, access and everything else reserved elsewhere stays reserved.

### Releasing

1. The lead merges the approved commit. If `main` has moved, the lead checks that the package is identical to the approved one. If it is not, it needs a new review.
2. The lead tags the merge commit. The `release` workflow builds a draft.
3. The lead checks the draft against its checksum and manifest, then publishes it.
4. The lead sends the owner a "released" note straight away: the package and version, the link, the approval, and the known limits.

**If a release is faulty,** the lead says so in its release notes, tells the owner the same day and prepares a new version. A tag is never moved or reused.

**The owner can stop a release or withdraw this approval at any time.** A stop always wins. These are procedural rules until repository settings enforce them.

## Privacy and security

No company data or credentials in Git; do not store real configuration, logs or customer records. The licences are chosen: CC BY-SA 4.0 for documentation and Apache 2.0 for code (see LICENSING.md). Before each release, perform independent disclosure and licensing review. CI should use read-only credentials, no production secrets and isolated jobs; never execute untrusted PR content with privileged credentials.

## Evidence

Distinguish SPECIFIED, TESTED LOCALLY, INTEGRATED, EXTERNALLY ENFORCED and OBSERVED IN OPERATION. A passing offline test is not proof of live operation. Record actual evidence and residual risks.
