# Candidates

Everything in this folder is a candidate: published for review, **not released and not certified**, and no grant of authority. Released packages live elsewhere (`playbooks/coding`, `playbooks/gtm`, `design-kit`) and are pinned in [`releases.json`](../releases.json). Candidates are not.

| Folder | What it is |
|---|---|
| `customer-experience`, `executive-management`, `finance`, `it-cybersecurity`, `legal-compliance`, `operations`, `people-culture`, `project-management`, `quality-management` | The nine department playbooks, v1.0 candidates |
| `coding-6.13` | What Coding v6.12.0 left out, proposed for a later release |
| `gtm-1.4` | Draft methods and the gap list, proposed for GTM v1.4 |

Each folder carries its own `NOTICE.md` (credit line, source and licences) and the credit line under its title, because adopters often copy only the folder. Please keep them, or credit the project in the way the applicable licence allows; keeping NOTICE.md and the title credit is the project's preferred method.

`packages.json` lists each one with status `candidate`; `scripts/check_candidate.py --all` checks those with a manifest, and the `validate` workflow runs it and each candidate's own checks. Their limits are in [KNOWN_LIMITS.md](../KNOWN_LIMITS.md).

## How a candidate gets released

To try the package before any release, run `python3 -I scripts/package_release.py <id> --commit <full commit> --dry-run`. It builds the ZIP and its checksum from a candidate that has a manifest. The ZIP says it is not released; do not publish it.

Each candidate is versioned `X.Y.Z-rc.N` ([`core/VERSIONING.md`](../core/VERSIONING.md)): the version it is proposed to become, never the released number until the founder releases it.

1. Its content is complete and checked in CI, and anything it depends on is published.
2. A pull request moves it into its released folder (for an addition, into the released playbook), bumps the version, replaces the candidate wording in `START_HERE.md` and `NOTICE.md` with text that will be true once the release is published (name the tag, and never write "not yet published" or "release prepared"), and adds the change log entry, the manifest (listing `NOTICE.md`), the `releases.json` and `packages.json` pins and the compatibility matrix row. It also updates links to the old folder and the path of its own checks in the `validate` workflow. `scripts/package_release.py` must build its ZIP and re-check the manifest inside it, with no line that starts "NOTE a tag build would refuse this".
3. The maintainer approves the release. **Before the tag is pushed, check the exact commit it will point at,** because a release tag cannot be moved or deleted. Check out that commit of `main` with every tag fetched. Run `python3 -I scripts/validate.py`, then `python3 -I scripts/package_release.py <id> --commit <full commit>` without `--expect-version`. Both must exit 0, the ZIP must carry the version the tag will name, and no line may start "NOTE a tag build would refuse this". Then create the tag and check it before pushing it: `git rev-parse "<tag>^{commit}"` must print the approved full commit, and `git ls-remote origin "refs/tags/<tag>"` must succeed and print nothing, so the tag does not exist on GitHub yet.
4. The release tag then builds a draft GitHub release, which the maintainer publishes.
