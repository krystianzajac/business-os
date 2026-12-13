# Candidates

Everything in this folder is a candidate: published for review, **not released and not certified**, and no grant of authority. Released packages live elsewhere (`playbooks/coding`, `playbooks/gtm`, `design-kit`) and are pinned in [`releases.json`](../releases.json). Candidates are not.

| Folder | What it is |
|---|---|
| `customer-experience`, `executive-management`, `finance`, `it-cybersecurity`, `legal-compliance`, `operations`, `people-culture`, `product-management`, `research-development`, `hardware-firmware`, `project-management`, `quality-management` | The twelve department playbooks: `product-management`, `research-development`, `hardware-firmware` at v0.1 and the other nine at v1.0 |
| `coding-6.13` | What Coding v6.12.0 left out, proposed for a later release |

Each folder carries its own `NOTICE.md` (credit line, source and licences) and the credit line under its title, because adopters often copy only the folder. Please keep them, or credit the project in the way the applicable licence allows; keeping NOTICE.md and the title credit is the project's preferred method.

`packages.json` lists each one with status `candidate`; `scripts/check_candidate.py --all` checks those with a manifest, and the `validate` workflow runs it and each candidate's own checks. Their limits are in [KNOWN_LIMITS.md](../KNOWN_LIMITS.md).

## How a candidate gets released

1. Its content is complete and checked in CI, and anything it depends on is published.
2. A pull request moves it into its released folder (for an addition, into the released playbook), bumps the version, and adds the manifest (listing `NOTICE.md`), the `releases.json` pin, the change log entry and the compatibility matrix row. `scripts/package_release.py` must build its ZIP and re-check the manifest inside it.
3. The maintainer approves the release. A release tag then builds a draft GitHub release, which the maintainer publishes.
