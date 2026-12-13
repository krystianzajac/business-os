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
2. **The branch was up to date with `main` at that commit.** So the approved files are exactly the files `main` will hold after the merge, including the licences, `releases.json` and the build scripts.
3. **The `validate` check passed on that commit.** It is run by GitHub Actions from `.github/workflows/validate.yml`, and passes only if both its jobs, `checks` and `blueprint selftest`, passed. A skipped, missing or cancelled job is not a pass.
4. **No finding is open.** Each one is fixed, or recorded as a known limit that the reviewer accepted.
5. **The version, change history, `releases.json` pin and tag agree** with each other and with the package's manifest.
6. **The reviewer inspected the ZIP** built from that commit, for unexpected material, credit, declared licences and differences from the approved sources. A scan for secrets is not enough. An open question about ownership, other people's rights or consent goes to the owner or an adviser, and the release waits.
7. **Nothing in it needs the owner** under the next heading, or the owner has approved that part in writing.

If any of these is unknown, the pull request is not release-ready.

### What the owner still approves

- **Brand,** including names, logos and the design kit's look.
- **Published wording:** any new or changed statement to the public about what Business OS or a package is, does, proves or is better than. What the text says decides, not where it is: a claim in a package's README counts, as well as one in the root README, the manifesto, the website or an announcement. Instructions, rules and templates inside a package do not count. If it is unclear, it goes to the owner.
- **Licences,** credit and notice wording.
- **Governance:** this file, protected files, permissions and authority.

**One exception, for release pins.** `releases.json` is a protected file, but a release has to change its own entry. The standing approval covers that entry and nothing else in the file: the package's version, folder, manifest name, manifest hash, file count, status, tag, dates, link and archive details. Every other pin, and every change to a validator, its tests or a workflow, still needs the owner.

Money, access and everything else reserved elsewhere stays reserved.

### Releasing

1. **Check the base.** If `main` has moved since the approval, the lead updates the branch, and the new commit needs a new review and new checks.
2. **Merge and compare.** The lead merges, then checks that the merge commit holds exactly the approved files: `git rev-parse <commit>^{tree}` gives the same value for both. If not, nothing is tagged.
3. **Tag** the merge commit. The `release` workflow builds a draft.
4. **Compare the ZIP.** Every file in the draft's ZIP is identical to the one the reviewer inspected. Only `SOURCE.txt` may differ, and only in the commit it names. The checksum and manifest also pass. If not, the draft is not published.
5. **Publish,** and write the release record below.
6. **Tell the owner** straight away in a "released" note: the package and version, the link, the approval and the known limits.

**The release record** is a comment on the pull request, made before publishing and completed after:

| Item | What it holds |
|---|---|
| Approval | Link, the reviewer's account and the exact commit |
| Files | The tree value of the approved commit and of the merge commit |
| Checks | `checks`, `blueprint selftest` and `validate`, each with its result and a link to the GitHub Actions run on the approved commit |
| ZIP | SHA-256 of the one inspected and the one published, and the result of the comparison |
| Owner | Link to the owner's approval for any part that needed it, or "none needed" with the reason |

An empty row means the release waits. The `release` workflow does not check this record.

**If a release is faulty,** the lead says so in its release notes, tells the owner the same day and prepares a new version. A tag is never moved or reused.

**The owner can stop a release or withdraw this approval at any time.** A stop always wins. These are procedural rules until repository settings enforce them.

## Privacy and security

No company data or credentials in Git; do not store real configuration, logs or customer records. The licences are chosen: CC BY-SA 4.0 for documentation and Apache 2.0 for code (see LICENSING.md). Before each release, perform independent disclosure and licensing review. CI should use read-only credentials, no production secrets and isolated jobs; never execute untrusted PR content with privileged credentials.

## Evidence

Distinguish SPECIFIED, TESTED LOCALLY, INTEGRATED, EXTERNALLY ENFORCED and OBSERVED IN OPERATION. A passing offline test is not proof of live operation. Record actual evidence and residual risks.
