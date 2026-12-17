# Known limits of this copy

This repository starts from one import commit of earlier private work. Pinned files (those listed in a package's MANIFEST.sha256 or SHA256SUMS.txt) were kept byte for byte, except the Coding playbook, the GTM playbook and the design kit, which were edited here and their manifests regenerated (see below). So some pinned files still:

- name commits, issues, pull requests and comments of the earlier history, which do not exist here;
- name earlier repositories whose content is now in this repository (`recipes/`, `playbooks/`);
- refer to finding numbers and field inputs whose records are not public.

None of these is needed to use or check a package. They will go when each package gets its next reviewed revision. Please report a reference that hides a step you need, rather than editing a pinned file.

The proposals (`proposals/`: the common architecture v0.2 candidate, alignment notes, packaging and standards) and the lessons page are left out of this first version until each has a clean, reviewed revision. Some documents still name them without a link.

The nine department playbooks were released on 15 December 2026 as v1.1.1 (v1.1.0 and v1.0.0 on 14 December 2026) (`playbooks/customer-experience`, `executive-management`, `finance`, `it-cybersecurity`, `legal-compliance`, `operations`, `people-culture`, `project-management`, `quality-management`): **the text only, not certified**, and no grant of authority. Released with conditions not met. Each START_HERE.md lists those conditions word for word under "Not met at 1.1.1", and every one must be met before live use. No agent acceptance test or live integration has been passed, and no qualified expert has checked the content. Codex, an AI reviewer, reviews the text; that is not the independent review that the conditions ask for.

Coding 8.0.1-rc.1 is a security candidate for urgent field testing: not released, not certified, no real project has run it, and nobody independent has reviewed it. The guard it fixes remains a best-effort check, not a shell parser: it refuses what it cannot read (incomplete text such as an unclosed quote or `$(`, with exit 2; an expansion that could supply a force flag or a path, a shell that reads a pipe, a control character) and text with a heredoc, an expansion, an ANSI-C quote or a backslash before a line break is judged with its quotes ignored, so it can be refused when it only names a refused command; text made at run time (printf escapes, base64), a variable set by an earlier call and another program that does the same are still not read.

One candidate playbook is published for review: `candidates/code-health` (Code health and maintenance, 0.1.0-rc.1). It is not released, not certified, has had no independent review and grants no authority; its limits are in its own KNOWN_LIMITS.md. What GTM v3.0.0 still lacks is a work list in `docs/ecosystem/gtm-next-gaps.md`: it changes nothing in the playbook and grants no authority. Product and innovation is not included in any release. The limits of the nine department playbooks:

- Each department playbook requires the common architecture v0.2 candidate at a dated revision and SHA-256 recorded in `packages.json`. That contract is still a candidate. A copy is in `core/v0.2-candidate/`, but it is not released, so it is marked unavailable to installers and compatibility is not asserted; the v0.1 contract in `core/` lacks the cross-functional rules (XFI-01 to XFI-07) they apply. `scripts/check_candidate.py --contract <file>` verifies a copy and fails on a missing or different file.
- All nine pin the revision of 30 November 2026, which holds section 10 of the contract that their newest core rule (capture first: a new idea waits for the owner's decision, while faults, incidents and standing duties go ahead) cites. Eight moved from the revision of 28 November 2026 on 7 December 2026, after an author-led reading of what changed (section 10 added, nothing else in the file), recorded in each change log; that reading is not an independent review.
- Their own checks (synthetic policy models, package checks and manifests with complete file lists) run in the `validate` workflow on Node.js 26.13.1. They test each playbook's model, not live enforcement.
- Contract revisions are named by date.
- Each department ZIP also holds the shared recipes its playbook uses, those they need, and the recipe contract. Every one of these recipes is a draft (Status: draft-only) with no recorded independent check: use it to prepare and show, and stop before any effect. Each START_HERE.md says so.
- `register-recurring-responsibility` names a Scheduler candidate and a defaults catalogue, and `qualify-agent-for-role` names Scheduler rule 14. These are not published. The states that an occurrence moves through are in the first recipe's `templates/OCCURRENCE_RECORD.md`.
- `onboard-agent-identity` links to vendor detail on the `main` branch of another repository, so that detail can change after this release.
- `ai-opportunity-review`, `kpi-dashboard-and-review` and `shared-enquiry-triage` still name the common architecture v0.1, while the department playbooks require v0.2.

One Blueprint is published as a candidate: Finance on Hermes, stage 1 (`blueprints/finance-on-hermes`, pre-release 0.13.0, build 13; its next release will be 1.0.0), **not released, not certified**, and no grant of authority. It is not in `releases.json` or `packages.json`. Its limits:

- It was cleared by an independent adversarial review for a first Stage 1 run with invented records only. It has not yet run on a real machine: every live check (egress lock, sign-in, acceptance, teardown) is unproven until a business runs it.
- It targets macOS only. CI runs its offline selftest on a macOS runner, where every system command is a stub; the selftest proves the scripts' safety logic, not the live system.
- It was copied byte for byte from its private record, apart from the candidate banner and status line at the top of START-HERE.md, the report-back wording (START-HERE sections 2 and 7, the last prompt of `scripts/report.sh`), a PDF copy of START-HERE left out, and its wording for the machine it runs on, now "the host". It still names a handover, trials and a runtime contract that are not public, and says "the pilot business" for the business it was written for; any business can follow it.
- Its section 7 builds a report-back bundle. That bundle is for the business's own owner and private store: an adopter sends nothing to Business OS ([blueprints/ADOPTER-AGENT.md](blueprints/ADOPTER-AGENT.md)).
- `blueprints/UPDATES.md` names each change by an entry id and the folder's Git tree ID; `scripts/check_updates.py` keeps old entries unchanged and requires an entry for every tree change. Release tags for Blueprints do not exist yet.
- The scan's one exception, the public resolver address `1.1.1.1`, is a probe target the kit's egress checks expect to be refused.

## The first releases (5 December 2026)

Three packages were released from this repository on 5 December 2026: the [Coding playbook v6.11](https://github.com/krystianzajac/business-os/releases/tag/coding-v6.11) (tag `coding-v6.11`), the [Universal GTM playbook v1.2](https://github.com/krystianzajac/business-os/releases/tag/gtm-v1.2) (`gtm-v1.2`) and the [design kit v1.0](https://github.com/krystianzajac/business-os/releases/tag/design-kit-v1.0) (`design-kit-v1.0`). Each release is a ZIP built by `scripts/package_release.py` from the package folder exactly as committed, under its original top-level folder name, with the package's own manifest. `releases.json` records each release's date, link, and the published ZIP's name and SHA-256.

To check a release: in the folder holding the ZIP and its `.sha256` file, run for example `shasum -a 256 -c Coding-Playbook-v6.11.zip.sha256` (the other two are `Universal-GTM-Playbook-v1.2.zip.sha256` and `Design-Kit-v1.0.zip.sha256`); then, inside the unpacked folder, `shasum -a 256 -c MANIFEST.sha256` (GTM: `SHA256SUMS.txt`).

Two newer versions were released on 13 December 2026 and were the current releases that day (Coding v7.0.0 and GTM v2.0.0 replaced them on 14 December): the [Universal GTM playbook v1.3.0](https://github.com/krystianzajac/business-os/releases/tag/gtm-v1.3.0) (tag `gtm-v1.3.0`, 77 package files) and the [Coding playbook v6.12.0](https://github.com/krystianzajac/business-os/releases/tag/coding-v6.12.0) (`coding-v6.12.0`, 106 package files), manifests included. They are built and checked the same way (`Universal-GTM-Playbook-v1.3.0.zip.sha256` and `Coding-Playbook-v6.12.0.zip.sha256`), and the limits below apply to them too. Two more limits apply:

- The `START_HERE.md` of both links to a versioning recipe, `recipes/versioning/RECIPE.md` on `main`. The recipe is on `main` now, but it is still a draft (Status: draft-only) with no recorded independent check.
- The `NOTICE.md` inside each was packed before publication and may still say "prepared, not yet published". `releases.json` has the current status.

GTM v4.0.1 (`playbooks/gtm`) was released on 16 December 2026 (the tag `gtm-v4.0.0` was never published as a release); it moves the playbook onto the shared templates, and what it leaves out is in `playbooks/gtm/KNOWN_LIMITS.md`. GTM v3.0.0 was released on 15 December 2026, and v2.0.0 on 14 December 2026. Its methods have not been used on live work and it has not been field-tested. Its new checks read a record; they cannot tell whether the record is true. The test that runs the packaged hand-off check on the worked example copy checks exact wording and qualifiers, and it uses made-up approval details. Before live use, check each claim's real status, expiry and permitted surface against the authority record.

What the first releases contain: every file the package's manifest lists (Coding 99 files, GTM 58, design kit 16, manifest included), with their offline tests and checks, and, added by the build and not in the manifest, `LICENSE` (CC BY-SA 4.0), `LICENSING.md`, `LICENSES/Apache-2.0.txt` (Coding and GTM) and `SOURCE.txt` (tag, repository, commit, licence scope, attribution). `SOURCE.txt` puts Python and YAML files under Apache-2.0 and every other file under CC BY-SA 4.0.

What they leave out, and how they differ from the earlier private editions:

- Review records and saved run results are not in the repository copies, so they are not in the releases. The Coding release keeps its tests and GTM its checks, but not the results of earlier runs or the reviews they passed. The design kit has no checks of its own.
- The eval suite and its raw runs are not in this repository (open core). [docs/EVALS.md](docs/EVALS.md) says what was measured, what it showed and what is still untested.
- History-specific wording was rewritten and the manifests regenerated, so the files and ZIP hashes differ from the earlier private archives.
- Some pinned files still name earlier versions or history (see the top of this page). The design kit's README tells the reader to attach Coding v6.10 and GTM v1.1, the editions current when it was written; its prompts were not rechecked against Coding v6.11 and GTM v1.2. The [compatibility matrix](COMPATIBILITY_MATRIX.md) was recorded against Coding v6.10 and has not been redone for v6.11.
- The candidates, the recipes and the common architecture v0.2 candidate are not part of any of the Coding, GTM and design kit releases named in this section.
- Nothing in a release is tested against live tools; the checks are offline.
- Coding 7.0.0: the connector allow-list in the local guard is tested offline only. No trial with a live connector has been run, so check it in your own project, with a read-only connector, before you rely on it.
