# Candidates

Everything in this folder is a candidate: published for review, **not released and not certified**, and no grant of authority. Released packages live elsewhere (`playbooks/`, `design-kit`) and are pinned in [`releases.json`](../releases.json). Candidates are not.

| Folder | What it is |
|---|---|
| [code-health](code-health/START_HERE.md) | Code health and maintenance playbook 0.1.0-rc.4: keeps a company's existing code estate healthy on a schedule (inventory, scans and triage, a behaviour-neutral fix lane, routed tasks, shared base repositories, regression health, whole-estate review, debt register) |
| [product-management](product-management/START_HERE.md) | Product management playbook 0.1.0-rc.1: helps an owner, including a one-person business, choose a goal and the customer problems behind it, take in and score ideas, run small bets with a stop rule, and stop what does not work (optional: requirements, roadmap and launch gates) |
| [hardware-firmware](hardware-firmware/START_HERE.md) | Hardware and firmware playbook 0.1.0-rc.1: helps a small company that builds or changes devices keep control of the moment a file is written to a device (one approved file, one device or a small batch, one window, a tested way back, limits, a person at the bench for the first unit, then a small batch and a person's decision before anything wider; a customer's device needs consent, safety and a way back) |

Each folder carries its own `NOTICE.md` (credit line, source and licences) and the credit line under its title, because adopters often copy only the folder. Please keep them, or credit the project in the way the applicable licence allows; keeping NOTICE.md and the title credit is the project's preferred method.

`packages.json` lists each one with status `candidate`; `scripts/check_candidate.py --all` checks those with a manifest, and the `validate` workflow runs it and each candidate's own checks. Their limits are in [KNOWN_LIMITS.md](../KNOWN_LIMITS.md).

## How a candidate gets released

To try the package before any release, run `python3 -I scripts/package_release.py <id> --commit <full commit> --dry-run`. It builds the ZIP and its checksum from a candidate that has a manifest. The ZIP says it is not released; do not publish it.

Each candidate is versioned `X.Y.Z-rc.N` ([`core/VERSIONING.md`](../core/VERSIONING.md)): the version it is proposed to become, never the released number until it is released under the approval rule in GOVERNANCE.md, "Change control".

1. Its content is complete and checked in CI, and anything it depends on is published.
2. A pull request moves it into its released folder (for an addition, into the released playbook), bumps the version, replaces the candidate wording in `START_HERE.md` and `NOTICE.md` with text that will be true once the release is published (name the tag, and never write "not yet published" or "release prepared"), and adds the change log entry, the manifest (listing `NOTICE.md`), the `releases.json` and `packages.json` pins and the compatibility matrix row. It also updates links to the old folder and the path of its own checks in the `validate` workflow. `scripts/package_release.py` must build its ZIP and re-check the manifest inside it, with no line that starts "NOTE a tag build would refuse this".
3. The release is approved under the approval rule in GOVERNANCE.md, "Change control". **Before the tag is pushed, check the exact commit it will point at,** because a release tag cannot be moved or deleted. Check out that commit of `main` with every tag fetched. Run `python3 -I scripts/validate.py`, then `python3 -I scripts/package_release.py <id> --commit <full commit>` without `--expect-version`. Both must exit 0, the ZIP must carry the version the tag will name, and no line may start "NOTE a tag build would refuse this". Then create the tag and check it before pushing it: `git rev-parse "<tag>^{commit}"` must print the approved full commit, and `git ls-remote origin "refs/tags/<tag>"` must succeed and print nothing, so the tag does not exist on GitHub yet.
4. The release tag then builds a draft GitHub release, which is published under the same rule.

### Publishing a release candidate

A release candidate of a package that already has a release (`releases.json` says "release prepared", `X.Y.Z-rc.N`) is handed out the same way, as a pre-release, after the same approval of the exact commit. Its notes are `docs/release-notes/<tag>.md`, in the commit the tag points at, and every current candidate needs its own (notes of earlier candidates may stay). Before the tag exists, check out the approved commit of `main` with every tag fetched and run `python3 -I scripts/validate.py` and `python3 -I scripts/check_versions.py`. Then build and verify from the local tag, push exactly that tag, and read its commit back from the remote:

```sh
git tag <tag> <full commit>
python3 -I -B scripts/package_release.py <id> --commit <full commit> --expect-version <X.Y.Z-rc.N>
git rev-parse "<tag>^{commit}"
git ls-remote origin "refs/tags/<tag>"
git push origin "refs/tags/<tag>"
git ls-remote origin "refs/tags/<tag>"
```

The build prints `CANDIDATE BUILD PASS`. `git rev-parse` must print the approved full commit, and the first `git ls-remote` must print nothing (the tag is not on GitHub yet). After the push the second `git ls-remote` must print the same full commit. Delete the local tag (`git tag -d <tag>`) only if the build fails; otherwise it stays, because it is the evidence of what was pushed. **Push at most three tags at a time:** GitHub starts no workflow when more than three tags arrive in one push, and a tag that did not start a build must be checked again before it is repeated. The draft release is a pre-release and never "Latest".

Record the hand-out in one pull request, after the release is published and its ZIP is downloaded again and checked: `candidate_release` in `releases.json` and the tag named in README.md (core/VERSIONING.md, "Candidates"). From the moment the tag exists, `scripts/check_versions.py` holds the package, its recipe list and its recipes to the tag, whatever the registry says, so until that pull request is merged only it can pass. The check needs every tag: a checkout without them (a shallow clone) fails, and the hosted jobs that run it fetch the full history. A change to the package after the hand-out needs the next `-rc.N`.
